// "Pip and the penny": seven shots. draw(t, T) paints any moment; T holds the shot starts, the spoken words and loudness.
const W = 1920, H = 1080;
const ease = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const back = (u) => { u = clamp(u); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2; }; // overshoots, then settles
const inv = (a, b, t) => clamp((t - a) / (b - a));
// Poses as a list of [time, {changes}]: numbers glide with a little overshoot, words (hand and mouth shapes) switch.
function pose(t, keys, d = 0.3) {
  let P = { ...keys[0][1] };
  for (const [at, to] of keys.slice(1)) { if (t < at) break; const u = back((t - at) / (to.d || d)), v = (t - at) / (to.d || d); for (const k in to) { const a = P[k], b = to[k]; P[k] = typeof b === "number" && typeof a === "number" ? mix(a, b, u) : Array.isArray(b) && Array.isArray(a) ? b.map((x, i) => mix(a[i] ?? x, x, u)) : v > 0.35 || a === undefined ? b : a; } }
  return P;
}
const track = (t, keys) => { let v = keys[0][1]; for (let i = 1; i < keys.length; i++) { const [a, x] = keys[i - 1], [b, y] = keys[i]; if (t >= b) v = y; else if (t > a) { v = mix(x, y, ease((t - a) / (b - a))); break; } else break; } return v; };
const blink = (t, s = 0) => ((t + s) % 2.9 < 0.1 ? 0 : 1);
let T = null;
// Mouth shape from the letters of the word being said, held only while there is sound.
function say(who, t, idle) {
  const w = T.words.find((w) => w.who === who && t >= w.start - 0.03 && t < w.end + 0.05); if (!w) return idle;
  const loud = T.loud[Math.min(T.loud.length - 1, Math.floor(t * 50))]; if (loud < 0.1) return "M";
  const s = w.w.toLowerCase().replace(/[^a-z]/g, "").replace(/(.)\1/g, "$1"), ch = s[clamp(Math.floor((t - w.start + 0.03) / Math.max(0.08, w.end - w.start) * s.length), 0, s.length - 1)];
  return /[mbp]/.test(ch) ? "M" : /[fv]/.test(ch) ? "F" : /[ouwq]/.test(ch) ? "O" : /[ah]/.test(ch) ? "A" : /[eiy]/.test(ch) ? "E" : loud > 0.45 ? "A" : "E";
}
const shade = (x, y, rx, a = 0.3) => fade(a, () => fillOf(curve(oval(x, y, rx, rx * 0.14)), "#2a1638"));
const camera = (x, y, z, fn, r = 0) => { c.save(); c.translate(W / 2, H / 2); c.rotate(r); c.scale(z, z); c.translate(-x, -y); fn(); c.restore(); };
const money = (cents) => "$" + Math.floor(cents / 100).toLocaleString("en-US") + "." + String(Math.floor(cents % 100)).padStart(2, "0");
// A luggage label on a string keeps score.
function tag(t, day, amount, t0 = 0, kick = 0) {
  const u = back(inv(t0, t0 + 0.45, t)); if (u <= 0) return;
  at(350, mix(-260, 0, u), () => { line([[-30, -40], [-26, 60], [0, 84]], 5, "#8d5f2d", { taper: 0 }); line([[40, -40], [26, 60], [0, 84]], 5, "#8d5f2d", { taper: 0 });
    shape([[-60, 62, 1], [60, 62, 1], [236, 108, 1], [236, 262, 1], [-236, 262, 1], [-236, 108, 1]], "#f7e6bf", { ink: 7, shade: "#e2c48d", by: [0, -14] }); shape(oval(0, 86, 11), "#8d5f2d", { ink: 4 }); stroke(poly([[-218, 120], [218, 120], [218, 246], [-218, 246]]), 3, "#b5584a", { closed: true });
    word(0, 142, `DAY ${day} PAY`, 34, "#b5473a"); let s = 82; c.font = s + "px Hand"; while (c.measureText(amount).width > 400) c.font = --s + "px Hand"; at(0, 206, () => word(0, 0, amount, s, INK), 0, 1 + kick * 0.16); }, 0.04 * Math.sin(t * 2.1) * (2 - u));
}
// Impact: uneven puffs roll outwards and shrink, with a few speed lines on top.
const dust = (t, t0, x, y, n = 9, s = 1) => { const u = inv(t0, t0 + 0.6, t); if (u <= 0 || u >= 1) return; const e = 1 - (1 - u) ** 3;
  for (const side of [-1, 1]) for (let i = 0; i < Math.ceil(n / 3); i++) { const h = hash(i + side * 7, 5), r = (34 - i * 7) * (1 - u * 0.75) * s * (0.8 + 0.5 * h); if (r > 2) shape(scallop(x + side * (50 + e * (150 - i * 34)) * s, y - (8 + 46 * h * e + i * 12) * s, r, r * 0.8, 6, r * 0.22, h * 6, i), "#fbe9c6", { ink: 3, shade: "#e2c9a0", by: [-r * 0.2, -r * 0.3] }); }
  if (u < 0.55 && n > 6) for (let i = 0; i < 7; i++) { const a = Math.PI * (1.08 + i * 0.14), q = 70 + 150 * e; line([[x + Math.cos(a) * q * s, y + Math.sin(a) * q * 0.7 * s], [x + Math.cos(a) * (q + 46) * s, y + Math.sin(a) * (q + 46) * 0.7 * s]], 7 * (1 - u) * s, "#fff6d8"); } };
