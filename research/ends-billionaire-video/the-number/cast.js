// Toy characters: primitives, painted faces, two-bone arms, legs, tears.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const mat = (color, rough = 0.62, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...extra });
export function mesh(geo, m, parent, x = 0, y = 0, z = 0, layer = 0) {
  const o = new THREE.Mesh(geo, typeof m === "string" ? mat(m) : m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; o.layers.set(layer); parent.add(o); return o;
}
export const box = (w, h, d, r = 0.06) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2));
export const ball = (r, sx = 1, sy = 1, sz = 1) => { const g = new THREE.SphereGeometry(r, 40, 28); g.scale(sx, sy, sz); return g; };
export const cyl = (a, b, h) => new THREE.CylinderGeometry(a, b, h, 32);
export const cap = (r, h) => new THREE.CapsuleGeometry(r, h, 8, 20);

export function canvasTexture(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  if (draw) draw(x, w, h);
  return { c, x, tex };
}

function paintFace(f, o) {
  const x = f.x; x.clearRect(0, 0, 512, 512); x.lineCap = "round"; x.lineJoin = "round";
  for (const [ex, side] of [[166, -1], [346, 1]]) {
    const ry = 66 * clamp(o.open, 0.04, 1.25);
    if (o.open < 0.12) { x.strokeStyle = "#2a160c"; x.lineWidth = 13; x.beginPath(); x.moveTo(ex - 44, 236); x.quadraticCurveTo(ex, 236 + (o.smile > 0.5 ? -34 : 24), ex + 44, 236); x.stroke(); }
    else {
      x.fillStyle = "#fff"; x.beginPath(); x.ellipse(ex, 232, 52, ry, 0, 0, 7); x.fill();
      x.save(); x.clip();
      x.fillStyle = o.iris; x.beginPath(); x.arc(ex + o.lx * 18, 236 + o.ly * 16, 34, 0, 7); x.fill();
      x.fillStyle = "#140b06"; x.beginPath(); x.arc(ex + o.lx * 19, 236 + o.ly * 17, o.pupil * 20, 0, 7); x.fill();
      x.fillStyle = "#fff"; x.beginPath(); x.arc(ex + o.lx * 18 + 13, 219 + o.ly * 16, 10, 0, 7); x.fill();
      if (o.wet > 0.3) { x.beginPath(); x.arc(ex + o.lx * 18 - 12, 250 + o.ly * 16, 7, 0, 7); x.fill(); }
      if (o.lids > 0) { x.fillStyle = o.skin; x.fillRect(ex - 60, 232 - ry - 10, 120, (2 * ry + 10) * o.lids); x.strokeStyle = "#3a2014"; x.lineWidth = 9; x.beginPath(); x.moveTo(ex - 58, 232 - ry + 2 * ry * o.lids); x.lineTo(ex + 58, 232 - ry + 2 * ry * o.lids); x.stroke(); }
      x.restore();
      x.strokeStyle = "#2a160c"; x.lineWidth = 10; x.beginPath(); x.ellipse(ex, 232, 53, ry + 1, 0, Math.PI * 1.08, Math.PI * 1.92); x.stroke();
    }
    const by = 128 - o.brow * 40;
    x.strokeStyle = o.browColor; x.lineWidth = 22; x.beginPath();
    x.moveTo(ex - side * 46, by + o.angry * 28 - o.worry * 32); x.quadraticCurveTo(ex, by - 18, ex + side * 46, by - o.angry * 8 + o.worry * 12); x.stroke();
  }
  x.fillStyle = "rgba(235,95,80,.28)"; for (const bx of [112, 400]) { x.beginPath(); x.ellipse(bx, 322, 40, 24, 0, 0, 7); x.fill(); }
  const m = o.mouth, s = o.smile;
  if (m > 0.08) {
    x.fillStyle = "#4a140f"; x.beginPath(); x.moveTo(196 - s * 10, 368); x.quadraticCurveTo(256, 352 - s * 4, 316 + s * 10, 368); x.quadraticCurveTo(300, 376 + 92 * m, 256, 378 + 96 * m); x.quadraticCurveTo(212, 376 + 92 * m, 196 - s * 10, 368); x.fill();
    x.save(); x.clip(); x.fillStyle = "#fff"; x.fillRect(180, 340, 160, 38); x.fillStyle = "#e0736b"; x.beginPath(); x.ellipse(256, 380 + 96 * m, 48, 34 * m, 0, 0, 7); x.fill(); x.restore();
  } else {
    x.strokeStyle = "#5a2418"; x.lineWidth = 15; x.beginPath(); x.moveTo(202, 378 - s * 16); x.quadraticCurveTo(256, 378 + s * 34, 310, 378 - s * 16); x.stroke();
  }
  f.tex.needsUpdate = true;
}

