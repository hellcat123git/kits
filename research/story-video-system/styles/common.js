// Shared by every style sample: timing, easing and one puppet whose look is decided by a "piece" painter.
const W = 1920, H = 1080;
const ease = (u) => { u = clamp(u); return u * u * (3 - 2 * u); }, inv = (a, b, t) => clamp((t - a) / (b - a));
const back = (u) => { u = clamp(u); return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2; };
const track = (t, k) => { let v = k[0][1]; for (let i = 1; i < k.length; i++) { const [a, x] = k[i - 1], [b, y] = k[i]; if (t >= b) v = y; else { if (t > a) v = mix(x, y, ease((t - a) / (b - a))); break; } } return v; };
const camera = (x, y, z, fn, r = 0) => { c.save(); c.translate(W / 2, H / 2); c.rotate(r); c.scale(z, z); c.translate(-x, -y); fn(); c.restore(); };
const IMG = {}; // pictures from assets.js
const load = async () => { for (const k in (typeof ASSETS === "undefined" ? {} : ASSETS)) { if (k === "font") { const f = new FontFace("Cut", `url(${ASSETS[k]})`); document.fonts.add(await f.load()); continue; } const i = new Image(); i.src = ASSETS[k]; await i.decode(); IMG[k] = i; } for (const k in (typeof FONTS === "undefined" ? {} : FONTS)) { const f = new FontFace(k, `url(${FONTS[k]})`); document.fonts.add(await f.load()); } };
const money = (n) => "$" + (Math.floor(n) / 100).toLocaleString("en-US", { minimumFractionDigits: 2 });
// spoken moments in the sample: the opening (0 to 5.11) and day thirty (5.11 to 9.8)
const SAY = { pip: 1.17, one: 2.25, terrible: 3.69, day: 5.8, more: 6.47, million: 7.33, pennies: 8.44 }, CUT = 5.113, END = 9.79;

// a bent limb as one outline: shoulder, elbow pull, hand
function limb(S, E, D, w0, w1) { const L = [], R = []; for (let i = 0; i <= 14; i++) { const u = i / 14, v = 1 - u, p = [0, 1].map((k) => v * v * S[k] + 2 * u * v * E[k] + u * u * D[k]), d = [0, 1].map((k) => 2 * v * (E[k] - S[k]) + 2 * u * (D[k] - E[k])), n = Math.hypot(...d) || 1, w = mix(w0, w1, u) / 2; L.push([p[0] + d[1] / n * w, p[1] - d[0] / n * w]); R.unshift([p[0] - d[1] / n * w, p[1] + d[0] / n * w]); } return [...L, ...R]; }
const puff = (x, y, r, n, b, s = 0) => { const o = []; for (let i = 0; i < n * 8; i++) { const a = i / (n * 8) * 6.2832, k = r + b * Math.abs(Math.sin(a * n / 2 + s)); o.push([x + Math.cos(a) * k, y + Math.sin(a) * k * 0.96]); } return o; };

