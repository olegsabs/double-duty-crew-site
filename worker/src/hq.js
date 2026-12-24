// The partners' shared HQ, /hq/. The crew's own machine keeps the data; this is a locked window.
// Everything stored here is AES-256-GCM ciphertext. The data key reaches a partner's phone wrapped
// by his own password (or once by his invite), so this server never sees the key or the content.
//
// PUT  /api/hq        the machine (Bearer LEADS_PULL_KEY): {box, done:[inbox keys]} or {invite}
// GET  /api/hq/in     the machine: actions of the partners that wait, ?seen=<newest key it has>
// POST /api/hq/open   {who, code}: an invite gives the wrapped data key, it is not used up yet
// POST /api/hq/join   {who, code, auth, wrapped}: the partner sets his password, invite used up
// POST /api/hq/login  {who, auth}, or {who, id, auth} with a passkey (Face ID)
// POST /api/hq/key    {id, auth, wrapped}: this partner's new passkey (session). The phone makes a
//                     secret that only this passkey can repeat (WebAuthn PRF); it is used here just
//                     like a password: a hash of one half to log in, the other half wraps the key
// GET  /api/hq/box    the sealed snapshot (session)
// POST /api/hq/act    {id, data}: one sealed action (session). `who` is taken from the session,
//                     never from the body: one partner cannot vote for the other.
// POST /api/hq/out    {all}: end this session, or every session of this partner
const WHO = /^(oleg|vova)$/;
const CODE = /^[A-Za-z0-9_-]{43}$/;           // 32 bytes, base64url
const WRAPPED = /^[A-Za-z0-9_-]{80}$/;        // 12 nonce + 32 key + 16 tag
const BOX = /^[A-Za-z0-9_-]{40,}$/;
const ACT = /^[A-Za-z0-9_-]{16,40}$/;
const INKEY = /^hq:in:\d{13}-(oleg|vova)-[A-Za-z0-9_-]{16,40}$/;
const PASSKEY = /^[0-9a-f]{64}$/;             // sha-256 of the passkey's id
const MAX_KEYS = 6;
const NEWEST = 'hq:newest';
const MAX_BOX = 1_000_000;
const MAX_ACT = 12_000;
const DAY = 86400;
const SESSION = 90 * DAY;
const INVITE = 7 * DAY;
// wrong passwords: per address in 15 minutes, per partner in a day. Both stop at the limit
// without writing, so guessing cannot use up the store's daily writes either.
const WRONG_IP = 8;
const WRONG_DAY = 60;
const ACTS_DAY = 200;

const reply = (status, body, headers = {}) => new Response(JSON.stringify(body), {
  status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers },
});
const no = (status, error) => reply(status, { ok: false, error });

