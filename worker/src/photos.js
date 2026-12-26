// Photos a visitor sends from the site, before or together with the quote form.
// POST   /api/photos            Turnstile check, limits; answers a new album {id, key}
//                              {"kind":"wall"} opens an album for a memory wall: more slots, and a crop for each photo
// PUT    /api/photos/<id>/<n>   one JPEG into slot n (from 0, see KINDS); needs the album's key
// PUT    /api/photos/<id>/meta  a wall album's crops, {"items":[{slot,frame,size,x,y,zoom,wide}]}; needs the album's key
// DELETE /api/photos/<id>/<n>   the visitor takes a photo back; needs the album's key
// GET    /api/photos/<id>       a plain page with the photos, for the crew; the id is the secret
// GET    /api/photos/<id>/<n>   one photo
//
// Each album is its own Durable Object, not KV: its reads see the last write at once, and photos never
// use up the KV writes that leads need. An album deletes itself 14 days after the first photo, or 90
// days after a request came with it, the same as the lead.
// The id and the key are signed with TURNSTILE_SECRET, so a made-up id never creates an object.
// Changing that secret makes old photo links stop working.

// writes: per album, taken-back photos included
export const KINDS = { job: { slots: 6, writes: 20 }, wall: { slots: 16, writes: 40 } };
export const MAX_PHOTO = 900 * 1024;
const MAX_META = 4096;
const MAX_META_WRITES = 60;
const LIMITS = { ipHour: 4, allDay: 60 };
const DAY = 864e5;
const HIDDEN = { 'cache-control': 'private, no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer', 'x-content-type-options': 'nosniff' };

function json(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', ...HIDDEN } });
}

