// A light tick under the finger. Android has the Vibration API. An iPhone gives a web page one haptic only: the tick of a
// switch (<input type="checkbox" switch>) that a real finger flips, by a tap or by dragging across its middle.
// The drag is adapted from "vibration" by Ilyasse, MIT License: github.com/ilyassesalama/vibration
// Not tied to "reduce motion": the phone has its own setting for haptics, and it is obeyed by itself.
const WIDTH = 4000, HOLD = 250;            // px of the switch under a drag; ms before WebKit starts to follow it
const SWITCH = '-webkit-appearance:none;appearance:none;position:absolute;margin:0;padding:0;border:0;opacity:0;top:0;height:100%;';
const REST = SWITCH + 'left:0;width:100%';
const PAD = 'position:absolute;display:block;overflow:hidden;touch-action:pan-y;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;';
const android = typeof navigator.vibrate === 'function' && navigator.maxTouchPoints > 0;
export const iphone = !android && navigator.maxTouchPoints > 0 && 'switch' in HTMLInputElement.prototype && CSS.supports('-webkit-touch-callout', 'none');

const makeSwitch = () => {
  const s = document.createElement('input');
  s.type = 'checkbox'; s.setAttribute('switch', ''); s.tabIndex = -1;
  return s;
};

let drag = null, last = 0;

/** One tick: `ms` is its weight on Android; an iPhone has a single strength and ticks from here only during a drag. */
export function tick(ms = 8) {
  const now = performance.now();
  if (now - last < 38) return;
  if (android) { last = now; navigator.vibrate(ms); } else if (drag && now - drag.since >= HOLD) { last = now; drag.want = true; }
}

/** iPhone: an unseen label over a thing to tap. It is there before the finger comes, so the tap flips its switch and ticks. */
export function tapPad(parent, then) {
  const l = document.createElement('label'), s = makeSwitch();
  l.setAttribute('aria-hidden', 'true');
  l.style.cssText = PAD + 'left:0;top:0;width:100%;height:100%';
  s.style.display = 'none';
  l.append(s); parent.append(l);
  if (then) l.addEventListener('click', (e) => { if (e.target === l) then(); });       // the second click is the switch's own
  return l;
}

/** iPhone: covers a part of the picture with an unseen switch. While a finger drags there, every tick moves the switch
 *  so that the next movement crosses its middle; a plain tap flips it. Pointer events go on to the parent as before. */
export function dragPad(parent) {
  const host = document.createElement('div'), s = makeSwitch();
  host.setAttribute('aria-hidden', 'true');
  host.style.cssText = PAD;
  s.style.cssText = REST;
  host.append(s); parent.append(host);
  const place = () => {
    s.style.cssText = `${SWITCH}left:${drag.x - host.getBoundingClientRect().left - WIDTH * (drag.side ? 0.75 : 0.25)}px;width:${WIDTH}px`;
    void s.offsetWidth;                                    // WebKit reads the place right after this event
  };
  const mine = (e) => [...e.changedTouches].find((t) => drag && t.identifier === drag.id);
  const o = { capture: true, passive: true };
  let back = 0;
  host.addEventListener('touchstart', (e) => {
    if (drag || e.targetTouches.length !== 1) return;
    clearTimeout(back);
    const t = e.changedTouches[0];
    drag = { id: t.identifier, x: t.clientX, from: t.clientX, far: false, since: performance.now(), side: 0, want: false };
    place();
  }, o);
  host.addEventListener('touchmove', (e) => {
    const t = mine(e);
    if (!t) return;
    drag.x = t.clientX;
    if (Math.abs(drag.x - drag.from) >= 7) drag.far = true;
    if (drag.want) { drag.want = false; drag.side ^= 1; }
    place();
  }, o);
  const end = (e) => {
    if (!mine(e)) return;
    const d = drag;
    drag = null;
    if (d.far || e.type === 'touchcancel') { s.style.display = 'none'; void s.offsetWidth; }       // after a pull the switch lets go: no click of its own
    clearTimeout(back);
    back = setTimeout(() => { s.style.cssText = REST; }, d.far ? Math.max(0, d.since + HOLD + 50 - performance.now()) : 700);
  };
  host.addEventListener('touchend', end, o); host.addEventListener('touchcancel', end, o);
  return host;
}