// The kid, feet at 0,0, about 470 tall. piece(name, points, colour, options) does the painting.
function kid(piece, p) {
  const P = { L: [150, -250], R: [-110, -110], bL: [96, -150], bR: [-150, -190], look: [0.3, 0], open: 1, brow: 0, slant: 0, mouth: "smile", tilt: 0, lean: 0, wind: 0, bob: 0, held: null, ...p }, b = P.bob;
  for (const x of [-34, 30]) { piece("leg", limb([x, -96 + b], [x, -60], [x, -26], 40, 36), P.c.sock, { stripe: P.c.stripe }); piece("boot", curve([[x - 24, -42, 1], [x + 22, -42, 1], [x + 26, -18], [x + 52, -10], [x + 50, 4, 1], [x - 26, 4, 1]]), P.c.boot, {}); }
  at(0, b - 90, () => at(0, 90, () => {
    piece("arm", limb([-58, -214], P.bR, P.R, 54, 46), P.c.coat2, {}); piece("hand", curve(oval(...P.R, 24)), P.c.skin, {});
    const f = 14 * Math.sin(P.wind * 2), g = 12 * Math.sin(P.wind * 2 + 1.4); piece("scarf", curve([[-30, -262, 1], [-96, -268 + f * 0.5], [-176, -246 + f, 1], [-170, -200 + g, 1], [-92, -222 + f * 0.5], [-26, -218, 1]]), P.c.scarf, { stripe: P.c.stripe, across: 1 });
    piece("coat", curve([[-56, -240], [0, -250], [56, -240], [86, -150], [106, -76, 1], [0, -66], [-106, -76, 1], [-84, -150]]), P.c.coat, { big: 1 });
    piece("line", limb([8, -236], [14, -150], [10, -74], 5, 5), P.c.coat3, { small: 1 }); for (const y of [-196, -154, -112]) piece("button", curve(oval(-14, y, 9)), P.c.white, { small: 1 });
    piece("pocket", curve([[44, -136, 1], [84, -132, 1], [88, -96], [50, -98, 1]]), P.c.coat2, { small: 1 });
    at(0, -262, () => {
      piece("hair", puff(-6, -98, 112, 11, 20), P.c.hair, { big: 1 }); piece("ear", curve(oval(-84, -66, 21, 27)), P.c.skin2, {});
      piece("face", curve([[-78, -120], [-40, -152], [30, -154], [78, -118], [86, -62], [62, -14], [10, 6], [-44, -6], [-80, -52]]), P.c.skin, { big: 1 });
      piece("fringe", curve([[-92, -84, 1], [-98, -146], [-50, -190], [30, -194], [88, -152], [92, -108, 1], [70, -136], [50, -120, 1], [28, -142], [4, -122, 1], [-22, -142], [-44, -116, 1], [-66, -130]]), P.c.hair2, {});
      const [lx, ly] = P.look; for (const [x, r, s] of [[-18, 27, -1], [44, 24, 1]]) { piece("eye", curve(oval(x, -72, r, r * 1.08)), P.c.white, { small: 1, edge: 1 });
        if (P.open > 0.08) piece("pupil", curve(oval(x + lx * 11, -72 + ly * 12, 10.5)), P.c.dark, { small: 1 });
        if (P.open < 0.97) { const y = mix(-72 + r * 1.08, -72 - r * 1.08, P.open); c.save(); trace(curve(oval(x, -72, r + 2, r * 1.08 + 2))); c.clip(); piece("lid", [[x - 40, -120], [x + 40, -120], [x + 40, y + s * P.slant * 9], [x - 40, y - s * P.slant * 9]], P.c.skin2, { small: 1 }); c.restore(); }
        piece("brow", limb([x - 22, -108 - P.brow * 12 - s * P.slant * 9], [x, -118 - P.brow * 12], [x + 22, -108 - P.brow * 12 + s * P.slant * 9], 9, 9), P.c.hair2, { small: 1 }); }
      piece("nose", curve([[14, -56], [30, -42], [22, -30], [6, -34]]), P.c.skin2, { small: 1 }); fade(0.75, () => { piece("cheek", curve(oval(-42, -36, 17, 11)), P.c.cheek, { small: 1 }); piece("cheek", curve(oval(66, -38, 13, 10)), P.c.cheek, { small: 1 }); });
      if (P.mouth === "grin") { const m = curve([[-24, -30, 1], [16, -23], [56, -34, 1], [45, -8], [14, 0], [-12, -6]]); piece("mouth", m, P.c.white, { small: 1, edge: 1 }); for (const x of [-4, 16, 36]) piece("line", limb([x, -26], [x, -14], [x - 1, -3], 2.5, 2.5), P.c.dark, { small: 1 }); piece("line", limb([-18, -17], [16, -10], [51, -20], 2.5, 2.5), P.c.dark, { small: 1 }); }
      else if (P.mouth === "gasp") piece("mouth", curve(oval(18, -10, 15, 19)), P.c.dark, { small: 1 });
      else piece("mouth", limb([-16, -20], [18, 6], [50, -24], 6, 6), P.c.dark, { small: 1 });
    }, P.tilt);
    piece("neck", curve([[-62, -262], [0, -246], [62, -264], [68, -232], [0, -212], [-64, -228]]), P.c.scarf, { stripe: P.c.stripe, across: 1 });
    if (P.held) P.held(P.L); piece("arm", limb([54, -212], P.bL, P.L, 54, 46), P.c.coat, {}); piece("hand", curve(oval(...P.L, 25)), P.c.skin, {}); piece("thumb", curve(oval(P.L[0] + 12, P.L[1] - 20, 9, 16, 9, 0.4)), P.c.skin, { small: 1 });
  }), P.lean);
}
// A heap of coins under a ridge, painted once: far coins first so near ones overlap them.
const heap = (w, h, ridge, n, r, paint, k = 1, seed = 1) => layer(w, h, () => { const L = Array.from({ length: n }, (_, i) => { const x = hash(i, seed) * (w + 80) - 40, d = hash(i, seed + 1) ** 1.25; return [x, ridge(x) + d * (h - ridge(x)) + r * 0.5, i, d]; }).sort((a, b) => a[1] - b[1] + (a[3] < 0.03 ? -1 : 0)); for (const [x, y, i] of L) at(x, y, () => paint(r, i), (hash(i, seed + 3) - 0.5) * 1.1, 1, 0.34 + 0.5 * hash(i, seed + 4)); }, k);
