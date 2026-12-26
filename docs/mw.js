/* The memory wall: size, layout, look, wall color and the visitor's own photos, drawn on the room. Photos are shown from the phone's memory and never sent. */
(function () {
  var lab = document.querySelector('[data-mw]');
  if (!lab) return;
  var cfg = JSON.parse(lab.dataset.mw), box = lab.querySelector('.mw-frames'), paint = lab.querySelector('.mw-paint');
  var totalEl = lab.querySelector('.mw-total'), bar = document.querySelector('[data-mw-bar]'), file = lab.querySelector('input[type=file]');
  var tag = lab.querySelector('.mw-tag'), tryB = lab.querySelector('.mw-try b'), tryS = lab.querySelector('.mw-try small'), big = lab.querySelector('.mw-big'), fit = lab.querySelector('.mw-fit');
  var details = document.querySelector('#quote textarea[name=details]'), note = document.querySelector('[data-mw-note]');
  var mini = document.querySelector('[data-mw-mini]'), chips = document.querySelector('[data-mw-chips]'), total2 = document.querySelector('[data-mw-total]');
  var room = lab.querySelector('.mw-room'), peek = document.querySelector('[data-mw-peek]'), panel = lab.querySelector('.mw-panel');
  var SAMPLES = 15, ROOM_W = 132, ROOM_H = 132 * 1466 / 1600, MIDDLE = 41.5, GAP = cfg.gap;
  // Outer sizes in inches come from the page (memory_wall.py). A lower-case letter is the same frame on its side.
  function size(k) { var s = cfg.size[k.toUpperCase()]; return k === k.toUpperCase() ? s : [s[1], s[0]]; }
  // The visitor's photos by frame number, each as {u: address in the phone's memory, w, h}. Until the first one arrives the wall shows samples; after it, every frame without a photo is an empty one with a plus.
  var mine = [], own = false, picked = -1, startAt = -1;

  function val(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').value; }
  function label(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').parentNode.querySelector('b').textContent; }

  function hang(quiet) {
    var cols = cfg.layouts[val('layout')][val('set')], i = 0;
    var width = cols.reduce(function (w, c) { return w + Math.max.apply(null, c.split('').map(function (k) { return size(k)[0]; })); }, GAP * (cols.length - 1));
    var x = (ROOM_W - width) / 2;
    box.textContent = '';
    box.className = 'mw-frames mw-' + val('style') + (own ? ' mw-own' : '');
    cols.forEach(function (c) {
      var keys = c.split(''), w = Math.max.apply(null, keys.map(function (k) { return size(k)[0]; }));
      var h = keys.reduce(function (s, k) { return s + size(k)[1]; }, GAP * (keys.length - 1)), y = MIDDLE - h / 2;
      keys.forEach(function (k) {
        var s = size(k), f = document.createElement(own ? 'button' : 'span'), src = own ? mine[i] && mine[i].u : '/mw/p' + (i % SAMPLES + 1) + '.webp';
        f.className = 'mw-f' + (src ? '' : ' mw-empty') + (i === picked ? ' mw-picked' : '');
        f.style.cssText = 'left:' + (x + (w - s[0]) / 2) / ROOM_W * 100 + '%;top:' + y / ROOM_H * 100 + '%;width:' + s[0] / ROOM_W * 100 + '%;height:' + s[1] / ROOM_H * 100 + '%;--i:' + i + (quiet ? ';animation:none' : '');
        if (own) { f.type = 'button'; f.dataset.i = i; f.setAttribute('aria-label', src ? 'Photo ' + (i + 1) + ', tap to move it' : 'Empty frame ' + (i + 1) + ', tap to add a photo'); }
        if (src) { var im = new Image(); im.alt = ''; im.src = src; f.appendChild(im); }
        box.appendChild(f);
        y += s[1] + GAP; i++;
      });
      x += w + GAP;
    });
    scale();
    if (mini && mini.firstChild) sum();
    if (!own) return;
    var n = +val('set'), have = mine.slice(0, n).filter(Boolean).length;
    tag.textContent = 'Your photos: ' + have + ' of ' + n;
    tryB.textContent = picked >= 0 ? 'Replace this photo' : have < n ? 'Add ' + (n - have) + ' more' : 'Change a photo';
    tryS.textContent = picked >= 0 ? 'Pick a new one here, or tap another frame to move it there.'
      : have < n ? 'Tap a photo, then another frame, and they swap. Nothing is uploaded.'
      : 'Tap the photo on the wall first, then pick a new one here.';
  }
  // Frame and mat are inches too, so they follow the width of the room.
  function scale() {
    var inch = box.clientWidth / ROOM_W, thin = val('style') === 'gallery';
    box.style.setProperty('--b', Math.max(1, inch * (thin ? .6 : 1)) + 'px');
    box.style.setProperty('--m', Math.max(1.5, inch * 1.9) + 'px');
  }
  function sum() {
    var wall = val('wall'), painted = wall !== 'none', byPhoto = painted && val('size') === 'big';
    var usd = '$' + (cfg.prices[val('set')] + (painted && !byPhoto ? cfg.prices.paint : 0)).toLocaleString('en-US');
    big.hidden = !painted;
    totalEl.textContent = usd + (byPhoto ? ' + paint' : '');
    if (bar) bar.textContent = 'I want this wall, ' + usd + (byPhoto ? ' + paint' : '');
    paint.style.backgroundColor = cfg.walls[wall];
    ticket(usd + (byPhoto ? ' + paint' : ''), painted ? label('wall') + ' wall' + (byPhoto ? ', price by photo' : '') : 'Wall stays as it is');
    if (!details) return;
    // The request carries our three lines and then the visitor's own note.
    var extra = note ? note.value.trim() : '';
    details.value = 'Memory wall: ' + label('set') + ', ' + label('layout') + ', ' + label('style') + '\n'
      + (painted ? 'Paint one wall: ' + label('wall') + (byPhoto ? ', a bigger wall, price by photo' : ', regular size') : 'Wall stays as it is')
      + '\nTotal: ' + usd + (byPhoto ? ' plus paint,' : '') + ' before sales tax' + (extra ? '\n' + extra : '');
  }
  function keys() { return cfg.layouts[val('layout')][val('set')].join('').split(''); }
  // Which photo suits which frame: wide photos into wide frames, and the sharpest ones into the biggest frames.
  function place(photos, free) {
    var ks = keys(), rank = { S: 1, M: 2, L: 3 }, left = [];
    free.slice().sort(function (a, b) { return rank[ks[b].toUpperCase()] - rank[ks[a].toUpperCase()]; }).forEach(function (i) {
      var wide = ks[i] !== ks[i].toUpperCase(), best = -1;
      photos.forEach(function (p, k) { if (p && (p.w > p.h) === wide && (best < 0 || p.w * p.h > photos[best].w * photos[best].h)) best = k; });
      if (best < 0) return left.push(i);
      mine[i] = photos[best]; photos[best] = null;
    });
    photos = photos.filter(Boolean);
    left.sort(function (a, b) { return a - b; }).forEach(function (i) { if (photos.length) mine[i] = photos.shift(); });
  }
  function measure(f) {
    return new Promise(function (done) {
      var u = URL.createObjectURL(f), im = new Image();
      im.onload = function () { done({ u: u, w: im.naturalWidth, h: im.naturalHeight }); };
      im.onerror = function () { URL.revokeObjectURL(u); done(null); };
      im.src = u;
    });
  }
  // The same wall in small: on the ticket by the form, and at the top of a phone screen while the choices below it are being made.
  function small(into) {
    if (!into) return;
    var copy = room.cloneNode(true), tag = copy.querySelector('.mw-tag'), frames = copy.querySelector('.mw-frames'), inch = (into.clientWidth || room.clientWidth) / ROOM_W;
    copy.removeAttribute('role'); copy.removeAttribute('aria-label');
    [].forEach.call(copy.querySelectorAll('.mw-picked'), function (f) { f.classList.remove('mw-picked'); });
    if (tag) tag.remove();
    frames.style.setProperty('--b', Math.max(1, inch * (val('style') === 'gallery' ? .6 : 1)) + 'px');
    frames.style.setProperty('--m', Math.max(1, inch * 1.9) + 'px');
    into.textContent = ''; into.appendChild(copy);
  }
  // On a phone the big wall scrolls away above the choices, so the small one comes down while they are on screen.
  var phone = window.matchMedia('(max-width:899px)'), waiting = false;
  function peeking() {
    waiting = false;
    if (!peek) return;
    var r = room.getBoundingClientRect(), p = panel.getBoundingClientRect();
    peek.classList.toggle('is-on', phone.matches && r.top + r.height * .62 < 0 && p.bottom > peek.offsetHeight + 150);
  }
  window.addEventListener('scroll', function () { if (!waiting) { waiting = true; requestAnimationFrame(peeking); } }, { passive: true });
  // The ticket by the form: the same wall in small, and the choices as chips instead of text in a field.
  function ticket(price, wall) {
    small(peek);
    if (!mini) return;
    var n = +val('set'), have = own ? mine.slice(0, n).filter(Boolean).length : 0;
    small(mini);
    total2.textContent = price;
    chips.textContent = '';
    [label('set'), label('layout'), label('style'), wall].concat(have ? ['Your photos: ' + have + ' of ' + n] : []).forEach(function (t) {
      var li = document.createElement('li'); li.textContent = t; chips.appendChild(li);
    });
  }
  // The first batch picks the size of the wall. Later photos go into the empty frames; a full wall starts again.
  function add(files) {
    var first = !own, total = files.length, tapped = startAt, chosen = picked;
    startAt = -1;
    Promise.all(files.slice(0, SAMPLES).map(measure)).then(function (photos) {
      photos = photos.filter(Boolean);
      if (!photos.length) return;
      if (first) {
        var want = photos.length <= 5 ? 5 : photos.length <= 10 ? 10 : 15;
        lab.querySelector('input[name=mw-set][value="' + want + '"]').checked = true;
        fit.hidden = false;
        fit.innerHTML = '<b>' + (total === 1 ? '1 photo' : total + ' photos') + ':</b> ' + (total > SAMPLES
          ? 'the wall shows the first 15. For a bigger wall, say so in the request and we plan it with you.'
          : 'a ' + want + '-frame wall fits.' + (photos.length < want ? ' Fill the empty frames, or keep them for later.' : ''));
      }
      var n = +val('set'), free = [], j;
      for (j = 0; j < n; j++) if (!mine[j]) free.push(j);
      // A photo that is picked on the wall is the one to replace. Nothing else is ever thrown away.
      if (chosen >= 0 && mine[chosen]) { URL.revokeObjectURL(mine[chosen].u); mine[chosen] = photos.shift(); }
      else if (!free.length) {
        fit.hidden = false;
        fit.innerHTML = '<b>The wall is full.</b> Tap the photo you want to change, then pick a new one.';
      }
      photos.splice(free.length).forEach(function (p) { URL.revokeObjectURL(p.u); });
      if (tapped >= 0 && !mine[tapped]) { mine[tapped] = photos.shift(); free.splice(free.indexOf(tapped), 1); }
      place(photos, free);
      own = true; picked = -1;
      hang(!first); sum();
      lab.querySelector('.mw-room').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    });
  }
  box.addEventListener('click', function (e) {
    var f = e.target.closest('.mw-f');
    if (!own || !f) return;
    var i = +f.dataset.i, t;
    if (picked < 0) {
      if (!mine[i]) { startAt = i; file.click(); return; }
      picked = i;
    } else {
      if (i !== picked) { t = mine[i]; mine[i] = mine[picked]; mine[picked] = t; }
      picked = -1;
    }
    hang(true);
  });
  lab.addEventListener('change', function (e) {
    if (e.target === file) {
      var files = [].slice.call(file.files);
      file.value = '';
      if (files.length) add(files);
      return;
    }
    if (e.target.name === 'mw-set') {
      // A smaller wall keeps the photos: the ones from frames that are gone move into the empty frames that are left.
      var n = +val('set'), rest = mine.slice(n).filter(Boolean);
      for (var j = 0; j < n && rest.length; j++) if (!mine[j]) mine[j] = rest.shift();
      mine = mine.slice(0, n).concat(rest);
    }
    if (/^mw-(set|layout|style)$/.test(e.target.name)) { picked = -1; hang(); }
    sum();
  });
  window.addEventListener('resize', function () { scale(); sum(); });
  if (note) note.addEventListener('input', sum);
  hang(); sum();
  // The request form restores an earlier draft of its text on "pageshow"; what is chosen on the wall is newer.
  window.addEventListener('pageshow', function () { setTimeout(sum, 0); });
})();