function burst(x, y, t, a = 0.5) { fade(a, () => at(x, y, () => { for (let i = 0; i < 20; i++) fillOf([[0, 0], [Math.cos(i * 0.31416) * 2400, Math.sin(i * 0.31416) * 2400], [Math.cos(i * 0.31416 + 0.157) * 2400, Math.sin(i * 0.31416 + 0.157) * 2400]], "#ffe9ae"); }, t * 0.12)); }

const SHOTS = {
  // 1. A close-up of the coin pulls out to the whole harbour, then pushes in on a very bad idea.
  penny(t, d) {
    const q = Math.floor(t * 12) / 12, idea = d - 1.45, z = track(t, [[0, 3.9], [0.55, 3.7], [1.9, 1.0], [idea - 0.1, 1.05], [idea + 0.75, 2.05], [d, 2.16]]), fx = track(t, [[0, 1240], [0.55, 1240], [1.9, 980], [idea, 980], [idea + 0.75, 975]]), fy = track(t, [[0, 602], [0.55, 602], [1.9, 560], [idea, 560], [idea + 0.75, 560]]);
    camera(fx, fy, z, () => { const cam = { x: 240 + t * 5, y: 110 };
      Harbour.draw(cam, q, { folk: (i, t) => (i > 4 ? { walk: null } : {}) }); gull(300 + t * 210, 150 - 30 * Math.sin(t), 0.8, { fly: q * 9 }); gull(1500 - t * 130, 240, 0.6, { fly: q * 8 + 2, flip: 1 });
      for (const [x0, v, o] of [[-180, 150, { hat: "cap", hatc: "#4a4a5e", coat: "#7c5a50", beard: 2 }], [1700, -120, { hat: "scarf", hatc: "#4f7a80", coat: "#8f6b58", skirt: 1, pants: "#54606a", face: "round" }]]) at(x0 + t * v, 775, () => folk({ ...o, walk: q * 6.5 }), 0, v < 0 ? -0.92 : 0.92, 0.92);
      const P = pose(q, [[0, { wind: 0.5, L: [104, -214], R: [-58, -112], hl: "pinch", hr: "fist", look: [0.75, -0.3], mouth: "smile", brow: 0.6, open: 1.1, slant: 0, browIn: 0, lean: 0, tilt: 0, squash: 1 }], [1.3, { L: [110, -222], look: [0.8, -0.4], brow: 0.9 }], [2.3, { look: [-0.2, 0], open: 1, tilt: -0.05, brow: 0.3 }], [idea - 0.15, { squash: 0.94, open: 0 }], [idea + 0.08, { squash: 1, open: 0.58, slant: 0.7, browIn: 0.9, brow: 0, mouth: "grin", look: [0.1, 0.1], L: [118, -192], lean: 0.05 }], [idea + 0.55, { look: [0.75, -0.1], tilt: 0.06 }]]);
      shade(970, 1012, 150); at(960, 1010, () => pip({ ...P, wind: 0.5 + 0.25 * Math.sin(q * 3.2), bob: 1.6 * Math.sin(q * 3), open: P.open * (blink(t) || 0.01), propTop: (h) => coin(h[0] + 30, h[1] - 20, 19, 0.1 * Math.sin(q * 3)) }), 0, 1.75); Harbour.front(cam, q); });
    const g = inv(0.35, 0.75, t); if (g > 0 && g < 1) at(960, 540, () => { for (let i = 0; i < 4; i++) { const a = i * 1.5708; line([[Math.cos(a) * 20, Math.sin(a) * 20], [Math.cos(a) * 190 * ease(g * 2), Math.sin(a) * 190 * ease(g * 2)]], 16 * (1 - g), "#fff6d8"); } }, 0.4 + g, 1); },
  // 2. The offer.
  offer(t, d) {
    const q = Math.floor(t * 12) / 12, w = (s, k = 0) => { const a = T.words.filter((w) => w.who === "pip" && w.w.toLowerCase().startsWith(s)); return a[k] ? a[k].start - T.now : 1e9; }, pen = w("penny"), dbl = w("double");
    const pay = w("just") - 0.06, cut = dbl - 0.2, leg = t < pay ? 0 : t < cut ? 1 : 2;
    const [fx, fy, z] = [[track(t, [[0, 1030], [pay, 960]]), 590, track(t, [[0, 1.05], [pay, 1.2]])], [track(t, [[pay, 905], [cut, 935]]), 540, track(t, [[pay, 1.72], [cut, 1.86]])], [track(t, [[cut, 560], [d, 590]]), 590, track(t, [[cut, 2.05], [cut + 0.2, 2.2], [d, 2.32]])]][leg];
    camera(fx, fy, z, () => { Cabin.draw(q);
      const C = pose(q, [[0, { look: [-0.2, 0.9], L: [-178, -222], hl: "flat", al: 3.1, R: [170, -226], hr: "fist", ar: 2.7, brow: 0, browIn: 0.5, tilt: 0, open: 0.55, mouth: "M" }], [0.7, { look: [-0.9, 0.4], tilt: -0.04, brow: 0.5, open: 0.8 }], [2.2, { browIn: 0.9, brow: 0, open: 0.55 }], [pen, { look: [-0.9, 0.5], brow: 1, browIn: -0.2, open: 1, tilt: -0.07 }], [dbl + 0.2, { open: 0.6, brow: 0.2, browIn: 0.2, mouth: "smile", tilt: 0 }]]);
      at(1240, 960, () => captain({ ...C, bob: 2 * Math.sin(q * 2), open: C.open * (blink(t, 1.1) || 0.01) }), 0, 1.28); Cabin.front(620, 580);
      shade(480, 1085, 150); crate(470, 1085, 1.35, "TEA");
      const P = pose(q, [[0, { look: [0.9, -0.5], R: [-70, -118], hr: "fist", L: [96, -160], hl: "open", brow: 0.5, lean: 0, tilt: 0, open: 1, browIn: 0, slant: 0 }], [0.25, { L: [40, -150], R: [-20, -120], hl: "fist", look: [0.9, 0], mouth: "grin" }], [pay, { L: [96, -170], R: [-70, -118], hl: "open", look: [0.9, -0.5] }], [pen - 0.25, { L: [112, -240], hl: "pinch", brow: 1, lean: 0.09, tilt: 0.05 }], [dbl - 0.15, { L: [70, -150], hl: "fist", lean: -0.05, brow: 0, tilt: -0.04 }], [dbl + 0.1, { L: [118, -236], hl: "point", al: -1.1, lean: 0.06, open: 0.66, slant: 0.5, browIn: 0.7, look: [0.9, -0.3] }], [dbl + 0.8, { L: [126, -190], hl: "open", al: -0.3 }]]);
      const sweep = t < pay ? Math.sin(q * 15) * inv(0.2, 0.4, t) * inv(pay, pay - 0.25, t) : 0; if (sweep) for (let i = 0; i < 3; i++) dust(t, 0.35 + i * 0.42, 330 - i * 20, 1080, 6, 0.55);
      const hop = Math.abs(Math.sin(inv(dbl, dbl + 0.3, t) * Math.PI)) * 22;
      at(470, 945 - hop, () => pip({ ...P, lean: P.lean + sweep * 0.1, R: [P.R[0] + sweep * 26, P.R[1]], L: [P.L[0] + (t < pay ? sweep * 26 : 5 * Math.sin(q * 5)), P.L[1] + 4 * Math.sin(q * 7)], mouth: say("pip", t + T.now, "smile"), bob: 2 * Math.sin(q * 4) + Math.abs(sweep) * 5, open: P.open * (blink(t, 0.6) || 0.01), propR: (h) => broom(h, 0.08 + 0.02 * Math.sin(q * 3) - sweep * 0.34), propTop: (h) => t > pen - 0.15 && t < dbl - 0.05 && coin(h[0] + 27, h[1] - 18, 20) }), 0, 1.42);
    }); },
  // 3. "Deal!": the captain laughs and brings his fist down.
  deal(t, d) {
    const q = Math.floor(t * 12) / 12, last = T.words.filter((w) => w.who === "captain" && w.w.toLowerCase().startsWith("deal"))[0], hit = (last ? last.start - T.now : 1.2) + 0.04, sh = Math.exp(-7 * Math.max(0, t - hit)) * (t > hit ? 1 : 0);
    camera(1190 + 16 * sh * Math.sin(t * 90), track(t, [[0, 470], [hit, 480], [hit + 0.3, 500]]) + 24 * sh * Math.cos(t * 80), track(t, [[0, 1.5], [hit - 0.1, 1.58], [hit + 0.12, 1.34], [d, 1.38]]), () => { Cabin.draw(q); if (t > hit) burst(1230, 420, t, 0.42 * (1 - inv(hit + 0.5, hit + 1.4, t)));
      const C = pose(q, [[0, { look: [-0.7, 0.4], L: [-178, -222], hl: "flat", al: 3.1, R: [170, -226], hr: "fist", ar: 2.7, brow: 1, browIn: -0.4, tilt: 0.1, open: 0.2, lean: 0 }], [0.5, { look: [-0.9, 0.5], open: 0.8, tilt: 0, L: [-150, -250], hl: "point", al: 3.3 }], [hit - 0.28, { L: [-150, -470], hl: "fist", al: -1.9, tilt: 0.08, d: 0.2 }], [hit - 0.06, { L: [-196, -226], al: 2.4, tilt: -0.08, open: 0.5, browIn: 0.6, d: 0.09 }], [hit + 0.4, { mouth: "smile", tilt: 0, open: 0.62 }]]), laugh = t < 0.75 ? Math.abs(Math.sin(t * 15)) * 11 : 0;
      at(1240, 960, () => captain({ ...C, L: [C.L[0] + 3 * Math.sin(q * 6), C.L[1] + (t < hit - 0.3 && t > 0.5 ? 9 * Math.sin(q * 11) : 0)], bob: -laugh, jig: laugh, mouth: say("captain", t + T.now, "smile") }), 0, 1.28); Cabin.front(620, 580 + 9 * sh); dust(t, hit, 990, 700, 9, 0.8);
      const f = t - hit; if (f > 0) { const y = 690 - Math.max(0, 520 * f - 900 * f * f) * (f < 0.58 ? 1 : 0); coin(1540, f < 0.58 ? y : 690, 30, f < 0.58 ? f * 16 : 0, f < 0.58 ? 0.4 + 0.6 * Math.abs(Math.cos(f * 20)) : 0.36); } else coin(1540, 690, 30, 0, 0.36);
      at(1700, 690, () => { shape([[-30, 0, 1], [-34, -44], [34, -44], [30, 0, 1]], "#2d3348", { ink: 5 }); line([[6, -44], [30, -120], [64, -168]], 8, "#f6ecd4", { taper: 0.4 }); }); }); },
  // 4. Week one on the blotter: seven little stacks, each twice the last.
  week(t, d) {
    const q = Math.floor(t * 12) / 12; c.save(); camera(960 + t * 14, 540, 1.04 + t * 0.012, () => {
      grad(-60, -60, 2100, 1260, "#a5663f", "#935636", "#7b452f"); for (let i = 0; i < 9; i++) { line([[-60, 20 + i * 140], [900, 26 + i * 140], [2100, 16 + i * 140]], 5, "#6b3b2c", { taper: 0 }); for (let k = 0; k < 6; k++) line([[hash(k, i) * 1900, 60 + i * 140], [hash(k, i) * 1900 + 160, 66 + i * 140]], 3, "#7f4a31"); }
      shape([[130, 150, 1], [1800, 130, 1], [1830, 950, 1], [110, 970, 1]], "#2f5b57", { ink: 8, shade: "#24484a", by: [-18, -18] }); stroke(poly([[165, 185], [1766, 166], [1792, 916], [147, 934]]), 5, "#d9a648", { closed: true });
      at(960, 250, () => { shape([[-620, -74, 1], [630, -84, 1], [636, 66, 1], [-626, 74, 1]], "#f7e6bf", { ink: 6, shade: "#e2c48d", by: [-8, -12] }); word(0, -4, "WEEK ONE", 104, "#b5473a"); }, -0.015);
      const beat = (d - 1.5) / 7; let sum = 0; for (let i = 0; i < 7; i++) { const t0 = 0.12 + i * beat, x = 260 + i * 206 + (i === 6 ? 78 : 0) + (i === 5 ? 16 : 0), n = 2 ** i, u = inv(t0, t0 + 0.3, t); if (u <= 0) continue; sum += n; const cols = Math.ceil(n / 16);
        shade(x + 10, 812, 60 + cols * 34, 0.35); for (let k = cols - 1; k >= 0; k--) { const m = Math.min(16, n - k * 16), dx = (k - (cols - 1) / 2) * 66, dy = 0; for (let j = 0; j < m; j++) { const v = clamp(u * 1.6 - j / m * 0.6), drop = (1 - ease(v)) * 150; if (v > 0) coin(x + dx + 2.5 * noise(j * 0.9, i + k), 796 + dy - j * 15 - drop, 36, 0, 0.36); } }
        at(x, 884, () => word(0, 0, n < 100 ? n + "¢" : "", 58, "#fbe9c0"), 0, back(u)); }
      at(1540, 400, () => { const u = back(inv(d - 1.25, d - 0.95, t)); if (u > 0) at(0, 0, () => { shape(scallop(0, 0, 176, 104, 16, 18), "#f6b92e", { ink: 7, shade: "#d98b1b", by: [-10, -12] }); word(0, 4, "$1.27", 120, INK); }, -0.1, u); });
    }); c.restore(); },
  // 5. Day twenty: money arrives through the roof.
  twenty(t, d) {
    const q = Math.floor(t * 12) / 12, n = clamp(Math.floor(track(t, [[0.1, 8], [1.35, 20]])), 8, 20), rise = ease(inv(0.3, d, t)), sh = 3 * Math.sin(t * 47) * inv(0.6, 1.5, t);
    camera(1060 + sh, 560 + sh * 0.7, track(t, [[0, 1.3], [d, 1.0]]), () => { Cabin.draw(q + Math.sin(t * 20) * 0.1); Coins.rain(t, 46, 640, 1800, -120, 900, 5, 1.5);
      const C = pose(q, [[0, { look: [0.1, -0.9], L: [-170, -226], hl: "flat", al: 3.1, R: [170, -226], hr: "flat", ar: 0.2, brow: 1.2, browIn: -0.5, tilt: 0, open: 1.1, mouth: "gasp" }], [0.9, { L: [-190, -420], al: -2, hl: "open", R: [200, -420], ar: -1.1, hr: "open", look: [-0.5, 0.6] }], [1.9, { L: [-210, -380], R: [190, -450], look: [0.6, 0.5], tilt: 0.06 }]], 0.2);
      at(1240, 960, () => captain({ ...C, L: [C.L[0] + 34 * Math.sin(q * 13) * inv(0.9, 1.3, t), C.L[1] + 30 * Math.cos(q * 11) * inv(0.9, 1.3, t)], R: [C.R[0] + 32 * Math.cos(q * 12) * inv(0.9, 1.3, t), C.R[1] + 34 * Math.sin(q * 14) * inv(0.9, 1.3, t)], look: [0.9 * Math.sin(q * 5), C.look[1]], bob: 5 * Math.sin(q * 17) }), 0, 1.28); Cabin.front(620, 580);
      const y = mix(1130, 690, rise); Coins.heap([[500, y + 260], [760, y + 90], [1010, y - 20], [1240, y - 70 * rise], [1480, y - 10], [1740, y + 60], [2040, y + 30], [2240, y + 90]], 1260, t, 4);
      crate(430, 1085, 1.35, "TEA"); at(430, 945, () => pip({ ...pose(q, [[0, { look: [0.9, -0.3], R: [-70, -118], hr: "fist", L: [80, -130], hl: "fist", mouth: "smile", open: 0.7, slant: 0.4, browIn: 0.5, lean: 0 }], [1.2, { L: [70, -286], hl: "point", al: -1.5, mouth: "grin", lean: -0.05 }], [2.5, { L: [104, -206], hl: "open", al: -0.9, lean: 0.06 }], [3.2, { look: [0.1, 0], open: 0.5 }]]), bob: 3 * Math.sin(q * 6), tilt: 0.05 * Math.sin(q * 6), propR: (h) => broom(h, 0.08) }), 0, 1.42); Coins.rain(t + 3, 9, 200, 1900, -200, 1250, 9, 1.7); });
    tag(t, n, money(2 ** (n - 1)), 0, Math.max(0, 1 - (t * 9) % 1) * (n < 20 ? 1 : 0)); },
  // 6. Day thirty: the harbour is gone.
  thirty(t, d) {
    const q = Math.floor(t * 12) / 12, n = clamp(Math.floor(track(t, [[0.05, 21], [1.0, 30]])), 21, 30), up = back(inv(0.0, 0.9, t)), cam = { x: 300 + t * 8, y: 110 }, pw = T.words.find((w) => w.w.toLowerCase().startsWith("pennies")), pn = pw ? pw.start - T.now - 0.3 : d - 1;
    camera(track(t, [[0, 1000], [1.0, 960], [pn, 960], [pn + 0.4, 1000]]), track(t, [[0, 600], [1.0, 540], [pn, 548], [pn + 0.4, 560]]), track(t, [[0, 1.9], [0.25, 1.9], [1.0, 1.0], [pn, 1.07], [pn + 0.4, 1.95], [d, 2.03]]), () => { Harbour.draw(cam, q, { sink: 210 * up, folk: (i) => ({ open: 1.1, brow: 1.4, mouth: "gasp", look: [0, 0.6] }) }); for (let i = 0; i < 5; i++) gull(200 + i * 360 + t * (120 + i * 25), 120 + 70 * hash(i, 2), 0.7, { fly: q * 11 + i });
      const k = (1 - up) * 620 + 9 * Math.sin(t * 2.2); Coins.heap([[-120, 560 + k], [200, 620 + k], [520, 690 + k], [800, 640 + k], [1150, 700 + k], [1500, 600 + k], [1800, 640 + k], [2100, 590 + k]], 1300, t, 2, 1);
      for (const [x, y, o] of [[250, 850, { hat: "sou", hatc: "#c99b3d", coat: "#b98a3c", beard: 1 }], [640, 905, { hat: "boater", hatc: "#ead49d", coat: "#4f6f78", beard: 2 }], [1640, 850, { hat: "scarf", hatc: "#a3513f", coat: "#6d8078", face: "round" }]]) at(x, y + k + 4 * Math.sin(q * 5 + x), () => { c.save(); c.beginPath(); c.rect(-200, -600, 400, 430); c.clip(); folk({ ...o, open: 1.15, brow: 1.4, mouth: "gasp", look: [0.3, -0.4], L: [70, -400], R: [-72, -380 + 20 * Math.sin(q * 9)], hl: "open", hr: "open" }); c.restore(); for (let i = 0; i < 40; i++) at(i < 14 ? -82 + i * 12.6 : (hash(i, x) - 0.5) * 200, i < 14 ? -184 - 12 * hash(i, x + 2) : -174 + 50 * hash(i, x + 1), () => flat(20 + 7 * hash(i, 3), i + x, 1), hash(i, 8) - 0.5, 1, 0.4 + 0.5 * hash(i, 9)); }, 0, 1.05);
      Coins.heap([[-120, 820 + k], [220, 800 + k], [560, 860 + k], [860, 760 + k], [1000, 735 + k], [1160, 770 + k], [1480, 860 + k], [1800, 800 + k], [2100, 830 + k]], 1400, t, 7);
      at(1000, 742 + k - Math.abs(Math.sin(inv(0.75, 1.2, t) * Math.PI)) * 60, () => pip({ ...pose(q, [[0, { look: [0, -0.2], L: [92, -130], R: [-92, -130], hl: "open", hr: "open", mouth: "gasp", open: 1.1, brow: 1, slant: 0, browIn: 0 }], [1.05, { L: [88, -270], R: [-90, -268], al: -1.2, ar: -1.9, mouth: "grin", open: 0.85, brow: 0.8, look: [0.3, 0] }], [pn + 0.15, { L: [104, -176], R: [-104, -174], al: -0.5, ar: -2.6, open: 0.6, slant: 0.4, browIn: -0.4, brow: 1, look: [0, 0], mouth: "smirk", tilt: 0.1 }]]), wind: 0.8 + 0.3 * Math.sin(q * 4), bob: 2 * Math.sin(q * 3) + (t > 1 && t < pn ? -Math.abs(Math.sin(q * 9)) * 12 : 0) }), 0, 1.15);
      Coins.rain(t, 40, -60, 1980, -200, 1000, 6, 1.5); });
    if (t < pn + 0.1) tag(t, n, money(2 ** (n - 1)), -1, Math.max(0, 1 - (t * 10) % 1) * (n < 30 ? 1 : 0)); },
  // 7. Regret.
  regret(t, d) {
    const q = Math.floor(t * 12) / 12, ask = (T.words.filter((w) => w.who === "pip").slice(-3)[0]?.start ?? 1e9) - T.now, land = d - 0.62, f = inv(land - 0.45, land, t), bop = t > land ? Math.exp(-9 * (t - land)) * 16 : 0;
    const G = T.words.filter((w) => w.who === "captain").slice(-5), own = (G[0]?.start ?? 1e9) - T.now - 0.12, oops = (G[4]?.start ?? 1e9) - T.now, back2 = ask - 0.42, close = t >= own && t < back2, hop = Math.sin(Math.PI * inv(oops, oops + 0.3, t)); // his confession gets its own close-up
    camera(close ? 1030 : track(t, [[0, 960], [back2, 940], [ask + 0.1, 900]]), close ? 650 : 560, close ? 1.72 + 0.05 * (t - own) : track(t, [[0, 1.12], [back2, 1.14], [ask + 0.1, 1.08], [d, 1.1]]), () => { Harbour.draw({ x: 420, y: 60 }, q, { sink: 210, folk: () => ({ open: 0 }) });
      Coins.heap([[-160, 520], [300, 600], [700, 660], [1150, 640], [1600, 560], [2120, 500]], 1300, t, 11, 1);
      const C = pose(q, [[0, { look: [0, 0.3], open: 1.05, brow: 0.5, browIn: 1.2, droop: 0.5, tilt: 0 }], [own, { look: [0, -0.1], open: 0.95, browIn: 1.9, droop: 0.8 }], [oops, { look: [0.1, 0.5], tilt: 0.05, droop: 1 }], [ask - 0.2, { look: [-0.9, 0.1], open: 0.85, tilt: 0 }], [ask + 0.6, { open: 0.5, browIn: 1.5, tilt: 0.05 }]]);
      at(1060, 1285 + bop + 2 * Math.sin(q * 2), () => { captain({ ...C, mouth: say("captain", t + T.now, "sad"), L: [-60, -100], R: [60, -100] }); at(44, -534 - 34 * hop, () => gull(0, 0, 0.62, { flip: Math.floor(t / 1.3) % 2 }), t % 1.3 < 0.25 ? 0.16 * Math.sin(t * 40) : 0); if (f > 0) coin(-46, f < 1 ? mix(-1150, -541, f * f) : -541, 20, f < 1 ? t * 14 : 0, f < 1 ? 0.5 + 0.5 * Math.sin(t * 20) : 0.36); }, 0, 1.55);
      const pu = back(inv(ask - 0.35, ask, t)); if (pu > 0) at(mix(-260, 360, pu), 1040, () => pip({ look: [0.9, 0], open: 0.72, slant: 0.4, browIn: 0.5, brow: 0.3, lean: 0.14, tilt: 0.1, L: [116, -232], hl: "open", al: -0.6, R: [-60, -110], wind: 0.5 + 0.2 * Math.sin(q * 4), mouth: say("pip", t + T.now, "grin"), bob: 2 * Math.sin(q * 4) }), 0, 1.9);
      Coins.heap([[-160, 860], [200, 905], [560, 930], [820, 850], [1060, 880], [1300, 845], [1660, 890], [2120, 830]], 1500, t, 13); }); },
};
// A coin spins up to the lens and hides the cut.
function wipe(u) { if (u <= -1 || u >= 1) return; const r = 1500 * (1 - Math.abs(u)) ** 1.5; if (r > 20) at(960 + u * 420, 540, () => { // clean rings: brush roughness would look torn at this size
    c.rotate(u * 0.7); for (const [y, k, f] of [[7, 107, INK], [7, 103, "#7a3b1e"], [0, 103, INK], [0, 99, "#b9602a"]]) { c.fillStyle = f; c.beginPath(); c.arc(0, y, k, 0, 7); c.fill(); }
    c.fillStyle = "#d97f3a"; c.beginPath(); c.arc(-4, -4, 93, 0, 7); c.fill(); c.strokeStyle = "#8d4822"; c.lineWidth = 6; c.beginPath(); c.arc(0, 0, 72, 0, 7); c.stroke(); c.lineWidth = 17; c.lineJoin = c.lineCap = "round"; c.beginPath(); c.moveTo(-22, -24); c.lineTo(6, -45); c.lineTo(6, 42); c.moveTo(-20, 42); c.lineTo(32, 42); c.stroke();
    c.strokeStyle = "#ffcf94"; c.lineWidth = 6; c.beginPath(); c.arc(0, 0, 85, 3.4, 4.3); c.stroke(); }, 0, r / 100); }
function setup() { Harbour.build(); Cabin.build(); Coins.build(); }
function draw(t, timing, f) {
  T = timing; const S = T.shots, i = Math.max(0, S.findLastIndex((s) => t >= s.start)), s = S[i]; T.now = s.start;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = "#1d1a2b"; c.fillRect(0, 0, W, H);
  // whip: smear the first and last frames of a shot sideways
  SHOTS[s.shot](t - s.start, s.end - s.start);
  for (const k of S.slice(1)) if (k.cut === "coin") wipe((t - k.start) / 0.28);
  Finish(W, H, f);
}
