// Toy-style 3D shot: characters built from primitives, faces painted per frame, two-bone arms, cuts per spoken line.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

const W = 1920, H = 1080, V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const spring = (u) => u <= 0 ? 0 : u >= 1.4 ? 1 : 1 - Math.exp(-6 * u) * Math.cos(9 * u);
const kf = (t, keys, dur = 0.45) => { let v = keys[0][1];
  for (const [at, to] of keys.slice(1)) { if (t <= at) break; const e = spring((t - at) / dur); v = Array.isArray(to) ? v.map((a, i) => a + (to[i] - a) * e) : v + (to - v) * e; }
  return v; };

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

const mat = (color, rough = 0.62, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...extra });
function mesh(geo, m, parent, x = 0, y = 0, z = 0, layer = 0) {
  const o = new THREE.Mesh(geo, typeof m === "string" ? mat(m) : m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; o.layers.set(layer); parent.add(o); return o;
}
const box = (w, h, d, r = 0.06) => new RoundedBoxGeometry(w, h, d, 4, r);
const ball = (r, sx = 1, sy = 1, sz = 1) => { const g = new THREE.SphereGeometry(r, 48, 32); g.scale(sx, sy, sz); return g; };
const cyl = (a, b, h) => new THREE.CylinderGeometry(a, b, h, 40);

// ---------- lights
const hemi = new THREE.HemisphereLight("#fff1dd", "#6b4a36", 1.1); hemi.layers.enableAll(); scene.add(hemi);
const sun = new THREE.DirectionalLight("#ffd8a8", 2.6); sun.position.set(-4, 6, 5); sun.castShadow = true; sun.layers.enableAll();
sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 6; sun.shadow.bias = -0.0004;
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); scene.add(sun);
const rim = new THREE.DirectionalLight("#9fd0ff", 1.4); rim.position.set(5, 3, -3); rim.layers.enableAll(); scene.add(rim);

// ---------- bakery set (layer 1 = background, rendered soft)
const set = new THREE.Group(); scene.add(set);
mesh(box(16, 8, 0.2), mat("#e9c28e", 0.9), set, 0, 2, -3.2, 1);
for (let x = -7.5; x <= 7.5; x += 0.55) mesh(box(0.04, 8, 0.02, 0.005), "#ddb178", set, x, 2, -3.08, 1);
const loafGeo = new THREE.CapsuleGeometry(0.17, 0.3, 8, 20);
for (let row = 0; row < 3; row++) {
  const y = 0.95 + row * 0.95;
  mesh(box(14, 0.1, 0.55, 0.03), "#a86f45", set, 0, y, -2.85, 1);
  for (let i = 0; i < 22; i++) {
    const x = -5.8 + i * 0.55, k = (i * 7 + row * 3) % 4;
    if (k === 0) { mesh(cyl(0.17, 0.19, 0.46), mat("#f3e4c4", 0.25), set, x, y + 0.29, -2.85, 1); mesh(cyl(0.12, 0.12, 0.09), "#8a5a3a", set, x, y + 0.57, -2.85, 1); }
    else if (k === 1) { const l = mesh(loafGeo, "#c9803f", set, x, y + 0.22, -2.82, 1); l.rotation.z = Math.PI / 2; l.scale.set(1, 0.85, 1); }
    else if (k === 2) mesh(box(0.34, 0.5, 0.3, 0.08), ["#5f8f86", "#c0604a", "#d9a441"][(i + row) % 3], set, x, y + 0.3, -2.85, 1);
    else mesh(ball(0.2, 1.15, 0.8, 1), "#d6944c", set, x, y + 0.21, -2.82, 1);
  }
}
const win = mesh(box(2.2, 1.7, 0.05), new THREE.MeshBasicMaterial({ color: "#fff3cf" }), set, -4.2, 2.5, -2.5, 1);
for (const [w, h, x, y] of [[2.35, 0.1, -4.2, 3.38], [2.35, 0.14, -4.2, 1.62], [0.1, 1.8, -5.34, 2.5], [0.1, 1.8, -3.06, 2.5], [0.07, 1.7, -4.2, 2.5]]) mesh(box(w, h, 0.14, 0.02), "#7d4f33", set, x, y, -2.45, 1);
mesh(box(14, 0.14, 1.25, 0.06), mat("#c98d55", 0.4), set, 0, 0.55, 0.55);
mesh(box(14, 1.5, 1.05, 0.04), "#3f7a6d", set, 0, -0.27, 0.55);
for (let x = -5.6; x <= 5.6; x += 1.4) mesh(box(1.15, 1.1, 0.06, 0.04), "#4c8d7e", set, x, -0.25, 1.08);
mesh(box(30, 0.2, 14), "#8c5d3e", set, 0, -1.1, -2, 1);

