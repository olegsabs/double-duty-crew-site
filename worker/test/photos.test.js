import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';
import { cleanJpeg, MAX_PHOTO, PhotoAlbum } from '../src/photos.js';

const SITE = 'https://doubledutycrew.com';

function storage() {
  const m = new Map();
  let alarm = null;
  return {
    m,
    async get(k) { return m.get(k); },
    async put(k, v) { m.set(k, v); },
    async delete(k) { return m.delete(k); },
    async deleteAll() { m.clear(); alarm = null; },
    async getAlarm() { return alarm; },
    async setAlarm(t) { alarm = t; },
  };
}

function setup({ human = true } = {}) {
  const kv = new Map();
  const albums = new Map();
  const env = {
    TURNSTILE_SECRET: 's', LEADS_PULL_KEY: 'pull',
    LEADS: { m: kv, async get(k) { return kv.has(k) ? kv.get(k) : null; }, async put(k, v) { kv.set(k, v); } },
    PHOTOS: {
      albums,
      idFromName: (n) => n,
      get(n) {
        if (!albums.has(n)) { const s = storage(); albums.set(n, { s, o: new PhotoAlbum({ storage: s }) }); }
        return { fetch: (url, init) => albums.get(n).o.fetch(new Request(url, init)) };
      },
    },
  };
  const go = (method, path, { body, headers = {}, origin = SITE, ip = '1.2.3.4' } = {}) => handle(
    new Request(SITE + path, { method, body, headers: { origin, 'cf-connecting-ip': ip, ...headers } }),
    env, null, async () => new Response(JSON.stringify({ success: human })),
  );
  const open = async (o) => (await go('POST', '/api/photos', { body: '{"token":"t"}', ...o })).json();
  return { env, go, open };
}

const seg = (m, text) => { const d = Buffer.from(text); return Buffer.concat([Buffer.from([0xff, m, 0, d.length + 2]), d]); };
const jpeg = Buffer.concat([Buffer.from([0xff, 0xd8]), seg(0xe0, 'JFIF'), seg(0xe1, 'Exif GPS 25.98'), seg(0xfe, 'note'), seg(0xdb, 'table'), seg(0xda, 'scan'), Buffer.from([1, 2, 0xff, 0xd9])]);
const put = (go, a, n, extra = {}) => go('PUT', `/api/photos/${a.id}/${n}`, { body: jpeg, headers: { 'x-photo-key': a.key }, ...extra });

test('camera data and position are cut out, the picture stays', () => {
  const out = Buffer.from(cleanJpeg(jpeg));
  assert.ok(!out.includes('Exif') && !out.includes('note'));
  assert.ok(out.includes('JFIF') && out.includes('table') && out.includes('scan'));
  assert.deepEqual([...out.subarray(-2)], [0xff, 0xd9]);
  assert.equal(cleanJpeg(Buffer.from('<svg onload=1>')), null);
  assert.equal(cleanJpeg(jpeg.subarray(0, 12)), null);
});

test('a photo is stored, shown on a hidden page and taken back', async () => {
  const { go, open } = setup();
  const a = await open();
  assert.deepEqual(await (await put(go, a, 0)).json(), { ok: true, count: 1 });
  assert.equal((await put(go, a, 0)).status, 409);
  const page = await go('GET', '/api/photos/' + a.id);
  assert.match(page.headers.get('x-robots-tag'), /noindex/);
  assert.match(await page.text(), new RegExp(`/api/photos/${a.id}/0`));
  const pic = await go('GET', `/api/photos/${a.id}/0`);
  assert.equal(pic.headers.get('content-type'), 'image/jpeg');
  assert.ok(!Buffer.from(await pic.arrayBuffer()).includes('Exif'));
  assert.equal((await (await go('DELETE', `/api/photos/${a.id}/0`, { headers: { 'x-photo-key': a.key } })).json()).count, 0);
  assert.equal((await go('GET', `/api/photos/${a.id}/0`)).status, 404);
});

test('no album without the check, from another site, or past the hourly limit', async () => {
  assert.equal((await setup({ human: false }).go('POST', '/api/photos', { body: '{"token":"t"}' })).status, 403);
  const { go, open } = setup();
  assert.equal((await go('POST', '/api/photos', { body: '{}', origin: 'https://evil.example' })).status, 403);
  for (let i = 0; i < 4; i++) assert.ok((await open()).ok);
  assert.equal((await open()).error, 'limit');
  assert.ok((await open({ ip: '5.6.7.8' })).ok);
});

test('a made-up id creates nothing, and only the key can write', async () => {
  const { env, go, open } = setup();
  assert.equal((await go('GET', '/api/photos/' + 'a'.repeat(64))).status, 404);
  assert.equal(env.PHOTOS.albums.size, 0);
  const a = await open();
  assert.equal((await put(go, { id: a.id, key: 'x' }, 0)).status, 403);
  assert.equal((await go('DELETE', `/api/photos/${a.id}/0`)).status, 403);
  assert.equal((await put(go, a, 6)).status, 404);
});

