(function () {
  var box = document.querySelector('.fr-copy'), field = box.querySelector('input'), copy = box.querySelector('button'), said = document.querySelector('.fr-copied');
  var word = copy.textContent, back;
  // The phone's own sheet knows every app on it. A computer's sheet knows few, so there the block with the networks does better.
  if (navigator.share && matchMedia('(pointer:coarse)').matches) document.querySelector('.fr-share-go').addEventListener('click', function (e) {
    e.preventDefault();
    navigator.share({ title: document.querySelector('h1').textContent, url: field.value }).catch(function (err) {
      if (err.name !== 'AbortError') location.hash = 'share';
    });
  });
  field.addEventListener('focus', function () { field.select(); });
  copy.addEventListener('click', function () {
    var done = function () {
      copy.textContent = said.textContent = copy.dataset.done;
      clearTimeout(back);
      back = setTimeout(function () { copy.textContent = word; said.textContent = ''; }, 2500);
    };
    var byHand = function () { field.focus(); field.select(); try { if (document.execCommand('copy')) done(); } catch (e) {} };
    if (navigator.clipboard) navigator.clipboard.writeText(field.value).then(done, byHand); else byHand();
  });
})();