const HAIR = {
  messy(p, c) { const m = mat(c, 0.75); const cp = mesh(new THREE.SphereGeometry(0.555, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.36), m, p, 0, 0.01, -0.01); cp.rotation.x = -0.28;
    for (const [x, y, z, r] of [[-0.22, 0.46, 0.2, 0.17], [0.02, 0.53, 0.22, 0.2], [0.25, 0.46, 0.17, 0.17], [0.1, 0.6, 0.02, 0.19], [-0.2, 0.55, -0.08, 0.2], [0.3, 0.42, -0.12, 0.2], [-0.36, 0.3, -0.16, 0.2], [0.02, 0.35, -0.38, 0.28], [0.36, 0.18, -0.24, 0.2], [-0.34, 0.08, -0.28, 0.22], [0.34, 0.02, -0.28, 0.2]]) mesh(ball(r), m, p, x, y, z); },
  long(p, c) { const m = mat(c, 0.6); const cp = mesh(new THREE.SphereGeometry(0.556, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.35), m, p, 0, 0.01, -0.01); cp.rotation.x = -0.34;
    mesh(ball(0.52, 1.08, 1.02, 0.72), m, p, 0, 0.02, -0.22);
    for (const sx of [-1, 1]) { const l = mesh(cap(0.17, 0.5), m, p, sx * 0.47, -0.22, -0.14); l.rotation.z = sx * 0.12; mesh(ball(0.2), m, p, sx * 0.4, 0.3, 0.06); }
    const sw = mesh(ball(0.24, 1.5, 0.6, 0.8), m, p, 0.14, 0.44, 0.26); sw.rotation.z = -0.35; },
  puff(p, c) { const m = mat(c, 0.95); mesh(ball(0.5, 1.12, 0.85, 0.95), m, p, 0, 0.34, -0.1); for (let i = 0; i < 11; i++) { const a = (i / 11) * Math.PI * 2; mesh(ball(0.19), m, p, Math.cos(a) * 0.43, 0.38 + Math.sin(a * 2) * 0.03, Math.sin(a) * 0.3 - 0.1); } },
  capHat(p, c) { const m = mat(c, 0.7); const dome = mesh(new THREE.SphereGeometry(0.56, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.36), m, p, 0, 0.02, -0.02); dome.rotation.x = -0.18;
    mesh(box(0.55, 0.06, 0.34, 0.02), m, p, 0, 0.33, 0.55).rotation.x = 0.1; mesh(ball(0.07), "#e8c14a", p, 0, 0.45, 0.4); mesh(ball(0.45, 1.05, 0.7, 0.6), mat("#5b4636", 0.9), p, 0, -0.02, -0.28); },
  bald(p, c) { const m = mat(c, 0.8); for (const sx of [-1, 1]) mesh(ball(0.2, 0.7, 1, 1), m, p, sx * 0.47, 0.08, -0.12); mesh(ball(0.3, 1.5, 0.7, 0.6), m, p, 0, -0.02, -0.36); },
};

