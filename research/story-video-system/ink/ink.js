// Ink engine: shapes with hand-inked outlines of changing thickness, woodcut hatching, flat shade and print texture.
// Everything is drawn on a 2D canvas from point lists, so a pose is just numbers.
const INK = "#1d1a2b";
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const mix = (a, b, u) => a + (b - a) * u;
const hash = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 74.7) * 43758.5453; return x - Math.floor(x); };
const noise = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return mix(hash(i, s), hash(i + 1, s), u) * 2 - 1; };
let c = null; // the current drawing context
const on = (ctx, fn) => { const keep = c; c = ctx; fn(); c = keep; };
const layer = (w, h, fn, k = 1) => { const cv = document.createElement("canvas"); cv.width = w * k; cv.height = h * k; const x = cv.getContext("2d"); x.scale(k, k); on(x, fn); cv.w = w; cv.h = h; return cv; };
const at = (x, y, fn, rot = 0, sx = 1, sy = sx) => { c.save(); c.translate(x, y); if (rot) c.rotate(rot); if (sx !== 1 || sy !== 1) c.scale(sx, sy); fn(); c.restore(); };
const fade = (a, fn) => { c.save(); c.globalAlpha *= a; fn(); c.restore(); };

// Smooth curve through points. A point with a third value is a sharp corner.
function curve(pts, closed = true, step = 7) {
  const m = c && c.getTransform(), z = m ? Math.hypot(m.a, m.b) : 1; if (z > 1) step /= Math.min(z, 4); // finer when the camera is close
  const n = pts.length, out = [], P = (i) => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const b = P(i), d = P(i + 1), a = b[2] ? b : P(i - 1), e = d[2] ? d : P(i + 2);
    const len = Math.hypot(d[0] - b[0], d[1] - b[1]), k = Math.max(1, Math.round(len / step));
    for (let j = 0; j < k; j++) {
      const t = j / k, t2 = t * t, t3 = t2 * t;
      const q = (z) => 0.5 * (2 * b[z] + (d[z] - a[z]) * t + (2 * a[z] - 5 * b[z] + 4 * d[z] - e[z]) * t2 + (3 * b[z] - a[z] - 3 * d[z] + e[z]) * t3);
      out.push([q(0), q(1)]);
    }
  }
  if (!closed) out.push(pts[n - 1].slice(0, 2));
  return out;
}
const poly = (pts, step = 12) => curve(pts.map((p) => [p[0], p[1], 1]), true, step);
const box = (x, y, w, h) => [[x, y, 1], [x + w, y, 1], [x + w, y + h, 1], [x, y + h, 1]];
const oval = (x, y, rx, ry = rx, k = 10, rot = 0) => Array.from({ length: k }, (_, i) => { const a = i / k * 6.2832, u = Math.cos(a) * rx, v = Math.sin(a) * ry; return [x + u * Math.cos(rot) - v * Math.sin(rot), y + u * Math.sin(rot) + v * Math.cos(rot)]; });
const trace = (line) => { c.beginPath(); line.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); };
const fillOf = (line, col) => { trace(line); c.fillStyle = col; c.fill(); };

// One brush stroke: a filled ribbon whose width wanders and, if open, tapers at the ends.
let BOIL = 0;
function stroke(line, w, col = INK, { closed = false, taper = closed ? 0 : 0.9, seed = 1, rough = 0.3 } = {}) {
  const n = line.length; if (n < 2) return;
  const L = [], R = []; let s = 0;
  for (let i = 0; i < n; i++) {
    const p = line[i], a = line[closed ? (i - 1 + n) % n : Math.max(0, i - 1)], b = line[closed ? (i + 1) % n : Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    if (i) s += Math.hypot(p[0] - line[i - 1][0], p[1] - line[i - 1][1]);
    const u = i / (n - 1), end = closed ? 1 : mix(1, Math.min(1, Math.min(u, 1 - u) * 5 + 0.12), taper);
    // heavier underneath and on the right, as if lit from the top left
    const heavy = 1 + 0.3 * (closed ? clamp(-dx * 0.8 + dy * 0.5, -1, 1) : 0);
    const h = w / 2 * end * heavy, r1 = rough * noise(s / 23, seed + BOIL) + rough * 0.5 * noise(s / 6, seed + 5 + BOIL), r2 = rough * noise(s / 19, seed + 9 + BOIL);
    L.push([p[0] + dy * h * (1 + r1), p[1] - dx * h * (1 + r1)]); R.push([p[0] - dy * h * (1 + r2), p[1] + dx * h * (1 + r2)]);
  }
  c.beginPath();
  L.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p));
  if (closed) { c.closePath(); R.reverse().forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); } else for (let i = n - 1; i >= 0; i--) c.lineTo(...R[i]);
  c.closePath(); c.fillStyle = col; c.fill("evenodd");
}
const line = (pts, w = 4, col = INK, o = {}) => stroke(curve(pts, false, 6), w, col, { seed: pts[0][0] * 0.7 + pts[0][1], ...o });

