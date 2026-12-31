// Locations. Layer 1 = background (rendered soft), layer 0 = sharp. Floor is y = -1.15.
import * as THREE from "three";
import { mat, mesh, box, ball, cyl, cap, canvasTexture } from "./cast.js";

const flat = (c) => new THREE.MeshBasicMaterial({ color: c });
const wall = (g, color, stripe) => { mesh(box(26, 12, 0.2), mat(color, 0.92), g, 0, 3, -3.4, 1); if (stripe) for (let x = -12; x <= 12; x += 0.7) mesh(box(0.05, 12, 0.02, 0.005), stripe, g, x, 3, -3.28, 1); };
const floor = (g, color) => mesh(box(40, 0.2, 24), mat(color, 0.8), g, 0, -1.25, -2, 1);
const windowAt = (g, x, y, sky, frame = "#8a5a3a", z = -3.2) => { mesh(box(2.3, 1.8, 0.05), flat(sky), g, x, y, z, 1);
  for (const [w, h, dx, dy] of [[2.5, 0.12, 0, 0.92], [2.5, 0.16, 0, -0.92], [0.12, 1.9, -1.2, 0], [0.12, 1.9, 1.2, 0], [0.07, 1.8, 0, 0], [2.3, 0.07, 0, 0.05]]) mesh(box(w, h, 0.12, 0.02), frame, g, x + dx, y + dy, z + 0.06, 1); };
const paper = (g, x, y, z, w, h, draw, layer = 0) => { const t = canvasTexture(512, Math.round((512 * h) / w), draw); const m = mesh(new THREE.PlaneGeometry(w, h), mat("#ffffff", 0.8, { map: t.tex }), g, x, y, z, layer); return m; };
const plant = (g, x, y, z, s = 1, layer = 1) => { mesh(cyl(0.22 * s, 0.17 * s, 0.34 * s), "#c4724a", g, x, y + 0.17 * s, z, layer); for (let i = 0; i < 9; i++) { const a = i * 2.4; const l = mesh(ball(0.13 * s, 0.6, 1.8, 0.4), "#4f8f55", g, x + Math.cos(a) * 0.14 * s, y + (0.55 + (i % 3) * 0.12) * s, z + Math.sin(a) * 0.14 * s, layer); l.rotation.set(Math.sin(a) * 0.5, a, Math.cos(a) * 0.5); } };
export function letter(x, w, h) {
  x.fillStyle = "#fffdf6"; x.fillRect(0, 0, w, h); x.fillStyle = "#24365e"; x.textAlign = "center";
  x.beginPath(); x.arc(w / 2, 100, 52, 0, 7); x.fill(); x.fillStyle = "#e8c14a"; x.font = "900 56px Cap"; x.fillText("★", w / 2, 120);
  x.fillStyle = "#24365e"; x.font = "900 76px Cap"; x.fillText("ACCEPTED!", w / 2, 250);
  x.font = "800 34px Cap"; x.fillText("Dear Leo,", w / 2, 320);
  x.fillStyle = "#9aa3b5"; for (let i = 0; i < 6; i++) x.fillRect(60, 360 + i * 40, w - 120 - (i % 3) * 60, 14);
}
const report = (x, w, h) => { x.fillStyle = "#fff"; x.fillRect(0, 0, w, h); x.fillStyle = "#2a3d4f"; x.textAlign = "center"; x.font = "900 58px Cap"; x.fillText("TEST RESULTS", w / 2, 100);
  x.fillStyle = "#b5c0c9"; for (let i = 0; i < 5; i++) x.fillRect(60, 160 + i * 56, w - 120, 16); x.strokeStyle = "#2f9e5f"; x.lineWidth = 14; x.strokeRect(70, 460, w - 140, 120); x.fillStyle = "#2f9e5f"; x.font = "900 70px Cap"; x.fillText("ALL CLEAR", w / 2, 545); };

