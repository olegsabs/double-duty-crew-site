// Behaviour measurement for doubledutycrew.com. Loaded only when an analytics id is set in build.py.
// Every event goes to whichever tools are on the page: GA4 (gtag), Microsoft Clarity, and for a
// few strong signals the Meta Pixel. Nothing typed into the form is ever sent, only which step
// the visitor reached.

// The way to the request: where the visitor first came from, the last source that brought them, how many
// visits and which of our pages. It stays in this browser and leaves it only with a sent request
// (app.js and v2.js call ddcPath()), to our own server. Forgotten 90 days after the last visit.
(function () {
  var KEY = 'ddc_path', now = Date.now(), p = null;
  try { p = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  if (!p || typeof p !== 'object' || !p.first || !Array.isArray(p.pages) || !(now - p.at < 90 * 864e5)) p = null;

  function source() {
    var qs = new URLSearchParams(location.search), get = function (k) { return (qs.get(k) || '').toLowerCase().slice(0, 40); };
    var tag = get('utm_source'), medium = get('utm_medium'), host = '';
    try { if (document.referrer) host = new URL(document.referrer).hostname.replace(/^(www|m|l|lm)\./, ''); } catch (e) {}
    if (host === location.hostname.replace(/^www\./, '')) host = '';
    if (/(^|\.)(chatgpt|openai|perplexity|claude|copilot|gemini)\./.test('.' + (tag || host) + '.') || /^copilot\.|^gemini\./.test(host)) return { kind: 'ai', name: tag || host };
    if (qs.get('gclid') || qs.get('gbraid') || qs.get('wbraid')) return { kind: 'ads', name: 'google' };
    if (/^(cpc|ppc|paid.*)$/.test(medium)) return { kind: 'ads', name: tag || host };
    if (tag) return { kind: 'tag', name: tag };
    if (/(^|\.)(google|bing|duckduckgo|yahoo|ecosia|yandex|baidu)\.[a-z.]+$|^search\.brave\.com$/.test(host)
      && !/^(mail|docs|accounts|drive)\./.test(host)) return { kind: 'search', name: host };
    if (/(^|\.)(facebook|instagram|threads|tiktok|youtube|nextdoor|reddit|pinterest|linkedin|substack|x)\.(com|net)$|^t\.(co|me)$/.test(host)) return { kind: 'social', name: host };
    if (qs.get('fbclid')) return { kind: 'social', name: 'facebook' };
    return host ? { kind: 'link', name: host.slice(0, 60) } : { kind: 'direct', name: '' };
  }

  var s = source(), page = location.pathname.slice(0, 60), day = new Date(now).toISOString().slice(0, 10);
  var here = { kind: s.kind, name: s.name, page: page, day: day };
  if (!p) p = { first: here, last: here, visits: 1, pages: [], now: s.kind };
  else {
    var other = s.kind !== 'direct' && (!p.last || p.last.kind !== s.kind || p.last.name !== s.name);
    if (now - p.at > 30 * 6e4 || other) { p.visits = (Number(p.visits) || 0) + 1; p.now = s.kind; p.said = []; p.act = 0; }
    // A direct return does not erase the source that brought the visitor, as in Google Analytics.
    if (s.kind !== 'direct' && (other || now - p.at > 30 * 6e4)) p.last = here;
  }
  p.at = now;
  if (p.pages.indexOf(page) < 0) p.pages = p.pages.concat(page).slice(-12);
  if (!Array.isArray(p.read)) p.read = [];
  if (!Array.isArray(p.said)) p.said = [];
  function keep() { p.at = Date.now(); try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) {} }
  keep();
  window.ddcPath = function () {
    if (window.ddcReadNow) ddcReadNow();
    return { first: p.first, last: p.last, visits: p.visits, pages: p.pages, read: p.read, own: window.ddcMe ? true : undefined };
  };
  window.ddcVisit = {
    kind: p.now || 'direct', visits: p.visits, pages: p.pages, before: Number(p.act) || 0,
    // Five visits and not one press of a finger or a button: a program that walks the site, not a person.
    walker: function () { return p.visits > 4 && !p.taps; },
    tap: function () { if (!p.taps) { p.taps = 1; keep(); } },
    spent: function (sec) { p.act = this.before + sec; keep(); },
    // True once per visit for each name, on whichever page it happens.
    once: function (name) { if (p.said.indexOf(name) >= 0) return false; p.said.push(name); keep(); return true; },
    // The five pieces of text that held this visitor longest, over all pages.
    read: function (list) {
      list.forEach(function (r) {
        var old = p.read.filter(function (x) { return x.t === r.t && x.p === r.p; })[0];
        if (old) { old.s += r.s; old.n += r.n; } else p.read.push(r);
      });
      p.read = p.read.sort(function (a, b) { return b.s + 5 * b.n - a.s - 5 * a.n; }).slice(0, 5);
      keep();
    }
  };
})();