async function sign(env, text) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', enc.encode(env.TURNSTILE_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const mac = await crypto.subtle.sign('HMAC', key, enc.encode('photos:' + text));
  return [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

function same(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

async function goodId(env, id) {
  return /^[0-9a-f]{64}$/.test(id) && same(id.slice(32), await sign(env, 'id:' + id.slice(0, 32)));
}

// Returns the JPEG without its APPn and comment blocks (camera data, GPS position), or null when it
// is not a JPEG. JFIF (APP0) and the color profile (APP2) stay.
export function cleanJpeg(buf) {
  const b = new Uint8Array(buf);
  if (b.length < 4 || b[0] !== 0xff || b[1] !== 0xd8) return null;
  const keep = [b.subarray(0, 2)];
  let i = 2;
  while (i + 4 <= b.length) {
    if (b[i] !== 0xff) return null;
    const m = b[i + 1];
    if (m === 0xff) { i += 1; continue; }
    if (m === 0xda) { // the picture itself starts here
      keep.push(b.subarray(i));
      const out = new Uint8Array(keep.reduce((n, p) => n + p.length, 0));
      let at = 0;
      for (const p of keep) { out.set(p, at); at += p.length; }
      return out;
    }
    const len = (b[i + 2] << 8) | b[i + 3];
    if (len < 2 || i + 2 + len > b.length) return null;
    const drop = m === 0xfe || (m >= 0xe0 && m <= 0xef && m !== 0xe0 && m !== 0xe2);
    if (!drop) keep.push(b.subarray(i, i + 2 + len));
    i += 2 + len;
  }
  return null;
}

// Keeps only what a crop is made of, so nothing a visitor types can reach the crew's page. Null when it is not a list of crops.
// x and y are the crop's center (0-1 of the photo), zoom 1 is the largest crop that fits the frame.
export function cleanMeta(text) {
  let items;
  try { items = JSON.parse(text).items; } catch (e) { return null; }
  if (!Array.isArray(items) || items.length > KINDS.wall.slots) return null;
  const seen = new Set(), out = [];
  for (const i of items) {
    const { slot, frame, size, x, y, zoom, wide } = i || {};
    const whole = (v, max) => Number.isInteger(v) && v >= 0 && v <= max;
    const within = (v, min, max) => typeof v === 'number' && v >= min && v <= max;
    if (!whole(slot, KINDS.wall.slots - 1) || seen.has(slot) || !whole(frame, 99) || !['S', 'M', 'L'].includes(size)) return null;
    if (!within(x, 0, 1) || !within(y, 0, 1) || !within(zoom, 1, 10)) return null;
    if (wide !== undefined && typeof wide !== 'boolean') return null;
    seen.add(slot);
    out.push({ slot, frame, size, x, y, zoom, wide });
  }
  return out;
}

export class PhotoAlbum {
  constructor(ctx) { this.store = ctx.storage; }

  async fetch(request) {
    const path = new URL(request.url).pathname.slice(1);
    const s = this.store;
    const slots = (await s.get('slots')) || [];
    if (path === 'claim') {
      await s.put('lead', await request.text());
      await s.setAlarm(Date.now() + 90 * DAY);
      return Response.json({ count: slots.length });
    }
    if (path === '') return Response.json({ slots, meta: (await s.get('meta')) || [] });
    const kind = (await s.get('kind')) || 'job';
    if (path === 'kind') {
      await s.put('kind', await request.text());
      if (!(await s.getAlarm())) await s.setAlarm(Date.now() + 14 * DAY);
      return Response.json({});
    }
    if (path === 'meta') {
      if (kind !== 'wall') return new Response(null, { status: 404 });
      const edits = ((await s.get('edits')) || 0) + 1;
      if (edits > MAX_META_WRITES) return new Response(null, { status: 429 });
      await s.put('edits', edits);
      await s.put('meta', await request.json());
      return Response.json({ count: slots.length });
    }
    const n = Number(path);
    if (n >= KINDS[kind].slots) return new Response(null, { status: 404 });
    if (request.method === 'GET') {
      const photo = slots.includes(n) ? await s.get('photo' + n) : null;
      return photo ? new Response(photo) : new Response(null, { status: 404 });
    }
    if (request.method === 'DELETE') {
      await s.delete('photo' + n);
      const left = slots.filter((x) => x !== n);
      await s.put('slots', left);
      return Response.json({ count: left.length });
    }
    if (slots.includes(n)) return new Response(null, { status: 409 });
    const writes = ((await s.get('writes')) || 0) + 1;
    if (writes > KINDS[kind].writes) return new Response(null, { status: 429 });
    await s.put('writes', writes);
    await s.put('photo' + n, await request.arrayBuffer());
    const now = [...slots, n].sort((a, b) => a - b);
    await s.put('slots', now);
    if (!(await s.getAlarm())) await s.setAlarm(Date.now() + 14 * DAY);
    return Response.json({ count: now.length });
  }

  async alarm() { await this.store.deleteAll(); }
}

function album(env, id) { return env.PHOTOS.get(env.PHOTOS.idFromName(id)); }

// Ties an album to a saved lead. Returns {url, count}, or null when there is no such album.
export async function claimPhotos(env, ref, leadId, site) {
  if (!env.PHOTOS || !ref || typeof ref !== 'object') return null;
  const id = String(ref.id || '');
  if (!(await goodId(env, id)) || !same(String(ref.key || ''), await sign(env, 'key:' + id))) return null;
  const r = await album(env, id).fetch('https://album/claim', { method: 'POST', body: leadId });
  if (!r.ok) return null;
  return { url: site + '/api/photos/' + id, count: (await r.json()).count };
}

async function open(request, env, human) {
  let body;
  try { body = JSON.parse((await request.text()).slice(0, 4000)); } catch (e) { return json(400, { ok: false, error: 'json' }); }
  const kv = env.LEADS;
  const now = new Date().toISOString();
  const ip = request.headers.get('cf-connecting-ip') || '';
  const kIp = 'rl:photo:' + ip + ':' + now.slice(0, 13);
  const kAll = 'rl:photo:all:' + now.slice(0, 10);
  const [byIp, all] = (await Promise.all([kv.get(kIp), kv.get(kAll)])).map((v) => parseInt(v, 10) || 0);
  if (byIp >= LIMITS.ipHour || all >= LIMITS.allDay) return json(429, { ok: false, error: 'limit' });
  if (!(await human(String((body && body.token) || '').slice(0, 2100), ip))) return json(403, { ok: false, error: 'turnstile' });
  await kv.put(kIp, String(byIp + 1), { expirationTtl: 3600 });
  await kv.put(kAll, String(all + 1), { expirationTtl: 86400 });
  const rnd = crypto.randomUUID().replace(/-/g, '');
  const id = rnd + (await sign(env, 'id:' + rnd));
  const kind = body && body.kind === 'wall' ? 'wall' : 'job';
  if (kind !== 'job') await album(env, id).fetch('https://album/kind', { method: 'POST', body: kind });
  return json(200, { ok: true, id, key: await sign(env, 'key:' + id), max: KINDS[kind].slots });
}

function page(id, { slots, meta }) {
  const crop = (n) => {
    const m = meta.find((x) => x.slot === n);
    return m ? `<p>Frame ${m.frame}, size ${m.size}${m.wide === undefined ? '' : m.wide ? ', on its side' : ', upright'}. Crop center ${Math.round(m.x * 100)}% from the left, ${Math.round(m.y * 100)}% from the top, zoom ${m.zoom.toFixed(2)}.</p>` : '';
  };
  const pics = slots.map((n) => `<a href="/api/photos/${id}/${n}"><img src="/api/photos/${id}/${n}" alt="Photo ${n + 1}"></a>${crop(n)}`).join('');
  const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Job photos</title>
<style>body{margin:0;padding:16px;background:#f6f2ea;color:#14201f;font:16px/1.5 system-ui,sans-serif}main{max-width:900px;margin:auto}h1{font-size:22px}img{display:block;width:100%;border-radius:12px;margin:0 0 12px}</style></head>
<body><main><h1>Job photos: ${slots.length}</h1>${pics || '<p>No photos here yet, or they were deleted.</p>'}</main></body></html>`;
  return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'content-security-policy': "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'", ...HIDDEN } });
}

export async function handlePhotos(request, env, human) {
  const m = new URL(request.url).pathname.match(/^\/api\/photos(?:\/([^/]+)(?:\/([^/]+))?)?$/);
  if (!m) return null;
  const [, id, slot] = m;
  if (!env.PHOTOS || !env.LEADS || !env.TURNSTILE_SECRET) return json(503, { ok: false, error: 'not_configured' });
  const read = request.method === 'GET';
  if (!read) {
    const allowed = (env.ALLOWED_ORIGINS || 'https://doubledutycrew.com').split(',');
    if (!allowed.includes(request.headers.get('origin') || '')) return json(403, { ok: false, error: 'origin' });
  }
  if (!id) return request.method === 'POST' ? open(request, env, human) : json(404, { ok: false, error: 'not_found' });
  if (!(await goodId(env, id))) return json(404, { ok: false, error: 'not_found' });
  const box = album(env, id);
  if (slot === undefined) return read ? page(id, await (await box.fetch('https://album/')).json()) : json(405, { ok: false, error: 'method' });
  const crops = slot === 'meta' && request.method === 'PUT';
  if (!crops && !/^\d{1,2}$/.test(slot)) return json(404, { ok: false, error: 'not_found' });
  if (read) {
    const r = await box.fetch('https://album/' + slot);
    return r.ok ? new Response(r.body, { headers: { 'content-type': 'image/jpeg', ...HIDDEN } }) : json(404, { ok: false, error: 'not_found' });
  }
  if (!['PUT', 'DELETE'].includes(request.method)) return json(405, { ok: false, error: 'method' });
  if (!same(request.headers.get('x-photo-key') || '', await sign(env, 'key:' + id))) return json(403, { ok: false, error: 'key' });
  const init = { method: request.method };
  if (crops) {
    const text = await request.text();
    if (text.length > MAX_META) return json(413, { ok: false, error: 'too_large' });
    const items = cleanMeta(text);
    if (!items) return json(400, { ok: false, error: 'meta' });
    init.body = JSON.stringify(items);
  } else if (request.method === 'PUT') {
    if (Number(request.headers.get('content-length')) > MAX_PHOTO) return json(413, { ok: false, error: 'too_large' });
    const raw = await request.arrayBuffer();
    if (raw.byteLength > MAX_PHOTO) return json(413, { ok: false, error: 'too_large' });
    init.body = cleanJpeg(raw);
    if (!init.body) return json(415, { ok: false, error: 'not_jpeg' });
  }
  const r = await box.fetch('https://album/' + slot, init);
  if (!r.ok) return json(r.status, { ok: false, error: { 404: 'not_found', 409: 'taken' }[r.status] || 'limit' });
  return json(200, { ok: true, count: (await r.json()).count });
}
