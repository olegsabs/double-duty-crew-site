// The live wardrobe of a furniture review: doors slide and swing by finger, the room's light is baked into pictures.
import {
  WebGLRenderer, Scene, PerspectiveCamera, ImageBitmapLoader, Texture, SRGBColorSpace, LinearFilter, LinearMipmapLinearFilter, MeshBasicMaterial,
  MeshStandardMaterial, ShaderMaterial, WebGLRenderTarget, HalfFloatType, WebGLCubeRenderTarget, CubeCamera, PMREMGenerator, AgXToneMapping,
  Box3, Vector3, Vector2, Vector4, Matrix4, Plane, Raycaster, Color, MathUtils
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { iphone, tick as buzz, tapPad, dragPad } from './haptics.js';

const RANGE = 2, SWING = MathUtils.degToRad(104), HOME = { az: 16, el: 2 }, MID = new Vector3(0.05, 1.03, 0.35);
const GLASS = 0.625;                       // the mirrors' plane, between the front and the back track

/** `file(name)` gives the address of a picture or of the model: the page has begun to fetch them before this script came. */
export async function start(box, file, text) {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gl = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  gl.toneMapping = AgXToneMapping;
  gl.toneMappingExposure = 1.8;
  gl.debug.checkShaderErrors = false;                      // asking for the log makes the page wait for the graphics chip
  gl.outputColorSpace = SRGBColorSpace;
  const canvas = gl.domElement;
  const scene = new Scene();
  scene.background = new Color(1.7, 1.75, 1.8);
  const cam = new PerspectiveCamera(40, 1.6, 0.05, 30);

  // The phone must stay quick while the room comes: pictures are unpacked off the main thread, then handed over one by one.
  const tl = new ImageBitmapLoader().setOptions({ imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const ready = async (target) => {                        // shaders are built aside; one set for the screen, one for a picture
    gl.setRenderTarget(target); const built = gl.compileAsync(scene, cam); gl.setRenderTarget(null);
    await built; await rest();
  };
  const rest = () => new Promise((ok) => setTimeout(ok, 0));
  const tex = async (n) => {
    const t = new Texture(await tl.loadAsync(await file(`${n}.webp`)));
    t.needsUpdate = true;
    t.flipY = false; t.colorSpace = SRGBColorSpace; t.anisotropy = 8; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter;
    return t;
  };
  const names = ['floor', 'shell', 'things', 'body', 'front'];
  const [gltf, ...pics] = await Promise.all([file('wardrobe.glb').then((u) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(u)), ...names.map(tex)]);
  const map = Object.fromEntries(names.map((n, i) => [n, pics[i]]));
  for (const t of pics) { await rest(); gl.initTexture(t); }
  await rest();

  // ---- materials
  const lit = (n) => new MeshBasicMaterial({ map: map[n], color: new Color(RANGE, RANGE, RANGE) });
  const metal = (c, r) => new MeshStandardMaterial({ color: new Color(...c), metalness: 1, roughness: r });
  const open = { l: { value: 0 }, r: { value: 0 } };
  const leafMat = (side, face) => {                        // two bakes of one door, shut and open, mixed by its angle
    const m = new MeshStandardMaterial({ color: face ? 0x0a0a0a : 0x000000, roughness: face ? 0.16 : 0.6, metalness: 0, emissive: 0xffffff, emissiveMap: map.front });
    m.emissiveMap.channel = 1;
    m.envMapIntensity = face ? 1 : 0.4;
    m.onBeforeCompile = (s) => {
      s.uniforms.openMap = { value: map.body }; s.uniforms.openK = open[side];
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv;\nvarying vec2 vOpen;'.replace('attribute vec2 uv;\n', ''))
        .replace('#include <uv_vertex>', '#include <uv_vertex>\nvOpen = uv;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D openMap;\nuniform float openK;\nvarying vec2 vOpen;')
        .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance = ${RANGE.toFixed(1)} * mix(texture2D(emissiveMap, vEmissiveMapUv).rgb, texture2D(openMap, vOpen).rgb, openK);`);
    };
    m.customProgramCacheKey = () => 'leaf' + face;
    m.defines = { ...m.defines, USE_UV: '' };
    return m;
  };
  const rt = new WebGLRenderTarget(4, 4, { type: HalfFloatType, samples: 4 });
  const mirror = new ShaderMaterial({
    uniforms: { tex: { value: rt.texture }, m: { value: new Matrix4() } },
    vertexShader: 'uniform mat4 m; varying vec4 p; void main(){ p = m * modelMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D tex; varying vec4 p; void main(){ gl_FragColor = vec4(texture2DProj(tex, p).rgb * vec3(.90,.92,.915), 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'
  });
  const mats = {
    floor: lit('floor'), shell: lit('shell'), things: lit('things'), body: lit('body'), mirror,
    back: new MeshBasicMaterial({ color: new Color(0.012, 0.012, 0.013) }),
    alu: metal([0.66, 0.69, 0.73], 0.34), steel: metal([0.58, 0.57, 0.54], 0.3), chrome: metal([0.78, 0.78, 0.77], 0.12)
  };
  mats.alu.envMapIntensity = 1.7;                          // the bright room is all it shows
  const model = gltf.scene, part = {};
  const leaf = { l: [], r: [], 0: [], 1: [], 2: [] }, hit = [];
  model.traverse((o) => { if (o.name) part[o.name] = o; });
  const own = (o) => { while (o && o !== model) { const k = keyOf(o.name); if (k !== null) return k; o = o.parent; } return null; };
  const keyOf = (n) => { const a = /^(?:SIDEDOOR|CUPS)(-?1)$/.exec(n), b = /^(?:MFRAME|MIRROR|MBACK)([012])$/.exec(n); return a ? (a[1] === '1' ? 'r' : 'l') : b ? +b[1] : null; };
  model.children.slice().forEach((o) => { const k = keyOf(o.name); if (k !== null) { leaf[k].push(o); o.userData.x = o.position.x; } });
  model.traverse((o) => {
    if (!o.isMesh) return;
    const n = o.material.name.slice(2), k = own(o);
    o.material = n === 'door' || n === 'face' ? leafMat(k, n === 'face') : mats[n];
    o.userData.k = k;
    if (k !== null) hit.push(o);
  });
  scene.add(model);
  const glass = [0, 1, 2].flatMap((i) => [part['MIRROR' + i], part['MFRAME' + i], part['MBACK' + i]]);
  const step = (leaf[2][0].userData.x - leaf[0][0].userData.x) / 2;

  // the room as seen from the doors: what the lacquer and the metal reflect
  const cubeT = new WebGLCubeRenderTarget(256, { type: HalfFloatType }), cube = new CubeCamera(0.05, 30, cubeT);
  cube.position.set(0, 1.2, 1.3);
  await ready(cubeT);
  scene.add(cube); cube.update(gl, scene);
  await rest();
  const pm = new PMREMGenerator(gl);
  scene.environment = pm.fromCubemap(cubeT.texture).texture;
  pm.dispose(); cubeT.dispose(); scene.remove(cube);

  // ---- state: where every door is and where it goes
  const at = { l: 0, r: 0, 0: 0, 1: 1, 2: 2 }, to = { ...at };
  const view = { ...HOME }, aim = { ...HOME };
  const place = () => {
    for (const [k, s] of [['l', -1], ['r', 1]]) { leaf[k].forEach((o) => { o.rotation.y = s * SWING * at[k]; }); open[k].value = MathUtils.smoothstep(at[k], 0, 0.7); }
    for (const i of [0, 1, 2]) leaf[i].forEach((o) => { o.position.x = o.userData.x + (at[i] - i) * step; });
  };
  const look = () => {
    const w = canvas.width / canvas.height, fov = 2 * Math.atan(Math.tan(MathUtils.degToRad(27.5)) / w);
    cam.aspect = w; cam.fov = MathUtils.clamp(MathUtils.radToDeg(fov), 35, 62);
    const a = MathUtils.degToRad(view.az), e = MathUtils.degToRad(view.el), d = 4.45;
    cam.position.set(MID.x - d * Math.sin(a) * Math.cos(e), MID.y + d * Math.sin(e), MID.z + d * Math.cos(a) * Math.cos(e));
    cam.position.x = MathUtils.clamp(cam.position.x, -2.05, 2.15);
    cam.lookAt(MID); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  };
  // ---- the mirrors: one reflected look into the room for all three
  const vcam = new PerspectiveCamera(), plane = new Plane(), q = new Vector4(), cp = new Vector4();
  const reflect = () => {
    vcam.matrixAutoUpdate = false;
    vcam.position.set(cam.position.x, cam.position.y, 2 * GLASS - cam.position.z);
    const t = MID.clone(); t.z = 2 * GLASS - t.z;
    vcam.updateMatrix(); vcam.updateMatrixWorld(true); vcam.lookAt(t); vcam.updateMatrix(); vcam.updateMatrixWorld();
    vcam.projectionMatrix.copy(cam.projectionMatrix);
    mirror.uniforms.m.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
    plane.setComponents(0, 0, 1, -(GLASS + 0.03)).applyMatrix4(vcam.matrixWorldInverse);      // cut away all behind the glass
    cp.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
    const P = vcam.projectionMatrix, E = P.elements;
    q.set((Math.sign(cp.x) + E[8]) / E[0], (Math.sign(cp.y) + E[9]) / E[5], -1, (1 + E[10]) / E[14]);
    cp.multiplyScalar(2 / cp.dot(q));
    E[2] = cp.x; E[6] = cp.y; E[10] = cp.z + 1; E[14] = cp.w;
    vcam.projectionMatrixInverse.copy(P).invert();
    glass.forEach((o) => { o.visible = false; });
    gl.setRenderTarget(rt); gl.render(scene, vcam); gl.setRenderTarget(null);
    glass.forEach((o) => { o.visible = true; });
  };
  // ---- what the hand feels: rollers on the rail, the stop at its end, the door letting go and closing
  const felt = { ...at };
  const feel = () => {
    for (const i of [0, 1, 2]) {
      const was = felt[i], now = at[i];
      if (now === was) continue;
      if (Math.abs(now - Math.round(now)) < 0.02 && Math.abs(was - Math.round(was)) >= 0.02) buzz(20);
      else if (Math.floor(now * 9) !== Math.floor(was * 9)) buzz(7);
      felt[i] = now;
    }
    for (const k of ['l', 'r']) {
      const was = felt[k], now = at[k];
      if (now === was) continue;
      if (was < 0.03 && now >= 0.03) buzz(12);
      else if ((was > 0.04 && now <= 0.04) || (was < 0.96 && now >= 0.96)) buzz(20);
      felt[k] = now;
    }
  };
  const draw = () => { place(); look(); reflect(); gl.render(scene, cam); };

  let run = 0, last = 0;
  const tick = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
    let live = drag !== null;
    const go = (o, t, k, v) => { const d = t[k] - o[k]; if (Math.abs(d) < 0.0008 * (v || 1)) o[k] = t[k]; else { o[k] += d * (still ? 1 : 1 - Math.exp(-dt * 7)); live = true; } };
    for (const k of Object.keys(at)) go(at, to, k);
    go(view, aim, 'az', 30); go(view, aim, 'el', 30);
    feel(); draw();
    run = live ? requestAnimationFrame(tick) : 0;
    if (!run) cover();
  };
  const wake = () => { if (!run) { last = performance.now(); run = requestAnimationFrame(tick); } };
  const size = () => {
    const w = box.clientWidth, h = box.clientHeight, r = Math.min(devicePixelRatio || 1, 2);
    if (!w || !h) return;
    gl.setPixelRatio(r); gl.setSize(w, h, false); rt.setSize(Math.round(w * r), Math.round(h * r)); wake();
  };

  // ---- doors
  const fits = (i, x) => i === 1 ? MathUtils.clamp(x, 0, 2) : i === 0 ? MathUtils.clamp(x, 0, 1) : MathUtils.clamp(x, 1, 2);
  const slide = (i, x) => {                               // the outer two share a track: one moves aside for the other
    to[i] = fits(i, x);
    if (i === 0) to[2] = Math.max(to[2], to[0] + 1);
    if (i === 2) to[0] = Math.min(to[0], to[2] - 1);
  };
  const press = (k) => {
    if (k === 'l' || k === 'r') to[k] = to[k] > 0.5 ? 0 : 1;
    else if (k === 1) to[1] = to[1] > 0.5 ? 0 : 1;
    else slide(k, to[k] === k ? 1 : k);
    say(); wake();
  };
  const shut = () => Math.abs(to.l) + Math.abs(to.r) + Math.abs(to[0]) + Math.abs(to[1] - 1) + Math.abs(to[2] - 2) < 0.02;
  const say = () => { box.dispatchEvent(new CustomEvent('wardrobe', { detail: { shut: shut() } })); };

  // ---- finger and mouse: a mirror is pulled, a side door is tapped, the rest turns the view
  const ray = new Raycaster(), pt = new Vector2();
  const under = (e) => {
    const b = canvas.getBoundingClientRect();
    pt.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2);
    ray.setFromCamera(pt, cam);
    const all = ray.intersectObject(model, true);
    return all.length && all[0].object.userData.k !== null ? { k: all[0].object.userData.k, x: all[0].point.x } : null;
  };
  const wall = new Plane(new Vector3(0, 0, 1), -GLASS), hitp = new Vector3();
  const xAt = (e) => { under(e); return ray.ray.intersectPlane(wall, hitp) ? hitp.x : null; };
  let drag = null;
  const stage = document.createElement('div');
  stage.className = 'fr-stage'; stage.append(canvas);
  // An iPhone ticks only on switches: one lies over the mirrors, one over each side cabinet. They follow the view.
  const pads = iphone ? [[dragPad(stage), -1.5, 1.5, 1.95], ...['l', 'r'].map((k) => {
    const a = new Box3();
    leaf[k].forEach((o) => a.expandByObject(o));
    return [tapPad(stage), a.min.x, a.max.x, a.max.y];
  })] : [];
  const cover = () => {
    pads.forEach(([p, l, r, top], i) => {
      const c = [l, r].flatMap((x) => [0.12, top].map((y) => new Vector3(i ? x : x * step, y, GLASS).project(cam)));
      const xs = c.map((v) => (v.x + 1) * 50), ys = c.map((v) => (1 - v.y) * 50), a = Math.max(0, Math.min(...xs)), b = Math.max(0, Math.min(...ys));
      p.style.left = a + '%'; p.style.top = b + '%';
      p.style.width = Math.min(100, Math.max(...xs)) - a + '%'; p.style.height = Math.min(100, Math.max(...ys)) - b + '%';
    });
  };
  stage.addEventListener('pointerdown', (e) => {
    if (e.button || drag) return;
    const u = under(e);
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, far: 0, u, az: aim.az, el: aim.el, from: u && typeof u.k === 'number' ? to[u.k] : 0, x0: xAt(e) };
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) { if (!drag && e.pointerType === 'mouse') canvas.style.cursor = under(e) ? 'pointer' : 'grab'; return; }
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.far = Math.max(drag.far, Math.hypot(dx, dy));
    if (drag.far < 7) return;
    if (drag.u && typeof drag.u.k === 'number') {
      const x = xAt(e);
      if (x !== null && drag.x0 !== null) { slide(drag.u.k, drag.from + (x - drag.x0) / step); at[drag.u.k] = to[drag.u.k]; }
    } else {
      aim.az = MathUtils.clamp(drag.az + dx * 0.16, -26, 26);
      if (e.pointerType === 'mouse') aim.el = MathUtils.clamp(drag.el + dy * 0.08, -4, 16);
    }
    wake();
  });
  const end = (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null;
    if (e.type === 'pointerup' && d.far < 7 && d.u) press(d.u.k);
    else { say(); wake(); }
  };
  stage.addEventListener('pointerup', end); stage.addEventListener('pointercancel', end);
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); box.dispatchEvent(new CustomEvent('wardrobe-lost')); });
  stage.style.touchAction = canvas.style.touchAction = 'pan-y'; canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', text);

  await ready(rt);
  await ready(null);
  box.append(stage);
  new ResizeObserver(size).observe(box); size();
  return {
    press, tapPad: iphone ? tapPad : null,
    all(o) { to.l = to.r = o ? 1 : 0; to[0] = 0; to[1] = o ? 0 : 1; to[2] = 2; say(); wake(); },
    home() { Object.assign(aim, HOME); wake(); },
    set(s) { Object.assign(to, s.to || {}); Object.assign(at, to); Object.assign(aim, s.view || {}); Object.assign(view, aim); draw(); },
    info: () => ({ calls: gl.info.render.calls, tris: gl.info.render.triangles, to: { ...to }, at: { ...at } })
  };
}
