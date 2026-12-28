// Behaviour measurement for doubledutycrew.com. Loaded only when an analytics id is set in build.py.
// Every event goes to whichever tools are on the page: GA4 (gtag), Microsoft Clarity, and for a
// few strong signals the Meta Pixel. Nothing typed into the form is ever sent, only which step
// the visitor reached.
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
    q.addEventListener('focusin', function (e) {
      if (!started && own(e.target)) { started = true; send('quote_start', { page_type: kind }, 'FormStart'); }
    });
    q.addEventListener('change', function (e) {
      var n = e.target && e.target.name;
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
})();
