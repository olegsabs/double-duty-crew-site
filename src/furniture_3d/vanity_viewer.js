// The live vanity desk of a furniture review: drawers pull out, doors swing, a tap on the mirror turns its light on and off.
// The room's light is baked into pictures.
import {
  WebGLRenderer, Scene, PerspectiveCamera, ImageBitmapLoader, Texture, SRGBColorSpace, LinearFilter, LinearMipmapLinearFilter, MeshBasicMaterial,
  MeshStandardMaterial, ShaderMaterial, WebGLRenderTarget, HalfFloatType, WebGLCubeRenderTarget, CubeCamera, PMREMGenerator, AgXToneMapping,
  Box3, DoubleSide, Vector3, Vector2, Vector4, Matrix4, Plane, Raycaster, Color, MathUtils
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { iphone, tick as buzz, tapPad } from './haptics.js';

const RANGE = 2, GLOW = 1, SWING = MathUtils.degToRad(100), HOME = { az: 20, el: 9 }, MID = new Vector3(0.06, 0.7, 0.2);
const PULL = { D0: 0.62, D1: 0.42, D2: 0.7, D3: 0.62, D4: 0.42 }, DEEP = 0.2845;      // how far each drawer comes out; metres
const KEYS = [...Object.keys(PULL), 'L', 'R'];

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
  const names = ['floor', 'shell', 'things', 'case', 'glow', 'inside', 'front'];
  const [gltf, ...pics] = await Promise.all([file('vanity.glb').then((u) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(u)), ...names.map(tex)]);
  const map = Object.fromEntries(names.map((n, i) => [n, pics[i]]));
  for (const t of pics) { await rest(); gl.initTexture(t); }
  await rest();

  // ---- materials
  const lit = (n) => new MeshBasicMaterial({ map: map[n], color: new Color(RANGE, RANGE, RANGE) });
  const metal = (c, r) => new MeshStandardMaterial({ color: new Color(...c), metalness: 1, roughness: r });
  const open = Object.fromEntries(KEYS.map((k) => [k, { value: 0 }])), light = { value: 1 };
  const patch = (m, uniforms, decl, line) => {             // two bakes of one thing, mixed by its state
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, uniforms);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vOwn;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvOwn = uv;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vOwn;\n${decl}`).replace(line[0], line[1]);
    };
    m.defines = { ...m.defines, USE_UV: '' };
    return m;
  };
  const moveMat = (k) => {
    const m = new MeshStandardMaterial({ color: 0x060606, roughness: 0.42, metalness: 0, emissive: 0xffffff, emissiveMap: map.front });
    m.emissiveMap.channel = 1; m.envMapIntensity = 0.5;
    m.customProgramCacheKey = () => 'move';
    return patch(m, { openMap: { value: map.inside }, openK: open[k] }, 'uniform sampler2D openMap;\nuniform float openK;', ['#include <emissivemap_fragment>',
      `totalEmissiveRadiance = ${RANGE.toFixed(1)} * mix(texture2D(emissiveMap, vEmissiveMapUv).rgb, texture2D(openMap, vOwn).rgb, openK);`]);
  };
  const caseMat = patch(lit('case'), { glowMap: { value: map.glow }, glowK: light }, 'uniform sampler2D glowMap;\nuniform float glowK;', ['#include <map_fragment>',
    `#include <map_fragment>\ndiffuseColor.rgb += ${GLOW.toFixed(1)} * glowK * texture2D(glowMap, vOwn).rgb;`]);
  caseMat.customProgramCacheKey = () => 'case';
  const rt = new WebGLRenderTarget(4, 4, { type: HalfFloatType, samples: 4 });
  const mirror = new ShaderMaterial({
    uniforms: { tex: { value: rt.texture }, m: { value: new Matrix4() } },
    vertexShader: 'uniform mat4 m; varying vec4 p; void main(){ p = m * modelMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D tex; varying vec4 p; void main(){ gl_FragColor = vec4(texture2DProj(tex, p).rgb * vec3(.90,.92,.915), 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'
  });
  const strip = new MeshBasicMaterial();
  const mats = {
    floor: lit('floor'), shell: lit('shell'), things: lit('things'), case: caseMat, inside: lit('inside'), mirror, strip,
    back: new MeshBasicMaterial({ color: new Color(0.35, 0.35, 0.34) }), button: new MeshBasicMaterial({ color: new Color(0.25, 0.4, 1.6) }),
    gold: metal([0.72, 0.5, 0.28], 0.32), steel: metal([0.58, 0.57, 0.54], 0.3)
  };
  mats.things.side = DoubleSide;                           // leaves
  for (const m of [strip, mats.button]) { m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -4; }      // a hair in front of the glass
  const model = gltf.scene, leaf = Object.fromEntries(KEYS.map((k) => [k, []])), glass = [];
  const keyOf = (n) => { const a = /^(?:MOVE|HANDLE|SLIDE)_(D[0-4]|L|R)$/.exec(n); return a ? a[1] : /^(?:MIRROR|STRIP|BUTTON)$/.test(n) ? 'light' : null; };
  const own = (o) => { while (o && o !== model) { const k = keyOf(o.name); if (k !== null) return k; o = o.parent; } return null; };
  model.children.forEach((o) => { const k = keyOf(o.name); if (leaf[k]) { leaf[k].push(o); o.userData.z = o.position.z; } if (/^(?:MIRROR|MBACK)$/.test(o.name)) glass.push(o); });
  model.traverse((o) => {
    if (!o.isMesh) return;
    const n = o.material.name.slice(2), k = own(o);
    o.material = n === 'move' ? moveMat(k) : mats[n];
    o.userData.k = k;
  });
  scene.add(model); model.updateMatrixWorld(true);
  const pane = new Box3().setFromObject(glass.find((o) => o.name === 'MIRROR')), GLASS = pane.max.z;

  // the room as seen from the doors: what the lacquer and the metal reflect
  const cubeT = new WebGLCubeRenderTarget(256, { type: HalfFloatType }), cube = new CubeCamera(0.05, 30, cubeT);
  cube.position.set(0.06, 0.8, 1.1);
  await ready(cubeT);
  scene.add(cube); cube.update(gl, scene);
  await rest();
  const pm = new PMREMGenerator(gl);
  scene.environment = pm.fromCubemap(cubeT.texture).texture;
  pm.dispose(); cubeT.dispose(); scene.remove(cube);

  // ---- state: how far every part is open, and the mirror's light
  const at = Object.fromEntries([...KEYS.map((k) => [k, 0]), ['light', 1]]), to = { ...at };
  const view = { ...HOME }, aim = { ...HOME };
  const place = () => {
    for (const k of KEYS) {
      leaf[k].forEach((o) => { if (PULL[k]) o.position.z = o.userData.z + PULL[k] * DEEP * at[k]; else o.rotation.y = (k === 'L' ? -1 : 1) * SWING * at[k]; });
      open[k].value = MathUtils.smoothstep(at[k], 0, 0.7);
    }
    light.value = at.light;
    strip.color.setRGB(0.55 + 5 * at.light, 0.56 + 5 * at.light, 0.57 + 5 * at.light);
  };
  const look = () => {
    const w = canvas.width / canvas.height, fov = 2 * Math.atan(Math.tan(MathUtils.degToRad(27.5)) / w);
    cam.aspect = w; cam.fov = MathUtils.clamp(MathUtils.radToDeg(fov), 35, 62);
    const a = MathUtils.degToRad(view.az), e = MathUtils.degToRad(view.el), d = w < 1.4 ? 2.3 : 2.75;
    cam.position.set(MID.x - d * Math.sin(a) * Math.cos(e), MID.y + d * Math.sin(e), MID.z + d * Math.cos(a) * Math.cos(e));
    cam.lookAt(MID); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  };
  // ---- the mirror: the room seen from behind the glass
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
  // ---- what the hand feels: a part letting go, its stop, the light's click
  const felt = { ...at };
  const feel = () => {
    for (const k of KEYS) {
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

  // ---- drawers, doors, light
  const press = (k) => { to[k] = to[k] > 0.5 ? 0 : 1; if (k === 'light') buzz(14); say(); wake(); };
  const shut = () => KEYS.every((k) => to[k] < 0.02);
  const say = () => { box.dispatchEvent(new CustomEvent('wardrobe', { detail: { shut: shut() } })); };

  // ---- finger and mouse: a tap opens; a mouse also pulls a drawer; the rest turns the view
  const ray = new Raycaster(), pt = new Vector2();
  const under = (e) => {
    const b = canvas.getBoundingClientRect();
    pt.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2);
    ray.setFromCamera(pt, cam);
    const all = ray.intersectObject(model, true);
    return all.length && all[0].object.userData.k !== null ? { k: all[0].object.userData.k, p: all[0].point.clone() } : null;
  };
  const pull = (p) => {                                    // how a drawer's way out looks on the screen, in pixels a metre
    const a = p.clone().project(cam), b = p.clone().setZ(p.z + 0.1).project(cam);
    return new Vector2((b.x - a.x) * 5 * canvas.clientWidth, (a.y - b.y) * 5 * canvas.clientHeight);
  };
  let drag = null;
  const stage = document.createElement('div');
  stage.className = 'fr-stage'; stage.append(canvas);
  // An iPhone ticks only on switches: one lies over the mirror, one over the desk's front. They follow the view.
  const pads = iphone ? [[tapPad(stage), pane.min.x, pane.max.x, pane.min.y, pane.max.y, GLASS], [tapPad(stage), -0.6, 0.72, 0.05, 0.76, 0.42]] : [];
  const cover = () => {
    pads.forEach(([p, l, r, low, top, z]) => {
      const c = [l, r].flatMap((x) => [low, top].map((y) => new Vector3(x, y, z).project(cam)));
      const xs = c.map((v) => (v.x + 1) * 50), ys = c.map((v) => (1 - v.y) * 50), a = Math.max(0, Math.min(...xs)), b = Math.max(0, Math.min(...ys));
      p.style.left = a + '%'; p.style.top = b + '%';
      p.style.width = Math.min(100, Math.max(...xs)) - a + '%'; p.style.height = Math.min(100, Math.max(...ys)) - b + '%';
    });
  };
  stage.addEventListener('pointerdown', (e) => {
    if (e.button || drag) return;
    const u = under(e);
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, far: 0, u, az: aim.az, el: aim.el, from: u ? to[u.k] : 0, way: u && PULL[u.k] && e.pointerType === 'mouse' ? pull(u.p) : null };
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) { if (!drag && e.pointerType === 'mouse') canvas.style.cursor = under(e) ? 'pointer' : 'grab'; return; }
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.far = Math.max(drag.far, Math.hypot(dx, dy));
    if (drag.far < 7) return;
    if (drag.way) {
      const k = drag.u.k, go = (dx * drag.way.x + dy * drag.way.y) / Math.max(drag.way.lengthSq(), 4e4);
      to[k] = at[k] = MathUtils.clamp(drag.from + go / (PULL[k] * DEEP), 0, 1);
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
    all(o) { for (const k of KEYS) to[k] = o ? 1 : 0; say(); wake(); },
    home() { Object.assign(aim, HOME); wake(); },
    set(s) { Object.assign(to, s.to || {}); Object.assign(at, to); Object.assign(aim, s.view || {}); Object.assign(view, aim); draw(); },
    info: () => ({ calls: gl.info.render.calls, tris: gl.info.render.triangles, to: { ...to }, at: { ...at } })
  };
}
