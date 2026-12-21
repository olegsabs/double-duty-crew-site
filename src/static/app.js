(function () {
  var ua = navigator.userAgent;
  // iPadOS reports itself as a Mac; it can still send messages.
  var mobile = /Android|iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var touch = window.matchMedia && matchMedia('(pointer: coarse)').matches;

  function track(name) {
    try {
      if (window.gtag) gtag('event', name === 'lead' ? 'generate_lead' : 'contact_' + name);
      if (window.fbq) fbq('track', name === 'lead' ? 'Lead' : 'Contact');
    } catch (e) {}
  }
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
    track('lead');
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
      ts.id = turnstile.render(form.querySelector('[data-ts]'), {
        sitekey: form.dataset.sitekey,
        appearance: 'interaction-only',
        callback: function (t) { ts.token = t; if (ts.wait) { ts.wait(t); ts.wait = null; } },
        'expired-callback': function () { ts.token = ''; },
        'error-callback': function () { if (ts.wait) { ts.wait(''); ts.wait = null; } }
      });
    };
    var sc = document.createElement('script');
    sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=ddcTs';
    sc.async = true;
    sc.onerror = function () { ts.failed = true; if (ts.wait) { ts.wait(''); ts.wait = null; } };
    document.head.appendChild(sc);
  }
  function tsToken(form, cb) {
    if (ts.token) return cb(ts.token);
    if (ts.failed) return cb('');
    var done = false;
    function once(t) { if (!done) { done = true; cb(t); } }
    ts.wait = once;
    tsLoad(form);
    setTimeout(function () { once(''); }, 12000);
  }

  function received(f) {
    var d = f.dataset;
    track('lead');
    var old = f.parentNode.querySelector('.sent');
    if (old) old.remove();
    var box = el('div', 'sent');
    box.setAttribute('role', 'status');
    box.appendChild(el('h3', '', d.okH));
    var p = el('p', '', d.okP + ' ');
    var tel = el('a', '', d.phoneDisplay);
    tel.href = 'sms:' + d.phone;
    p.appendChild(tel);
    p.appendChild(document.createTextNode('.'));
    box.appendChild(p);
    f.parentNode.insertBefore(box, f.nextSibling);
    f.reset();
    ts.token = '';
    try { if (window.turnstile && ts.id !== null) turnstile.reset(ts.id); } catch (e) {}
    box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  var q = document.getElementById('qform');
  if (q) {
    var api = q.dataset.api;
    if (api) q.addEventListener('focusin', function () { tsLoad(q); });
    q.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(q);
      var where = d.get('city');
      var b = (d.get('building') || '').trim();
      if (b) where += ', ' + b;
      var lines = [q.dataset.hi, d.get('service') + ' — ' + where, d.get('when')];
      var det = (d.get('details') || '').trim();
      if (det) lines.push(det);
      var name = (d.get('name') || '').trim();
      var phone = (d.get('phone') || '').trim();
      if (name || phone) lines.push('— ' + [name, phone].filter(Boolean).join(', '));
      if (d.get('optin') && q.dataset.optin) lines.push(q.dataset.optin);
      var subject = 'Quote request: ' + d.get('service');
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
      function fallback() { btn.disabled = false; btn.textContent = label; deliver(q, subject, text); }
      tsToken(q, function (token) {
        if (!token) return fallback();
        // A stalled connection must not leave the button dead: give up after 10 seconds.
        var ac = window.AbortController ? new AbortController() : null;
        var timer = setTimeout(function () { if (ac) ac.abort(); }, 10000);
        fetch(api, {
          method: 'POST',
          signal: ac ? ac.signal : undefined,
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            token: token, phone: phone, name: name, service: d.get('service'), city: d.get('city'), building: b,
            when: d.get('when'), details: det, optin: !!d.get('optin'), website: d.get('website') || '',
            lang: q.dataset.lang, page: location.pathname
          })
        }).then(function (r) { return r.ok ? r.json() : { ok: false }; }).then(function (out) {
          clearTimeout(timer);
          if (!out.ok) return fallback();
          btn.disabled = false; btn.textContent = label;
          received(q);
        }).catch(function () { clearTimeout(timer); fallback(); });
      });
    });
  }

  // Price builder on a service landing: the total is the sum of what is ticked.
  var calc = document.querySelector('[data-calc]');
  if (calc) {
    var outEl = calc.querySelector('[data-total]');
    function sum() {
      var total = 0, core = 0, parts = [];
      calc.querySelectorAll('input[data-p]:checked').forEach(function (i) {
        var n = +i.dataset.p; total += n; if (i.hasAttribute('data-core')) core += n;
        if (n || i.name === 'size' || i.name === 'wall') parts.push(i.dataset.label);
      });
      calc.querySelectorAll('input[data-u]').forEach(function (i) {
        var q = Math.max(0, Math.min(20, parseInt(i.value, 10) || 0));
        if (q) { total += q * (+i.dataset.u); parts.push(i.dataset.label + ' x ' + q); }
      });
      var floor = +calc.dataset.min || 0;
      if (total && total < floor) total = floor;
      var second = calc.querySelector('[data-second]');
      if (second && second.checked) { total += core - (+calc.dataset.off); parts.push(second.dataset.label); }
      outEl.textContent = '$' + total;
      return { total: total, parts: parts };
    }
    calc.addEventListener('change', sum);
    calc.addEventListener('input', sum);
    sum();
    calc.addEventListener('submit', function (e) {
      e.preventDefault();
      var r = sum();
      var qf = document.getElementById('qform');
      if (!qf) return;
      qf.elements.details.value = calc.dataset.msg + '\n' + r.parts.join('\n') + '\n' + calc.dataset.totalLabel + ': $' + r.total;
      [].forEach.call(qf.elements.service.options, function (o) { if (o.textContent === calc.dataset.service) o.selected = true; });
      track('calc');
      document.getElementById('quote').scrollIntoView({ behavior: 'smooth' });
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
