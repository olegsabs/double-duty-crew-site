(function () {
  var f = document.getElementById('qform');
  if (!f) return;
  var mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var d = new FormData(f);
    var lines = [f.dataset.hi,
      d.get('service') + ' — ' + d.get('city'),
      d.get('when')];
    var det = (d.get('details') || '').trim();
    if (det) lines.push(det);
    var name = (d.get('name') || '').trim();
    if (name) lines.push('— ' + name);
    var body = encodeURIComponent(lines.join('\n'));
    if (mobile) {
      window.location.href = 'sms:' + f.dataset.phone + '?&body=' + body;
    } else {
      window.location.href = 'mailto:' + f.dataset.email + '?subject=' +
        encodeURIComponent('Quote request: ' + d.get('service')) + '&body=' + body;
    }
  });
})();

(function () {
  var f = document.getElementById('ask');
  if (!f) return;
  var inp = f.querySelector('input[name=job]');
  var mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
  f.querySelectorAll('.tchip').forEach(function (b) {
    b.addEventListener('click', function () {
      b.classList.toggle('on');
      var picked = [].map.call(f.querySelectorAll('.tchip.on'), function (x) { return x.textContent; });
      inp.value = picked.join(', ');
      inp.focus();
    });
  });
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var job = (inp.value || '').trim();
    var body = encodeURIComponent(f.dataset.hi + (job ? '\n' + job : ''));
    if (mobile) window.location.href = 'sms:' + f.dataset.phone + '?&body=' + body;
    else window.location.href = 'mailto:' + f.dataset.email + '?subject=' + encodeURIComponent('Quote request') + '&body=' + body;
  });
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
