/* The coast board on the home page (coast_block in build.py): names and pins over the picture, one choice of city shared
   with the quote form, a closer look at a county.

   Everything lies on the picture by fractions: pins.json says where a pin is in the picture, base() says where the
   picture is in the stage, `now` says how far we have come closer. Nothing else knows a position.

   The list is the control for the keyboard and for screen readers. The names and pins on the board repeat it, so they are
   plain spans inside an aria-hidden layer and no tab stops: twice 24 more stops would help nobody. On a phone those spans
   are the touch targets; whoever cannot use them has the same 24 cities, 44 px tall, right below the board.

   Later, scroll frames: a player draws into .v2-coast-pic, shows the phrases (.v2-coast-phrase, already in the page) and
   calls progress(0..1). Below 1 the names and the list are away; at 1 the board is what it is today. */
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
let P, B, box, W = 0, H = 0, left = 0;          // left: where the words end and the board may begin

/* The picture covers the stage. Where that would cut the board, or push it under the list, the picture gives way instead. */
function base() {
  P = PINS[wide.matches ? 'wide' : 'tall'];
  W = stage.clientWidth; H = stage.clientHeight;
  left = wide.matches ? W * .4 : 0;
  const [x0, y0, x1, y1] = P.board, room = wide.matches ? 24 : 8;
  const k = Math.min(Math.max(W / P.w, H / P.h), H * .95 / ((y1 - y0) * P.h), (W - left - 2 * room) / ((x1 - x0) * P.w));
  const w = P.w * k, h = P.h * k;
  const x = clamp((W - w) / 2, left + room - x0 * w, W - room - x1 * w);
  box = { x, y: (H - h) / 2, w, h };
  B = { x: x + x0 * w, y: box.y + y0 * h, w: (x1 - x0) * w, h: (y1 - y0) * h };     // the board in the stage, in px
  cities.forEach((c, i) => { c.bx = (P.end[i][0] - x0) / (x1 - x0); c.by = (P.end[i][1] - y0) / (y1 - y0); });
  if (wide.matches) {      // the words take the room up to the board, and its height
    left = B.x - Math.max(36, W * .045);
    side.style.cssText = `--right:${left}px;--bt:${B.y}px;--bh:${B.h}px`;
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

/* ---- start ---- */
function lay() { base(); show(false); }
function progress(p) { root.toggleAttribute('data-moving', p < 1); }
lay();
sync();
if ('ResizeObserver' in window) new ResizeObserver(lay).observe(stage); else addEventListener('resize', lay);
wide.addEventListener('change', () => { lay(); if (county) sharpen(); });
document.fonts?.ready.then(() => { for (const c of cities) c.em = 0; lay(); });
window.ddcCoast = { progress, closer, pins: () => cities.map(c => ({ name: c.name, pin: c.pin, label: c.label })) };
})();