// ---------- characters
function faceTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { c, x: c.getContext("2d"), tex };
}
function paintFace(f, o) { // o: open(eyes), lx, ly, brow, angry, mouth(0..1), smile, lids, old
  const x = f.x; x.clearRect(0, 0, 512, 512); x.lineCap = "round"; x.lineJoin = "round";
  for (const [ex, side] of [[166, -1], [346, 1]]) {
    const ry = 66 * clamp(o.open, 0.04, 1.25);
    x.fillStyle = "#fff"; x.beginPath(); x.ellipse(ex, 232, 52, ry, 0, 0, 7); x.fill();
    x.save(); x.clip();
    x.fillStyle = "#4a2a1a"; x.beginPath(); x.arc(ex + o.lx * 18, 236 + o.ly * 16, 34, 0, 7); x.fill();
    x.fillStyle = "#140b06"; x.beginPath(); x.arc(ex + o.lx * 19, 236 + o.ly * 17, 20, 0, 7); x.fill();
    x.fillStyle = "#fff"; x.beginPath(); x.arc(ex + o.lx * 18 + 13, 219 + o.ly * 16, 10, 0, 7); x.fill();
    if (o.lids > 0) { x.fillStyle = o.skin; x.fillRect(ex - 60, 232 - ry - 10, 120, (2 * ry + 10) * o.lids); x.strokeStyle = "#3a2014"; x.lineWidth = 9; x.beginPath(); x.moveTo(ex - 58, 232 - ry + (2 * ry) * o.lids); x.lineTo(ex + 58, 232 - ry + (2 * ry) * o.lids); x.stroke(); }
    x.restore();
    x.strokeStyle = "#2a160c"; x.lineWidth = 10; x.beginPath(); x.ellipse(ex, 232, 53, ry + 1, 0, Math.PI * 1.08, Math.PI * 1.92); x.stroke();
    const by = 128 - o.brow * 40 - (side > 0 ? o.cock * 34 : 0);
    x.strokeStyle = o.browColor; x.lineWidth = 22; x.beginPath(); x.moveTo(ex - side * 46, by + o.angry * 26); x.quadraticCurveTo(ex, by - 20, ex + side * 46, by - o.angry * 8); x.stroke();
  }
  x.fillStyle = "rgba(235,95,80,.28)"; for (const bx of [112, 400]) { x.beginPath(); x.ellipse(bx, 322, 40, 24, 0, 0, 7); x.fill(); }
  const m = o.mouth, s = o.smile;
  if (m > 0.08) {
    x.fillStyle = "#4a140f"; x.beginPath(); x.moveTo(196 - s * 10, 368); x.quadraticCurveTo(256, 352 - s * 4, 316 + s * 10, 368); x.quadraticCurveTo(300, 376 + 92 * m, 256, 378 + 96 * m); x.quadraticCurveTo(212, 376 + 92 * m, 196 - s * 10, 368); x.fill();
    x.save(); x.clip(); x.fillStyle = "#fff"; x.fillRect(180, 340, 160, 38); x.fillStyle = "#e0736b"; x.beginPath(); x.ellipse(256, 380 + 96 * m, 48, 34 * m, 0, 0, 7); x.fill(); x.restore();
  } else {
    x.strokeStyle = "#5a2418"; x.lineWidth = 15; x.beginPath(); x.moveTo(202, 378 - s * 16); x.quadraticCurveTo(256, 378 + s * 34, 310, 378 - s * 16 - o.cock * 12); x.stroke();
  }
  f.tex.needsUpdate = true;
}

