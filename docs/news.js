// The newsletter's form and the landing of our letters; the list is worker/src/news.js.
(function () {
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  // Which step was reached, never the address.
  function track(name) { try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { name: name } })); } catch (e) {} }
  function post(path, body) {
    return fetch('/api/news' + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (o) { o.status = r.status; return o; }); });
  }
  function write(box, text, mail) { // "... or write to" and the address as a link
    box.textContent = text + (mail ? ' ' : '');
    if (mail) { var a = el('a', '', mail); a.href = 'mailto:' + mail; box.appendChild(a); }
  }

  // Turnstile. A page with the request form already has one (app.js), and its script must not load twice.
  function human(f, cb) {
    if (document.getElementById('qform') && window.ddcHuman) return window.ddcHuman(cb);
    var box = f.querySelector('[data-nl-ts]'), done = false;
    function once(t) { if (!done) { done = true; cb(t); } }
    function draw() {
      if (box.firstChild) turnstile.remove(box.dataset.id);
      box.dataset.id = turnstile.render(box, {
        sitekey: f.dataset.sitekey, appearance: 'interaction-only', size: box.clientWidth && box.clientWidth < 300 ? 'compact' : 'flexible',
        callback: once, 'error-callback': function () { once(''); }
      });
    }
    setTimeout(function () { once(''); }, 45000);
    if (window.turnstile) return draw();
    window.ddcNewsTs = draw;
    var s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=ddcNewsTs';
    s.async = true;
    s.onerror = function () { s.remove(); once(''); };
    document.head.appendChild(s);
  }

  [].forEach.call(document.querySelectorAll('[data-nl]'), function (f) {
    var say = JSON.parse(f.dataset.say), note = f.querySelector('.nl-note'), inp = f.elements.email, btn = f.querySelector('button'), qs = new URLSearchParams(location.search);
    if (window.IntersectionObserver) {
      var seen = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { seen.disconnect(); track('news_show_' + f.dataset.src); } });
      seen.observe(f);
    }
    // A friend's code lives until the tab is closed: the reader may look at the puzzles first.
    var ref = qs.get('r') || '';
    try { if (ref) sessionStorage.setItem('ddc_r', ref); else ref = sessionStorage.getItem('ddc_r') || ''; } catch (e) {}
    function wrong(text, mail) { write(note, text, mail); btn.disabled = false; btn.textContent = label; }
    var label = btn.textContent;
    inp.addEventListener('input', function () { inp.removeAttribute('aria-invalid'); note.textContent = ''; });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if (btn.disabled) return;
      note.textContent = '';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/.test(inp.value.trim())) { inp.setAttribute('aria-invalid', 'true'); wrong(say.bad); inp.focus(); return; }
      btn.disabled = true; btn.textContent = say.busy;
      human(f, function (token) {
        post('', {
          email: inp.value.trim(), token: token, website: f.elements.website.value, lang: document.documentElement.lang, page: location.pathname, src: qs.get('source') || f.dataset.src,
          ref: ref, utm_source: qs.get('utm_source') || '', utm_medium: qs.get('utm_medium') || '', utm_campaign: qs.get('utm_campaign') || ''
        }).then(function (o) {
          if (o.ok) { track('news_sent_' + f.dataset.src); return thanks(f, say, o); }
          if (o.status === 422) { inp.setAttribute('aria-invalid', 'true'); wrong(say.bad); inp.focus(); }
          else if (o.status === 429) wrong(say.limit);
          else wrong(say.err, f.dataset.mail);
        }).catch(function () { wrong(say.err, f.dataset.mail); });
      });
    });
  });

  function thanks(f, say, o) {
    var box = el('div', 'nl-done'), h = el('h3', '', o.mail ? say.mail_h : say.wait_h);
    h.tabIndex = -1;
    box.appendChild(h);
    box.appendChild(el('p', '', o.mail ? say.mail_p : say.wait_p));

    var z = el('form', 'nl'), l = el('label', 'nl-l', say.zip), row = el('div', 'nl-row'), i = el('input'), go = el('button', 'btn btn-light', say.zip_go), n = el('p', 'nl-note');
    z.noValidate = true;
    i.id = 'nl-zip'; l.htmlFor = i.id; i.inputMode = 'numeric'; i.setAttribute('inputmode', 'numeric'); i.autocomplete = 'postal-code'; i.maxLength = 5;
    n.setAttribute('role', 'alert');
    row.appendChild(i); row.appendChild(go);
    [l, row, n, el('p', '', say.zip_p)].forEach(function (x) { z.appendChild(x); });
    z.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!/^\d{5}$/.test(i.value.trim())) { n.textContent = say.zip_bad; i.focus(); return; }
      go.disabled = true; n.textContent = '';
      post('/zip', { t: o.t, zip: i.value.trim() }).then(function (r) {
        if (!r.ok) throw 0;
        track('news_zip');
        var ok = el('p', '', say.zip_ok); ok.setAttribute('role', 'status');
        z.textContent = ''; z.appendChild(ok);
      }).catch(function () { go.disabled = false; write(n, say.err, f.dataset.mail); });
    });
    box.appendChild(z);

    var link = f.dataset.link + (o.code ? '?r=' + o.code : ''), pals = el('div', 'nl-pals'), b = el('button', 'btn btn-light', say.share);
    b.type = 'button';
    b.addEventListener('click', function () {
      track('news_share');
      if (navigator.share) { navigator.share({ url: link }).catch(function () {}); return; }
      function shown() { b.textContent = say.copied; setTimeout(function () { b.textContent = say.share; }, 2000); }
      function byHand() { var a = el('input'); a.readOnly = true; a.value = link; a.setAttribute('aria-label', say.share); a.className = 'nl-link'; pals.appendChild(a); a.select(); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(link).then(shown, byHand); else byHand();
    });
    pals.appendChild(el('p', '', say.pals)); pals.appendChild(b);
    box.appendChild(pals);
    f.replaceWith(box);
    h.focus({ preventScroll: true });
    box.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  var page = document.querySelector('[data-nl-letter]');
  if (page) {
    var m = /^#(yes|stop)=([0-9a-f]{64})$/.exec(location.hash);
    if (m) {
      try { history.replaceState(null, '', location.pathname); } catch (e) {}
      var say = JSON.parse(page.dataset.say), kind = m[1], h = page.querySelector('h1'), p = page.querySelector('.lead'), go = page.querySelector('button'), note = page.querySelector('.nl-note'), back = page.querySelector('.cta a');
      // A language switch must not lose the letter's key.
      [].forEach.call(document.querySelectorAll('.langs a'), function (a) { a.href += '#' + kind + '=' + m[2]; });
      var show = function (key) { h.textContent = say[key + '_h']; p.textContent = say[key + '_p']; };
      show(kind); go.textContent = say[kind]; go.hidden = false; back.hidden = true;
      go.addEventListener('click', function () {
        go.disabled = true; go.textContent = say.busy; note.textContent = '';
        post(kind === 'yes' ? '/confirm' : '/stop', { t: m[2] }).then(function (o) {
          if (!o.ok && o.status !== 410) throw 0;
          show(o.ok ? kind + '_ok' : 'old'); go.hidden = true; back.hidden = false; h.focus();
        }).catch(function () { go.disabled = false; go.textContent = say[kind]; write(note, say.err, page.dataset.mail); });
      });
    }
  }
})();
