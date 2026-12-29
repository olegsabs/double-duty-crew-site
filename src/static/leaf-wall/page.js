// Opens the leaf wall when the reader gets near it. The picture stands in until it is ready, and stays if 3D cannot open.
// Without a graphics chip the drawing falls on the processor: there, and with data saving on, the scene waits for a press.
const box = document.querySelector('.lw-in');
if (box) {
  const v = `?v=${box.dataset.v}`, start = box.querySelector('.lw-start');
  let begun = null;
  const open = () => begun ||= (async () => {
    start.hidden = true; box.classList.add('busy');
    try {
      const [{ mount }, meta] = await Promise.all([import(`./viewer.js${v}`), fetch(`/leaf-wall/meta.json${v}`).then((r) => { if (!r.ok) throw new Error('meta'); return r.json(); })]);
      await mount(box, { base: '/leaf-wall/', v, meta, text: JSON.parse(box.dataset.text) });
    } catch (e) { box.classList.add('lost'); }
  })();
  const chip = () => {
    const gl = document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true });
    if (!gl) return false;
    const name = gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER);
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return !/swiftshader|llvmpipe|softpipe|basic render/i.test(name);
  };
  start.addEventListener('click', open);
  if (!navigator.connection?.saveData && chip()) new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); open(); } }, { rootMargin: '300px' }).observe(box);
  else start.hidden = false;
}
