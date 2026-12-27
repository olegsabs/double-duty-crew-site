// Opens the 3D model of a review by itself once the page has settled, or at once on a tap. Without WebGL the picture stays.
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
      const { start } = await import(`./viewer.js?v=${box.dataset.v}`);
      model = await start(box, box.dataset.live, box.dataset.name, `?v=${box.dataset.v}`);
      note.textContent = ''; box.classList.add('on'); keys.hidden = false;
    } catch (e) { fail(); }
  };
  box.addEventListener('wardrobe', (e) => { shut = e.detail.shut; key.textContent = shut ? key.dataset.all : key.dataset.shut; });
  box.addEventListener('wardrobe-lost', fail);
  go.addEventListener('click', async () => { await open(); if (model) model.arm(); });
  const doors = () => { if (model) { model.all(shut); model.arm(); } };
  let ghost = 0;                                           // an iPhone ticks only when the tap's own click lands on its switch
  key.addEventListener('pointerup', (e) => { if (model) model.tapTick(e, () => { ghost = performance.now(); doors(); }); });
  key.addEventListener('click', () => { if (!ghost || performance.now() - ghost > 700) doors(); });
  if (!(navigator.connection && navigator.connection.saveData)) {
    const near = () => new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); open(); } }, { rootMargin: '200px' }).observe(box);
    const mouse = matchMedia('(hover:hover) and (pointer:fine)').matches, signs = ['touchstart', 'scroll', 'keydown'];
    let ready = false;
    const once = () => { if (ready) return; ready = true; signs.forEach((n) => removeEventListener(n, once)); near(); };
    const settled = () => { signs.forEach((n) => addEventListener(n, once, { passive: true })); setTimeout(once, mouse ? 300 : 2500); };
    if (document.readyState === 'complete') settled(); else addEventListener('load', settled);
  }
}