export function person(scene, o) {
  const root = new THREE.Group(); scene.add(root);
  const hips = new THREE.Group(); hips.position.y = 0.1; root.add(hips);
  const torso = mesh(new THREE.CapsuleGeometry(0.4, 0.55, 12, 32), o.shirt, hips, 0, 0.55, 0); torso.scale.set(1.08, 1, 0.74);
  o.extra?.(hips);
  const legs = [-1, 1].map((sx) => { const g = new THREE.Group(); g.position.set(sx * 0.19, 0.18, 0); root.add(g); mesh(cap(0.15, 0.78), o.pants, g, 0, -0.56, 0); mesh(box(0.3, 0.17, 0.46, 0.08), o.shoes || "#f1ece4", g, 0, -1.18, 0.08); return g; });
  mesh(cyl(0.13, 0.15, 0.2), o.skin, hips, 0, 1.22, 0);
  const head = new THREE.Group(); head.position.set(0, 1.28, 0); hips.add(head);
  const skull = new THREE.Group(); skull.position.y = 0.45; head.add(skull);
  mesh(ball(0.52, 1, 0.97, 0.94), mat(o.skin, 0.55), skull);
  const face = canvasTexture(512, 512);
  const fg = new THREE.SphereGeometry(0.526, 56, 40, Math.PI / 2 - 0.95, 1.9, Math.PI / 2 - 0.86, 1.72); fg.scale(1, 0.97, 0.945);
  mesh(fg, new THREE.MeshStandardMaterial({ map: face.tex, transparent: true, roughness: 0.5, depthWrite: false }), skull).castShadow = false;
  mesh(ball(0.065, 1, 0.85, 1), mat(o.nose, 0.55), skull, 0, -0.06, 0.505);
  for (const sx of [-1, 1]) mesh(ball(0.12, 0.6, 1, 0.8), o.skin, skull, sx * 0.51, -0.04, 0);
  HAIR[o.hair](skull, o.hairColor);
  o.onHead?.(skull);
  const tears = [-1, 1].map((sx) => mesh(ball(0.035, 0.8, 1.4, 0.8), mat("#bfe6ff", 0.05, { emissive: "#3a6f99", transparent: true, opacity: 0.92 }), skull, sx * 0.2, -0.1, 0.5));
  const arm = (sx) => {
    const S = V(sx * 0.42, 0.93, 0.02), up = mesh(cap(0.115, 0.34), o.sleeve, hips), lo = mesh(cap(0.095, 0.32), o.sleeve, hips);
    const hand = new THREE.Group(); hips.add(hand);
    mesh(ball(0.12, 0.95, 1.05, 0.7), o.skin, hand);
    mesh(cap(0.037, 0.09), o.skin, hand, -sx * 0.1, 0.03, 0.04).rotation.z = sx * 0.8;
    const fingers = [-0.065, -0.022, 0.022, 0.065].map((fx) => mesh(cap(0.028, 0.08), o.skin, hand, fx, 0.13, 0));
    const place = (m, a, b) => { m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); };
    return { hand, set(target, curl) {
      const T = V(...target), d = T.clone().sub(S), L = clamp(d.length(), 0.08, 0.93), dir = d.normalize();
      const pole = V(sx * 0.7, -0.6, -0.15).normalize(), side = pole.sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
      const h = Math.sqrt(Math.max(0, 0.47 * 0.47 - (L / 2) ** 2)), E = S.clone().addScaledVector(dir, L / 2).addScaledVector(side, h), H2 = S.clone().addScaledVector(dir, L);
      place(up, S, E); place(lo, E, H2); hand.position.copy(H2);
      fingers.forEach((f) => { f.position.y = 0.13 - curl * 0.07; f.position.z = curl * 0.05; f.rotation.x = curl * 1.5; });
    } };
  };
  const L = arm(-1), R = arm(1);
  return { root, hips, head, legs, L, R, tears, paint: (p) => paintFace(face, { iris: o.iris || "#4a2a1a", skin: o.skin, browColor: o.browColor, ...p }) };
}

export function makeCast(scene) {
  const hood = (c) => (h) => { const hd = mesh(new THREE.TorusGeometry(0.26, 0.1, 12, 32), c, h, 0, 1.12, -0.04); hd.rotation.x = Math.PI / 2 - 0.35; mesh(box(0.42, 0.22, 0.06, 0.03), c, h, 0, 0.32, 0.3);
    for (const sx of [-1, 1]) mesh(cyl(0.012, 0.012, 0.3), "#f2eee6", h, sx * 0.09, 0.9, 0.33).rotation.x = -0.15; };
  const cardigan = (h) => { for (const sx of [-1, 1]) { const l = mesh(box(0.12, 0.8, 0.05, 0.02), "#f4ead8", h, sx * 0.07, 0.62, 0.3); l.rotation.z = -sx * 0.06; l.rotation.x = -0.05; } for (const y of [0.45, 0.65, 0.85]) mesh(ball(0.03), "#8a5a2a", h, 0.17, y, 0.33); };
  const coat = (h) => { mesh(box(0.14, 0.8, 0.05, 0.02), "#6fb3b0", h, 0, 0.62, 0.3); for (const sx of [-1, 1]) mesh(box(0.13, 0.5, 0.05, 0.02), "#dfe7ea", h, sx * 0.15, 0.85, 0.32).rotation.z = sx * 0.3; };
  const vest = (h) => { mesh(box(0.1, 0.46, 0.05, 0.02), "#222a3a", h, 0, 0.78, 0.31).rotation.x = -0.14; mesh(box(0.16, 0.11, 0.04, 0.02), "#e8c14a", h, -0.24, 0.85, 0.3); };
  return {
    leo: person(scene, { skin: "#e9ab7c", nose: "#d98f68", shirt: "#2f6f9e", sleeve: "#2f6f9e", pants: "#394256", hair: "messy", hairColor: "#4a2718", browColor: "#3a1e10", extra: hood("#285f88") }),
    mum: person(scene, { skin: "#efbb92", nose: "#dd9c78", shirt: "#d9973c", sleeve: "#d9973c", pants: "#4d6285", shoes: "#b4584a", hair: "long", hairColor: "#8a3f22", browColor: "#6a2c16", iris: "#3e5c3a", extra: cardigan }),
    sam: person(scene, { skin: "#8a5236", nose: "#7a4530", shirt: "#d8603f", sleeve: "#d8603f", pants: "#2e3440", hair: "puff", hairColor: "#1c1410", browColor: "#140c08", extra: hood("#c25235") }),
    driver: person(scene, { skin: "#d99a6c", nose: "#c4805a", shirt: "#3d5a80", sleeve: "#3d5a80", pants: "#263147", shoes: "#222", hair: "capHat", hairColor: "#2b3f5c", browColor: "#4a3426", extra: vest, onHead: (s) => mesh(cap(0.055, 0.22), "#5b4636", s, 0, -0.15, 0.49).rotation.z = Math.PI / 2 }),
    dentist: person(scene, { skin: "#f0c4a0", nose: "#dea584", shirt: "#eef3f5", sleeve: "#eef3f5", pants: "#6fb3b0", hair: "bald", hairColor: "#9a9aa4", browColor: "#77777f", extra: coat }),
  };
}

