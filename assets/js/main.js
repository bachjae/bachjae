import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshSurfaceSampler } from 'three/addons/math/MeshSurfaceSampler.js';

const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const isTouch = matchMedia('(hover: none)').matches;
let theme = root.dataset.theme || 'ink';

/* ───────── renderer ───────── */
const canvas = document.getElementById('gl');
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
} catch (e) { console.error('renderer', e); canvas.remove(); }
// No WebGL: show Blender-rendered stills in each 3D slot instead.
const posterSrc = (k) => `assets/img/poster/${theme === 'ink' ? 'ink' : 'blaze'}_${k === 'hero' ? 'jae' : k}.webp`;
// Stills show first everywhere; each fades out once its live 3D view has drawn.
function mountPosters() {
  document.querySelectorAll('[data-view]').forEach((el) => {
    const img = new Image(); img.className = 'poster'; img.alt = ''; img.decoding = 'async';
    img.loading = el.dataset.view === 'hero' ? 'eager' : 'lazy'; img.src = posterSrc(el.dataset.view); el.appendChild(img);
  });
}
const swapPosters = () => document.querySelectorAll('.poster').forEach((img) => { img.src = posterSrc(img.parentElement.dataset.view); });
mountPosters();
if (!renderer) root.classList.add('no-gl');
if (renderer) {
  renderer.setPixelRatio(Math.min(devicePixelRatio, isTouch ? 1.75 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setScissorTest(true);
  renderer.setClearColor(0x000000, 0);
}
const pmrem = renderer && new THREE.PMREMGenerator(renderer);
const envTex = pmrem && pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

/* toon ramp */
const ramp = (() => {
  const d = new Uint8Array([70, 70, 70, 255, 170, 170, 170, 255, 255, 255, 255, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();

/* screen-space outline (inverted hull) */
const outlineMat = new THREE.ShaderMaterial({
  uniforms: { uPx: { value: 1.6 }, uRes: { value: new THREE.Vector2(1, 1) }, uCol: { value: new THREE.Color('#161412') } },
  vertexShader: `uniform float uPx; uniform vec2 uRes;
    void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vec4 p = projectionMatrix*mv;
      vec3 n = normalize(normalMatrix*normal); vec2 d = normalize(n.xy + vec2(1e-5));
      p.xy += d*uPx*2./uRes*p.w; p.z += .0008*p.w; gl_Position = p; }`,
  fragmentShader: `uniform vec3 uCol; void main(){ gl_FragColor = vec4(uCol,1.); }`,
  side: THREE.BackSide,
});

/* signal points */
const pointsMat = () => new THREE.ShaderMaterial({
  transparent: false,
  uniforms: { uSize: { value: 2.4 }, uPR: { value: renderer ? renderer.getPixelRatio() : 1 }, uLight: { value: new THREE.Vector3(.5, .7, .8) }, uMouse: { value: new THREE.Vector2(9, 9) }, uTime: { value: 0 }, uPush: { value: 0 } },
  vertexShader: `uniform float uSize, uPR, uTime, uPush; uniform vec3 uLight; uniform vec2 uMouse;
    attribute vec3 normal; attribute float rnd; varying float vB;
    void main(){
      vec3 n = normalize(normalMatrix*normal); vec3 L = normalize(uLight);
      float d = max(dot(n,L),0.); float rim = pow(1.-max(n.z,0.),3.);
      vB = .08 + .8*d + .55*rim;
      vec3 pos = position + normal*.012*sin(uTime*1.6 + rnd*30.);
      vec4 mv = modelViewMatrix*vec4(pos,1.); vec4 cp = projectionMatrix*mv;
      vec2 ndc = cp.xy/cp.w; vec2 dv = ndc - uMouse; float dist = length(dv);
      float f = uPush*smoothstep(.28,.0,dist);
      cp.xy += normalize(dv+1e-5)*f*.12*cp.w;
      vB += f*.6;
      gl_Position = cp; gl_PointSize = uSize*uPR*(.6 + .8*rnd);
    }`,
  fragmentShader: `varying float vB;
    float bayer(vec2 p){ ivec2 i = ivec2(mod(p,4.)); int k = i.x + i.y*4;
      float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return (m[k]+.5)/16.; }
    void main(){ if (vB < bayer(gl_FragCoord.xy)) discard; float c = clamp(vB,0.,1.);
      gl_FragColor = vec4(mix(vec3(.55), vec3(.96), c), 1.); }`,
});

/* ───────── colour helpers ───────── */
const INK = { paper: new THREE.Color('#f2ede3'), ink: new THREE.Color('#161412'), red: new THREE.Color('#b3262d') };
const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
function inkColor(name, c) {
  if (/lion_red|accent_red|accent_rec|accent_tail|skin_mouth|skin_cheek/.test(name)) return name.includes('cheek') ? new THREE.Color('#e8b7a4') : INK.red.clone();
  if (/skin_brain2/.test(name)) return new THREE.Color('#c98d84');
  if (/skin_brain/.test(name)) return new THREE.Color('#e3b0a5');
  if (/skin_face/.test(name)) return new THREE.Color('#f4e9da');
  if (/hair_shadow/.test(name)) return new THREE.Color('#aaa294');
  if (/hair_/.test(name)) return new THREE.Color('#d6cfc2');
  const l = Math.pow(THREE.MathUtils.clamp(lum(c), 0, 1), 0.42);
  return INK.ink.clone().lerp(INK.paper, THREE.MathUtils.clamp(.12 + l * 1.0, 0, 1));
}

/* ───────── views ───────── */
const views = [];
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);

function makeView(el, object, opts = {}) {
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(opts.fov || 30, 1, 0.05, 100);
  const pivot = new THREE.Group(); scene.add(pivot); pivot.add(object);
  const lights = {
    amb: new THREE.AmbientLight(0xffffff, 1), key: new THREE.DirectionalLight(0xffffff, 2), rim: new THREE.DirectionalLight(0xffffff, 2), fill: new THREE.DirectionalLight(0xffffff, 1),
  };
  lights.key.position.set(-3, 5, 6); lights.rim.position.set(4, 3, -6); lights.fill.position.set(5, 0, 4);
  Object.values(lights).forEach((l) => scene.add(l));
  const v = { el, scene, cam, pivot, object, lights, opts, visible: false, rect: null, yaw: opts.yaw || 0, yawV: 0, drag: null, t0: performance.now(), points: null, meshes: [], frames: 0 };
  object.traverse((o) => { if (o.isMesh) { o.userData.orig = o.material; v.meshes.push(o); } });
  frame(v);
  applyTheme(v);
  views.push(v);
  new IntersectionObserver(([e]) => { v.visible = e.isIntersecting; }, { rootMargin: '120px' }).observe(el);
  if (opts.drag) bindDrag(v);
  const cap = el.parentElement && el.parentElement.querySelector('.h-txt');
  if (cap) { const upd = () => { v.capH = cap.offsetHeight; }; upd(); new ResizeObserver(upd).observe(cap); }
  return v;
}

function frame(v) {
  const box = new THREE.Box3().setFromObject(v.object);
  const c = box.getCenter(new THREE.Vector3()); const s = box.getSize(new THREE.Vector3());
  v.object.position.sub(c);               // centre model on pivot
  v.size = s; v.radius = s.length() / 2;
  // largest distance from the spin axis, so a spinning model never leaves its card
  let rh = 0; const p = new THREE.Vector3();
  v.object.updateMatrixWorld(true);
  v.object.traverse((o) => { if (!o.isMesh) return; const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) { p.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld); rh = Math.max(rh, Math.hypot(p.x, p.z)); } });
  v.rh = rh || s.x / 2;
}

function placeCamera(v, w, h) {
  const o = v.opts, aspect = w / h, t = Math.tan(THREE.MathUtils.degToRad(v.cam.fov / 2));
  v.cam.clearViewOffset();
  if (o.hero) {
    // Leave room above the hair and let the jacket run past the bottom edge, so the bust never looks cut off.
    const H = v.size.y, W = Math.max(v.size.x, v.size.z), mobile = innerWidth <= 900;
    const ft = mobile ? .05 : Math.max(.16, Math.min(.22, 100 / h));
    const fb = mobile ? .1 : .12;
    const V = Math.max(H / (1 - ft + fb), W * 1.2 / aspect);
    const dist = (V / 2) / t;
    const cy = -H / 2 + fb * V + V / 2;
    v.cam.position.set(0, cy + V * .05, dist);
    v.cam.lookAt(0, cy, 0);
  } else {
    // Fit the spinning model into the part of the card above its caption.
    const cap = v.capH ?? h * .24;
    const top = h * .07, bottom = h - cap - h * .04;
    const A = Math.max(.3, (bottom - top) / h);
    const el = o.elev ?? .32, rh = v.rh, hh = v.size.y / 2;
    const vert = hh * Math.cos(el) + rh * Math.sin(el);
    const dist = Math.max(vert / (t * A), rh / (t * aspect * .86)) / (o.zoom || 1) + rh * .55;
    v.cam.position.set(0, Math.sin(el) * dist, Math.cos(el) * dist);
    v.cam.lookAt(0, 0, 0);
    // shift the image so the model centres in the space above the caption
    const centre = (top + bottom) / 2;
    v.cam.setViewOffset(w, h, 0, h / 2 - centre, w, h);
  }
  v.cam.aspect = aspect; v.cam.updateProjectionMatrix();
}

function buildPoints(v, count) {
  const pos = [], nor = [], rnd = [];
  const tmpP = new THREE.Vector3(), tmpN = new THREE.Vector3();
  v.object.updateMatrixWorld(true); v.pivot.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(v.pivot.matrixWorld).invert();
  const areas = v.meshes.map((m) => {
    const g = m.geometry; const p = g.attributes.position; let a = 0; const idx = g.index; const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3();
    const tri = idx ? idx.count / 3 : p.count / 3; const step = Math.max(1, Math.floor(tri / 200));
    for (let i = 0; i < tri; i += step) { const i0 = idx ? idx.getX(i * 3) : i * 3, i1 = idx ? idx.getX(i * 3 + 1) : i * 3 + 1, i2 = idx ? idx.getX(i * 3 + 2) : i * 3 + 2; A.fromBufferAttribute(p, i0); B.fromBufferAttribute(p, i1); C.fromBufferAttribute(p, i2); a += B.sub(A).cross(C.sub(A)).length() * .5 * step; }
    const s = new THREE.Vector3(); m.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), s);
    return a * Math.abs(s.x * s.y + s.y * s.z + s.x * s.z) / 3;
  });
  const total = areas.reduce((a, b) => a + b, 0) || 1;
  v.meshes.forEach((m, i) => {
    const n = Math.round(count * areas[i] / total); if (n < 1) return;
    const sampler = new MeshSurfaceSampler(m).build();
    const mw = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld); const nm = new THREE.Matrix3().getNormalMatrix(mw);
    for (let k = 0; k < n; k++) { sampler.sample(tmpP, tmpN); tmpP.applyMatrix4(mw); tmpN.applyMatrix3(nm).normalize(); pos.push(tmpP.x, tmpP.y, tmpP.z); nor.push(tmpN.x, tmpN.y, tmpN.z); rnd.push(Math.random()); }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('rnd', new THREE.Float32BufferAttribute(rnd, 1));
  const pts = new THREE.Points(g, pointsMat());
  pts.frustumCulled = false;
  return pts;
}

function applyTheme(v) {
  const { lights } = v;
  // clear previous outlines
  v.meshes.forEach((m) => { if (m.userData.outline) { m.remove(m.userData.outline); m.userData.outline = null; } m.visible = true; });
  if (v.points) v.points.visible = false;
  v.scene.environment = null;
  if (theme === 'ink') {
    v.meshes.forEach((m) => {
      const o = m.userData.orig; const name = o.name || '';
      const mat = new THREE.MeshToonMaterial({ color: inkColor(name, o.color || new THREE.Color(1, 1, 1)), gradientMap: ramp });
      if (/glint|lamp/.test(name)) { mat.emissive = new THREE.Color('#ffffff'); }
      m.material = mat;
      const thin = /string|stitch|glint|lash|seam|prop/.test(name);
      if (!thin) { const ol = new THREE.Mesh(m.geometry, outlineMat); ol.raycast = () => {}; m.add(ol); m.userData.outline = ol; }
    });
    lights.amb.intensity = 1.25; lights.key.intensity = 2.2; lights.rim.intensity = 0; lights.fill.intensity = .2;
    lights.key.color.set('#ffffff');
  } else if (theme === 'blaze') {
    v.meshes.forEach((m) => { m.material = m.userData.orig; });
    v.scene.environment = envTex;
    v.scene.environmentIntensity = v.opts.hero ? .55 : .8;
    lights.amb.intensity = .15;
    lights.key.intensity = 2.4; lights.key.color.set('#fff1e2');
    lights.rim.intensity = v.opts.hero ? 6 : 3; lights.rim.color.set(v.opts.hero ? '#ffd9c2' : '#ff8a5c');
    lights.fill.intensity = .6; lights.fill.color.set('#ffd0b8');
  } else {
    if (!v.points) { v.points = buildPoints(v, v.opts.hero ? (isTouch ? 26000 : 42000) : (isTouch ? 6000 : 9000)); v.pivot.add(v.points); }
    v.points.visible = true;
    v.points.material.uniforms.uSize.value = v.opts.hero ? (isTouch ? 2.2 : 2.6) : 2.2;
    v.meshes.forEach((m) => { m.visible = false; });
  }
}

function bindDrag(v) {
  const el = v.el;
  el.addEventListener('pointerdown', (e) => { v.drag = { x: e.clientX, y: e.clientY, yaw: v.yaw, t: performance.now(), lock: null }; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', (e) => {
    if (!v.drag) return; const dx = e.clientX - v.drag.x, dy = e.clientY - v.drag.y;
    if (v.drag.lock === null && Math.hypot(dx, dy) > 6) v.drag.lock = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
    if (v.drag.lock === 'x') { const ny = v.drag.yaw + dx * .012; v.yawV = (ny - v.yaw) * 60; v.yaw = ny; }
  });
  const end = () => { v.drag = null; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
}

/* ───────── pointer ───────── */
const ptr = { x: 0, y: 0, tx: 0, ty: 0, cx: -9, cy: -9 };
addEventListener('pointermove', (e) => { ptr.tx = (e.clientX / innerWidth) * 2 - 1; ptr.ty = (e.clientY / innerHeight) * 2 - 1; ptr.cx = e.clientX; ptr.cy = e.clientY; }, { passive: true });

/* ───────── load ───────── */
// ?debug shows load status on the page, for checking devices without a console.
const dbgEl = /debug/.test(location.search) ? Object.assign(document.body.appendChild(document.createElement('pre')), { style: 'position:fixed;left:8px;top:60px;z-index:99;font:11px monospace;background:#fff;color:#000;padding:6px;max-width:90vw;white-space:pre-wrap' }) : null;
function dbg(m) { if (dbgEl) dbgEl.textContent += m + '\n'; }
addEventListener('error', (e) => dbg('err ' + e.message));
dbg('gl ' + (renderer ? renderer.getContext().getParameter(renderer.getContext().VERSION) : 'none'));
let hero;
// Loads a .glb, or a base64 .b64.txt copy where a host can't serve binary models.
async function loadGLB(url, cb) {
  try {
    const r = await fetch(url); let buf;
    if (url.endsWith('.txt')) { const b = atob((await r.text()).trim()); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); buf = u.buffer; }
    else buf = await r.arrayBuffer();
    loader.parse(buf, '', cb, (e) => { console.error(e); dbg('parse ' + url + ': ' + e); });
  } catch (e) { console.error(e); dbg('load ' + url + ': ' + e); }
}
const MODELS = document.documentElement.dataset.models || 'glb';
const modelURL = (n) => MODELS === 'b64' ? `assets/models/${n}.b64.txt` : `assets/models/${n}.glb`;
if (renderer) {
  loadGLB(modelURL('jae'), (g) => {
    const obj = g.scene;
    hero = makeView(document.querySelector('[data-view="hero"]'), obj, { hero: true, fov: 26 });
    hero.head = obj.getObjectByName('head');
    hero.intro = 0; dbg('jae ok');
  });
  loadGLB(modelURL('hobbies'), (g) => {
    const cfg = {
      riding: { yaw: -.32, zoom: 1.06, elev: .16 }, drones: { yaw: .3, zoom: 1.06, elev: .5 }, guzheng: { yaw: -.5, zoom: 1.06, elev: .55 },
      lion_dance: { yaw: -.35, zoom: 1.06, elev: .18 }, tennis: { yaw: -.3, zoom: 1.06, elev: .15 }, lifting: { yaw: -.55, zoom: 1.06, elev: .4 },
      film: { yaw: -.75, zoom: 1.06, elev: .25 }, travel: { yaw: -.9, zoom: 1.06, elev: .35 }, neuroscience: { yaw: -1.2, zoom: 1.06, elev: .25 },
    };
    document.querySelectorAll('.h-view').forEach((el) => {
      const key = el.dataset.view; const node = g.scene.getObjectByName(key); if (!node) return;
      const obj = node.clone(true); obj.position.set(0, 0, 0);
      makeView(el, obj, { ...cfg[key], drag: true, spin: true });
    });
    dbg('hobbies ok');
  });
}

/* ───────── theme picker ───────── */
document.querySelectorAll('.picker button').forEach((b) => b.addEventListener('click', () => {
  theme = b.dataset.set; root.dataset.theme = theme;
  document.querySelectorAll('.picker button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  history.replaceState(null, '', '#v=' + theme);
  document.querySelector('meta[name="theme-color"]').content = getComputedStyle(root).getPropertyValue('--bg').trim();
  views.forEach(applyTheme); swapPosters();
}));
document.querySelectorAll('.picker button').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.set === theme)));
document.querySelector('meta[name="theme-color"]').content = getComputedStyle(root).getPropertyValue('--bg').trim();

