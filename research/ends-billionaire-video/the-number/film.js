// "The Number": shot list, acting, floating numbers, camera, captions. window.draw(t, T) renders any instant.
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { makeCast, POSE, EMO, V, clamp, canvasTexture } from "./cast.js";
import { makeSets } from "./sets.js";

const W = 1920, H = 1080;
const smooth = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const spring = (u) => u <= 0 ? 0 : u >= 1.4 ? 1 : 1 - Math.exp(-6 * u) * Math.cos(9 * u);
const lerp = (a, b, u) => a + (b - a) * u;
const lerpA = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
const hemi = new THREE.HemisphereLight("#fff", "#000", 1); hemi.layers.enableAll(); scene.add(hemi);
const sun = new THREE.DirectionalLight("#fff", 2); sun.position.set(-4, 6, 5); sun.castShadow = true; sun.layers.enableAll();
sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 5; sun.shadow.bias = -0.0005; Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); scene.add(sun);
const rim = new THREE.DirectionalLight("#9fd0ff", 1.3); rim.position.set(5, 3, -3); rim.layers.enableAll(); scene.add(rim);
let cast, sets, tags;

// ---------- floating numbers
function makeTag() {
  const t = canvasTexture(768, 384), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t.tex, transparent: true, depthTest: false, toneMapped: false }));
  s.renderOrder = 10; s.visible = false; scene.add(s); let last = "";
  return { s, set(text, color) {
    if (last === text + color) return; last = text + color; const x = t.x; x.clearRect(0, 0, 768, 384); x.textAlign = "center"; x.textBaseline = "middle"; x.font = "900 230px Cap"; x.lineJoin = "round";
    x.shadowColor = color; x.shadowBlur = 55; x.fillStyle = color; x.fillText(text, 384, 200); x.fillText(text, 384, 200); x.shadowBlur = 0; x.lineWidth = 20; x.strokeStyle = "#1c1208"; x.strokeText(text, 384, 200); x.fillStyle = color; x.fillText(text, 384, 200); t.tex.needsUpdate = true; } };
}
const GOLD = "#ffd23f", RED = "#ff5a4a", GREEN = "#6cf09a";

// ---------- shots. at = [lineId, fraction of that line]. who: [x, z, turn, pose, emotion, extra]
const cam = (p, t, q = p, u = t, blur = 6) => ({ p, q, t, u, blur });
const WIDE = cam([0, 2.0, 9.2], [0, 1.05, 0], [0, 1.9, 8.3], [0, 1.1, 0], 2.5);
const TWO = cam([0, 2.05, 7.2], [0, 1.45, 0], [0, 1.95, 6.5], [0, 1.5, 0], 6);
const on = (x, d = 4.2, y = 1.85, side = 0.35) => cam([x + side, y + 0.12, d + 0.4], [x, y, 0], [x + side * 0.4, y + 0.05, d - 0.1], [x, y + 0.04, 0], 10);
const tagCam = (x, d = 5.4) => cam([x, 2.1, d + 0.5], [x, 2.2, 0], [x, 2.15, d - 0.3], [x, 2.3, 0], 9);
const L = (x, turn, pose, emo, ex = {}) => [x, -0.1, turn, pose, emo, ex];

