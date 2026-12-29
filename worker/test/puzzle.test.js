import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';
import { PuzzleCount, SHOW_AFTER } from '../src/puzzle.js';

function setup() {
  const m = new Map();
  const box = new PuzzleCount({ storage: { async get(k) { return structuredClone(m.get(k)); }, async put(k, v) { m.set(k, structuredClone(v)); } } });
  const env = { PUZZLE: { idFromName: () => 'count', get: () => ({ fetch: (u, i) => box.fetch(new Request(u, i)) }) } };
  let n = 0;
  const post = async (body, { origin = 'https://doubledutycrew.com', ip = 'ip' + n++, method = 'POST', at = '2026-12-29T10:00:00Z' } = {}) => {
    const r = await handle(new Request('https://doubledutycrew.com/api/puzzle', {
      method, headers: { ...(origin ? { origin } : {}), 'cf-connecting-ip': ip }, ...(method === 'POST' ? { body: typeof body === 'string' ? body : JSON.stringify(body) } : {}),
    }), env, null, async () => new Response('{}'), new Date(at));
    return { status: r.status, ...(await r.json()) };
  };
  return { m, post };
}

test('shares stay hidden until enough people have played, then they are real', async () => {
  const s = setup();
  for (let i = 1; i < SHOW_AFTER; i++) assert.deepEqual(await s.post({ id: 'tv', got: [1, 1, i % 10 < 6 ? 1 : 0] }), { status: 200, ok: true });
  const last = await s.post({ id: 'tv', got: [1, 0, 0] });
  assert.equal(last.all, 6);
  assert.deepEqual(s.m.get('n:tv'), { n: 100, all: 59, each: [100, 99, 59] });
  assert.equal((await s.post({ id: 'sofa', got: [1] })).all, undefined, 'another puzzle has its own count');
});

test('asking again does not count again', async () => {
  const s = setup();
  await s.post({ id: 'sofa', got: [1] });
  assert.equal((await s.post({ id: 'sofa', got: null })).ok, true);
  assert.equal(s.m.get('n:sofa').n, 1);
});

test('one address cannot tilt the count', async () => {
  const s = setup();
  for (let i = 0; i < 60; i++) assert.equal((await s.post({ id: 'sofa', got: [0] }, { ip: 'x' })).ok, true);
  assert.equal(s.m.get('n:sofa').n, 20);
  await s.post({ id: 'sofa', got: [0] }, { ip: 'x', at: '2026-12-29T11:00:00Z' });
  assert.equal(s.m.get('n:sofa').n, 21, 'the next hour is a new one');
});

test('anything else is refused and leaves no trace', async () => {
  const s = setup();
  for (const b of ['{', 'null', { id: 'nope', got: [1] }, { id: 'toString', got: [1] }, { id: 'tv', got: [1] }, { id: 'tv', got: [1, 2, 0] }, { id: 'tv' }, { id: 'tv', got: 'x'.repeat(300) }]) {
    assert.ok((await s.post(b)).status >= 400, JSON.stringify(b));
  }
  assert.equal((await s.post({ id: 'tv', got: [1, 1, 1] }, { origin: 'https://else.com' })).status, 403);
  assert.equal((await s.post(null, { method: 'GET' })).status, 404);
  assert.equal(s.m.size, 0);
});
