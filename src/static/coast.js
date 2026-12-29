/* The coast board on the home page (coast_block in build.py): names and pins over the picture, one choice of city shared
   with the quote form, a closer look at a county.

   Everything lies on the picture by fractions: pins.json says where a pin is in the picture, base() says where the
   picture is in the stage, `now` says how far we have come closer. Nothing else knows a position.

   The list is the control for the keyboard and for screen readers. The names and pins on the board repeat it, so they are
   plain spans inside an aria-hidden layer and no tab stops: twice 24 more stops would help nobody. On a phone those spans
   are the touch targets; whoever cannot use them has the same 24 cities, 44 px tall, right below the board.

   With a package of frames (data-scene on the section, coast_scene in build.py) the way to the board is a scroll scene: the
   last part of this file. Until its last frame the names and the list are away; there the board is what it is without it. */
(() => {
'use strict';
const root = document.querySelector('.v2-coast');
const select = document.querySelector('#qform select[name="city"]');
if (!root || !select) return;
const $ = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
const PINS = JSON.parse($('.v2-coast-pins').textContent);
const stage = $('.v2-coast-stage'), pic = $('.v2-coast-pic'), side = $('.v2-coast-side'), whole = $('.v2-coast-whole');
const line = $('.v2-coast-bar p'), guide = $('.v2-coast-guide'), live = $('[role=status]');
const wide = matchMedia('(min-width:840px)'), calm = matchMedia('(prefers-reduced-motion: reduce)');
const make = (tag, cls) => { const el = document.createElement(tag); if (cls) el.className = cls; return el; };
const mix = (a, b, t) => a + (b - a) * t;
const clamp = (n, a, b) => Math.max(a, Math.min(b, n));

/* ---- the layer over the picture ---- */
const over = make('div', 'v2-coast-over');
const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
over.setAttribute('aria-hidden', 'true');
over.append(svg);
const cities = all('.v2-coast-list [data-city]').map(row => {
  const name = row.dataset.city;
  const c = { name, row, county: row.closest('[data-county]').dataset.county, base: row.classList.contains('v2-coast-base') };
  c.line = svg.appendChild(document.createElementNS(svg.namespaceURI, 'polyline'));
  c.pin = make('span', 'v2-coast-pin');
  c.label = make('span', 'v2-coast-label');
  c.label.textContent = name;
  if (c.base) {
    const here = make('small');
    here.textContent = root.dataset.here;
    c.label.prepend(here);
    for (const el of [c.pin, c.label]) el.classList.add('is-base');
  }
  for (const el of [c.pin, c.label]) { el.dataset.city = name; el.dataset.ev = 'map_city'; }
  // A row is a link to the city's page until this script runs; from here on it chooses. Its address stays for "open in a new tab".
  row.dataset.ev = 'map_city';
  row.setAttribute('role', 'button');
  c.parts = [c.row, c.pin, c.label, c.line];
  return c;
});
over.append(...cities.map(c => c.pin), ...cities.map(c => c.label));
stage.insertBefore(over, whole);

/* ---- where things are ---- */
const CLOSER = 2.4;          // the double-size picture has no more to show than this
const COLUMN = .5;           // right edge of the names, as a share of the board's width
const BEND = [.53, .612];    // a leader leaves its name level, turns between these two, and comes to its pin level
let P, B, box, full, W = 0, H = 0, left = 0;          // left: where the words end and the board may begin

/* The picture covers the stage. Where that would cut the board, or push it under the list, the picture gives way instead. */
function base() {
  P = PINS[wide.matches ? 'wide' : 'tall'];
  W = stage.clientWidth; H = stage.clientHeight;
  const foot = wide.matches && root.hasAttribute('data-scene') ? 48 : 0, free = H - foot;      // the edge of the next section comes up there (film.js)
  left = wide.matches ? W * .4 : 0;
  const [x0, y0, x1, y1] = P.board, room = wide.matches ? 24 : 8;
  const k = Math.min(Math.max(W / P.w, H / P.h), free * .95 / ((y1 - y0) * P.h), (W - left - 2 * room) / ((x1 - x0) * P.w));
  const w = P.w * k, h = P.h * k;
  const x = clamp((W - w) / 2, left + room - x0 * w, W - room - x1 * w);
  box = { x, y: (free - h) / 2, w, h };
  const c = Math.max(W / P.w, H / P.h);                     // the moving pictures fill the stage to its edges
  full = { x: (W - P.w * c) / 2, y: (H - P.h * c) / 2, w: P.w * c, h: P.h * c };
  B = { x: x + x0 * w, y: box.y + y0 * h, w: (x1 - x0) * w, h: (y1 - y0) * h };     // the board in the stage, in px
  cities.forEach((c, i) => { c.bx = (P.end[i][0] - x0) / (x1 - x0); c.by = (P.end[i][1] - y0) / (y1 - y0); });
  if (wide.matches) {      // the words take the room up to the board, and its height
    left = B.x - Math.max(36, W * .045);
    side.style.cssText = `--right:${left}px;--bt:${B.y}px;--bh:${B.h}px;--foot:${foot}px`;
  } else side.style.cssText = '';
  stage.style.setProperty('--left', left + 'px');
  pic.style.cssText = `inset:auto;left:0;top:0;width:${w}px;height:${h}px`;
}
/* How far east a name may reach at this height: the column, or, where the coast falls back to the west, short of the
   line from pin to pin. That line runs on land, so a name never lies on the sea. */
function edge(by, z) {
  const gap = Math.max(12, .035 * B.w * z) / (B.w * z);
  let i = cities.findIndex(c => c.by >= by);
  if (i < 0) i = cities.length - 1;
  const a = cities[Math.max(0, i - 1)], b = cities[i];
  const x = b.by > a.by ? mix(a.bx, b.bx, clamp((by - a.by) / (b.by - a.by), 0, 1)) : b.bx;
  return Math.min(COLUMN, x - gap);
}
/* Names stand evenly from the first to the last, in the order of the pins, and all leaders turn in the same strip of
   wood, west of every pin but the last one: so no two leaders cross and none runs through another city's pin. */
function names(list, first, z) {
  const last = list[list.length - 1].by;
  return new Map(list.map((c, i) => {
    const by = mix(first, last, i / (list.length - 1));
    return [c, { bx: edge(by, z), by }];
  }));
}
const em = c => c.em ||= c.label.offsetWidth / parseFloat(getComputedStyle(c.label).fontSize);

/* What to show: the whole board, or one county with its names, as close as the stage lets it be. */
function aim(county) {
  const list = county ? cities.filter(c => c.county === county) : cities;
  if (!county) return { z: 1, x: 0, y: 0, size: clamp(B.w * .0425, 10, 16), at: names(list, .026, 1), list };
  const size = wide.matches ? 17 : 15, pad = wide.matches ? [72, 72] : [66, 96], room = wide.matches ? 28 : 10;
  for (let z = CLOSER; ; z -= .05) {
    const at = names(list, list[0].by, z);
    const x0 = Math.min(...list.map(c => at.get(c).bx * B.w * z - em(c) * size)), x1 = Math.max(...list.map(c => c.bx)) * B.w * z + 14;
    const y0 = list[0].by * B.h * z, y1 = list[list.length - 1].by * B.h * z;
    if (z > 1.05 && (x1 - x0 > W - left - 2 * room || y1 - y0 > H - pad[0] - pad[1])) continue;
    const x = (left + W) / 2 - (x0 + x1) / 2 - B.x * z, y = (pad[0] + H - pad[1]) / 2 - (y0 + y1) / 2 - B.y * z;
    // Never past the picture's own edge, as long as what we came for stays inside.
    const hold = (v, start, len, view, lo, hi) => len * z < view ? v : clamp(clamp(v, view - (start + len) * z, -start * z), lo, hi);
    return { z, size, at, list,
      x: hold(x, box.x, box.w, W, left + room - x0 - B.x * z, W - room - x1 - B.x * z),
      y: hold(y, box.y, box.h, H, pad[0] - y0 - B.y * z, H - pad[1] - y1 - B.y * z) };
  }
}

/* ---- drawing ---- */
let now, county = '', timer = 0;
function draw() {
  const { z, x, y, size } = now;
  pic.style.transform = `translate(${x + box.x * z}px,${y + box.y * z}px) scale(${z})`;
  over.style.setProperty('--size', size + 'px');
  for (const c of cities) {
    const n = now.at.get(c);
    const px = x + (B.x + c.bx * B.w) * z, py = y + (B.y + c.by * B.h) * z;
    const lx = x + (B.x + n.bx * B.w) * z, ly = y + (B.y + n.by * B.h) * z;
    c.pin.style.transform = `translate(${px}px,${py}px) translate(-50%,-50%)`;
    c.label.style.transform = `translate(${lx}px,${ly}px) translate(-100%,-50%)`;
    const stop = px - c.ring / 2 - 1, at = b => x + (B.x + b * B.w) * z;
    c.line.setAttribute('points', c.bx < BEND[1] ? `${lx},${ly} ${stop},${py}` : `${lx},${ly} ${at(BEND[0])},${ly} ${at(BEND[1])},${py} ${stop},${py}`);
  }
}
/* The pins' touch areas end where the next one's begin; the names are as tall as their rows. */
function settle(to) {
  const mm = B.h * to.z / 960;                 // the board is 960 mm tall, a pin's head 3.4 mm, the base's 8.5 mm
  const at = to.list.map(c => to.at.get(c).by * B.h * to.z), row = at.length > 1 ? at[1] - at[0] : 32;
  for (const c of cities) {
    const near = Math.min(...cities.map(o => o === c ? 99 : Math.hypot((o.bx - c.bx) * B.w, (o.by - c.by) * B.h) * to.z));
    c.pin.style.width = c.pin.style.height = clamp(near, 6, 32) + 'px';
    c.ring = c.base ? Math.max(20, 8.5 * mm + 10) : Math.max(10, 3.4 * mm + 6);
    if (c.base) c.pin.style.setProperty('--cap', Math.max(12, 8.5 * mm + 2) + 'px');
    c.pin.style.setProperty('--ring', c.ring + 'px');
    c.label.style.height = Math.min(row, 48) + 'px';
    for (const el of [c.label, c.line]) el.toggleAttribute('data-away', !to.list.includes(c));
  }
}
function show(eased) {
  cancelAnimationFrame(timer);
  const from = now, to = aim(county);
  for (const c of cities) if (!to.at.has(c)) to.at.set(c, from?.at.get(c) || { bx: COLUMN, by: c.by });
  settle(to);
  if (!eased || !from || calm.matches) { now = to; draw(); return; }
  const start = performance.now();
  const step = t => {
    const p = clamp((t - start) / 600, 0, 1), e = p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
    now = p === 1 ? to : { z: mix(from.z, to.z, e), x: mix(from.x, to.x, e), y: mix(from.y, to.y, e), size: mix(from.size, to.size, e),
      at: new Map(cities.map(c => { const a = from.at.get(c), b = to.at.get(c); return [c, { bx: mix(a.bx, b.bx, e), by: mix(a.by, b.by, e) }]; })) };
    draw();
    if (p < 1) timer = requestAnimationFrame(step);
  };
  timer = requestAnimationFrame(step);
}
/* Close up the double-size picture lies over the first one, once it is here. Not for a reader who saves data. */
let sharp = '';
function sharpen() {
  const shape = wide.matches ? 'wide' : 'tall';
  if (sharp === shape || navigator.connection?.saveData || /@2x/.test(pic.querySelector('img').currentSrc)) return;
  sharp = shape;
  const img = new Image();
  img.alt = '';
  img.src = `${root.dataset.pics}rest-${shape}@2x.webp${root.dataset.v}`;
  img.decode().then(() => { if (sharp === shape) { all('.v2-coast-pic > img[alt=""]').forEach(old => old.remove()); pic.append(img); } }, () => { sharp = ''; });
}
function closer(name) {
  if (county === name) return;
  county = name;
  root.toggleAttribute('data-near', !!name);
  whole.hidden = !name;
  for (const b of all('h3 button')) b.setAttribute('aria-pressed', String(b.dataset.show === name));
  if (name) sharpen();
  show(true);
}

/* ---- the choice: the form's select holds it, everything here only shows it ---- */
let shown = null;
function sync() {
  const c = cities.find(c => c.name === select.value);
  for (const o of cities) for (const el of o.parts) o === c ? el.setAttribute('aria-current', 'location') : el.removeAttribute('aria-current');
  root.toggleAttribute('data-picked', !!c);
  if (c) svg.append(c.line);          // the lit leader lies over the others
  if (c === shown) return;
  const first = shown === null;
  shown = c;
  line.textContent = c ? line.dataset.line.replace('{city}', c.name) : '';
  if (!first) live.textContent = line.textContent;
  guide.hidden = !c || !('guide' in c.row.dataset);
  if (!guide.hidden) guide.href = c.row.href;
  if (c && county && c.county !== county) closer(c.county);
}
root.addEventListener('click', e => {
  const el = e.target.closest('[data-city]');
  if (!el || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  const c = cities.find(c => c.name === el.dataset.city);
  select.value = c.name;
  select.dispatchEvent(new Event('change', { bubbles: true }));
  // On a phone the south stands a few pixels apart: a touch there brings it closer, so the next one is easy.
  if (el !== c.row && !wide.matches && !county && c.county === 'Miami-Dade') closer(c.county);
});
root.addEventListener('keydown', e => {
  if (e.key === ' ' && e.target.matches('a[data-city]')) { e.preventDefault(); e.target.click(); }
});
select.addEventListener('change', sync);
select.form.addEventListener('reset', () => setTimeout(sync));      // the form clears itself after this event
document.addEventListener('v2draft', sync);                         // v2.js has put the saved draft back
const hot = e => {
  const name = e.type === 'pointerout' || e.type === 'focusout' ? '' : e.target.closest('[data-city]')?.dataset.city;
  for (const c of cities) {
    for (const el of c.parts) el.toggleAttribute('data-hot', c.name === name);
    if (c.name === name) svg.append(c.line);
  }
};
for (const type of ['pointerover', 'pointerout', 'focusin', 'focusout']) root.addEventListener(type, hot);

for (const h of all('h3')) {
  const b = make('button');
  b.type = 'button';
  const name = b.dataset.show = b.textContent = h.textContent;
  b.setAttribute('aria-label', root.dataset.show.replace('{county}', name));
  b.setAttribute('aria-pressed', 'false');
  b.addEventListener('click', () => {
    closer(county === name ? '' : name);
    if (!wide.matches && county) stage.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' });
  });
  h.replaceChildren(b);
}
whole.addEventListener('click', () => {
  const back = wide.matches && all('h3 button').find(b => b.dataset.show === county);
  closer('');
  if (back) back.focus({ preventScroll: true });
});

/* ---- the scroll scene ----
   The player is the furniture film's, film.js, mounted a second time and not changed: it fetches, decodes and draws the frames
   and eases the playhead. Here: when it starts, the phrases and the travelling names, and the change to the board at rest. */
const scene = (() => {
  const hold = $('.v2-coast-hold'), pack = hold.dataset.room;
  if (!pack || !root.hasAttribute('data-scene')) return null;
  const LAST = hold.dataset.count - 1, FITS = matchMedia(hold.dataset.fits), from = hold.dataset.film + pack + '/';
  const REST = [136, 176];                 // the frames over which the picture goes from filling the stage to standing as at rest
  const BEATS = { a: [-9, 0, 34, 42], b: [50, 58, 124, 134], c: [138, 145, 151, 158] };       // comes, stands, goes, is gone
  const NAMES = 4, FADE = 4, TRAVEL = 140; // names at once, frames in which one comes and goes, the frame after which none is left
  const layer = $('.v2-coast-film'), phrases = all('.v2-coast-phrase'), panel = $('.v2-coast-panel'), bar = $('.v2-coast-bar');
  const reel = make('div', 'v2-coast-names');
  reel.setAttribute('aria-hidden', 'true');
  const tags = new Map(cities.map(c => { const el = reel.appendChild(make('span')); el.textContent = c.name; return [c.name, el]; }));
  stage.insertBefore(reel, phrases[0]);
  for (const p of phrases) p.hidden = false;
  const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };

  let film = null, asked = false, off = false, resting = null, near = false, ways = null, plan = new Map(), lastY = scrollY;
  const share = () => { const r = hold.getBoundingClientRect(), rule = getComputedStyle(hold);
    const screens = +rule.getPropertyValue('--screens'), all = 1 + screens + +rule.getPropertyValue('--hold');
    return { r, travel: r.height / all * screens }; };
  /* where the scroll is, as a frame; the player's own eased playhead once it draws */
  const asks = () => { const { r, travel } = share(); return clamp(-r.top / travel, 0, 1) * LAST; };
  const drawing = () => stage.classList.contains('v2-film-live');
  const frame = () => film && drawing() ? film.probe().film : asks();

  function put() {
    if (off) return;
    const f = frame(), rest = f > LAST - .5;
    if (rest !== resting) {
      resting = rest;
      root.toggleAttribute('data-moving', !rest);
      if (!rest && county) { county = ''; closerOff(); }
      hush();
    }
    root.toggleAttribute('data-late', f > LAST / 2);          // before the first frame is here: which of the two stills stands in
    const t = smooth((f - REST[0]) / (REST[1] - REST[0]));
    layer.style.cssText = `left:${mix(full.x, box.x, t)}px;top:${mix(full.y, box.y, t)}px;width:${mix(full.w, box.w, t)}px;height:${mix(full.h, box.h, t)}px;--soft:${1 - t}`;
    layer.toggleAttribute('data-soft', t > 0);
    for (const p of phrases) {
      const [a, b, c, d] = BEATS[p.dataset.beat], o = Math.min(clamp((f - a) / (b - a), 0, 1), clamp((d - f) / (d - c), 0, 1));
      p.style.opacity = o; p.style.visibility = o ? '' : 'hidden';
    }
    for (const [name, el] of tags) {
      const run = plan.get(name)?.find(r => f >= r.a && f <= r.b);
      const o = run ? Math.min(run.a ? (f - run.a) / FADE : 1, (run.b - f) / FADE, 1) : 0;
      el.style.opacity = o;
      const q = o && spot(name, f);
      if (q) { const g = gap(name, f); el.style.transform = `translate(${run.left ? q.x - g : q.x + g}px,${q.y}px) translate(${run.left ? -100 : 0}%,-50%)`; }
    }
  }
  /* what is away is out of reach too; on a phone the list is not away, it stands below the stage */
  function hush() { panel.inert = !off && !resting && wide.matches; bar.inert = whole.inert = !off && !resting; }

  /* ---- the names that travel with their pins. track.json: runs [first, last, x, y, x, y ...], every third frame ---- */
  function way(name, f) {
    const run = ways[wide.matches ? 'wide' : 'tall'][name]?.find(r => f >= r[0] && f <= r[1]);
    if (!run) return null;
    const i = Math.floor((f - run[0]) / 3), a = run[0] + i * 3, b = Math.min(a + 3, run[1]), t = b > a ? (f - a) / (b - a) : 0;
    const x = run[2 + i * 2], y = run[3 + i * 2];
    return b > a ? [mix(x, run[4 + i * 2], t), mix(y, run[5 + i * 2], t)] : [x, y];
  }
  function spot(name, f) {
    const q = way(name, f), t = smooth((f - REST[0]) / (REST[1] - REST[0]));
    return q && { x: mix(full.x, box.x, t) + q[0] / 1e4 * mix(full.w, box.w, t), y: mix(full.y, box.y, t) + q[1] / 1e4 * mix(full.h, box.h, t) };
  }
  /* from the middle of a pin to its name: a head is large in the macro and small once the camera has risen; the base's is larger */
  const gap = (name, f) => { const t = smooth((f - 32) / 54), k = full.w * (wide.matches ? 1 : 1.5);
    return 7 + k * (name === base0 ? mix(wide.matches ? .054 : .064, .017, t) : mix(.021, .005, t)); };
  const head = (name, f) => (gap(name, f) - 7) * .9 + 2;
  const base0 = cities.find(c => c.base).name;
  /* Who is named when, worked out for all frames at once: so a name does not depend on which way one scrolls, and does not
     flicker. A name once shown stays while it fits, or until a pin far nearer the middle wants its place; a free place goes to the
     pin nearest the middle. It fits when it lies in the
     stage, clear of the phrase, of the other names and of every pin. */
  function cast() {
    plan = new Map();
    if (!ways) return;
    const room = 12, size = new Map([...tags].map(([n, el]) => [n, [el.offsetWidth, el.offsetHeight]]));
    const s0 = stage.getBoundingClientRect(), words = phrases.map(p => { const r = document.createRange(); r.selectNodeContents(p); const q = r.getBoundingClientRect();
      return { x0: q.left - s0.left - 20, y0: q.top - s0.top - 14, x1: q.right - s0.left + 20, y1: q.bottom - s0.top + 14, beat: BEATS[p.dataset.beat] }; });
    const hits = (a, b) => a.x0 < b.x1 && a.x1 > b.x0 && a.y0 < b.y1 && a.y1 > b.y0;
    let on = new Map();                      // name -> { a, left }
    const shut = (name, f) => { const r = on.get(name); on.delete(name); if (f - r.a >= 10) plan.set(name, [...plan.get(name) || [], { ...r, b: f }]); };      // f: the last frame it fits in
    for (let f = 0; f <= TRAVEL; f++) {
      const pins = [...tags.keys()].map(n => [n, spot(n, f)]).filter(p => p[1]);
      const rect = (n, q, left) => { const [w, h] = size.get(n), g = gap(n, f), x0 = left ? q.x - g - w : q.x + g; return { x0, x1: x0 + w, y0: q.y - h / 2, y1: q.y + h / 2 }; };
      const fits = (n, q, left, taken) => { const r = rect(n, q, left);
        return r.x0 > room && r.x1 < W - room && r.y0 > room && r.y1 < H - room
          && !hits(r, { x0: W / 2 - 115, x1: W / 2 + 115, y0: Math.min(H, innerHeight) - 84, y1: H })      // the nudge's place
          && !words.some(w => f > w.beat[0] - 2 && f < w.beat[3] + 2 && hits(r, w))
          && !taken.some(o => hits(r, { x0: o.x0 - 8, x1: o.x1 + 8, y0: o.y0 - 3, y1: o.y1 + 3 }))
          && !pins.some(([o, p]) => o !== n && p.x > r.x0 - head(o, f) && p.x < r.x1 + head(o, f) && p.y > r.y0 - head(o, f) * .3 && p.y < r.y1 + head(o, f) * .3) && r; };
      const taken = [];
      for (const [n, was] of [...on]) { const q = pins.find(p => p[0] === n)?.[1], r = q && fits(n, q, was.left, taken); if (r) taken.push(r); else shut(n, f - 1); }
      const far = q => Math.hypot(q.x - W / 2, q.y - H / 2);
      const queue = pins.filter(([n]) => !on.has(n)).map(([n, q]) => [n, q, n === base0 ? -1 : far(q)]).sort((a, b) => a[2] - b[2]);
      if (on.size === NAMES) {              // full: one that has been read and drifts off makes way for one far nearer the middle
        const old = pins.filter(([n]) => n !== base0 && on.has(n) && f - on.get(n).a >= 16).map(([n, q]) => [n, far(q)]).sort((a, b) => b[1] - a[1])[0];
        const next = old && queue.find(([n, q, d]) => d >= 0 && d * 1.6 < old[1] && [false, true].some(left => fits(n, q, left, taken)));
        if (next) shut(old[0], f);
      }
      for (const [n, q] of queue) {
        if (on.size >= NAMES) break;
        for (const left of [false, true]) { const r = fits(n, q, left, taken); if (r) { on.set(n, { a: f, left }); taken.push(r); break; } }
      }
    }
    for (const n of [...on.keys()]) shut(n, TRAVEL);
  }

  /* ---- start and end ---- */
  const json = async (name, tries = 2) => {
    for (;;) try { const r = await fetch(from + name); if (!r.ok) throw Error(r.status); return await r.json(); }
      catch (e) { if (!--tries) throw e; await new Promise(ok => setTimeout(ok, 1200)); }
  };
  /* The player finds its parts by these names, and film.css, which dresses its own film by them, must not touch a board that stands still */
  const dress = on => { stage.classList.toggle('v2-film-stage', on); layer.classList.toggle('v2-film-pic', on); };
  const player = () => window.ddcFilm || new Promise((ok, no) => { const s = make('script'); s.src = hold.dataset.player; s.onload = ok; s.onerror = no; document.head.append(s); });
  /* The index is asked for here first: where the player finds none it folds up the page's other film as well (plain() there). */
  async function start() {
    if (asked || off) return;
    asked = true;
    try {
      const [, track] = await Promise.all([json('meta.json'), json('track.json').catch(() => null), player()]);
      if (off) return;
      ways = track; cast();
      dress(true);
      film = window.ddcFilm.mount(hold, { onframe: put, onset: put, onrest: put });
      put();
    } catch { quit(); }
  }
  const eye = new IntersectionObserver(e => { near = e[e.length - 1].isIntersecting; if (near) turn(); }, { rootMargin: '100% 0px' });
  /* Frames are fetched for whoever comes from above, or goes back up into the scene. Not for who was brought to the list by a link. */
  function turn() {
    if (off) return;
    const up = scrollY < lastY; lastY = scrollY;
    if (near && !asked && (asks() < LAST || up)) start();
    if (film) { const s = film.probe(); if (s.begun && s.store && !s.drawn && s.store.sheetState.every(x => x === 3) && s.sharpOn < 0) { quit(); return; } }
    if (near) put();
  }
  /* No frames, or a window they were not made for: the board stands still. The scroll length goes when nobody is inside it. */
  function quit(turned) {
    if (off) return;
    off = true; asked = false;
    film?.destroy(); film = null;
    dress(false);
    root.removeAttribute('data-moving'); root.removeAttribute('data-late');
    hush();
    const fold = () => {
      if (!off) return;
      const r = root.getBoundingClientRect(), inside = r.top < -1 && r.bottom > 0;
      if (inside && !turned) { addEventListener('scroll', fold, { once: true, passive: true }); return; }
      root.removeAttribute('data-scene');
      lay();
      if (inside) hop(stage.getBoundingClientRect().top); else if (r.bottom <= 0) hop(root.getBoundingClientRect().bottom - r.bottom);
    };
    fold();
  }
  function hop(by) { scrollBy({ top: by, behavior: 'instant' }); }
  function toRest() { const { r, travel } = share(); hop(r.top + travel + stage.clientHeight * .05); }
  FITS.addEventListener('change', () => {
    if (!FITS.matches) { quit(true); return; }
    if (!off || calm.matches) return;
    const r = root.getBoundingClientRect(), inside = r.top < innerHeight && r.bottom > 0;
    off = false; resting = null; root.setAttribute('data-scene', '');
    lay();
    if (inside) toRest(); else if (r.bottom <= 0) hop(root.getBoundingClientRect().bottom - r.bottom);
    turn();
  });
  calm.addEventListener('change', () => { if (calm.matches) quit(); });
  $('.v2-coast-skip').addEventListener('click', e => { e.preventDefault(); if (!off) { toRest(); resting = true; root.removeAttribute('data-moving'); hush(); } all('.v2-coast h3 button, .v2-coast-list h3 button')[0].focus(); });

  /* film_start, film_lite and film_skip are the furniture film's in the statistics. What the player says of this one stays here. */
  const heard = {};
  let skipped = 0;
  addEventListener('ddc:track', e => {
    const ev = e.detail?.ev, s = film?.probe();
    if (!s) return;
    const own = ev === 'film_start' ? s.begun && !heard[ev] : ev === 'film_lite' ? s.lite && !heard[ev] : ev === 'film_skip' && performance.now() - skipped < 50;
    if (ev === 'film_skip') skipped = performance.now();
    if (own) { heard[ev] = true; e.stopImmediatePropagation(); }
  }, true);

  addEventListener('scroll', turn, { passive: true });
  eye.observe(hold);
  /* #areas leads to the board at rest (scroll-margin in coast.css). What loads above it later must not push it away again. */
  let hands = false;
  for (const type of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(type, () => { hands = true; }, { once: true, passive: true });
  const land = () => { if (!hands && !off && location.hash === '#areas') toRest(); };
  land(); addEventListener('load', () => setTimeout(land, 60));
  return { put, lay: () => { cast(); resting = null; put(); }, rest: toRest, get on() { return !off; }, probe: () => ({ film, frame: frame(), resting, plan, near, asked, off }) };
})();
/* the scene leaves its last frame: the board goes back to standing whole, at once */
function closerOff() { root.removeAttribute('data-near'); whole.hidden = true; for (const b of all('h3 button')) b.setAttribute('aria-pressed', 'false'); show(false); }

/* ---- start ---- */
function lay() { base(); show(false); if (scene?.on) scene.lay(); }
lay();
sync();
if ('ResizeObserver' in window) new ResizeObserver(lay).observe(stage); else addEventListener('resize', lay);
wide.addEventListener('change', () => { lay(); if (county) sharpen(); });
document.fonts?.ready.then(() => { for (const c of cities) c.em = 0; lay(); });
window.ddcCoast = { closer, scene, pins: () => cities.map(c => ({ name: c.name, pin: c.pin, label: c.label })) };
})();
