import test from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/index.js';
import { MAIL_DAY, NewsList, normalizeEmail } from '../src/news.js';

function setup({ human = true, key = '', sender = 200 } = {}) {
  const m = new Map(), letters = [];
  let alarm = null;
  const storage = {
    async get(k) { return structuredClone(m.get(k)); },
    async put(k, v) { m.set(k, structuredClone(v)); },
    async delete(k) { m.delete(k); },
    async list({ prefix }) { return new Map([...m].filter(([k]) => k.startsWith(prefix)).sort(([a], [b]) => (a < b ? -1 : 1))); },
    async getAlarm() { return alarm; },
    async setAlarm(t) { alarm = t; },
  };
  const env = { TURNSTILE_SECRET: 's', LEADS_PULL_KEY: 'pull', RESEND_KEY: key, NEWS_FROM: 'a@b.co', NEWS_REPLY_TO: 'c@d.co' };
  const mailer = async (url, init) => { if (sender === 200) letters.push(JSON.parse(init.body)); return new Response('{}', { status: sender }); };
  const list = new NewsList({ storage }, env, mailer);
  env.NEWS = { idFromName: () => 'list', get: () => ({ fetch: (u, i) => list.fetch(new Request(u, i)) }) };
  const fetcher = async () => new Response(JSON.stringify({ success: human }));
  let n = 0;
  const post = async (path, body, { origin = 'https://doubledutycrew.com', ip = '1.1.1.' + n++, at } = {}) => {
    const r = await handle(new Request('https://doubledutycrew.com/api/news' + path, {
      method: 'POST', headers: { ...(origin ? { origin } : {}), 'cf-connecting-ip': ip }, body: typeof body === 'string' ? body : JSON.stringify(body),
    }), env, null, fetcher, at ? new Date(at) : new Date());
    return { status: r.status, ...(await r.json()) };
  };
  const people = async (after = '') => (await handle(new Request('https://doubledutycrew.com/api/news/list?after=' + after, { headers: { authorization: 'Bearer pull' } }), env, null, fetcher)).json();
  const subs = () => [...m].filter(([k]) => k.startsWith('sub:')).map(([, v]) => v);
  return { env, list, m, letters, post, people, subs, setSender: (s) => { sender = s; } };
}
const token = (letter, kind) => letter.text.match(new RegExp('#' + kind + '=([0-9a-f]+)'))[1];

test('addresses are normalized or refused', () => {
  assert.equal(normalizeEmail('  Ann.B+x@Example.COM '), 'ann.b+x@example.com');
  for (const bad of ['', 'ann', 'ann@x', 'a b@x.co', 'a@x..co', '<a@x.co>', 'a@x.co,b@x.co', 'a@-x.co', 'x'.repeat(65) + '@x.co']) assert.equal(normalizeEmail(bad), '', bad);
});

test('without a sender the address is saved and the page is told that no letter went out', async () => {
  const s = setup();
  const r = await s.post('', { email: 'ann@x.co', token: 't', lang: 'uk', page: '/uk/newsletter/' });
  assert.equal(r.status, 200);
  assert.equal(r.mail, false);
  assert.match(r.code, /^[0-9a-f]{10}$/);
  const { totals, subscribers } = await s.people();
  assert.deepEqual(totals, { new: 1, in: 0, out: 0 });
  assert.equal(subscribers[0].email, 'ann@x.co');
  assert.equal(subscribers[0].lang, 'uk');
  assert.equal(subscribers[0].page, '/uk/newsletter/');
});

test('nothing is saved from a robot, a foreign page, a bad address or a filled trap', async () => {
  const s = setup({ human: false });
  assert.equal((await s.post('', { email: 'ann@x.co', token: 't' })).status, 403);
  assert.equal((await s.post('', { email: 'ann@x.co' }, { origin: 'https://evil.example' })).status, 403);
  assert.equal((await s.post('', { email: 'ann@' })).status, 422);
  assert.equal((await s.post('', { email: 'ann@x.co', website: 'x' })).status, 200);
  assert.equal((await s.post('', 'nope')).status, 400);
  assert.equal((await s.post('', 'x'.repeat(5000))).status, 413);
  assert.equal(s.subs().length, 0);
});

test('one address asks at most six times an hour', async () => {
  const s = setup();
  for (let i = 0; i < 6; i++) assert.equal((await s.post('', { email: `a${i}@x.co` }, { ip: '9.9.9.9' })).status, 200);
  assert.equal((await s.post('', { email: 'a7@x.co' }, { ip: '9.9.9.9' })).status, 429);
  assert.ok(![...s.m.keys()].join().includes('9.9.9.9'), 'the visitor\'s address itself is not stored');
});

