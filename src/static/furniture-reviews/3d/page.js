// Opens the 3D model of a review: on a tap; with a mouse, when it comes into view. Without WebGL the picture stays.
const box = document.querySelector('.fr-live');
if (box) {
  const go = box.querySelector('button'), note = box.querySelector('.fr-note'), keys = document.querySelector('.fr-keys'), key = keys.querySelector('button');
  let model = null, begun = false, shut = true;
  const fail = () => { box.classList.remove('on', 'busy'); go.hidden = true; note.textContent = box.dataset.err; keys.hidden = true; };
  const open = async () => {
    if (begun) return;
    begun = true;
    box.classList.add('busy'); note.textContent = box.dataset.wait;
    try {
      const { start } = await import('./viewer.js');
      model = await start(box, box.dataset.live, box.dataset.name);
      note.textContent = ''; box.classList.add('on'); keys.hidden = false;
    } catch (e) { fail(); }
  };
  box.addEventListener('wardrobe', (e) => { shut = e.detail.shut; key.textContent = shut ? key.dataset.all : key.dataset.shut; });
  box.addEventListener('wardrobe-lost', fail);
  go.addEventListener('click', open);
  key.addEventListener('click', () => model && model.all(shut));
  if (matchMedia('(hover:hover) and (pointer:fine)').matches && !(navigator.connection && navigator.connection.saveData)) {
    new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); open(); } }, { rootMargin: '200px' }).observe(box);
  }
}
