// The newsletter: who asked for it, who confirmed, who left.
// POST /api/news          an email from the site: origin, limits, Turnstile, then saved
// POST /api/news/zip     {"t", "zip"} the optional second step on the page: where the reader lives
// POST /api/news/confirm  {"t"} the button behind the link in the confirmation letter
// POST /api/news/stop     {"t"}, or ?t= for a mail app's own Unsubscribe button (RFC 8058)
// GET  /api/news/list     the crew's own machine reads the list (Bearer LEADS_PULL_KEY)
//
// The list is one Durable Object, not KV: it never uses up the KV writes that leads need, and its reads see the
// last write at once. It signs its links with a key it makes for itself, so no other secret's change can break
// an unsubscribe link in a letter that is already out.
//
// The answer to a visitor is the same whether the address is new or known: nobody can test who is on the list.
// Letters go only to confirmed addresses. Without RESEND_KEY nothing is sent: people wait as "new", and once the
// key is set each of them gets one confirmation letter, at most MAIL_DAY a day.

import { MAIL } from './news-mail.js';

const SITE_URL = 'https://doubledutycrew.com';
const DAY = 864e5;
const HOUR = 36e5;
const MAX_BODY = 4000;
const LIMITS = { ipHour: 6, allDay: 3000 };
export const MAIL_DAY = 90; // the sender's free plan allows 100 a day
const KEEP_UNCONFIRMED = 30 * DAY;
const PAGE = 500;
const TAGS = { src: 20, utm_source: 40, utm_medium: 40, utm_campaign: 80 };
const TERMS = 'news-1'; // the consent words next to the button (src/newsletter.json); a new wording gets a new name
// Miami-Dade, Broward and Palm Beach: 330 to 334 without the Keys and Hobe Sound.
const HOME = /^33[0-4]/, NOT_HOME = /^33(001|036|037|04[0-5]|05[0-2]|070|455|475)$/;
const LANGS = ['en', 'ru', 'uk', 'es'];

function json(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}

