// The request form: pictures, the chosen card, day chips, the phone field. Loaded before app.js (which sends the request
// and keeps the draft) on inner pages, and next to v2.js on the home page, which has only the phone, the chips and the photos.
(function () {
  var f = document.getElementById('qform');
  if (!f) return;
  function one(s, root) { return (root || f).querySelector(s); }
  function all(s, root) { return [].slice.call((root || f).querySelectorAll(s)); }

  // The phone writes itself as (305) 555-0123. A number from another country and a caret in the middle are left alone.
  var phone = f.elements.phone, err = one('.ask-err'), num = one('.ask-num');
  function digits() { return phone.value.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, ''); }
  function good() { return /^[2-9]\d{2}[2-9]\d{6}$/.test(digits()); }
  function shape() {
    if (!/^\+(?!1)/.test(phone.value) && phone.selectionStart === phone.value.length) {
      var d = phone.value.replace(/\D/g, '').replace(/^1/, '');
      if (d.length <= 10 && d.length > 3) phone.value = '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + (d.length > 6 ? '-' + d.slice(6) : '');
      else if (d.length && d.length <= 3) phone.value = d;
    }
    look();
  }
  function look() { num.classList.toggle('ok', good()); if (good()) wrong(false); }
  function wrong(on) {
    if (!err) return;
    err.hidden = !on; err.textContent = on ? f.dataset.phoneErr : '';
    num.classList.toggle('bad', on);
    if (on) phone.setAttribute('aria-invalid', 'true'); else phone.removeAttribute('aria-invalid');
  }
  if (phone && num) {
    phone.addEventListener('input', function (e) { if (!/^delete/.test(e.inputType || '')) shape(); else look(); });
    phone.addEventListener('change', shape);
    // The browser's own bubble is small and speaks the phone's language, not the page's.
    phone.addEventListener('invalid', function (e) { e.preventDefault(); wrong(true); phone.focus(); });
  }

  // The day: chips over the select, so the draft and the request read it as before.
  var when = f.elements.when, chips = all('[data-when]');
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      when.selectedIndex = c.getAttribute('aria-pressed') === 'true' ? 0 : +c.dataset.when;
      when.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });

  // What the closed fold holds is written on it: nothing travels with the request unseen.
  var inside = one('[data-inside]');
  function fold() {
    chips.forEach(function (c) { c.setAttribute('aria-pressed', when.selectedIndex === +c.dataset.when ? 'true' : 'false'); });
    if (!inside) return;
    var got = ['service', 'details', 'city', 'building', 'when', 'name'].map(function (n) {
      var el = f.elements[n], box = el && el.closest('details') && el.closest('label');
      if (n === 'service' && (!box || box.hidden)) return '';   // only the home page has it here, until a room says it
      return el && (n !== 'details' || box) ? el.value.trim().replace(/\s+/g, ' ').slice(0, 40) : '';
    }).filter(Boolean);
    inside.textContent = got.join(' · ') || inside.dataset.inside;
    inside.classList.toggle('on', got.length > 0);
  }

  // Everything below is the pictures; the home page has its own rooms instead.
  var sel = f.elements.service, rooms = !f.classList.contains('ask2');
  var first = one('[data-first]'), chosen = one('[data-chosen]'), sets = all('[data-some]'), planBox = one('[data-plan]'), tell = one('[data-tell]'), note = one('[data-note]');
  var scene = document.querySelector('.ask-scene'), wide = scene && one('source', scene), tag = scene && one('figcaption', scene);
  var own = !rooms && [].some.call(sel.options, function (o, i) { return i > 0 && o.defaultSelected; });
  var start = scene && { pic: wide.srcset, tag: tag.textContent }, last = '', plan = null;
  function option() { var o = sel.options[sel.selectedIndex]; return o && !o.disabled ? o : null; }
  function service() { var o = option(); return o ? o.getAttribute('data-key') : ''; }
  function set() { var k = service(); return sets.filter(function (s) { return s.dataset.some === k; })[0]; }
  function on(root) { return root ? all('[data-item][aria-pressed=true]', root) : []; }

  function show(big, words) {
    if (!scene) return;
    if (wide.srcset !== big) wide.srcset = big;
    tag.textContent = words; tag.hidden = !words;
  }
  function paint() {
    fold();
    if (rooms) return;
    var o = option(), key = service(), pick = on(set());
    if (first) {
      first.hidden = !!key; chosen.hidden = !key;
      if (key) {
        one('img', chosen).src = '/pick/' + o.dataset.pic + '-1.webp';
        one('b', chosen).textContent = (one('[data-key="' + key + '"] span', first) || o).textContent;
        one('span', chosen).textContent = o.dataset.price;
      }
    }
    var planned = plan && plan.key === key;
    planBox.hidden = !planned;
    if (planned) { one('[data-plan-sum]').textContent = plan.sum; one('[data-plan-list]').textContent = plan.list; }
    sets.forEach(function (s) { s.hidden = s.dataset.some !== key || planned; });
    // "Something else" has no pictures to choose from: the words come out of the fold.
    if (first) {
      var out = key === 'other', at = out ? tell : one('[data-more] > div');
      if (note.parentNode !== at) at.insertBefore(note, at.firstChild);
      tell.hidden = !out;
      note.firstElementChild.textContent = out ? note.dataset.tellH : (note.dataset.h = note.dataset.h || note.firstElementChild.textContent);
      fold();
    }
    if (scene && !f.dataset.about) {
      var lit = pick.filter(function (b) { return b.dataset.item === last; })[0] || pick[pick.length - 1];
      if (lit) show(one('img', lit).getAttribute('src').replace('.webp', '-l.webp'), (one('small', lit) || {}).textContent || '');
      else if (key && first) show('/pick/' + o.dataset.pic + '-1-l.webp', o.dataset.price);
      else show(start.pic, start.tag);
    }
  }
  function fire() { sel.dispatchEvent(new Event('change', { bubbles: true })); }
  // The next question takes the place of the one just answered; on a phone it must also be in sight.
  function lead(to) {
    if (!to) return;
    to.focus({ preventScroll: true });
    var top = (to.closest('fieldset') || to).getBoundingClientRect().top;
    if (top < 70 || top > innerHeight * 0.6) window.scrollBy({ top: top - 110, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  }

  if (!rooms) {
    all('[data-first] [data-key]').forEach(function (b) {
      b.addEventListener('click', function () {
        [].forEach.call(sel.options, function (o, i) { if (o.getAttribute('data-key') === b.dataset.key) sel.selectedIndex = i; });
        fire();
        var s = set();
        lead(s ? one('legend', s) : one('textarea', note));
      });
    });
    if (chosen) one('[data-change]', chosen).addEventListener('click', function () { sel.selectedIndex = 0; fire(); lead(one('legend', first)); });
    sets.forEach(function (s) {
      s.addEventListener('click', function (e) {
        var b = e.target.closest('[data-item]');
        if (!b) return;
        var was = b.getAttribute('aria-pressed') === 'true';
        b.setAttribute('aria-pressed', was ? 'false' : 'true');
        last = was ? '' : b.dataset.item;
        fire();
      });
    });
  }

  // A price tag on the picture at the top of a city page: the thing is already tapped when the form comes into sight.
  if (!rooms) [].forEach.call(document.querySelectorAll('a[data-want]'), function (a) {
    a.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      if (service() !== a.dataset.want) {
        // The form holds one kind of work; what was tapped before stays in the request as a line of the note, in sight.
        var words = f.elements.details, kept = on(set());
        kept.forEach(function (b) {
          b.setAttribute('aria-pressed', 'false');
          words.value = (words.value + '\n+ ' + one('span', b).textContent.trim()).trim();
        });
        [].forEach.call(sel.options, function (o, i) { if (o.getAttribute('data-key') === a.dataset.want) sel.selectedIndex = i; });
      }
      fire();
      var s = set();
      if (!s || s.hidden) return;                              // a list from the price builder is already there: only go to it
      var b = one('[data-item="' + a.dataset.thing + '"]', s);
      b.setAttribute('aria-pressed', 'true');
      f.elements.details.value = f.elements.details.value.split('\n').filter(function (l) { return l !== '+ ' + one('span', b).textContent.trim(); }).join('\n');
      last = a.dataset.thing;
      fire();
      e.preventDefault();
      lead(one('legend', s));
      if (s.offsetHeight > innerHeight - 110) b.scrollIntoView({ block: 'center' });   // a phone on its side: the tapped thing itself
    });
  });

  var about = f.dataset.about || '', page = about || (own ? service() : '');
  if (!rooms) f.ddcAsk = {
    // What the crew reads: the thing the page is about, the tapped things, the list from the price builder, the visitor's own words.
    details: function () {
      return [about, plan && plan.key === service() ? plan.text : on(set()).map(function (b) { return one('span', b).textContent.trim(); }).join(', '),
        f.elements.details.value.trim()].filter(Boolean).join('\n').slice(0, 600);
    },
    // Words belong to the page they were typed on: a wardrobe from one article must not travel with the wallpaper of another.
    save: function (d, old) {
      d.notes = {}; d.items = {};
      [old.notes, old.items].forEach(function (from, i) { for (var k in from || {}) (i ? d.items : d.notes)[k] = from[k]; });
      if (!old.notes && old.plan && old.details) d.notes[''] = old.details;
      d.notes[page] = f.elements.details.value;
      d.details = d.notes[''] || '';
      sets.forEach(function (s) { d.items[s.dataset.keep || s.dataset.some] = on(s).map(function (b) { return b.dataset.item; }); });
      if (old.plan) d.plan = old.plan;                        // the rooms of the home page
      d.list = plan || (old.list && old.list.key !== service() ? old.list : null);
    },
    load: function (d) {
      var words = d.notes || (d.plan ? { '': d.details } : {});   // without either it is an old draft that mixed pages
      if (typeof words[page] === 'string') f.elements.details.value = words[page];
      sets.forEach(function (s) {
        var keep = d.items && d.items[s.dataset.keep || s.dataset.some];   // a guide about one job keeps its own answers
        if (keep) all('[data-item]', s).forEach(function (b) { b.setAttribute('aria-pressed', keep.indexOf(b.dataset.item) < 0 ? 'false' : 'true'); });
      });
      if (d.list && own && !about && d.list.key === service()) plan = d.list;
    },
    plan: function (sum, parts, text) { plan = { key: service(), sum: sum, list: parts.join(', '), text: text }; paint(); },
    reset: function () { plan = null; last = ''; all('[data-item]').forEach(function (b) { b.setAttribute('aria-pressed', b.hasAttribute('data-on') ? 'true' : 'false'); }); paint(); look(); }
  };
  f.addEventListener('change', paint);
  f.addEventListener('input', fold);
  document.addEventListener('ddc:draft', function () { paint(); look(); });
  document.addEventListener('v2draft', function () { paint(); look(); });
  f.addEventListener('reset', function () { setTimeout(function () { paint(); look(); }); });
  window.addEventListener('pageshow', function () { setTimeout(function () { paint(); look(); }); });
  paint(); look();
})();
