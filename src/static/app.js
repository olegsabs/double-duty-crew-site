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

  var q = document.getElementById('qform');
  if (q) q.addEventListener('submit', function (e) {
    e.preventDefault();
    var d = new FormData(q);
    var where = d.get('city');
    var b = (d.get('building') || '').trim();
    if (b) where += ', ' + b;
    var lines = [q.dataset.hi, d.get('service') + ' — ' + where, d.get('when')];
    var det = (d.get('details') || '').trim();
    if (det) lines.push(det);
    var name = (d.get('name') || '').trim();
    if (name) lines.push('— ' + name);
    if (d.get('optin') && q.dataset.optin) lines.push(q.dataset.optin);
    deliver(q, 'Quote request: ' + d.get('service'), lines.join('\n'));
  });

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