test('letter, confirmation, leaving', async () => {
  const s = setup({ key: 'k' });
  const r = await s.post('', { email: 'ann@x.co', lang: 'ru' });
  assert.equal(r.mail, true);
  assert.equal(s.letters.length, 1);
  assert.deepEqual(s.letters[0].to, ['ann@x.co']);
  assert.ok(s.letters[0].text.includes('https://doubledutycrew.com/ru/newsletter/letter/#yes='));
  const yes = token(s.letters[0], 'yes'), stop = token(s.letters[0], 'stop');
  assert.equal((await s.post('/confirm', { t: stop })).status, 410, 'a stop link does not confirm');
  assert.equal((await s.post('/confirm', { t: yes.slice(0, 63) + (yes[63] === '0' ? '1' : '0') })).status, 410);
  assert.equal((await s.post('/confirm', { t: yes })).code, r.code);
  assert.equal((await s.post('/confirm', { t: yes })).status, 200, 'a second tap is fine');
  assert.equal((await s.people()).totals.in, 1);
  // A mail app's own button: no origin, a form.
  assert.equal((await s.post('/stop?t=' + stop, 'List-Unsubscribe=One-Click', { origin: '' })).status, 200);
  assert.equal((await s.post('/stop', { t: stop })).status, 200, 'leaving twice is fine');
  assert.ok(!JSON.stringify([...s.m]).includes('ann@x.co'), 'the address is erased');
  assert.deepEqual((await s.people()).subscribers, []);
  assert.equal((await s.post('/confirm', { t: yes })).status, 410, 'an old letter does not bring anyone back');
  await s.post('', { email: 'ann@x.co' });
  assert.equal((await s.people()).totals.new, 1, 'the person can come back');
});

test('a known address gets the same answer and no second letter that day', async () => {
  const s = setup({ key: 'k' });
  const a = await s.post('', { email: 'ann@x.co' });
  const b = await s.post('', { email: 'ANN@x.co' });
  assert.deepEqual(b, a);
  assert.equal(s.letters.length, 1);
  await s.post('/confirm', { t: token(s.letters[0], 'yes') });
  assert.deepEqual(await s.post('', { email: 'ann@x.co' }), a);
  assert.equal(s.letters.length, 1);
  assert.equal((await s.people()).totals.in, 1, 'asking again does not undo the confirmation');
});

test('a friend counts after confirming, nobody counts for themselves', async () => {
  const s = setup({ key: 'k' });
  const ann = await s.post('', { email: 'ann@x.co' });
  await s.post('', { email: 'bob@x.co', ref: ann.code });
  const friends = async () => (await s.people()).subscribers.find((x) => x.email === 'ann@x.co').friends;
  assert.equal(await friends(), 0);
  await s.post('/confirm', { t: token(s.letters[1], 'yes') });
  assert.equal(await friends(), 1);
  const cat = setup();
  const own = await cat.post('', { email: 'cat@x.co' });
  cat.m.clear();
  assert.match(own.code, /^[0-9a-f]{10}$/);
});

test('people who waited get their letter once the sender is there, up to the daily cap', async () => {
  const s = setup();
  for (let i = 0; i < MAIL_DAY + 5; i++) await s.post('', { email: `p${i}@x.co` });
  await s.list.alarm();
  assert.equal(s.letters.length, 0);
  s.env.RESEND_KEY = 'k';
  await s.list.alarm();
  assert.equal(s.letters.length, MAIL_DAY);
  await s.list.alarm();
  assert.equal(s.letters.length, MAIL_DAY, 'no more today');
  assert.equal(new Set(s.letters.map((l) => l.to[0])).size, MAIL_DAY);
  assert.equal((await s.post('', { email: 'late@x.co' })).mail, false, 'the page does not promise a letter over the cap');
});

test('a failed letter loses nothing and is sent later', async () => {
  const s = setup({ key: 'k', sender: 500 });
  assert.equal((await s.post('', { email: 'ann@x.co' })).status, 200);
  assert.equal(s.subs()[0].asked, undefined);
  s.setSender(200);
  await s.list.alarm();
  assert.equal(s.letters.length, 1);
});

test('an address nobody confirmed is deleted 30 days after the letter', async () => {
  const s = setup({ key: 'k' });
  await s.post('', { email: 'ann@x.co' }, { at: Date.now() - 31 * 864e5 });
  assert.equal(s.letters.length, 1);
  await s.list.alarm();
  assert.equal(s.subs().length, 0);
});

test('the list needs the key and comes in pages', async () => {
  const s = setup();
  const r = await handle(new Request('https://doubledutycrew.com/api/news/list'), s.env, null, null);
  assert.equal(r.status, 401);
  for (let i = 0; i < 503; i++) await s.list.add({ email: `p${i}@x.co`, lang: 'en', page: '/', ref: '', now: 1 });
  const one = await s.people();
  assert.equal(one.subscribers.length, 500);
  const two = await s.people(one.next);
  assert.equal(two.subscribers.length, 3);
  assert.equal(two.next, '');
  assert.equal(new Set([...one.subscribers, ...two.subscribers].map((x) => x.email)).size, 503);
});

test('the source, the consent wording and the ZIP stay with the person', async () => {
  const s = setup();
  const r = await s.post('', { email: 'ann@x.co', src: 'handover', utm_source: 'qr<b>', utm_campaign: 'jan' });
  assert.equal((await s.post('/zip', { t: r.t, zip: 'nope' })).status, 422);
  assert.equal((await s.post('/zip', { t: '0'.repeat(64), zip: '33160' })).status, 410);
  assert.equal((await s.post('/zip', { t: r.t, zip: '33160' })).status, 200);
  await s.post('/zip', { t: r.t, zip: '10001' });
  const p = (await s.people()).subscribers[0];
  assert.deepEqual([p.src, p.utm_source, p.utm_campaign, p.terms, p.zip, p.near], ['handover', 'qrb', 'jan', 'news-1', '33160', true]);
  for (const [zip, near] of [['33040', false], ['33401', true], ['44101', false]]) {
    const o = await s.post('', { email: zip + '@x.co' });
    await s.post('/zip', { t: o.t, zip });
    assert.equal((await s.people()).subscribers.find((x) => x.zip === zip).near, near, zip);
  }
});
