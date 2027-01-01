// The cast. Local space: feet at (0,0), y goes up as negative. Everyone faces right; flip with a negative x scale.
const ik = (S, H, a, b, bend) => { let dx = H[0] - S[0], dy = H[1] - S[1], d = Math.hypot(dx, dy) || 1; const e = clamp(d, Math.abs(a - b) + 1, a + b - 1), x = (a * a - b * b + e * e) / (2 * e), y = Math.sqrt(Math.max(0, a * a - x * x)) * bend; dx /= d; dy /= d; return { E: [S[0] + dx * x - dy * y, S[1] + dy * x + dx * y], H: [S[0] + dx * e, S[1] + dy * e] }; };
// A tube with its own width at each joint: sleeves and legs.
function tube(pts, ws) {
  const l = curve(pts.map((p) => p), false, 8), n = l.length, L = [], R = [];
  l.forEach((p, i) => { const a = l[Math.max(0, i - 1)], b = l[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = i / (n - 1) * (ws.length - 1), k = Math.min(ws.length - 2, Math.floor(u)), w = mix(ws[k], ws[k + 1], u - k) / 2, nx = -(b[1] - a[1]) / d * w, ny = (b[0] - a[0]) / d * w; L.push([p[0] + nx, p[1] + ny]); R.push([p[0] - nx, p[1] - ny]); });

  // on a tight bend the inner edge folds over itself: drop points that fall inside the tube
  const half = (i) => { const u = i / (n - 1) * (ws.length - 1), k = Math.min(ws.length - 2, Math.floor(u)); return mix(ws[k], ws[k + 1], u - k) / 2; }, keep = (e) => e.filter((p) => !l.some((q, j) => Math.hypot(p[0] - q[0], p[1] - q[1]) < half(j) * 0.97));
  const KL = keep(L), KR = keep(R); L.length = R.length = 0; L.push(...KL); R.push(...KR);
  const p0 = l[0], p1 = l[Math.min(2, n - 1)], d = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) || 1, w = ws[0] / 2, ux = (p0[0] - p1[0]) / d * w, uy = (p0[1] - p1[1]) / d * w, cap = []; for (let i = 1; i < 8; i++) { const a = -1.5708 + i * 0.3927; cap.push([p0[0] + ux * Math.cos(a) + uy * Math.sin(a), p0[1] + uy * Math.cos(a) - ux * Math.sin(a)]); } return L.concat(R.reverse(), cap);
}
const scallop = (x, y, rx, ry, k, bump, a0 = 0, seed = 1) => { const p = []; for (let i = 0; i < k; i++) { const a = a0 + i / k * 6.2832, r = 1 + 0.07 * noise(i * 1.7, seed), q = (u, o) => { const b = a + u * 6.2832 / k; return [x + Math.cos(b) * (rx + bump * o) * r, y + Math.sin(b) * (ry + bump * o) * r]; }; p.push([...q(0, 0), 1], q(0.14, 0.72), q(0.5, 1.12), q(0.86, 0.72)); } return p; };