export function normalizeEmail(raw) {
  const e = String(raw || '').trim().toLowerCase();
  return e.length <= 254 && /^[^\s@<>()",;:\\]{1,64}@([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]$/.test(e) ? e : '';
}

const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');

function same(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

// status: new (not confirmed yet), in (confirmed), out (left: the address itself is erased)
export class NewsList {
  constructor(ctx, env, fetcher = (...a) => fetch(...a)) {
    this.store = ctx.storage;
    this.env = env;
    this.fetcher = fetcher;
  }

  async sign(text) {
    let secret = await this.store.get('secret');
    if (!secret) {
      secret = hex(crypto.getRandomValues(new Uint8Array(32)));
      await this.store.put('secret', secret);
    }
    const enc = new TextEncoder();
    const key = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
    return hex(await crypto.subtle.sign('HMAC', key, enc.encode(text)));
  }

  // One id per address. The share code is made from the same address, so asking twice gives the same code.
  async id(email) { return (await this.sign('id:' + email)).slice(0, 32); }
  async code(id) { return (await this.sign('code:' + id)).slice(0, 10); }
  async link(kind, id) { return id + (await this.sign(kind + ':' + id)).slice(0, 32); }
  async open(kind, t) {
    if (!/^[0-9a-f]{64}$/.test(t)) return '';
    const id = t.slice(0, 32);
    return same(t, await this.link(kind, id)) ? id : '';
  }

  async count(key, more) {
    const n = ((await this.store.get(key)) || 0) + (more || 0);
    if (more) await this.store.put(key, n);
    return n;
  }

  async fetch(request) {
    const path = new URL(request.url).pathname.slice(1);
    const b = await request.json();
    const out = await this[{ room: 'room', add: 'add', zip: 'zip', confirm: 'confirm', stop: 'stop', list: 'list' }[path]](b);
    return Response.json(out);
  }

  // The limits. The visitor's address is kept only as a signed mark, for a day.
  async room({ ip, now }) {
    const mark = (await this.sign('ip:' + ip)).slice(0, 16);
    const kIp = 'rl:' + new Date(now).toISOString().slice(0, 13) + ':' + mark;
    const kDay = 'rl:' + new Date(now).toISOString().slice(0, 10);
    if (await this.count(kIp) >= LIMITS.ipHour || await this.count(kDay) >= LIMITS.allDay) return { ok: false };
    await this.count(kIp, 1);
    await this.count(kDay, 1);
    return { ok: true };
  }

  async add({ email, lang, page, ref, tags, now }) {
    const id = await this.id(email);
    const code = await this.code(id);
    const old = await this.store.get('sub:' + id);
    if (!old || old.status === 'out') {
      const sub = { email, lang, page, status: 'new', at: now, terms: TERMS, code, ...tags };
      if (ref && ref !== code) sub.ref = ref;
      await this.store.put('sub:' + id, sub);
    }
    if (!(await this.store.getAlarm())) await this.store.setAlarm(now + HOUR);
    const mail = Boolean(this.env.RESEND_KEY) && await this.count('mail:' + new Date(now).toISOString().slice(0, 10)) < MAIL_DAY;
    // A letter that did not go out stays owed: the alarm sends it later.
    if (mail) await this.ask(id, now).catch((e) => console.error('news mail', e && e.message));
    return { code, mail, t: await this.link('zip', id) };
  }

  // Said once: the key comes with every signup of this address, so a later one must not overwrite it.
  async zip({ t, zip }) {
    const id = await this.open('zip', t);
    const sub = id && await this.store.get('sub:' + id);
    if (!sub || sub.status === 'out') return { ok: false };
    if (!sub.zip) await this.store.put('sub:' + id, { ...sub, zip });
    return { ok: true };
  }

  // The confirmation letter. A second one for the same address no sooner than a day later.
  async ask(id, now) {
    const sub = await this.store.get('sub:' + id);
    if (!this.env.RESEND_KEY || !sub || sub.status !== 'new' || (sub.asked && now - sub.asked < DAY)) return false;
    const kMail = 'mail:' + new Date(now).toISOString().slice(0, 10);
    if (await this.count(kMail) >= MAIL_DAY) return false;
    await this.count(kMail, 1);
    const base = SITE_URL + (sub.lang === 'en' ? '' : '/' + sub.lang) + '/newsletter/letter/';
    const { subject, text, html } = MAIL(sub.lang, base + '#yes=' + await this.link('yes', id), base + '#stop=' + await this.link('stop', id));
    const r = await this.fetcher('https://api.resend.com/emails', {
      method: 'POST',
      headers: { authorization: 'Bearer ' + this.env.RESEND_KEY, 'content-type': 'application/json' },
      body: JSON.stringify({ from: this.env.NEWS_FROM, to: [sub.email], reply_to: this.env.NEWS_REPLY_TO, subject, text, html }),
    });
    if (!r.ok) throw new Error('sender answered ' + r.status);
    const fresh = await this.store.get('sub:' + id); // the person may have left while the letter was on its way
    if (fresh && fresh.status === 'new') await this.store.put('sub:' + id, { ...fresh, asked: now });
    return true;
  }

  async confirm({ t, now }) {
    const id = await this.open('yes', t);
    const sub = id && await this.store.get('sub:' + id);
    if (!sub || sub.status === 'out') return { ok: false };
    if (sub.status === 'new') await this.store.put('sub:' + id, { ...sub, status: 'in', confirmed: now });
    return { ok: true, code: sub.code };
  }

  // Leaving always works, also twice. The address is erased; only the mark that this person left stays.
  async stop({ t, now }) {
    const id = await this.open('stop', t);
    if (!id) return { ok: false };
    const sub = await this.store.get('sub:' + id);
    if (sub && sub.status !== 'out') await this.store.put('sub:' + id, { status: 'out', at: sub.at, left: now });
    return { ok: true };
  }

  // Confirmed people and those who wait, a page at a time, with each one's own unsubscribe link and the number of
  // friends who came by their link and confirmed.
  async list({ after }) {
    const all = await this.store.list({ prefix: 'sub:' });
    const friends = {}, totals = { new: 0, in: 0, out: 0 }, rows = [];
    for (const s of all.values()) {
      totals[s.status] += 1;
      if (s.status === 'in' && s.ref) friends[s.ref] = (friends[s.ref] || 0) + 1;
    }
    let next = '';
    for (const [k, s] of all) {
      const id = k.slice(4);
      if (s.status === 'out' || (after && id <= after)) continue;
      if (rows.length === PAGE) { next = rows[PAGE - 1].id; break; }
      const base = SITE_URL + (s.lang === 'en' ? '' : '/' + s.lang) + '/newsletter/letter/#stop=';
      const stop = await this.link('stop', id);
      rows.push({ id, ...s, near: s.zip ? HOME.test(s.zip) && !NOT_HOME.test(s.zip) : null, friends: friends[s.code] || 0, stop: base + stop, stop_post: SITE_URL + '/api/news/stop?t=' + stop });
    }
    return { ok: true, totals, next, subscribers: rows };
  }

  // Every hour while there is something to do: letters that are still owed, addresses nobody confirmed, old counters.
  async alarm() {
    const now = Date.now();
    const day = new Date(now - DAY).toISOString().slice(0, 13);
    for (const prefix of ['rl:', 'mail:']) {
      for (const k of (await this.store.list({ prefix })).keys()) if (k.slice(prefix.length) < day.slice(0, 10)) await this.store.delete(k);
    }
    let waiting = false;
    for (const [k, s] of await this.store.list({ prefix: 'sub:' })) {
      if (s.status !== 'new') continue;
      if (s.asked && now - s.asked > KEEP_UNCONFIRMED) { await this.store.delete(k); continue; }
      waiting = true;
      if (this.env.RESEND_KEY && !s.asked) {
        try { if (!(await this.ask(k.slice(4), now))) break; } catch (e) { console.error('news mail', e && e.message); break; }
      }
    }
    const busy = waiting || (await this.store.list({ prefix: 'rl:' })).size > 0;
    if (busy) await this.store.setAlarm(now + HOUR);
  }
}

async function call(env, path, body) {
  const list = env.NEWS.get(env.NEWS.idFromName('list'));
  const r = await list.fetch('https://news/' + path, { method: 'POST', body: JSON.stringify(body) });
  if (!r.ok) throw new Error('news ' + path + ' ' + r.status);
  return r.json();
}

// human(token, ip) is the Turnstile check of index.js.
export async function handleNews(request, env, human, now) {
  const url = new URL(request.url);
  if (url.pathname !== '/api/news' && !url.pathname.startsWith('/api/news/')) return null;
  if (!env.NEWS) return json(503, { ok: false, error: 'not_configured' });
  const path = url.pathname.slice('/api/news/'.length);

  if (path === 'list' && request.method === 'GET') {
    const key = env.LEADS_PULL_KEY;
    if (!key || request.headers.get('authorization') !== 'Bearer ' + key) return json(401, { ok: false });
    return json(200, await call(env, 'list', { after: url.searchParams.get('after') || '' }));
  }
  if (request.method !== 'POST') return json(404, { ok: false, error: 'not_found' });

  // A mail app presses Unsubscribe by itself: no origin, a form for a body.
  if (path === 'stop' && url.searchParams.has('t')) {
    const out = await call(env, 'stop', { t: url.searchParams.get('t'), now });
    return json(out.ok ? 200 : 410, out);
  }

  const allowed = (env.ALLOWED_ORIGINS || SITE_URL).split(',');
  if (!allowed.includes(request.headers.get('origin') || '')) return json(403, { ok: false, error: 'origin' });
  const raw = await request.text();
  if (raw.length > MAX_BODY) return json(413, { ok: false, error: 'too_large' });
  let b;
  try { b = JSON.parse(raw); } catch (e) { return json(400, { ok: false, error: 'json' }); }
  if (!b || typeof b !== 'object') return json(400, { ok: false, error: 'json' });

  if (path === 'confirm' || path === 'stop') {
    const out = await call(env, path, { t: String(b.t || ''), now });
    return json(out.ok ? 200 : 410, out);
  }
  if (path === 'zip') {
    if (!/^\d{5}$/.test(b.zip)) return json(422, { ok: false, error: 'zip' });
    const out = await call(env, 'zip', { t: String(b.t || ''), zip: b.zip });
    return json(out.ok ? 200 : 410, out);
  }
  if (path) return json(404, { ok: false, error: 'not_found' });

  if (b.website) return json(200, { ok: true, code: '', mail: false, t: '' }); // honeypot
  if (!env.TURNSTILE_SECRET) return json(503, { ok: false, error: 'not_configured' });
  const email = normalizeEmail(b.email);
  if (!email) return json(422, { ok: false, error: 'email' });
  const ip = request.headers.get('cf-connecting-ip') || '';
  if (!(await call(env, 'room', { ip, now })).ok) return json(429, { ok: false, error: 'limit' });
  if (!(await human(String(b.token || '').slice(0, 2100), ip))) return json(403, { ok: false, error: 'turnstile' });
  const page = String(b.page || ''), tags = {};
  for (const [k, max] of Object.entries(TAGS)) {
    const v = String(b[k] || '').replace(/[^\w .:|-]/g, '').slice(0, max);
    if (v) tags[k] = v;
  }
  const out = await call(env, 'add', {
    email, now, tags,
    lang: LANGS.includes(b.lang) ? b.lang : 'en',
    page: /^\/[\w./-]{0,199}$/.test(page) ? page : '/',
    ref: /^[0-9a-f]{10}$/.test(b.ref) ? b.ref : '',
  });
  return json(200, { ok: true, ...out });
}
