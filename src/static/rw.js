// The room of the week: a budget, a menu, and a room that changes with every tap. Words, prices and switches come from data-rw (src/room_week.py).
(function () {
  var root = document.querySelector('[data-rw]');
  if (!root) return;
  var D = JSON.parse(root.dataset.rw), S = D.say, J = {}, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  D.jobs.forEach(function (j) { J[j.id] = j; });
  var IDS = D.jobs.map(function (j) { return j.id; });
  // Miami-Dade, Broward and Palm Beach: the same rule as in worker/src/news.js.
  var HOME = /^33[0-4]\d\d$/, NOT_HOME = /^33(001|036|037|04[0-5]|05[0-2]|070|455|475)$/;
  function $(q) { return root.querySelector(q); }
  function all(q) { return [].slice.call(root.querySelectorAll(q)); }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function track(name) { try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { name: name } })); } catch (e) {} }
  function show(n) { n.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' }); }
  function put(t, p) { return t.replace(/\{\w\}/g, p); }
  function sum(p) { return p.reduce(function (s, id) { return s + J[id].price; }, 0); }
  function from(p) { return p.some(function (id) { return D.from.indexOf(id) >= 0; }); }
  function usd(n, about) { return about ? put(S.from_, '$' + n) : '$' + n; }

  // Which pictures make the room for a set of jobs.
  function layers(p) {
    var h = function (id) { return p.indexOf(id) >= 0; };
    return { curtain: h('curtain'), tvfloor: !h('tv'), tv: h('tv'), cords: h('tv') && !h('cord'), cover: h('cord'), bar: h('bar'), box: !h('dresser'),
      dresser: h('dresser'), anchor: h('anchor'), art0: !h('art'), art: h('art'), boards: !h('shelf'), shelves: h('shelf') };
  }
  function paint(room, p, move) {
    var on = layers(p);
    [].forEach.call(room.querySelectorAll('[data-l]'), function (i) {
      var now = on[i.dataset.l], was = i.classList.contains('on');
      i.classList.toggle('on', now);
      i.classList.toggle('in', !!move && now && !was);
      if (!now || i.dataset.l !== 'dresser') i.classList.remove('rock');
    });
  }

  // A friend's room travels in the address after #, which never reaches the server. Only a room that fits the rules is shown.
  function code(p) { return IDS.reduce(function (n, id, i) { return n + (p.indexOf(id) >= 0 ? 1 << i : 0); }, 0); }
  function decode(n) {
    var p = IDS.filter(function (id, i) { return n >> i & 1; });
    return n > 0 && n < 1 << IDS.length && sum(p) <= D.budget && p.every(function (id) { return !J[id].need || p.indexOf(J[id].need) >= 0; }) ? p : null;
  }
  var m = /^#r=(\d{1,3})$/.exec(location.hash), pal = m ? decode(+m[1]) : null;

  var picks = [], over = false, begun = false, timer = 0;
  var room = $('[data-room]'), menu = $('[data-menu]'), go = $('[data-go]'), tip = $('[data-tip]'), end = $('[data-end]'), tags = $('[data-tags]'), hold = null;
  function has(id) { return picks.indexOf(id) >= 0; }

  function draw(move) {
    var left = D.budget - sum(picks), warn = has('dresser') && !has('anchor');
    paint(room, picks, move);
    $('[data-left]').textContent = '$' + left;
    $('.rw-meter i').style.transform = 'scaleX(' + left / D.budget + ')';
    go.disabled = !picks.length;
    all('[data-job]').forEach(function (b) {
      var j = J[b.dataset.job], on = has(j.id), shut = !on && j.need && !has(j.need), poor = !on && !shut && j.price > left;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (shut || poor) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
      b.querySelector('em').textContent = on ? S.on : shut ? S.need[j.need] : poor ? put(S.short, '$' + (j.price - left)) : '';
    });
    all('[data-tag]').forEach(function (t) {
      var j = J[t.dataset.tag];
      t.hidden = over || has(j.id) || !!(j.need && !has(j.need));
      t.classList.toggle('poor', j.price > left);
      t.classList.toggle('warn', j.id === 'anchor' && j.price <= left);
    });
    tip.classList.toggle('warn', warn);
    tip.textContent = warn ? S.tip.dresser : has('tv') && !has('cord') ? S.tip.tv : picks.length ? S.tip.left : S.tip.start;
  }
  function toggle(id) {
    var j = J[id];
    if (over) return;
    if (has(id)) picks = picks.filter(function (x) { return x !== id && J[x].need !== id; });
    else {
      var left = D.budget - sum(picks), no = j.need && !has(j.need) ? S.need[j.need] : j.price > left ? put(S.short, '$' + (j.price - left)) : '';
      if (no) { tip.textContent = no; tip.classList.add('warn'); return; }
      picks.push(id);
    }
    if (!begun) { begun = true; track('room_start'); }
    draw(true);
    if (id === 'dresser' && has(id)) { var r = room.querySelector('[data-l=dresser]'); setTimeout(function () { if (has(id) && !has('anchor')) { r.classList.remove('in'); r.classList.add('rock'); } }, 380); }
  }
  menu.addEventListener('click', function (e) { var b = e.target.closest('[data-job]'); if (b) toggle(b.dataset.job); });
  tags.addEventListener('click', function (e) { var b = e.target.closest('[data-tag]'); if (b) toggle(b.dataset.tag); });

  function style() {
    if (has('tv') && has('cord') && has('bar')) return 'cinema';
    if (has('curtain') + has('shelf') + has('art') > 1 && !has('tv')) return 'cozy';
    if (has('dresser') && has('anchor')) return 'safe';
    return sum(picks) < D.budget / 2 ? 'save' : 'mix';
  }
  function copyRoom(p, who) {
    var w = el('div'), r = room.cloneNode(true);
    r.removeAttribute('data-room'); r.removeAttribute('aria-label'); r.removeAttribute('role');
    paint(r, p);
    w.appendChild(r);
    w.appendChild(el('h3', '', who));
    w.appendChild(el('p', '', put(S.spent, usd(sum(p), from(p)))));
    w.appendChild(el('p', '', p.map(function (id) { return J[id].name; }).join(' · ')));
    return w;
  }
  function finish() {
    over = true;
    var st = S.style[style()], list = $('[data-list]'), total = usd(sum(picks), from(picks));
    root.classList.add('rw-over');
    $('[data-h1]').textContent = S.done_h1;
    $('[data-style]').textContent = st[0];
    $('[data-say]').textContent = st[1];
    $('[data-sum]').textContent = put(S.spent, total);
    list.textContent = '';
    picks.forEach(function (id) { var li = el('li'); li.appendChild(el('span', '', J[id].name)); li.appendChild(el('span', '', usd(J[id].price, from([id])))); list.appendChild(li); });
    $('[data-loose]').hidden = !has('dresser') || has('anchor');
    $('[data-order]').textContent = S.order + ' · ' + total;
    menu.hidden = go.hidden = true;
    end.hidden = $('[data-mail]').hidden = false;
    if (!hold) {
      hold = el('button', 'btn btn-light rw-hold', S.hold); hold.type = 'button';
      var was = function (on) { clearTimeout(timer); if (over) paint(room, on ? [] : picks); };
      hold.addEventListener('pointerdown', function (e) { try { hold.setPointerCapture(e.pointerId); } catch (x) {} was(true); });
      ['pointerup', 'pointercancel', 'blur'].forEach(function (n) { hold.addEventListener(n, function () { was(false); }); });
      hold.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); was(true); } });
      hold.addEventListener('keyup', function () { was(false); });
      hold.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      $('[data-bar]').appendChild(hold);
    }
    hold.hidden = false;
    if (pal) {
      var pair = $('[data-pair]'); pair.textContent = '';
      pair.appendChild(copyRoom(picks, S.you)); pair.appendChild(copyRoom(pal, S.pal)); pair.hidden = false;
    }
    draw();
    $('[data-h1]').focus({ preventScroll: true });
    window.scrollTo({ top: root.getBoundingClientRect().top + scrollY - 8, behavior: calm ? 'auto' : 'smooth' });
    // The room is done once more from the boxes on, one job after another.
    if (!calm) {
      paint(room, []);
      var n = 0;
      (function next() { timer = setTimeout(function () { n++; paint(room, picks.slice(0, n), true); if (n < picks.length) next(); }, n ? 420 : 900); })();
    }
    track('room_done');
  }
  go.addEventListener('click', finish);
  $('[data-again]').addEventListener('click', function () {
    clearTimeout(timer);
    picks = []; over = false; root.classList.remove('rw-over');
    menu.hidden = go.hidden = false;
    end.hidden = $('[data-mail]').hidden = $('[data-pair]').hidden = $('[data-box]').hidden = hold.hidden = true;
    $('[data-order]').setAttribute('aria-expanded', 'false');
    $('[data-link]').textContent = '';
    $('[data-h1]').textContent = S.h1;
    draw();
    $('[data-h1]').focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
  });

  $('[data-friend]').addEventListener('click', function () {
    var link = location.origin + location.pathname + '#r=' + code(picks), out = $('[data-link]');
    track('room_friend');
    out.textContent = '';
    function copied() { out.insertBefore(document.createTextNode(S.copied + '. '), out.firstChild); }
    if (!D.live) { var a = el('a', '', S.as_friend); a.href = link; a.target = '_blank'; out.appendChild(a); }   // the preview shows the friend's side and shares nothing
    if (D.live && navigator.share) navigator.share({ text: S.friend_msg, url: link }).catch(function () {});
    else if (navigator.clipboard) navigator.clipboard.writeText(link).then(copied, function () { if (D.live) out.textContent = link; });
    else if (D.live) out.textContent = link;
  });

  // "I want this at home": the same set and the same prices, for a home where we work.
  var box = $('[data-box]'), zip = $('[data-zip]'), ready = $('[data-ready]');
  $('[data-order]').addEventListener('click', function () {
    box.hidden = false; zip.hidden = false; ready.hidden = true;
    this.setAttribute('aria-expanded', 'true');
    track('room_order');
    $('#rw-zip').focus({ preventScroll: true });
    show(box);
  });
  zip.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = $('#rw-zip').value.trim(), note = zip.querySelector('.nl-note');
    if (!/^\d{5}$/.test(v)) { note.textContent = S.zip_bad; return; }
    if (!HOME.test(v) || NOT_HOME.test(v)) { note.textContent = S.zip_no; return; }
    note.textContent = '';
    var s = sum(picks), total = usd(Math.max(s, D.min), from(picks));
    var h = el('h3', '', S.o_h), b = el('button', 'btn btn-accent', S.o_go), ul = el('ul');
    var t = el('li'); t.appendChild(el('strong', '', S.o_total)); t.appendChild(el('strong', '', total)); ul.appendChild(t);
    h.tabIndex = -1; b.type = 'button';
    ready.textContent = '';
    [h, ul, s < D.min ? el('p', '', put(S.o_min, '$' + D.min)) : null, el('p', '', S.o_fine), b].forEach(function (n) { if (n) ready.appendChild(n); });
    b.addEventListener('click', function () {
      if (!D.live) { b.replaceWith(el('p', '', S.o_demo)); return; }
      // The home page's form reads its draft; the visitor looks at it there and sends it.
      var d = {}, text = S.o_text + ' (ZIP ' + v + '): ' + picks.map(function (id) { return J[id].name + ' ' + usd(J[id].price, from([id])); }).join(', ') + '. ' + S.o_total + ' ' + total;
      try {
        d = JSON.parse(localStorage.getItem('ddc_draft')) || {};
        d.t = Date.now(); d.notes = d.notes || {}; d.notes[''] = text; d.details = text;
        localStorage.setItem('ddc_draft', JSON.stringify(d));
      } catch (x) {}
      location.href = D.home + '#quote';
    });
    zip.hidden = true; ready.hidden = false;
    h.focus({ preventScroll: true });
    show(box);
  });

  // The closed preview: the same form, and nothing leaves the page.
  var demo = $('[data-rw-demo]');
  if (demo) demo.addEventListener('submit', function (e) {
    e.preventDefault();
    var note = demo.querySelector('.nl-note');
    note.textContent = /^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/.test(demo.elements.email.value.trim()) ? S.demo : S.bad;
  });

  if (pal) { $('[data-came]').hidden = false; track('room_from_friend'); }
  addEventListener('hashchange', function () { location.reload(); });
  draw();
})();