function eye(x, y, r, E, { white = "#fffaf0", skin, line: col = INK, rim = 3.5, squash = 1.14 }) {
  const open = clamp(E.open, 0, 1.25), rr = r * (open > 1 ? open : 1);
  if (open < 0.1) { line([[x - r, y + 2], [x, y + r * 0.34], [x + r, y + 1]], rim * 1.3, col, { taper: 0.6 }); return; }
  shape(oval(x, y, rr, rr * squash, 12), white, { ink: rim, col, inside: () => {
    fillOf(curve(oval(x + E.look[0] * r * 0.52, y + E.look[1] * r * 0.55, r * 0.4 * (E.pupil || 1)), true, 3), INK);
    fillOf(curve(oval(x + E.look[0] * r * 0.52 - r * 0.13, y + E.look[1] * r * 0.55 - r * 0.15, r * 0.12), true, 2), "#fff");
    if (open < 1) { const ly = y - rr * squash + 2 * rr * squash * (1 - open); fillOf(curve([[x - r * 1.5, y - r * 2, 1], [x + r * 1.5, y - r * 2, 1], [x + r * 1.5, ly + r * 0.1 * (E.slant || 0), 1], [x, ly + r * 0.1], [x - r * 1.5, ly - r * 0.1 * (E.slant || 0), 1]]), skin); line([[x - r * 1.2, ly - r * 0.1 * (E.slant || 0)], [x, ly + r * 0.1], [x + r * 1.2, ly + r * 0.1 * (E.slant || 0)]], rim, col, { taper: 0 }); }
  } });
}
// Mouths: shapes read as sounds (rest, A, E, O, M, F) and as feelings (smile, grin, sad, gasp).
function mouth(x, y, k, s, { dark = "#3a1420", tongue = "#d8556a", line: col = INK } = {}) {
  const L = (p, w = 4.5) => line(p.map(([a, b]) => [x + a * s, y + b * s]), w, col, { taper: 0.7 });
  const M = (p) => shape(p.map(([a, b, q]) => [x + a * s, y + b * s, q]), dark, { ink: 4, col, inside: () => { const ys = p.map((q) => q[1]), lo = Math.max(...ys), hi = Math.min(...ys); fillOf(curve(oval(x, y + lo * s, 15 * s, (lo - hi) * 0.42 * s), true, 4), tongue); if (k !== "O" && k !== "gasp") fillOf(curve(box(x - 30 * s, y + (hi - 6) * s, 60 * s, 12 * s), true), "#fffaf0"); } });
  ({ rest: () => L([[-15, 0], [0, 2], [15, -1]]), smile: () => { L([[-20, -5], [-2, 8], [22, -8]]); L([[18, -13], [25, -7], [24, -2]], 3.5); }, smirk: () => { L([[-16, 3], [4, 5], [22, -8]]); L([[19, -14], [26, -8], [24, -2]], 3.5); }, sad: () => L([[-16, 6], [0, -4], [16, 6]]), M: () => L([[-16, 0], [0, -2], [16, 0]], 5.5), flat: () => L([[-18, 2], [18, 0]]),
    A: () => M([[-18, -8], [0, -12], [19, -9], [14, 14], [0, 20], [-13, 13]]), E: () => M([[-22, -7], [0, -9], [23, -9], [16, 8], [0, 11], [-16, 8]]), O: () => M([[-10, -4], [0, -12], [11, -4], [9, 10], [0, 15], [-9, 9]]), F: () => M([[-14, -3], [0, -6], [15, -4], [10, 5], [-9, 5]]),
    grin: () => shape([[-26, -10, 1], [0, -2], [28, -13, 1], [18, 12], [0, 17], [-17, 12]].map(([a, b, q]) => [x + a * s, y + b * s, q]), "#fffaf0", { ink: 4, col, inside: () => { line([[x - 26 * s, y + 3 * s], [x, y + 7 * s], [x + 27 * s, y + 1 * s]], 2.4, col, { taper: 0 }); for (const q of [-13, -4, 5, 14]) line([[x + q * s, y - 10 * s], [x + q * s, y + 16 * s]], 2, col, { taper: 0 }); } }),
    gasp: () => M([[-12, -10], [0, -18], [13, -10], [13, 14], [0, 24], [-12, 14]]) }[k] || (() => L([[-14, 0], [14, 0]])))();
}
const HAND = { // drawn pointing right, wrist at the origin
  open: [[-4, -13], [12, -19], [24, -32], [33, -34], [33, -23], [28, -14], [50, -17], [56, -11], [50, -6], [35, -4], [55, -1], [59, 6], [51, 9], [34, 6], [47, 13], [47, 20], [38, 21], [20, 17], [-4, 13]],
  fist: [[-4, -13], [10, -19], [27, -20], [37, -12], [38, 2], [33, 15], [18, 19], [-4, 13]],
  point: [[-4, -13], [10, -19], [26, -19], [34, -14], [62, -15], [68, -9], [62, -3], [37, -3], [37, 8], [30, 17], [16, 18], [-4, 13]],
  pinch: [[-4, -13], [12, -19], [30, -19], [46, -9], [49, -2], [43, 0], [32, -6], [40, 3], [44, 8], [39, 12], [28, 9], [26, 18], [14, 19], [-4, 13]],
  flat: [[-4, -12], [14, -15], [28, -22], [36, -20], [32, -12], [60, -10], [66, -4], [60, 2], [34, 6], [18, 11], [-4, 12]] };
function hand(p, ang, kind, s, fill, shade, flip = 1, ink = 4.5, col = INK) { at(p[0], p[1], () => { shape(HAND[kind], fill, { ink: ink / s, col, shade, by: [-3, -6] }); if (kind === "fist") for (const q of [-9, 0, 9]) line([[20, q - 3], [33, q - 1]], 3 / s, col); if (kind === "open") line([[6, 4], [18, 2], [24, -8]], 2.6 / s, col); }, ang, s, s * flip); }
const angle = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]);