// sfx per shot: "line word" -> [[file, seconds after the cut, gain, length]]
const SFX = {
  "a1 0": [["ceramic-dishes-handling-01", 0.1, 0.16, 1.6]], "d1 0": [["door-close-01", 0.2, 0.3, 1]], "d3 0": [["door-knock-01", -0.55, 0.45, 0.9]], "d4 0": [["ceramic-dishes-handling-01", 1.5, 0.22, 0.7]],
  "f1 5": [["paper-fabric-card-flip-06", 0.05, 0.4, 0.8]], "f2 3": [["paper-fabric-card-flip-06", 0.05, 0.25, 0.8]], "h1 0": [["sack-drop-01", 0.1, 0.3, 0.8]], "i1 5": [["office-ringtone-01", 0.05, 0.14, 0.9]],
  "i2 0": [["office-ringtone-01", -0.3, 0.12, 0.6]], "i4 0": [["door-open-01", -0.35, 0.3, 0.9]], "c1 0": [["door-creak-01", 1.0, 0.16, 0.8]], "e3 0": [["paper-fabric-card-flip-06", 0.05, 0.3, 0.6]], "j1 10": [["single-harp-pluck-01", 0, 0.4, 1.5]],
};
const SHOTS = [
  // the hook
  { at: ["a1", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.5, "front", "sleepy"), mum: L(1.15, -0.4, "hold", "happy") }, cam: TWO },
  { at: ["a1", 7], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.5, "front", "shock"), mum: L(1.15, -0.4, "hold", "happy") }, num: { mum: ["11", GOLD] }, cam: tagCam(1.15) },
  { at: ["a2", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.5, "front", "shock"), mum: L(1.15, -0.4, "hold", "happy") }, num: { mum: ["11", GOLD] }, cam: cam([1.15, 2.35, 5.9], [1.15, 2.25, 0], [1.15, 2.35, 4.9], [1.15, 2.3, 0], 12) },
  { at: ["a3", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.5, "front", "shock"), mum: L(1.15, -0.45, "explain", "happy") }, num: { mum: ["11", GOLD] }, cam: on(1.15, 5.2, 2, -0.6) },
  { at: ["a4", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.2, 0.6, "point", "worry"), mum: L(1.15, -0.45, "hold", "calm") }, num: { mum: ["11", GOLD] }, cam: on(-1.2, 4.6, 1.75, 0.7) },
  { at: ["a5", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.5, "front", "flat"), mum: L(1.15, -0.45, "head", "flat") }, num: { mum: ["11", GOLD] }, cam: TWO },
  { at: ["b1", 0], set: "kitchen", props: ["table"], who: { leo: L(-1.25, 0.2, "front", "worry", { look: [0, 0] }), mum: L(1.3, -1.2, "hold", "calm") }, num: { mum: ["11", GOLD] }, cam: on(-1.25, 4.3, 1.85, 0.2) },
  { at: ["b2", 0], set: "street", who: { sam: L(0.6, -0.25, "wave", "happy"), leo: L(-1.3, 0.6, "idle", "worry") }, cam: TWO },
  { at: ["b2", 4], set: "street", who: { sam: L(0.6, -0.25, "wave", "happy"), leo: L(-1.3, 0.6, "idle", "worry") }, num: { sam: ["4,012", GREEN] }, cam: TWO },
  { at: ["b3", 0], set: "street", who: { driver: L(0.9, -0.35, "wave", "flat"), leo: L(-1.3, 0.6, "idle", "worry") }, cam: cam([0.5, 2.2, 6], [0.5, 1.8, 0], [0.9, 2.15, 5.2], [0.8, 1.9, 0], 8) },
  { at: ["b3", 3], set: "street", who: { driver: L(0.9, -0.35, "wave", "flat"), leo: L(-1.3, 0.6, "idle", "worry") }, num: { driver: ["1", GOLD] }, cam: cam([0.5, 2.2, 6], [0.5, 1.8, 0], [0.9, 2.15, 5.2], [0.8, 1.9, 0], 8) },
  { at: ["b4", 0], set: "clinic", who: { dentist: L(0, 0, "wave", "joy"), leo: L(-2.1, 0.7, "idle", "flat") }, cam: cam([-0.3, 2.2, 7], [-0.2, 1.75, 0], [0, 2.15, 5.8], [0, 1.85, 0], 8) },
  { at: ["b4", 2], set: "clinic", who: { dentist: L(0, 0, "wave", "joy"), leo: L(-2.1, 0.7, "idle", "flat") }, num: { dentist: ["38", GOLD] }, cam: cam([-0.3, 2.2, 7], [-0.2, 1.75, 0], [0, 2.15, 5.8], [0, 1.85, 0], 8) },
  // ten
  { at: ["c1", 0], set: "kitchen", who: { leo: L(-0.6, -1.3, "idle", "calm", { walk: 2.6 }), mum: L(2, -0.4, "front", "calm") }, num: { mum: ["11", GOLD] }, cam: WIDE },
  { at: ["c1", 7], set: "kitchen", who: { leo: L(-1.1, 0.7, "idle", "calm", { walk: -2.6 }), mum: L(1.4, -0.4, "wave", "happy") }, num: { mum: ["11", GOLD] }, cam: WIDE },
  { at: ["c2", 0], set: "kitchen", who: { leo: L(-1.3, 0.6, "idle", "shock"), mum: L(1.2, -0.3, "wave", "happy") }, num: { mum: ["10", RED] }, cam: cam([1.2, 2.35, 6.0], [1.2, 2.2, 0], [1.2, 2.35, 4.5], [1.2, 2.3, 0], 13) },
  { at: ["c3", 0], set: "void", who: { leo: L(0, 0, "idle", "worry") }, num: { leo: null }, cam: on(0, 5.2, 1.75, 0) },
  { at: ["c4", 0], set: "void", who: { mum: L(1.1, -0.3, "wave", "happy"), leo: L(-1.2, 0.45, "idle", "sad") }, num: { mum: ["10", GOLD] }, cam: TWO },
  { at: ["c5", 0], set: "kitchen", who: { leo: L(0, 0, "front", "shock") }, cam: cam([0, 2.0, 5.6], [0, 1.75, 0], [0, 1.95, 4.0], [0, 1.85, 0], 11) },
  { at: ["c5", 5], set: "kitchen", who: { leo: L(0, 0, "front", "sad") }, cam: cam([0, 1.9, 3.4], [0, 1.85, 0], [0, 1.88, 3.1], [0, 1.86, 0], 13) },
  // hiding
  { at: ["d1", 0], set: "hall", who: { leo: L(0.2, -0.9, "idle", "firm"), mum: L(2.4, -0.7, "front", "worry") }, num: { mum: ["10", GOLD] }, cam: TWO },
  { at: ["d1", 7], set: "bedroom", who: { leo: L(0, 0, "face", "shut") }, cam: on(0, 5, 1.7, -0.5) },
  { at: ["d2", 0], set: "bedroom", who: { leo: L(-0.2, 0.2, "hold", "sad", { look: [0, 0.9] }) }, cam: cam([1.6, 2.3, 6.6], [0, 1.2, 0], [0.8, 2.1, 5.8], [0, 1.25, 0], 5) },
  { at: ["d2", 5], set: "hall", who: { leo: L(-0.4, 1.4, "idle", "sad", { walk: -2.8 }) }, cam: cam([0.6, 1.9, 8], [0, 0.8, 0], [0.4, 1.85, 7.2], [0.1, 0.9, 0], 4) },
  { at: ["d2", 10], set: "bedroom", who: { leo: L(0, 0, "cross", "sad", { sit: 0.4 }) }, cam: cam([-1.5, 1.7, 7.5], [0, 0.9, 0], [-0.8, 1.6, 8.6], [0, 1.0, 0], 2) },
  { at: ["d3", 0], set: "hall", props: ["plate"], who: { mum: L(0.55, -0.65, "hold", "worry", { plate: 1 }) }, num: { mum: ["10", GOLD] }, cam: on(0.55, 5.8, 1.5, 0.9) },
  { at: ["d4", 0], set: "hall", props: ["plate"], who: { mum: L(0.65, -0.55, "hold", "sad", { look: [-0.9, 0.7], plate: 1, down: 4 }) }, num: { mum: ["10", GOLD] }, cam: cam([1.4, 2.0, 8.4], [0, 0.5, 0], [1.1, 1.9, 7.6], [0, 0.55, 0], 4) },
  { at: ["d5", 0], set: "bedroom", who: { leo: L(0, 0.1, "clasp", "flat") }, num: { leo: ["DAY 5", "#9fd0ff"] }, cam: on(0, 5.6, 2.1, 0.4) },
  // the doctor
  { at: ["e1", 0], set: "kitchen", who: { leo: L(-0.75, 0.9, "clasp", "sad"), mum: L(0.95, -0.7, "shrug", "shock") }, num: { mum: ["10", RED] }, cam: TWO },
  { at: ["e1", 5], set: "kitchen", who: { leo: L(-0.6, 0.9, "explain", "worry"), mum: L(0.95, -0.7, "front", "worry") }, num: { mum: ["10", RED] }, cam: on(-0.6, 4.6, 1.85, 0.8) },
  { at: ["e2", 0], set: "clinic", who: { mum: L(0.8, -0.35, "shrug", "worry"), leo: L(-1.3, 0.6, "cross", "worry"), dentist: [2.8, -0.9, -0.5, "hold", "happy", {}] }, num: { mum: ["10", GOLD] }, cam: TWO },
  { at: ["e2", 6], set: "clinic", who: { mum: L(0.8, -0.5, "explain", "worry"), leo: L(-1.3, 0.6, "cross", "worry") }, num: { mum: ["10", GOLD] }, cam: on(0.8, 4.8, 1.95, -0.6) },
  { at: ["e3", 0], set: "clinic", props: ["report"], who: { leo: L(-1.6, 0.6, "idle", "shock"), mum: L(1.6, -0.5, "cross", "happy") }, cam: cam([0, 1.75, 5.6], [0, 1.55, 0], [0, 1.62, 4.6], [0, 1.55, 0], 9) },
  { at: ["e3", 5], set: "clinic", who: { mum: L(0, 0, "shrug", "happy") }, num: { mum: ["10", GOLD] }, cam: cam([0, 2.1, 7], [0, 1.6, 0], [0, 2.1, 6.2], [0, 1.7, 0], 8) },
  { at: ["e4", 0], set: "void", who: { leo: L(0, 0, "chin", "worry", { look: [0.5, -0.7] }) }, cam: cam([0.8, 2.0, 4.6], [0, 1.85, 0], [0.2, 1.95, 3.5], [0, 1.9, 0], 12) },
  // the fridge
  { at: ["f1", 0], set: "kitchen", who: { leo: L(0.9, 2.5, "idle", "calm") }, cam: cam([0, 2.1, 7.6], [1.4, 1.5, 0], [1.4, 2.0, 6.2], [2.4, 1.6, -1], 4) },
  { at: ["f1", 5], set: "fridge", who: {}, cam: cam([0, 1.55, 7], [0, 1.45, -0.6], [0, 1.55, 5.6], [0, 1.5, -0.6], 3) },
  { at: ["f2", 3], set: "fridge", who: {}, cam: cam([0.5, 0.9, 5.2], [0.5, 1.0, -0.6], [0.9, 0.55, 3.6], [1.0, 0.5, -0.6], 3) },
  { at: ["f2", 9], set: "kitchen", who: { leo: L(0, 0, "idle", "shock") }, cam: on(0, 4.6, 1.85, -0.3) },
  { at: ["f3", 0], set: "kitchen", who: { leo: L(-0.4, 0.15, "idle", "calm"), mum: [1.9, -1.4, 0.3, "hold", "calm", {}] }, cam: cam([-0.4, 2.0, 5.6], [-0.3, 1.6, 0], [-0.6, 1.95, 4.4], [-0.4, 1.75, 0], 11) },
  { at: ["f3", 4], set: "kitchen", who: { leo: L(-0.4, 0.15, "idle", "sad"), mum: [1.9, -1.4, 0.3, "hold", "calm", {}] }, cam: on(-0.4, 3.6, 1.85, 0) },
  // the arithmetic
  { at: ["g1", 0], set: "porch", who: { leo: L(-1.1, 0.7, "wave", "happy", { walk: -2 }), mum: L(1.1, -0.6, "wave", "happy") }, num: { mum: ["9", GOLD] }, cam: WIDE },
  { at: ["g1", 1], set: "porch", who: { leo: L(-1.0, 0.7, "hug", "happy"), mum: L(0.5, -0.8, "hug", "joy") }, num: { mum: ["8", GOLD] }, cam: TWO },
  { at: ["g2", 0], set: "porch", who: { mum: L(1.0, -0.2, "wave", "happy") }, num: { mum: ["6", GOLD] }, cam: on(1.0, 6.4, 2.0, -0.4) },
  { at: ["g2", 4], set: "porch", who: { mum: L(1.0, -0.2, "clasp", "calm") }, num: { mum: ["4", GOLD] }, cam: cam([0.2, 2.2, 8], [0.6, 1.4, 0], [0.4, 2.2, 8.8], [0.6, 1.4, 0], 4) },
  { at: ["g2", 6], set: "void", who: { mum: L(0.4, -0.1, "clasp", "sad") }, num: { mum: ["2", RED] }, cam: tagCam(0.4, 6) },
  { at: ["g3", 0], set: "void", who: { leo: L(-1.0, 0.3, "idle", "sad"), mum: [1.6, -1.6, -0.2, "clasp", "calm", {}] }, num: { mum: ["10", GOLD] }, cam: cam([-0.8, 2.0, 5.4], [-0.3, 1.7, 0], [-1.0, 1.95, 4.6], [-0.5, 1.8, 0], 9) },
  { at: ["g4", 0], set: "void", who: { leo: L(0, 0, "idle", "cry", { look: [0, 0.6] }) }, cam: cam([0, 1.85, 4.6], [0, 1.82, 0], [0, 1.85, 3.2], [0, 1.86, 0], 12) },
  // Sunday
  { at: ["h1", 0], set: "porch", props: ["suitcase"], who: { leo: L(-0.85, 0.75, "idle", "sad"), mum: L(0.95, -0.7, "clasp", "happy") }, num: { mum: ["10", GOLD] }, cam: TWO },
  { at: ["h1", 7], set: "porch", props: ["suitcase"], who: { leo: L(-0.85, 0.75, "clasp", "worry"), mum: L(0.95, -0.7, "clasp", "calm") }, num: { mum: ["10", GOLD] }, cam: on(-0.85, 4.4, 1.85, 0.8) },
  { at: ["h2", 0], set: "porch", props: ["suitcase"], who: { leo: L(-0.85, 0.75, "idle", "worry"), mum: L(0.95, -0.7, "chin", "calm", { look: [0.6, -0.6] }) }, num: { mum: ["10", GOLD] }, cam: on(0.95, 4.6, 1.95, -0.8) },
  { at: ["h3", 0], set: "porch", props: ["suitcase"], who: { leo: L(-0.85, 0.75, "idle", "calm"), mum: L(0.95, -0.7, "wave", "joy") }, num: { mum: ["10", GOLD] }, cam: TWO },
  { at: ["h4", 0], set: "porch", who: { mum: L(0.4, -0.25, "clasp", "tearsmile", { look: [-0.8, 0.2] }) }, num: { mum: ["10", GOLD] }, cam: cam([0.6, 1.95, 4.4], [0.4, 1.9, 0], [0.45, 1.9, 3.3], [0.4, 1.92, 0], 12) },
  // the rule
  { at: ["i1", 0], set: "dorm", who: { leo: L(-0.3, 0.25, "chin", "firm") }, cam: on(-0.3, 5.4, 1.75, 0.6) },
  { at: ["i1", 5], set: "dorm", who: { leo: L(-0.3, 0.25, "phone", "happy", { phone: 1 }) }, cam: on(-0.3, 4.4, 1.85, -0.4) },
  { at: ["i2", 0], set: "kitchen", who: { mum: L(0, -0.15, "phone", "tearsmile", { phone: 1 }) }, num: { mum: ["10", GOLD] }, cam: on(0, 5, 2.0, 0.5) },
  { at: ["i2", 4], set: "kitchen", who: { mum: L(0.3, -0.2, "phone", "happy", { phone: 1 }), sam: L(-1.9, 0.6, "wave", "joy"), driver: L(2.3, -0.6, "wave", "happy") }, num: { mum: ["10", GOLD] }, cam: WIDE },
  { at: ["i3", 0], set: "porch", props: ["suitcase"], who: { leo: L(-1.0, 0.6, "wave", "happy", { walk: -3 }) }, cam: cam([0, 2.0, 8.6], [-0.8, 1.2, 0], [-0.6, 1.95, 7], [-1, 1.4, 0], 3) },
  { at: ["i4", 0], set: "porch", who: { mum: L(0.5, -0.4, "front", "shock", { jump: 0.4 }), leo: L(-1.3, 0.7, "shrug", "happy") }, num: { mum: ["10", GOLD] }, cam: TWO },
  // it goes up
  { at: ["j1", 0], set: "porch", who: { mum: L(0.55, -0.7, "hug", "tearsmile"), leo: L(-0.55, 0.7, "hug", "tearsmile") }, num: { mum: ["10", GOLD] }, cam: cam([0, 2.3, 7.6], [0, 1.8, 0], [0, 2.35, 6.2], [0, 2.0, 0], 8) },
  { at: ["j1", 10], set: "porch", who: { mum: L(0.55, -0.7, "hug", "tearsmile"), leo: L(-0.55, 0.7, "hug", "tearsmile") }, num: { mum: ["11", GREEN] }, cam: tagCam(0.55, 6.2) },
  { at: ["j2", 0], set: "porch", who: { mum: L(0.55, -0.7, "hug", "joy"), leo: L(-0.55, 0.7, "hug", "joy") }, num: { mum: ["12", GREEN] }, cam: cam([0, 2.4, 6.4], [0, 2.1, 0], [0, 2.5, 6], [0, 2.2, 0], 8) },
  { at: ["j2", 1], set: "kitchen", props: ["table"], who: { mum: L(1.15, -0.4, "up", "joy"), leo: L(-1.25, 0.45, "explain", "joy"), sam: [-2.9, -0.7, 0.5, "wave", "happy", {}] }, num: { mum: ["40", GREEN] }, cam: WIDE },
  { at: ["j2", 2], set: "dorm", who: { mum: L(0.7, -0.35, "wave", "joy"), leo: L(-0.9, 0.45, "explain", "joy") }, num: { mum: ["200", GREEN] }, cam: cam([0, 2.2, 6.4], [0, 1.9, 0], [0, 2.3, 7.4], [0, 1.9, 0], 7) },
  { at: ["j3", 0], set: "void", who: { leo: L(0, 0, "idle", "happy") }, cam: on(0, 5.4, 1.8, 0.7) },
  { at: ["j3", 5], set: "void", who: { mum: L(0.9, -0.35, "clasp", "happy"), leo: L(-0.9, 0.4, "idle", "happy") }, num: { mum: ["214", GREEN] }, cam: TWO },
  { at: ["j4", 0], set: "void", who: { mum: L(0.9, -0.35, "wave", "joy"), leo: L(-0.9, 0.4, "wave", "joy") }, num: { mum: ["215", GREEN] }, cam: cam([0, 2.1, 6.4], [0, 1.7, 0], [0, 2.3, 8], [0, 1.7, 0], 5) },
  // to you
  { at: ["k1", 0], set: "void", who: { leo: L(0, 0, "idle", "calm") }, cam: cam([0, 1.95, 6.4], [0, 1.75, 0], [0, 1.9, 4.4], [0, 1.85, 0], 9) },
  { at: ["k1", 7], set: "void", who: { leo: L(0, 0, "point", "calm") }, num: { leo: ["?", GOLD] }, cam: cam([0, 2.1, 6], [0, 2.0, 0], [0, 2.1, 5.2], [0, 2.1, 0], 9) },
  { at: ["k2", 0], set: "void", who: { leo: L(0, 0, "phone", "happy", { phone: 1 }) }, cam: cam([0, 1.9, 4.6], [0, 1.82, 0], [0, 1.88, 3.6], [0, 1.85, 0], 12) },
];