(function () {
  function send(name, p, meta) {
    p = p || {};
    try {
      if (window.gtag) gtag('event', name, p);
      if (window.clarity) clarity('event', name);
      if (meta && window.fbq) fbq('trackCustom', meta, p);
    } catch (e) {}
  }
  function tag(k, v) { try { if (window.clarity && v) clarity('set', k, String(v)); } catch (e) {} }

  var path = location.pathname;
  var lang = document.documentElement.lang || 'en';
  var kind = /^\/lp\//.test(path) ? 'ad' : /\/services\//.test(path) ? 'landing' : /\/areas\//.test(path) ? 'city' : /\/answers\//.test(path) ? 'answer' : /\/tv\/./.test(path) ? 'guide' : /\/furniture-reviews\//.test(path) ? 'piece'
    : /\/review\//.test(path) ? 'review' : /^\/(ru\/|uk\/|es\/)?$/.test(path) ? 'home' : 'other';
  tag('lang', lang);
  tag('page_type', kind);
  var qs = new URLSearchParams(location.search);
  tag('source', qs.get('utm_source') || (qs.get('gclid') ? 'google_ads' : qs.get('fbclid') ? 'meta' : document.referrer ? new URL(document.referrer).hostname : 'direct'));

  // Paid or not, for filtering visits in Clarity; GA4 works this out by itself from the same marks.
  var medium = (qs.get('utm_medium') || '').toLowerCase();
  tag('channel', qs.get('gclid') || qs.get('gbraid') || qs.get('wbraid') || /^(cpc|ppc|paid.*)$/.test(medium) ? 'paid'
    : medium || (document.referrer && new URL(document.referrer).host !== location.host ? 'referral' : 'direct_or_inside'));

  // Our own phones and computers, marked once with ?ddc_me=1 (see tracking() in build.py).
  tag('who', window.ddcMe ? 'own' : 'visitor');
  if (window.ddcMark) {
    var note = document.createElement('div');
    note.setAttribute('role', 'status');
    note.textContent = window.ddcMe ? 'Готово: это устройство своё, в отчёт о клиентах оно не попадёт.' : 'Метка снята: это устройство снова считается посетителем.';
    note.style.cssText = 'position:fixed;left:16px;right:16px;top:16px;z-index:99999;padding:16px;border-radius:12px;background:#111;color:#fff;font:600 17px/1.4 system-ui,sans-serif;text-align:center';
    document.body.appendChild(note);
    setTimeout(function () { note.remove(); }, 8000);
  }

  // Events app.js already counts (lead, call, sms, email, calc) also go to Clarity and mark the session.
  document.addEventListener('ddc:track', function (e) {
    var d = e.detail || {};
    // The scroll film names its events in `ev`: film_start, film_b04, film_room, film_skip, film_lite.
    if (d.ev) {
      send(d.ev, { page_type: kind, room: d.room, mbit: d.mbit });
      if (d.ev === 'film_room') tag('film_room', d.room);
    }
    if (!d.name || d.name === d.ev) return;
    // app.js and v2.js send Google and Meta only real contacts. Every other tap (rooms, price chips,
    // menu, calculator) goes to Google from here as tap_<name>. The film reports itself through `ev`.
    if (!/^(lead|call|sms|email|film_.*)$/.test(d.name)) {
      try { if (window.gtag) gtag('event', 'tap_' + d.name, { page_type: kind }); } catch (err) {}
    }
    try {
      if (window.clarity) {
        clarity('event', d.name);
        if (d.name === 'lead' || d.name === 'call' || d.name === 'sms') clarity('upgrade', d.name);
        if (d.name === 'lead' && d.id) clarity('set', 'lead_id', String(d.id));
      }
    } catch (err) {}
  });

  // Quote form funnel: started, each field reached, send pressed, blocked by an empty field.
  // On the home page the price builder sits inside the same form, so only the request's own fields count.
  // The name is quote_start because GA4 sends its own automatic form_start, also for builder taps.
  var q = document.getElementById('qform');
  if (q) {
    var started = false, seen = {};
    var own = function (el) { return !!(el && el.name && el.name !== 'website' && el.name !== 'wall'); };
    var begin = function () { if (!started) { started = true; send('quote_start', { page_type: kind }, 'FormStart'); } };
    q.addEventListener('focusin', function (e) { if (own(e.target)) begin(); });
    q.addEventListener('change', function (e) {
      var n = e.target && e.target.name;
      // A tap on a picture fills its field by script and never focuses it. The coast map fills the city the
      // same way, and that is not a request yet.
      if (own(e.target) && (e.isTrusted || n !== 'city')) begin();
      if (own(e.target) && !seen[n]) { seen[n] = true; send('form_field', { field: n }); }
    });
    q.addEventListener('submit', function () { send('form_send_try', { fields: Object.keys(seen).length }); }, true);
    q.addEventListener('invalid', function (e) {
      if (e.target && e.target.name) send('form_invalid', { field: e.target.name });
    }, true);
  }

  // Price builder on landings: first touch, then the price shown when the visitor moves on.
  var calc = document.querySelector('[data-calc]');
  if (calc) {
    var used = false;
    calc.addEventListener('change', function () {
      if (!used) { used = true; send('calc_use', { page_type: kind }, 'CalcUse'); }
    });
  }

  // Task chips on the home hero.
  var ask = document.getElementById('ask');
  if (ask) ask.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.tchip');
    if (b) send('task_chip', { chip: b.textContent.trim().slice(0, 40) });
  });

  // Language switch, review links, service cards.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a');
    if (!a) return;
    if (a.classList.contains('lang')) send('lang_switch', { to: a.getAttribute('hreflang') });
    else if (/\/review\/?$/.test(a.pathname) && a.host === location.host) send('review_open', { from: kind });
    else if (a.host !== location.host && /thumbtack|google|yelp|nextdoor|facebook/.test(a.host)) send('review_out', { to: a.host });
    else if (a.closest('.cards')) send('service_card', { to: a.pathname });
  });

  // How far down the page, and which blocks were actually on screen.
  var marks = [25, 50, 75, 100], hit = {};
  function depth() {
    var h = document.documentElement.scrollHeight - innerHeight;
    var pct = h > 0 ? Math.round(scrollY / h * 100) : 100;
    marks.forEach(function (m) { if (pct >= m && !hit[m]) { hit[m] = true; send('scroll_depth', { percent: m }); } });
  }
  addEventListener('scroll', function () { clearTimeout(depth.t); depth.t = setTimeout(depth, 200); }, { passive: true });

  // A block is named by its id, else its own class, else its place on the page (s1, s2...). The place
  // is the same in every language because all languages share one template; the h2 text rides along.
  if ('IntersectionObserver' in window) {
    var secs = [].slice.call(document.querySelectorAll('main section'));
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var s = en.target, cls = (s.getAttribute('class') || '').split(/\s+/).filter(function (c) { return c && c !== 'sec' && c !== 'alt'; })[0];
        var h = s.querySelector('h1,h2');
        send('section_view', { section: s.id || cls || 's' + (secs.indexOf(s) + 1), heading: h ? h.textContent.trim().slice(0, 60) : '' });
      });
    }, { threshold: 0.5 });
    secs.forEach(function (s) { io.observe(s); });
  }

  // A living person: a real touch, mouse, wheel or key and five seconds with the page in front. Robots
  // load the page and leave. The source is in the event's name, so plain GA4 reports can count it.
  var visit = window.ddcVisit, input = 0, active = 0;
  ['pointerdown', 'pointermove', 'touchstart', 'wheel', 'keydown'].forEach(function (n) {
    addEventListener(n, function (e) { if (e.isTrusted) input = Date.now(); }, { passive: true, capture: true });
  });
  addEventListener('pointerdown', function (e) { if (e.isTrusted && visit) visit.tap(); }, { passive: true, capture: true });
  addEventListener('scroll', function () { if (input) input = Date.now(); }, { passive: true });

  // How close the visitor is to ordering, by what they did and never by who they are:
  // reader (reads for half a minute), warm (touched a price, compares pages or came back), hot (request or contact).
  function segment(name) {
    if (!human() || !visit.once('seg_' + name)) return;
    send('seg_' + name, { page_type: kind });
    tag('segment', name);
  }
  function human() { return !!(input && active + (visit ? visit.before : 0) >= 5 && !navigator.webdriver && !(visit && visit.walker())); }
  var hot = false, warm = false;
  document.addEventListener('ddc:track', function (e) { if (/^(lead|call|sms|email)$/.test((e.detail || {}).name)) hot = true; });
  document.addEventListener('focusin', function (e) { if (e.target.closest && e.target.closest('#qform') && /^(phone|name|city|building)$/.test(e.target.name)) hot = true; });
  document.addEventListener('change', function (e) { if (e.target.closest && e.target.closest('[data-calc]')) warm = true; });
  if (visit && (visit.visits > 1 || visit.pages.filter(function (x) { return /\/(services|areas|lp)\//.test(x); }).length > 1)) warm = true;

  // What held the eye: the text in the reading part of the screen, or under the mouse. It is the place on the
  // screen, not the pupils, so the time is an estimate; it is split between the pieces in view by their length.
  var texts = [].slice.call(document.querySelectorAll('main h1,main h2,main h3,main p,main li,main summary')).filter(function (el) {
    return !el.closest('#qform,[data-clarity-mask]') && !el.querySelector('p,li,h2,h3') && el.textContent.trim().length > 19;
  });
  var stat = new Map(), near = new Set(), under = null, moved = 0, paged = false;
  if ('IntersectionObserver' in window) {
    var eye = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) near.add(en.target); else near.delete(en.target); });
    }, { rootMargin: '-15% 0px -25% 0px' });
    texts.forEach(function (el) { eye.observe(el); });
  }
  addEventListener('pointermove', function (e) {
    under = e.pointerType === 'mouse' && e.target.closest ? e.target.closest('h1,h2,h3,p,li,summary') : null;
    moved = Date.now();
  }, { passive: true });
  // The scroll scenes keep all their captions in one place and fade them in turn: only the lit one counts.
  function shown(el) {
    for (var o = 1, n = el; n && n !== document.body; n = n.parentElement) {
      var c = getComputedStyle(n);
      if (c.visibility === 'hidden' || (o *= +c.opacity) < 0.5) return false;
    }
    return true;
  }
  function name(el) { return (el.innerText || el.textContent).trim().replace(/\s+/g, ' ').slice(0, 60); }
  setInterval(function () {
    if (document.hidden || !input || Date.now() - input > 30000) return;
    active += 1;
    if (!visit) return;
    if (human() && visit.once('human')) { send('human', { page_type: kind }); send('human_' + visit.kind, { page_type: kind }); tag('human', 'yes'); }
    // The same people page by page: `human` is one per visit, `human_page` one per page they stayed on.
    if (!paged && human() && active >= 2) { paged = true; send('human_page', { page_type: kind }); }
    if (hot) segment('hot'); else if (warm) segment('warm'); else if (active >= 30) segment('reader');
    // A mouse left lying on a line says nothing, only one that has just moved.
    var now = (Date.now() - moved < 3000 && near.has(under) ? [under] : Array.from(near)).filter(shown), all = 0;
    now.forEach(function (el) { all += el.textContent.length; });
    now.forEach(function (el) {
      var r = stat.get(el);
      if (!r) stat.set(el, r = { s: 0, seen: 0, stay: 0, back: 0, last: active });
      // Read again: it was in view for three seconds, then not for eight, and now for two more.
      if (active - r.last > 8 && r.seen >= 3) r.stay = 1;
      else if (r.stay && ++r.stay > 2) { r.back += 1; r.stay = 0; }
      r.seen += 1;
      r.last = active;
      r.s += el.textContent.length / all;
    });
  }, 1000);
  window.ddcReadNow = function () {
    if (visit) visit.spent(active);
    if (!visit || !human()) return;
    var top = [];
    stat.forEach(function (r, el) { if (r.s >= 3 || r.back) top.push({ t: name(el), p: path.slice(0, 60), s: Math.round(r.s), n: r.back, el: el }); });
    // A second look counts as five seconds more, or a short line people came back to would never show.
    top.sort(function (a, b) { return b.s + 5 * b.n - a.s - 5 * a.n; });
    top = top.slice(0, 5);
    if (!top.length) return;
    top.forEach(function (r) {
      // content_id and value are Google's own fields, so its reports show the text and add up the seconds.
      if (r.s >= 3) send('read_long', { content_type: 'text', content_id: r.t, value: r.s, page_type: kind });
      if (r.n) send('read_again', { content_type: 'text', content_id: r.t, value: r.n, page_type: kind });
      var st = stat.get(r.el); st.s = 0; st.back = 0; delete r.el;
    });
    visit.read(top);
  };
  addEventListener('pagehide', ddcReadNow);
  document.addEventListener('visibilitychange', function () { if (document.hidden) ddcReadNow(); });
})();
