// Which season it is, by the calendar of New York. Runs inside the page, right after the first screen, so only one picture loads and nothing jumps.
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
  var im = el('scene'), pr = el('print');
  im.alt = s.alt;
  if (s.pos) im.style.objectPosition = s.pos;
  if (s.up) im.parentNode.className += ' sn-up';
  im.sizes = '(min-width:900px) 560px, 100vw';
  im.srcset = '/seasons/' + s.id + '-800.webp 800w, /seasons/' + s.id + '-1200.webp 1200w';
  im.src = '/seasons/' + s.id + '-800.webp';
  pr.src = '/seasons/s-' + s.story + '-240.webp';
  document.documentElement.style.setProperty('--season', s.tint);
  el('eyebrow').textContent = s.eyebrow;
  if (s.line) { el('line').textContent = s.line; el('line').hidden = false; }
  try {
    var by = orderBy(cfg, s, t);
    if (by) { el('order').textContent = s.order_by.text_template.replace('{date}', new Date(by).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', day: 'numeric' })); el('order').hidden = false; }
  } catch (e) {}
})(this);
