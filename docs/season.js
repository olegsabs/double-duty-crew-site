/* The stories, the photo hunt and the buttons that lead to the visitor's own photos. The season itself is picked earlier, by season-pick.js. */
(function () {
  var cfg = window.DDC_SEASONS, s = cfg && cfg.shown;
  if (!s) return;
  function log(ev) { try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { ev: ev } })); } catch (e) {} }
  log('season_' + s.id);

  // Every "try it" button opens the visitor's own photos on the wall below.
  var file = document.querySelector('[data-mw] input[type=file]'), wall = document.getElementById('wall'), asked = false;
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-sn-add]');
    if (!b) return;
    log('sn_add_' + (b.dataset.snAdd === 'hero' || b.dataset.snAdd === 'hunt' ? b.dataset.snAdd : 'story'));
    asked = true;
    if (file) file.click(); else if (wall) wall.scrollIntoView();
  });
  if (file) file.addEventListener('change', function () { if (!file.files.length) return;
    log('sn_photos');
    if (asked && wall) wall.scrollIntoView();
    asked = false;
  }, true);

  // The bar at the bottom repeats the button of the first screen, so it waits until that button is gone.
  var act = document.querySelector('.sn-act');
  if (act && window.IntersectionObserver) new IntersectionObserver(function (e) {
    document.documentElement.classList.toggle('sn-first', e[e.length - 1].isIntersecting);
  }).observe(act);

  // The hunt: each photo found is one frame, and the wall below takes the size that fits.
  var list = document.querySelector('[data-sn-hunt]'), out = document.querySelector('[data-sn-count]');
  if (list) {
    if (s.prompt) {
      var li = list.firstElementChild.cloneNode(true);
      li.className = 'sn-now';
      li.firstElementChild.textContent = s.prompt;
      list.insertBefore(li, list.firstChild);
      list.removeChild(list.lastElementChild);
    }
    list.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true');
      var n = list.querySelectorAll('[aria-pressed=true]').length, size = n <= 5 ? 5 : 10;
      out.textContent = !n ? 'Nothing found yet. Start with the oldest one.'
        : n + (n === 1 ? ' photo' : ' photos') + ' found. ' + (n < 5 ? (5 - n) + ' more and you have a wall of five.' : n === 5 ? 'That is a wall of five.' : n < 10 ? 'Past five already. ' + (10 - n) + ' more and it is a wall of ten.' : 'That is a wall of ten.');
      if (n === 1) log('sn_hunt');
      var r = document.querySelector('input[name=mw-set][value="' + size + '"]');
      if (n >= 5 && r && !r.checked) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); }
    });
  }

  // The owner's row of seasons.
  [].forEach.call(document.querySelectorAll('[data-walk]'), function (a) {
    if (a.dataset.walk === cfg.now) a.textContent += ' · сегодня';
    if (a.dataset.walk === s.id) { a.setAttribute('aria-current', 'true'); a.parentNode.scrollLeft = a.offsetLeft - 60; }
  });
})();
