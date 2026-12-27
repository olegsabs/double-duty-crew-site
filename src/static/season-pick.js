// Which season it is, by the calendar of New York. Runs inside the page, right after the first screen, so the words are right from the first paint.
(function (root) {
  var DAY = 864e5;
  function utc(y, m, d) { return Date.UTC(y, m - 1, d); }
  function nth(y, m, weekday, n) { return utc(y, m, 1 + (weekday - new Date(utc(y, m, 1)).getUTCDay() + 7) % 7 + 7 * (n - 1)); }
  var ANCHOR = {
    mothers_day: function (y) { return nth(y, 5, 0, 2); },
    fathers_day: function (y) { return nth(y, 6, 0, 3); },
    thanksgiving: function (y) { return nth(y, 11, 4, 4); }
  };
  function md(t) { return new Date(t).toISOString().slice(5, 10); }
  function fits(rule, t) {
    if (rule.anchor) {
      var a = ANCHOR[rule.anchor](new Date(t).getUTCFullYear());
      return t >= a + rule.from_days * DAY && t <= a + rule.to_days * DAY;
    }
    var d = md(t);
    return rule.from <= rule.to ? d >= rule.from && d <= rule.to : d >= rule.from || d <= rule.to;
  }
  function pick(cfg, t) {
    for (var i = 0; cfg.on && i < cfg.seasons.length; i++) if (fits(cfg.seasons[i].rule, t)) return cfg.seasons[i];
    return cfg.base;
  }
  // The last day an order still makes it, or null once that day has passed.
  function orderBy(cfg, s, t) {
    if (!cfg.orders || !s.order_by) return null;
    var y = new Date(t).getUTCFullYear(), e = s.order_by.day;
    var a = e ? utc(y, +e.slice(0, 2), +e.slice(3)) : ANCHOR[s.rule.anchor](y);
    var last = a - cfg.days * DAY;
    return t <= last ? last : null;
  }
  function today() {
    var p = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()).split('-');
    return utc(+p[0], +p[1], +p[2]);
  }
  if (typeof module !== 'undefined') { module.exports = { pick: pick, orderBy: orderBy, utc: utc }; return; }

  var cfg = root.DDC_SEASONS, s = cfg.base, t = 0, now = 'base';
  function el(n) { return document.querySelector('[data-sn=' + n + ']'); }
  try {
    t = today();
    s = pick(cfg, t); now = s.id;
    var want = (/[?&]season=([a-z_]+)/.exec(location.search) || [])[1];
    if (want === 'base') s = cfg.base;
    cfg.seasons.forEach(function (x) { if (x.id === want) s = x; });
  } catch (e) { s = cfg.base; }
  cfg.now = now; cfg.shown = s;
  document.documentElement.style.setProperty('--season', s.tint);

  // The first frame of this season's film.
  var top = document.querySelector('[data-sn-film]'), pic = top.querySelector('picture'), film = '/seasons/' + s.film;
  var wide = document.createElement('source'), img = document.createElement('img');
  wide.media = '(min-width:700px)'; wide.srcset = film + '-wide.webp';
  img.width = 720; img.height = 1120; img.alt = pic.dataset.alt;
  img.setAttribute('fetchpriority', 'high');
  pic.append(wide, img);
  img.src = film + '-tall.webp';

  el('eyebrow').textContent = s.eyebrow;
  if (s.line) { el('line').textContent = s.line; el('line').hidden = false; }
  try {
    var by = orderBy(cfg, s, t);
    if (by) { el('order').textContent = s.order_by.text_template.replace('{date}', new Date(by).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', day: 'numeric' })); el('order').hidden = false; }
  } catch (e) {}

  // The film: one size only, after the page. With reduced motion, a data saver or a phone that refuses to autoplay
  // (low power mode) the first frame stays as a picture with a Play button.
  var v = top.querySelector('video'), pause = top.querySelector('.sn-pause'), net = navigator.connection || {};
  var off = matchMedia('(prefers-reduced-motion: reduce)').matches || !!net.saveData || /2g/.test(net.effectiveType || '');
  function show() {
    top.classList.toggle('sn-off', off);
    pause.setAttribute('aria-label', off ? 'Play the film' : 'Pause the film');
    pause.hidden = false;
  }
  function play() {
    if (!v.src) v.src = film + (matchMedia('(min-width:700px)').matches ? '-wide.mp4' : '-tall.mp4');
    var p = v.play();
    if (p) p.catch(function (e) { if (e.name === 'NotAllowedError') { off = true; show(); } });
  }
  v.muted = true;
  v.addEventListener('playing', function () { top.classList.add('sn-on'); show(); });
  pause.addEventListener('click', function () {
    off = !off;
    if (off) v.pause(); else play();
    show();
  });
  if (off) show();
  function start() {
    if (!root.IntersectionObserver) { if (!off) play(); return; }
    new IntersectionObserver(function (e) { if (off) return; if (e[e.length - 1].isIntersecting) play(); else v.pause(); }).observe(top);
  }
  if (document.readyState === 'complete') start(); else root.addEventListener('load', start);
})(this);
