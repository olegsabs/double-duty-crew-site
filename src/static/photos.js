// The "send photos" button: <div data-photos></div> on a page with #qform. app.js loads this file.
// Photos are shrunk here, sent to /api/photos one by one, and travel with the quote form.
(function () {
  var T = {
    en: { add: 'Send photos now', more: 'Add a photo', hint: 'Up to 6 photos. Only our crew sees them.', going: 'Sending your photos…',
          done: 'We have your photos. Leave your number and we come back with the price.', next: 'Where to send the price', remove: 'Remove photo',
          bad: 'One photo did not open here. Please pick another one or text it to us.', fail: 'The photos did not go through. Text them to us:' },
    ru: { add: 'Отправить фото', more: 'Добавить фото', hint: 'До 6 фото. Их видит только наша бригада.', going: 'Отправляем фото…',
          done: 'Фото у нас. Оставьте номер, и мы ответим с ценой.', next: 'Куда прислать цену', remove: 'Убрать фото',
          bad: 'Одно фото здесь не открылось. Выберите другое или пришлите его сообщением.', fail: 'Фото не отправились. Пришлите их сообщением:' },
    uk: { add: 'Надіслати фото', more: 'Додати фото', hint: 'До 6 фото. Їх бачить лише наша бригада.', going: 'Надсилаємо фото…',
          done: 'Фото у нас. Залиште номер, і ми відповімо з ціною.', next: 'Куди надіслати ціну', remove: 'Прибрати фото',
          bad: 'Одне фото тут не відкрилося. Виберіть інше або надішліть його повідомленням.', fail: 'Фото не надіслалися. Надішліть їх повідомленням:' },
    es: { add: 'Enviar fotos', more: 'Añadir una foto', hint: 'Hasta 6 fotos. Solo las ve nuestro equipo.', going: 'Enviando tus fotos…',
          done: 'Ya tenemos tus fotos. Deja tu número y te respondemos con el precio.', next: 'Dónde enviar el precio', remove: 'Quitar foto',
          bad: 'Una foto no se abrió aquí. Elige otra o envíala por mensaje.', fail: 'Las fotos no se enviaron. Envíalas por mensaje:' }
  };
  var t = T[document.documentElement.lang.slice(0, 2)] || T.en;
  var form = document.getElementById('qform'), boxes = [].slice.call(document.querySelectorAll('[data-photos]'));
  var API = '/api/photos', KEEP = 'ddc_photos', MAX = 6, SIDE = 1600, BYTES = 880 * 1024;
  var album = null, shots = [], working = false, waiting = [], trouble = '';
  if (!form || !boxes.length) return;

  function remember() {
    try {
      var kept = shots.filter(function (s) { return s.ok; }).map(function (s) { return s.slot; });
      if (album && kept.length) sessionStorage.setItem(KEEP, JSON.stringify({ id: album.id, key: album.key, slots: kept }));
      else sessionStorage.removeItem(KEEP);
    } catch (e) {}
  }
  function arrived() { return shots.filter(function (s) { return s.ok; }).length; }
  function node(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  function draw() {
    var got = arrived(), busy = shots.some(function (s) { return !s.ok; });
    boxes.forEach(function (box) {
      var ui = box.ui;
      ui.pics.textContent = '';
      shots.forEach(function (s) {
        var li = node('li', s.ok ? '' : 'go'), img = node('img');
        img.src = s.src; img.alt = '';
        li.appendChild(img);
        if (s.ok) {
          var x = node('button');
          x.type = 'button'; x.setAttribute('aria-label', t.remove);
          x.addEventListener('click', function () { drop(s); });
          li.appendChild(x);
        }
        ui.pics.appendChild(li);
      });
      ui.say.textContent = busy ? t.going : trouble === 'fail' ? t.fail + ' ' : trouble === 'bad' ? t.bad : got && !ui.row ? t.done : t.hint;
      if (!busy && trouble === 'fail') {
        var a = node('a', '', form.dataset.phoneDisplay);
        a.href = 'sms:' + form.dataset.phone;
        ui.say.appendChild(a);
      }
      if (ui.row) {   // in the request form: one row, the photos stand under it
        ui.say.hidden = !shots.length && !trouble;
        ui.name.textContent = shots.length ? t.more : box.dataset.photos;
        ui.add.hidden = shots.length >= MAX;
        return;
      }
      ui.next.hidden = busy || !got;
      ui.add.textContent = shots.length ? t.more : t.add;
      ui.add.className = 'btn ' + (got ? 'btn-line' : 'btn-accent');
      ui.add.hidden = shots.length >= MAX;
    });
  }
  function changed() {
    remember(); draw();
    document.dispatchEvent(new CustomEvent('ddc:photos', { detail: { count: arrived() } }));
  }

  // A JPEG of at most 1600 px and 880 KB. Drawing it anew also leaves the camera data behind.
  function shrink(file, cb) {
    var url = URL.createObjectURL(file), img = new Image();
    img.onerror = function () { URL.revokeObjectURL(url); cb(null); };
    img.onload = function () {
      var k = Math.min(1, SIDE / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement('canvas');
      c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
      var g = c.getContext('2d');
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      (function press(q) {
        c.toBlob(function (b) {
          if (b && b.size > BYTES && q > 0.35) return press(q - 0.15);
          cb(b && b.size <= BYTES ? b : null);
        }, 'image/jpeg', q);
      })(0.82);
    };
    img.src = url;
  }

  function send(method, path, body, headers) {
    var ac = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ac) ac.abort(); }, 30000);
    return fetch(API + path, { method: method, body: body, headers: headers || {}, signal: ac ? ac.signal : undefined })
      .then(function (r) { return r.json(); }).then(function (o) { clearTimeout(timer); return o; }, function (e) { clearTimeout(timer); throw e; });
  }
  function open() {
    if (album) return Promise.resolve(album);
    return new Promise(function (yes, no) {
      window.ddcHuman(function (token) {
        if (!token) return no(new Error('check'));
        send('POST', '', JSON.stringify({ token: token }), { 'content-type': 'application/json' }).then(function (o) {
          if (!o.ok) return no(new Error(o.error));
          album = { id: o.id, key: o.key }; yes(album);
        }).catch(no);
      });
    });
  }
  function put(s) {
    return send('PUT', '/' + album.id + '/' + s.slot, s.blob, { 'content-type': 'image/jpeg', 'x-photo-key': album.key }).then(function (o) {
      // "taken": the first try did arrive and only its answer was lost.
      if (!o.ok && o.error !== 'taken') throw new Error(o.error);
    });
  }
  function work() {
    if (working) return;
    var s = shots.filter(function (x) { return !x.ok; })[0];
    if (!s) { waiting.splice(0).forEach(function (f) { f(); }); return; }
    working = true;
    open().then(function () { return put(s).catch(function () { return put(s); }); }).then(function () {
      s.ok = true; s.blob = null; working = false; changed(); work();
    }).catch(function () {
      // What has arrived stays; the rest goes by text message.
      shots = shots.filter(function (x) { return x.ok; });
      trouble = 'fail'; working = false; changed(); work();
    });
  }
  function add(files) {
    trouble = '';
    var list = [].slice.call(files);
    (function next() {
      var file = list.shift(), slot = 0;
      if (!file || shots.length >= MAX) return;
      shrink(file, function (blob) {
        if (!blob) { trouble = 'bad'; draw(); return next(); }
        while (shots.some(function (s) { return s.slot === slot; })) slot += 1;
        if (slot >= MAX) return;
        shots.push({ slot: slot, blob: blob, src: URL.createObjectURL(blob), ok: false });
        draw(); work(); next();
      });
    })();
  }
  function drop(s) {
    send('DELETE', '/' + album.id + '/' + s.slot, undefined, { 'x-photo-key': album.key }).then(function (o) {
      if (!o.ok) return;
      shots = shots.filter(function (x) { return x !== s; });
      trouble = ''; changed();
    }).catch(function () {});
  }

  boxes.forEach(function (box) {
    var ui = box.ui = { pics: node('ul', 'ph-pics'), say: node('p', 'ph-say hint'), add: node('button'), next: node('a', 'btn btn-accent', t.next) };
    var pick = node('input');
    pick.type = 'file'; pick.accept = 'image/*'; pick.multiple = true; pick.hidden = true;
    pick.addEventListener('change', function () { add(pick.files); pick.value = ''; });
    ui.add.type = 'button';
    ui.row = !!box.closest('#qform');
    if (ui.row) {
      var words = node('span'), svg = box.querySelector('svg');
      ui.name = node('b'); words.appendChild(ui.name); words.appendChild(node('small', '', box.dataset.why));
      if (svg) ui.add.appendChild(svg);
      ui.add.appendChild(words); ui.add.className = 'ask-add'; ui.next.hidden = true;
    }
    ui.add.addEventListener('click', function () { pick.click(); });
    ui.say.setAttribute('role', 'status');
    ui.next.href = '#quote';
    box.classList.add('ph');
    (ui.row ? [ui.add, ui.pics, ui.say, pick] : [ui.pics, ui.say, ui.next, ui.add, pick]).forEach(function (n) { box.appendChild(n); });
  });

  // A reload keeps the photos that have arrived.
  try {
    var old = JSON.parse(sessionStorage.getItem(KEEP) || 'null');
    if (old && old.id && old.slots) {
      album = { id: old.id, key: old.key };
      shots = old.slots.map(function (n) { return { slot: n, ok: true, src: API + '/' + old.id + '/' + n }; });
    }
  } catch (e) {}

  window.ddcPhotos = {
    ref: function () { return album && arrived() ? { id: album.id, key: album.key } : undefined; },
    url: function () { return album && arrived() ? location.origin + API + '/' + album.id : ''; },
    settled: function (ms, cb) {
      var done = false;
      function once() { if (!done) { done = true; cb(); } }
      if (!shots.some(function (s) { return !s.ok; })) return once();
      waiting.push(once); setTimeout(once, ms);
    },
    // The request has gone with its photos: the next one starts an album of its own.
    sent: function () { album = null; shots = []; trouble = ''; changed(); }
  };
  draw();
})();