function person(o) {
  const root = new THREE.Group(); scene.add(root);
  const hips = new THREE.Group(); hips.position.y = 0.1; root.add(hips);
  const torso = mesh(new THREE.CapsuleGeometry(0.4, 0.55, 12, 32), o.shirt, hips, 0, 0.55, 0); torso.scale.set(1.08, 1, 0.74);
  if (o.apron) { const a = mesh(box(0.56, 0.8, 0.07, 0.03), "#f3ead6", hips, 0, 0.42, 0.29); a.rotation.x = -0.03; mesh(box(0.26, 0.2, 0.03, 0.01), "#e2d4b6", hips, 0, 0.3, 0.34);
    for (const sx of [-1, 1]) { const s = mesh(box(0.06, 0.45, 0.04, 0.01), "#f3ead6", hips, sx * 0.2, 0.93, 0.27); s.rotation.x = -0.32; } }
  else { const tie = mesh(box(0.1, 0.46, 0.05, 0.02), "#d9503f", hips, 0, 0.78, 0.31); tie.rotation.x = -0.16;
    for (const sx of [-1, 1]) { const l = mesh(box(0.17, 0.42, 0.05, 0.02), "#2f8a85", hips, sx * 0.15, 0.85, 0.3); l.rotation.set(-0.18, 0, sx * 0.34); const c = mesh(box(0.17, 0.11, 0.06, 0.02), "#fff6e6", hips, sx * 0.11, 1.12, 0.24); c.rotation.z = sx * 0.55; }
    const strap = mesh(box(0.08, 1.15, 0.04, 0.01), "#9a5f30", hips, -0.02, 0.68, 0.335); strap.rotation.z = 0.62; }
  mesh(cyl(0.13, 0.15, 0.2), o.skin, hips, 0, 1.22, 0);
  const head = new THREE.Group(); head.position.set(0, 1.28, 0); hips.add(head);
  const skull = new THREE.Group(); skull.position.y = 0.45; head.add(skull);
  mesh(ball(0.52, 1, 0.97, 0.94), mat(o.skin, 0.55), skull);
  const face = faceTexture();
  const cap = new THREE.SphereGeometry(0.526, 64, 48, Math.PI / 2 - 0.95, 1.9, Math.PI / 2 - 0.86, 1.72); cap.scale(1, 0.97, 0.945);
  const fm = mesh(cap, new THREE.MeshStandardMaterial({ map: face.tex, transparent: true, roughness: 0.5, depthWrite: false }), skull); fm.castShadow = false;
  mesh(ball(0.065, 1, 0.85, 1), mat(o.nose, 0.55), skull, 0, -0.06, 0.505);
  for (const sx of [-1, 1]) mesh(ball(0.12, 0.6, 1, 0.8), o.skin, skull, sx * 0.51, -0.04, 0);
  o.hair(skull);
  if (o.glasses) { const gm = mat("#d9a94a", 0.25, { metalness: 0.85 }); for (const sx of [-1, 1]) mesh(new THREE.TorusGeometry(0.145, 0.016, 12, 48), gm, skull, sx * 0.175, 0.005, 0.53); mesh(cyl(0.012, 0.012, 0.08), gm, skull, 0, 0.02, 0.54).rotation.z = Math.PI / 2; }
  // arms: shoulder -> elbow -> hand, solved every frame
  const arm = (sx) => {
    const S = V(sx * 0.42, 0.93, 0.02), up = mesh(new THREE.CapsuleGeometry(0.115, 0.34, 8, 20), o.sleeve, hips), lo = mesh(new THREE.CapsuleGeometry(0.095, 0.32, 8, 20), o.sleeve, hips);
    const hand = new THREE.Group(); hips.add(hand);
    mesh(ball(0.12, 0.95, 1.05, 0.7), o.skin, hand);
    const thumb = mesh(new THREE.CapsuleGeometry(0.037, 0.09, 6, 12), o.skin, hand, -sx * 0.1, 0.03, 0.04); thumb.rotation.z = sx * 0.8;
    const fingers = [-0.065, -0.022, 0.022, 0.065].map((fx) => mesh(new THREE.CapsuleGeometry(0.028, 0.08, 6, 10), o.skin, hand, fx, 0.13, 0));
    const place = (m, a, b) => { m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); };
    return { hand, fingers, set(target, curl = 0) {
      const T = V(...target), d = T.clone().sub(S), L = clamp(d.length(), 0.05, 0.93), dir = d.normalize();
      const pole = V(sx * 0.7, -0.6, -0.15).normalize(), side = pole.sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
      const h = Math.sqrt(Math.max(0, 0.47 * 0.47 - (L / 2) ** 2)), E = S.clone().addScaledVector(dir, L / 2).addScaledVector(side, h), H2 = S.clone().addScaledVector(dir, L);
      place(up, S, E); place(lo, E, H2); hand.position.copy(H2);
      fingers.forEach((f, i) => { f.position.y = 0.13 - curl * 0.07; f.position.z = curl * 0.05; f.rotation.x = curl * 1.5; });
    } };
  };
  return { root, hips, head, face, L: arm(-1), R: arm(1) };
}
const hairPip = (p) => { const m = mat("#4a2718", 0.75);
  const c = mesh(new THREE.SphereGeometry(0.555, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.36), m, p, 0, 0.01, -0.01); c.rotation.x = -0.28;
  for (const [x, y, z, r] of [[-0.22, 0.46, 0.2, 0.17], [0.02, 0.53, 0.22, 0.2], [0.25, 0.46, 0.17, 0.17], [0.1, 0.6, 0.02, 0.19], [-0.2, 0.55, -0.08, 0.2], [0.3, 0.42, -0.12, 0.2], [-0.36, 0.3, -0.16, 0.2], [0.02, 0.35, -0.38, 0.28], [0.36, 0.18, -0.24, 0.2], [-0.34, 0.08, -0.28, 0.22], [0.34, 0.02, -0.28, 0.2]]) mesh(ball(r), m, p, x, y, z); };
