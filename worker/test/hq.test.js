import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';

const C = (c) => c.repeat(43), W = (c) => c.repeat(80), ID = (n) => 'action-0000000' + String(n).padStart(3, '0');
const hash = async (t) => Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t))).toString('hex');

function setup() {
  const kv = new Map(), lists = { n: 0 };
  const env = { LEADS_PULL_KEY: 'pull', LEADS: {
    async get(k) { return kv.has(k) ? kv.get(k) : null; },
    async put(k, v) { kv.set(k, v); },
    async delete(k) { kv.delete(k); },
    async list({ prefix, limit }) { lists.n++; return { keys: [...kv.keys()].filter((k) => k.startsWith(prefix)).sort().slice(0, limit).map((name) => ({ name })) }; },
  } };
  let now = Date.parse('2026-12-24T12:01:00Z');
  const call = (method, path, body, { auth, cookie, origin = 'https://doubledutycrew.com', ip = '1.1.1.1' } = {}) => handle(new Request('https://doubledutycrew.com/api/hq' + path, {
    method, body: body && JSON.stringify(body),
    headers: { origin, 'cf-connecting-ip': ip, ...(auth ? { authorization: 'Bearer ' + auth } : {}), ...(cookie ? { cookie } : {}) },
  }), env, null, fetch, new Date(now));
  const invite = async (who, code) => call('PUT', '', { invite: { who, hash: await hash(code), wrapped: W('i') } }, { auth: 'pull' });
  const join = async (who, code, pass) => {
    await invite(who, code);
    const r = await call('POST', '/join', { who, code, auth: pass, wrapped: W('w') });
    assert.equal(r.status, 200);
    return r.headers.get('set-cookie').split(';')[0];
  };
  return { kv, lists, env, call, invite, join, tick: (ms) => { now += ms; } };
}

test('without a session nothing is read or written', async () => {
  const t = setup();
  await t.call('PUT', '', { box: 'x'.repeat(60) }, { auth: 'pull' });
  assert.equal((await t.call('GET', '/box')).status, 401);
  assert.equal((await t.call('GET', '/box', null, { cookie: 'ddc_hq=' + C('z') })).status, 401);
  assert.equal((await t.call('POST', '/act', { id: ID(1), data: 'x'.repeat(60) })).status, 401);
  assert.equal(t.kv.size, 1);
});

test('only the machine publishes and reads the inbox', async () => {
  const t = setup();
  for (const auth of [undefined, 'wrong', 'undefined']) {
    assert.equal((await t.call('PUT', '', { box: 'x'.repeat(60) }, { auth })).status, 401);
    assert.equal((await t.call('GET', '/in', null, { auth })).status, 401);
  }
  delete t.env.LEADS_PULL_KEY;
  assert.equal((await t.call('PUT', '', { box: 'x'.repeat(60) }, { auth: 'undefined' })).status, 401);
  assert.equal(t.kv.size, 0);
});

test('an invite opens once, sets a password, and the password then works', async () => {
  const t = setup();
  await t.invite('oleg', C('a'));
  assert.equal((await (await t.call('POST', '/open', { who: 'oleg', code: C('a') })).json()).wrapped, W('i'));
  assert.equal((await t.call('POST', '/open', { who: 'vova', code: C('a') })).status, 403);
  const r = await t.call('POST', '/join', { who: 'oleg', code: C('a'), auth: C('p'), wrapped: W('w') });
  assert.match(r.headers.get('set-cookie'), /HttpOnly; Secure; SameSite=Strict/);
  assert.equal((await t.call('POST', '/join', { who: 'oleg', code: C('a'), auth: C('q'), wrapped: W('q') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('q') })).status, 403);
  const l = await t.call('POST', '/login', { who: 'oleg', auth: C('p') });
  assert.equal((await l.json()).wrapped, W('w'));
  assert.ok(![...t.kv.values()].some((v) => v.includes(C('p')) || v.includes(C('a'))), 'no password or code in the store');
});