// ---------- helpers for one character at one shot
function state(entry) {
  const [x, z, turn, pose, emo, ex = {}] = entry, p = POSE[pose], e = EMO[emo];
  return { x, z, turn, l: p[0], r: p[1], curl: p[2], e: { tears: 0, ...e }, look: ex.look || [clamp(turn * 1.2, -0.8, 0.8), 0], sit: ex.sit || 0, ex, pose };
}
const blend = (a, b, u) => ({ ...b, x: lerp(a.x, b.x, u), z: lerp(a.z, b.z, u), turn: lerp(a.turn, b.turn, u), l: lerpA(a.l, b.l, u), r: lerpA(a.r, b.r, u), curl: lerp(a.curl, b.curl, u), sit: lerp(a.sit, b.sit, u),
  look: lerpA(a.look, b.look, smooth(u * 0.8)), e: Object.fromEntries(Object.keys(b.e).map((k) => [k, lerp(a.e[k], b.e[k], smooth(u * 0.7))])) });

const SEED = { leo: 0.4, mum: 2.1, sam: 3.3, driver: 4.7, dentist: 5.9 };
function animate(name, s, t, dt, dur, mouth) {
  const c = cast[name], k = SEED[name], br = Math.sin(t * 2.3 + k), talk = mouth > 0.05 ? mouth : 0;
  c.root.visible = true;
  let x = s.x, stride = 0;
  if (s.ex.walk) { const u = clamp(dt / Math.min(dur, 2.2)); x = s.x + s.ex.walk * (1 - smooth(u)); stride = u < 0.98 ? Math.sin(dt * 9) * 0.5 : 0; }
  c.root.position.set(x, 0, s.z); c.root.rotation.y = s.ex.walk && Math.abs(stride) > 0 ? (s.ex.walk > 0 ? -1.2 : 1.2) : s.turn;
  const hop = s.ex.jump ? Math.abs(Math.sin(dt * 7)) * 0.22 * s.ex.jump * Math.exp(-dt * 1.3) : 0;
  c.root.position.y = hop;
  c.hips.position.y = 0.1 + br * 0.01 - s.sit + Math.abs(stride) * 0.08;
  c.legs.forEach((g, i) => { g.rotation.x = (i ? -1 : 1) * stride - (s.sit ? 1.35 : 0); g.position.y = 0.18 - s.sit; });
  c.hips.rotation.set((s.pose === "point" ? 0.08 : 0) + Math.sin(t * 1.1 + k) * 0.015, 0, Math.sin(t * 0.9 + k) * 0.025);
  const down = s.e.wet * 0.16 + Math.max(0, s.e.lids - 0.2) * 0.2, tilt = s.e.worry * 0.07;
  c.head.rotation.set(down + s.look[1] * 0.28 + talk * 0.07 * Math.sin(t * 8) + Math.sin(t * 1.3 + k) * 0.03, s.look[0] * 0.22 + Math.sin(t * 0.7 + k) * 0.06, tilt + Math.sin(t * 1.05 + k) * 0.05 + talk * 0.03 * Math.sin(t * 5));
  const sway = (i) => [Math.sin(t * 1.7 + k + i) * 0.02, Math.sin(t * 2.3 + k + i) * 0.03 + talk * 0.09 * Math.sin(t * 6 + i * 2), Math.sin(t * 1.9 + i) * 0.015];
  const wave = s.pose === "wave" ? [Math.sin(t * 9) * 0.16, 0, 0] : [0, 0, 0];
  c.L.set(s.l.map((v, i) => v + sway(0)[i] - (i === 2 && stride ? stride * 0.4 : 0)), s.curl);
  c.R.set(s.r.map((v, i) => v + sway(1)[i] + wave[i] + (i === 2 && stride ? stride * 0.4 : 0)), s.curl);
  const phase = (t + k * 1.7) % 3.4, blink = Math.max(0, 1 - Math.abs(phase - 0.1) / 0.09);
  const e = s.e;
  c.paint({ ...e, brow: e.brow + talk * 0.3, open: e.open * (1 - blink), lx: s.look[0] * 0.8 + Math.sin(t * 0.63 + k) * 0.08, ly: s.look[1] * 0.8, mouth: talk ? Math.max(0.1, talk) : e.mouth });
  c.tears.forEach((d, i) => { d.visible = e.tears > 0.5; const u = (dt * 0.55 + i * 0.37) % 1; d.position.set((i ? 1 : -1) * (0.2 + u * 0.07), -0.04 - u * 0.26, 0.5 - u * 0.09); d.scale.setScalar(0.6 + u * 0.7); });
  return c;
}

