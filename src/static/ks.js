/* Pull-out shelves: tap a cabinet, it opens, choose how many shelves. Nothing is sent from this file. */
(function () {
  var lab = document.querySelector('[data-ks]');
  if (!lab) return;
  var cfg = JSON.parse(lab.dataset.ks), P = cfg.price, CAB = cfg.cab;
  function q(s) { return lab.querySelector(s); }
  function all(s) { return [].slice.call(document.querySelectorAll(s)); }
  var run = q('[data-ks-run]'), room = run.parentNode, list = q('[data-ks-list]'), mini = document.querySelector('[data-ks-mini]');
  var details = document.querySelector('#quote textarea[name=details]'), note = document.querySelector('[data-ks-note]'), chips = document.querySelector('[data-ks-chips]');
  var today = false, added = 0;

  // One entry per cabinet in the picture: k = kind, n = shelves chosen, el = its slice of the picture, row = its line in the list.
  var cabs = [].map.call(run.querySelectorAll('button'), function (el) { return make(el, el.dataset.k, +el.dataset.n); });

  function make(el, k, n, extra) {
    var c = { el: el, k: k, n: n, extra: extra, pin: document.createElement('i') };
    c.pin.className = 'ks-pin'; c.pin.setAttribute('aria-hidden', 'true'); el.appendChild(c.pin);
    el.addEventListener('click', function () { set(c, c.n ? 0 : CAB[k].open); });
    return c;
  }
  function src(c) { return '/ks/' + c.k + (c.n && today ? 'b' : c.n) + '.webp'; }
  function plural(n) { return n + (n === 1 ? ' shelf' : ' shelves'); }

  // The new slice is laid over the old one only when it has loaded, so the picture never blinks.
  function draw(c) {
    var want = src(c);
    if (c.want === want) return;
    c.want = want;
    var im = new Image();
    im.alt = '';
    im.onload = function () {
      if (c.want !== want) return;
      c.el.insertBefore(im, c.pin);
      setTimeout(function () { while (c.el.firstChild !== im && im.parentNode) c.el.removeChild(c.el.firstChild); }, 360);
    };
    im.src = want;
  }
  function set(c, n) {
    c.n = Math.max(0, Math.min(CAB[c.k].most, n));
    if (today && c.n) show(false);
    update();
  }
  function show(old) {
    today = old;
    all('[data-show]').forEach(function (b) { b.setAttribute('aria-pressed', (b.dataset.show === 'today') === old); });
  }

  function button(text, label, act) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = text; b.setAttribute('aria-label', label); b.addEventListener('click', act);
    return b;
  }
  function row(c) {
    var li = document.createElement('li'), p = document.createElement('p'), name = CAB[c.k].name;
    p.appendChild(document.createElement('b')).textContent = name;
    p.appendChild(document.createElement('small')).textContent = CAB[c.k].note;
    if (c.extra) {
      var rm = button('Remove', 'Remove this ' + name.toLowerCase() + ' cabinet', function () {
        run.removeChild(c.el); list.removeChild(li); cabs.splice(cabs.indexOf(c), 1); added--; update();
        q('[data-add=' + c.k + ']').focus();
      });
      rm.className = 'ks-rm'; p.appendChild(rm);
    }
    c.less = button('\u2212', 'One shelf less, ' + name, function () { set(c, c.n - 1); });
    c.more = button('+', 'One shelf more, ' + name, function () { set(c, c.n + 1); });
    c.out = document.createElement('output');
    li.appendChild(p); li.appendChild(c.less); li.appendChild(c.out); li.appendChild(c.more);
    c.row = li;
    return li;
  }

  function update() {
    var n = 0, lines = [];
    cabs.forEach(function (c) {
      n += c.n;
      draw(c);
      c.pin.textContent = c.n || '+'; c.pin.classList.toggle('is-plus', !c.n);
      c.el.setAttribute('aria-label', CAB[c.k].name + ' cabinet, ' + (c.n ? plural(c.n) + '. Tap to close' : 'closed. Tap to add pull-out shelves'));
      c.el.setAttribute('aria-pressed', !!c.n);
      c.out.textContent = c.n; c.row.classList.toggle('is-on', !!c.n);
      c.less.disabled = !c.n; c.more.disabled = c.n >= CAB[c.k].most;
      if (c.n) lines.push(CAB[c.k].name + ': ' + plural(c.n));
    });
    var cost = P.base + P.shelf * Math.max(P.min, n), usd = '$' + cost.toLocaleString('en-US'), many = n > P.max;
    var text = !n ? '$0' : many ? 'We measure first' : usd;
    var per = !n ? 'Tap a cabinet to start.' : many ? plural(n) + ': we give you one price after we measure.'
      : n < P.min ? 'The smallest job is ' + plural(P.min) + ', so one more costs you nothing.'
      : plural(n) + ', $' + Math.round(cost / n) + ' each.';
    all('[data-ks-total]').forEach(function (o) { o.textContent = text; });
    q('[data-ks-per]').textContent = per;
    all('[data-ks-bar]').forEach(function (o) { o.textContent = 'I want these shelves' + (n && !many ? ', ' + usd : ''); });
    all('[data-add]').forEach(function (b) { b.disabled = added >= cfg.extra; });
    q('[data-ks-full]').hidden = added < cfg.extra;
    if (chips) {
      chips.textContent = '';
      (lines.length ? lines : ['No shelves yet']).forEach(function (t) { chips.appendChild(document.createElement('li')).textContent = t; });
    }
    if (mini) {
      var w = [].reduce.call(run.children, function (s, e) { return s + +e.style.getPropertyValue('--w'); }, 0), copy = document.createElement('div');
      copy.className = 'ks-run'; copy.style.setProperty('--all', w);
      [].forEach.call(run.children, function (e) {
        var d = document.createElement('div'), c = cabs.filter(function (x) { return x.el === e; })[0], im = new Image();
        d.className = 'ks-c'; d.style.setProperty('--w', e.style.getPropertyValue('--w'));
        im.alt = ''; im.src = c ? '/ks/' + c.k + c.n + '.webp' : '/ks/r0.webp';
        d.appendChild(im); copy.appendChild(d);
      });
      mini.textContent = ''; mini.appendChild(copy);
    }
    var own = note ? note.value.trim() : '';
    if (details) details.value = 'Pull-out shelves\n' + (lines.join('\n') || 'No cabinets picked') + '\nTotal: ' + (!n ? 'nothing picked' : many ? plural(n) + ', price after measuring' : plural(n) + ', ' + usd + ' before sales tax') + (own ? '\n' + own : '');
  }

  cabs.forEach(function (c) { c.want = src(c); list.appendChild(row(c)); });
  all('[data-show]').forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.show === 'today'); update(); }); });
  all('[data-add]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (added >= cfg.extra) return;
      var k = b.dataset.add, el = document.createElement('button'), c;
      el.type = 'button'; el.className = 'ks-c'; el.style.setProperty('--w', CAB[k].w);
      // Pantries stand at the end of the kitchen, everything else goes before the first pantry.
      var before = k === 'p' ? null : cabs.filter(function (x) { return x.k === 'p'; })[0];
      run.insertBefore(el, before ? before.el : null);
      c = make(el, k, CAB[k].open, true);
      if (before) { cabs.splice(cabs.indexOf(before), 0, c); list.insertBefore(row(c), before.row); } else { cabs.push(c); list.appendChild(row(c)); }
      added++; show(false); update();
      room.scrollTo({ left: el.offsetLeft - (room.clientWidth - el.offsetWidth) / 2, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
    });
  });
  if (note) note.addEventListener('input', update);
  update();
  // The other states of the first cabinets are fetched once the page is quiet, so a tap answers at once.
  addEventListener('load', function () {
    setTimeout(function () {
      Object.keys(CAB).forEach(function (k) { ['0', 'b', CAB[k].open].forEach(function (s) { new Image().src = '/ks/' + k + s + '.webp'; }); });
    }, 800);
  });
})();
