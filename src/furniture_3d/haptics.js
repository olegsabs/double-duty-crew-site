// A light tick under the finger. Android has the Vibration API. An iPhone gives a web page one haptic only: the tick of a
// switch (<input type="checkbox" switch>) that a real finger flips, by a tap or by dragging across its middle.
// The way to borrow that switch is adapted from "vibration" by Ilyasse, MIT License: github.com/ilyassesalama/vibration
const WIDTH = 4000, HOLD = 250;            // px of the switch under a drag; ms before WebKit starts to follow it
const SWITCH = '-webkit-appearance:none;appearance:none;position:absolute;margin:0;padding:0;border:0;opacity:0;';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const android = typeof navigator.vibrate === 'function' && navigator.maxTouchPoints > 0;
export const iphone = !android && navigator.maxTouchPoints > 0 && 'switch' in HTMLInputElement.prototype && CSS.supports('-webkit-touch-callout', 'none');

const makeSwitch = () => {
  const s = document.createElement('input');
  s.type = 'checkbox'; s.setAttribute('switch', ''); s.tabIndex = -1; s.setAttribute('aria-hidden', 'true');
  return s;
};

let drag = null, last = 0;

/** One tick: `ms` is its weight on Android; an iPhone has a single strength. */
export function tick(ms = 8) {
  const now = performance.now();
  if (calm || now - last < 38) return;
  if (android) { last = now; navigator.vibrate(ms); } else if (drag && now - drag.since >= HOLD) { last = now; drag.want = true; }
}

/** iPhone: a label with a switch is put under the lifted finger, and the tap's own click flips it. `then` runs on that click. */
export function tapTick(e, then) {
  if (!iphone || calm || e.pointerType === 'mouse') return false;
  const l = document.createElement('label'), s = makeSwitch();
  l.setAttribute('aria-hidden', 'true');
  l.style.cssText = `position:fixed;z-index:9;left:${e.clientX - 12}px;top:${e.clientY - 12}px;width:24px;height:24px;-webkit-tap-highlight-color:transparent`;
  s.style.display = 'none';
  l.append(s); document.body.append(l);
  l.addEventListener('click', (c) => { c.stopPropagation(); if (c.target === l) { if (then) then(); setTimeout(() => l.remove(), 0); } });
  setTimeout(() => l.remove(), 700);
  return true;
}

/** iPhone: covers a part of the picture with an unseen switch. While a finger drags there, every tick moves the switch
 *  so that the next movement crosses its middle. Pointer events go on to the parent as before. */
export function dragSurface(parent) {
  const host = document.createElement('div'), s = makeSwitch();
  host.style.cssText = 'position:absolute;display:none;overflow:hidden;touch-action:none;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none';
  const rest = SWITCH + 'left:0;top:0;width:100%;height:100%';
  s.style.cssText = rest;
  host.append(s); parent.append(host);
  const place = () => {
    s.style.cssText = `${SWITCH}top:0;left:${drag.x - host.getBoundingClientRect().left - WIDTH * (drag.side ? 0.75 : 0.25)}px;width:${WIDTH}px;height:8px`;
    void s.offsetWidth;                                    // WebKit reads the place right after this event
  };
  const mine = (e) => [...e.changedTouches].find((t) => drag && t.identifier === drag.id);
  const o = { capture: true, passive: true };
  let back = 0;
  host.addEventListener('touchstart', (e) => {
    if (drag || e.targetTouches.length !== 1) return;
    clearTimeout(back);
    const t = e.changedTouches[0];
    drag = { id: t.identifier, x: t.clientX, since: performance.now(), side: 0, want: false };
    place();
  }, o);
  host.addEventListener('touchmove', (e) => {
    const t = mine(e);
    if (!t) return;
    drag.x = t.clientX;
    if (drag.want) { drag.want = false; drag.side ^= 1; }
    place();
  }, o);
  const end = (e) => {
    if (!mine(e)) return;
    const since = drag.since;
    drag = null;
    s.style.display = 'none'; void s.offsetWidth;          // the switch lets go: no click of its own
    clearTimeout(back);
    back = setTimeout(() => { s.style.cssText = rest; }, Math.max(0, since + HOLD + 50 - performance.now()));
  };
  host.addEventListener('touchend', end, o); host.addEventListener('touchcancel', end, o);
  return host;
}
