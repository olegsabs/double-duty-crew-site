/* The memory wall: size, layout, look, wall color and the visitor's own photos, drawn on the room. Photos are shown from the phone's memory, and the face finder that picks the crop runs on the phone too.
   Nothing is sent while the visitor plays. Once they start filling in the request form, small copies of the photos on the wall and the crop of each go to /api/photos,
   and the form (app.js) attaches that album to the request. On the closed page there is no form to fill in, so nothing is ever sent. */
(function () {
  var lab = document.querySelector('[data-mw]');
  if (!lab) return;
  var cfg = JSON.parse(lab.dataset.mw), box = lab.querySelector('.mw-frames'), paint = lab.querySelector('.mw-paint'), holesIn = lab.querySelector('input[name=mw-holes]');
  var totalEl = lab.querySelector('.mw-total'), bar = document.querySelector('[data-mw-bar]'), file = lab.querySelector('input[type=file]');
  var tag = lab.querySelector('.mw-tag'), tryB = lab.querySelector('.mw-try b'), tryS = lab.querySelector('.mw-try small'), big = lab.querySelector('.mw-big'), fit = lab.querySelector('.mw-fit');
  var details = document.querySelector('#quote textarea[name=details]'), note = document.querySelector('[data-mw-note]');
  var mini = document.querySelector('[data-mw-mini]'), chips = document.querySelector('[data-mw-chips]'), total2 = document.querySelector('[data-mw-total]'), per = document.querySelector('[data-mw-per]');
  var room = lab.querySelector('.mw-room'), peek = document.querySelector('[data-mw-peek]'), panel = lab.querySelector('.mw-panel');
  var SAMPLES = 15, ROOM_W = 132, ROOM_H = 132 * 1466 / 1600, MIDDLE = 41.5, GAP = cfg.gap;
  // Outer sizes in inches come from the page (memory_wall.py). A lower-case letter is the same frame on its side.
  function size(k) { var s = cfg.size[k.toUpperCase()]; return k === k.toUpperCase() ? s : [s[1], s[0]]; }
  // The visitor's photos by frame number, each as {u: address in the phone's memory, w, h}. Until the first one arrives the wall shows samples; after it, every frame without a photo is an empty one with a plus.
  // A photo also carries f: the faces found in it, as [x, y, w, h] in shares of the picture (undefined until it has been looked at),
  // and, once the visitor has moved it by hand, manual: true with mx, my (the middle of what shows) and z (zoom).
  var mine = [], own = false, picked = -1, startAt = -1;
  var act = lab.querySelector('.mw-act'), ed = lab.querySelector('[data-mw-ed]');
  // Dots per inch of print: under SMALL the editor says the photo is small for its frame, under TINY the frame on the wall gets a mark too.
  var SMALL = 100, TINY = 72;

  // The print inside frame k, in inches, turned with the frame.
  function print(k) { var s = cfg.print[k.toUpperCase()]; return k === k.toUpperCase() ? s : [s[1], s[0]]; }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  // What shows of photo p in frame k: a window of vw by vh around cx, cy, all in shares of the picture.
  // By hand if the visitor moved it; otherwise around the faces; with no faces, a little above the middle.
  function crop(p, k) {
    var P = print(k), a = P[0] / P[1], ia = p.w / p.h, z = p.manual ? p.z : 1;
    var vw = (ia > a ? a / ia : 1) / z, vh = (ia > a ? 1 : ia / a) / z, cx = .5, cy = vh / 2 + (1 - vh) * .28, cut = false, f = p.f;
    if (f && f.length) {
      var x0 = 1, y0 = 1, x1 = 0, y1 = 0;
      f.forEach(function (b) { x0 = Math.min(x0, b[0]); y0 = Math.min(y0, b[1]); x1 = Math.max(x1, b[0] + b[2]); y1 = Math.max(y1, b[1] + b[3]); });
      if (!p.manual) {
        // Room for hair above and a chin below, then keep every face inside if the window is big enough for them.
        var h = (y1 - y0) / (f.length > 1 ? 2 : 1), w = (x1 - x0) / (f.length > 1 ? 2 : 1);
        var px0 = x0 - w * .25, px1 = x1 + w * .25, py0 = y0 - h * .45, py1 = y1 + h * .3;
        cx = (x0 + x1) / 2; cy = (y0 + y1) / 2 + vh * .06;
        if (px1 - px0 <= vw) cx = clamp(cx, px1 - vw / 2, px0 + vw / 2);
        if (py1 - py0 <= vh) cy = clamp(cy, py1 - vh / 2, py0 + vh / 2);
      }
    }
    if (p.manual) { cx = p.mx; cy = p.my; }
    cx = clamp(cx, vw / 2, 1 - vw / 2); cy = clamp(cy, vh / 2, 1 - vh / 2);
    if (f && f.length) cut = f.some(function (b) {
      var mx = b[0] + b[2] / 2, my = b[1] + b[3] / 2;
      return Math.abs(mx - cx) > vw / 2 - b[2] * .25 || Math.abs(my - cy) > vh / 2 - b[3] * .25;
    });
    var dpi = vw * p.w / P[0];
    return { vw: vw, vh: vh, cx: cx, cy: cy, cut: cut, small: dpi < SMALL, tiny: dpi < TINY };
  }
  function put(im, v) {
    im.style.cssText = 'width:' + 100 / v.vw + '%;height:' + 100 / v.vh + '%;left:' + -(v.cx - v.vw / 2) / v.vw * 100 + '%;top:' + -(v.cy - v.vh / 2) / v.vh * 100 + '%';
  }

  var ruler = lab.querySelector('[data-mw-scale]');
  function feet(n) { n = Math.round(n); return [n >= 12 ? Math.floor(n / 12) + ' ft' : '', n % 12 ? n % 12 + ' in' : ''].filter(Boolean).join(' '); }
  if (ruler) ruler.addEventListener('click', function () {
    var on = room.classList.toggle('is-sized');
    ruler.setAttribute('aria-pressed', on);
  });
  function val(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').value; }
  function label(n) { return lab.querySelector('input[name=mw-' + n + ']:checked').parentNode.querySelector('b').textContent; }

  function hang(quiet) {
    var cols = cfg.layouts[val('layout')][val('set')], i = 0;
    var width = cols.reduce(function (w, c) { return w + Math.max.apply(null, c.split('').map(function (k) { return size(k)[0]; })); }, GAP * (cols.length - 1));
    var x = (ROOM_W - width) / 2, tall = 0;
    box.textContent = '';
    box.className = 'mw-frames mw-' + val('style') + (own ? ' mw-own' : '');
    cols.forEach(function (c) {
      var keys = c.split(''), w = Math.max.apply(null, keys.map(function (k) { return size(k)[0]; }));
      var h = keys.reduce(function (s, k) { return s + size(k)[1]; }, GAP * (keys.length - 1)), y = MIDDLE - h / 2;
      tall = Math.max(tall, h);
      keys.forEach(function (k) {
        var s = size(k), f = document.createElement(own ? 'button' : 'span'), src = own ? mine[i] && mine[i].u : '/mw/p' + (i % SAMPLES + 1) + '.webp';
        f.className = 'mw-f' + (src ? '' : ' mw-empty') + (i === picked ? ' mw-picked' : '');
        f.style.cssText = 'left:' + (x + (w - s[0]) / 2) / ROOM_W * 100 + '%;top:' + y / ROOM_H * 100 + '%;width:' + s[0] / ROOM_W * 100 + '%;height:' + s[1] / ROOM_H * 100 + '%;--i:' + i + (quiet ? ';animation:none' : '');
        if (own) { f.type = 'button'; f.dataset.i = i; f.setAttribute('aria-label', src ? 'Photo ' + (i + 1) + ', tap to move it' : 'Empty frame ' + (i + 1) + ', tap to add a photo'); }
        if (src) {
          var im = new Image(); im.alt = ''; im.src = src;
          if (own) {
            var ph = document.createElement('span'), v = crop(mine[i], k);
            ph.className = 'mw-ph'; put(im, v); ph.appendChild(im); f.appendChild(ph);
            if (v.tiny || v.cut) f.classList.add('mw-warn');
          } else f.appendChild(im);
        }
        f.dataset.d = Math.round(s[0]) + ' × ' + Math.round(s[1]) + ' in';
        box.appendChild(f);
        y += s[1] + GAP; i++;
      });
      x += w + GAP;
    });
    if (ruler) ruler.textContent = feet(width) + ' wide, ' + feet(tall) + ' tall';
    scale();
    if (act) act.hidden = picked < 0 || !mine[picked];
    room.classList.toggle('is-picked', picked >= 0);
    if (act && !(ed && ed.showModal)) act.firstChild.hidden = true;
    if (mini && mini.firstChild) sum();
    if (!own) return;
    var n = +val('set'), have = mine.slice(0, n).filter(Boolean).length;
    tag.textContent = 'Your photos: ' + have + ' of ' + n;
    tryB.textContent = picked >= 0 ? 'Replace this photo' : have < n ? 'Add ' + (n - have) + ' more' : 'Change a photo';
    tryS.textContent = picked >= 0 ? 'Or tap another frame and the two swap places.'
      : have < n ? 'Tap a photo to move it, zoom it or swap it.'
      : 'Tap a photo on the wall to move it, zoom it or change it.';
  }
  // Frame and mat are inches too, so they follow the width of the room.
  function scale() {
    var inch = box.clientWidth / ROOM_W, thin = val('style') === 'gallery';
    box.style.setProperty('--b', Math.max(1, inch * (thin ? .6 : 1)) + 'px');
    box.style.setProperty('--m', Math.max(1.5, inch * 1.9) + 'px');
  }
  function sum() {
    var wall = val('wall'), painted = wall !== 'none', byPhoto = painted && val('size') === 'big';
    // Old picture holes: an option of its own, and part of the job when we paint the wall anyway.
    var holes = !!(holesIn && holesIn.checked), holesPaid = holes && !painted;
    if (holesIn) holesIn.parentNode.querySelector('[data-mw-holes]').textContent = painted ? 'Included with the paint' : '+$' + cfg.prices.holes;
    var usd = '$' + (cfg.prices[val('set')] + (painted && !byPhoto ? cfg.prices.paint : 0) + (holesPaid ? cfg.prices.holes : 0)).toLocaleString('en-US');
    big.hidden = !painted;
    totalEl.textContent = usd + (byPhoto ? ' + paint' : '');
    if (bar) bar.textContent = 'I want this wall, ' + usd + (byPhoto ? ' + paint' : '');
    paint.style.backgroundColor = cfg.walls[wall];
    ticket(usd + (byPhoto ? ' + paint' : ''), painted ? label('wall') + ' wall' + (byPhoto ? ', price by photo' : '') : 'Wall stays as it is', holes, holesPaid);
    touch();
    if (!details) return;
    // The request carries our three lines and then the visitor's own note.
    var extra = note ? note.value.trim() : '';
    details.value = 'Memory wall: ' + val('set') + ' frames, ' + label('layout') + ', ' + label('style') + '\n'
      + (painted ? 'Paint one wall: ' + label('wall') + (byPhoto ? ', a bigger wall, price by photo' : ', regular size') : 'Wall stays as it is')
      + (holes ? '\nFill the holes left by old pictures: ' + (holesPaid ? '+$' + cfg.prices.holes : 'included with the paint') : '')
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
    [].forEach.call(copy.querySelectorAll('.mw-act,.mw-own-wall,.mw-scale'), function (x) { x.remove(); });
    copy.classList.remove('is-picked', 'is-sized');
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
  function ticket(price, wall, holes, holesPaid) {
    small(peek);
    if (!mini) return;
    var n = +val('set'), have = own ? mine.slice(0, n).filter(Boolean).length : 0;
    small(mini);
    total2.textContent = price;
    if (per) per.textContent = '$' + Math.round(cfg.prices[n] / n) + ' a frame' + (val('wall') === 'none' ? '' : val('size') === 'big' ? ', paint priced by photo' : ' + $' + cfg.prices.paint + ' paint') + (holesPaid ? ' + $' + cfg.prices.holes + ' holes' : '');
    chips.textContent = '';
    [val('set') + ' frames', label('layout'), label('style'), wall].concat(holes ? ['Old holes filled'] : []).concat(have ? ['Your photos: ' + have + ' of ' + n] : []).forEach(function (t) {
      var li = document.createElement('li'); li.textContent = t; chips.appendChild(li);
    });
  }
  // Faces are found on the phone itself, so the photos still go nowhere. The finder is 1.5 MB and is fetched only once photos are picked.
  var FACE = '/mw/face/', finder = null, queue = [], busy = false, found = 0, base = '';
  function detector() {
    return finder || (finder = new Promise(function (ok, no) {
      var s = document.createElement('script');
      s.src = FACE + 'face-api.js?v=' + cfg.face;
      s.onload = function () { window.faceapi.nets.tinyFaceDetector.loadFromUri(FACE).then(ok, no); };
      s.onerror = no;
      document.head.appendChild(s);
    }));
  }
  // The finder looks at a copy no wider than 1024 px, at two sizes: the smaller one is better with big faces, the bigger one with small ones.
  function look(p) {
    return new Promise(function (done) {
      var im = new Image();
      im.onerror = function () { done([]); };
      im.onload = function () {
        var k = Math.min(1, 1024 / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement('canvas'), fa = window.faceapi, all = [];
        c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
        c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
        function pass(n) { return fa.detectAllFaces(c, new fa.TinyFaceDetectorOptions({ inputSize: n, scoreThreshold: .4 })); }
        pass(416).then(function (a) { return pass(608).then(function (b) { return a.concat(b); }); }).then(function (ds) {
          ds.sort(function (a, b) { return b.score - a.score; }).forEach(function (d) {
            var b = [d.box.x / c.width, d.box.y / c.height, d.box.width / c.width, d.box.height / c.height];
            var twice = all.some(function (o) {
              var ix = Math.max(0, Math.min(o[0] + o[2], b[0] + b[2]) - Math.max(o[0], b[0])), iy = Math.max(0, Math.min(o[1] + o[3], b[1] + b[3]) - Math.max(o[1], b[1]));
              return ix * iy > .3 * Math.min(o[2] * o[3], b[2] * b[3]);
            });
            if (!twice) all.push(b);
          });
          done(all);
        }, function () { done([]); });
      };
      im.src = p.u;
    });
  }
  function note2() {
    fit.hidden = false;
    fit.innerHTML = base + (queue.length || busy ? ' Finding the faces…' : found ? ' <b>Faces are kept in the frame.</b> Tap a photo to move or zoom it.' : ' Tap a photo to move or zoom it.');
  }
  function next() {
    if (busy || !queue.length) return note2();
    busy = true;
    var p = queue.shift();
    detector().then(function () { return look(p); }).then(function (f) { p.f = f; }, function () { p.f = []; }).then(function () {
      busy = false;
      if (p.f.length) found++;
      if (mine.indexOf(p) >= 0 && !p.manual) { hang(true); if (edI >= 0) draw(); }
      next();
    });
  }
  // The editor: one photo, big, in the shape of its frame. Drag moves it, pinch, wheel or the slider zooms.
  var stage = ed && ed.querySelector('[data-mw-stage]'), edIm = stage && stage.querySelector('img'), zoom = ed && ed.querySelector('input[type=range]'), edQ = ed && ed.querySelector('.mw-ed-q');
  var edI = -1, pts = {}, pinch = 0;
  function draw() {
    var p = mine[edI];
    if (!p) return;
    var v = crop(p, keys()[edI]);
    put(edIm, v);
    zoom.value = p.manual ? p.z : 1;
    edQ.hidden = !(v.cut || v.small);
    edQ.textContent = v.cut ? 'A face is cut off. Drag it back in, zoom out, or move the photo to another frame.'
      : v.small ? 'This photo is small for this frame and can print soft. Zoom out or use a smaller frame. We check every photo before printing.' : '';
  }
  // The first touch takes the photo over from the automatic crop, starting from what it shows now.
  function hold() {
    var p = mine[edI];
    if (!p.manual) { var v = crop(p, keys()[edI]); p.mx = v.cx; p.my = v.cy; p.z = 1; p.manual = true; }
    return p;
  }
  function settle(p) { var v = crop(p, keys()[edI]); p.mx = v.cx; p.my = v.cy; draw(); }
  function edit(i) {
    if (!ed || !ed.showModal || !mine[i]) return;
    var P = print(keys()[i]);
    edI = i;
    stage.style.aspectRatio = P[0] + ' / ' + P[1];
    stage.style.width = 'min(100vw - 110px, 400px, ' + 52 * P[0] / P[1] + 'vh)';
    edIm.src = mine[i].u;
    draw();
    ed.showModal();
  }
  if (ed && ed.showModal) {
    stage.addEventListener('pointerdown', function (e) { stage.setPointerCapture(e.pointerId); pts[e.pointerId] = [e.clientX, e.clientY]; pinch = 0; });
    stage.addEventListener('pointermove', function (e) {
      var o = pts[e.pointerId], ids = Object.keys(pts);
      if (!o || edI < 0) return;
      var p = hold();
      if (ids.length === 1) {
        var v = crop(p, keys()[edI]), r = stage.getBoundingClientRect();
        p.mx = v.cx - (e.clientX - o[0]) / r.width * v.vw; p.my = v.cy - (e.clientY - o[1]) / r.height * v.vh;
        pts[e.pointerId] = [e.clientX, e.clientY];
      } else {
        pts[e.pointerId] = [e.clientX, e.clientY];
        var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch) p.z = clamp(p.z * d / pinch, 1, 3);
        pinch = d;
      }
      settle(p);
    });
    ['pointerup', 'pointercancel'].forEach(function (n) { stage.addEventListener(n, function (e) { delete pts[e.pointerId]; pinch = 0; }); });
    stage.addEventListener('wheel', function (e) { e.preventDefault(); var p = hold(); p.z = clamp(p.z * (e.deltaY < 0 ? 1.08 : 1 / 1.08), 1, 3); settle(p); }, { passive: false });
    zoom.addEventListener('input', function () { var p = hold(); p.z = +zoom.value; settle(p); });
    ed.addEventListener('click', function (e) {
      var b = e.target.closest('[data-ed]');
      if (e.target === ed || (b && b.dataset.ed === 'ok')) return ed.close();
      if (b && mine[edI]) { mine[edI].manual = false; draw(); }
    });
    ed.addEventListener('close', function () { edI = -1; picked = -1; pts = {}; hang(true); sum(); });
  }
  if (act) act.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.act === 'edit') return edit(picked);
    if (b.dataset.act === 'swap') return file.click();
    picked = -1; hang(true);
  });
  var tryL = lab.querySelector('.mw-try');
  if (tryL) tryL.addEventListener('pointerdown', function () { detector().catch(function () {}); });

  // The first batch picks the size of the wall. Later photos go into the empty frames; a full wall starts again.
  function add(files) {
    var first = !own, total = files.length, tapped = startAt, chosen = picked;
    if (!first) base = '';
    startAt = -1;
    Promise.all(files.slice(0, SAMPLES).map(measure)).then(function (photos) {
      photos = photos.filter(Boolean);
      if (!photos.length) return;
      if (first) {
        var want = photos.length <= 3 ? 3 : photos.length <= 5 ? 5 : photos.length <= 10 ? 10 : 15;
        lab.querySelector('input[name=mw-set][value="' + want + '"]').checked = true;
        base = '<b>' + (total === 1 ? '1 photo' : total + ' photos') + ':</b> ' + (total > SAMPLES
          ? 'the wall shows the first 15. For a bigger wall, say so in the request and we plan it with you.'
          : 'a ' + want + '-frame wall fits.' + (photos.length < want ? ' Fill the empty frames, or keep them for later.' : ''));
      }
      var n = +val('set'), free = [], j;
      for (j = 0; j < n; j++) if (!mine[j]) free.push(j);
      // A photo that is picked on the wall is the one to replace. Nothing else is ever thrown away.
      if (chosen >= 0 && mine[chosen]) { URL.revokeObjectURL(mine[chosen].u); mine[chosen] = photos.shift(); }
      else if (!free.length) base = '<b>The wall is full.</b> Tap the photo you want to change, then pick a new one.';
      photos.splice(free.length).forEach(function (p) { URL.revokeObjectURL(p.u); });
      queue = queue.concat(mine[chosen] && mine[chosen].f === undefined ? [mine[chosen]] : [], photos);
      if (tapped >= 0 && !mine[tapped]) { mine[tapped] = photos.shift(); free.splice(free.indexOf(tapped), 1); }
      place(photos, free);
      own = true; picked = -1;
      hang(!first); sum(); next();
      lab.querySelector('.mw-room').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    });
  }
  box.addEventListener('click', function (e) {
    var f = e.target.closest('.mw-f');
    if (dragged) { dragged = false; return; }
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
    if (e.target === wallIn) { if (wallIn.files[0]) myWall(wallIn.files[0]); wallIn.value = ''; return; }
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
  // ---- The visitor's own wall ----
  // A photo of their wall takes the place of the sample room. It is only shown, never sent. Nobody knows how wide that wall is,
  // so the visitor sets the size of the frames with the slider and drags the group into place by any frame (the rest of the picture still scrolls the page).
  var wallIn = lab.querySelector('[data-mw-wall]'), wallBar = lab.querySelector('[data-mw-wallbar]'), roomImg = room.querySelector('img');
  var wall = null, sample = roomImg ? { src: roomImg.getAttribute('src'), srcset: roomImg.getAttribute('srcset'), sizes: roomImg.getAttribute('sizes') } : null, dragged = false;
  function setWall() {
    room.classList.toggle('is-mine', !!wall);
    if (wallBar) wallBar.hidden = !wall;
    box.style.transform = wall ? 'translate(' + wall.x + '%,' + wall.y + '%) scale(' + wall.s + ')' : '';
    if (!own) tag.textContent = wall ? 'Your wall, sample photos' : 'Example, stock photos';
    if (mini && mini.firstChild) sum();
  }
  function myWall(f) {
    var u = URL.createObjectURL(f), im = new Image();
    im.onerror = function () { URL.revokeObjectURL(u); };
    im.onload = function () {
      if (wall) URL.revokeObjectURL(wall.u);
      wall = { u: u, x: 0, y: 0, s: 1 };
      roomImg.removeAttribute('srcset'); roomImg.removeAttribute('sizes'); roomImg.src = u;
      if (wallBar) wallBar.querySelector('input').value = 1;
      setWall();
      room.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
    im.src = u;
  }
  if (wallBar && roomImg) {
    wallBar.querySelector('input').addEventListener('input', function (e) { if (wall) { wall.s = +e.target.value; setWall(); } });
    wallBar.querySelector('button').addEventListener('click', function () {
      if (!wall) return;
      URL.revokeObjectURL(wall.u); wall = null;
      roomImg.src = sample.src; roomImg.setAttribute('srcset', sample.srcset); roomImg.setAttribute('sizes', sample.sizes);
      setWall();
    });
    // Drag the whole group. A drag that starts on a frame must not count as a tap on it.
    var from = null;
    // A picture inside a frame would otherwise start the browser's own drag and cancel ours.
    room.addEventListener('dragstart', function (e) { if (wall) e.preventDefault(); });
    room.addEventListener('pointerdown', function (e) {
      if (!wall || !e.target.closest('.mw-f')) return;
      from = { id: e.pointerId, px: e.clientX, py: e.clientY, x: wall.x, y: wall.y, moved: false };
    });
    room.addEventListener('pointermove', function (e) {
      if (!from || e.pointerId !== from.id) return;
      var dx = e.clientX - from.px, dy = e.clientY - from.py;
      if (!from.moved && Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
      if (!from.moved) { from.moved = true; try { room.setPointerCapture(e.pointerId); } catch (x) {} }
      wall.x = clamp(from.x + dx / room.clientWidth * 100, -45, 45); wall.y = clamp(from.y + dy / room.clientHeight * 100, -25, 55);
      box.style.transform = 'translate(' + wall.x + '%,' + wall.y + '%) scale(' + wall.s + ')';
    });
    ['pointerup', 'pointercancel'].forEach(function (n) { room.addEventListener(n, function (e) {
      if (!from || e.pointerId !== from.id) return;
      // With the pointer captured, the click that follows lands on the room, not on the frame; either way it is not a tap.
      if (from.moved) { dragged = true; setTimeout(function () { dragged = false; }, 60); if (mini && mini.firstChild) sum(); }
      from = null;
    }); });
  }

  // ---- The photos travel with the request ----
  // Works only next to a live request form. A copy of each photo on the wall (1600 px at most, the server's limit) goes into a wall album,
  // and one list says which frame each is in and what part of it shows. Print-size originals are asked for later.
  var qform = document.getElementById('qform'), sentEl = document.querySelector('[data-mw-sent]');
  var API = '/api/photos', SIDE = 1600, BYTES = 880 * 1024, SLOTS = 16;
  var album = null, started = false, busy = false, again = false, failed = false, waiters = [], lastMeta = '', timer = 0;
  function onWall() { return own ? mine.slice(0, +val('set')).filter(Boolean) : []; }
  function arrived() { return onWall().filter(function (p) { return p.up; }).length; }
  function say() {
    if (!sentEl) return;
    var n = onWall().length, got = arrived();
    sentEl.hidden = !qform || !n;
    sentEl.textContent = failed ? 'Your photos did not go through. Send the request anyway, we will ask for them by text.'
      : !started ? 'Your ' + (n === 1 ? 'photo goes' : n + ' photos go') + ' with the request, framed the way you set ' + (n === 1 ? 'it' : 'them') + '.'
      : got < n ? 'Sending your photos: ' + got + ' of ' + n + '…'
      : 'Your ' + (n === 1 ? 'photo is' : n + ' photos are') + ' with us, framed the way you set ' + (n === 1 ? 'it' : 'them') + '.';
  }
  function shrink(p) {
    return new Promise(function (ok, no) {
      var im = new Image();
      im.onerror = no;
      im.onload = function () {
        var k = Math.min(1, SIDE / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement('canvas'), g;
        c.width = Math.max(1, Math.round(im.naturalWidth * k)); c.height = Math.max(1, Math.round(im.naturalHeight * k));
        g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, 0, c.width, c.height);
        (function press(q) {
          c.toBlob(function (b) {
            if (b && b.size > BYTES && q > .35) return press(q - .15);
            b && b.size <= BYTES ? ok(b) : no();
          }, 'image/jpeg', q);
        })(.82);
      };
      im.src = p.u;
    });
  }
  function call(method, path, body, headers) {
    var ac = window.AbortController ? new AbortController() : null, t = setTimeout(function () { if (ac) ac.abort(); }, 30000);
    return fetch(API + path, { method: method, body: body, headers: headers || {}, signal: ac ? ac.signal : undefined })
      .then(function (r) { return r.json(); }).then(function (o) { clearTimeout(t); return o; }, function (e) { clearTimeout(t); throw e; });
  }
  function openAlbum() {
    if (album) return Promise.resolve();
    return new Promise(function (ok, no) {
      if (!window.ddcHuman) return no();
      window.ddcHuman(function (token) {
        if (!token) return no();
        call('POST', '', JSON.stringify({ token: token, kind: 'wall' }), { 'content-type': 'application/json' }).then(function (o) {
          // A server that does not know wall albums answers with a small one: better no photos than six of ten.
          if (!o.ok || !(o.max >= SLOTS)) return no();
          album = { id: o.id, key: o.key, slots: {} }; ok();
        }, no);
      });
    });
  }
  function meta() {
    var ks = keys(), items = [];
    mine.slice(0, +val('set')).forEach(function (p, i) {
      if (!p || !p.up) return;
      var v = crop(p, ks[i]);
      items.push({ slot: p.slot, frame: i + 1, size: ks[i].toUpperCase(), x: +v.cx.toFixed(4), y: +v.cy.toFixed(4), zoom: +(p.manual ? p.z : 1).toFixed(3), wide: ks[i] !== ks[i].toUpperCase() });
    });
    return JSON.stringify({ items: items });
  }
  // One step at a time: take back what left the wall, send what is new, then the list of crops.
  function step() {
    var wall = onWall(), key = { 'x-photo-key': album.key }, gone = -1, next = null, slot = 0, m;
    Object.keys(album.slots).forEach(function (n) { if (gone < 0 && wall.indexOf(album.slots[n]) < 0) gone = +n; });
    if (gone >= 0) return call('DELETE', '/' + album.id + '/' + gone, undefined, key).then(function (o) {
      if (!o.ok) throw 0;
      album.slots[gone].up = false; delete album.slots[gone]; return step();
    });
    next = wall.filter(function (p) { return !p.up; })[0];
    if (next) {
      while (album.slots[slot]) slot += 1;
      if (slot >= SLOTS) throw 0;
      return shrink(next).then(function (blob) {
        function put() { return call('PUT', '/' + album.id + '/' + slot, blob, { 'content-type': 'image/jpeg', 'x-photo-key': album.key }); }
        // "taken": the first try did arrive and only its answer was lost.
        return put().catch(put).then(function (o) { if (!o.ok && o.error !== 'taken') throw 0; });
      }).then(function () { next.slot = slot; next.up = true; album.slots[slot] = next; say(); return step(); });
    }
    m = meta();
    if (m === lastMeta) return Promise.resolve();
    return call('PUT', '/' + album.id + '/meta', m, { 'content-type': 'application/json', 'x-photo-key': album.key }).then(function (o) {
      if (!o.ok) throw 0;
      lastMeta = m;
    });
  }
  function sync() {
    if (!started || failed) return finish();
    if (busy) { again = true; return; }
    if (!album && !onWall().length) return finish();
    busy = true; again = false; say();
    openAlbum().then(step).then(function () {
      busy = false; say();
      if (again) sync(); else finish();
    }, function () { busy = false; failed = true; say(); finish(); });
  }
  function finish() { waiters.splice(0).forEach(function (f) { f(); }); }
  // Called after every change on the wall; once the visitor is in the form, the album follows the wall.
  function touch() {
    say();
    if (!started) return;
    clearTimeout(timer); timer = setTimeout(sync, 600);
  }
  if (qform && qform.dataset.api) {
    qform.addEventListener('focusin', function () { if (!started) { started = true; sync(); } });
    window.ddcPhotos = {
      ref: function () { return album && arrived() ? { id: album.id, key: album.key } : undefined; },
      url: function () { return album && arrived() ? location.origin + API + '/' + album.id : ''; },
      settled: function (ms, cb) {
        var done = false;
        function once() { if (!done) { done = true; cb(); } }
        clearTimeout(timer); started = true; waiters.push(once); setTimeout(once, ms); sync();
      },
      // The request has gone with its album: a second request from the same page starts a new one.
      sent: function () {
        if (album) Object.keys(album.slots).forEach(function (n) { album.slots[n].up = false; });
        album = null; lastMeta = ''; started = false; failed = false; say();
      }
    };
  }

  hang(); sum();
  // The request form restores an earlier draft of its text on "pageshow"; what is chosen on the wall is newer.
  window.addEventListener('pageshow', function () { setTimeout(sum, 0); });
})();

/* The hanging film loads only when it is asked for. */
(function () {
  var fig = document.querySelector('[data-mw-film]');
  if (!fig) return;
  var v = fig.querySelector('video'), btn = fig.querySelector('button');
  btn.addEventListener('click', function () {
    v.src = fig.dataset.mwFilm + (matchMedia('(min-width:700px)').matches ? '-wide.mp4' : '-tall.mp4');
    v.hidden = false; btn.hidden = true; fig.classList.add('is-on');
    var p = v.play(); if (p) p.catch(function () {});
  });
})();