const hairOd = (p) => { const m = mat("#dcd8de", 0.8);
  const c = mesh(new THREE.SphereGeometry(0.552, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.34), m, p, 0, 0.01, -0.01); c.rotation.x = -0.34;
  mesh(ball(0.5, 1.05, 0.9, 0.7), m, p, 0, 0.1, -0.2); mesh(ball(0.26), m, p, 0, 0.68, -0.12);
  const band = mesh(new THREE.TorusGeometry(0.16, 0.05, 12, 40), "#c8503f", p, 0, 0.53, -0.1); band.rotation.x = Math.PI / 2;
  for (const sx of [-1, 1]) mesh(ball(0.045), mat("#e7b649", 0.25, { metalness: 0.8 }), p, sx * 0.53, -0.18, 0.05); };

const pip = person({ skin: "#e8a878", nose: "#d98f68", shirt: "#247672", sleeve: "#247672", hair: hairPip });
const od = person({ skin: "#8a5236", nose: "#7a4530", shirt: "#7b4670", sleeve: "#7b4670", hair: hairOd, apron: true, glasses: true });
pip.root.position.set(-1.05, -0.02, -0.28); pip.root.rotation.y = 0.32;
od.root.position.set(1.05, -0.02, -0.34); od.root.rotation.y = -0.32;