// Hand targets are in hip space: shoulders sit at (±0.42, 0.93). [left, right, curl]
export const POSE = {
  idle: [[-0.58, 0.14, 0.12], [0.58, 0.14, 0.12], 0.3],
  front: [[-0.3, 0.45, 0.5], [0.3, 0.45, 0.5], 0.4],
  explain: [[-0.55, 0.3, 0.25], [0.75, 0.95, 0.55], 0],
  point: [[-0.55, 0.25, 0.2], [0.42, 1.28, 0.8], 0.8],
  up: [[-0.8, 1.72, 0.2], [0.8, 1.72, 0.2], 0],
  shrug: [[-0.92, 0.82, 0.32], [0.92, 0.82, 0.32], 0],
  wave: [[-0.56, 0.15, 0.12], [0.86, 1.55, 0.3], 0],
  head: [[-0.6, 1.66, 0.28], [0.6, 1.66, 0.28], 0.2],
  face: [[-0.2, 1.4, 0.64], [0.2, 1.4, 0.64], 0],
  cross: [[0.22, 0.62, 0.48], [-0.22, 0.54, 0.5], 0.5],
  chin: [[0.1, 0.55, 0.5], [0.1, 1.2, 0.58], 0.6],
  hold: [[-0.27, 0.66, 0.66], [0.27, 0.66, 0.66], 0.5],
  phone: [[-0.55, 0.2, 0.15], [0.56, 1.66, 0.24], 0.6],
  clasp: [[-0.06, 0.55, 0.5], [0.06, 0.55, 0.5], 0.7],
  hug: [[-0.52, 0.85, 0.72], [0.52, 0.85, 0.72], 0.2],
};
export const EMO = {
  calm: { open: 1, brow: 0.1, angry: 0, worry: 0, smile: 0.4, mouth: 0, lids: 0, pupil: 1, wet: 0 },
  happy: { open: 1.02, brow: 0.45, angry: 0, worry: 0, smile: 1, mouth: 0, lids: 0, pupil: 1.1, wet: 0 },
  joy: { open: 0.06, brow: 0.5, angry: 0, worry: 0, smile: 1, mouth: 0.3, lids: 0, pupil: 1, wet: 0 },
  shock: { open: 1.17, brow: 0.75, angry: 0, worry: 0.5, smile: -0.25, mouth: 0.25, lids: 0, pupil: 0.8, wet: 0 },
  worry: { open: 1.05, brow: 0.3, angry: 0, worry: 1, smile: -0.5, mouth: 0, lids: 0, pupil: 0.9, wet: 0 },
  sad: { open: 0.85, brow: 0, angry: 0, worry: 1, smile: -0.7, mouth: 0, lids: 0.25, pupil: 1.1, wet: 1 },
  cry: { open: 0.75, brow: 0.1, angry: 0, worry: 1.2, smile: -0.4, mouth: 0, lids: 0.3, pupil: 1.2, wet: 1, tears: 1 },
  tearsmile: { open: 0.85, brow: 0.3, angry: 0, worry: 0.8, smile: 0.8, mouth: 0, lids: 0.15, pupil: 1.2, wet: 1, tears: 1 },
  flat: { open: 0.95, brow: -0.1, angry: 0.1, worry: 0, smile: -0.1, mouth: 0, lids: 0.3, pupil: 1, wet: 0 },
  firm: { open: 0.95, brow: -0.1, angry: 0.7, worry: 0, smile: -0.2, mouth: 0, lids: 0.12, pupil: 1, wet: 0 },
  sleepy: { open: 0.7, brow: 0, angry: 0, worry: 0, smile: 0.2, mouth: 0, lids: 0.45, pupil: 1, wet: 0 },
  shut: { open: 0.05, brow: -0.1, angry: 0, worry: 0.8, smile: -0.4, mouth: 0, lids: 0, pupil: 1, wet: 0 },
};
