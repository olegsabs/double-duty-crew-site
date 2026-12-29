// Lead intake for doubledutycrew.com.
// POST /api/lead   the site form: Turnstile check, limits, raw save to KV, then a notice to the crew.
// /api/photos*     photos a visitor sends from the page, see photos.js.
// /api/pay*        card payment with a tip, see pay.js.
// /api/news*      the newsletter's list, see news.js.
// /api/puzzle     the counter of the 3D puzzles, see puzzle.js.
// /api/money       the crew's sealed money snapshot, see money.js.
// /api/hq*         the partners' shared HQ, sealed, behind their own passwords, see hq.js.
// GET  /api/leads  the crew's own machine pulls saved leads (Bearer LEADS_PULL_KEY).
// When META_PIXEL_ID and META_CAPI_TOKEN are set, a saved lead is also reported to Meta's
// Conversions API as a Lead (phone hashed), with the lead id as the event id the browser Pixel uses.
//
// Order matters: a lead is acknowledged to the visitor only after it is written to KV.
// The notice is best effort; a lead that was saved is never lost because a notice failed.

import { handleHq } from './hq.js';
import { handleMoney } from './money.js';
import { handleNews } from './news.js';
import { handlePay } from './pay.js';
import { claimPhotos, handlePhotos } from './photos.js';
import { handlePuzzle } from './puzzle.js';

export { NewsList } from './news.js';
export { PhotoAlbum } from './photos.js';
export { PuzzleCount } from './puzzle.js';

const VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify';
const MAX_BODY = 6000;
const LIMITS = { ipHour: 5, phoneDay: 3, allDay: 200 };
const FIELDS = { service: 80, city: 60, when: 60, details: 600, building: 80, name: 60, lang: 5, page: 200 };
const ATTR = { gclid: 200, gbraid: 200, wbraid: 200, fbclid: 200, utm_source: 80, utm_medium: 80, utm_campaign: 120, utm_term: 120, utm_content: 120 };
const SITE_URL = 'https://doubledutycrew.com';

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });
}

// US numbers only: ten digits, optional leading 1. Returns E.164 or ''.
export function normalizePhone(raw) {
  const d = String(raw || '').replace(/\D/g, '');
  const ten = d.length === 11 && d[0] === '1' ? d.slice(1) : d;
  if (ten.length !== 10 || !/^[2-9]\d{2}[2-9]\d{6}$/.test(ten)) return '';
  return '+1' + ten;
}

function clean(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max);
}

async function bump(kv, key, ttl) {
  const n = (parseInt(await kv.get(key), 10) || 0) + 1;
  await kv.put(key, String(n), { expirationTtl: ttl });
  return n;
}

async function count(kv, key) {
  return parseInt(await kv.get(key), 10) || 0;
}

async function verifyTurnstile(env, token, ip, fetcher) {
  const body = new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token });
  if (ip) body.set('remoteip', ip);
  const r = await fetcher(VERIFY_URL, { method: 'POST', body });
  if (!r.ok) return false;
  const out = await r.json();
  return out.success === true;
}

function noticeText(lead) {
  const rows = [
    'New site lead',
    lead.service + ' / ' + lead.city + (lead.building ? ', ' + lead.building : ''),
    lead.when,
  ];
  if (lead.details) rows.push(lead.details);
  rows.push((lead.name || 'No name') + ' ' + lead.phone);
  rows.push('Texts and calls: ' + (lead.optin ? 'agreed' : 'NOT agreed, reply by text only if they wrote first'));
  return rows.join('\n');
}

async function notify(env, lead, fetcher) {
  if (!env.TG_BOT_TOKEN || !env.TG_CHAT_ID) return;
  await fetcher('https://api.telegram.org/bot' + env.TG_BOT_TOKEN + '/sendMessage', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: env.TG_CHAT_ID, text: noticeText(lead), disable_web_page_preview: true }),
  });
}

async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function cookie(request, name) {
  const all = request.headers.get('cookie') || '';
  const m = all.match(new RegExp('(?:^|;\\s*)' + name + '=([^;]*)'));
  return m ? decodeURIComponent(m[1]).slice(0, 300) : '';
}