test('who acts comes from the session, not from the body', async () => {
  const t = setup();
  const vova = await t.join('vova', C('b'), C('v'));
  assert.equal((await t.call('POST', '/act', { id: ID(1), data: 'x'.repeat(60), who: 'oleg' }, { cookie: vova })).status, 200);
  const { items } = await (await t.call('GET', '/in', null, { auth: 'pull' })).json();
  assert.equal(items.length, 1);
  assert.equal(items[0].who, 'vova');
  assert.equal(items[0].id, ID(1));
});

test('the inbox lists only on news, and a handled action goes away with the next box', async () => {
  const t = setup();
  const c = await t.join('oleg', C('a'), C('p'));
  await t.call('POST', '/act', { id: ID(1), data: 'x'.repeat(60) }, { cookie: c });
  const first = await (await t.call('GET', '/in', null, { auth: 'pull' })).json();
  assert.equal(first.newest, first.items[0].key);
  const again = await (await t.call('GET', '/in?seen=' + first.newest, null, { auth: 'pull' })).json();
  assert.deepEqual([again.items, t.lists.n], [[], 1]);
  t.tick(14 * 60000);  // 12:15, the safety list
  assert.equal((await (await t.call('GET', '/in?seen=' + first.newest, null, { auth: 'pull' })).json()).items.length, 1);
  assert.equal((await t.call('PUT', '', { box: 'y'.repeat(60), done: [first.newest] }, { auth: 'pull' })).status, 200);
  assert.ok(!t.kv.has(first.newest));
  assert.equal((await (await t.call('GET', '/box', null, { cookie: c })).json()).box, 'y'.repeat(60));
});

test('the machine can only clear the inbox, not other keys', async () => {
  const t = setup();
  t.kv.set('lead:1', 'x');
  assert.equal((await t.call('PUT', '', { box: 'y'.repeat(60), done: ['lead:1'] }, { auth: 'pull' })).status, 400);
  assert.ok(t.kv.has('lead:1'));
});

test('guessing stops, for the right password too, and costs no more writes', async () => {
  const t = setup();
  await t.join('oleg', C('a'), C('p'));
  for (let i = 0; i < 8; i++) assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('x') })).status, 403);
  const before = JSON.stringify([...t.kv]);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') })).status, 429);
  assert.equal(JSON.stringify([...t.kv]), before);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') }, { ip: '2.2.2.2' })).status, 200);
});

test('sign out everywhere and a new invite both end old sessions, the other partner stays in', async () => {
  const t = setup();
  const one = await t.join('oleg', C('a'), C('p')), vova = await t.join('vova', C('b'), C('v'));
  const two = (await t.call('POST', '/login', { who: 'oleg', auth: C('p') })).headers.get('set-cookie').split(';')[0];
  await t.call('POST', '/out', { all: true }, { cookie: one });
  for (const c of [one, two]) assert.equal((await t.call('GET', '/box', null, { cookie: c })).status, 401);
  const three = (await t.call('POST', '/login', { who: 'oleg', auth: C('p') })).headers.get('set-cookie').split(';')[0];
  assert.equal((await t.call('GET', '/box', null, { cookie: three })).status, 200);
  await t.join('oleg', C('c'), C('n'));
  assert.equal((await t.call('GET', '/box', null, { cookie: three })).status, 401);
  assert.equal((await t.call('GET', '/box', null, { cookie: vova })).status, 200);
});

test('another site cannot act, bad bodies are refused', async () => {
  const t = setup();
  const c = await t.join('oleg', C('a'), C('p'));
  assert.equal((await t.call('POST', '/act', { id: ID(1), data: 'x'.repeat(60) }, { cookie: c, origin: 'https://evil.example' })).status, 403);
  for (const b of [{}, { id: 'x', data: 'x'.repeat(60) }, { id: ID(1), data: '<b>' }, { id: ID(1), data: 'x'.repeat(12001) }]) assert.equal((await t.call('POST', '/act', b, { cookie: c })).status, 400);
  assert.equal((await t.call('DELETE', '/box')).status, 405);
  assert.equal((await t.call('POST', '/login', { who: 'nina', auth: C('p') })).status, 400);
});

