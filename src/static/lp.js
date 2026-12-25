// Pages for ads: pictures drive the price builder. The builder (app.js) stays the only place that adds up a price.
(function () {
  var calc = document.querySelector('[data-calc]'), form = document.getElementById('qform');
  if (!calc) return;
  var out = calc.querySelector('[data-total]'), bars = [].slice.call(document.querySelectorAll('[data-bar]'));
  var picks = [].slice.call(document.querySelectorAll('[data-pick]'));
  var inputs = [].slice.call(calc.querySelectorAll('input[data-label]'));
  var touched = false, own = false, box = form && form.elements.details;
  var ask = document.querySelector('[data-ask]');
  if (box) box.addEventListener('input', function () { own = box.value !== ''; });

  function find(label) { return inputs.filter(function (i) { return i.dataset.label === label; })[0]; }
  function isOn(i) { return i.type === 'number' ? +i.value > 0 : i.checked; }
  function lines() {
    return inputs.filter(isOn).map(function (i) { return i.dataset.label + (i.type === 'number' ? ' x ' + i.value : ''); });
  }
  function paint() {
    picks.forEach(function (b) { b.setAttribute('aria-pressed', isOn(find(b.dataset.pick)) ? 'true' : 'false'); });
    if (!touched) return;
    var any = lines().length > 0;
    bars.forEach(function (b) { b.textContent = any ? 'Get it for ' + out.textContent : 'Get my price'; });
    // The request says what was picked, unless the visitor wrote something of their own there.
    if (box && !ask && !own && (box.value === '' || box.value.indexOf(calc.dataset.msg) === 0)) {
      box.value = any ? calc.dataset.msg + '\n' + lines().join('\n') + '\n' + calc.dataset.totalLabel + ': ' + out.textContent : '';
    }
  }
  function changed(i) { i.dispatchEvent(new Event('change', { bubbles: true })); }

  calc.addEventListener('change', function () { touched = true; paint(); });
  calc.addEventListener('input', function () { touched = true; paint(); });

  picks.forEach(function (b) {
    b.addEventListener('click', function () {
      var i = find(b.dataset.pick), on = isOn(i);
      if (i.type === 'number') i.value = on ? 0 : 1;
      else if (i.type === 'radio' && on) { i = inputs.filter(function (x) { return x.name === i.name; })[0]; i.checked = true; }
      else i.checked = !on;
      changed(i);
    });
  });

  // The TV on the wall takes the size of the slider; past 65 inches the builder moves to the bigger price.
  var stage = document.querySelector('[data-size]');
  if (stage) {
    var dial = stage.querySelector('input'), label = stage.querySelector('[data-inch]'), cost = stage.querySelector('[data-inch-price]');
    var sizes = inputs.filter(function (i) { return i.name === 'size'; });
    var show = function (n) {
      n = Math.round(n * 10) / 10;
      stage.style.setProperty('--inch', n);
      label.textContent = Math.round(n) + '″';
      cost.textContent = Math.round(n) > 65 ? dial.dataset.big : dial.dataset.base;
    };
    var moved = false;
    dial.addEventListener('input', function () {
      moved = true;
      show(+dial.value);
      var want = sizes[+dial.value > 65 ? 1 : 0];
      if (!want.checked) { want.checked = true; changed(want); }
    });
    calc.addEventListener('change', function (e) {
      if (e.target.name !== 'size' || !e.isTrusted) return;
      dial.value = e.target === sizes[1] ? 75 : 65; show(+dial.value);
    });
    // One look at what the slider does, for eyes that allow motion.
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      var t0 = 0, step = function (t) {
        if (moved) return;
        t0 = t0 || t;
        var k = Math.min(1, (t - t0) / 1600), n = 65 + 20 * Math.sin(Math.PI * k);
        dial.value = n; show(k < 1 ? n : 65);
        if (k < 1) requestAnimationFrame(step); else dial.value = 65;
      };
      setTimeout(function () { requestAnimationFrame(step); }, 900);
    }
  }
  if (ask) steps(ask);
  paint();

  // One question at a time: an answer draws on the wall, moves the price and brings the next question.
  function steps(ask) {
    function q(s) { return ask.querySelector(s); }
    function all(s) { return [].slice.call(ask.querySelectorAll(s)); }
    var list = all('[data-step]'), dots = all('.ask-nav li'), wall = q('[data-wall]'), price = q('[data-price]');
    var back = q('[data-back]'), skip = q('[data-skip]'), note = q('[data-note]'), more = q('[data-more-city]'), other = q('[data-other]');
    var dial = document.getElementById('lp-inch'), hero = document.querySelector('[data-size]');
    var SIZES = [43, 50, 55, 65, 75, 85], now = 0, inch = 65, wait = 0, told = {};

    function tell(ev) { if (!told[ev]) { told[ev] = 1; document.dispatchEvent(new CustomEvent('ddc:track', { detail: { ev: ev } })); } }
    function on(label) { var i = find(label); return !!i && i.checked; }
    function answered(id) { return list.some(function (s) { return s.dataset.id === id && s.classList.contains('done'); }); }

    function draw() {
      var c = {
        'w-regular': on('Drywall on wood studs'), 'w-concrete': on('Concrete, block or metal studs'), 'w-arm': on('Full-motion arm'),
        'w-loose': now === 2 || on('Cord cover on the wall'), 'w-cover': on('Cord cover on the wall'), 'w-sound': on('Mount a soundbar'),
        'w-old': on('Take down the old TV'), 'w-second': on('Second TV in the same visit')
      };
      Object.keys(c).forEach(function (k) { wall.classList.toggle(k, c[k]); });
      wall.style.setProperty('--inch', inch);
      q('[data-ask-inch]').textContent = inch + '″ TV';
      if (price.textContent !== out.textContent) {
        price.textContent = out.textContent;
        price.classList.remove('up'); void price.offsetWidth; price.classList.add('up');
      }
      var got = inputs.filter(function (i) { return i.checked; });
      q('[data-sum]').textContent = [inch + '″ TV'].concat(got.filter(function (i) { return i.name !== 'size'; }).map(function (i) { return i.dataset.label; }), out.textContent).join(' · ');
      box.value = calc.dataset.msg + '\nTV: ' + inch + ' in\n' + got.map(function (i) { return i.dataset.label; }).join('\n') + '\n' + calc.dataset.totalLabel + ': ' + out.textContent
        + (note.value.trim() ? '\nNote: ' + note.value.trim() : '');
      // What the page after the request needs: the picks with their price codes, the sum and the picture.
      form.dataset.order = JSON.stringify({
        service: 'tv-mounting', page: location.pathname, inch: inch, total: out.textContent, image: wall.querySelector('.lp-room').getAttribute('src'),
        items: got.map(function (i) { return { code: i.dataset.code || '', label: i.dataset.label, price: i.hasAttribute('data-second') ? null : +i.dataset.p }; })
      });
      var many = q('[data-id=extras] [data-next]'), any = q('[data-id=extras]').querySelector(':checked');
      many.textContent = any ? many.dataset.some : many.dataset.none;
      all('[data-set]').forEach(function (b) { b.setAttribute('aria-pressed', form.elements[b.dataset.set].value === b.dataset.value ? 'true' : 'false'); });
    }

    function go(n) {
      clearTimeout(wait); wait = 0;
      now = Math.max(0, Math.min(list.length - 1, n));
      list.forEach(function (s, i) { s.classList.toggle('on', i === now); });
      dots.forEach(function (d, i) { d.className = i === now ? 'now' : i < now ? 'past' : ''; });
      back.hidden = now === 0; skip.hidden = now > 2;
      draw();
      var head = list[now].querySelector('legend,h3'), r = head.getBoundingClientRect();
      if (r.top < 0 || r.top > innerHeight * .75) ask.querySelector('.ask-in').scrollIntoView({ block: 'start', behavior: 'smooth' });
      head.focus({ preventScroll: true });
    }
    function next(ms) {
      list[now].classList.add('done'); tell('lp_' + list[now].dataset.id);
      draw(); clearTimeout(wait);
      var to = now + 1;
      wait = setTimeout(function () { go(to); }, ms || 0);
    }

    // A tap answers and moves on; arrow keys only choose, and Next is there for the keyboard.
    var finger = false, chip = false;
    ask.addEventListener('pointerdown', function () { finger = true; });
    ask.addEventListener('keydown', function () { finger = false; });
    list.forEach(function (s) {
      s.addEventListener('click', function (e) {
        var i = e.target;
        if (i.matches && i.matches('input[data-label]')) {
          s.classList.add('done');
          if (i.type === 'radio' && finger) next(600); else draw();
        }
      });
    });
    all('[data-next]').forEach(function (b) { b.addEventListener('click', function () { next(); }); });
    back.addEventListener('click', function () { go(now - 1); });
    skip.addEventListener('click', function () { tell('lp_skip'); go(3); });
    q('[data-goto]').addEventListener('click', function () { go(0); });
    all('[data-set]').forEach(function (b) {
      b.addEventListener('click', function () {
        var sel = form.elements[b.dataset.set];
        sel.value = b.dataset.value; chip = true; changed(sel); chip = false; next(350);
      });
    });
    other.addEventListener('click', function () { more.classList.add('on'); other.setAttribute('aria-expanded', 'true'); form.elements.city.focus(); });
    form.elements.city.addEventListener('change', function () { if (!chip && now === 3) next(350); });
    note.addEventListener('input', draw);
    calc.addEventListener('change', draw);
    calc.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);

    // The size: the slider of the first screen and these two buttons are one thing.
    dial.addEventListener('input', function () { inch = Math.round(+dial.value); draw(); });
    all('[data-inch-step]').forEach(function (b) {
      b.addEventListener('click', function () {
        var up = +b.dataset.inchStep > 0, to = SIZES.filter(function (n) { return up ? n > inch : n < inch; });
        if (!to.length) return;
        dial.value = up ? to[0] : to[to.length - 1];
        dial.dispatchEvent(new Event('input', { bubbles: true }));
      });
    });

    // The human check of the form is drawn when its own step is on the screen, not in a hidden box.
    list.forEach(function (s) { if (s.dataset.id === 'city' || s.dataset.id === 'when') s.addEventListener('focusin', function (e) { e.stopPropagation(); }); });
    // A request with a missing answer goes back to that question.
    form.addEventListener('invalid', function (e) {
      var at = list.indexOf(e.target.closest('[data-step]'));
      if (at > -1 && at !== now && !wait) { e.preventDefault(); go(at); }
    }, true);
    document.addEventListener('ddc:track', function (e) { if (e.detail && e.detail.name === 'lead') ask.classList.add('is-sent'); });
    window.addEventListener('pageshow', draw);
    list[0].classList.add('on'); dots[0].className = 'now';
    draw();
  }
})();