// Meta Conversions API: one Lead per saved lead. Best effort; never blocks or loses the lead.
export async function metaEvent(env, lead, request, fetcher) {
  if (!env.META_PIXEL_ID || !env.META_CAPI_TOKEN) return null;
  const user = { ph: [await sha256(lead.phone.replace(/\D/g, ''))] };
  const ip = request.headers.get('cf-connecting-ip');
  const ua = request.headers.get('user-agent');
  if (ip) user.client_ip_address = ip;
  if (ua) user.client_user_agent = ua.slice(0, 400);
  const fbp = cookie(request, '_fbp');
  let fbc = cookie(request, '_fbc');
  if (!fbc && lead.attr.fbclid) fbc = 'fb.1.' + (lead.attr.click_at || Date.parse(lead.at)) + '.' + lead.attr.fbclid;
  if (fbp) user.fbp = fbp;
  if (fbc) user.fbc = fbc;
  const event = {
    event_name: 'Lead',
    event_time: Math.floor(Date.parse(lead.at) / 1000),
    event_id: lead.id,
    action_source: 'website',
    event_source_url: SITE_URL + (lead.page.startsWith('/') ? lead.page : '/'),
    user_data: user,
    custom_data: { content_category: lead.service },
  };
  const body = { data: [event] };
  if (env.META_TEST_EVENT_CODE) body.test_event_code = env.META_TEST_EVENT_CODE;
  const version = env.META_GRAPH_VERSION || 'v24.0';
  const url = 'https://graph.facebook.com/' + version + '/' + env.META_PIXEL_ID + '/events?access_token=' + encodeURIComponent(env.META_CAPI_TOKEN);
  return fetcher(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
}

async function postLead(request, env, ctx, fetcher) {
  if (!env.TURNSTILE_SECRET || !env.LEADS) return json(503, { ok: false, error: 'not_configured' });

  const origin = request.headers.get('origin') || '';
  const allowed = (env.ALLOWED_ORIGINS || 'https://doubledutycrew.com').split(',');
  if (!allowed.includes(origin)) return json(403, { ok: false, error: 'origin' });

  const rawText = await request.text();
  if (rawText.length > MAX_BODY) return json(413, { ok: false, error: 'too_large' });
  let body;
  try { body = JSON.parse(rawText); } catch (e) { return json(400, { ok: false, error: 'json' }); }
  if (!body || typeof body !== 'object') return json(400, { ok: false, error: 'json' });

  // Honeypot: a real visitor never sees this field. Answer as if all went well.
  if (clean(body.website, 50)) return json(200, { ok: true });

  const phone = normalizePhone(body.phone);
  if (!phone) return json(422, { ok: false, error: 'phone' });

  const ip = request.headers.get('cf-connecting-ip') || '';
  const day = new Date().toISOString().slice(0, 10);
  const hour = new Date().toISOString().slice(0, 13);
  const kIp = 'rl:ip:' + ip + ':' + hour;
  const kPhone = 'rl:ph:' + phone + ':' + day;
  const kAll = 'rl:all:' + day;
  const kv = env.LEADS;
  if (await count(kv, kIp) >= LIMITS.ipHour || await count(kv, kPhone) >= LIMITS.phoneDay
      || await count(kv, kAll) >= LIMITS.allDay) {
    return json(429, { ok: false, error: 'limit' });
  }

  const human = await verifyTurnstile(env, clean(body.token, 2100), ip, fetcher);
  if (!human) return json(403, { ok: false, error: 'turnstile' });

  const lead = { phone, optin: body.optin === true };
  for (const [k, max] of Object.entries(FIELDS)) lead[k] = clean(body[k], max);
  const a = body.attr && typeof body.attr === 'object' ? body.attr : {};
  lead.attr = {};
  for (const [k, max] of Object.entries(ATTR)) if (a[k]) lead.attr[k] = clean(a[k], max);
  const clickAt = Number(a.click_at);
  if (Number.isFinite(clickAt) && clickAt > 1.6e12 && clickAt < Date.now() + 864e5) lead.attr.click_at = Math.floor(clickAt);
  lead.at = new Date().toISOString();
  lead.id = lead.at.replace(/\D/g, '').slice(0, 17) + '-' + crypto.randomUUID().slice(0, 8);
  lead.country = (request.cf && request.cf.country) || '';

  // The link goes first: the crew's card shows only the beginning of the details. Photos never hold up a lead.
  try {
    const photos = await claimPhotos(env, body.photos, lead.id, SITE_URL);
    if (photos) {
      lead.photos = photos;
      lead.details = ('Photos (' + photos.count + '): ' + photos.url + '\n' + lead.details).trim();
    }
  } catch (e) { console.error('photos', e && e.message); }

  // Saved first, with the body exactly as it arrived. Kept 90 days.
  await kv.put('lead:' + lead.id, JSON.stringify({ lead, raw: rawText }), { expirationTtl: 90 * 86400 });
  // Only a hint for the pull: without it the lead shows up at the next full look.
  try { await kv.put(NEWEST, lead.id); } catch (e) { console.error('newest', e && e.message); }

  await bump(kv, kIp, 3600);
  await bump(kv, kPhone, 86400);
  await bump(kv, kAll, 86400);

  const sending = Promise.all([
    notify(env, lead, fetcher).catch(() => {}),
    metaEvent(env, lead, request, fetcher).catch(() => {}),
  ]);
  if (ctx && ctx.waitUntil) ctx.waitUntil(sending); else await sending;
  return json(200, { ok: true, id: lead.id });
}

// The free plan allows 1,000 KV list calls a day and the crew's machine asks every minute (1,440).
// So the newest lead id is kept in one key, and the store is listed only when that id is new to
// the caller, when it is unknown, or every 15 minutes as a safety net for a stale hint.
const NEWEST = 'newest:lead';

async function listLeads(request, env, now) {
  const key = env.LEADS_PULL_KEY;
  if (!key || request.headers.get('authorization') !== 'Bearer ' + key) return json(401, { ok: false });
  const after = new URL(request.url).searchParams.get('after') || '';
  const hint = await env.LEADS.get(NEWEST);
  if (after && hint !== null && hint <= after && now.getUTCMinutes() % 15) return json(200, { ok: true, leads: [] });
  // KV lists keys in order, a page at a time; walk the pages until 50 newer leads are found.
  const names = [];
  let cursor;
  let newest = '';
  do {
    const page = await env.LEADS.list({ prefix: 'lead:', limit: 1000, cursor });
    for (const k of page.keys) if (k.name > 'lead:' + after && names.length < 50) names.push(k.name);
    if (page.keys.length) newest = page.keys[page.keys.length - 1].name.slice('lead:'.length);
    cursor = page.list_complete === false ? page.cursor : undefined;
  } while (cursor && names.length < 50);
  if (!cursor && (hint === null || newest > hint)) {
    try { await env.LEADS.put(NEWEST, newest); } catch (e) { console.error('newest', e && e.message); }
  }
  const leads = [];
  for (const n of names) {
    const v = await env.LEADS.get(n);
    if (v) leads.push(JSON.parse(v));
  }
  return json(200, { ok: true, leads });
}

export async function handle(request, env, ctx, fetcher = fetch, now = new Date()) {
  const path = new URL(request.url).pathname;
  if (path === '/api/lead' && request.method === 'POST') return postLead(request, env, ctx, fetcher);
  if (path === '/api/leads' && request.method === 'GET') return listLeads(request, env, now);
  const photos = await handlePhotos(request, env, (token, ip) => verifyTurnstile(env, token, ip, fetcher));
  if (photos) return photos;
  const news = await handleNews(request, env, (token, ip) => verifyTurnstile(env, token, ip, fetcher), now.getTime());
  if (news) return news;
  const pay = await handlePay(request, env, fetcher);
  if (pay) return pay;
  const puzzle = await handlePuzzle(request, env, now.getTime());
  if (puzzle) return puzzle;
  const money = await handleMoney(request, env);
  if (money) return money;
  const hq = await handleHq(request, env, now.getTime());
  if (hq) return hq;
  return json(404, { ok: false, error: 'not_found' });
}

export default {
  async fetch(request, env, ctx) {
    try {
      return await handle(request, env, ctx);
    } catch (e) {
      console.error(new URL(request.url).pathname, String(e && e.message));
      // The visitor's browser falls back to the text-message path on any non-200.
      return json(500, { ok: false, error: 'server' });
    }
  },
};
