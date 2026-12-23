import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';
import { tipCents } from '../src/pay.js';

const SITE = 'https://doubledutycrew.com';

function setup() {
  const kv = new Map();
  const sessions = new Map();
  const forms = [];
  const env = {
    LEADS_PULL_KEY: 'pull', STRIPE_KEY: 'rk',
    LEADS: {
      async get(k) { return kv.has(k) ? kv.get(k) : null; },
      async put(k, v) { kv.set(k, v); },
      async list({ prefix }) { return { keys: [...kv.keys()].filter((k) => k.startsWith(prefix)).map((name) => ({ name })), list_complete: true }; },
    },
  };
  const fetcher = async (url, init) => {
    const path = String(url).replace('https://api.stripe.com/v1/checkout/sessions', '');
    if (init.method === 'POST' && path === '') {
      const f = Object.fromEntries(new URLSearchParams(init.body));
      // Stripe's live answer of 2026-12-23: the old parameter is refused.
      if (Object.keys(f).some((k) => k.startsWith('payment_method_types'))) return Response.json({ error: { type: 'invalid_request_error' } }, { status: 400 });
      forms.push(f);
      const n = sessions.size + 1;
      const s = { id: 'cs_live_0000000000' + n, url: 'https://checkout.stripe.com/' + n, status: 'open', payment_status: 'unpaid', payment_intent: 'pi_' + n,
        metadata: { pay_id: f['metadata[pay_id]'], tip_cents: f['metadata[tip_cents]'] },
        amount_total: Number(f['line_items[0][price_data][unit_amount]']) + Number(f['line_items[1][price_data][unit_amount]'] || 0) };
      sessions.set(s.id, s);
      return Response.json(s);
    }
    const s = sessions.get(path.split('/')[1]);
    if (path.endsWith('/expire')) {
      if (s.status !== 'open') return Response.json({ error: { type: 'invalid_request_error' } }, { status: 400 });
      s.status = 'expired';
    }
    return Response.json(s);
  };
  const req = async (method, path, body, headers = {}) => {
    const r = await handle(new Request(SITE + path, { method, headers, body: body && JSON.stringify(body) }), env, null, fetcher);
    return { status: r.status, ...(await r.json()) };
  };
  const crew = (method, path, body) => req(method, path, body, { authorization: 'Bearer pull' });
  const client = (body) => req('POST', '/api/pay', body, { origin: SITE });
  const pay = (sid) => Object.assign(sessions.get(sid), { status: 'complete', payment_status: 'paid' });
  const link = async () => (await crew('POST', '/api/pay/new', { amount: 12900, title: 'Shade setup', name: 'Susan' })).id;
  return { env, sessions, forms, req, crew, client, pay, link };
}

test('tip maths: percents of the price, own amount up to the cap, nothing else', () => {
  assert.deepEqual([10, 20, 30].map((percent) => tipCents(12900, { percent })), [1290, 2580, 3870]);
  assert.equal(tipCents(12900, { cents: 0 }), 0);
  assert.equal(tipCents(12900, { cents: 1500 }), 1500);
  for (const bad of [null, {}, { percent: 15 }, { cents: -1 }, { cents: 1.5 }, { cents: '5' }, { cents: 12901 }]) assert.equal(tipCents(12900, bad), null);
});

test('only the crew makes, lists and closes links', async () => {
  const t = setup();
  for (const [m, p] of [['POST', 'new'], ['GET', 'list'], ['POST', 'void']]) assert.equal((await t.req(m, '/api/pay/' + p, m === 'POST' ? {} : undefined)).status, 401);
  for (const amount of [0, 99, 500001, 12.5, '129']) assert.equal((await t.crew('POST', '/api/pay/new', { amount, title: 'x' })).status, 422);
});

test('no Stripe key: 503, nothing is made', async () => {
  const t = setup();
  delete t.env.STRIPE_KEY;
  assert.equal((await t.crew('POST', '/api/pay/new', { amount: 100, title: 'x' })).status, 503);
});

test('the tip is its own Checkout line and the price comes from the server', async () => {
  const t = setup();
  const id = await t.link();
  const page = await t.req('GET', '/api/pay?id=' + id);
  assert.deepEqual(page.percents.map((p) => p.cents), [1290, 2580, 3870]);
  const r = await t.client({ id, amount: 1, tip: { percent: 20 } });
  assert.match(r.url, /^https:\/\/checkout\.stripe\.com/);
  const f = t.forms[0];
  assert.equal(f['line_items[0][price_data][unit_amount]'], '12900');
  assert.equal(f['line_items[1][price_data][unit_amount]'], '2580');
  assert.equal(f['line_items[1][price_data][product_data][name]'], 'Tip');
  assert.equal(f['payment_intent_data[metadata][tip_cents]'], '2580');
  assert.deepEqual([f['allowed_payment_method_types[0]'], f['allowed_payment_method_types[1]']], ['card', 'link']);
});

test('no tip: one line only', async () => {
  const t = setup();
  await t.client({ id: await t.link(), tip: { cents: 0 } });
  assert.equal(t.forms[0]['line_items[1][quantity]'], undefined);
});

test('no choice, a bad choice, another site, an unknown link: no payment page', async () => {
  const t = setup();
  const id = await t.link();
  assert.equal((await t.client({ id })).status, 422);
  assert.equal((await t.client({ id, tip: { cents: 99999 } })).status, 422);
  assert.equal((await t.req('POST', '/api/pay', { id, tip: { cents: 0 } }, { origin: 'https://evil.example' })).status, 403);
  assert.equal((await t.client({ id: 'AAAAAAAAAAAAAAAA', tip: { cents: 0 } })).status, 404);
  assert.equal(t.forms.length, 0);
});

test('a changed mind closes the first payment page', async () => {
  const t = setup();
  const id = await t.link();
  await t.client({ id, tip: { percent: 10 } });
  await t.client({ id, tip: { percent: 30 } });
  assert.deepEqual([...t.sessions.values()].map((s) => s.status), ['expired', 'open']);
});

test('a paid link cannot be paid twice, and the list shows the tip on its own', async () => {
  const t = setup();
  const id = await t.link();
  await t.client({ id, tip: { percent: 20 } });
  t.pay([...t.sessions.keys()][0]);
  const again = await t.client({ id, tip: { cents: 0 } });
  assert.deepEqual(again.paid, { total: 15480, tip: 2580 });
  assert.equal(t.forms.length, 1);
  const [row] = (await t.crew('GET', '/api/pay/list')).links;
  assert.deepEqual([row.amount, row.paid.tip, row.paid.total], [12900, 2580, 15480]);
});

test('a session of another link does not mark this one paid', async () => {
  const t = setup();
  const a = await t.link();
  const b = await t.link();
  await t.client({ id: a, tip: { cents: 0 } });
  const sid = [...t.sessions.keys()][0];
  t.pay(sid);
  assert.equal((await t.req('GET', `/api/pay?id=${b}&s=${sid}`)).paid, undefined);
  assert.ok((await t.req('GET', `/api/pay?id=${a}&s=${sid}`)).paid);
});

test('a closed link expires its payment page and takes no money', async () => {
  const t = setup();
  const id = await t.link();
  await t.client({ id, tip: { cents: 0 } });
  assert.equal((await t.crew('POST', '/api/pay/void', { id })).void, true);
  assert.equal([...t.sessions.values()][0].status, 'expired');
  assert.equal((await t.client({ id, tip: { cents: 0 } })).url, undefined);
});
