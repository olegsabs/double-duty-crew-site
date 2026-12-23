import test from 'node:test';
import assert from 'node:assert/strict';
import { handle, normalizePhone } from '../src/index.js';

function kvStub() {
  const m = new Map();
  return {
    m,
    async get(k) { return m.has(k) ? m.get(k) : null; },
    async put(k, v) { m.set(k, v); },
    // Pages of two, in key order, like the real store's cursor.
    async list({ prefix, cursor }) {
      const all = [...m.keys()].filter((k) => k.startsWith(prefix)).sort();
      const from = cursor ? Number(cursor) : 0;
      const done = from + 2 >= all.length;
      return { keys: all.slice(from, from + 2).map((name) => ({ name })), list_complete: done, cursor: done ? undefined : String(from + 2) };
    },
  };
}

function setup({ human = true, tg = false } = {}) {
  const calls = [];
  const env = { TURNSTILE_SECRET: 's', LEADS: kvStub(), LEADS_PULL_KEY: 'pull' };
  if (tg) { env.TG_BOT_TOKEN = 't'; env.TG_CHAT_ID = '1'; }
  const fetcher = async (url, init) => {
    calls.push({ url: String(url), init });
    if (String(url).includes('siteverify')) return new Response(JSON.stringify({ success: human }));
    return new Response('{}');
  };
  return { env, fetcher, calls };
}

function post(body, { origin = 'https://doubledutycrew.com', ip = '1.2.3.4' } = {}) {
  return new Request('https://doubledutycrew.com/api/lead', {
    method: 'POST',
    headers: { origin, 'cf-connecting-ip': ip, 'content-type': 'application/json' },
    body: typeof body === 'string' ? body : JSON.stringify(body),
  });
}

const good = { phone: '(305) 555-2671', service: 'TV mounting', city: 'Aventura', when: 'This week', name: 'Ann', optin: true, token: 'tok' };

test('phone numbers are normalized or rejected', () => {
  assert.equal(normalizePhone('305-555-2671'), '+13055552671');
  assert.equal(normalizePhone('1 (305) 555 2671'), '+13055552671');
  assert.equal(normalizePhone('12345'), '');
  assert.equal(normalizePhone('055-555-2671'), '');
});

test('a good lead is saved raw and then announced', async () => {
  const { env, fetcher, calls } = setup({ tg: true });
  const r = await handle(post(good), env, null, fetcher);
  const out = await r.json();
  assert.equal(r.status, 200);
  const saved = JSON.parse(env.LEADS.m.get('lead:' + out.id));
  assert.equal(saved.lead.phone, '+13055552671');
  assert.equal(saved.lead.optin, true);
  assert.equal(saved.raw, JSON.stringify(good));
  const tg = calls.find((c) => c.url.includes('api.telegram.org'));
  assert.ok(tg && JSON.parse(tg.init.body).text.includes('+13055552671'));
});

test('a lead is kept even when the notice fails', async () => {
  const { env } = setup({ tg: true });
  const fetcher = async (url) => {
    if (String(url).includes('siteverify')) return new Response(JSON.stringify({ success: true }));
    throw new Error('telegram down');
  };
  const r = await handle(post(good), env, null, fetcher);
  assert.equal(r.status, 200);
  assert.equal([...env.LEADS.m.keys()].filter((k) => k.startsWith('lead:')).length, 1);
});

test('a failed Turnstile check saves nothing', async () => {
  const { env, fetcher } = setup({ human: false });
  const r = await handle(post(good), env, null, fetcher);
  assert.equal(r.status, 403);
  assert.equal(env.LEADS.m.size, 0);
});

test('other origins, bad phones and oversized bodies are refused', async () => {
  const { env, fetcher } = setup();
  assert.equal((await handle(post(good, { origin: 'https://evil.example' }), env, null, fetcher)).status, 403);
  assert.equal((await handle(post({ ...good, phone: '123' }), env, null, fetcher)).status, 422);
  assert.equal((await handle(post('x'.repeat(7000)), env, null, fetcher)).status, 413);
  assert.equal(env.LEADS.m.size, 0);
});

test('the honeypot answers ok and saves nothing', async () => {
  const { env, fetcher, calls } = setup();
  const r = await handle(post({ ...good, website: 'http://spam' }), env, null, fetcher);
  assert.equal(r.status, 200);
  assert.equal(env.LEADS.m.size, 0);
  assert.equal(calls.length, 0);
});

test('one address gets five leads an hour, one phone three a day', async () => {
  const a = setup();
  for (let i = 0; i < 5; i++) {
    const r = await handle(post({ ...good, phone: '305555267' + i }), a.env, null, a.fetcher);
    assert.equal(r.status, 200);
  }
  assert.equal((await handle(post({ ...good, phone: '3055552679' }), a.env, null, a.fetcher)).status, 429);

  const b = setup();
  for (let i = 0; i < 3; i++) {
    assert.equal((await handle(post(good, { ip: '9.9.9.' + i }), b.env, null, b.fetcher)).status, 200);
  }
  assert.equal((await handle(post(good, { ip: '9.9.9.9' }), b.env, null, b.fetcher)).status, 429);
});

test('a limited request never reaches Turnstile', async () => {
  const { env, fetcher, calls } = setup();
  env.LEADS.m.set('rl:all:' + new Date().toISOString().slice(0, 10), '200');
  assert.equal((await handle(post(good), env, null, fetcher)).status, 429);
  assert.equal(calls.length, 0);
});