// ---------- props
const coin = new THREE.Group(); scene.add(coin);
const copper = mat("#d8813f", 0.28, { metalness: 0.9 });
const disc = mesh(cyl(0.13, 0.13, 0.032), copper, coin); disc.rotation.x = Math.PI / 2;
for (const z of [0.019, -0.019]) { mesh(new THREE.TorusGeometry(0.098, 0.009, 10, 40), copper, coin, 0, 0, z); mesh(box(0.022, 0.11, 0.008, 0.003), mat("#8d4a20", 0.4, { metalness: 0.8 }), coin, 0, 0, z); }
const cat = new THREE.Group(); scene.add(cat); cat.position.set(2.45, 0.62, 0.5);
const fur = mat("#2b2630", 0.85);
mesh(ball(0.3, 1.25, 0.8, 0.9), fur, cat, 0.05, 0.22, 0);
const chead = new THREE.Group(); cat.add(chead); chead.position.set(-0.28, 0.42, 0.12);
mesh(ball(0.2, 1.05, 0.95, 0.95), fur, chead);
for (const sx of [-1, 1]) { const ear = mesh(new THREE.ConeGeometry(0.07, 0.16, 16), fur, chead, sx * 0.12, 0.19, 0); ear.rotation.z = -sx * 0.3; }
const eyes = [-1, 1].map((sx) => mesh(ball(0.042, 1, 1.2, 0.5), mat("#f4d35e", 0.3, { emissive: "#5a4a10" }), chead, sx * 0.075, 0.03, 0.18));
const tail = mesh(new THREE.TorusGeometry(0.27, 0.05, 10, 30, Math.PI * 1.2), fur, cat, 0.42, 0.2, 0.1);

// ---------- compositing: soft background, sharp foreground, captions
const out = document.getElementById("c"), ctx = out.getContext("2d");
out.parentNode.insertBefore(renderer.domElement, null); renderer.domElement.style.display = "none";

const SHOTS = [ // start, camera from, camera to, look from, look to, background blur
  { at: 0, a: [0, 1.95, 8.2], b: [0, 1.85, 7.4], la: [0, 1.35, 0], lb: [0, 1.35, 0], blur: 3 },
  { at: 1.75, a: [0.5, 1.75, 4.5], b: [0.15, 1.72, 3.9], la: [-0.75, 1.5, 0], lb: [-0.85, 1.55, 0], blur: 11 },
  { at: 4.15, a: [-0.45, 1.75, 4.3], b: [-0.1, 1.72, 3.8], la: [0.8, 1.55, 0], lb: [0.9, 1.6, 0], blur: 11 },
  { at: 5.45, a: [0, 2.25, 7.2], b: [0, 1.9, 6.0], la: [0, 1.25, 0], lb: [0.1, 1.35, 0], blur: 5 },
  { at: 7.2, a: [-0.9, 2.0, 6.4], b: [0.5, 1.75, 4.9], la: [0, 1.4, 0], lb: [0.15, 1.5, 0], blur: 7 },
];

function caption(t, lines) {
  const i = lines.findIndex((l) => t >= l.start - 0.05 && t < l.end + 0.3); if (i < 0) return;
  const l = lines[i], all = l.text.split(" "), len = all.join("").length; let acc = 0, at = 0;
  const starts = all.map((w) => { const a = acc / len; acc += w.length; return a; });
  starts.forEach((a, k) => { if ((t - l.start) / (l.end - l.start) >= a) at = k; });
  const first = Math.floor(at / 5) * 5, words = all.slice(first, first + 5), cur = at - first;
  ctx.font = "800 82px Cap"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
  const widths = words.map((w) => ctx.measureText(w.toUpperCase() + " ").width); let x = W / 2 - widths.reduce((a, b) => a + b, 0) / 2;
  words.forEach((w, k) => { if (k > cur) return; const pop = k === cur ? 1 + 0.14 * Math.max(0, 1 - (t - l.start - (l.end - l.start) * starts[first + k]) / 0.14) : 1;
    ctx.save(); ctx.translate(x + widths[k] / 2, 990); ctx.scale(pop, pop); ctx.textAlign = "center"; ctx.lineWidth = 18; ctx.strokeStyle = "#1a0f0a";
    ctx.strokeText(w.toUpperCase(), 0, 0); ctx.fillStyle = k === cur ? "#ffd23f" : "#ffffff"; ctx.fillText(w.toUpperCase(), 0, 0); ctx.restore(); x += widths[k]; });
}