export function makeSets(scene) {
  const S = {};
  const group = (name, look, build) => { const g = new THREE.Group(); scene.add(g); g.visible = false; build(g); S[name] = { g, ...look }; };

  group("kitchen", { sky: "#f0cf98", hemi: ["#fff1dd", "#8a6248", 1.15], sun: ["#ffd8a8", 2.5] }, (g) => {
    wall(g, "#f0cf98", "#e6bd80"); floor(g, "#9a6a45"); windowAt(g, -2.6, 2.3, "#cdeeff");
    for (let x = -6; x <= 6; x += 1.25) { mesh(box(1.2, 1.5, 0.9), "#5d9c8c", g, x, -0.4, -2.75, 1); mesh(ball(0.05), "#f1d9a0", g, x, 0, -2.26, 1); }
    mesh(box(14, 0.12, 1), "#c98d55", g, 0, 0.4, -2.75, 1);
    for (const [x, c] of [[-4.6, "#d0604a"], [-4.1, "#e8c14a"], [-0.9, "#f3ead6"], [-0.4, "#d0604a"]]) mesh(cyl(0.2, 0.2, 0.4), c, g, x, 0.66, -2.7, 1);
    mesh(box(1.7, 4.2, 1, 0.14), mat("#e9eef0", 0.3), g, 3.2, 0.9, -2.7, 1); mesh(box(0.07, 1.1, 0.1), "#9aa5ab", g, 2.55, 1.9, -2.16, 1);
    paper(g, 3.35, 1.85, -2.19, 0.72, 0.95, letter, 1); mesh(ball(0.07), "#d0604a", g, 3.35, 2.3, -2.16, 1);
    plant(g, 1.3, 0.46, -2.7); mesh(box(0.9, 0.55, 0.08, 0.02), "#7d4f33", g, 0.5, 2.6, -3.2, 1); mesh(box(0.74, 0.4, 0.03), flat("#9fc8e8"), g, 0.5, 2.6, -3.14, 1);
  });
  group("table", { sky: "#f0cf98" }, (g) => { // breakfast table, shown in front of characters
    mesh(box(5.2, 0.14, 1.3, 0.06), mat("#b9794a", 0.45), g, 0, 0.12, 0.95); for (const x of [-2.3, 2.3]) mesh(box(0.14, 1.3, 0.14), "#8a5530", g, x, -0.55, 1.3);
    for (const x of [-0.95, 0.95]) { mesh(cyl(0.34, 0.3, 0.05), "#f7f3ea", g, x, 0.22, 1); for (let i = 0; i < 3; i++) mesh(cyl(0.22, 0.22, 0.06), "#dba052", g, x, 0.28 + i * 0.065, 1); mesh(ball(0.06), "#c9362f", g, x, 0.49, 1); }
    mesh(cyl(0.13, 0.11, 0.27), "#4f86b8", g, 0.3, 0.32, 1.15); mesh(cyl(0.13, 0.11, 0.27), "#d0604a", g, -1.75, 0.32, 1.1);
  });

  group("street", { sky: "#a9dcff", hemi: ["#eaf6ff", "#8a8a70", 1.25], sun: ["#fff0cc", 2.6] }, (g) => {
    mesh(box(60, 20, 0.2), flat("#a9dcff"), g, 0, 4, -9, 1); floor(g, "#b9b3a8"); mesh(box(30, 0.05, 2.4), "#5a5a62", g, 0, -1.13, -3.2, 1);
    ["#e8a86a", "#c96f5a", "#8fb8a0", "#e2c46a", "#a890c0"].forEach((c, i) => { const x = -8 + i * 4; mesh(box(3.2, 3 + (i % 2), 1), c, g, x, 0.4, -7, 1); const r = mesh(new THREE.ConeGeometry(2.4, 1.1, 4), "#8a4a3a", g, x, 2.4 + (i % 2) * 0.5, -7, 1); r.rotation.y = Math.PI / 4;
      for (const dx of [-0.8, 0.8]) for (const dy of [0, 1.1]) mesh(box(0.6, 0.7, 0.05), flat("#dff2ff"), g, x + dx, dy, -6.45, 1); });
    for (const x of [-6, -2.6, 5.8]) { mesh(cyl(0.1, 0.14, 1.6), "#7a5538", g, x, -0.35, -4.6, 1); mesh(ball(0.8, 1, 1.1, 1), "#5f9e58", g, x, 0.9, -4.6, 1); }
    for (const [x, y, s] of [[-5, 4, 1], [3, 4.5, 1.3], [7, 3.6, 0.8]]) for (let i = 0; i < 4; i++) mesh(ball(0.45 * s, 1.3, 0.8, 0.5), flat("#ffffff"), g, x + i * 0.45 * s, y + (i % 2) * 0.15, -8.6, 1);
    // bus
    mesh(box(5, 2.3, 1.2, 0.35), mat("#f2b632", 0.35), g, 2.3, 0.45, -3.3, 1); for (let i = 0; i < 4; i++) mesh(box(0.85, 0.8, 0.05, 0.05), flat("#bfe4f5"), g, 0.6 + i * 1.1, 0.95, -2.68, 1);
    for (const x of [0.6, 4]) { const w = mesh(cyl(0.45, 0.45, 0.3), "#222228", g, x, -0.7, -2.75, 1); w.rotation.x = Math.PI / 2; }
  });

  group("bedroom", { sky: "#4a5578", hemi: ["#8fa0d0", "#241c30", 0.8], sun: ["#ffb870", 1.5] }, (g) => {
    wall(g, "#56638c"); floor(g, "#4b3a4a"); windowAt(g, 2.7, 2.2, "#1a2450", "#2f3552");
    mesh(ball(0.2), flat("#fdf2c0"), g, 3.3, 2.7, -3.1, 1);
    mesh(box(3.6, 0.7, 1.5, 0.2), "#c7bfe0", g, -3.1, -0.75, -2.3, 1); mesh(box(0.9, 0.35, 1.2, 0.17), "#f3eefc", g, -4.4, -0.25, -2.3, 1); mesh(box(0.2, 1.8, 1.6), "#6a4a3a", g, -5.1, -0.3, -2.3, 1);
    ["#d8603f", "#e8c14a", "#3f9e8c"].forEach((c, i) => mesh(box(0.8, 1.05, 0.03), flat(c), g, -3.6 + i * 1.05, 2.3 + (i % 2) * 0.2, -3.27, 1));
    mesh(box(1.8, 0.1, 0.8), "#7a5040", g, 0.9, -0.15, -2.8, 1); mesh(cyl(0.05, 0.05, 0.5), "#333", g, 1.4, 0.15, -2.8, 1); mesh(cyl(0.16, 0.3, 0.3), flat("#ffd890"), g, 1.4, 0.55, -2.8, 1);
  });

  group("hall", { sky: "#b9a58c", hemi: ["#f4e3c8", "#3a2a20", 0.85], sun: ["#ffc98a", 1.7] }, (g) => {
    wall(g, "#b9a58c", "#ab957b"); floor(g, "#6e4a34");
    mesh(box(2.5, 4.7, 0.12), "#f0e8da", g, -1.15, 1.15, -1.2, 1); mesh(box(2.1, 4.5, 0.14), mat("#7b5a9a", 0.5), g, -1.15, 1.08, -1.16, 1);
    for (const y of [2.3, 0.3]) mesh(box(1.5, 1.5, 0.04), "#8a68aa", g, -1.15, y, -1.08, 1); mesh(ball(0.09), mat("#e8c14a", 0.2, { metalness: 0.8 }), g, -0.35, 0.9, -1.02, 1);
    paper(g, -1.15, 2.4, -1.05, 1, 0.62, (x, w, h) => { x.fillStyle = "#fff7d0"; x.fillRect(0, 0, w, h); x.fillStyle = "#c9362f"; x.textAlign = "center"; x.font = "900 88px Cap"; x.fillText("LEO'S ROOM", w / 2, 140); x.font = "800 54px Cap"; x.fillText("KEEP OUT", w / 2, 240); }, 1);
    for (const x of [1.9, 3.3]) mesh(box(0.9, 0.75, 0.05), "#7d4f33", g, x, 2.5, -3.2, 1);
  });
  group("plate", { sky: "#b9a58c" }, (g) => { mesh(cyl(0.5, 0.44, 0.07), "#f7f3ea", g, -0.55, -1.08, 0.5); for (let i = 0; i < 4; i++) mesh(cyl(0.33, 0.33, 0.09), "#dba052", g, -0.55, -1.0 + i * 0.095, 0.5); mesh(ball(0.09), "#c9362f", g, -0.55, -0.6, 0.5); });

  group("clinic", { sky: "#d5ebe6", hemi: ["#ffffff", "#7a9a94", 1.3], sun: ["#eaf6ff", 2] }, (g) => {
    wall(g, "#d5ebe6"); floor(g, "#9fb9b6"); windowAt(g, -3.4, 2.4, "#cdeeff", "#ffffff");
    mesh(box(2.8, 0.5, 1.2, 0.15), "#5fa8a0", g, 2.6, -0.35, -2.6, 1); for (const x of [1.4, 3.8]) mesh(box(0.15, 0.8, 0.9), "#c9d3d5", g, x, -0.8, -2.6, 1);
    paper(g, 0.9, 2.4, -3.27, 1.1, 1.4, (x, w, h) => { x.fillStyle = "#fff"; x.fillRect(0, 0, w, h); x.fillStyle = "#c9362f"; x.fillRect(w / 2 - 50, 120, 100, 360); x.fillRect(w / 2 - 180, 250, 360, 100); }, 1);
    plant(g, -1.6, -1.15, -2.8, 1.8);
  });
  group("report", { sky: "#d5ebe6" }, (g) => { const p = paper(g, 0, 1.55, 1.5, 1.15, 1.5, report); p.name = "sheet"; });

  group("fridge", { sky: "#f0cf98", hemi: ["#fff1dd", "#8a6248", 1.1], sun: ["#ffd8a8", 2.2] }, (g) => { // close on the letter
    wall(g, "#e4c392"); mesh(box(3.2, 7, 0.6, 0.2), mat("#e9eef0", 0.3), g, 0, 1.4, -0.9);
    paper(g, 0, 1.55, -0.55, 1.5, 2, letter);
    mesh(ball(0.11), "#d0604a", g, -0.55, 2.45, -0.52); mesh(ball(0.11), "#3f9e8c", g, 0.55, 2.45, -0.52);
    paper(g, 1.1, 0.35, -0.55, 0.75, 0.6, (x, w, h) => { x.fillStyle = "#ffe9a0"; x.fillRect(0, 0, w, h); x.fillStyle = "#8a4a2a"; x.textAlign = "center"; x.font = "900 76px Cap"; x.fillText("MOVE IN", w / 2, 140); x.fillText("SUNDAY", w / 2, 250); });
  });

  group("porch", { sky: "#ffd9a8", hemi: ["#ffe6c4", "#6a5a48", 1.1], sun: ["#ffb45c", 2.9] }, (g) => {
    mesh(box(60, 20, 0.2), flat("#ffd9a8"), g, 0, 4, -10, 1); mesh(ball(1), flat("#fff1c8"), g, 5.5, 3.4, -9.6, 1); floor(g, "#a8885e");
    mesh(box(6, 6, 0.6), "#c96f5a", g, -3.6, 1.8, -3.4, 1); mesh(box(1.7, 3.6, 0.1), "#f0e8da", g, -2.3, 0.6, -3.05, 1); mesh(box(1.4, 3.4, 0.12), "#3f6f86", g, -2.3, 0.5, -3.0, 1); windowAt(g, -4.9, 2, "#ffe9b0", "#f0e8da", -3.05);
    for (const x of [1.4, 4.2, 7]) { mesh(cyl(0.1, 0.14, 1.6), "#7a5538", g, x, -0.35, -5.6, 1); mesh(ball(1, 1, 1.15, 1), "#8fa858", g, x, 1, -5.6, 1); }
    for (let x = 0; x < 9; x += 0.5) mesh(box(0.12, 0.9, 0.08), "#f0e8da", g, x, -0.7, -3.8, 1); mesh(box(9, 0.1, 0.08), "#f0e8da", g, 4.4, -0.45, -3.78, 1);
  });
  group("suitcase", { sky: "#ffd9a8" }, (g) => { mesh(box(0.75, 1, 0.4, 0.14), mat("#d0604a", 0.4), g, -1.55, -0.6, 0.35); mesh(new THREE.TorusGeometry(0.18, 0.045, 10, 28, Math.PI), "#333a44", g, -1.55, -0.1, 0.35); });

  group("dorm", { sky: "#2b2f55", hemi: ["#8890c8", "#1c1830", 0.85], sun: ["#ffbe7a", 1.8] }, (g) => {
    wall(g, "#3d4270"); floor(g, "#3a2c3c"); mesh(box(4.6, 3, 0.05), flat("#111a3a"), g, -1.4, 2, -3.25, 1);
    for (let i = 0; i < 9; i++) { const h = 0.7 + ((i * 7) % 5) * 0.28, x = -3.4 + i * 0.5; mesh(box(0.42, h, 0.04), flat("#232c55"), g, x, 0.5 + h / 2, -3.2, 1); for (let j = 0; j < h * 4; j++) if ((i + j * 3) % 4) mesh(box(0.08, 0.1, 0.02), flat("#ffd97a"), g, x - 0.09 + (j % 2) * 0.18, 0.65 + j * 0.22, -3.17, 1); }
    for (const [w, h, x, y] of [[4.8, 0.14, -1.4, 3.55], [4.8, 0.16, -1.4, 0.45], [0.14, 3.2, -3.75, 2], [0.14, 3.2, 0.95, 2], [0.08, 3, -1.4, 2]]) mesh(box(w, h, 0.1), "#6a6090", g, x, y, -3.18, 1);
    mesh(box(1.4, 0.1, 0.7), "#7a5040", g, 2.8, -0.1, -2.6, 1); mesh(cyl(0.18, 0.32, 0.35), flat("#ffd890"), g, 2.8, 0.65, -2.6, 1); mesh(cyl(0.04, 0.04, 0.55), "#333", g, 2.8, 0.25, -2.6, 1);
    for (const [x, y] of [[2.2, 2.2], [3.3, 2.5]]) mesh(box(0.8, 0.95, 0.03), flat("#e8a86a"), g, x, y, -3.25, 1);
  });

  group("void", { sky: "#171a2e", hemi: ["#8a90c0", "#100c18", 0.7], sun: ["#ffd2a0", 2.4] }, (g) => {
    for (let i = 0; i < 70; i++) mesh(ball(0.02 + (i % 4) * 0.008), flat(["#ffd97a", "#ffffff", "#9fd0ff"][i % 3]), g, ((i * 7.31) % 14) - 7, ((i * 3.17) % 7) - 1, -3 - (i % 5), 1);
    floor(g, "#232744");
  });
  group("phone", { sky: "#171a2e" }, (g) => { mesh(box(0.2, 0.36, 0.05, 0.03), mat("#20242e", 0.25), g, 0, 0, 0); mesh(box(0.16, 0.3, 0.01, 0.005), flat("#8fd8ff"), g, 0, 0, 0.03); });
  return S;
}
