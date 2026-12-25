/* The memory wall: size, look, wall color and the visitor's own photos, drawn on the room. Photos are shown from the phone's memory and never sent. */
(function () {
  var lab = document.querySelector('[data-mw]');
  if (!lab) return;
  var cfg = JSON.parse(lab.dataset.mw), box = lab.querySelector('.mw-frames'), paint = lab.querySelector('.mw-paint');
  var totalEl = lab.querySelector('.mw-total'), bar = document.querySelector('[data-mw-bar]'), file = lab.querySelector('input[type=file]');
  var details = document.querySelector('#quote textarea[name=details]');
  var SAMPLES = 15, ROOM_W = 132, ROOM_H = 132 * 1466 / 1600, MIDDLE = 41.5, GAP = 2.2;
  // Outer sizes in inches: B holds a 16x20 print, S an 11x14 one, with a 2 inch mat and the frame. L is S on its side.
  var SIZE = { B: [21.5, 25.5], S: [16.5, 19.5], L: [19.5, 16.5] };
  var COLS = { 5: ['S', 'B', 'S', 'B', 'S'], 10: ['SS', 'BL', 'LB', 'BL', 'SS'], 15: ['LBL', 'BLL', 'LLB', 'BLL', 'LBL'] };
  var mine = [];

  function val(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').value; }
  function label(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').parentNode.querySelector('b').textContent; }

  function hang() {
    var cols = COLS[val('set')], bare = val('style') === 'canvas', i = 0;
    var width = cols.reduce(function (w, c) { return w + Math.max.apply(null, c.split('').map(function (k) { return SIZE[k][0]; })); }, GAP * (cols.length - 1));
    var x = (ROOM_W - width) / 2;
    box.textContent = '';
    box.className = 'mw-frames mw-' + val('style');
    cols.forEach(function (c) {
      var keys = c.split(''), w = Math.max.apply(null, keys.map(function (k) { return SIZE[k][0]; }));
      var h = keys.reduce(function (s, k) { return s + SIZE[k][1]; }, GAP * (keys.length - 1)), y = MIDDLE - h / 2;
      keys.forEach(function (k) {
        var s = SIZE[k], f = document.createElement('span'), im = new Image();
        f.className = 'mw-f';
        f.style.cssText = 'left:' + (x + (w - s[0]) / 2) / ROOM_W * 100 + '%;top:' + y / ROOM_H * 100 + '%;width:' + s[0] / ROOM_W * 100 + '%;height:' + s[1] / ROOM_H * 100 + '%;--i:' + i;
        im.alt = '';
        im.src = mine.length ? mine[i % mine.length] : '/mw/p' + (i % SAMPLES + 1) + '.webp';
        f.appendChild(im); box.appendChild(f);
        y += s[1] + GAP; i++;
      });
      x += w + GAP;
    });
    scale();
  }
  // Frame and mat are inches too, so they follow the width of the room.
  function scale() {
    var inch = box.clientWidth / ROOM_W, thin = val('style') === 'gallery';
    box.style.setProperty('--b', Math.max(1, inch * (thin ? .6 : 1)) + 'px');
    box.style.setProperty('--m', Math.max(1.5, inch * 1.9) + 'px');
  }
  function sum() {
    var wall = val('wall'), n = cfg.prices[val('set')] + (wall === 'none' ? 0 : cfg.prices.paint), usd = '$' + n.toLocaleString('en-US');
    totalEl.textContent = usd;
    if (bar) bar.textContent = 'I want this wall, ' + usd;
    paint.style.backgroundColor = cfg.walls[wall];
    if (!details) return;
    // Our three lines lead the text; whatever the visitor typed after them stays.
    var note = details.value.replace(/^Memory wall: .*\n.*\nTotal: .* before sales tax\n?/, '');
    details.value = 'Memory wall: ' + label('set') + ', ' + label('style') + '\n' + (wall === 'none' ? 'Wall stays as it is' : 'Paint one wall: ' + label('wall')) + '\nTotal: ' + usd + ' before sales tax' + (note ? '\n' + note : '');
  }
  lab.addEventListener('change', function (e) {
    if (e.target === file) {
      if (!file.files.length) return;
      mine.forEach(function (u) { URL.revokeObjectURL(u); });
      mine = [].slice.call(file.files, 0, SAMPLES).map(function (f) { return URL.createObjectURL(f); });
      lab.querySelector('.mw-tag').textContent = 'Your photos, example room';
      hang();
      lab.querySelector('.mw-room').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      return;
    }
    if (e.target.name === 'mw-set' || e.target.name === 'mw-style') hang();
    sum();
  });
  window.addEventListener('resize', scale);
  hang(); sum();
  // The request form restores an earlier draft of its text on "pageshow"; what is chosen on the wall is newer.
  window.addEventListener('pageshow', function () { setTimeout(sum, 0); });
})();
