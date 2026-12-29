"use strict";
/* The player. A film is a run of pictures; the page keeps a playhead (a film time: a frame number with a
   fraction) that follows the scroll position, and draws the pictures on either side of it, cross-faded.
   The pictures need not be one film frame apart: where the camera whips, the film is rendered denser
   (meta.times gives every picture's film time), so the scroll runs at the film's own pace and the fast
   stretches simply have more pictures to show. Nothing here knows how long the film is, or on which frames
   its text cards stand: the set of pictures says so (meta.json: n, times, cards, facts; tools/scroll_frames.py).

   Three layers of the same pictures per room and per screen shape:
     the sheets  small copies of every few pictures, some hundred to an image. They come first, and the
                 ones around the playhead are kept decoded, so there is something to draw at any speed.
     the frames  every picture at the size it is shown in while it moves. Fetched only around the playhead,
                 kept compressed, and decoded in a smaller window that leans the way it moves.
     the sharp   every picture once more at the size it was rendered in. One is fetched when the hand comes
                 to rest, and laid over the moving picture: what moves can be light, what stands is as sharp
                 as the render. A set without this layer simply rests on its moving picture.
   At rest the playhead settles on one picture, so a stopped picture is one clean frame, never a blend.

   What is fetched when: nothing until the film is near the window; then one room's index, the first sheet and
   the first pack; the rest only from the first scroll on, the sheets ahead of the frames, the frames only
   around the playhead; nothing once the film has left the window. On a slow line no frames at all ("lite"):
   the sheets while it moves, the sharp picture at rest.

   The page: <section class="v2-film-track" data-film="film/" data-room="studio" style="--screens: 16"> (see
   film.html). player.css shows it as a readable list of cards; the class film-on on <html>, set in the page's
   head before the first paint, turns the list into the film. This file starts nothing by itself:
       const film = ddcFilm.mount(track);      // film.room("stage"), film.go(frame), film.destroy()
   It adds the one name ddcFilm to the page, writes no text of its own, and tells the page what happens with
   the event "ddc:track" on document: detail.ev = film_start, film_b04, film_b08, film_b13, film_skip,
   film_room, film_lite. Which cards are reported is the page's to say: data-told="4,5,7" on the track (a cut of the
   film has fewer cards than the film).

   Words that move with the film (review/text-motion.md). A card with data-motion gets its progress as numbers in
   its style, and player.css turns them into motion: --u through the card, --in and --in2 as it comes (the big line and
   the small one after it), --out as it goes. All of it, the counters too, is worked out from the film time and nothing
   else, so it runs back when the scroll does. A card without data-motion fades as it always did; for who asked for less
   motion they all do. What the markup may say, all of it optional:
     on the card     data-side="left|right|centre|screen", data-height="low", data-veil (player.css);
                     data-rect="l,t,r,b" with data-side="screen": the part of the PICTURE it stands in, in shares of it
     on a number     data-count-to="186" data-mark="fittings" data-span="36": counts up to its value, there at the mark;
                     or data-count-steps="0,¼,½" in place of data-count-to, for what is no whole number: evenly, the last at the mark
     on a line       data-mark-show="punch": comes at the mark
     on the glyph    data-mark="body": is in its place at this mark, not after the card's first 12 %;
                     data-click="two": a small beat at this one
   The pace: data-pace="0,310,…,10000" on the track says how far the scroll is (in ten-thousandths) at evenly spaced
   film times, first picture to last. A stretch where next to nothing moves then takes a short scroll instead of a dead
   one. Made by film/pace.py from the pictures themselves; without it the scroll and the film run evenly.
   The nudge: a button .v2-film-more says that the scroll goes on, whenever the hand rests before the last card, and
   takes the film to the next card when tapped (film_more); .v2-film-line shows how far the film is.
   The next sheet: a full window at the end of a film looks like the end of the page. So with the last card the edge of what
   comes next, .v2-film-next, slides up at the foot of the stage in the colour of the section below, and grows into it as the
   page scrolls on; a tap goes there (film_next). A track with no cards (the coast board) names the frames its nudge stops at,
   data-stops="92,150", and its own events, data-says="map_" (film_map_more). Where it shows no sheet the nudge stays to the end.

   Marks are film frames with a name: meta.marks, or data-marks='{"panels": 500}' on the track (the set's own win). */
