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

  var byTile = null;   // the pages with tiles set it: a pin of the first screen then works through its tile
  function find(label) { return inputs.filter(function (i) { return i.dataset.label === label; })[0]; }
  function isOn(i) { return i.type === 'number' ? +i.value > 0 : i.checked; }
  function lines() {
    return inputs.filter(isOn).map(function (i) { return i.dataset.label + (i.type === 'number' ? ' x ' + i.value : ''); });
  }
  function paint() {
    picks.forEach(function (b) { b.setAttribute('aria-pressed', isOn(find(b.dataset.pick)) ? 'true' : 'false'); });
    if (!touched) return;
    var any = lines().length > 0;
    any = any && out.textContent !== '$0';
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
      if (byTile && byTile(i)) return;
      if (i.type === 'number') i.value = on ? 0 : 1;
      else if (i.type === 'radio' && on) { i = inputs.filter(function (x) { return x.name === i.name; })[0]; i.checked = true; }
      else i.checked = !on;
      changed(i);
    });
  });

  // The TV on the wall takes the size of the slider; past 55 and past 65 inches the builder moves to the next price.
  var stage = document.querySelector('[data-size]');
  if (stage) {
    var dial = stage.querySelector('input'), label = stage.querySelector('[data-inch]'), cost = stage.querySelector('[data-inch-price]');
    var sizes = inputs.filter(function (i) { return i.name === 'size'; });
    // The slider counts places in the row of sizes that stores sell, not inches.
    var row = dial.dataset.sizes.split(' ').map(Number), marks = [].slice.call(stage.querySelectorAll('.lp-sizes span')), mid = +dial.value;
    var step = function (n) { return n > 65 ? 2 : n > 55 ? 1 : 0; };
    var show = function (i) {
      var n = row[i];
      stage.style.setProperty('--inch', n);
      label.textContent = n + '″';
      dial.setAttribute('aria-valuetext', n + ' inches');
      cost.textContent = [dial.dataset.base, dial.dataset.mid, dial.dataset.big][step(n)];
      marks.forEach(function (m, k) { m.className = k === i ? 'on' : ''; });
    };
    var moved = false;
    show(mid);
    dial.addEventListener('input', function () {
      moved = true;
      show(+dial.value);
      var want = sizes[step(row[+dial.value])];
      if (!want.checked) { want.checked = true; changed(want); }
    });
    calc.addEventListener('change', function (e) {
      if (e.target.name !== 'size' || !e.isTrusted) return;
      dial.value = mid + sizes.indexOf(e.target); show(+dial.value);
    });
    // One look at what the slider does, for eyes that allow motion.
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      [mid + 1, mid + 2, mid].forEach(function (to, k) {
        setTimeout(function () { if (!moved) { dial.value = to; show(to); } }, 900 + k * 650);
      });
    }
  }
  // The strip of cards sways once when it comes into view, so it is clear that it slides. Not if it was already moved.
  var strip = document.querySelector('.lp-strip');
  if (strip && 'IntersectionObserver' in window) {
    var sway = new IntersectionObserver(function (e) {
      if (!e[0].isIntersecting) return;
      sway.disconnect();
      if (strip.scrollLeft < 4 && strip.scrollWidth > strip.clientWidth + 4) strip.classList.add('sway');
    }, { threshold: .6 });
    sway.observe(strip);
  }

  if (ask) steps(ask);
  paint();

  // One question at a time: an answer draws on the wall or drops into the bag, moves the price and brings the next question.
  function steps(ask) {
    function q(s) { return ask.querySelector(s); }
    function all(s) { return [].slice.call(ask.querySelectorAll(s)); }
    var list = all('[data-step]'), dots = all('.ask-nav li'), wall = q('[data-wall]'), price = q('[data-price]');
    var back = q('[data-back]'), skip = q('[data-skip]'), note = q('[data-note]'), more = q('[data-more-city]'), other = q('[data-other]');
    var dial = document.getElementById('lp-inch'), slug = ask.dataset.ask;
    var SIZES = dial ? dial.dataset.sizes.split(' ').map(Number) : [], now = 0, inch = 55, wait = 0, told = {};
    var cityAt = list.map(function (s) { return s.dataset.id; }).indexOf('city');
    var things = all('[data-tile]').map(thing), sets = [];
    // A pin switches its thing off, puts it on the list, or changes the size of the one that is there; never a second price next to it.
    byTile = function (i) {
      var el = i.closest('[data-tile]'), t = el && things.filter(function (x) { return x.el === el; })[0];
      if (!t) return false;
      var k = Math.max(0, t.of.indexOf(i)), n = t.count();
      t.set(n && (!t.of.length || t.size() === k) ? 0 : n || +el.dataset.free, k);
      return true;
    };

    function tell(ev) { if (!told[ev]) { told[ev] = 1; document.dispatchEvent(new CustomEvent('ddc:track', { detail: { ev: ev } })); } }
    function on(label) { var i = find(label); return !!i && i.checked; }

    // "covers" works both ways; "clears" only when the package is taken: more of the same can be added to it later.
    function covers(el, key, how) { return (el.dataset[how || 'covers'] || '').split(' ').indexOf(key) > -1; }
    // The price of some things depends on the model: with one of them on the list the sum is a "from".
    function starts() { return inputs.some(function (i) { return isOn(i) && i.hasAttribute('data-from'); }) ? 'from ' : ''; }

    // A thing of the list. Its count is kept in the inputs of the price builder and nowhere else.
    function thing(el) {
      var first = el.querySelector('[data-first]'), extra = el.querySelector('[data-extra]'), free = +el.dataset.free;
      var of = [].slice.call(el.querySelectorAll('[data-u]:not([data-extra])')), last = 0;
      var me = { el: el, key: el.dataset.tile, of: of, other: !!first && first.dataset.p === '0' };
      me.count = function () {
        if (first) return first.checked ? free + (extra ? +extra.value : 0) : 0;
        return of.reduce(function (n, i) { return n + +i.value; }, 0);
      };
      me.name = function () {
        var g = q('[data-for="' + me.key + '"]'), title = el.dataset.name || el.querySelector('b').textContent;
        return g ? title + ', ' + g.querySelectorAll('span')[me.size()].textContent.toLowerCase() : title;
      };
      me.size = function () { of.forEach(function (i, k) { if (+i.value > 0) last = k; }); return last; };
      me.set = function (n, k) {
        n = Math.max(0, Math.min(20, n));
        // A package does the work of other lines: it takes their place, and a line it already does takes the package off.
        if (n) things.forEach(function (o) {
          if (o !== me && o.count() && (covers(el, o.key) || covers(o.el, me.key) || (!me.count() && covers(el, o.key, 'clears')))) o.set(0);
        });
        if (first) { first.checked = n >= free; if (extra) extra.value = Math.max(0, n - free); changed(first); return; }
        if (k === undefined) k = me.size();
        last = k;
        of.forEach(function (i, j) { i.value = j === k ? n : 0; });
        changed(of[k]);
      };
      // The pins of the first screen switch only the first input; the count of the next ones goes with it.
      if (extra) first.addEventListener('change', function () { if (!first.checked && +extra.value) { extra.value = 0; changed(extra); } });
      el.querySelector('[data-add]').addEventListener('click', function () { me.set(me.count() ? 0 : free); });
      var less = el.querySelector('[data-less]'), plus = el.querySelector('[data-plus]');
      if (less) less.addEventListener('click', function () {
        var n = me.count() - 1;
        me.set(n < free ? 0 : n);
        if (n < free) el.querySelector('[data-add]').focus({ preventScroll: true });
      });
      if (plus) plus.addEventListener('click', function () { me.set(me.count() + 1); });
      return me;
    }

    function drawWall() {
      var c = {
        'w-regular': on('Drywall on wood studs'), 'w-concrete': on('Concrete, block or metal studs'), 'w-arm': on('Full-motion arm'),
        'w-loose': now === 2 || on('Cord cover on the wall'), 'w-cover': on('Cord cover on the wall'), 'w-sound': on('Mount a soundbar'),
        'w-old': on('Take down the old TV'), 'w-second': on('Second TV in the same visit'), 'w-stand': on('TV stand assembly')
      };
      Object.keys(c).forEach(function (k) { wall.classList.toggle(k, c[k]); });
      wall.style.setProperty('--inch', inch);
      q('[data-ask-inch]').textContent = inch + '″ TV';
      return starts() + out.textContent;
    }

    function drawBag() {
      var bag = q('[data-bag]'), say = q('[data-say]'), saving = calc.querySelector('[data-volume]');
      var pieces = 0, sum = 0, photo = false;
      things.forEach(function (t) {
        var n = t.count(), li = bag.querySelector('[data-k="' + t.key + '"]');
        t.el.classList.toggle('on', n > 0);
        t.el.querySelector('[data-add]').setAttribute('aria-pressed', n ? 'true' : 'false');
        var b = t.el.querySelector('[data-n]');
        if (b) b.textContent = n;
        if (n && !li) {
          li = document.createElement('li'); li.dataset.k = t.key;
          var img = t.el.querySelector('img');
          li.innerHTML = (img ? '<img src="' + img.getAttribute('src') + '" alt="">' : '<i>?</i>') + '<b></b>';
          bag.appendChild(li);
        } else if (!n && li) bag.removeChild(li);
        if (n) li.lastChild.textContent = n > 1 ? n : '';
        if (n && t.other) photo = true;
        if (n && t.of.length && t.of[0].dataset.piece) pieces += t.of[0].dataset.piece === 'one' ? 1 : n;
      });
      inputs.filter(isOn).forEach(function (i) { sum += i.type === 'number' ? i.value * i.dataset.u : +i.dataset.p; });
      all('[data-for]').forEach(function (g) {
        var t = things.filter(function (x) { return x.key === g.dataset.for; })[0];
        g.hidden = !t.count();
        g.querySelectorAll('input')[t.size()].checked = true;
        [].forEach.call(g.querySelectorAll('[data-of]'), function (e) { var i = t.of[+e.dataset.of]; e.textContent = (i.hasAttribute('data-from') ? 'from $' : '$') + i.dataset.u; });
      });
      say.textContent = !sum ? (photo ? say.dataset.photo : say.dataset.empty)
        : saving && !saving.hidden ? 'You save $' + saving.textContent.split('$').pop() + '. ' + (pieces < 5 ? say.dataset.five : '')
        : sum < +calc.dataset.min ? say.dataset.floor
        : pieces === 2 && say.dataset.more ? say.dataset.more
        : photo ? say.dataset.photo : '';
      return sum ? starts() + out.textContent + (photo ? ' + photo' : '') : photo ? 'Price by photo' : price.dataset.from;
    }

    function draw() {
      var shown = dial ? drawWall() : drawBag();
      if (price.textContent !== shown) {
        price.textContent = shown;
        price.classList.remove('up'); void price.offsetWidth; price.classList.add('up');
      }
      dots.forEach(function (d, i) { d.hidden = !live(i); });
      var got = inputs.filter(isOn);
      function qty(i) { return i.type === 'number' ? +i.value : 1; }
      function line(i) { return i.dataset.label + (qty(i) > 1 ? ' x ' + i.value : ''); }
      var names = got.filter(function (i) { return i.name !== 'size'; }).map(line);
      if (dial) names.unshift(inch + '″ TV');
      else names = things.filter(function (t) { return t.count(); }).map(function (t) { return t.name() + (t.count() > 1 ? ' × ' + t.count() : ''); });
      sets.forEach(function (c) { c.draw(); });
      var none = !dial && !got.length;
      q('[data-sum]').textContent = none ? 'Nothing picked yet. Tell us in the note.' : names.concat(shown).join(' · ');
      var saved = dial ? null : calc.querySelector('[data-volume]');
      box.value = none && !note.value.trim() ? '' : calc.dataset.msg + (dial ? '\nTV: ' + inch + ' in' : '') + taken() + '\n' + (none ? 'Nothing picked' : got.map(line).join('\n'))
        + (saved && !saved.hidden ? '\n' + saved.textContent : '') + (none ? '' : '\n' + calc.dataset.totalLabel + ': ' + shown)
        + (note.value.trim() ? '\nNote: ' + note.value.trim() : '');
      // What the page after the request needs: the picks with their price codes, the sum and the picture.
      var order = { service: slug, page: location.pathname, total: none ? '' : shown, image: ask.dataset.hero };
      if (dial) order.inch = inch;
      order.items = got.map(function (i) {
        var it = { code: i.dataset.code || '', label: i.dataset.label, price: i.hasAttribute('data-second') ? null : +(i.dataset.p || i.dataset.u) };
        if (qty(i) > 1) it.qty = qty(i);
        return it;
      });
      form.dataset.order = JSON.stringify(order);
      all('[data-next][data-none]').forEach(function (b) {
        var any = [].some.call(b.closest('[data-step]').querySelectorAll('input[data-label]'), isOn);
        b.textContent = any ? b.dataset.some : b.dataset.none;
      });
      all('[data-set]').forEach(function (b) { b.setAttribute('aria-pressed', form.elements[b.dataset.set].value === b.dataset.value ? 'true' : 'false'); });
      // Something without a price needs words: the note opens by itself.
      var head = q('.ask-more summary');
      if (head.dataset.otherH && list[now].dataset.id === 'phone') {
        var words = none || things.some(function (t) { return t.other && t.count(); });
        if (words && !told.note) { told.note = 1; head.parentNode.open = true; }
        head.textContent = words ? (none ? 'What do you need done?' : head.dataset.otherH) : head.dataset.noteH;
      }
    }

    // A ready set (the section above): its rows are taken off by a tap, the button puts the rest on the list below.
    // The list stays the only place where the request is counted; a set only shows the same sum for its own rows.
    function set(el) {
      var rows = [].slice.call(el.querySelectorAll('[data-item]')), go = el.querySelector('[data-take]'), total = el.querySelector('[data-set-total]');
      var save = el.querySelector('[data-save]'), pic = el.querySelector('.set-wall'), fixed = el.dataset.fixed, gave = {}, took = false;
      function has(r) { return !r.disabled && r.getAttribute('aria-pressed') !== 'false'; }
      function tile(k) { return things.filter(function (t) { return t.key === k; })[0]; }
      function wants() {
        var w = {};
        if (fixed) w[fixed] = { n: 1, k: 0 };
        rows.forEach(function (r) { if (r.dataset.for) w[r.dataset.for] = { n: has(r) ? +r.dataset.n : 0, k: +r.dataset.k }; });
        return w;
      }
      // Still on the list as it was put there?
      function whole() {
        if (!took) return false;
        return Object.keys(gave).every(function (k) { return tile(k).count() >= gave[k]; })
          && rows.every(function (r) { return !r.dataset.label || on(r.dataset.label) === has(r); });
      }
      var me = { name: el.dataset.name, whole: whole };
      me.draw = function () {
        var sum = 0, pieces = 0, built = 0, all = true, from = '';
        rows.forEach(function (r) {
          var n = r.hasAttribute('data-lump') ? 1 : +(r.dataset.n || 1), p = r.hasAttribute('data-tv') ? +calc.querySelector('[data-core]:checked').dataset.p : +r.dataset.p;
          if (r.hasAttribute('data-tv')) { r.querySelector('em').textContent = '$' + p; r.querySelector('b').textContent = inch + '″ TV on the wall'; }
          if (pic) pic.classList.toggle('no-' + r.dataset.show, !has(r));
          if (!has(r)) { all = false; return; }
          sum += p * n;
          if (r.hasAttribute('data-from')) from = 'from ';
          if (r.dataset.piece) { pieces += n; built += p * n; }
        });
        if (rows.length) {
          var off = Math.round(built * (pieces >= 5 ? 10 : pieces >= 3 ? 5 : 0) / 100), floor = +calc.dataset.min || 0;
          var low = sum > 0 && sum - off < floor, text = from + '$' + (low ? floor : sum - off);   // the visit minimum, as in the list below
          if (save) { save.hidden = !off && !low; save.textContent = low ? 'Visits start at $' + floor : pieces + ' pieces in one visit: $' + off + ' off'; }
          if (total.textContent !== text) { total.textContent = text; total.classList.remove('up'); void total.offsetWidth; total.classList.add('up'); }
          go.disabled = !sum;
        }
        var mine = whole();
        el.classList.toggle('took', mine);
        go.textContent = mine ? go.dataset.done : all ? go.dataset.all : go.dataset.some;
      };
      rows.forEach(function (r) {
        if (r.tagName === 'BUTTON') r.addEventListener('click', function () { r.setAttribute('aria-pressed', has(r) ? 'false' : 'true'); took = false; me.draw(); });
      });
      go.addEventListener('click', function () {
        if (!whole()) {
          var w = wants();
          // Two packages do the same work: the second takes the place of the first.
          if (fixed) [].forEach.call(document.querySelectorAll('[data-fixed]'), function (o) { if (o !== el && tile(o.dataset.fixed).count()) tile(o.dataset.fixed).set(0); });
          Object.keys(w).forEach(function (k) {   // two sets may share a thing: only the difference to what this set gave before is added
            var t = tile(k), n = t.count();
            t.set(Math.max(w[k].n, n + w[k].n - Math.min(n, gave[k] || 0)), w[k].n ? w[k].k : undefined);
            gave[k] = w[k].n;
          });
          rows.forEach(function (r) { var i = r.dataset.label && find(r.dataset.label); if (i) { i.closest('[data-step]').classList.add('done'); if (i.checked !== has(r)) { i.checked = has(r); changed(i); } } });
          took = true;
        }
        tell('lp_set_' + el.dataset.setId);
        go0();
      });
      if (pic) {   // the boxes are unpacked when the picture is well on the screen
        if (!('IntersectionObserver' in window)) return me;
        pic.classList.add('packed');
        new IntersectionObserver(function (e, o) { if (e[e.length - 1].isIntersecting) { o.disconnect(); setTimeout(function () { pic.classList.remove('packed'); }, 500); } }, { threshold: .7 }).observe(pic);
      }
      return me;
    }
    function go0() {
      go(0);
      ask.scrollIntoView({ block: 'start', behavior: 'smooth' });
    }
    function taken() {
      var n = sets.filter(function (c) { return c.whole(); }).map(function (c) { return c.name; });
      return n.length ? '\nSet: ' + n.join(', ') : '';
    }

    // The question about size is asked only when something on the list comes in sizes.
    function live(i) {
      var g = list[i] ? [].slice.call(list[i].querySelectorAll('[data-for]')) : [];
      return !g.length || g.some(function (x) { return !x.hidden; });
    }
    function near(i, way) { while (i > 0 && i < list.length - 1 && !live(i)) i += way; return i; }

    function go(n) {
      clearTimeout(wait); wait = 0;
      now = Math.max(0, Math.min(list.length - 1, n));
      list.forEach(function (s, i) { s.classList.toggle('on', i === now); });
      dots.forEach(function (d, i) { d.className = i === now ? 'now' : i < now ? 'past' : ''; });
      back.hidden = now === 0; skip.hidden = now >= cityAt;
      draw();
      var head = list[now].querySelector('legend,h3'), r = head.getBoundingClientRect();
      if (r.top < (dial ? 0 : 120) || r.top > innerHeight * .75) ask.querySelector('.ask-in').scrollIntoView({ block: 'start', behavior: 'smooth' });
      head.focus({ preventScroll: true });
    }
    function next(ms) {
      list[now].classList.add('done'); tell('lp_' + list[now].dataset.id);
      draw(); clearTimeout(wait);
      var to = near(now + 1, 1);
      wait = setTimeout(function () { go(to); }, ms || 0);
    }
    all('[data-for] input').forEach(function (i) {
      i.addEventListener('change', function () {
        var key = i.closest('[data-for]').dataset.for;
        things.forEach(function (t) { if (t.key === key) t.set(t.count(), +i.value); });
      });
    });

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
    back.addEventListener('click', function () { go(near(now - 1, -1)); });
    skip.addEventListener('click', function () { tell('lp_skip'); go(cityAt); });
    // The photos have arrived: they say what the job is, so only the city, the day and the number are left.
    document.addEventListener('click', function (e) {
      if (!e.target.closest('[data-photos] a[href="#quote"]')) return;
      e.preventDefault(); tell('lp_photos'); go(cityAt);
    });
    q('[data-goto]').addEventListener('click', function () { go(0); });
    all('[data-set]').forEach(function (b) {
      b.addEventListener('click', function () {
        var sel = form.elements[b.dataset.set];
        sel.value = b.dataset.value; chip = true; changed(sel); chip = false; next(350);
      });
    });
    other.addEventListener('click', function () { more.classList.add('on'); other.setAttribute('aria-expanded', 'true'); form.elements.city.focus(); });
    form.elements.city.addEventListener('change', function () { if (!chip && now === cityAt) next(350); });
    note.addEventListener('input', draw);
    calc.addEventListener('change', draw);
    calc.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);

    // The size: the slider of the first screen and these two buttons are one thing.
    if (dial) dial.addEventListener('input', function () { inch = SIZES[+dial.value]; draw(); });
    all('[data-inch-step]').forEach(function (b) {
      b.addEventListener('click', function () {
        dial.value = +dial.value + +b.dataset.inchStep;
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
    sets = [].map.call(document.querySelectorAll('[data-set-id]'), set);
    draw();
  }
})();

// 3D pictures inside the feed. The frames of each follow the place of the picture on the screen and catch up with a slight lag;
// the page is never held. One frame is decoded at a time, so an old phone skips frames instead of piling them up.
(function () {
  if (!window.createImageBitmap || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  [].forEach.call(document.querySelectorAll('[data-win]'), play);

  function play(pic) {
    var sizes = pic.dataset.sizes.split(' ').map(Number), last = sizes.length - 1, at = [], sum = 0;
    sizes.forEach(function (n) { at.push(sum); sum += n; });
    var pack = null, asked = false, near = false, cur = 0, shown = -1, busy = false, raf = 0, ctx = null, seen = {}, name = pic.dataset.name || 'lp_window';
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
      if (i > last * .3) tell(name);
      if (i === last) tell(name + '_end');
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
  }
})();
