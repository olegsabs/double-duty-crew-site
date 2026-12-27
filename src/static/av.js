// Video on an answer page: nothing is asked from YouTube before the visitor presses play.
// Without this script the button is a plain link to the video.
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('[data-av]');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  var f = document.createElement('iframe');
  f.src = 'https://www.youtube-nocookie.com/embed/' + a.getAttribute('data-av') + '?autoplay=1&playsinline=1&rel=0&start=' + (a.getAttribute('data-start') || 0);
  if (a.getAttribute('data-end')) f.src += '&end=' + a.getAttribute('data-end');
  f.title = a.getAttribute('data-title');
  f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  f.allowFullscreen = true;
  a.parentNode.appendChild(f);
  a.remove();
  f.focus();
});