(function () {

const TAU = 0.085;            // s: how softly the playhead follows the scroll
const REST_AFTER = 0.14;      // s without scrolling before the playhead settles on a whole frame
const FETCHES = 6;            // frames being fetched at once
const PACKS = 3;              // or packs of frames, where the set has them
const SHEETS = 2;             // sheets being fetched at once, after the first one
const DECODES = 3;            // frames being decoded at once
const SHEETS_KEPT = 2;        // sheets of small copies kept decoded: the playhead's own and the nearer neighbour (22 MB each)
const SHARP_KEPT = 6;         // sharp pictures remembered, for going back to where one has just been
const FIRST = 24;             // until someone scrolls, only this many pictures from the playhead on: one pack
const AHEAD = 2.5, BEHIND = 1;       // screens of scroll around the playhead whose pictures are fetched
const LITE = 4, FULL = 6;     // Mbit/s: a line slower than the first carries no frames, one faster than the second does after all
const STALL = 30000;          // ms after which a request that does not come is asked again
const FADE = 8;               // film frames in which a card comes and goes
const IN = 0.12, LATER = 0.03, OUT = 0.08;      // shares of a card with data-motion: it comes, its small line follows, it goes
const COUNT = 36, SHOW = 8, CLICK = 8;          // film frames: a number counts, a line comes at its mark, the glyph's beat dies away
const LEAP = 3;               // screens: a scroll position further off than this in one step is a jump (a link, the End key), not a scroll
const NUDGE = 700, NUDGE_LATER = 1200;      // ms at rest before the nudge shows: in the first half of the film, and after it
const NEAR = "100% 0px";      // nothing is fetched or decoded while the film is further than this from the window
const TOLD = [4, 8, 13];      // the cards that are reported when they are first reached, unless the track names its own (data-told)

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const easeOut = (x) => 1 - (1 - clamp(x, 0, 1)) ** 3;      // comes fast, settles softly, like the parts
const pad = (i, n) => String(i).padStart(n, "0");
/* of so many pictures a second a screen can show every 1st, 2nd, 4th or 8th; and how far off one may be that stands in for another */
const strideAt = (speed) => { let s = 1; while (s < 8 && speed / s >= 120) s *= 2; return s; };
const reachAt = (speed) => (speed < 30 ? 1 : strideAt(speed) * 2);

const canBitmap = typeof createImageBitmap === "function";
function decode(blob) {
  if (canBitmap) return createImageBitmap(blob).catch(() => decodeImg(blob));
  return decodeImg(blob);
}
function decodeImg(blob) {
  return new Promise((ok, no) => {
    const img = new Image();
    img.onload = () => ok(img);
    img.onerror = (e) => { URL.revokeObjectURL(img.src); no(e); };
    img.src = URL.createObjectURL(blob);
  });
}
function release(bm) {
  if (!bm) return;
  if (bm.close) bm.close(); else if (bm.src) URL.revokeObjectURL(bm.src);
}

/* the page scrolls, not a box in it: reload and Back keep the place, the scroll keys work without a click, a phone's
   toolbar folds away. Set the position at once, also on a page whose own rule is to scroll smoothly */
function jump(y) {
  const h = document.documentElement, was = h.style.scrollBehavior;
  h.style.scrollBehavior = "auto";
  document.scrollingElement.scrollTop = y;
  h.style.scrollBehavior = was;
}

/* what moves in a card with data-motion, and what was last written to it. The words and numbers are the page's: they
   are read once, here, and put back as they were when the film is taken down */
function parts(el) {
  const all = (q) => Array.from(el.querySelectorAll(q));
  const nums = all("[data-count-to], [data-count-steps]").map((e) => ({ el: e, own: e.textContent, was: e.textContent, name: e.dataset.mark,
    span: +e.dataset.span || COUNT, to: +e.dataset.countTo, steps: e.dataset.countSteps ? e.dataset.countSteps.split(",") : null, at: NaN }));
  const lines = all("[data-mark-show]").map((e) => ({ el: e, name: e.dataset.markShow, at: NaN }));
  const glyphs = all(".v2-film-glyph").map((e) => ({ el: e, name: e.dataset.mark, click: e.dataset.click, at: NaN, beat: NaN }));
  const rect = (el.dataset.rect || "").split(",").map(Number), written = new Map();
  const m = {
    there: -1,
    rect: el.dataset.side === "screen" && rect.length === 4 && rect.every(Number.isFinite) ? rect : null,
    put(e, name, v) {
      let was = written.get(e);
      if (!was) written.set(e, was = {});
      v = Math.round(v * 1000) / 1000;
      if (was[name] !== v) { was[name] = v; e.style.setProperty(name, v); }
    },
    bind(marks, lost) {
      const at = (name) => { if (name && !Number.isFinite(marks[name])) lost.push(name); return name ? +marks[name] : NaN; };
      for (const x of nums) x.at = at(x.name);
      for (const x of lines) x.at = at(x.name);
      for (const x of glyphs) { x.at = at(x.name); x.beat = at(x.click); }
    },
    /* a mark that is not in the set: the number stands at its value, the line is there, the glyph comes with the card */
    run(film, from, opens) {
      for (const x of nums) {
        const q = x.at === x.at ? easeOut((film - x.at + x.span) / x.span) : 1;
        const text = q >= 1 ? x.own : x.steps ? x.steps[Math.floor(clamp((film - x.at + x.span) / x.span, 0, 1) * (x.steps.length - 1))] : String(Math.round(x.to * q));
        if (text !== x.was) { x.was = text; x.el.textContent = text; }
      }
      for (const x of lines) m.put(x.el, "--show", x.at === x.at ? easeOut((film - x.at) / SHOW) : 1);
      for (const x of glyphs) {
        if (x.at === x.at) m.put(x.el, "--in", opens ? 1 : easeOut((film - from) / Math.max(1, x.at - from)));
        if (x.beat === x.beat) m.put(x.el, "--click", film < x.beat ? clamp((film - x.beat + 2) / 2, 0, 1) : 1 - easeOut((film - x.beat) / CLICK));
      }
    },
    rest() {
      for (const x of nums) { x.was = x.own; x.el.textContent = x.own; }
      for (const [e, was] of written) for (const name in was) e.style.removeProperty(name);
      for (const n of "ltwh") el.style.removeProperty("--film-rect-" + n);
      written.clear(); m.there = -1;
    },
  };
  return m;
}

/* options, all of them for the film's own page: onset(set) when another set of pictures is on screen, onframe(frame),
   onrest(smooth) when everything has come to rest */
function mount(track, { onset, onframe, onrest } = {}) {
  const part = (name) => track.querySelector(".v2-film-" + name);
  const stage = part("stage"), pic = part("pic"), canvas = pic.querySelector("canvas"), line = part("load");
  const ctx = canvas.getContext("2d");      // not opaque: an empty canvas shows what is behind it, never black
  const sharpEl = Object.assign(new Image(), { className: "v2-film-sharp", alt: "", decoding: "async" });
  sharpEl.setAttribute("aria-hidden", "true");
  canvas.after(sharpEl);
  /* what takes the room's colours: the nearest element that carries data-room: the track in a site, <html> on the film's own page */
  const root = track.closest("[data-room]") || track;
  const BASE = track.dataset.film || "";
  const pills = Array.from(track.querySelectorAll(".v2-film-rooms button[data-room]"));
  const cards = Array.from(track.querySelectorAll(".v2-film-beats > li"), (el) => ({ el, from: NaN, to: NaN, shown: -1, close: false, told: false, moves: "motion" in el.dataset ? parts(el) : null }));
  const named = (track.dataset.told || "").split(",").map(Number).filter((k) => k >= 1 && k <= cards.length);
  const told = named.length ? named : TOLD;
  /* data-cut on the track: the film time at which one picture gives way to another. From there on the track carries
     data-after-cut, so that a card standing across the cut can change its colours with the picture; scrolled back, it goes */
  const cut = parseFloat(track.dataset.cut);
  let past = false;
  const pace = (track.dataset.pace || "").split(",").map((x) => +x / 10000);
  const paced = pace.length > 1 && pace[0] === 0 && pace[pace.length - 1] === 1 && pace.every((x, i) => !i || x > pace[i - 1]);
  const more = part("more"), ran = part("line"), sheet = part("next"), says_ = track.dataset.says || "";
  const stops = (track.dataset.stops || "").split(",").map(Number).filter((x) => x > 0);
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const upright = matchMedia("(orientation: portrait)");      // the same question the poster and player.css ask
  const net = navigator.connection || {};
  const thrifty = !!net.saveData || /^(slow-2g|2g|3g)$/.test(net.effectiveType || "");
  const life = new AbortController();
  const on = (who, what, fn, more) => who.addEventListener(what, fn, Object.assign({ signal: life.signal }, more));

  /* ---------------------------------------------------------------- state */
  const metas = {};             // room -> meta.json
  const stores = {};            // "room/kind" -> Store
  let store = null;             // the one on screen
  let coming = null;            // the one chosen next: it takes over when it has a picture, until then the old one stays
  let near = false;             // the film is on screen or not far from it
  let seen = false;             // it is on screen
  let begun = false;            // someone has scrolled, or chosen a room: until then the poster stands and next to nothing is fetched
  let live = false;             // the canvas has taken over from the poster
  let lite = thrifty, judged = false, probes = 2;       // a slow line: no frames; measured on the first sheet, and twice more at rest
  let film = 0, target = 0;     // the playhead and where the scroll wants it, in film time
  let p = 0, vel = 0, lastMove = 0, lastPlace = 0;   // the playhead as a place among the pictures, and its speed
  let wide = 0, high = 0, screens = 1, travel = 1;   // the track's width and height, how many screens the film takes, the same in px
  let top = 0;                  // where the track's top was in the window when last read
  let dirty = true, running = false, last = 0, drawn = "", dead = false;
  let sharpAsk = -1, sharpHere = -1, sharpOn = -1, sharpNone = -1;   // the sharp picture asked for, the one decoded, the one showing, one that failed
  let sharpTurn = 0, sharpStop = null;
  const smooth = { frames: 0, time: 0, worst: 0, blend: 0, whole: 0, near: 0, small: 0, none: 0, decodes: 0, sharp: 0, sharpMs: 0 };

  function tell(ev, extra) { document.dispatchEvent(new CustomEvent("ddc:track", { detail: Object.assign({ ev: "film_" + ev }, extra) })); }
  function begin() {
    if (begun) return;
    begun = true;
    tell("start");
    wake();
  }

  /* ---------------------------------------------------------------- the line */
  /* A request that fails because the line dropped is asked again: after a pause, longer each time, and at once when
     the browser says the line is back. A second without a signal must not cost the film its pictures. Only what the
     host itself refuses is given up: a file that is not there after three tries, a host out of breath after eight. */
  let lineRest = 0, lineFails = 0;
  async function ask(url, { signal, json, ...rest } = {}) {
    const stop = new AbortController(), off = () => stop.abort();
    if (signal) { if (signal.aborted) off(); else signal.addEventListener("abort", off, { once: true }); }
    let late = false;
    const clock = setTimeout(() => { late = true; off(); }, STALL);
    try {
      const r = await fetch(url, { signal: stop.signal, ...rest });
      if (!r.ok) throw Object.assign(new Error(r.status + " " + url), { status: r.status });
      const t0 = performance.now(), body = await (json ? r.json() : r.blob());
      lineFails = 0;
      return { status: r.status, body, ms: performance.now() - t0 };
    } catch (e) {
      throw late ? new TypeError("no answer in time: " + url) : e;
    } finally {
      clearTimeout(clock);
      if (signal) signal.removeEventListener("abort", off);
    }
  }
  function lineDown() {
    if (performance.now() < lineRest) return;
    const ms = Math.min(15000, 500 * 2 ** lineFails++);
    lineRest = performance.now() + ms;
    setTimeout(wake, ms + 20);
  }
  /* what becomes of a file after an error: 0 ask again, 3 give up */
  function after(e, tries, i) {
    if (e.name === "AbortError") return 0;
    const tired = !e.status || e.status >= 500 || e.status === 429 || e.status === 408;
    if (tired) lineDown();
    return !e.status || ++tries[i] < (tired ? 8 : 3) ? 0 : 3;
  }
  /* How fast is the line? Judged on a file that had it to itself, by the browser's own clock where it gives one: a busy
     page must not pass for a slow line. Too slow for frames in motion means none are asked for (they would come where
     the playhead was), and the line is left to the sheets and the sharp pictures. */
  function judge(url, got) {
    const e = performance.getEntriesByName ? performance.getEntriesByName(new URL(url, document.baseURI).href).pop() : null;
    const ms = e && e.responseStart ? e.responseEnd - e.responseStart : got.ms;
    const mbit = got.body.size * 8 / 1000 / Math.max(1, ms);
    if (thrifty) return;
    if (!judged && mbit < LITE) { lite = true; tell("lite", { mbit: Math.round(mbit * 10) / 10 }); }
    else if (lite && mbit > FULL) lite = false;
    judged = true;
  }

  /* ---------------------------------------------------------------- pictures */
  class Store {
    constructor(room, kind, meta) {
      this.room = room; this.kind = kind; this.meta = meta;
      this.n = meta.n; this.step = meta.proxy_step;
      /* the film time of every picture; a film without in-between pictures is one frame (or `every`) apart */
      this.t = meta.times ? Float64Array.from(meta.times) : Float64Array.from({ length: meta.n }, (_, i) => meta.first + i * meta.every);
      this.set = meta[kind];                       // size, cell, cols
      this.base = BASE + room + "/";
      this.dir = this.base + kind + "/";
      /* the small copies: `per` to a sheet, or all in one image in a set made before films */
      const sh = this.set.sheets;
      this.per = sh ? sh.per : Math.ceil(this.n / this.step);
      this.sheetN = sh ? sh.bytes.length : 1;
      this.sheetBlob = new Array(this.sheetN).fill(null);
      this.sheetState = new Uint8Array(this.sheetN);    // as for the frames below
      this.sheetTries = new Uint8Array(this.sheetN);
      this.sheetsAsked = 0;
      this.sheetPic = new Map();                   // decoded sheets around the playhead
      this.sheetBusy = new Set();
      this.beside = 1;                             // which side of the playhead's sheet the other decoded one is on
      this.sharpUrl = new Map();                   // picture -> object URL of its sharp version
      this.blob = new Array(this.n).fill(null);    // compressed frames
      this.state = new Uint8Array(this.n);         // 0 not asked, 1 on its way, 2 here, 3 given up: not there, or not a picture
      this.tries = new Uint8Array(this.n);
      this.bad = new Uint8Array(this.n);           // times a frame would not decode
      this.pic = new Map();                        // decoded frames around the playhead
      this.busy = new Set();                       // frames being decoded
      this.fetching = 0; this.have = 0;
      this.stop = new AbortController();           // takes back what is on its way when it is no longer wanted
      this.earlyAsk = -1; this.earlyWay = null;    // the sharp picture asked for before this set is on screen
      this.took = 0;                               // s that a pack has been taking lately
      this.slow = 0.01;                            // s that decoding a frame has been taking lately
      this.budget = Math.max(24, Math.floor((kind === "s" ? 72e6 : 110e6) / (this.set.size[0] * this.set.size[1] * 4)));
      /* frames may also come packed, `per` of them to a file, one after another (scroll_frames.py --pack):
         fewer files to fetch; `at` is where each frame starts in its pack */
      this.pack = this.set.pack || null;
      if (this.pack) {
        this.at = new Uint32Array(this.n);
        for (let i = 0, o = 0; i < this.n; i++) { if (i % this.pack.per === 0) o = 0; this.at[i] = o; o += this.pack.sizes[i]; }
      }
    }
    /* the sheets stay compressed; the ones around the playhead are decoded */
    fetchSheet(k) {
      this.sheetState[k] = 1; this.sheetsAsked++;
      const url = this.base + this.kind + "p" + (this.set.sheets ? k : "") + ".webp", alone = this.sheetsAsked === 1 && !this.fetching;
      ask(url, { priority: "high", signal: this.stop.signal })
        .then((r) => { this.sheetBlob[k] = r.body; this.sheetState[k] = 2; if (alone) judge(url, r); }, (e) => { this.sheetState[k] = after(e, this.sheetTries, k); })
        .then(() => { this.sheetsAsked--; wake(); });
    }
    sheetOf(place) { return clamp(Math.floor(Math.round(place / this.step) / this.per), 0, this.sheetN - 1); }
    /* keep the playhead's sheet decoded and the neighbour it is nearer to, or about to be: there is half a sheet, more
       than two screens of scroll, in which to decode the next */
    tendSheets(place, v, most = SHEETS_KEPT) {
      const k = this.sheetOf(place), into = (place + v * 0.4) / (this.per * this.step) - k;
      if (into > 0.6) this.beside = 1; else if (into < 0.4) this.beside = -1;
      const other = this.sheetN < 2 ? k : k + this.beside < 0 ? 1 : k + this.beside >= this.sheetN ? this.sheetN - 2 : k + this.beside;
      const want = [k, other].slice(0, most);
      for (const x of want) {
        if (this.sheetPic.has(x) || this.sheetBusy.has(x) || !this.sheetBlob[x]) continue;
        this.sheetBusy.add(x);
        decode(this.sheetBlob[x]).then((bm) => { if (this.live()) { this.sheetPic.set(x, bm); dirty = true; } else release(bm); },
          () => { if (++this.sheetTries[x] > 2) { this.sheetBlob[x] = null; this.sheetState[x] = 3; } })
          .then(() => { this.sheetBusy.delete(x); wake(); });
      }
      if (this.sheetPic.size > SHEETS_KEPT) {
        for (const x of Array.from(this.sheetPic.keys())) {
          if (!want.includes(x) && this.sheetPic.size > SHEETS_KEPT) { release(this.sheetPic.get(x)); this.sheetPic.delete(x); }
        }
      }
    }
    /* on screen, or about to be: anything else keeps nothing decoded */
    live() { return near && !dead && (this === store || this === coming); }
    drop() { for (const m of [this.pic, this.sheetPic]) { for (const bm of m.values()) release(bm); m.clear(); } }
    halt() { this.stop.abort(); this.stop = new AbortController(); this.earlyAsk = -1; }
    idle() { return !this.fetching && !this.sheetsAsked && !this.busy.size && !this.sheetBusy.size; }
    /* the small copy nearest a place: [image, x, y, cell] in its sheet, or null while that sheet is on its way */
    small(place) {
      const cell = clamp(Math.round(place / this.step), 0, Math.ceil(this.n / this.step) - 1);
      const img = this.sheetPic.get(Math.floor(cell / this.per));
      if (!img) return null;
      const j = cell % this.per, [cw, ch] = this.set.cell;
      return [img, (j % this.set.cols) * cw, Math.floor(j / this.set.cols) * ch, cell];
    }
    /* the sharp version of one picture, as an object URL. From a pack only that picture's bytes are asked
       for; a host that sends the whole pack anyway is cut here. */
    async sharp(i, signal) {
      const sh = this.set.sharp;
      if (this.sharpUrl.has(i)) return this.sharpUrl.get(i);
      if (this.earlyAsk === i) return this.earlyWay;
      let blob;
      if (sh.pack) {
        const per = sh.pack.per, k = Math.floor(i / per);
        let a = 0;
        for (let j = k * per; j < i; j++) a += sh.pack.sizes[j];
        const b = a + sh.pack.sizes[i];
        const r = await ask(this.base + sh.dir + "/p" + pad(k, 2) + "." + sh.pack.ext, { signal, priority: "high", headers: { Range: "bytes=" + a + "-" + (b - 1) } });
        const got = r.body;
        if (r.status !== 206 && !this.whole) { this.whole = true; console.warn("this host ignores Range: every rest downloads a whole pack, " + got.size + " bytes (scroll_frames.py --sharp-files)"); }
        blob = r.status === 206 && got.size === b - a ? got.slice(0, got.size, "image/webp") : got.slice(a, b, "image/webp");
      } else {
        blob = (await ask(this.base + sh.dir + "/" + pad(i, 3) + ".webp", { signal, priority: "high" })).body;
      }
      const url = URL.createObjectURL(blob);
      this.sharpUrl.set(i, url);
      if (this.sharpUrl.size > SHARP_KEPT) {
        const old = this.sharpUrl.keys().next().value;
        URL.revokeObjectURL(this.sharpUrl.get(old)); this.sharpUrl.delete(old);
      }
      return url;
    }
    /* the sharp picture for a set that is still on its way in: it weighs a tenth of a sheet, so at rest it is here first */
    early(i) {
      if (!this.set.sharp || this.earlyAsk === i || performance.now() < lineRest) return;
      this.earlyWay = this.sharp(i, this.stop.signal);
      this.earlyAsk = i;
      const over = () => { if (this.earlyAsk === i) this.earlyAsk = -1; };
      this.earlyWay.then(() => { over(); wake(); }, (e) => { if (e instanceof TypeError) { over(); lineDown(); } });      // one that is not there is not asked for again
    }
    /* which frame between two places to fetch next: the ones under the aim, then every 8th, 4th, 2nd, all, nearest first;
       what lies behind a moving playhead counts as twice as far */
    next(aim, from, to) {
      let best = -1, score = Infinity;
      for (let i = Math.max(0, Math.ceil(from)); i <= Math.min(this.n - 1, to); i++) {
        if (this.state[i] !== 0) continue;
        const d = Math.abs(i - aim);
        const tier = d <= 10 ? 0 : i % 8 === 0 ? 1 : i % 4 === 0 ? 2 : i % 2 === 0 ? 3 : 4;
        const s = tier * 1e5 + ((i - aim) * vel < 0 ? d * 2 : d);
        if (s < score) { score = s; best = i; }
      }
      return best;
    }
    /* The sheet under the playhead goes first and has the line to itself: until it is here there may be nothing to
       show. From the first scroll on the other sheets, nearest first, with one pack beside them; then the packs around
       the playhead, and only those: a visitor pays for the part of the film he goes to. */
    pump(place) {
      if (!near || (begun && !seen) || performance.now() < lineRest) return;
      const own = this.sheetOf(place);
      if (this.sheetState[own] === 0) this.fetchSheet(own);
      if (this.sheetState[own] === 1) return;
      if (begun) {
        for (let d = 1; d < this.sheetN; d++) {
          for (const k of [own + d, own - d]) if (this.sheetState[k] === 0 && this.sheetsAsked < (lite ? 1 : SHEETS)) this.fetchSheet(k);
        }
      }
      const whole = this.sheetState.every((s) => s > 1);
      let lanes = !whole ? 1 : this.pack ? PACKS : FETCHES;
      if (lite) {      // is it still slow? With nothing else to do at rest, one pack tells, and it is of use here
        if (thrifty || !whole || !this.pack || !probes || this.fetching || !this.set.sharp || performance.now() - lastMove < 1000) { if (this.set.sharp) return; }
        else if (this.state[Math.round(place)] === 0) { probes--; lanes = 1; }
        else return;
      }
      let from = place - FIRST + 1, to = place + FIRST - 1;
      if (begun) {
        const at = shareAt(this, film), up = vel < 0;
        from = this.place(timeAt(this, at - (up ? AHEAD : BEHIND) / screens)); to = this.place(timeAt(this, at + (up ? BEHIND : AHEAD) / screens));
      }
      /* a pack asked for where the playhead is now arrives where it was: aim ahead by the time one takes */
      const aim = clamp(place + vel * this.took, from, to);
      while (this.fetching < lanes) {
        const i = this.next(aim, from, to);
        if (i < 0) return;
        if (this.pack) this.fetchPack(Math.floor(i / this.pack.per)); else this.fetchOne(i);
      }
    }
    fetchOne(i) {
      this.state[i] = 1; this.fetching++;
      ask(this.dir + pad(i, 3) + ".webp", { priority: "low", signal: this.stop.signal })
        .then((r) => { this.blob[i] = r.body; this.state[i] = 2; this.have++; }, (e) => { this.state[i] = after(e, this.tries, i); })
        .then(() => { this.fetching--; wake(); });
    }
    /* a pack holds whole frames end to end: each is cut out as its own blob, no bytes copied */
    fetchPack(k) {
      const per = this.pack.per, a = k * per, b = Math.min(this.n, a + per);
      const url = this.dir + "p" + pad(k, 2) + "." + this.pack.ext, alone = lite && !this.fetching && !this.sheetsAsked;
      for (let i = a; i < b; i++) this.state[i] = 1;
      this.fetching++;
      const t0 = performance.now();
      ask(url, { priority: "low", signal: this.stop.signal }).then((r) => {
        this.took += ((performance.now() - t0) / 1000 - this.took) * 0.5;
        if (alone) judge(url, r);
        for (let i = a; i < b; i++) {
          this.blob[i] = r.body.slice(this.at[i], this.at[i] + this.pack.sizes[i], "image/webp");
          this.state[i] = 2; this.have++;
        }
      }).catch((e) => { const left = after(e, this.tries, a); for (let i = a; i < b; i++) this.state[i] = left; })
        .then(() => { this.fetching--; wake(); });
    }
    /* Decode what the playhead is about to need, forget what it has left behind. At rest and at a slow scroll that is every
       picture, nearest first. At speed a picture under the playhead is passed before it is decoded, so the lanes work where
       the playhead will be; and of the pictures there only as many as a screen can show, always the same ones (every 2nd,
       4th, 8th), so that what was decoded for one turn of the loop serves the next. Every other one of those comes first: a
       phone that cannot keep up then shows half as many pictures, not small copies. */
    tend(place, v) {
      const here = Math.round(place), dir = v < 0 ? -1 : 1, speed = Math.abs(v), fine = strideAt(speed), coarse = reachAt(speed);
      const ahead = Math.min((this.budget - 8) * fine, Math.max(10, Math.ceil(speed * 0.35)));
      const lead = Math.min(ahead - 1, Math.floor(speed * this.slow));      // pictures passed while one is being decoded
      const want = [];
      if (speed < 30) want.push(here, here + dir, here - dir);
      for (const every of coarse > fine ? [coarse, fine] : [fine]) {
        for (let j = lead; j <= ahead; j++) if ((here + dir * j) % every === 0) want.push(here + dir * j);
      }
      if (fine === 1) for (let j = 0; j <= 5; j++) want.push(here - dir * j);
      const keep = new Set(want);
      for (const i of keep) {
        if (this.busy.size >= DECODES) break;
        if (i < 0 || i >= this.n || this.state[i] !== 2 || this.pic.has(i) || this.busy.has(i)) continue;
        this.busy.add(i); smooth.decodes++;
        const t0 = performance.now();
        decode(this.blob[i]).then((bm) => { this.slow += (Math.min(0.2, (performance.now() - t0) / 1000) - this.slow) * 0.2; if (this.live()) { this.pic.set(i, bm); dirty = true; } else release(bm); },
          () => { if (++this.bad[i] > 2) { this.state[i] = 3; this.blob[i] = null; } })      // these bytes are not a picture: leave them
          .then(() => { this.busy.delete(i); wake(); });
      }
      if (this.pic.size > this.budget) {
        /* what the playhead has passed goes first. With a stride of two the pictures between lie further ahead than the
           passed ones lie behind: thrown out by distance alone, they were decoded two or three times each */
        const cost = (i) => Math.abs(i - place) * ((i - place) * dir < 0 ? 4 : 1);
        const far = Array.from(this.pic.keys()).filter((i) => !keep.has(i)).sort((a, b) => cost(b) - cost(a));
        for (const i of far.slice(0, this.pic.size - this.budget)) { release(this.pic.get(i)); this.pic.delete(i); }
      }
    }
    /* a film time as a place among the pictures: 12.5 = halfway between pictures 12 and 13 */
    place(time) {
      const t = this.t, n = this.n;
      if (time <= t[0]) return 0;
      if (time >= t[n - 1]) return n - 1;
      let a = 0, b = n - 1;
      while (b - a > 1) { const m = (a + b) >> 1; if (t[m] <= time) a = m; else b = m; }
      return a + (time - t[a]) / (t[b] - t[a]);
    }
    nearest(place, reach) {
      const here = Math.round(place);
      for (let d = 0; d <= reach; d++) {
        if (this.pic.has(here - d)) return here - d;
        if (this.pic.has(here + d)) return here + d;
      }
      return -1;
    }
  }

  /* ---------------------------------------------------------------- which pictures */
  function kindNow() { return upright.matches ? "s" : "w"; }

  /* Another room, or another shape after a turn of the phone. The picture on screen stays until the new set has one of
     its own for this place: an emptied stage would flash on a fast line and stand for seconds on a slow one. */
  function use(room, kind) {
    const key = room + "/" + kind;
    if (!stores[key]) stores[key] = new Store(room, kind, metas[room]);
    for (const s of [store, coming]) if (s && s !== stores[key]) s.halt();
    if (coming && coming !== stores[key]) coming.drop();
    coming = stores[key] === store ? null : stores[key];
    press(room);
    if (!store) take();
    wake();
  }
  function take() {
    const old = store;
    store = coming; coming = null;
    if (old) old.drop();
    blur();
    root.dataset.room = store.room;
    ranges(store.meta);
    counts(track);
    frameRects();
    read();
    film = old ? clamp(film, store.t[0], store.t[store.n - 1]) : target;      // opened in the middle (a reload, Back): be there, do not run there
    p = store.place(film); lastPlace = store.place(target);
    drawn = ""; dirty = true;
    rests();
    if (onset) onset({ meta: store.meta, set: store.set, kind: store.kind, room: store.room, first: store.t[0], last: store.t[store.n - 1] });
  }
  function press(room) { for (const b of pills) b.setAttribute("aria-pressed", String(b.dataset.room === room)); }

  /* a room chosen with the pill. Its index is asked for now, not before: most visitors never see the other room */
  let wanted = "";
  async function choose(room) {
    if (dead) return;
    wanted = room; press(room);
    if (!store) return;                            // tapped before the film was here: start() sees to it
    if (!metas[room]) metas[room] = await index(room, 2);
    if (wanted !== room || dead) return;           // another one was tapped meanwhile
    if (!metas[room]) { press((coming || store).room); return; }
    begin();
    lineRest = lineFails = 0;
    use(room, kindNow());
    try { sessionStorage.setItem("ddc-film-room", room); } catch (e) { /* a frame that may not: nothing is remembered */ }
    tell("room", { room });
  }

  /* the frames each card stands for travel with the pictures (meta.cards, by the li's data-card). data-from and data-to
     on the li win over them: then the page answers for its own numbers when the film changes */
  function ranges(meta) {
    const set = new Map((meta.cards || []).map((c) => [c.id, c])), lost = [];
    for (const c of cards) {
      const own = c.el.dataset, r = set.get(own.card) || {};
      c.from = own.from ? +own.from : r.from; c.to = own.to ? +own.to : r.to; c.shown = -1;
      if (!(c.to > c.from)) lost.push(own.card || "?");
    }
    const marks = Object.assign(typedMarks(), meta.marks);
    for (const c of cards) if (c.moves) c.moves.bind(marks, lost);
    if (lost.length) console.warn("no frames for the cards or marks " + lost.join(", ") + " in " + store.base + "meta.json: python3 tools/scroll_frames.py --meta <set dir>");
  }
  function typedMarks() {
    try { return JSON.parse(track.dataset.marks || "{}"); } catch (e) { console.warn("data-marks is no JSON: " + track.dataset.marks); return {}; }
  }
  /* numbers in the text that belong to the piece, not to the page: <span data-count="fittings" data-one="…" data-few="…"
     data-many="…">; the word follows the number by the rules of the page's language */
  function counts(where) {
    const facts = store.meta.facts || {};
    for (const e of where.querySelectorAll("[data-count]")) {
      const n = facts[e.dataset.count];
      if (n === undefined) continue;
      const tongue = (e.closest("[lang]") || document.documentElement).lang || "en";
      const word = e.dataset[new Intl.PluralRules(tongue).select(n)] || e.dataset.other || e.dataset.many;
      e.textContent = word ? n + " " + word : String(n);
    }
  }

  /* ---------------------------------------------------------------- where the page is */
  /* The track's height comes from player.css, in small-window units: a phone's toolbar that folds away changes nothing
     here. When it does change (the phone is turned, the window resized), the film goes back to the same moment. */
  function measure() {
    const w = track.offsetWidth, h = track.offsetHeight;
    if (!h || (w === wide && h === high)) return;
    const rule = getComputedStyle(track), hold = parseFloat(rule.getPropertyValue("--hold")) || 0;
    const time = target, was = high, end = top + was, tall = was / (1 + screens + hold);      // as it was before the change
    screens = parseFloat(rule.getPropertyValue("--screens")) || 1;
    const vh = h / (1 + screens + hold);
    wide = w; high = h; travel = vh * screens;
    if (store && was) {
      if (time > store.t[0] && time < store.t[store.n - 1]) go(time);
      else if (time > store.t[0]) {      // on the last picture, or below the film: to the same place in what follows it
        const to = end <= 0 ? end : end > tall ? vh + (end - tall) * vh / tall : end * vh / tall;
        jump(document.scrollingElement.scrollTop + track.getBoundingClientRect().bottom - to);
      }
    }
    const s = coming || store;
    if (s && s.kind !== kindNow()) use(s.room, kindNow());
    frameRects();
    read(); dirty = true; wake();
  }
  /* the cards that stand in a part of the picture (data-side="screen"): that part in px of the stage, by the fit the
     picture has (object-fit: cover). Asked for when a set or a size changes, never while the film runs */
  function frameRects() {
    if (!store) return;
    let box = null, on = null;
    for (const c of cards) {
      if (!c.moves || !c.moves.rect) continue;
      if (!box) { box = pic.getBoundingClientRect(); on = stage.getBoundingClientRect(); }
      const [W, H] = store.set.size, k = Math.max(box.width / W, box.height / H);
      const x = box.left - on.left + (box.width - W * k) / 2, y = box.top - on.top + (box.height - H * k) / 2, [l, t, r, b] = c.moves.rect;
      const put = { l: x + l * W * k, t: y + t * H * k, w: (r - l) * W * k, h: (b - t) * H * k };
      for (const n in put) c.el.style.setProperty("--film-rect-" + n, put[n].toFixed(1) + "px");
    }
  }
  /* the scroll and the film: which film time stands at a share of the scroll, and the other way round (data-pace) */
  function timeAt(s, share) {
    const t0 = s.t[0], t1 = s.t[s.n - 1], x = clamp(share, 0, 1);
    if (!paced) return t0 + x * (t1 - t0);
    let a = 0, b = pace.length - 1;
    while (b - a > 1) { const m = (a + b) >> 1; if (pace[m] <= x) a = m; else b = m; }
    return x >= 1 ? t1 : t0 + (a + (x - pace[a]) / (pace[b] - pace[a])) / (pace.length - 1) * (t1 - t0);
  }
  function shareAt(s, time) {
    const t0 = s.t[0], x = clamp((time - t0) / (s.t[s.n - 1] - t0), 0, 1);
    if (!paced) return x;
    const i = Math.min(pace.length - 2, Math.floor(x * (pace.length - 1)));
    return pace[i] + (x * (pace.length - 1) - i) * (pace[i + 1] - pace[i]);
  }
  /* bring the scroll to a film time */
  function placeOf(time) { return document.scrollingElement.scrollTop + track.getBoundingClientRect().top + travel * shareAt(store, time); }
  function go(time) { jump(placeOf(time)); }

  /* ---------------------------------------------------------------- the nudge */
  /* A picture that stands still in a full window looks like a clip that is over. So at rest, until the last card, the
     nudge says that there is more below; it goes as soon as the page moves, and comes later once the reader has shown
     that he knows. */
  let nudgeAt = 0;
  const tail = () => store.t[store.n - 1];
  const sheeted = () => !!sheet && sheet.offsetHeight > 0;
  /* It never lies on the words: in the middle where there is room, else at the right margin, else there without its word, last of all higher up that margin.
     Measured when it is about to show, while the page rests */
  function nudge(yes) {
    if (!more) return;
    if (yes) {
      const words = [], range = document.createRange();
      for (const c of cards) if (c.shown > 0) for (const e of c.el.children) { range.selectNodeContents(e); words.push(...range.getClientRects()); }
      for (const at of cards.length || target < tail() ? ["", "right", "bare", 60, 110, 160, 210] : ["bare"]) {
        more.dataset.at = at > 0 ? "bare" : at;
        more.style.setProperty("--up", (at > 0 ? at : 0) + "px");
        const m = more.getBoundingClientRect();      // hidden, it stands 8 px lower than it will
        if (!words.some((w) => w.width && w.left < m.right + 6 && w.right > m.left - 6 && w.top < m.bottom && w.bottom > m.top - 10)) break;
      }
    }
    more.classList.toggle("on", yes);
  }
  function rests() {
    clearTimeout(nudgeAt); nudge(false);
    if (sheet && sheet.classList.contains("on")) { nudgeAt = setTimeout(() => raise(!dead && sheet.classList.contains("on")), 600); return; }      // the words have come to their place
    if (!more || !store || dead) return;
    const end = cards.length ? cards[cards.length - 1].from : sheeted() ? tail() : Infinity;
    if ( !(top < innerHeight * .4 && top + high > innerHeight) || !(target < end)) return;
    nudgeAt = setTimeout(() => nudge(!dead && seen), shareAt(store, target) < .5 ? NUDGE : NUDGE_LATER);
  }
  /* a tap on it plays the film on to the next card, at the pace of a calm hand; any touch, wheel or key takes over */
  let gliding = 0;
  function halt() { gliding++; }
  function glide() {
    if (!store) return;
    const mid = (c) => (Math.max(c.from, store.t[0]) * .55 + Math.min(c.to, store.t[store.n - 1]) * .45);
    const next = cards.find((c) => c.to > c.from && c.from > film);      // new words with every tap, never the same card twice
    const stop = next ? mid(next) : [...stops, tail()].find((x) => x > film + 1);
    if (stop === undefined) { leave(); return; }
    tell(says_ + "more", { frame: Math.round(film) });
    run(placeOf(stop));
  }
  /* past the film, to where the next section begins */
  function leave() {
    tell(says_ + "next");
    run(document.scrollingElement.scrollTop + track.getBoundingClientRect().bottom);
  }
  function run(y1) {
    const y0 = document.scrollingElement.scrollTop, ms = clamp(700 + 1300 * Math.abs(y1 - y0) / innerHeight, 900, 3200);
    const turn = ++gliding, t0 = performance.now();
    if (calm.matches) { jump(y1); return; }
    const step = (now) => {
      if (turn !== gliding || dead) return;
      const x = clamp((now - t0) / ms, 0, 1);
      jump(y0 + (y1 - y0) * x * x * (3 - 2 * x));
      if (x < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* ---------------------------------------------------------------- the next sheet */
  /* it comes once the last card stands; without cards, on the last picture */
  function sheetFrom() {
    const c = cards[cards.length - 1];
    return c ? c.from + (Math.min(c.to, tail()) - c.from) * .05 : tail() - .5;
  }
  /* the colours of what stands below the track, whatever that is: the first thing after it that has a height */
  function dye() {
    let e = track, n = null;
    for (; e && e !== document.body && !n; e = e.parentElement) for (n = e.nextElementSibling; n && !n.offsetHeight; n = n.nextElementSibling);
    if (!n) return;
    sheet.style.color = getComputedStyle(n).color;
    for (e = n; e; e = e.parentElement) {
      const c = getComputedStyle(e).backgroundColor;
      if (!/^(transparent|rgba\(.*, 0\))$/.test(c)) { sheet.style.backgroundColor = c; return; }
    }
  }
  /* on a low window the last words would end under the sheet: they and nothing else move up by as much */
  let lift = 0;
  function peek() {
    const yes = !!store && !dead && sheeted() && film >= sheetFrom(), was = sheet.classList.contains("on");
    if (yes === was) return;
    if (yes) dye();
    sheet.classList.toggle("on", yes);
    stage.classList.toggle("v2-film-ending", yes);
    raise(yes);
  }
  function raise(yes) {
    const c = cards[cards.length - 1];
    if (!c) return;
    let low = 0;
    const range = document.createRange();
    if (yes) for (const e of c.el.children) { range.selectNodeContents(e); for (const r of range.getClientRects()) if (r.width > 1) low = Math.max(low, r.bottom); }
    const by = yes ? clamp(Math.ceil(low + lift + 10 - (stage.getBoundingClientRect().bottom - sheet.offsetHeight)), 0, 72) : 0;
    if (by === lift) return;
    lift = by;
    stage.style.setProperty("--lift", -by + "px");
  }

  /* The film takes --screens windows of scroll; for the last --hold of them the last picture stands. Where the track is
     is asked every time: what stands above it may grow (a late picture, an opened answer) and no event tells of it */
  function read() {
    if (high && track.offsetHeight !== high) { measure(); return; }      // the window has changed and nobody has said so yet
    const y = top = track.getBoundingClientRect().top;
    const was = seen;
    seen = y < innerHeight && y + high > 0;
    if (was && !seen && begun) for (const s of [store, coming]) if (s) s.halt();      // out of the window: what is on its way is not worth its bytes
    if (!store) return;
    const t0 = store.t[0];
    const t = timeAt(store, -y / travel);
    if (t !== target) { target = t; lastMove = performance.now(); if (t > t0 && seen) begin(); }
  }

  /* ---------------------------------------------------------------- the loop */
  function wake() { if (!running && !dead) { running = true; last = 0; requestAnimationFrame(tick); } }

  function tick(now) {
    if (dead) return;
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 1 / 60;
    const gap = last ? now - last : 0;
    last = now;
    read();
    if (!store) { running = false; return; }
    const resting = (now - lastMove) / 1000 > REST_AFTER;
    if (coming) {                         // the line is the new set's; it takes over with its first picture for this place
      const q = coming.place(film), rest = Math.round(coming.place(target));      // where the playhead is, and the picture it is coming to
      coming.pump(q); coming.tendSheets(q, 0, 1);
      if (coming.sheetState[coming.sheetOf(q)] === 3) coming.tend(q, 0);
      if (resting && seen) coming.early(rest);
      if (!near || coming.small(q) || coming.pic.has(Math.round(q)) || (resting && coming.sharpUrl.has(rest))) take();
      else if (coming.idle() && performance.now() >= lineRest) use(store.room, store.kind);      // it cannot be had: stay in this one
      /* another room, and three requests in a row lost: say so. The switch goes back to the room that is on screen; a tap asks again */
      else if (coming.room !== store.room && coming.idle() && lineFails >= 3) use(store.room, store.kind);
    }

    // where the playhead should be: on the scroll position, or on the nearest picture once the hand rests
    const place = store.place(target);
    const goal = resting ? store.t[Math.round(place)] : target;
    const before = film, leap = Math.abs(shareAt(store, goal) - shareAt(store, film)) > LEAP / screens;
    if (leap) { store.halt(); vel = 0; lastPlace = place; }       // be there at once: the film in between is neither shown nor fetched
    film = seen && !leap ? film + (goal - film) * (1 - Math.exp(-dt / TAU)) : goal;
    if (Math.abs(goal - film) < (resting ? 0.03 : 0.004)) film = goal;      // draw() shows one whole picture from 0.03 on
    p = store.place(film);
    if (film === goal && resting) p = Math.round(p);       // exactly on a picture, whatever the division left
    /* pictures a second: what decoding has to keep up with. Two frames can carry one time (a frame the browser forces after
       a resize, a clock a browser has blunted): such a frame tells nothing of the speed, and what moved in it is counted
       with the next one. Divided by its length it made the speed 0/0, for good, and no frame was asked for again. */
    if (dt >= 0.001) { const v = (place - lastPlace) / dt; lastPlace = place; vel += (v - vel) * 0.35; }
    if (!(Math.abs(vel) >= 0.05)) vel = 0;      // written this way round, it also takes what is no number
    if (film !== before) dirty = true;

    if (film !== before && gap) {         // smoothness is measured only while the picture moves
      smooth.frames++; smooth.time += gap; if (gap > smooth.worst) smooth.worst = gap;
    }

    if (near) {
      if (!coming) store.pump(p);
      store.tend(p, vel);
      store.tendSheets(p, vel);
    }
    // the hand rests: ask for the sharp version of the picture the playhead is coming to; the moment it moves, take it off
    if (resting && seen && begun) focus(Math.round(store.place(goal))); else blur();
    if (dirty) draw();
    if (begun && !live && (drawn || sharpOn >= 0)) { live = true; stage.classList.add("v2-film-live"); }      // the poster has done its work
    says();
    if (sheet && (film !== before || resting)) peek();
    if (ran && film !== before) ran.style.setProperty("--ran", shareAt(store, film).toFixed(4));
    if (onframe && film !== before) onframe(film);
    if (line) {      // the thin line at the top: only while a stand-in is on screen and the real picture is on its way
      const s = coming || store;
      line.classList.toggle("v2-film-busy", begun && seen && !lite && s.fetching + s.sheetsAsked > 0 && (s === coming || !/^[fx]/.test(drawn)));
    }

    // nothing moves and nothing is on its way: sleep. A scroll, an arrival or the end of a pause in the line wakes it
    const settled = film === goal && resting && store.idle() && (sharpAsk < 0 || sharpOn === sharpAsk) && (!coming || performance.now() < lineRest)
      && !(lite && !thrifty && probes && begun && seen && now - lastMove < 1200);
    if (settled) { running = false; if (onrest) onrest(smooth); } else requestAnimationFrame(tick);
  }

  /* a canvas is emptied when its size is set: it takes the new set's only when there is something to put on it */
  function fit() {
    const [W, H] = store.set.size;
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
  }

  /* what is drawn is noted by its true number: x12.4 a blend, f12 the frame itself, n12 its neighbour in its place, s3 the small copy 3 */
  function draw() {
    const [W, H] = store.set.size, s = store;
    const i0 = clamp(Math.floor(p), 0, s.n - 1), i1 = Math.min(s.n - 1, i0 + 1), f = p - i0;
    const A = s.pic.get(i0), B = s.pic.get(i1);
    let what = "";
    ctx.globalAlpha = 1;
    if (A && B && f > 0.03 && f < 0.97) {
      fit(); ctx.drawImage(A, 0, 0, W, H); ctx.globalAlpha = f; ctx.drawImage(B, 0, 0, W, H); ctx.globalAlpha = 1;
      what = "x" + p.toFixed(3); smooth.blend++;
    } else {
      const here = f < 0.5 ? i0 : i1;
      const i = s.pic.has(here) ? here : s.nearest(p, reachAt(Math.abs(vel)));
      if (i >= 0) {
        fit(); ctx.drawImage(s.pic.get(i), 0, 0, W, H);
        what = (i === here ? "f" : "n") + i; if (i === here) smooth.whole++; else smooth.near++;
      } else {
        const sm = s.small(p);
        if (sm) {
          const [cw, ch] = s.set.cell;
          fit(); ctx.imageSmoothingQuality = "high";
          ctx.drawImage(sm[0], sm[1] + 0.5, sm[2] + 0.5, cw - 1, ch - 1, 0, 0, W, H);
          what = "s" + sm[3]; smooth.small++;
        } else smooth.none++;
      }
    }
    // a settled playhead with only a stand-in on screen stays dirty until its frame arrives
    dirty = what === "" || (/^[sn]/.test(what) && s.state[Math.round(p)] !== 3);
    if (what) drawn = what;
  }

  /* the sharp picture over the moving one: asked for as soon as the hand rests, shown when it has been decoded and the
     playhead has arrived, gone the moment the playhead moves */
  function focus(i) {
    const s = store;
    if (!s.set.sharp || sharpNone === i) return;
    if (sharpAsk !== i) {
      if (performance.now() < lineRest) return;
      blur();
      sharpAsk = i; sharpStop = new AbortController();
      const turn = ++sharpTurn, t0 = performance.now();
      s.sharp(i, sharpStop.signal).then((url) => {
        if (turn !== sharpTurn) return null;
        sharpEl.src = url;
        return sharpEl.decode ? sharpEl.decode() : null;
      }).then(() => {
        if (turn !== sharpTurn) return;
        sharpHere = i;
        if (!drawn) { fit(); ctx.drawImage(sharpEl, 0, 0, canvas.width, canvas.height); }      // nothing else is here yet: better this one under a moving hand than none
        smooth.sharp++; smooth.sharpMs += performance.now() - t0;
        wake();
      }).catch((e) => {
        if (turn !== sharpTurn) return;
        sharpAsk = -1;
        if (e instanceof TypeError) lineDown(); else sharpNone = i;      // the line: once more later. Else none for this one: it rests as it is
      });
    }
    if (sharpHere === i && sharpOn !== i && film === s.t[i]) { sharpEl.classList.add("on"); sharpOn = i; }
  }
  function blur() {
    sharpNone = -1;
    if (sharpAsk === -1) return;
    sharpTurn++; sharpAsk = sharpHere = sharpOn = -1;
    sharpStop.abort();
    sharpEl.classList.remove("on");
  }

  /* ---------------------------------------------------------------- the words */
  /* a card fades in and out over a few film frames; the first is there when the film opens and the last stays. Only the
     card that stands takes the pointer: they all lie in one place, and a link must not be caught by an unseen one */
  function says() {
    const t0 = store.t[0], t1 = store.t[store.n - 1], h = FADE / 2;
    if ((film >= cut) !== past) { past = !past; track.toggleAttribute("data-after-cut", past); }
    cards.forEach((c, k) => {
      if (c.moves && !calm.matches) { stir(c, k, t0, t1); return; }
      const a = !(c.to > c.from) ? 0
        : (c.from <= t0 ? 1 : clamp((film - c.from + h) / FADE, 0, 1)) * (c.to >= t1 ? 1 : clamp((c.to - film + h) / FADE, 0, 1));
      const o = Math.round(a * 100) / 100;
      const close = film > c.from - 3 * FADE && film < c.to + 3 * FADE;
      if (close !== c.close) { c.close = close; c.el.classList.toggle("v2-film-close", close); }
      if (o === c.shown) return;
      c.shown = o; c.el.style.opacity = o;
      stands(c, k, o);
    });
  }
  function stands(c, k, o) {
    c.el.classList.toggle("v2-film-now", o >= 0.5);
    if (o >= 0.5 && begun && !c.told && told.includes(k + 1)) { c.told = true; tell("b" + pad(k + 1, 2)); }
  }
  /* A card with data-motion. The li itself is only there or not there; its lines come and go by the numbers set here.
     Away from the playhead nothing is worked out, and nothing is ever written that has not changed */
  function stir(c, k, t0, t1) {
    const close = film > c.from - 3 * FADE && film < c.to + 3 * FADE;
    if (!close && !c.close && c.shown >= 0) return;      // one last time as the playhead leaves: a leap must not strand it half shown
    if (close !== c.close) { c.close = close; c.el.classList.toggle("v2-film-close", close); }
    const m = c.moves, has = c.to > c.from, u = has ? clamp((film - c.from) / (c.to - c.from), 0, 1) : 0, opens = c.from <= t0;
    const come = !has ? 0 : opens ? 1 : easeOut(u / IN), go = !has ? 0 : c.to >= t1 ? 1 : easeOut((1 - u) / OUT);
    m.put(c.el, "--u", Math.round(u * 100) / 100);
    m.put(c.el, "--in", come);
    m.put(c.el, "--in2", !has ? 0 : opens ? 1 : easeOut((u - LATER) / IN));
    m.put(c.el, "--out", go);
    m.run(film, c.from, opens);
    const o = Math.round(come * go * 100) / 100, there = come * go > 0 ? 1 : 0;
    if (there !== m.there) { m.there = there; c.el.style.opacity = there; }
    if (o !== c.shown) { c.shown = o; stands(c, k, o); }
  }
  /* a link in a card reached with the keyboard or a screen reader: the film goes to that card */
  on(track, "focusin", (e) => {
    const c = store && cards.find((x) => x.el.contains(e.target));
    if (c && c.to > c.from && c.shown < 0.5) go((Math.max(c.from, store.t[0]) + Math.min(c.to, store.t[store.n - 1])) / 2);
  });

  /* A link that leads across the film, the skip link first of all, goes there at once: on a page that scrolls smoothly
     it would run through the whole film and fetch it on the way */
  on(document, "click", (e) => {
    const a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a || e.defaultPrevented) return;
    if (a.classList.contains("v2-film-skip")) tell("skip", { frame: Math.round(film) });
    const to = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (!to) return;
    const r = track.getBoundingClientRect(), y = to.getBoundingClientRect().top;
    if ((r.bottom > 0 && y >= r.bottom - 1) || (r.top < 0 && y <= r.top)) {
      const h = document.documentElement, was = h.style.scrollBehavior;
      h.style.scrollBehavior = "auto";
      setTimeout(() => { h.style.scrollBehavior = was; }, 60);
    }
  });

  /* ---------------------------------------------------------------- start and end */
  /* a room's index, asked again for a few seconds when the line or the host is down */
  async function index(room, more = 4) {
    for (let i = 0; !dead; i++) {
      try { return (await ask(BASE + room + "/meta.json", { json: true, signal: life.signal })).body; } catch (e) {
        if (i >= more || e instanceof SyntaxError || (e.status && e.status < 500)) break;
        await new Promise((ok) => { setTimeout(ok, 500 * 2 ** i); addEventListener("online", ok, { once: true }); });
      }
    }
    return null;
  }
  /* no film: the track folds back into the list of cards. Not under a reader's feet: whoever is inside it keeps the
     poster until he has left */
  function plain() {
    const r = track.getBoundingClientRect();
    if (r.top < -1 && r.bottom > 0) { on(window, "scroll", () => { if (!dead) plain(); }, { once: true, passive: true }); return; }
    const end = r.bottom;
    document.documentElement.classList.remove("film-on");
    if (end <= 0) jump(document.scrollingElement.scrollTop + track.getBoundingClientRect().bottom - end);
    destroy();
  }
  function destroy() {
    if (dead) return;
    dead = true;
    life.abort(); eye.disconnect(); if (size) size.disconnect();
    clearTimeout(nudgeAt); nudge(false);
    if (sheet) { sheet.classList.remove("on"); stage.classList.remove("v2-film-ending"); stage.style.removeProperty("--lift"); }
    if (sharpStop) sharpStop.abort();
    for (const s of Object.values(stores)) { s.halt(); s.drop(); for (const url of s.sharpUrl.values()) URL.revokeObjectURL(url); }
    sharpEl.remove(); stage.classList.remove("v2-film-live"); track.removeAttribute("data-after-cut");
    for (const c of cards) { if (c.moves) c.moves.rest(); c.el.style.opacity = ""; c.el.classList.remove("v2-film-now", "v2-film-close"); }
  }

  async function start() {
    const rooms = [root.dataset.room].concat(pills.map((b) => b.dataset.room)).filter((r, i, all) => r && all.indexOf(r) === i);
    let first = "";
    for (const r of rooms) if (!first && !dead && (metas[r] = await index(r, r === rooms[0] ? 4 : 0))) first = r;
    if (dead) return;
    if (!first) { plain(); return; }
    measure();
    use(first, kindNow());
    if (wanted && wanted !== first) choose(wanted);
  }
  let started = false;
  const eye = new IntersectionObserver((all) => {
    near = all[all.length - 1].isIntersecting;
    if (near) { if (!started) { started = true; start(); } read(); wake(); }
    else for (const s of [store, coming]) if (s) { s.halt(); s.drop(); }
  }, { rootMargin: NEAR });
  eye.observe(track);
  const size = typeof ResizeObserver === "function" ? new ResizeObserver(() => { measure(); frameRects(); }) : null;
  if (size) { size.observe(track); size.observe(pic); }      // the picture grows with a tablet's folding toolbar, the track does not

  /* back on the page, back on the line, a canvas the browser had emptied: draw, and ask at once for what is missing */
  function again() { lineRest = lineFails = 0; dirty = true; wake(); }
  for (const [who, what] of [[window, "online"], [window, "pageshow"], [document, "visibilitychange"], [canvas, "contextrestored"]]) on(who, what, again);
  on(window, "scroll", () => { read(); if (seen && store) begin(); if (near) { rests(); wake(); } }, { passive: true });
  on(window, "resize", measure);
  if (sheet) on(sheet, "click", leave);
  if (more) {
    on(more, "click", glide);
    for (const what of ["wheel", "touchstart", "pointerdown", "keydown"]) on(window, what, halt, { passive: true });
  }
  on(calm, "change", () => { for (const c of cards) if (c.moves) { c.moves.rest(); c.shown = -1; } frameRects(); if (near) wake(); });
  for (const b of pills) on(b, "click", () => choose(b.dataset.room));

  return {
    room: choose, go(frame) { if (store) go(frame); }, counts, destroy,
    /* for tools/dev/selftest.py */
    probe: () => ({ store, coming, film, target, p, vel, drawn, sharpOn, sharpEl, canvas, ctx, cards, travel, screens, high, begun, live, lite, near, seen, running, smooth, dead }),
  };
}

window.ddcFilm = { mount };
})();
