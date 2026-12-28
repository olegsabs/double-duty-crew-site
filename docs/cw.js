/* Condo watch: trouble on the floor plan, and the plan with its price. Nothing is sent from this file. */
(function () {
  var root = document.querySelector('[data-cw]');
  if (!root) return;
  var cfg = JSON.parse(root.dataset.cw), P = cfg.p;
  function all(s) { return [].slice.call(document.querySelectorAll(s)); }
  function one(s) { return document.querySelector(s); }
  function usd(n) { return '$' + n.toLocaleString('en-US'); }
  function picked(kind) { return one('input[name=cw-' + kind + ']:checked').value; }
  function add(parent, tag, text) { return parent.appendChild(document.createElement(tag)).appendChild(document.createTextNode(text)).parentNode; }
  var details = one('#quote textarea[name=details]'), note = one('[data-cw-note]'), from = one('[data-cw-from]'), to = one('[data-cw-to]');

  function trouble(id) {
    var line = one('[data-cw-line]'), t = cfg.trouble.filter(function (x) { return x.id === id; })[0];
    all('[data-cw-t]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.cwT === id); });
    all('[data-cw-w]').forEach(function (w) { w.classList.toggle('is-on', w.dataset.cwW === id); });
    all('[data-cw-d]').forEach(function (d) { d.classList.toggle('is-hot', d.dataset.cwD === id); });
    line.textContent = '';
    t.steps.forEach(function (s) { var li = document.createElement('li'); add(li, 'b', s[0]); add(li, 'span', s[1]); line.appendChild(li); });
  }

  function update() {
    var size = picked('size'), plan = cfg.plans.filter(function (x) { return x[0] === picked('plan'); })[0], near = +picked('near');
    var a = +from.value, months = (to.value - a + 12) % 12 || 12, once = P.kit, x = {};
    all('[data-cw-x]').forEach(function (i) { x[i.dataset.cwX] = i.checked; });
    var month = P[plan[0]] + (size === '3' ? P.room : 0) + (x.plants ? P.plants : 0) - P.neighbor * near;
    var rows = [], chips = [cfg.sizes.filter(function (s) { return s[0] === size; })[0][1], plan[1], 'Away ' + cfg.months[a] + ' to ' + cfg.months[to.value]];
    if (near) rows.push(['Neighbors, already taken off', '\u2212' + usd(P.neighbor * near) + ' a month']);
    rows.push(['Sensors and setup, one time', usd(P.kit)]);
    cfg.extras.forEach(function (e) {
      if (!x[e[0]]) return;
      chips.push(e[1]);
      if (!e[2]) { once += P[e[0]]; rows.push([e[1], usd(P[e[0]])]); }
    });
    if (near) chips.push(near + (near === 3 ? ' or more' : '') + (near === 1 ? ' neighbor' : ' neighbors'));
    rows.push(['Visits, about', String(Math.round(months * plan[2]))]);
    rows.push(['Whole season, ' + months + (months === 1 ? ' month' : ' months'), usd(month * months + once)]);
    all('[data-cw-total]').forEach(function (o) { o.textContent = usd(month); });
    var bill = one('[data-cw-bill]'), list = one('[data-cw-chips]');
    bill.textContent = '';
    rows.forEach(function (r) { var d = document.createElement('div'); add(d, 'dt', r[0]); add(d, 'dd', r[1]); bill.appendChild(d); });
    [].forEach.call(one('[data-cw-cal]').children, function (li, i) { li.classList.toggle('is-away', (i - a + 12) % 12 < months); });
    one('[data-cw-bar]').textContent = 'I want this plan, ' + usd(month);
    if (list) { list.textContent = ''; chips.forEach(function (c) { add(list, 'li', c); }); }
    one('[data-cw-once]').textContent = usd(once) + (once === P.kit ? ' once for the sensors and setup' : ' in one-time costs');
    var own = note ? note.value.trim() : '';
    if (details) details.value = 'Condo watch\n' + chips.join('\n') + '\n' + usd(month) + ' a month, ' + usd(once) + ' one time' + (own ? '\n' + own : '');
  }

  all('[data-cw-t]').forEach(function (b) { b.addEventListener('click', function () { trouble(b.dataset.cwT); }); });
  all('.cw-build input, .cw-build select').forEach(function (i) { i.addEventListener('change', update); });
  if (note) note.addEventListener('input', update);
  trouble(cfg.trouble[0].id);
  update();
})();