test('saved leads are listed only with the pull key', async () => {
  const { env, fetcher } = setup();
  await handle(post(good), env, null, fetcher);
  const url = 'https://doubledutycrew.com/api/leads';
  assert.equal((await handle(new Request(url), env, null, fetcher)).status, 401);
  const r = await handle(new Request(url, { headers: { authorization: 'Bearer pull' } }), env, null, fetcher);
  const out = await r.json();
  assert.equal(out.leads.length, 1);
  assert.equal(out.leads[0].lead.city, 'Aventura');
});

test('nothing is accepted until the secret and the store exist', async () => {
  const r = await handle(post(good), {}, null, async () => new Response('{}'));
  assert.equal(r.status, 503);
});

test('the pull walks past the first page of keys', async () => {
  const { env, fetcher } = setup();
  for (let i = 1; i <= 5; i++) env.LEADS.m.set('lead:2026010100000000' + i + '-x', JSON.stringify({ lead: { id: i } }));
  const url = 'https://doubledutycrew.com/api/leads?after=20260101000000003-x';
  const r = await handle(new Request(url, { headers: { authorization: 'Bearer pull' } }), env, null, fetcher);
  assert.deepEqual((await r.json()).leads.map((l) => l.lead.id), [4, 5]);
});

test('a pull with nothing new does not list the store, and a new lead is seen at once', async () => {
  const { env, fetcher } = setup();
  let lists = 0;
  const real = env.LEADS.list;
  env.LEADS.list = (o) => { lists += 1; return real(o); };
  const at = (min) => new Date(Date.UTC(2026, 11, 23, 12, min));
  const pull = async (after, min) => (await (await handle(new Request('https://doubledutycrew.com/api/leads?after=' + after, { headers: { authorization: 'Bearer pull' } }), env, null, fetcher, at(min))).json()).leads;
  env.LEADS.m.set('lead:20260101000000001-x', JSON.stringify({ lead: { id: '20260101000000001-x' } }));
  // An old lead without the hint: listed once, then the hint is there.
  assert.equal((await pull('20260101000000001-x', 1)).length, 0);
  assert.equal(lists, 1);
  for (let m = 2; m < 15; m++) assert.equal((await pull('20260101000000001-x', m)).length, 0);
  assert.equal(lists, 1);
  const { id } = await (await handle(post(good), env, null, fetcher)).json();
  assert.deepEqual((await pull('20260101000000001-x', 14)).map((l) => l.lead.id), [id]);
  // A lead whose hint was lost comes with the quarter-hour look.
  env.LEADS.m.set('lead:9-x', JSON.stringify({ lead: { id: '9-x' } }));
  assert.equal((await pull(id, 16)).length, 0);
  assert.deepEqual((await pull(id, 30)).map((l) => l.lead.id), ['9-x']);
});

test('ad click ids are saved with the lead', async () => {
  const { env, fetcher } = setup();
  const attr = { gclid: 'G1', fbclid: 'F1', utm_source: 'google', click_at: Date.now() - 1000, junk: 'x' };
  const r = await handle(post({ ...good, attr }), env, null, fetcher);
  const out = await r.json();
  const saved = JSON.parse(env.LEADS.m.get('lead:' + out.id));
  assert.equal(saved.lead.attr.gclid, 'G1');
  assert.equal(saved.lead.attr.fbclid, 'F1');
  assert.equal(saved.lead.attr.utm_source, 'google');
  assert.equal(saved.lead.attr.click_at, attr.click_at);
  assert.equal(saved.lead.attr.junk, undefined);
});

test('no Meta call while the Pixel is not configured', async () => {
  const { env, fetcher, calls } = setup();
  await handle(post(good), env, null, fetcher);
  assert.equal(calls.filter((c) => c.url.includes('graph.facebook.com')).length, 0);
});

test('a saved lead is reported to Meta with a hashed phone and the lead id', async () => {
  const { env, fetcher, calls } = setup();
  env.META_PIXEL_ID = '999';
  env.META_CAPI_TOKEN = 'cap';
  const req = post({ ...good, page: '/services/tv-mounting/', attr: { fbclid: 'F1', click_at: 1766300000000 } });
  req.headers.set('cookie', '_fbp=fb.1.1.2; other=1');
  const r = await handle(req, env, null, fetcher);
  const out = await r.json();
  const call = calls.find((c) => c.url.includes('graph.facebook.com'));
  assert.ok(call.url.includes('/999/events?access_token=cap'));
  const ev = JSON.parse(call.init.body).data[0];
  assert.equal(ev.event_name, 'Lead');
  assert.equal(ev.event_id, out.id);
  assert.equal(ev.event_source_url, 'https://doubledutycrew.com/services/tv-mounting/');
  // sha256("13055552671")
  const { createHash } = await import('node:crypto');
  assert.deepEqual(ev.user_data.ph, [createHash('sha256').update('13055552671').digest('hex')]);
  assert.equal(ev.user_data.fbp, 'fb.1.1.2');
  assert.equal(ev.user_data.fbc, 'fb.1.1766300000000.F1');
  assert.ok(!call.init.body.includes('5552671"'), 'raw phone never sent');
});

test('a lead is kept when the Meta call fails', async () => {
  const { env } = setup();
  env.META_PIXEL_ID = '999';
  env.META_CAPI_TOKEN = 'cap';
  const fetcher = async (url) => {
    if (String(url).includes('siteverify')) return new Response(JSON.stringify({ success: true }));
    throw new Error('meta down');
  };
  const r = await handle(post(good), env, null, fetcher);
  assert.equal(r.status, 200);
  assert.equal([...env.LEADS.m.keys()].filter((k) => k.startsWith('lead:')).length, 1);
});