// timing.json may retime the acting: warp = [[realTime, actingTime], ...], cuts = new start time of each shot
const warp = (t, k) => { if (!k) return t; let i = 0; while (i < k.length - 2 && t >= k[i + 1][0]) i++; return k[i][1] + ((t - k[i][0]) / (k[i + 1][0] - k[i][0])) * (k[i + 1][1] - k[i][1]); };
window.cues = (T) => ({ cuts: T.cuts || SHOTS.map((s) => s.at) });
window.ready = document.fonts.load("800 80px Cap");
window.draw = (real, T) => {
  const say = (w) => ((T.mouth && T.mouth[w]) || [])[Math.round(real * 30)] || 0, t = warp(real, T.warp), cuts = T.cuts || SHOTS.map((s) => s.at);
  const blink = (list) => list.reduce((m, b) => Math.max(m, 1 - Math.abs(t - b) / 0.09), 0);
  const br = Math.sin(t * 2.4);

  // Pip: leans in, raises the coin, points to himself, throws both hands up at the deal
  const pipL = kf(t, [[0, [-0.55, 0.35, 0.3]], [1.95, [-0.35, 0.75, 0.55]], [4.3, [-0.75, 1.35, 0.35]], [5.95, [-0.8, 1.75, 0.2]]]);
  const pipR = kf(t, [[0, [0.5, 0.75, 0.55]], [1.6, [0.45, 0.9, 0.5]], [1.95, [0.68, 1.45, 0.52]], [4.3, [0.72, 1.3, 0.5]], [5.95, [0.8, 1.75, 0.2]]]);
  pip.L.set(pipL, kf(t, [[0, 0.5], [4.3, 0], [5.95, 0]])); pip.R.set(pipR, kf(t, [[0, 0.8], [5.95, 0]]));
  pip.hips.rotation.set(kf(t, [[0, 0.02], [1.8, 0.14], [4.2, 0.02], [5.95, -0.07]]), 0, kf(t, [[0, 0], [1.95, -0.04], [4.3, 0.06], [5.95, 0]]));
  pip.hips.position.y = 0.1 + kf(t, [[0, 0], [5.9, -0.08], [6.05, 0.16], [6.45, 0]], 0.25) + br * 0.008;
  pip.head.rotation.set(kf(t, [[0, 0], [1.9, -0.08], [4.3, 0.08], [5.95, -0.14]]), kf(t, [[0, 0.1], [1.95, 0.22], [5.4, 0.05]]), kf(t, [[0, 0], [1.0, 0.1], [1.95, -0.08], [4.3, 0.12], [5.95, -0.05]]));
  paintFace(pip.face, { open: kf(t, [[0, 1], [1.9, 1.12], [4.3, 0.95], [5.95, 1.2]]) * (1 - clamp(blink([0.9, 3.4, 5.2]))), lx: kf(t, [[0, 0.5], [1.95, 0.8], [5.4, 0.6]]), ly: 0,
    brow: kf(t, [[0, 0.1], [1.95, 0.6], [4.3, 0.1], [5.95, 0.9]]), angry: 0, cock: kf(t, [[0, 0], [4.3, 1], [5.95, 0]]), mouth: say("pip") || kf(t, [[0, 0], [6.05, 0.75]]), smile: kf(t, [[0, 0.6], [5.95, 1]]), lids: 0, skin: "#e8a878", browColor: "#3a1e10" });

  // Mrs. Oduya: arms folded and bored, looks, is surprised, narrows eyes, agrees with a thumb up
  const odL = kf(t, [[0, [0.2, 0.55, 0.5]], [2.7, [-0.55, 0.45, 0.4]], [4.9, [-0.4, 1.0, 0.45]], [5.95, [-0.5, 0.5, 0.45]]]);
  const odR = kf(t, [[0, [-0.2, 0.62, 0.52]], [2.7, [0.55, 0.5, 0.4]], [4.9, [0.3, 0.55, 0.55]], [5.95, [0.6, 1.4, 0.55]]]);
  od.L.set(odL, 0.4); od.R.set(odR, kf(t, [[0, 0.5], [5.95, 1]]));
  od.hips.rotation.set(kf(t, [[0, -0.03], [2.3, -0.1], [3.4, 0.06], [5.95, 0.1]]), 0, kf(t, [[0, 0], [4.4, 0.06], [5.95, -0.04]]));
  od.hips.position.y = 0.1 + Math.sin(t * 2.1 + 1) * 0.008 + kf(t, [[0, 0], [2.35, 0.09], [2.7, 0]], 0.25);
  od.head.rotation.set(kf(t, [[0, 0.12], [2.3, -0.1], [3.4, 0.12], [5.95, 0.0], [6.15, 0.18], [6.45, 0]], 0.3), kf(t, [[0, 0.05], [2.3, -0.25], [5.4, -0.1]]), kf(t, [[0, 0.06], [2.3, -0.05], [4.4, 0.14], [5.95, -0.08]]));
  paintFace(od.face, { open: kf(t, [[0, 0.85], [2.35, 1.2], [3.4, 0.7], [4.9, 0.8]]) * (1 - clamp(blink([0.5, 3.1, 6.6]))), lx: kf(t, [[0, 0], [2.3, -0.8], [5.4, -0.5]]), ly: kf(t, [[0, 0.5], [2.3, 0]]),
    brow: kf(t, [[0, -0.1], [2.35, 1], [3.4, -0.2], [4.6, 0.3], [5.95, 0.6]]), angry: kf(t, [[0, 0.3], [2.35, 0], [3.4, 0.6], [5.95, 0]]), cock: kf(t, [[0, 0], [4.6, 1], [5.95, 0.4]]), mouth: say("oduya") || kf(t, [[0, 0], [2.35, 0.45], [2.9, 0]]), smile: kf(t, [[0, -0.2], [3.4, 0], [4.9, 0.6], [5.95, 1]]), lids: kf(t, [[0, 0.3], [2.35, 0], [3.4, 0.3], [4.9, 0.22]]), skin: "#8a5236", browColor: "#cfc8d6" });

  // coin lives in Pip's hand, flips up on "double it", becomes a second coin
  scene.updateMatrixWorld(true);
  const hp = pip.R.hand.getWorldPosition(V(0, 0, 0)), flip = clamp((t - 4.9) / 0.6);
  coin.position.set(hp.x, hp.y + 0.24 + Math.sin(flip * Math.PI) * 0.55, hp.z + 0.06);
  coin.rotation.set(flip * Math.PI * 4, Math.sin(t * 2) * 0.4, 0);
  coin.scale.setScalar(1 + 0.25 * Math.max(0, 1 - Math.abs(t - 2.05) / 0.2));
  const wake = smooth((t - 2.0) / 0.25);
  eyes.forEach((e) => (e.scale.y = 0.12 + 0.88 * wake));
  chead.position.y = 0.34 + 0.1 * wake; chead.rotation.z = -0.15 * wake + Math.sin(t * 2) * 0.04;
  tail.rotation.z = -0.6 + Math.sin(t * (1.4 + wake * 3)) * 0.3;

  let k = 0; while (k < cuts.length - 1 && real >= cuts[k + 1]) k++;
  const s = SHOTS[k], end = k < cuts.length - 1 ? cuts[k + 1] : T.duration, u = smooth((real - cuts[k]) / (end - cuts[k]));
  camera.position.set(...s.a.map((a, i) => a + (s.b[i] - a) * u));
  camera.lookAt(...s.la.map((a, i) => a + (s.lb[i] - a) * u));

  renderer.setClearColor("#e9c28e", 1); camera.layers.set(1); renderer.render(scene, camera);
  ctx.filter = `blur(${s.blur}px)`; ctx.drawImage(renderer.domElement, -20, -12, W + 40, H + 24); ctx.filter = "none";
  renderer.setClearColor("#000000", 0); camera.layers.set(0); renderer.render(scene, camera); ctx.drawImage(renderer.domElement, 0, 0);
  const v = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.4, W / 2, H / 2, H * 1.1); v.addColorStop(0, "rgba(40,16,6,0)"); v.addColorStop(1, "rgba(40,16,6,.45)"); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  caption(real, T.lines);
};
