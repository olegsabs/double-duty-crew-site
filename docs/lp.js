// Pages for ads: pictures drive the price builder. The builder (app.js) stays the only place that adds up a price.
(function () {
  var calc = document.querySelector('[data-calc]'), form = document.getElementById('qform');
  if (!calc) return;
  var out = calc.querySelector('[data-total]'), bar = document.querySelector('[data-bar]');
  var picks = [].slice.call(document.querySelectorAll('[data-pick]'));
  var inputs = [].slice.call(calc.querySelectorAll('input[data-label]'));
  var touched = false, own = false, box = form && form.elements.details;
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
    if (bar) bar.textContent = any ? 'Get it for ' + out.textContent : 'Get my price';
    // The request says what was picked, unless the visitor wrote something of their own there.
    if (box && !own && (box.value === '' || box.value.indexOf(calc.dataset.msg) === 0)) {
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
  paint();
})();