const coin = (x, y, r, rot = 0, sq = 1) => at(x, y, () => { shape(oval(0, r * 0.16, r, r, 12), "#7a3b1e", { ink: r * 0.13 }); shape(oval(0, 0, r, r, 12), "#d97f3a", { ink: r * 0.13, shade: "#b9602a", by: [-r * 0.2, -r * 0.16] }); stroke(curve(oval(0, 0, r * 0.72, r * 0.72, 12)), r * 0.07, "#8d4822", { closed: true }); line([[-r * 0.2, -r * 0.24], [r * 0.06, -r * 0.45], [r * 0.06, r * 0.42]], r * 0.17, "#7a3b1e", { taper: 0 }); line([[-r * 0.2, r * 0.42], [r * 0.3, r * 0.42]], r * 0.15, "#7a3b1e", { taper: 0 }); line([[-r * 0.82, -r * 0.1], [-r * 0.6, -r * 0.6], [-r * 0.1, -r * 0.83]], r * 0.11, "#ffd59b"); }, rot, 1, sq);

// ------------------------------------------------ Pip: blue kid, yellow raincoat, cloud of hair. Flat colour, no hatching.
const PIP = { skin: "#3f78d8", dim: "#2c59b0", lit: "#6c9cf0", hair: "#182a66", hairlit: "#2c4798", coat: "#f6b92e", coatdim: "#d98b1b", scarf: "#e4573d", scarfdim: "#b73a2c", sock: "#f7ead0", boot: "#182a66", col: "#121a3e" };
function pip(p) {
  const P = { lean: 0, bob: 0, turn: 0, tilt: 0, look: [0.4, 0], open: 1, slant: 0, brow: 0, browIn: 0, mouth: "smile", L: [60, -150], R: [-58, -120], hl: "open", hr: "fist", al: null, ar: null, fl: [26, 0], fr: [-26, 0], wind: 0, squash: 1, lift: 0, prop: null, propR: null, ...p };
  const K = PIP, col = K.col, o = { ink: 4.5, col };
  const hip = [0, -92 + P.bob], ch = [hip[0] + Math.sin(P.lean) * 92, hip[1] - Math.cos(P.lean) * 92];
  const SL = [ch[0] + 27, ch[1] + 10], SR = [ch[0] - 31, ch[1] + 12];
  const arm = (S, H, bend, kind, ang, dim) => { const a = ik(S, H, 56, 54, bend), t = tube([S, a.E, a.H], [33, 31, 37]), w = ang === null ? angle(a.E, a.H) : ang; hand([a.H[0] - Math.cos(w) * 3, a.H[1] - Math.sin(w) * 3], w, kind, 0.66, K.skin, K.dim, Math.cos(w) < 0 ? -1 : 1, 4, col); shape(t, dim ? K.coatdim : K.coat, { ...o, raw: 1, shade: dim ? null : K.coatdim, by: [-4, -9] }); return a.H; };
  const leg = (x, F, dim) => { const a = ik([x, hip[1] + 14], [F[0], F[1] - 22], 40, 40, -1); shape(tube([[x, hip[1] + 8], a.E, a.H], [30, 26, 24]), dim ? "#d9c8a8" : K.sock, { ...o, raw: 1, inside: () => { for (let q = -3; q < 9; q++) line([[F[0] - 30, F[1] - 30 - q * 11], [F[0] + 30, F[1] - 32 - q * 11]], 4.5, K.scarf, { taper: 0 }); } }); at(F[0], F[1], () => shape([[-17, -42, 1], [14, -42, 1], [15, -20], [34, -15], [39, -3], [34, 0, 1], [-18, 0, 1], [-19, -20]], dim ? "#101c48" : K.boot, { ...o, shade: "#101c48", by: [-3, -7], inside: () => line([[-10, -35], [-8, -14]], 4, K.hairlit) }), F[2] || 0); };
  c.save(); if (P.lift) c.translate(0, -P.lift); c.scale(1 / Math.sqrt(P.squash), P.squash);
  leg(-15, P.fr, true); leg(15, P.fl, false);
  arm(SR, P.R, P.er ?? 1, P.hr, P.ar, true); if (P.propR) P.propR(P.R);
  // raincoat: bell shape with a swinging hem
  const w = P.wind * 12;
  shape([[ch[0] - 34, ch[1] - 4], [ch[0], ch[1] - 14], [ch[0] + 32, ch[1] - 4], [ch[0] + 42, ch[1] + 42], [hip[0] + 62 + w, hip[1] + 26, 1], [hip[0] + 20 + w, hip[1] + 37], [hip[0] - 24 + w, hip[1] + 36], [hip[0] - 66 + w, hip[1] + 24, 1], [ch[0] - 46, ch[1] + 42]], K.coat, { ...o, shade: K.coatdim, by: [-19, -7], inside: () => { line([[ch[0] + 13, ch[1]], [ch[0] + 17, ch[1] + 50], [hip[0] + 20 + w, hip[1] + 40]], 3.6, col, { taper: 0.2 }); for (const q of [34, 64, 94]) { const u = q / 120; shape(oval(mix(ch[0] + 3, hip[0] + 5 + w, u), ch[1] + q, 5.6, 5.6, 8), K.sock, { ink: 2.6, col }); } shape([[hip[0] + 27 + w, hip[1] - 14, 1], [hip[0] + 54 + w, hip[1] - 9, 1], [hip[0] + 55 + w, hip[1] + 14], [hip[0] + 30 + w, hip[1] + 10]], K.coat, { ink: 3.2, col }); } });
  // head
  const hd = [ch[0] + Math.sin(P.lean + P.tilt) * 74, ch[1] - 76], face = { white: "#fffaf0", skin: K.dim, line: col };
  at(hd[0], hd[1], () => {
    const sw = P.wind * 5;
    shape(scallop(-15 + sw * 0.6, -25, 82, 70, 13, 15, 0.2, 4), K.hair, { ...o, inside: () => { for (let i = 0; i < 9; i++) { const a = 2.2 + i * 0.42, x = -15 + Math.cos(a) * 62, y = -25 + Math.sin(a) * 52; line([[x - 11, y + 7], [x - 7, y - 9], [x + 8, y - 8], [x + 9, y + 3]], 4, K.hairlit); } } });
    shape([[-54, -18], [-50, 20], [-34, 50], [2, 64], [36, 53], [55, 24], [57, -8], [47, -50], [0, -64], [-45, -52]], K.skin, { ...o, shade: K.dim, by: [13, -9] });
    shape([[-58, -2], [-70, -14], [-76, 4], [-66, 20], [-52, 16]], K.skin, { ...o, ink: 4 }); line([[-69, 0], [-62, 5], [-60, 12]], 3, col);
    fade(0.6, () => { fillOf(curve(oval(-20 + P.turn * 8, 24, 14, 9)), "#e4677a"); fillOf(curve(oval(47 + P.turn * 3, 21, 9, 8)), "#e4677a"); });
    const tx = P.turn * 7;
    eye(-3 + tx, -6, 19, P, face); eye(37 + tx, -7, 16.5, P, face);
    const B = (x, s, m) => line([[x - 19 * m, -33 - P.brow * 13 + P.browIn * s * -8], [x, -39 - P.brow * 15], [x + 17 * m, -33 - P.brow * 13 + P.browIn * s * 8]], 8, K.hair, { taper: 0.6 }); B(-4 + tx, 1, 1); B(38 + tx, -1, 0.85);
    shape([[17 + tx, 4], [27 + tx, 10], [28 + tx, 19], [18 + tx, 21], [11 + tx, 17]], K.lit, { ink: 0 }); line([[24 + tx, 6], [30 + tx, 14], [25 + tx, 21], [15 + tx, 19]], 4, col);
    mouth(18 + tx, 38, P.mouth, 0.86, { line: col });
    // curls tumbling over the forehead
    shape([[-60, -14, 1], [-56, -44], [-32, -62], [6, -68], [42, -58], [58, -32, 1], [46, -38], [36, -48, 1], [26, -38], [10, -49, 1], [-2, -36], [-20, -45, 1], [-30, -28], [-44, -32, 1], [-47, -16]], K.hair, { ...o, ink: 4, inside: () => { line([[-44, -44], [-30, -55], [-14, -56]], 4, K.hairlit); line([[4, -60], [20, -60], [32, -54]], 4, K.hairlit); } });
  }, P.lean * 0.4 + P.tilt);
  // scarf wraps the neck; its tail follows the wind
  const sx = ch[0], sy = ch[1] - 9, f = P.wind;
  shape([[sx - 28, sy + 10], [sx - 56 - f * 24, sy + 26 - f * 16], [sx - 88 - f * 32, sy + 32 - f * 36], [sx - 97 - f * 32, sy + 52 - f * 34, 1], [sx - 58 - f * 20, sy + 52 - f * 12], [sx - 18, sy + 26]], K.scarfdim, { ...o, inside: () => { for (const q of [62, 74]) line([[sx - q - f * 26, sy + 16 - f * 28], [sx - q - 4 - f * 26, sy + 64 - f * 28]], 5, K.sock, { taper: 0 }); } });
  shape([[sx - 41, sy - 6], [sx, sy + 4], [sx + 39, sy - 8], [sx + 45, sy + 11], [sx + 4, sy + 27], [sx - 43, sy + 15]], K.scarf, { ...o, shade: K.scarfdim, by: [-5, -9], inside: () => { for (const q of [-24, 5, 32]) line([[sx + q, sy - 10], [sx + q + 5, sy + 30]], 5, K.sock, { taper: 0 }); } });
  if (P.prop) P.prop(P.L); arm(SL, P.L, P.el ?? 1, P.hl, P.al, false); if (P.propTop) P.propTop(P.L);
  c.restore();
}

