import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';

const URL_ = 'https://doubledutycrew.com/api/money';
const ID = 'abcdefgh12345678';
const BOX = 'x'.repeat(60);

function setup() {
  const kv = new Map();
  const env = { LEADS_PULL_KEY: 'pull', LEADS: { async get(k) { return kv.has(k) ? kv.get(k) : null; }, async put(k, v) { kv.set(k, v); } } };
  const call = (method, query = '', body, auth) => handle(new Request(URL_ + query, { method, headers: auth ? { authorization: 'Bearer ' + auth } : {}, body }), env, null);
  return { kv, env, call };
}

test('only the crew writes; the page reads back the sealed text', async () => {
  const t = setup();
  const body = JSON.stringify({ id: ID, box: BOX });
  assert.equal((await t.call('PUT', '', body)).status, 401);
  assert.equal((await t.call('PUT', '', body, 'wrong')).status, 401);
  assert.equal(t.kv.size, 0);
  assert.equal((await t.call('PUT', '', body, 'pull')).status, 200);
  const r = await t.call('GET', '?id=' + ID);
  assert.equal(r.headers.get('cache-control'), 'no-store');
  assert.deepEqual(await r.json(), { ok: true, box: BOX });
});

test('no key on the server: nobody writes', async () => {
  const t = setup();
  delete t.env.LEADS_PULL_KEY;
  assert.equal((await t.call('PUT', '', JSON.stringify({ id: ID, box: BOX }), 'undefined')).status, 401);
});

test('an unknown id and other keys of the store are not readable', async () => {
  const t = setup();
  t.kv.set('lead:1', 'secret');
  for (const id of ['', ID, 'lead:1', '../lead:1']) assert.equal((await t.call('GET', '?id=' + encodeURIComponent(id))).status, 404);
});

test('bad bodies are refused', async () => {
  const t = setup();
  for (const b of ['{', 'null', '{}', JSON.stringify({ id: 'x', box: BOX }), JSON.stringify({ id: ID, box: '<script>' })]) {
    assert.equal((await t.call('PUT', '', b, 'pull')).status, 400);
  }
  assert.equal((await t.call('PUT', '', 'a'.repeat(1_000_001), 'pull')).status, 413);
  assert.equal((await t.call('DELETE')).status, 405);
  assert.equal(t.kv.size, 0);
});
