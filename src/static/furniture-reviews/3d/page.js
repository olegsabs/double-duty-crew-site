// Opens the 3D model of a review by itself, without waiting for the rest of the page. Without WebGL the picture stays.
const box = document.querySelector('.fr-live');
if (box) {
  const go = box.querySelector('button'), note = box.querySelector('.fr-note'), keys = document.querySelector('.fr-keys'), key = keys.querySelector('button');
  const v = `?v=${box.dataset.v}`;
  let model = null, begun = null, shut = true;
  const fail = () => { box.classList.remove('on', 'busy'); go.hidden = true; note.textContent = box.dataset.err; keys.hidden = true; };
  // All files start at once: the script, the model and its pictures used to wait for one another.
  const fetched = {};
  const file = (n) => fetched[n] ||= fetch(box.dataset.live + n + v).then((r) => { if (!r.ok) throw new Error(n); return r.blob(); }).then((b) => URL.createObjectURL(b));
  const open = () => begun ||= (async () => {
    box.classList.add('busy'); note.textContent = box.dataset.wait;
    try {
      const all = ['wardrobe.glb', 'floor.webp', 'shell.webp', 'things.webp', 'body.webp', 'front.webp'].map(file);
      all.forEach((p) => p.catch(() => {}));
      const { start } = await import(`./viewer.js${v}`);
      model = await start(box, file, box.dataset.name);
      (await Promise.all(all)).forEach((u) => URL.revokeObjectURL(u));
      if (model.tapPad) model.tapPad(key.parentElement, doors);
      note.textContent = ''; box.classList.add('on'); keys.hidden = false;
    } catch (e) { fail(); }
  })();
  const doors = () => { if (model) model.all(shut); };
  box.addEventListener('wardrobe', (e) => { shut = e.detail.shut; key.textContent = shut ? key.dataset.all : key.dataset.shut; });
  box.addEventListener('wardrobe-lost', fail);
  go.addEventListener('click', open);
  key.addEventListener('click', doors);
  if (!(navigator.connection && navigator.connection.saveData)) {
    const near = () => new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); open(); } }, { rootMargin: '200px' }).observe(box);
    const poster = box.querySelector('img');               // the picture first, then the model
    if (poster.complete) near(); else { poster.addEventListener('load', near, { once: true }); poster.addEventListener('error', near, { once: true }); setTimeout(near, 1500); }
  }
}