// ------------------------------------------------ Captain Brine: a wardrobe of a man, engraved like an old banknote.
const CAP = { skin: "#f2dfbb", dim: "#dcc096", coat: "#2f4a63", coatdim: "#223750", beard: "#f6ecd4", hat: "#26384f", brass: "#e2ab3c", trouser: "#4a4038" };
function captain(p) {
  const P = { lean: 0, bob: 0, tilt: 0, look: [-0.5, 0.2], open: 0.72, slant: 0, brow: 0, browIn: 0.5, mouth: "M", L: [-120, -210], R: [140, -190], hl: "flat", hr: "fist", al: null, ar: null, jig: 0, droop: 0, prop: null, ...p };
  const K = CAP, b = P.bob;
  for (const [x, d] of [[44, 1], [-40, 0]]) { shape([[x - 30, -92, 1], [x + 32, -92, 1], [x + 26, -20, 1], [x - 24, -20, 1]], K.trouser, { hatch: { from: [1, 0], len: 30, gap: 7 } }); shape([[x + 30, -26, 1], [x - 20, -28, 1], [x - 52, -14], [x - 54, 0, 1], [x + 32, 0, 1]], INK, {}); }
  const arm = (S, H, bend, kind, ang) => { const a = ik(S, H, 92, 88, bend), t = tube([S, a.E, a.H], [74, 60, 58]), w = ang === null ? angle(a.E, a.H) : ang; hand([a.H[0] - Math.cos(w) * 4, a.H[1] - Math.sin(w) * 4], w, kind, 1.05, K.skin, K.dim, Math.cos(w) < 0 ? -1 : 1, 5); shape(t, K.coat, { raw: 1, ink: 5.5, hatch: { from: [0.3, 1], len: 27, gap: 7.5, w: 3.8 } }); const u = angle(a.E, a.H), q = [a.H[0] - Math.cos(u) * 15, a.H[1] - Math.sin(u) * 15]; line([[q[0] - Math.sin(u) * 29, q[1] + Math.cos(u) * 29], [q[0] + Math.sin(u) * 29, q[1] - Math.cos(u) * 29]], 7, K.brass, { taper: 0 }); };
  arm([104, -292 + b], P.R, P.er ?? 1, P.hr, P.ar);
  shape([[-96, -322 + b], [-30, -346 + b], [50, -346 + b], [112, -318 + b], [142, -220 + b], [138, -120 + b], [112, -72 + b, 1], [0, -62 + b], [-118, -72 + b, 1], [-146, -130 + b], [-136, -230 + b]], K.coat, { ink: 6.5, shade: K.coatdim, by: [-34, -8], hatch: { from: [1, 0.25], len: 64, gap: 8, w: 4.4 }, inside: () => { line([[-34, -340 + b], [-42, -200 + b], [-36, -60 + b]], 4.5); for (const y of [-262, -206, -150, -98]) for (const x of [-72, -8]) { shape(oval(x, y + b, 10.5, 10.5, 9), K.brass, { ink: 3.4 }); line([[x - 5, y - 4 + b], [x, y - 6 + b]], 2.6, "#fff3c9"); } for (let i = 0; i < 7; i++) line([[-128 + i * 4, -118 + i * 7 + b], [-110 + i * 5, -116 + i * 7 + b]], 3); } });
  if (!P.armFront) { arm([-92, -288 + b], P.L, P.el ?? -1, P.hl, P.al); if (P.prop) P.prop(P.L); }
  at(-14 + P.lean * 200, -372 + b, () => {
    const j = P.jig;
    shape([[62, -24], [76, -38], [86, -22], [78, 2], [62, 4]], K.skin, { ink: 4.5 }); line([[72, -26], [78, -18], [70, -8]], 3);
    shape([[-64, -58, 1], [66, -58, 1], [72, 0], [62, 40], [-52, 40], [-68, 0]], K.skin, { ink: 5.5, hatch: { from: [1, 0], len: 26, gap: 8 } });
    const F = { skin: K.dim };
    eye(-40, -14, 18, { ...P, slant: -P.browIn }, F); eye(8, -14, 20, { ...P, slant: P.browIn }, F);
    line([[-58, 9], [-44, 14], [-28, 10]], 3); line([[-8, 12], [8, 17], [24, 11]], 3);
    // beard: one big shape with engraved locks
    shape([[-70, 8], [-50, 20], [-14, 14], [34, 20], [70, -14, 1], [84, 34], [76, 84], [50, 112], [34, 148 + j, 1], [10, 128], [-12, 164 + j, 1], [-34, 130], [-58, 142 + j, 1], [-70, 98], [-84, 52]], K.beard, { ink: 5.5, shade: "#dccba4", by: [-16, -14], inside: () => { for (let i = 0; i < 15; i++) { const x = -70 + i * 10.5, y = 62 + 26 * hash(i, 2), l = 30 + 34 * hash(i, 5); line([[x, y], [x + 5 * noise(i, 3) + (x > 0 ? 3 : -2), y + l * 0.5], [x * 0.82, y + l]], 3.6); } } });
    mouth(-18, 62, P.mouth, 1.0);
    const m = P.droop; shape([[-24, 28], [-50, 22 + m * 6], [-80, 34 + m * 20], [-96, 22 + m * 72 + j * 0.5, 1], [-84, 52 + m * 32], [-52, 56 + m * 6], [-20, 44], [16, 56 + m * 6], [52, 52 + m * 32], [72, 20 + m * 74 + j * 0.5, 1], [46, 30 + m * 16], [8, 24]], K.beard, { ink: 5, inside: () => { for (const [q, l] of [[-72, 9], [-56, 13], [-40, 10], [6, 10], [22, 13], [38, 9]]) { const y = 38 + m * Math.abs(q + 16) * 0.3, e = q < -20 ? -1 : 1; line([[q, y - l * 0.4], [q + e * l, y + l * 0.45]], 3); } } });
    shape([[-34, -26], [-22, -28], [-8, 0], [-2, 20], [-18, 30], [-44, 26], [-50, 12], [-38, 0]], "#e8a684", { ink: 4.5, hatch: { from: [1, 0.5], len: 12, gap: 6, w: 2.6 } });
    const br = (x, s) => shape([[x - 24, -44 - P.brow * 12 - s * P.browIn * 8], [x, -54 - P.brow * 14], [x + 25, -45 - P.brow * 12 + s * P.browIn * 8], [x + 20, -33 - P.brow * 12 + s * P.browIn * 8], [x, -40 - P.brow * 12], [x - 21, -33 - P.brow * 12 - s * P.browIn * 8]], K.beard, { ink: 4 }); br(-42, -1); br(10, 1);
    shape([[-88, -58], [-30, -68], [50, -66], [76, -58, 1], [70, -94, 1], [-66, -94, 1]], "#1a2536", { ink: 5 });
    shape([[-76, -88, 1], [78, -88, 1], [98, -122], [70, -152], [-10, -164], [-88, -146], [-104, -118]], K.hat, { ink: 6, shade: "#1b2a3e", by: [-22, -6], hatch: { from: [1, 0.3], len: 50, gap: 7.5, w: 4 } });
    shape([[-114, -60], [-92, -72], [-10, -76], [44, -68], [26, -56], [-30, -50], [-96, -46]], INK, { ink: 3, inside: () => line([[-98, -60], [-50, -66], [0, -67]], 4, "#6a7c93") });
    line([[-66, -84], [0, -82], [70, -84]], 6, K.brass, { taper: 0 });
    shape([[-14, -142], [2, -128], [-2, -106], [-14, -98], [-27, -106], [-31, -128]], K.brass, { ink: 3.6 }); line([[-14, -134], [-14, -106]], 3.4); line([[-23, -116], [-14, -106], [-5, -116]], 3.4); line([[-21, -126], [-7, -126]], 3.4);
  }, P.tilt);
  if (P.armFront) { arm([-92, -288 + b], P.L, P.el ?? -1, P.hl, P.al); if (P.prop) P.prop(P.L); }
}