test('strangers can close the password door for a day, not the way in with a new invite', async () => {
  const t = setup();
  await t.join('oleg', C('a'), C('p'));
  for (let i = 0; i < 60; i++) await t.call('POST', '/login', { who: 'oleg', auth: C('x') }, { ip: '3.3.3.' + i });
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') }, { ip: '2.2.2.2' })).status, 429);
  await t.join('oleg', C('c'), C('n'));
});

test('one IPv6 network counts as one address', async () => {
  const t = setup();
  await t.join('oleg', C('a'), C('p'));
  for (let i = 0; i < 8; i++) await t.call('POST', '/login', { who: 'oleg', auth: C('x') }, { ip: '2001:db8:1:2::' + i });
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') }, { ip: '2001:db8:1:2:9:9:9:9' })).status, 429);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') }, { ip: '2001:db8:1:3::1' })).status, 200);
});

test('a saved action is acknowledged when the store refuses a second write of the hint', async () => {
  const t = setup();
  const c = await t.join('oleg', C('a'), C('p')), put = t.env.LEADS.put;
  t.env.LEADS.put = async (k, v, o) => { if (k === 'hq:newest' || k.startsWith('hq:n:')) throw new Error('429'); return put(k, v, o); };
  assert.equal((await t.call('POST', '/act', { id: ID(1), data: 'x'.repeat(60) }, { cookie: c })).status, 200);
  assert.equal([...t.kv.keys()].filter((k) => k.startsWith('hq:in:')).length, 1);
});

test('guessing an invite writes nothing', async () => {
  const t = setup();
  await t.invite('oleg', C('a'));
  const before = JSON.stringify([...t.kv]);
  for (let i = 0; i < 30; i++) assert.equal((await t.call('POST', '/open', { who: 'oleg', code: C('x') })).status, 403);
  assert.equal(JSON.stringify([...t.kv]), before);
});

test('a passkey logs in like a password, only its own partner, until sign out everywhere', async () => {
  const t = setup(), K = 'a'.repeat(64), key = { id: K, auth: C('f'), wrapped: W('k') };
  const oleg = await t.join('oleg', C('a'), C('p'));
  await t.join('vova', C('b'), C('v'));
  assert.equal((await t.call('POST', '/key', key)).status, 401);
  assert.equal((await t.call('POST', '/key', { ...key, id: 'x' }, { cookie: oleg })).status, 400);
  assert.equal((await t.call('POST', '/key', { ...key, who: 'vova' }, { cookie: oleg })).status, 200);
  const r = await t.call('POST', '/login', { who: 'oleg', id: K, auth: C('f') });
  assert.equal((await r.json()).wrapped, W('k'));
  assert.equal((await t.call('POST', '/login', { who: 'vova', id: K, auth: C('f') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: K, auth: C('p') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: 'b'.repeat(64), auth: C('f') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('f') })).status, 403);
  assert.ok(![...t.kv.values()].some((v) => v.includes(C('f'))), 'no secret in the store');
  const cookie = r.headers.get('set-cookie').split(';')[0];
  assert.equal((await t.call('GET', '/box', null, { cookie })).status, 200);
  await t.call('POST', '/out', { all: true }, { cookie });
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: K, auth: C('f') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', auth: C('p') })).status, 200);
});

test('a new password forgets the passkeys, and only the newest six are kept', async () => {
  const t = setup(), cookie = await t.join('oleg', C('a'), C('p'));
  for (let i = 0; i < 8; i++) await t.call('POST', '/key', { id: String(i).repeat(64), auth: C('f'), wrapped: W('f') }, { cookie });
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: '1'.repeat(64), auth: C('f') })).status, 403);
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: '7'.repeat(64), auth: C('f') })).status, 200);
  await t.join('oleg', C('c'), C('q'));
  assert.equal((await t.call('POST', '/login', { who: 'oleg', id: '7'.repeat(64), auth: C('f') })).status, 403);
});