test('only JPEG up to the size limit, and an album has a limit of writes', async () => {
  const { go, open } = setup();
  const a = await open();
  assert.equal((await put(go, a, 0, { body: 'hello' })).status, 415);
  assert.equal((await put(go, a, 0, { body: Buffer.alloc(MAX_PHOTO + 1) })).status, 413);
  for (let i = 0; i < 20; i++) {
    assert.equal((await put(go, a, 1)).status, 200);
    await go('DELETE', `/api/photos/${a.id}/1`, { headers: { 'x-photo-key': a.key } });
  }
  assert.equal((await put(go, a, 1)).status, 429);
});

test('the lead starts with the photo link, and the album then lives 90 days', async () => {
  const { env, go, open } = setup();
  const a = await open();
  await put(go, a, 0); await put(go, a, 1);
  const { s, o } = env.PHOTOS.albums.get(a.id);
  const days = async () => Math.round(((await s.getAlarm()) - Date.now()) / 864e5);
  assert.equal(await days(), 14);
  const lead = { phone: '3055552671', service: 'TV mounting', details: 'x'.repeat(600), token: 't', photos: { id: a.id, key: a.key } };
  const { id } = await (await go('POST', '/api/lead', { body: JSON.stringify(lead) })).json();
  const saved = JSON.parse(env.LEADS.m.get('lead:' + id)).lead;
  assert.ok(saved.details.startsWith(`Photos (2): ${SITE}/api/photos/${a.id}\n`));
  assert.equal(saved.photos.count, 2);
  assert.equal(await days(), 90);
  await o.alarm();
  assert.equal(s.m.size, 0);
});

test('a lead is saved when its photos are broken, forged or the store is down', async () => {
  const { env, go, open } = setup();
  const a = await open();
  const lead = (photos, ip) => go('POST', '/api/lead', { ip, body: JSON.stringify({ phone: '3055552671', details: 'wall', token: 't', photos }) });
  assert.equal(JSON.parse(env.LEADS.m.get('lead:' + (await (await lead({ id: a.id, key: 'no' }, '1')).json()).id)).lead.details, 'wall');
  assert.equal((await lead('junk', '2')).status, 200);
  env.PHOTOS.get = () => { throw new Error('down'); };
  assert.equal((await lead({ id: a.id, key: a.key }, '3')).status, 200);
});

test('a wall album has 16 places and a crop for each photo, a job album does not', async () => {
  const { env, go, open } = setup();
  const job = await open();
  const wall = await open({ body: '{"token":"t","kind":"wall"}' });
  assert.deepEqual([job.max, wall.max], [6, 16]);
  for (const n of [15, 2, 10]) assert.equal((await put(go, wall, n)).status, 200);
  assert.equal((await put(go, wall, 16)).status, 404);
  assert.deepEqual(await env.PHOTOS.albums.get(wall.id).s.get('slots'), [2, 10, 15]);
  const item = { slot: 10, frame: 4, size: 'M', x: 0.4, y: 0.55, zoom: 1.25 };
  const meta = (a, body, key = a.key) => go('PUT', `/api/photos/${a.id}/meta`, { body: typeof body === 'string' ? body : JSON.stringify(body), headers: { 'x-photo-key': key } });
  assert.equal((await meta(wall, { items: [{ ...item, note: '<script>' }] })).status, 200);
  const html = await (await go('GET', '/api/photos/' + wall.id)).text();
  assert.match(html, /Frame 4, size M\. Crop center 40% from the left, 55% from the top, zoom 1\.25/);
  assert.ok(!html.includes('<script>'));
  for (const [wide, says] of [[true, 'on its side'], [false, 'upright']]) {
    assert.equal((await meta(wall, { items: [{ ...item, wide }] })).status, 200);
    assert.match(await (await go('GET', '/api/photos/' + wall.id)).text(), new RegExp('size M, ' + says));
  }
  assert.equal((await meta(job, { items: [item] })).status, 404);
  assert.equal((await meta(wall, { items: [item] }, 'x')).status, 403);
  for (const bad of ['no', '{}', { items: [item, item] }, { items: [{ ...item, size: '<b>' }] }, { items: [{ ...item, x: 2 }] }, { items: [{ ...item, wide: 'yes' }] }, { items: [null] }]) assert.equal((await meta(wall, bad)).status, 400);
  assert.equal((await meta(wall, ' '.repeat(5000))).status, 413);
  assert.equal((await go('GET', `/api/photos/${wall.id}/meta`)).status, 404);
});

test('a wall album takes 40 writes and an unused one is deleted after 14 days', async () => {
  const { env, go, open } = setup();
  const a = await open({ body: '{"token":"t","kind":"wall"}' });
  assert.equal(Math.round(((await env.PHOTOS.albums.get(a.id).s.getAlarm()) - Date.now()) / 864e5), 14);
  for (let i = 0; i < 40; i++) {
    assert.equal((await put(go, a, 0)).status, 200);
    await go('DELETE', `/api/photos/${a.id}/0`, { headers: { 'x-photo-key': a.key } });
  }
  assert.equal((await put(go, a, 0)).status, 429);
});
