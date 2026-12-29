// The 3D puzzles: one script for all four games. The words, the answers and the switches come from data-pz (src/puzzles.py).
(function () {
  var root = document.querySelector('[data-pz]');
  if (!root) return;
  var D = JSON.parse(root.dataset.pz), S = D.say, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Miami-Dade, Broward and Palm Beach: the same rule as in worker/src/news.js.
  var HOME = /^33[0-4]\d\d$/, NOT_HOME = /^33(001|036|037|04[0-5]|05[0-2]|070|455|475)$/;
  function $(q) { return root.querySelector(q); }
  function all(q) { return [].slice.call(root.querySelectorAll(q)); }
  function put(text, o) { return text.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function track(name) { try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { name: name } })); } catch (e) {} }
  function keep(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) {} return null; }
  function show(n, block) { n.scrollIntoView({ block: block || 'nearest', behavior: calm ? 'auto' : 'smooth' }); }
  function num(x) { return x.toLocaleString(document.documentElement.lang === 'es' ? 'en' : document.documentElement.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }); }

  var card = '';
  // head: the result in words; line: a second one; got: 1 or 0 for each part, for the counter; mine: the line of the picture.
  function finish(head, line, got, mine) {
    card = mine;
    var h = $('[data-res-h]'), p = $('[data-res-p]');
    h.textContent = head;
    if (line) { p.textContent = line; p.hidden = false; }
    $('[data-res]').hidden = false;
    if (keep('ddc_pz_in')) open(false); else $('[data-gate]').hidden = false;
    h.focus({ preventScroll: true });
    show($('[data-res]'));
    track('pz_done_' + D.id);
    crowd(got);
  }

  // How others did. The server answers with shares only after a hundred games; one browser is counted once.
  function crowd(got) {
    if (!D.count) return;
    var again = keep('ddc_pz_' + D.id);
    fetch(D.count, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ id: D.id, got: again ? null : got }) })
      .then(function (r) { return r.json(); }).then(function (o) {
        if (!o.ok) return;
        keep('ddc_pz_' + D.id, '1');
        if (o.all == null) return;
        var c = $('[data-crowd]'); c.textContent = put(S.crowd, { n: o.all }); c.hidden = false;
      }).catch(function () {});
  }

  function open(go) {
    var w = $('[data-why]');
    if (!w.hidden) return;
    w.hidden = false;
    if (go) keep('ddc_pz_in', '1');
  }
  function home(zip) {
    if (!HOME.test(zip) || NOT_HOME.test(zip)) return;
    var f = $('[data-fl]'); f.hidden = false; show(f);
  }
  // The newsletter's own form tells what happened to it.
  document.addEventListener('ddc:track', function (e) {
    var n = (e.detail || {}).name || '';
    if (n.indexOf('news_sent_') === 0) open(true);
    if (n === 'news_zip') { var z = document.getElementById('nl-zip'); if (z) home(z.value.trim()); }
  });
  // The closed preview: the same steps, and nothing leaves the page.
  var demo = $('[data-pz-demo]');
  if (demo) demo.addEventListener('submit', function (e) {
    e.preventDefault();
    var note = demo.querySelector('.nl-note');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/.test(demo.elements.email.value.trim())) { note.textContent = S.bad; return; }
    var box = el('div', 'nl-done'), h = el('h3', '', S.demo_h), z = el('form', 'nl'), l = el('label', 'nl-l', S.zip), row = el('div', 'nl-row'), i = el('input'), go = el('button', 'btn btn-light', S.zip_go), n = el('p', 'nl-note');
    h.tabIndex = -1; z.noValidate = true; i.id = 'nl-zip'; l.htmlFor = i.id; i.setAttribute('inputmode', 'numeric'); i.maxLength = 5; n.setAttribute('role', 'alert');
    row.appendChild(i); row.appendChild(go);
    [l, row, n, el('p', '', S.zip_p)].forEach(function (x) { z.appendChild(x); });
    z.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!/^\d{5}$/.test(i.value.trim())) { n.textContent = S.zip_bad; return; }
      z.textContent = ''; z.appendChild(el('p', '', S.zip_ok)); home(i.value.trim());
    });
    [h, el('p', '', S.demo_p), z].forEach(function (x) { box.appendChild(x); });
    demo.replaceWith(box);
    open(false);
    h.focus({ preventScroll: true });
    show(box);
  });

  // The result as a picture. It never gives the answer away.
  function draw(done) {
    var c = el('canvas'), g = c.getContext('2d'), pic = new Image();
    c.width = 1080; c.height = 1350;
    function lines(text, font, size, y, color) {
      g.fillStyle = color; g.font = font.replace('$', size + 'px');
      var line = '';
      text.split(' ').forEach(function (w) {
        if (g.measureText(line + ' ' + w).width > 940 && line) { g.fillText(line, 70, y); y += size * 1.14; line = w; } else line = line ? line + ' ' + w : w;
      });
      g.fillText(line, 70, y);
      return y + size * 1.14;
    }
    pic.onload = function () {
      var head = /^(ru|uk)$/.test(document.documentElement.lang) ? '600 $ Inter,sans-serif' : '500 $ Fraunces,serif';
      g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, 1080, 1350);
      g.drawImage(pic, 0, 0, 1080, 810);
      var y = lines(S.h1, '600 $ Inter,sans-serif', 38, 890, '#465652');
      y = lines(card, head, 84, y + 56, '#14201f');
      lines(S.you, head, 84, y, '#ab412c');
      g.fillStyle = '#14201f'; g.font = '600 32px Inter,sans-serif'; g.fillText(S.name, 70, 1296);
      g.textAlign = 'right'; g.fillText('doubledutycrew.com', 1010, 1296);
      c.toBlob(done, 'image/jpeg', 0.9);
    };
    pic.src = D.pic;
  }
  $('[data-share]').addEventListener('click', function () {
    var btn = this, label = btn.textContent, link = location.origin + location.pathname;
    track('pz_share_' + D.id);
    draw(function (blob) {
      var box = $('[data-card]'), img = el('img'), a = el('a', 'btn btn-light', S.save), w = el('div', 'pz-card');
      img.src = a.href = URL.createObjectURL(blob); img.width = 1080; img.height = 1350; img.alt = card; a.download = 'double-duty-puzzle.jpg';
      w.appendChild(img); w.appendChild(a);
      box.textContent = ''; box.appendChild(w); show(w);
      if (!D.live) return; // the preview's address is not for friends
      var file = new File([blob], a.download, { type: 'image/jpeg' }), msg = { files: [file], text: card + '. ' + S.you + ' ' + link };
      if (navigator.canShare && navigator.canShare(msg)) navigator.share(msg).catch(function () {});
      else if (navigator.share) navigator.share({ text: card + '. ' + S.you, url: link }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(link).then(function () { btn.textContent = S.shared; setTimeout(function () { btn.textContent = label; }, 2000); }, function () {});
    });
  });

  var check = $('[data-check]'), started = false;
  function start() { if (!started) { started = true; track('pz_start_' + D.id); } }
  function press(list, on) { list.forEach(function (b) { b.setAttribute('aria-pressed', b === on ? 'true' : 'false'); }); }

  var games = {
    tv: function () {
      var img = $('.pz-turn img'), box = $('[data-turn]'), range = $('.pz-range input'), tabs = all('[data-w]'), opts = all('[data-o]');
      var at = 0, pos = [0, 0, 0], picks = [], state = 'ask', cache = {}, touched = false;
      function src(w, s, i) { return '/puzzles/' + D.walls[w] + '-' + s + '-' + ('0' + i).slice(-2) + '.webp?v=' + D.v; }
      function load(w, s) { if (cache[w + s]) return; cache[w + s] = []; for (var i = 0; i < D.turn; i++) { var p = new Image(); p.src = src(w, s, i); cache[w + s].push(p); } }
      function turn(i) {
        i = Math.max(0, Math.min(D.turn - 1, Math.round(i)));
        pos[at] = i; range.value = i;
        var p = cache[at + state] && cache[at + state][i];
        if (!p || p.complete) img.src = src(at, state, i);
        else p.onload = function () { if (pos[at] === i) img.src = p.src; };
      }
      function marks() {
        press(opts, opts.filter(function (o) { return o.dataset.o === picks[at]; })[0]);
        if (state === 'answer') opts.forEach(function (o) {
          o.classList.toggle('is-ok', o.dataset.o === D.right[at]);
          o.classList.toggle('is-no', o.dataset.o === picks[at] && picks[at] !== D.right[at]);
        });
      }
      function go(w) { at = w; press(tabs, tabs[w]); $('[data-now]').textContent = tabs[w].textContent; load(w, state); turn(pos[w]); marks(); }
      tabs.forEach(function (t, i) { t.addEventListener('click', function () { touched = true; go(i); }); });
      range.addEventListener('input', function () { touched = true; start(); turn(+range.value); });
      opts.forEach(function (o) {
        o.addEventListener('click', function () {
          if (state === 'answer') return;
          touched = true; start(); picks[at] = o.dataset.o; marks();
          check.disabled = !(picks[0] && picks[1] && picks[2]);
          var left = [0, 1, 2].filter(function (i) { return !picks[i]; })[0];
          if (left !== undefined) setTimeout(function () { if (picks[at]) go(left); }, 450);
        });
      });
      var from = null;
      box.addEventListener('pointerdown', function (e) { touched = true; start(); from = { x: e.clientX, i: pos[at] }; box.setPointerCapture(e.pointerId); });
      box.addEventListener('pointermove', function (e) { if (from) turn(from.i + (from.x - e.clientX) / box.clientWidth * D.turn * 1.3); });
      ['pointerup', 'pointercancel'].forEach(function (n) { box.addEventListener(n, function () { from = null; }); });
      check.addEventListener('click', function () {
        state = 'answer';
        var got = picks.map(function (p, i) { return p === D.right[i] ? 1 : 0; }), n = got[0] + got[1] + got[2];
        tabs.forEach(function (t, i) { t.classList.add(got[i] ? 'is-ok' : 'is-no'); });
        opts.forEach(function (o) { o.disabled = true; });
        pos = pos.map(function () { return D.turn - 2; });
        check.hidden = true; go(0); load(1, state); load(2, state);
        finish(S.res[n], '', got, put(S.card_r, { n: n }));
      });
      load(0, 'ask');
      // A short turn by itself says that the wall can be turned.
      if (!calm) window.addEventListener('load', function () {
        var t0 = performance.now();
        (function step(t) { if (touched) return; var u = Math.max(0, Math.min(1, (t - t0 - 500) / 1500)); turn((D.turn - 4) * (1 - Math.pow(1 - u, 3))); if (u < 1) requestAnimationFrame(step); })(t0);
      });
    },

    minutes: function () {
      var r = document.getElementById('pz-h'), out = $('[data-out]');
      function say(q) { var h = Math.floor(q / 4), m = q % 4 * 15; return [h && h + ' ' + S.h, m && m + ' ' + S.m].filter(Boolean).join(' '); }
      function now() { out.textContent = say(Math.round(r.value * 4)); }
      r.addEventListener('input', function () { start(); now(); });
      now();
      check.addEventListener('click', function () {
        var off = Math.abs(Math.round(r.value * 4) - D.right * 4), ours = (D.right - 4) * 4;
        r.disabled = true; check.hidden = true;
        finish(off ? put(S.off, { d: say(off) }) : S.exact, off < ours ? S.better : off === ours ? S.same : S.worse, [off < ours ? 1 : 0], off ? put(S.card_r, { d: say(off) }) : S.exact);
      });
    },

    five: function () {
      var room = $('[data-room]'), found = {}, late = {}, n = 0, t0 = 0, tick, done = false, keys = ['tv', 'cord', 'cab', 'mir', 'rod'];
      function clock() { var s = Math.round((Date.now() - t0) / 1000); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
      function lay() {
        function any(k) { return found[k] || late[k]; }
        [['tv', 'cord'], ['mir', 'rod']].forEach(function (p) {
          var a = any(p[0]), b = any(p[1]);
          $('[data-lay=' + p[0] + ']').classList.toggle('on', Boolean(a)); $('[data-lay=' + p[1] + ']').classList.toggle('on', Boolean(b));
          $('[data-lay=' + p[0] + p[1] + ']').classList.toggle('on', Boolean(a && b));
        });
        $('[data-lay=cab]').classList.toggle('on', Boolean(any('cab')));
        $('[data-lay=right]').classList.toggle('on', keys.every(any));
        keys.forEach(function (k) { var li = $('[data-n=' + k + ']'); li.classList.toggle('on', Boolean(any(k))); li.classList.toggle('late', Boolean(late[k])); });
      }
      function begin() { if (t0) return; start(); t0 = Date.now(); tick = setInterval(function () { $('[data-time]').textContent = clock(); }, 500); }
      function end() {
        done = true; clearInterval(tick);
        var t = t0 ? clock() : '0:00', full = n === 5;
        $('[data-time]').textContent = t; $('[data-rest]').hidden = true; $('[data-say]').textContent = '';
        setTimeout(function () {
          finish(full ? put(S.all, { t: t }) : put(S.res, { n: n }), '', keys.map(function (k) { return found[k] ? 1 : 0; }), full ? put(S.card_t, { t: t }) : put(S.card_r, { n: n }));
        }, full && !calm ? 900 : 300);
      }
      room.addEventListener('click', function (e) {
        if (done) return;
        begin();
        var b = room.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 100, y = (e.clientY - b.top) / b.height * 100;
        var hit = D.spots.filter(function (s) { return x >= s[1] && y >= s[2] && x <= s[3] && y <= s[4]; })[0], k = hit && hit[0], ring = el('s', k ? 'hit' : '');
        ring.style.left = x + '%'; ring.style.top = y + '%'; room.appendChild(ring); setTimeout(function () { ring.remove(); }, 800);
        if (!k || found[k]) { $('[data-say]').textContent = S.miss; return; }
        found[k] = 1; n++;
        $('[data-say]').textContent = ''; $('[data-found]').textContent = put(S.found, { n: n });
        lay();
        if (n === 5) end();
      });
      $('[data-rest]').addEventListener('click', function () { if (done) return; keys.forEach(function (k) { if (!found[k]) late[k] = 1; }); lay(); end(); });
      window.addEventListener('load', function () { all('[data-lay]').forEach(function (i) { i.loading = 'eager'; }); });
    },

    sofa: function () {
      var opts = all('[data-o]'), rows = all('[data-row]'), pick = -1, done = false;
      function hang(i) { rows.forEach(function (r, k) { r.classList.toggle('on', k === i); }); }
      opts.forEach(function (o, i) {
        o.addEventListener('click', function () { start(); press(opts, o); if (done) return hang(i); pick = i; check.disabled = false; });
      });
      check.addEventListener('click', function () {
        done = true; check.hidden = true; hang(pick); $('[data-wall]').classList.add('done');
        opts.forEach(function (o, i) { var w = o.querySelector('em'); w.textContent = put(S.wide, { w: num(+w.dataset.wide) }); o.classList.add(i === D.right ? 'is-ok' : 'is-no'); });
        var ok = pick === D.right;
        finish(ok ? S.yes : S.no, S.tap, [ok ? 1 : 0], S.card_r[ok ? 0 : 1]);
      });
    }
  };
  games[D.id]();
})();
