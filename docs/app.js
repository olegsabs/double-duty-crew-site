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