// ------------------------------------------------ The crowd: engraved harbour folk from a few dials.
function folk(p) {
  const P = { h: 1, coat: "#59706e", pants: "#4b4650", hat: "cap", hatc: "#3b4250", face: "long", beard: 0, apron: 0, skirt: 0, look: [0.2, 0], open: 0.8, mouth: "M", walk: null, L: null, R: null, hl: "fist", hr: "fist", brow: 0, seed: 1, skin: "#efdcb8", prop: null, ...p };
  const wk = P.walk === null ? 0 : P.walk, moving = P.walk !== null, bob = moving ? -Math.abs(Math.sin(wk)) * 7 : 0, h = P.h;
  const hip = [0, -148 * h + bob], ch = [5, hip[1] - 112 * h], W = P.wide || 1;
  const F = (ph) => moving ? [Math.sin(wk + ph) * 46, -Math.max(0, Math.cos(wk + ph)) * 24] : [ph ? -20 : 20, 0];
  const leg = (x, f, d) => { const a = ik([x, hip[1] + 6], [f[0], f[1] - 16], 63.5 * h, 63.5 * h, -1); shape(tube([[x, hip[1]], a.E, a.H], [36, 30, 27]), P.pants, { raw: 1, ink: 4, hatch: { from: [1, 0], len: 17, gap: 7 } }); at(f[0], f[1], () => shape([[-14, -22, 1], [12, -22, 1], [30, -10], [36, 0, 1], [-16, 0, 1]], INK, { ink: 2 })); };
  const arm = (S, H, bend, k) => { const a = ik(S, H, 60 * h, 58 * h, bend), w = angle(a.E, a.H); hand(a.H, w, k, 0.66, P.skin, null, Math.cos(w) < 0 ? -1 : 1, 3.8); shape(tube([S, a.E, a.H], [38, 32, 29]), P.coat, { raw: 1, ink: 4, hatch: { from: [0.4, 1], len: 16, gap: 6.5, w: 3 } }); };
  const sw = moving ? Math.sin(wk) : 0;
  const R = P.R || [-44 + sw * 40, hip[1] + 10], L = P.L || [46 - sw * 40, hip[1] + 10];
  arm([ch[0] - 34 * W, ch[1] + 16], R, 1, P.hr);
  if (P.skirt) { const s = sw * 8; for (const q of [-16, 18]) at(q + sw * 14, 0, () => shape([[-12, -18, 1], [12, -18, 1], [26, -6], [28, 0, 1], [-14, 0, 1]], INK, { ink: 2 })); shape([[-32 * W, hip[1] - 6], [34 * W, hip[1] - 6], [58 * W + s, -60], [66 * W + s, -12, 1], [0, -6], [-60 * W + s, -12, 1], [-50 * W + s, -60]], P.pants, { ink: 4.5, hatch: { from: [1, 0.2], len: 34, gap: 7 }, inside: () => { for (const q of [-30, -8, 14, 36]) line([[q * 0.6, hip[1] + 24], [q + s, -14]], 3); } }); }
  else { leg(-14, F(3.14)); leg(14, F(0)); }
  shape([[ch[0] - 38 * W, ch[1] + 4], [ch[0], ch[1] - 12], [ch[0] + 36 * W, ch[1] + 4], [ch[0] + 42 * W, ch[1] + 58], [hip[0] + 40 * W, hip[1] + 22, 1], [hip[0] - 40 * W, hip[1] + 22, 1], [ch[0] - 46 * W, ch[1] + 58]], P.coat, { ink: 4.5, hatch: { from: [1, 0.1], len: 32, gap: 7 }, inside: () => { if (P.stripe) for (let y = 0; y < 9; y++) line([[-60, ch[1] + y * 17], [60, ch[1] + 2 + y * 17]], 6, P.stripe, { taper: 0 }); else { line([[ch[0] + 8, ch[1] - 6], [ch[0] + 12, hip[1] + 24]], 3.4); for (const q of [34, 60, 86]) fillOf(curve(oval(ch[0], ch[1] + q * h, 3.6)), INK); } } });
  if (P.apron) shape([[ch[0] - 14, ch[1] + 20, 1], [ch[0] + 26, ch[1] + 20, 1], [hip[0] + 34, hip[1], 1], [hip[0] + 44, hip[1] + 78], [hip[0] - 18, hip[1] + 80], [hip[0] - 20, hip[1], 1]], "#eadfc4", { ink: 4, hatch: { from: [1, 0], len: 14, gap: 8, w: 2.6 } });
  at(ch[0] + 3, ch[1] - 52, () => {
    const lo = P.face === "round" ? 36 : 50, wd = P.face === "round" ? 40 : 32;
    shape([[-14, 20, 1], [16, 20, 1], [17, 50, 1], [-15, 50, 1]], P.skin, { ink: 3.6, hatch: { from: [1, 0], len: 16, gap: 6 } });
    shape([[-wd, -38], [0, -46], [wd, -38], [wd + 3, 0], [wd - 6, lo - 12], [4, lo], [-wd + 8, lo - 12], [-wd - 2, 0]], P.skin, { ink: 4, hatch: { from: [1, 0.1], len: 15, gap: 7, w: 2.8 } });
    shape([[-wd + 1, -6], [-wd - 10, -12], [-wd - 11, 4], [-wd + 2, 9]], P.skin, { ink: 3.4 });
    eye(0, -9, 10.5, P, { skin: "#d9c199", rim: 2.8 }); eye(22, -9, 9.5, P, { skin: "#d9c199", rim: 2.8 });
    line([[-10, -26 - P.brow * 8], [0, -29 - P.brow * 9], [10, -26 - P.brow * 7]], 5); line([[15, -26 - P.brow * 7], [23, -29 - P.brow * 9], [31, -26 - P.brow * 7]], 5);
    line([[12, -6], [22, 8], [18, 13], [9, 12]], 3.4);
    if (P.beard === 1) shape([[-wd, 2], [-wd + 12, 14], [6, 14], [wd - 8, 14], [wd + 2, 2], [wd + 2, lo - 8], [6, lo + 22], [-wd + 2, lo - 6]], P.hair || "#8c6a4e", { ink: 4, inside: () => { for (let i = 0; i < 8; i++) line([[-28 + i * 9, 30 + 6 * hash(i)], [-24 + i * 8, 50 + 8 * hash(i, 2)]], 3); } });
    mouth(9, 25, P.mouth, 0.56);
    if (P.beard === 2) shape([[10, 15], [-10, 22], [-20, 30, 1], [4, 27], [26, 29, 1], [22, 20]], INK, { ink: 2 });
    const H = P.hatc, hx = { ink: 4, hatch: { from: [1, 0.2], len: 24, gap: 6.5, w: 3 } };
    if (P.hat === "cap") { shape([[-wd - 6, -28, 1], [wd + 2, -28, 1], [wd + 6, -48], [0, -64], [-wd - 10, -46]], H, hx); shape([[4, -31], [wd + 20, -32], [wd + 24, -24], [6, -22]], INK, { ink: 2 }); }
    if (P.hat === "beanie") { shape([[-wd - 2, -26, 1], [-wd + 2, -58], [2, -76], [wd - 2, -58], [wd + 3, -26, 1]], H, hx); shape(box(-wd - 5, -38, wd * 2 + 11, 15), H, { ink: 4 }); }
    if (P.hat === "sou") { shape([[-wd, -28], [-24, -62], [8, -70], [30, -56], [wd + 2, -30, 1], [wd + 26, -20], [0, -25], [-wd - 20, -8], [-wd - 32, 10, 1], [-wd - 24, -12]], H, hx); }
    if (P.hat === "boater") { shape([[-28, -34, 1], [30, -34, 1], [27, -64, 1], [-26, -64, 1]], H, { ink: 4, inside: () => fillOf(box(-40, -48, 80, 14), P.band || "#a9483a") }); shape(oval(2, -33, wd + 24, 8), H, { ink: 4 }); }
    if (P.hat === "scarf") { shape([[-wd - 8, 20], [-wd - 10, -28], [-10, -58], [26, -50], [wd + 2, -30, 1], [8, -34], [-18, -22], [-wd + 6, 8], [-20, 40, 1], [-42, 46]], H, hx); }
    if (P.hat === "bun") { shape(oval(-10, -62, 19, 16), P.hair || "#5a3b33", { ink: 4, hatch: { len: 14, gap: 6 } }); shape([[-wd - 7, 6], [-wd - 8, -30], [-6, -56], [wd - 2, -42], [wd + 3, -18, 1], [14, -36], [-16, -26], [-wd + 4, 8, 1]], P.hair || "#5a3b33", { ink: 4, hatch: { len: 18, gap: 6 } }); }
  }, moving ? 0.03 * Math.sin(wk * 2) : (P.tilt || 0));
  arm([ch[0] + 32 * W, ch[1] + 18], L, -1, P.hl); if (P.prop) P.prop(L);
}
const gull = (x, y, s, o = {}) => at(x, y, () => { const f = o.fly; 
  if (f !== undefined) { const u = Math.sin(f) * 34; shape([[-6, 0], [-34, -14 - u * 0.5], [-78, -6 - u], [-40, 2 - u * 0.2], [0, 12]], "#cfd4d2", { ink: 4 }); shape([[-44, 2], [-6, -10], [34, -12], [46, -2], [20, 12], [-20, 12]], "#f7f1e2", { ink: 4 }); shape([[0, -4], [20, -24 - u * 0.5], [56, -22 - u], [28, -4 - u * 0.2], [14, 6]], "#aab5b8", { ink: 4 }); }
  else { line([[-4, -2], [-4, 20], [6, 21]], 4, "#d9852e", { taper: 0 }); line([[9, -2], [9, 20], [19, 21]], 4, "#d9852e", { taper: 0 }); shape([[-62, -22], [-30, -40], [8, -44], [22, -64], [40, -66], [50, -52], [40, -30], [30, -6], [0, 4], [-30, -4]], "#f7f1e2", { ink: 4.5 }); shape([[-70, -24, 1], [-34, -36], [6, -32], [14, -16], [-20, -8]], "#9aa9ae", { ink: 4, hatch: { from: [0, 1], len: 12, gap: 7 } }); }
  if (f !== undefined) shape(oval(42, -7, 16, 14), "#f7f1e2", { ink: 4 }); const hx = f !== undefined ? [44, -4] : [36, -52]; fillOf(curve(oval(hx[0], hx[1] - 2, 3.6)), INK); shape([[hx[0] + 10, hx[1] - 4], [hx[0] + 30, hx[1] + 2], [hx[0] + 27, hx[1] + 8, 1], [hx[0] + 9, hx[1] + 6]], "#eea43a", { ink: 3.4 }); }, 0, (o.flip ? -1 : 1) * s, s);