/* ───────── loop ───────── */
const clock = new THREE.Clock();
function resize() {
  if (!renderer) return;
  const w = innerWidth, h = innerHeight;
  if (canvas.width !== Math.floor(w * renderer.getPixelRatio()) || canvas.height !== Math.floor(h * renderer.getPixelRatio())) renderer.setSize(w, h, false);
}
function tick() {
  requestAnimationFrame(tick);
  if (!renderer) return;
  resize();
  const dt = Math.min(clock.getDelta(), .05), t = clock.elapsedTime;
  ptr.x += (ptr.tx - ptr.x) * Math.min(1, dt * 4); ptr.y += (ptr.ty - ptr.y) * Math.min(1, dt * 4);
  renderer.toneMapping = theme === 'blaze' ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setScissor(0, 0, innerWidth, innerHeight); renderer.setViewport(0, 0, innerWidth, innerHeight); renderer.clear();
  const H = innerHeight;
  for (const v of views) {
    if (!v.visible) continue;
    const r = v.el.getBoundingClientRect();
    if (r.bottom < 0 || r.top > H || r.width < 2) continue;
    placeCamera(v, r.width, r.height);
    // motion
    if (v.opts.hero) {
      v.intro = Math.min(1, v.intro + dt / 1.8); const e = 1 - Math.pow(1 - v.intro, 4);
      v.pivot.position.y = -(1 - e) * v.size.y * .25;
      v.pivot.rotation.y = (1 - e) * -.9 + (reduced ? 0 : Math.sin(t * .35) * .05) + ptr.x * .12;
      v.pivot.position.y += reduced ? 0 : Math.sin(t * 1.4) * .02;
      if (v.head) {
        const lx = isTouch ? Math.sin(t * .5) * .3 : ptr.x * .5, ly = isTouch ? Math.sin(t * .37) * .08 : ptr.y * .22;
        v.head.rotation.y += (lx - v.head.rotation.y) * Math.min(1, dt * 5);
        v.head.rotation.x += (ly - v.head.rotation.x) * Math.min(1, dt * 5);
        v.head.rotation.z = reduced ? 0 : Math.sin(t * .9) * .025;
      }
    } else {
      if (!v.drag) { v.yawV *= Math.pow(.05, dt); v.yaw += (v.yawV + (reduced ? 0 : .35)) * dt; }
      v.pivot.rotation.y = v.yaw;
      v.pivot.position.y = reduced ? 0 : Math.sin(t * 1.1 + v.radius) * v.radius * .02;
    }
    if (v.points && v.points.visible) {
      const u = v.points.material.uniforms; u.uTime.value = t; u.uPR.value = renderer.getPixelRatio();
      if (v.opts.hero) { u.uMouse.value.set(((ptr.cx - r.left) / r.width) * 2 - 1, -(((ptr.cy - r.top) / r.height) * 2 - 1)); u.uPush.value = isTouch ? 0 : 1; }
    }
    const x = r.left, y = H - r.bottom;
    renderer.setViewport(x, y, r.width, r.height); renderer.setScissor(x, y, r.width, r.height);
    outlineMat.uniforms.uRes.value.set(r.width, r.height);
    outlineMat.uniforms.uPx.value = v.opts.hero ? 1.8 : 1.4;
    renderer.render(v.scene, v.cam);
    if (!v.live && ++v.frames > 3) { v.live = true; v.el.classList.add('gl-on'); }
  }
}
tick();