// ---------- compositing and captions
const out = document.getElementById("c"), ctx = out.getContext("2d");
out.parentNode.insertBefore(renderer.domElement, null); renderer.domElement.style.display = "none";
const SPEAKER = { narrator: "#ffffff", leo: "#ffffff", mum: "#ffffff" };

function caption(t, lines) {
  const l = lines.find((q) => t >= q.start - 0.03 && t < q.end + 0.25); if (!l) return;
  let at = 0; l.words.forEach((w, k) => { if (t >= w[1] - 0.04) at = k; });
  const chunks = [[]]; l.words.forEach((w, k) => { const c = chunks[chunks.length - 1]; c.push(k); const end = /[.?!,]$/.test(w[0]); if (k < l.words.length - 1 && (c.length >= 5 || (end && c.length >= 2))) chunks.push([]); });
  const idx = chunks.find((c) => c.includes(at));
  ctx.font = "800 78px Cap"; ctx.textBaseline = "middle"; ctx.lineJoin = "round"; ctx.textAlign = "center";
  const words = idx.map((k) => l.words[k][0].toUpperCase()), widths = words.map((w) => ctx.measureText(w).width + 34); let x = W / 2 - widths.reduce((a, b) => a + b, 0) / 2;
  words.forEach((w, i) => { const k = idx[i]; if (k <= at) { const pop = k === at ? 1 + 0.09 * Math.max(0, 1 - (t - l.words[k][1]) / 0.14) : 1;
    ctx.save(); ctx.translate(x + widths[i] / 2, 985); ctx.scale(pop, pop); ctx.lineWidth = 17; ctx.strokeStyle = "#1a0f0a"; ctx.strokeText(w, 0, 0); ctx.fillStyle = k === at ? "#ffd23f" : SPEAKER[l.who]; ctx.fillText(w, 0, 0); ctx.restore(); }
    x += widths[i]; });
}

