// The counter of the 3D puzzles: how many played and how many got it right. No address, no cookie, no person.
// POST /api/puzzle  {"id", "got": [1,0,1]}  one finished game; "got": null only asks how others did
//
// The answer carries shares ("all": 6 means 6 of 10 people) only after SHOW_AFTER games, so the page never shows a made-up number.
// The visitor's address is kept only as a scrambled mark, for the hour's limit.

const SITE_URL = 'https://doubledutycrew.com';
const PARTS = { tv: 3, minutes: 1, five: 5, sofa: 1 }; // the puzzles of src/puzzles.json and how many answers each has
const IP_HOUR = 20;
export const SHOW_AFTER = 100;
const HOUR = 36e5;

function json(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}

// One object for all puzzles: "n:<id>" is {n, all, each}. The limit lives in memory: when the object sleeps it is forgotten, which is fine here.
export class PuzzleCount {
  constructor(ctx) {
    this.store = ctx.storage;
    this.seen = new Map();
    this.hour = 0;
    this.salt = crypto.randomUUID();
  }

  async fetch(request) {
    const { id, got, ip, now } = await request.json();
    const c = (await this.store.get('n:' + id)) || { n: 0, all: 0, each: Array(PARTS[id]).fill(0) };
    if (got && await this.room(ip, now)) {
      c.n++;
      if (got.every(Boolean)) c.all++;
      got.forEach((g, i) => { c.each[i] += g; });
      await this.store.put('n:' + id, c);
    }
    return Response.json(c.n < SHOW_AFTER ? { ok: true } : { ok: true, all: Math.round(c.all / c.n * 10) });
  }

  async room(ip, now) {
    const hour = Math.floor(now / HOUR);
    if (hour !== this.hour) { this.hour = hour; this.seen.clear(); }
    const mark = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(this.salt + ip))).slice(0, 8).join('.');
    const n = (this.seen.get(mark) || 0) + 1;
    this.seen.set(mark, n);
    return n <= IP_HOUR;
  }
}

export async function handlePuzzle(request, env, now) {
  if (new URL(request.url).pathname !== '/api/puzzle') return null;
  if (request.method !== 'POST') return json(404, { ok: false, error: 'not_found' });
  if (!env.PUZZLE) return json(503, { ok: false, error: 'not_configured' });
  if (!(env.ALLOWED_ORIGINS || SITE_URL).split(',').includes(request.headers.get('origin') || '')) return json(403, { ok: false, error: 'origin' });
  const raw = await request.text();
  if (raw.length > 200) return json(413, { ok: false, error: 'too_large' });
  let b;
  try { b = JSON.parse(raw); } catch (e) { return json(400, { ok: false, error: 'json' }); }
  if (!b || typeof b !== 'object' || !Object.hasOwn(PARTS, b.id)) return json(422, { ok: false, error: 'id' });
  const fits = b.got === null || (Array.isArray(b.got) && b.got.length === PARTS[b.id] && b.got.every((g) => g === 0 || g === 1));
  if (!fits) return json(422, { ok: false, error: 'got' });
  const stub = env.PUZZLE.get(env.PUZZLE.idFromName('count'));
  const r = await stub.fetch('https://puzzle/', { method: 'POST', body: JSON.stringify({ id: b.id, got: b.got, ip: request.headers.get('cf-connecting-ip') || '', now }) });
  return json(200, await r.json());
}
