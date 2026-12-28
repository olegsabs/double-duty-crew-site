/* The photo wall: the visitor's picture on the wall of a sample room, or on a photo of their own wall.
   Both pictures are shown from the phone's memory. Nothing is sent from this file. */
(function () {
  var lab = document.querySelector('[data-fw-lab]');
  if (!lab) return;
  var cfg = JSON.parse(lab.dataset.fwLab), P = cfg.price;
  function q(s) { return lab.querySelector(s); }
  function all(s) { return [].slice.call(document.querySelectorAll(s)); }
  var room = q('[data-fw-room]'), photo = q('.fw-photo'), print = q('.fw-print'), layer = q('.fw-layer'), clean = q('.fw-clean'), back = q('.fw-back');
  var corners = q('.fw-corners'), tools = q('[data-fw-tools]'), tip = q('[data-fw-tip]'), tag = q('[data-fw-tag]');
  var sheet = q('[data-fw-sheet]'), zoom = q('[data-fw-zoom]'), quality = q('[data-fw-q]'), mini = document.querySelector('[data-fw-mini]');
  var inW = q('[data-fw=w]'), inH = q('[data-fw=h]'), undo = q('[data-tool=undo]');
  var details = document.querySelector('#quote textarea[name=details]'), notes = document.querySelector('[data-fw-notes]');
  // The sample room's wall: its height in shares of the picture. The rest is the baseboard and the floor.
  var WALL_H = 1340 / 1466;
  // The picture on the wall. w and h are the size of the file the visitor has, which is what the print is made from.
  var pic = null, view = { x: .5, y: .5, z: 1 };
  // The visitor's own wall: u = address, q = corners of the wall in shares of the picture (top left, top right, bottom right, bottom left), strokes = furniture brought forward.
  var mine = null, brush = false;

  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function val(n) { return q('input[name=mw-' + n + ']:checked').value; }
  function label(n) { return q('input[name=mw-' + n + ']:checked').parentNode.querySelector('b').textContent; }
  function feet(n) { var i = Math.round(n * 12), f = Math.floor(i / 12); return f + ' ft' + (i % 12 ? ' ' + i % 12 + ' in' : ''); }

  // What shows of the picture: a window of vw by vh around view.x, view.y, all in shares of the picture.
  function crop() {
    var a = inW.value / inH.value, ia = pic.w / pic.h, c = { vw: (ia > a ? a / ia : 1) / view.z, vh: (ia > a ? 1 : ia / a) / view.z };
    view.x = c.x = clamp(view.x, c.vw / 2, 1 - c.vw / 2);
    view.y = c.y = clamp(view.y, c.vh / 2, 1 - c.vh / 2);
    c.dpi = c.vw * pic.w / (inW.value * 12);
    return c;
  }
  function put(im, c) {
    if (im.getAttribute('src') !== pic.u) im.src = pic.u;
    im.style.cssText = 'width:' + 100 / c.vw + '%;height:' + 100 / c.vh + '%;left:' + -(c.x - c.vw / 2) / c.vw * 100 + '%;top:' + -(c.y - c.vh / 2) / c.vh * 100 + '%';
  }

  // The matrix that lays a flat rectangle w by h onto four corners (pixels), the way a camera would see it.
  function matrix(w, h, p) {
    var x0 = p[0][0], y0 = p[0][1], x1 = p[1][0], y1 = p[1][1], x2 = p[2][0], y2 = p[2][1], x3 = p[3][0], y3 = p[3][1];
    var sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2;
    var d = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / d, k = (dx1 * sy - sx * dy1) / d;
    return 'matrix3d(' + [(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1]
      .map(function (n) { return +n.toFixed(9); }).join(',') + ')';
  }
  // Four corners make a wall only if every turn goes the same way.
  function sane(c) {
    return c.every(function (a, i) {
      var b = c[(i + 1) % 4], d = c[(i + 2) % 4];
      return (b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0]) > .004;
    });
  }

  function lay() {
    var W = room.clientWidth, H = room.clientHeight, w = +inW.value, h = +inH.value, c = crop(), pw, ph;
    if (mine) {
      pw = W; ph = W * h / w;
      print.style.transform = matrix(pw, ph, mine.q.map(function (p) { return [p[0] * W, p[1] * H]; }));
    } else {
      // The sample room is covered edge to edge; what is wider or higher than the room runs out of the picture.
      var s = Math.max(W / w, H * WALL_H / h);
      pw = w * s; ph = h * s;
      print.style.transform = 'translate(' + (W - pw) / 2 + 'px,' + (H * WALL_H - ph) + 'px)';
    }
    print.style.width = pw + 'px'; print.style.height = ph + 'px';
    put(print.firstChild, c);
    sheet.style.aspectRatio = w + '/' + h;
    sheet.style.setProperty('--strip', cfg.strip / w * 100 + '%');
    put(sheet.firstChild, c);
    if (mini) {
      if (!mini.firstChild) mini.appendChild(new Image()).alt = '';
      mini.style.aspectRatio = w + '/' + h;
      put(mini.firstChild, c);
    }
    q('[data-fw-strips]').textContent = 'The lines show the strips, about ' + cfg.strip + ' ft each.';
    quality.classList.toggle('is-low', c.dpi < cfg.dpi.low);
    quality.textContent = pic.sample ? 'Add your photo and we tell you right here if it is big enough for this wall.'
      : c.dpi >= cfg.dpi.sharp ? 'Your photo is sharp enough for this wall as it is.'
      : c.dpi >= cfg.dpi.low ? 'Your photo will work. We enlarge it before printing and show you a close-up before you pay.'
      : view.z > 1.05 ? 'Too small at this zoom. Zoom out, or send a bigger photo.'
      : 'This photo is too small for this wall. If it came from a chat, look for the original in the camera it was taken with.';
    return c;
  }

  function sum() {
    var w = +inW.value, h = +inH.value, c = lay(), usd = '$' + Math.round(P.base + P.sqft * Math.max(P.min_sqft, w * h)).toLocaleString('en-US');
    var bumpy = val('surface') === 'bumpy', full = usd + (bumpy ? ' + smoothing' : ''), peel = q('input[value=peel]');
    q('[data-fw-out=w]').textContent = feet(w); q('[data-fw-out=h]').textContent = feet(h);
    inW.setAttribute('aria-valuetext', feet(w)); inH.setAttribute('aria-valuetext', feet(h));
    q('[data-fw-prep]').hidden = !bumpy;
    all('[data-fw-total]').forEach(function (o) { o.textContent = full; });
    all('[data-fw-bar]').forEach(function (o) { o.textContent = 'I want this wall, ' + full; });
    var size = feet(w) + ' wide, ' + feet(h) + ' high';
    var lines = [size, label('kind'), bumpy ? 'Bumpy wall, smoothing by photo' : label('surface') === 'Smooth' ? 'Smooth wall' : 'We check the wall from a photo', pic.sample ? 'Your photo comes later' : 'Your photo'];
    var chips = document.querySelector('[data-fw-chips]');
    if (chips) {
      chips.textContent = '';
      lines.forEach(function (t) { chips.appendChild(document.createElement('li')).textContent = t; });
    }
    if (details) details.value = 'Photo wall: ' + size + '\n' + lines[1] + '. ' + lines[2] + '\n'
      + (pic.sample ? 'No photo picked yet' : 'Photo ' + pic.w + ' x ' + pic.h + ', about ' + Math.round(c.dpi) + ' dots per inch on the wall')
      + '\nTotal: ' + usd + (bumpy ? ' plus smoothing by photo,' : '') + ' before sales tax' + (notes && notes.value.trim() ? '\n' + notes.value.trim() : '');
  }

  // ---- The picture ----
  function load(file, done) {
    var u = URL.createObjectURL(file), im = new Image();
    im.onload = function () { done(u, im); };
    im.onerror = function () { URL.revokeObjectURL(u); quality.textContent = 'This file did not open as a photo. Try another one.'; };
    im.src = u;
  }
  function sample() {
    var id = val('sample'), s = cfg.samples[id];
    if (pic && !pic.sample) URL.revokeObjectURL(pic.u);
    pic = { u: '/fw/' + id + '.webp', w: s[0], h: s[1], sample: true };
    view = { x: s[2], y: .5, z: 1 }; zoom.value = 1;
  }
  function names() {
    tag.textContent = mine ? (pic.sample ? 'Your wall, stock photo' : 'Your photo on your wall') : pic.sample ? 'Example, stock photos' : 'Your photo in a sample room';
    q('[data-fw-try]').textContent = pic.sample ? 'Start with your photo' : 'Try another photo';
  }

  // ---- The visitor's own wall ----
  // Dividing the photo by the color of its own wall turns the wall white and keeps the shadows and the furniture, so the print shows in true color on a painted wall too.
  function whiten() {
    var W = clean.width = back.width = mine.c.width, H = clean.height = back.height = mine.c.height;
    var g = clean.getContext('2d'), d, a, i, n, m = [[], [], []];
    g.drawImage(mine.c, 0, 0); d = g.getImageData(0, 0, W, H); a = d.data;
    for (i = 1; i < 24; i++) for (n = 1; n < 24; n++) {
      var s = i / 24, t = n / 24, c = mine.q;
      var x = (1 - t) * ((1 - s) * c[0][0] + s * c[1][0]) + t * ((1 - s) * c[3][0] + s * c[2][0]), y = (1 - t) * ((1 - s) * c[0][1] + s * c[1][1]) + t * ((1 - s) * c[3][1] + s * c[2][1]);
      var o = (clamp(Math.floor(y * H), 0, H - 1) * W + clamp(Math.floor(x * W), 0, W - 1)) * 4;
      m[0].push(a[o]); m[1].push(a[o + 1]); m[2].push(a[o + 2]);
    }
    m = m.map(function (l) { l.sort(function (p, r) { return p - r; }); return 240 / Math.max(24, l[Math.floor(l.length * .6)]); });
    // a is clamped to 0..255 by the browser
    for (i = 0; i < a.length; i += 4) { a[i] *= m[0]; a[i + 1] *= m[1]; a[i + 2] *= m[2]; }
    g.putImageData(d, 0, 0);
    forward();
  }
  // Furniture brought forward: the original photo shown through the brush strokes.
  function forward() {
    var g = back.getContext('2d'), W = back.width, H = back.height;
    g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H);
    undo.hidden = !brush || !mine.strokes.length;
    if (!mine.strokes.length) return;
    g.lineCap = g.lineJoin = 'round'; g.lineWidth = W * .055; g.strokeStyle = '#000'; g.shadowColor = '#000'; g.shadowBlur = W * .006;
    mine.strokes.forEach(function (s) {
      g.beginPath(); g.moveTo(s[0][0] * W, s[0][1] * H);
      s.forEach(function (p) { g.lineTo(p[0] * W, p[1] * H); });
      if (s.length < 2) g.lineTo(s[0][0] * W + .1, s[0][1] * H);
      g.stroke();
    });
    g.shadowBlur = 0; g.globalCompositeOperation = 'source-in'; g.drawImage(mine.c, 0, 0);
  }
  function place() {
    [].forEach.call(corners.children, function (b, i) { b.style.left = mine.q[i][0] * 100 + '%'; b.style.top = mine.q[i][1] * 100 + '%'; });
    clean.style.clipPath = 'polygon(' + mine.q.map(function (p) { return p[0] * 100 + '% ' + p[1] * 100 + '%'; }).join(',') + ')';
  }
  function tool(name) {
    brush = name === 'brush';
    room.classList.toggle('is-brush', brush);
    all('[data-tool=corners],[data-tool=brush]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.tool === name); });
    tip.textContent = brush ? 'Rub over the sofa, the lamp or the door, and they come in front of the picture.' : 'Drag the four white dots to the corners of your wall.';
    undo.hidden = !brush || !mine || !mine.strokes.length;
  }
  function myWall(u, im) {
    var k = Math.min(1, 1400 / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement('canvas');
    c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
    c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
    URL.revokeObjectURL(u);
    mine = { c: c, q: [[.1, .1], [.9, .1], [.9, .72], [.1, .72]], strokes: [] };
    photo.removeAttribute('srcset'); photo.removeAttribute('sizes'); photo.src = c.toDataURL('image/jpeg', .9);
    room.style.aspectRatio = c.width + '/' + c.height;
    // A tall photo must not push the corners off the screen.
    room.style.maxWidth = 'calc(72vh * ' + (c.width / c.height).toFixed(4) + ')';
    room.classList.add('is-mine'); corners.hidden = tools.hidden = false;
    tool('corners'); place(); whiten(); names(); sum();
    room.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
  var first = { src: photo.getAttribute('src'), srcset: photo.getAttribute('srcset'), sizes: photo.getAttribute('sizes') };
  function sampleRoom() {
    mine = null; tool('corners');
    room.classList.remove('is-mine'); corners.hidden = tools.hidden = true;
    room.style.aspectRatio = room.style.maxWidth = '';
    photo.src = first.src; photo.setAttribute('sizes', first.sizes); photo.setAttribute('srcset', first.srcset);
    clean.width = back.width = 1;
    names(); sum();
  }
  function at(e) { var r = room.getBoundingClientRect(); return [clamp((e.clientX - r.left) / r.width, 0, 1), clamp((e.clientY - r.top) / r.height, 0, 1)]; }
  function move(i, p) {
    var next = mine.q.slice(); next[i] = p;
    if (!sane(next)) return;
    mine.q = next; place(); lay();
  }
  var held = null;
  corners.addEventListener('pointerdown', function (e) {
    var b = e.target.closest('button');
    if (!b || !mine) return;
    var p = at(e), c = mine.q[+b.dataset.c];
    held = { i: +b.dataset.c, id: e.pointerId, dx: c[0] - p[0], dy: c[1] - p[1] };
    b.setPointerCapture(e.pointerId);
  });
  corners.addEventListener('pointermove', function (e) {
    if (!held || held.id !== e.pointerId) return;
    var p = at(e);
    move(held.i, [clamp(p[0] + held.dx, 0, 1), clamp(p[1] + held.dy, 0, 1)]);
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { corners.addEventListener(n, function () { if (held) { held = null; whiten(); } }); });
  var STEP = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
  corners.addEventListener('keydown', function (e) {
    var s = STEP[e.key], i = +e.target.dataset.c;
    if (!s || !mine) return;
    e.preventDefault();
    move(i, [clamp(mine.q[i][0] + s[0] * .01, 0, 1), clamp(mine.q[i][1] + s[1] * .01, 0, 1)]); whiten();
  });
  var stroke = null, due = false;
  room.addEventListener('pointerdown', function (e) {
    if (!brush || !mine) return;
    e.preventDefault(); room.setPointerCapture(e.pointerId);
    stroke = [at(e)]; mine.strokes.push(stroke); forward();
  });
  room.addEventListener('pointermove', function (e) {
    if (!stroke) return;
    stroke.push(at(e));
    if (!due) { due = true; requestAnimationFrame(function () { due = false; if (mine) forward(); }); }
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { room.addEventListener(n, function () { stroke = null; }); });
  tools.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.tool === 'sample') sampleRoom();
    else if (b.dataset.tool === 'undo') { mine.strokes.pop(); forward(); }
    else tool(b.dataset.tool);
  });

  // ---- Choosing what part of the picture shows ----
  var grab = null;
  sheet.addEventListener('pointerdown', function (e) { grab = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, c: crop() }; sheet.setPointerCapture(e.pointerId); });
  sheet.addEventListener('pointermove', function (e) {
    if (!grab) return;
    view.x = grab.vx - (e.clientX - grab.x) / sheet.clientWidth * grab.c.vw;
    view.y = grab.vy - (e.clientY - grab.y) / sheet.clientHeight * grab.c.vh;
    lay();
  });
  ['pointerup', 'pointercancel'].forEach(function (n) { sheet.addEventListener(n, function () { if (grab) { grab = null; sum(); } }); });
  sheet.addEventListener('keydown', function (e) {
    var s = STEP[e.key];
    if (!s) return;
    e.preventDefault(); view.x += s[0] * .02; view.y += s[1] * .02; sum();
  });

  lab.addEventListener('input', function (e) {
    if (e.target === zoom) { view.z = +zoom.value; sum(); }
    if (e.target === inW || e.target === inH) sum();
  });
  lab.addEventListener('change', function (e) {
    var t = e.target, f = t.type === 'file' && t.files[0];
    if (t.type === 'file') t.value = '';
    if (f && t.hasAttribute('data-fw-wall')) return load(f, myWall);
    if (f) return load(f, function (u, im) {
      if (!pic.sample) URL.revokeObjectURL(pic.u);
      pic = { u: u, w: im.naturalWidth, h: im.naturalHeight };
      view = { x: .5, y: .5, z: 1 }; zoom.value = 1;
      q('[data-fw-samples]').hidden = true;
      names(); sum();
      room.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    });
    if (t.name === 'mw-sample') { sample(); names(); }
    // Peel and stick holds on smooth walls only.
    if (t.name === 'mw-surface' && t.value === 'bumpy') q('input[value=paste]').checked = true;
    sum();
  });
  if (notes) notes.addEventListener('input', sum);
  window.addEventListener('resize', lay);

  sample(); names(); sum();
  // The request form restores an earlier draft of its text on "pageshow"; what is chosen on the wall is newer.
  window.addEventListener('pageshow', function () { setTimeout(sum, 0); });
})();
