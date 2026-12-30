(function () {
  var ua = navigator.userAgent;
  // iPadOS reports itself as a Mac; it can still send messages.
  var mobile = /Android|iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var touch = window.matchMedia && matchMedia('(pointer: coarse)').matches;

  // Ad tags load only when their ids are set in build.py. A lead counts once, when the Worker saved it;
  // its id is the event id, so the Pixel and the Worker's server-side Lead are counted as one.
  function track(name, id) {
    try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { name: name, id: id } })); } catch (e) {}
    // Only real contact actions count as contacts in Google and Meta; track.js reports the other taps.
    if (!/^(lead|call|sms|email)$/.test(name)) return;
    try {
      var ads = window.ddcAds || {};
      if (window.gtag) {
        gtag('event', name === 'lead' ? 'generate_lead' : 'contact_' + name);
        var conv = name === 'lead' ? ads.lead : name === 'call' ? ads.call : '';
        if (conv) gtag('event', 'conversion', id ? { send_to: conv, transaction_id: id } : { send_to: conv });
      }
      if (window.fbq) {
        if (name === 'lead') fbq('track', 'Lead', {}, id ? { eventID: id } : {});
        else fbq('track', 'Contact');
      }
    } catch (e) {}
  }

  // Where the visitor came from: ad click ids and utm tags, kept 90 days in this browser only.
  var ATTR_KEYS = ['gclid', 'gbraid', 'wbraid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  function attribution() {
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem('ddc_attr') || '{}') || {}; } catch (e) {}
    if (saved.at && Date.now() - saved.at > 90 * 864e5) saved = {};
    var qs = new URLSearchParams(location.search), fresh = {};
    ATTR_KEYS.forEach(function (k) { var v = qs.get(k); if (v) fresh[k] = v.slice(0, 200); });
    if (Object.keys(fresh).length) {
      saved = fresh; saved.at = Date.now();
      try { localStorage.setItem('ddc_attr', JSON.stringify(saved)); } catch (e) {}
    }
    var out = {};
    ATTR_KEYS.forEach(function (k) { if (saved[k]) out[k] = saved[k]; });
    if (saved.at) out.click_at = saved.at;
    return out;
  }
  var attr = attribution();
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-ev]');
    if (a) track(a.getAttribute('data-ev'));
  });

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  // On a phone: open the ready text message. On a computer: show the message with ways to send it.
  function deliver(f, subject, text) {
    var d = f.dataset;
    track('sms');
    if (mobile) { window.location.href = 'sms:' + d.phone + '?&body=' + encodeURIComponent(text); return; }
    var old = f.parentNode.querySelector('.sent');
    if (old) old.remove();
    var box = el('div', 'sent');
    box.setAttribute('role', 'status');
    box.appendChild(el('h3', '', d.sentH));
    box.appendChild(el('p', '', d.sentP));
    var ta = el('textarea');
    ta.readOnly = true; ta.rows = 5; ta.value = text;
    ta.setAttribute('aria-label', d.sentH);
    box.appendChild(ta);
    var row = el('div', 'sent-row');
    var mail = el('a', 'btn btn-accent', d.sentEmail);
    mail.href = 'mailto:' + d.email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text);
    row.appendChild(mail);
    if (d.wa) {
      var wa = el('a', 'btn btn-line', 'WhatsApp');
      wa.href = 'https://wa.me/' + d.wa + '?text=' + encodeURIComponent(text);
      wa.rel = 'noopener'; wa.target = '_blank';
      row.appendChild(wa);
    }
    var copy = el('button', 'btn btn-line', d.sentCopy);
    copy.type = 'button';
    copy.addEventListener('click', function () {
      function done() { copy.textContent = d.sentCopied; setTimeout(function () { copy.textContent = d.sentCopy; }, 2000); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () { ta.select(); });
      else { ta.select(); try { document.execCommand('copy'); done(); } catch (e) {} }
    });
    row.appendChild(copy);
    box.appendChild(row);
    var or = el('p', 'hint', d.sentOr + ' ');
    var tel = el('a', '', d.phoneDisplay);
    tel.href = 'sms:' + d.phone + '?&body=' + encodeURIComponent(text);
    or.appendChild(tel);
    box.appendChild(or);
    f.parentNode.insertBefore(box, f.nextSibling);
    box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  // Turnstile loads only when someone starts filling the form.
  var ts = { id: null, token: '', wait: null, loading: false };
  function tsLoad(form) {
    if (ts.loading || !form.dataset.sitekey) return;
    ts.loading = true;
    window.ddcTs = function () {
      var box = form.querySelector('[data-ts]');
      ts.id = turnstile.render(box, {
        sitekey: form.dataset.sitekey,
        // The standard widget is a fixed 300 px and gets cut off on a narrow phone.
        size: box.clientWidth && box.clientWidth < 300 ? 'compact' : 'flexible',
        appearance: 'interaction-only',
        callback: function (t) { ts.token = t; if (ts.wait) { ts.wait(t); ts.wait = null; } },
        'expired-callback': function () { ts.token = ''; },
        'before-interactive-callback': function () { if (ts.photos) box.scrollIntoView({ block: 'center' }); },
        'error-callback': function () { if (ts.wait) { ts.wait(''); ts.wait = null; } }
      });
    };
    var sc = document.createElement('script');
    sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=ddcTs';
    sc.async = true;
    sc.onerror = function () { ts.failed = true; if (ts.wait) { ts.wait(''); ts.wait = null; } };
    document.head.appendChild(sc);
  }
  function tsToken(form, cb, wait) {
    if (ts.token) return cb(ts.token);
    if (ts.failed) return cb('');
    var done = false;
    function once(t) { if (!done) { done = true; cb(t); } }
    ts.wait = once;
    tsLoad(form);
    setTimeout(function () { once(''); }, wait || 12000);
  }
  // photos.js asks for a check of its own. A token works once, so the form's next one is ordered right away.
  window.ddcHuman = function (cb) {
    var form = document.getElementById('qform');
    if (!form || !form.dataset.api) return cb('');
    ts.photos = true;
    tsToken(form, function (t) {
      ts.photos = false; ts.token = '';
      try { if (t && window.turnstile && ts.id !== null) turnstile.reset(ts.id); } catch (e) {}
      cb(t);
    }, 45000);
  };
  function photos() {
    if (photos.asked) return;
    photos.asked = true;
    var ver = ((document.querySelector('script[src^="/app.js"]') || {}).src || '').split('?')[1] || '';
    var pcss = el('link'), pjs = el('script');
    pcss.rel = 'stylesheet'; pcss.href = '/photos.css?' + ver;
    pjs.src = '/photos.js?' + ver;
    document.head.appendChild(pcss); document.head.appendChild(pjs);
  }
  // Inside the request form the button is needed only when the visitor gets near it.
  var early = document.querySelector('[data-photos]:not(#qform [data-photos])'), inForm = document.querySelector('#qform [data-photos]');
  if (early || (inForm && !window.IntersectionObserver)) photos();
  else if (inForm) {
    var near = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { near.disconnect(); photos(); } }, { rootMargin: '900px 0px' });
    near.observe(inForm);
  }

  function received(f, id, shown) {
    var d = f.dataset, ask = f.ddcAsk;
    track('lead', id);
    var old = f.parentNode.querySelector('.sent');
    if (old) old.remove();
    var box = el('div', 'sent');
    box.setAttribute('role', 'status');
    if (ask) {
      box.className = 'sent done';
      var pic = el('img');
      pic.src = '/pick/other-1.webp'; pic.alt = ''; pic.width = 400; pic.height = 340;
      box.appendChild(pic);
    }
    box.appendChild(el('h3', '', d.okH));
    var p = el('p', '', d.okP + ' ');
    // The way to send a photo is for those who have not just sent one.
    if (!ask || !shown) {
      if (ask) p.appendChild(document.createTextNode(d.okPhoto + ' '));
      var tel = el('a', '', d.phoneDisplay);
      tel.href = 'sms:' + d.phone;
      p.appendChild(tel);
      p.appendChild(document.createTextNode('.'));
    }
    box.appendChild(p);
    if (ask) {
      var again = el('button', 'ask-again', d.again);
      again.type = 'button';
      again.addEventListener('click', function () { box.remove(); f.hidden = false; f.scrollIntoView({ block: 'start', behavior: 'smooth' }); });
      box.appendChild(again);
      f.hidden = true;
      ask.reset();
    }
    if (d.more) {  // ad pages: the way to the whole site opens after the request
      var row = el('div', 'sent-row'), more = el('a', 'btn btn-line', d.more);
      more.href = d.moreUrl;
      row.appendChild(more);
      box.appendChild(row);
    }
    f.parentNode.insertBefore(box, f.nextSibling);
    draftClear();
    f.reset();
    ts.token = '';
    try { if (window.turnstile && ts.id !== null) turnstile.reset(ts.id); } catch (e) {}
    box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  // Draft of the quote form, kept in this browser: a language switch or a reload must not wipe
  // what the visitor typed. The service is stored by its data-key, the same on every page and in every
  // language; timing by position.
  // The city is stored by name (city names are not translated), so the list can grow or be
  // reordered; a draft from before that only knew a position, and its city is not restored.
  var DRAFT = 'ddc_draft', DRAFT_DAYS = 7;
  // The new form (ask.js) keeps the visitor's words apart by page and adds the tapped pictures.
  function draftSave(f) {
    var d = { t: Date.now() };
    ['details', 'building', 'name', 'phone'].forEach(function (n) { if (f.elements[n]) d[n] = f.elements[n].value; });
    var s = f.elements.service, so = s && s.options[s.selectedIndex];
    d.service = (so && so.getAttribute('data-key')) || 0;
    if (f.elements.when) d.when = f.elements.when.selectedIndex;
    var c = f.elements.city;
    if (c && c.selectedIndex > 0) { if (c.selectedIndex === c.options.length - 1) d.cityOther = 1; else d.cityName = c.value; }
    if (f.ddcAsk) {
      var old = {};
      try { old = JSON.parse(localStorage.getItem(DRAFT) || '{}') || {}; } catch (e) {}
      f.ddcAsk.save(d, old.t && Date.now() - old.t < DRAFT_DAYS * 864e5 ? old : {});
    }
    try { localStorage.setItem(DRAFT, JSON.stringify(d)); } catch (e) {}
  }
  function draftLoad(f) {
    var d;
    try { d = JSON.parse(localStorage.getItem(DRAFT) || 'null'); } catch (e) {}
    if (!d || !d.t || Date.now() - d.t > DRAFT_DAYS * 864e5) return;
    ['details', 'building', 'name', 'phone'].forEach(function (n) {
      var box = f.elements[n];
      if (box && d[n] && !(n === 'details' && f.ddcAsk)) box.value = d[n];
    });
    var c = f.elements.city, ci = 0;
    if (c && d.cityOther) ci = c.options.length - 1;
    else if (c && d.cityName) [].forEach.call(c.options, function (o, i) { if (i > 0 && o.value === d.cityName) ci = i; });
    // A number is a draft from before the keys: position 6 was "Something else" then.
    var key = typeof d.service === 'number' ? ['', 'furniture-assembly', 'tv-mounting', 'heavy-lifting', 'small-repairs', 'home-setup', 'other'][d.service] : d.service, si = 0;
    if (key && f.elements.service) [].forEach.call(f.elements.service.options, function (o, i) { if (o.getAttribute('data-key') === key) si = i; });
    var pos = { service: si, when: d.when, city: ci };
    ['service', 'city', 'when'].forEach(function (n) {
      var sel = f.elements[n];
      if (!sel || !(pos[n] > 0) || pos[n] >= sel.options.length) return;
      // A page about one service or one city keeps its own choice. Only the option the page was
      // built with counts: a choice left in a page restored by Back gives way to the newer draft.
      var own = [].some.call(sel.options, function (o, i) { return i > 0 && o.defaultSelected; });
      if (!own) sel.selectedIndex = pos[n];
    });
    if (f.ddcAsk) f.ddcAsk.load(d);
    document.dispatchEvent(new CustomEvent('ddc:draft'));
    // The consent box is never restored: consent to texts is ticked by the person each time.
  }
  function draftClear() { try { localStorage.removeItem(DRAFT); } catch (e) {} }

  var q = document.getElementById('qform');
  if (q) {
    var api = q.dataset.api;
    draftLoad(q);
    q.addEventListener('input', function () { draftSave(q); });
    q.addEventListener('change', function () { draftSave(q); });
    // On Back the browser puts its own remembered form values in after this script ran, or shows
    // the page from its back/forward cache without running it at all. The saved draft is newer.
    window.addEventListener('pageshow', function () { draftLoad(q); });
    if (api) q.addEventListener('focusin', function () { tsLoad(q); });
    q.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(q);
      var b = (d.get('building') || '').trim();
      var where = [d.get('city'), b].filter(Boolean).join(', ');
      var lines = [q.dataset.hi, [d.get('service'), where].filter(Boolean).join(' — '), d.get('when')].filter(Boolean);
      var det = q.ddcAsk ? q.ddcAsk.details() : (d.get('details') || '').trim();
      if (det) lines.push(det);
      var name = (d.get('name') || '').trim();
      var phone = (d.get('phone') || '').trim();
      if (name || phone) lines.push('— ' + [name, phone].filter(Boolean).join(', '));
      if (d.get('optin') && q.dataset.optin) lines.push(q.dataset.optin);
      var subject = 'Quote request' + (d.get('service') ? ': ' + d.get('service') : '');
      var text = lines.join('\n');
      if (!api) return deliver(q, subject, text);

      var pin = q.elements.phone;
      var digits = phone.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
      pin.setCustomValidity(/^[2-9]\d{2}[2-9]\d{6}$/.test(digits) ? '' : q.dataset.phoneErr);
      if (!q.reportValidity()) { pin.addEventListener('input', function () { pin.setCustomValidity(''); }, { once: true }); return; }

      var btn = q.querySelector('button[type=submit]');
      var label = btn.textContent;
      btn.disabled = true; btn.textContent = q.dataset.sending;
      // Any failure falls back to the ready text message, so the request is never lost.
      var pics = window.ddcPhotos;
      function fallback() {
        btn.disabled = false; btn.textContent = label;
        var url = pics && pics.url();
        deliver(q, subject, url ? text + '\n' + url : text);
      }
      // Photos still on their way finish first, so the request carries them; no longer than 20 seconds.
      function afterPhotos(go) { if (pics) pics.settled(20000, go); else go(); }
      afterPhotos(function () { tsToken(q, function (token) {
        if (!token) return fallback();
        // A stalled connection must not leave the button dead: give up after 10 seconds.
        var ac = window.AbortController ? new AbortController() : null;
        var timer = setTimeout(function () { if (ac) ac.abort(); }, 10000);
        fetch(api, {
          method: 'POST',
          signal: ac ? ac.signal : undefined,
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            token: token, phone: phone, name: name, service: d.get('service') || '', city: d.get('city') || '', building: b,
            when: d.get('when') || '', details: det, optin: !!d.get('optin'), website: d.get('website') || '',
            lang: q.dataset.lang, page: location.pathname, attr: attr,
            path: window.ddcPath ? ddcPath() : undefined, photos: pics ? pics.ref() : undefined
          })
        }).then(function (r) { return r.ok ? r.json() : { ok: false }; }).then(function (out) {
          clearTimeout(timer);
          if (!out.ok) return fallback();
          btn.disabled = false; btn.textContent = label;
          var shown = !!(pics && pics.ref());
          if (pics) pics.sent();
          received(q, out.id, shown);
        }).catch(function () { clearTimeout(timer); fallback(); });
      }); });
    });
  }

  // Price builder on a service landing: the total is the sum of what is ticked.
  var calc = document.querySelector('[data-calc]');
  if (calc) {
    var outEl = calc.querySelector('[data-total]');
    function sum() {
      var total = 0, core = 0, parts = [], pieces = 0, assembly = 0;
      calc.querySelectorAll('input[data-p]:checked').forEach(function (i) {
        var n = +i.dataset.p; total += n; if (i.hasAttribute('data-core')) core += n;
        if (n || i.name === 'size' || i.name === 'wall') parts.push(i.dataset.label);
      });
      calc.querySelectorAll('input[data-u]').forEach(function (i) {
        var q = Math.max(0, Math.min(20, parseInt(i.value, 10) || 0));
        if (q) { total += q * (+i.dataset.u); parts.push(i.dataset.label + ' x ' + q); }
        // Furniture volume discount counts pieces; a wardrobe is one piece however many sections.
        if (q && i.dataset.piece) { pieces += i.dataset.piece === 'one' ? 1 : q; assembly += q * (+i.dataset.u); }
      });
      var rate = pieces >= 5 ? 10 : pieces >= 3 ? 5 : 0, off = Math.round(assembly * rate / 100);
      var offEl = calc.querySelector('[data-volume]');
      if (offEl) {
        var line = off ? calc.dataset.volume.replace('{sum}', '$' + assembly).replace('{pct}', rate).replace('{off}', '$' + off) : '';
        offEl.hidden = !off; offEl.textContent = line;
        if (off) { total -= off; parts.push(line); }
      }
      var floor = +calc.dataset.min || 0;
      if (total && total < floor) total = floor;
      var second = calc.querySelector('[data-second]');
      if (second && second.checked) { total += core - (+calc.dataset.off); parts.push(second.dataset.label); }
      // A full-motion arm on metal studs has no ready price: it is quoted by a photo of the wall and the mount's model.
      var metal = calc.querySelector('[data-metal]'), arm = calc.querySelector('[data-moves]'), ask = calc.querySelector('[data-photo-only]');
      var byPhoto = !!(metal && arm && ask && metal.checked && arm.checked);
      if (ask) ask.hidden = !byPhoto;
      if (byPhoto) parts.push(ask.textContent);
      var usd = byPhoto && metal.dataset.metal === 'only' ? ask.dataset.short : (calc.dataset.from || '') + '$' + total.toLocaleString('en-US');
      outEl.textContent = usd;
      return { total: total, parts: parts, usd: usd };
    }
    // A mount that moves pulls the cord cover off the wall: with it the cover is off and a line says why.
    // In the capture phase, so every sum and picture on the page is drawn after it.
    var moves = calc.querySelector('[data-moves]'), still = calc.querySelector('[data-still]');
    function cover() {
      if (!moves || !still) return;
      still.disabled = moves.checked;
      if (moves.checked) still.checked = false;
      document.querySelectorAll('[data-still-why]').forEach(function (e) {
        if (e.usual === undefined) e.usual = e.textContent;
        e.textContent = moves.checked ? e.dataset.stillWhy : e.usual;
      });
      document.querySelectorAll('[data-pick],[data-item]').forEach(function (b) {
        if ((b.dataset.pick || b.dataset.label) === still.dataset.label) b.disabled = moves.checked;
      });
    }
    cover();
    window.addEventListener('pageshow', function () { cover(); sum(); });
    calc.addEventListener('change', cover, true);
    calc.addEventListener('change', sum);
    calc.addEventListener('input', sum);
    sum();
    calc.addEventListener('submit', function (e) {
      e.preventDefault();
      var r = sum();
      var qf = document.getElementById('qform');
      if (!qf) return;
      var usd = r.usd;
      var list = calc.dataset.msg + '\n' + r.parts.join('\n') + '\n' + calc.dataset.totalLabel + ': ' + usd;
      [].forEach.call(qf.elements.service.options, function (o) { if (o.textContent === calc.dataset.service) o.selected = true; });
      if (qf.ddcAsk) qf.ddcAsk.plan(usd, r.parts, list);
      else qf.elements.details.value = list;
      draftSave(qf);
      track('calc');
      var quote = document.getElementById('quote');
      quote.scrollIntoView({ behavior: 'smooth' });
      // The film above can change its height while the page is moving; then the form is found again.
      // Not after the visitor has touched the page.
      var mine = true;
      ['touchstart', 'wheel', 'keydown'].forEach(function (n) { window.addEventListener(n, function () { mine = false; }, { once: true, passive: true }); });
      [1000, 1900].forEach(function (ms) {
        setTimeout(function () { if (mine && Math.abs(quote.getBoundingClientRect().top - 24) > 40) quote.scrollIntoView({ behavior: 'smooth' }); }, ms);
      });
      setTimeout(function () { (qf.elements.phone || qf.elements.name).focus({ preventScroll: true }); }, 500);
    });
  }

  var f = document.getElementById('ask');
  if (f) {
    var inp = f.querySelector('input[name=job]');
    f.querySelectorAll('.tchip').forEach(function (b) {
      b.addEventListener('click', function () {
        var on = b.classList.toggle('on');
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var picked = [].map.call(f.querySelectorAll('.tchip.on'), function (x) { return x.textContent; });
        inp.value = picked.join(', ');
        // Focusing the field on a touch screen opens the keyboard on every tap.
        if (!touch) inp.focus();
      });
    });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var job = (inp.value || '').trim();
      deliver(f, 'Quote request', f.dataset.hi + (job ? '\n' + job : ''));
    });
  }
})();