let starts = null;
function timeline(T) {
  if (starts) return starts;
  const byId = Object.fromEntries(T.lines.map((l) => [l.id, l]));
  starts = SHOTS.map((s, i) => { const l = byId[s.at[0]]; return i === 0 ? 0 : (s.at[1] ? l.words[s.at[1]][1] - 0.1 : l.start - 0.12); });
  return starts;
}

window.cues = (T) => ({ cuts: timeline(T), shots: SHOTS.map((s) => ({ set: s.set, num: s.num || {}, sfx: SFX[s.at[0] + " " + s.at[1]] || [], walk: Object.values(s.who).some((w) => w[5] && w[5].walk) })) });
window.ready = document.fonts.load("800 80px Cap").then(() => document.fonts.load("900 80px Cap")).then(() => { cast = makeCast(scene); sets = makeSets(scene); tags = Object.fromEntries(Object.keys(cast).map((n) => [n, makeTag()])); });

window.draw = (t, T) => {
  const at = timeline(T); let i = 0; while (i < at.length - 1 && t >= at[i + 1]) i++;
  const shot = SHOTS[i], prev = i > 0 && SHOTS[i - 1].set === shot.set ? SHOTS[i - 1] : null;
  const dt = t - at[i], dur = (i < at.length - 1 ? at[i + 1] : T.duration) - at[i];
  for (const n in sets) sets[n].g.visible = false;
  const env = sets[shot.set]; env.g.visible = true; (shot.props || []).forEach((p) => (sets[p].g.visible = true));
  hemi.color.set(env.hemi[0]); hemi.groundColor.set(env.hemi[1]); hemi.intensity = env.hemi[2]; sun.color.set(env.sun[0]); sun.intensity = env.sun[1];
  for (const n in cast) { cast[n].root.visible = false; tags[n].s.visible = false; }
  sets.phone.g.visible = false;
  for (const [name, entry] of Object.entries(shot.who)) {
    let s = state(entry); if (prev && prev.who[name]) s = blend(state(prev.who[name]), s, spring(dt / 0.45));
    const mouth = ((T.mouth && T.mouth[name]) || [])[Math.round(t * 30)] || 0;
    const c = animate(name, s, t, dt, dur, mouth);
    if (s.ex.plate) { c.root.updateMatrixWorld(true); const h = c.R.hand.getWorldPosition(V(0, 0, 0)), g = c.L.hand.getWorldPosition(V(0, 0, 0)).lerp(h, 0.5); sets.plate.g.visible = true; const put = s.ex.down === undefined ? 0 : smooth((t - (T.lines.find((l) => l.id === shot.at[0]).words[s.ex.down][1])) / 0.55); sets.plate.g.position.set(lerp(g.x + 0.55, 0, put), lerp(g.y + 1.16, 0, put), lerp(g.z - 0.4, 0, put)); if (put > 0.6) { c.L.set(lerpA([-0.27, 0.66, 0.66], POSE.clasp[0], put), 0.6); c.R.set(lerpA([0.27, 0.66, 0.66], POSE.clasp[1], put), 0.6); } } else if (shot.props?.includes("plate")) sets.plate.g.position.set(0, 0, 0);
    if (s.ex.phone) { c.root.updateMatrixWorld(true); const h = c.R.hand.getWorldPosition(V(0, 0, 0)); sets.phone.g.visible = true; sets.phone.g.position.set(h.x - 0.02, h.y + 0.05, h.z + 0.1); sets.phone.g.rotation.set(0, c.root.rotation.y + 0.5, -0.25); }
    const num = shot.num && shot.num[name];
    if (num) { const tag = tags[name], same = prev && prev.num && prev.num[name] && prev.num[name][0] === num[0];
      tag.set(num[0], num[1]); tag.s.visible = true;
      const pop = same ? 1 : spring(dt / 0.5), punch = same ? 0 : Math.max(0, 1 - dt / 0.35) * 0.45;
      const size = (num[0].length > 3 ? 1.25 : 1.5) * (pop + punch);
      tag.s.scale.set(size, size / 2, 1); tag.s.position.set(c.root.position.x, 2.95 + Math.sin(t * 2.6) * 0.04 - s.sit, c.root.position.z + 0.2); }
  }
  const C = shot.cam, u = smooth(dt / Math.max(dur, 0.01));
  camera.position.set(...lerpA(C.p, C.q, u));
  // hand-held drift and a punch-in on every cut
  camera.position.x += Math.sin(t * 0.9) * 0.025; camera.position.y += Math.sin(t * 1.3) * 0.015;
  camera.fov = 30 - 1.6 * Math.exp(-dt * 7); camera.updateProjectionMatrix();
  camera.lookAt(...lerpA(C.t, C.u, u));
  camera.updateMatrixWorld(true);
  for (const n in tags) { const s2 = tags[n].s; if (!s2.visible) continue; for (let g = 0; g < 40; g++) { const q = s2.position.clone().project(camera); if (q.y < 0.72) break; s2.position.y -= 0.05; } }
  renderer.setClearColor(env.sky, 1); camera.layers.set(1); renderer.render(scene, camera);
  ctx.filter = `blur(${C.blur}px)`; ctx.drawImage(renderer.domElement, -24, -14, W + 48, H + 28); ctx.filter = "none";
  renderer.setClearColor("#000000", 0); camera.layers.set(0); renderer.render(scene, camera); ctx.drawImage(renderer.domElement, 0, 0);
  const v = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.4, W / 2, H / 2, H * 1.1); v.addColorStop(0, "rgba(20,8,4,0)"); v.addColorStop(1, shot.set === "void" ? "rgba(0,0,0,.65)" : "rgba(30,12,4,.42)"); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  caption(t, T.lines);
  const fade = clamp(1 - (T.duration - t) / 0.8); if (fade > 0) { ctx.fillStyle = `rgba(0,0,0,${fade})`; ctx.fillRect(0, 0, W, H); }
};