async function sha(text) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
function random() {
  const b = crypto.getRandomValues(new Uint8Array(32));
  return btoa(String.fromCharCode(...b)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
async function body(request, max) {
  const text = await request.text();
  if (text.length > max) return null;
  try {
    const v = JSON.parse(text);
    return v && typeof v === 'object' && !Array.isArray(v) ? v : null;
  } catch (e) { return null; }
}
const load = async (env, key) => JSON.parse((await env.LEADS.get(key)) || 'null');
// A counter or a hint. The store takes one write a second per key: what matters is saved already.
async function hint(env, key, value, options) {
  try { await env.LEADS.put(key, value, options); } catch (e) { console.error('hint', String(e && e.message)); }
}
const count = async (env, key) => parseInt(await env.LEADS.get(key), 10) || 0;
const cookie = (value, age) => 'ddc_hq=' + value + '; Path=/api/hq; Max-Age=' + age + '; HttpOnly; Secure; SameSite=Strict';

async function session(request, env) {
  const m = (request.headers.get('cookie') || '').match(/(?:^|;\s*)ddc_hq=([A-Za-z0-9_-]{43})(?:;|$)/);
  if (!m) return null;
  const key = 'hq:s:' + await sha(m[1]);
  const s = await load(env, key);
  if (!s || !WHO.test(s.who)) return null;
  const user = await load(env, 'hq:user:' + s.who);
  return user && user.gen === s.gen ? { who: s.who, key } : null;
}
async function start(env, who, gen, wrapped) {
  const token = random();
  await env.LEADS.put('hq:s:' + await sha(token), JSON.stringify({ who, gen }), { expirationTtl: SESSION });
  return reply(200, { ok: true, who, wrapped }, { 'set-cookie': cookie(token, SESSION) });
}

// One home has a whole IPv6 /64
function network(ip) {
  if (!ip.includes(':')) return ip;
  const [a, b] = ip.split('::'), head = a.split(':');
  const tail = b ? b.split(':') : [];
  return (b === undefined ? head : [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill('0'), ...tail]).slice(0, 4).join(':');
}

// `check` runs only below the limits; a miss is counted. An invite code is 32 random bytes, so it
// has no daily limit: strangers' misses must not close a partner's way back in.
async function guarded(request, env, who, now, check, daily = true) {
  const ip = await sha(network(request.headers.get('cf-connecting-ip') || 'none'));
  const byIp = 'hq:x:' + ip.slice(0, 24) + ':' + Math.floor(now / 900000);
  const byDay = 'hq:x:' + who + ':' + Math.floor(now / 86400000);
  const [a, b] = [await count(env, byIp), daily ? await count(env, byDay) : 0];
  if (a >= WRONG_IP || b >= WRONG_DAY) return no(429, 'wait');
  const good = await check();
  if (good) return good;
  if (!daily) return no(403, 'wrong');  // no count: strangers must not use up the store's writes
  await hint(env, byIp, String(a + 1), { expirationTtl: 1800 });
  await hint(env, byDay, String(b + 1), { expirationTtl: 2 * DAY });
  return no(403, 'wrong');
}

async function machine(request, env, url, now) {
  const key = env.LEADS_PULL_KEY;
  if (!key || request.headers.get('authorization') !== 'Bearer ' + key) return no(401, 'key');
  if (request.method === 'PUT' && url.pathname === '/api/hq') {
    const b = await body(request, MAX_BOX);
    if (!b) return no(400, 'body');
    if (b.invite) {
      const i = b.invite;
      if (!WHO.test(i.who) || !/^[0-9a-f]{64}$/.test(i.hash) || !WRAPPED.test(i.wrapped)) return no(400, 'invite');
      await env.LEADS.put('hq:invite:' + i.who, JSON.stringify({ hash: i.hash, wrapped: i.wrapped }), { expirationTtl: INVITE });
      return reply(200, { ok: true });
    }
    const done = b.done || [];
    if (!BOX.test(b.box) || !Array.isArray(done) || done.length > 100 || !done.every((k) => INKEY.test(k))) return no(400, 'box');
    await env.LEADS.put('hq:box', b.box);
    for (const k of done) await env.LEADS.delete(k);  // the machine has stored and applied them
    return reply(200, { ok: true });
  }
  if (request.method === 'GET' && url.pathname === '/api/hq/in') {
    // The free store allows 1,000 list calls a day: list only when something new is announced,
    // and four times an hour in case an announcement was lost.
    const newest = await env.LEADS.get(NEWEST);
    if ((!newest || newest <= (url.searchParams.get('seen') || '')) && new Date(now).getUTCMinutes() % 15) return reply(200, { ok: true, newest, items: [] });
    const { keys } = await env.LEADS.list({ prefix: 'hq:in:', limit: 100 });
    const items = [];
    for (const k of keys) {
      const v = await load(env, k.name);
      if (v) items.push({ key: k.name, ...v });
    }
    return reply(200, { ok: true, newest, items });
  }
  return no(405, 'method');
}

export async function handleHq(request, env, now = Date.now()) {
  const url = new URL(request.url);
  const path = url.pathname;
  if (path !== '/api/hq' && !path.startsWith('/api/hq/')) return null;
  if (path === '/api/hq' || path === '/api/hq/in') return machine(request, env, url, now);

  if (path === '/api/hq/box') {
    if (request.method !== 'GET') return no(405, 'method');
    const s = await session(request, env);
    if (!s) return no(401, 'login');
    return reply(200, { ok: true, who: s.who, box: await env.LEADS.get('hq:box') });
  }
  if (request.method !== 'POST') return no(405, 'method');
  const allowed = (env.ALLOWED_ORIGINS || 'https://doubledutycrew.com').split(',');
  if (!allowed.includes(request.headers.get('origin') || '')) return no(403, 'origin');
  const b = await body(request, MAX_ACT + 200);
  if (!b) return no(400, 'body');

  if (path === '/api/hq/act') {
    const s = await session(request, env);
    if (!s) return no(401, 'login');
    if (!ACT.test(b.id) || !BOX.test(b.data) || b.data.length > MAX_ACT) return no(400, 'act');
    const tally = 'hq:n:' + s.who + ':' + Math.floor(now / 86400000);
    const n = await count(env, tally);
    if (n >= ACTS_DAY) return no(429, 'wait');
    const key = 'hq:in:' + now + '-' + s.who + '-' + b.id;
    // no expiry: it waits as long as the machine is off
    await env.LEADS.put(key, JSON.stringify({ id: b.id, who: s.who, at: new Date(now).toISOString(), data: b.data }));
    await hint(env, NEWEST, key);
    await hint(env, tally, String(n + 1), { expirationTtl: 2 * DAY });
    return reply(200, { ok: true });
  }
  if (path === '/api/hq/key') {
    const s = await session(request, env);
    if (!s) return no(401, 'login');
    if (!PASSKEY.test(b.id) || !CODE.test(b.auth) || !WRAPPED.test(b.wrapped)) return no(400, 'key');
    const keys = (await load(env, 'hq:keys:' + s.who) || []).filter((k) => k.id !== b.id);
    keys.push({ id: b.id, hash: await sha(b.auth), wrapped: b.wrapped });
    await env.LEADS.put('hq:keys:' + s.who, JSON.stringify(keys.slice(-MAX_KEYS)));
    return reply(200, { ok: true });
  }
  if (path === '/api/hq/out') {
    const s = await session(request, env);
    if (!s) return no(401, 'login');
    if (b.all === true) {
      const user = await load(env, 'hq:user:' + s.who);
      await env.LEADS.put('hq:user:' + s.who, JSON.stringify({ ...user, gen: random() }));
    }
    if (b.all === true) await env.LEADS.delete('hq:keys:' + s.who);  // a stolen phone's passkey too
    await env.LEADS.delete(s.key);
    return reply(200, { ok: true }, { 'set-cookie': cookie('', 0) });
  }
  if (!WHO.test(b.who)) return no(400, 'who');
  if (path === '/api/hq/login') {
    if (!CODE.test(b.auth) || (b.id !== undefined && !PASSKEY.test(b.id))) return no(400, 'auth');
    if (b.id) return guarded(request, env, b.who, now, async () => {  // 32 random bytes: not guessable
      const k = (await load(env, 'hq:keys:' + b.who) || []).find((x) => x.id === b.id);
      const user = await load(env, 'hq:user:' + b.who);
      return k && user && k.hash === await sha(b.auth) ? start(env, b.who, user.gen, k.wrapped) : null;
    }, false);
    return guarded(request, env, b.who, now, async () => {
      const user = await load(env, 'hq:user:' + b.who);
      return user && user.hash === await sha(b.auth) ? start(env, b.who, user.gen, user.wrapped) : null;
    });
  }
  if (path === '/api/hq/open' || path === '/api/hq/join') {
    if (!CODE.test(b.code)) return no(400, 'code');
    const join = path.endsWith('join');
    if (join && (!CODE.test(b.auth) || !WRAPPED.test(b.wrapped))) return no(400, 'auth');
    return guarded(request, env, b.who, now, async () => {
      const invite = await load(env, 'hq:invite:' + b.who);
      if (!invite || invite.hash !== await sha(b.code)) return null;
      if (!join) return reply(200, { ok: true, wrapped: invite.wrapped });
      const gen = random();  // a new password ends the old sessions: a lost phone is out
      await env.LEADS.put('hq:user:' + b.who, JSON.stringify({ hash: await sha(b.auth), wrapped: b.wrapped, gen }));
      await env.LEADS.delete('hq:keys:' + b.who);
      await env.LEADS.delete('hq:invite:' + b.who);
      return start(env, b.who, gen, b.wrapped);
    }, false);
  }
  return no(404, 'path');
}