(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var els = document.querySelectorAll('[data-reveal]');
  if (reduce || !('IntersectionObserver' in window)) { els.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  els.forEach(function (e) { io.observe(e); });
  var nums = document.querySelectorAll('[data-count]');
  var io2 = new IntersectionObserver(function (es) {
    es.forEach(function (en) {
      if (!en.isIntersecting) return; io2.unobserve(en.target);
      var el = en.target, end = +el.dataset.count, pre = el.dataset.pre || '', suf = el.dataset.suf || '', t0 = null;
      function step(t) { if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 900); k = 1 - Math.pow(1 - k, 3);
        el.textContent = pre + Math.round(end * k) + suf; if (k < 1) requestAnimationFrame(step); }
      requestAnimationFrame(step);
    });
  }, { threshold: 0.5 });
  nums.forEach(function (n) { io2.observe(n); });
})();

// Phone bar: shown only between the page's first buttons and the request form, so it never
// covers the content it repeats or the footer.
(function () {
  var bar = document.querySelector('[data-sticky]');
  if (!bar || !('IntersectionObserver' in window)) { if (bar) bar.classList.add('on'); return; }
  var seen = {}, marks = [].slice.call(document.querySelectorAll('.hero .cta, #film, #calc .calc, #calc .ladder .btn, #quote, .foot, .eve'));
  var passedHero = false;
  function paint() {
    var busy = marks.some(function (m, i) { return seen[i]; });
    bar.classList.toggle('on', passedHero && !busy);
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) {
      var i = marks.indexOf(en.target);
      seen[i] = en.isIntersecting;
      if (i === 0 && !en.isIntersecting && en.boundingClientRect.top < 0) passedHero = true;
      if (i === 0 && en.isIntersecting) passedHero = false;
    });
    paint();
  });
  marks.forEach(function (m) { io.observe(m); });
  if (!document.querySelector('.hero .cta')) passedHero = true;
})();