// Woodcut ticks growing inward from the shaded side of an outline.
function ticks(line, { from = [1, 0.35], len = 26, gap = 7, w = 3.4, col = INK, seed = 3, ang = null }) {
  const n = line.length, fl = Math.hypot(...from); let area = 0, s = 0, next = gap * 0.5;
  for (let i = 0; i < n; i++) { const a = line[i], b = line[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
  const sg = area > 0 ? 1 : -1; c.fillStyle = col;
  for (let i = 0; i < n; i++) {
    const a = line[i], b = line[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    const nx = dy / d * sg, ny = -dx / d * sg, face = (nx * from[0] + ny * from[1]) / fl;
    while (next <= s + d) {
      const u = (next - s) / d, x = a[0] + dx * u, y = a[1] + dy * u; next += gap * (0.8 + 0.4 * hash(next, seed));
      if (face < 0.25) continue;
      const l = len * (0.45 + 0.75 * hash(next, seed + 2)) * clamp(face * 1.5), tx = ang === null ? -nx : Math.cos(ang), ty = ang === null ? -ny : Math.sin(ang), h = w / 2;
      c.beginPath(); c.moveTo(x - ty * h - tx * 3, y + tx * h - ty * 3); c.quadraticCurveTo(x + tx * l * 0.5 - ty * h * 0.8, y + ty * l * 0.5 + tx * h * 0.8 - 1.5, x + tx * l, y + ty * l); c.lineTo(x + ty * h - tx * 3, y - tx * h - ty * 3); c.fill();
    }
    s += d;
  }
}
// The workhorse: fill, flat shade (the same shape pushed toward the light), anything drawn inside, ticks, outline.
function shape(pts, fill, o = {}) {
  const l = o.raw ? pts : curve(pts, true, o.step || 7);
  fillOf(l, fill);
  if (o.shade || o.hatch || o.inside) {
    c.save(); trace(l); c.clip();
    if (o.shade) { const [sx, sy] = o.by || [-16, -6]; c.beginPath(); l.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); const q = l.map((p) => [p[0] + sx, p[1] + sy]); q.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fillStyle = o.shade; c.fill("evenodd"); }
    if (o.inside) o.inside();
    if (o.hatch) ticks(l, o.hatch === true ? {} : o.hatch);
    c.restore();
  }
  if (o.ink !== 0) stroke(l, o.ink || 5, o.col || INK, { closed: true, seed: o.seed || pts.length + pts[0][0] * 0.1 });
  return l;
}
const word = (x, y, t, size, col = INK, align = "center", rot = 0) => at(x, y, () => { c.font = `${size}px Hand`; c.textAlign = align; c.textBaseline = "middle"; c.fillStyle = col; c.strokeStyle = col; c.lineWidth = size * 0.035; c.lineJoin = "round"; c.fillText(t, 0, 0); c.strokeText(t, 0, 0); }, rot);

// Print finish: paper fibre, speckle and worn scratches, plus soft warm light falling off to the corners.
const Finish = (() => {
  let tex = [], vig;
  const make = (W, H) => {
    for (let k = 0; k < 3; k++) tex.push(layer(W, H, () => {
      const im = c.createImageData(W, H), d = im.data;
      for (let i = 0; i < W * H; i++) { const x = i % W, y = (i / W) | 0, v = (Math.random() - 0.5) * 20 + 5 * noise(x / 90 + k * 7, y >> 2) ; d[i * 4] = v > 0 ? 255 : 40; d[i * 4 + 1] = v > 0 ? 244 : 26; d[i * 4 + 2] = v > 0 ? 220 : 50; d[i * 4 + 3] = Math.abs(v) * 2.1; }
      c.putImageData(im, 0, 0);
      for (let i = 0; i < 260; i++) { c.fillStyle = Math.random() < 0.6 ? "rgba(255,244,215,.5)" : "rgba(40,26,40,.35)"; c.beginPath(); c.arc(Math.random() * W, Math.random() * H, 0.5 + Math.random() * 1.2, 0, 7); c.fill(); }
      for (let i = 0; i < 26; i++) { c.fillStyle = "rgba(255,246,222,.16)"; c.fillRect(Math.random() * W, Math.random() * H, 30 + Math.random() * 160, 1.6); }
    }));
    vig = layer(W, H, () => { const g = c.createRadialGradient(W * 0.48, H * 0.45, H * 0.35, W / 2, H / 2, W * 0.66); g.addColorStop(0, "rgba(255,238,200,.10)"); g.addColorStop(0.5, "rgba(90,50,60,0)"); g.addColorStop(1, "rgba(44,22,52,.42)"); c.fillStyle = g; c.fillRect(0, 0, W, H); });
  };
  return (W, H, f) => { if (!vig) make(W, H); c.drawImage(vig, 0, 0); c.drawImage(tex[Math.floor(f / 3) % 3], 0, 0); };
})();
