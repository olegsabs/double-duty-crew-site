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