// A 3D picture inside the feed. Its frames follow the place of the picture on the screen and catch up with a slight lag;
// the page is never held. One frame is decoded at a time, so an old phone skips frames instead of piling them up.
(function () {
  var pic = document.querySelector('[data-win]');
  if (!pic || !window.createImageBitmap || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var sizes = pic.dataset.sizes.split(' ').map(Number), last = sizes.length - 1, at = [], sum = 0;
  sizes.forEach(function (n) { at.push(sum); sum += n; });
  var pack = null, asked = false, near = false, cur = 0, shown = -1, busy = false, raf = 0, ctx = null, seen = {};
  function tell(ev) { if (!seen[ev]) { seen[ev] = 1; document.dispatchEvent(new CustomEvent('ddc:track', { detail: { ev: ev } })); } }

  function goal() {   // 0 when the picture comes in from below, 1 when its top is near the top of the screen
    var r = pic.getBoundingClientRect(), h = innerHeight, from = h * .8, to = Math.min(h * .14, h - r.height - 40);
    return Math.max(0, Math.min(1, (from - r.top) / (from - to))) * last;
  }
  function show(i) {
    busy = true;
    createImageBitmap(pack.slice(at[i], at[i] + sizes[i], 'image/webp')).then(function (b) {
      if (!ctx) {
        var c = document.createElement('canvas');
        c.width = b.width; c.height = b.height; ctx = c.getContext('2d'); ctx.drawImage(b, 0, 0); pic.appendChild(c);
      } else ctx.drawImage(b, 0, 0);
      b.close(); shown = i; busy = false; wake();
    }, function () { pack = null; });
  }
  function tick() {
    raf = 0;
    if (!pack || !near) return;
    var g = goal();
    cur += (g - cur) * .14;
    if (Math.abs(g - cur) < .3) cur = g;
    var i = Math.round(cur);
    if (i !== shown && !busy) show(i);
    if (i > last * .3) tell('lp_window');
    if (i === last) tell('lp_window_end');
    if (cur !== g) wake();
  }
  function wake() { if (!raf && near && pack) raf = requestAnimationFrame(tick); }
  new IntersectionObserver(function (e) {
    near = e[e.length - 1].isIntersecting;
    if (near && !asked) {
      asked = true;
      fetch(pic.dataset.win).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { if (b.size === sum) { pack = b; cur = goal() * .6; wake(); } }).catch(function () {});
    }
    wake();
  }, { rootMargin: '60% 0px 60% 0px' }).observe(pic);
  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', wake);
})();
