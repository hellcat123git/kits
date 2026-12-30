// One fully detailed 1920x1080 frame: the bakery. All original art, drawn by code.
(function () {
const K = "#22161f";
const p = (d, f, w = 5, x = "") => `<path d="${d}" fill="${f}" stroke="${K}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const n = (d, f, x = "") => `<path d="${d}" fill="${f}" ${x}/>`;
const l = (d, w = 4, c = K, x = "") => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const r = (x, y, w, h, f, sw = 5, rx = 4) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${f}" stroke="${K}" stroke-width="${sw}"/>`;
const el = (cx, cy, rx, ry, f, sw = 5, x = "") => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${f}" stroke="${K}" stroke-width="${sw}" ${x}/>`;
let uid = 0;
const hatch = (d, pat = "h") => { const id = "c" + uid++; return `<clipPath id="${id}"><path d="${d}"/></clipPath><rect x="-200" y="-200" width="2400" height="1600" fill="url(#${pat})" clip-path="url(#${id})"/>`; };
let seed = 7; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * (seed / 2147483647); };

// tapered limb: smooth outline around shoulder -> elbow -> wrist with a width at each
function limb(P, W, fill, shadow) {
  const N = 26, pts = [];
  const [a, b, c] = P, ctrl = [2 * b[0] - (a[0] + c[0]) / 2, 2 * b[1] - (a[1] + c[1]) / 2];
  for (let i = 0; i <= N; i++) { const t = i / N, u = 1 - t;
    pts.push([u * u * a[0] + 2 * u * t * ctrl[0] + t * t * c[0], u * u * a[1] + 2 * u * t * ctrl[1] + t * t * c[1], t < .5 ? W[0] + (W[1] - W[0]) * t * 2 : W[1] + (W[2] - W[1]) * (t - .5) * 2]); }
  const side = (s) => pts.map((q, i) => { const A = pts[Math.max(0, i - 1)], B = pts[Math.min(N, i + 1)], dx = B[0] - A[0], dy = B[1] - A[1], m = Math.hypot(dx, dy) || 1;
    return [q[0] - (dy / m) * s * q[2] / 2, q[1] + (dx / m) * s * q[2] / 2]; });
  const L = side(1), R = side(-1).reverse(), f = (q) => q.map((v) => v.map((z) => z.toFixed(1))).join(" L");
  const d = `M${f(L)} L${f(R)} Z`;
  return p(d, fill, 5) + (shadow ? n(`M${f(pts.map((q) => [q[0], q[1]]))} L${f(R)} Z`, shadow, 'opacity=".55"') : "") + l(d, 5);
}
// hand: fingers as outlined capsules under a palm. Drawn pointing along +x from the wrist.
function hand(x, y, ang, skin, pose = "open", flip = 1) {
  const fingers = {
    open:  [[[22, -14], [52, -26]], [[26, -4], [60, -6]], [[24, 7], [55, 12]], [[20, 16], [44, 28]]],
    pinch: [[[26, -8], [52, -20]], [[24, 4], [40, 16]], [[20, 12], [30, 24]], [[14, 16], [20, 26]]],
    rest:  [[[24, -10], [50, -6]], [[26, 0], [54, 6]], [[24, 10], [50, 16]], [[20, 18], [42, 24]]],
  }[pose];
  const thumb = pose === "pinch" ? [[10, -16], [44, -36]] : pose === "rest" ? [[8, -10], [34, -20]] : [[10, -16], [28, -36]];
  const all = [...fingers, thumb];
  let s = all.map(([a, b]) => l(`M${a} L${b}`, 19)).join("") + all.map(([a, b]) => l(`M${a} L${b}`, 11, skin)).join("");
  s += p("M-4,-16 Q22,-24 32,-10 Q36,8 24,20 Q8,26 -4,16Z", skin, 4.5) + n("M2,-12 Q24,-16 28,-6 Q30,8 20,17 L6,19Z", skin);
  return `<g transform="translate(${x},${y}) rotate(${ang}) scale(1,${flip})">${s}</g>`;
}
function penny(x, y, s = 1) {
  let t = "";
  for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; t += l(`M${Math.cos(a) * 23},${Math.sin(a) * 23} L${Math.cos(a) * 27},${Math.sin(a) * 27}`, 2, "#8a4a20"); }
  return `<g transform="translate(${x},${y}) scale(${s})"><circle r="60" fill="url(#glow)"/>${el(0, 0, 31, 31, "#d98742", 4.5)}${t}<circle r="19" fill="#e9a05a" stroke="#8a4a20" stroke-width="3"/>${l("M-6,-5 L2,-12 L2,11 M-5,12 L9,12", 4, "#7a3d18")}${l("M-18,-14 Q-8,-24 6,-23", 4, "#ffd9a0")}</g>`;
}

// ---------- Pip: lanky delivery kid, three-quarter, facing right. Feet at (0,0), height ~ 700
function pip(st = {}) {
  const raise = st.raise ?? 1, blink = st.blink ?? 0, mouth = st.mouth || "grin", lx = st.lx ?? 0, ly = st.ly ?? 0;
  const mix = (a, b) => [a[0] + (b[0] - a[0]) * raise, a[1] + (b[1] - a[1]) * raise];
  const SK = "#efab7c", SD = "#c9764f", J = "#27717a", JD = "#1b5059", T = "#524069", TD = "#3b2d4f";
  let s = el(10, 2, 150, 16, "#000", 0, 'opacity=".35"');
  const dy = st.drop || 0; // crouch: upper body lowers, legs bend
  const B = st.back || [[-96, -318], [-84, -232], 98, "rest"];
  s += `<g transform="translate(0,${dy})">` + limb([[-58, -392], B[0], B[1]], [46, 34, 26], JD) + hand(B[1][0], B[1][1] + 6, B[2], SD, B[3]) + `</g>`;
  const back = "M-52,-300 L14,-296 Q2,-180 -30,-40 L-70,-42 Q-64,-170 -52,-300Z", front = "M-8,-302 L62,-306 Q68,-180 96,-40 L56,-34 Q26,-160 -6,-240Z";
  if (!st.legs) s += p(back, TD) + hatch(back) + p(front, T) + n("M34,-304 L62,-306 Q68,-180 96,-40 L82,-39 Q52,-180 34,-304Z", TD) + l("M24,-290 Q34,-170 72,-46", 3, "#6d5a88");
  const shoe = (x) => `<g transform="translate(${x},0)">` + p("M-24,-48 L18,-50 Q18,-30 36,-28 Q76,-24 76,-6 Q76,4 58,4 L-22,4 Q-34,-18 -24,-48Z", "#f2e6cc") + n("M-27,-9 L75,-8 Q75,4 58,4 L-22,4Z", "#9a4036") + l("M-24,-48 L18,-50 Q18,-30 36,-28 Q76,-24 76,-6 Q76,4 58,4 L-22,4 Q-34,-18 -24,-48Z", 5) + l("M14,-30 l16,-8 M24,-24 l16,-8", 3.5) + `</g>`;
  if (!st.legs) s += shoe(-54) + shoe(72);
  else for (const [i, hip] of [[0, [-22, -288 + dy]], [1, [30, -290 + dy]]]) { // legs: [knee, ankle, shoe angle]
    const [knee, ankle, a] = st.legs[i];
    s += limb([hip, knee, ankle], [74, 46, 30], i ? T : TD) + `<g transform="translate(${ankle[0]},${ankle[1] + 44}) rotate(${a || 0},0,-44)">` + shoe(0) + `</g>`;
  }
  s += `<g transform="translate(0,${dy})">`;
  s += p("M-10,-478 L28,-480 L32,-420 L-14,-420Z", SD);
  const jk = "M-46,-436 Q-2,-452 46,-430 Q72,-404 66,-346 Q62,-300 88,-262 Q42,-250 18,-266 Q-20,-248 -66,-272 Q-46,-330 -56,-384 Q-72,-420 -46,-436Z";
  s += p(jk, J) + n("M40,-430 Q72,-404 66,-346 Q62,-300 88,-262 Q70,-256 52,-258 Q36,-320 46,-372 Q56,-410 40,-430Z", JD) + hatch("M-60,-380 Q-38,-320 -66,-272 L-8,-262 Q-40,-320 -38,-420Z") + l(jk, 5);
  s += p("M-10,-434 L38,-432 L16,-330Z", "#f5ead0", 4) + p("M6,-424 L20,-424 L26,-406 L18,-400 L28,-344 L14,-324 L4,-346 L12,-400 L2,-406Z", "#cc4a3d", 4);
  s += p("M-12,-436 L-38,-416 L-22,-390 L-36,-382 L14,-312 L14,-330 L-4,-418Z", "#37909a", 4) + p("M38,-434 L60,-412 L46,-396 L56,-384 L14,-312 L14,-330 L32,-412Z", "#37909a", 4);
  s += `<circle cx="22" cy="-288" r="6" fill="#efc256" stroke="${K}" stroke-width="3"/>` + l("M-42,-294 l34,8 M40,-296 l26,-4", 4);
  // satchel
  s += l("M-42,-432 Q0,-360 58,-292", 17) + l("M-42,-432 Q0,-360 58,-292", 10, "#8a5a34");
  const bag = "M34,-300 L104,-306 Q112,-262 106,-226 Q72,-216 40,-222Z";
  s += p(bag, "#a9713f") + p("M32,-304 L106,-310 L104,-270 Q70,-254 36,-268Z", "#8a5a34") + el(70, -268, 8, 8, "#efc256", 3) + l("M44,-232 L98,-235", 2.5, "#f0d9a8", 'stroke-dasharray="5 6"') + hatch(bag, "h2");
  // head
  const head = "M-52,-612 Q-44,-678 24,-680 Q92,-678 94,-604 Q96,-568 88,-548 Q90,-488 38,-466 Q-6,-454 -34,-486 Q-58,-520 -52,-612Z";
  s += p(head, SK) + n("M-46,-592 Q-50,-514 -26,-484 Q-4,-458 32,-467 Q-14,-488 -20,-540 Q-26,-580 -46,-592Z", SD) + hatch("M-46,-580 Q-48,-516 -18,-478 L8,-470 Q-28,-500 -22,-570Z") + l(head, 5);
  s += `<ellipse cx="6" cy="-532" rx="20" ry="11" fill="#dd6655" opacity=".4"/>`;
  s += `<g transform="rotate(${st.tilt || 0},8,-480)">` + p(head, SK) + n("M-46,-592 Q-50,-514 -26,-484 Q-4,-458 32,-467 Q-14,-488 -20,-540 Q-26,-580 -46,-592Z", SD) + l(head, 5);
  s += el(-44, -560, 20, 27, SK) + l("M-46,-572 q14,8 3,28 M-40,-556 l8,4", 3.5);
  const hair = "M-52,-572 Q-86,-640 -44,-676 Q-24,-724 40,-712 Q104,-736 124,-688 Q146,-662 108,-646 Q108,-668 88,-664 Q104,-632 94,-618 Q72,-650 34,-640 Q-4,-630 -18,-600 Q-24,-584 -22,-566 L-38,-584Z";
  s += p(hair, "#4d2b3c") + hatch(hair, "h2") + l("M-28,-676 Q10,-712 70,-700 M-38,-642 Q-14,-676 22,-674 M40,-666 Q70,-676 92,-690", 4, "#865566") + l(hair, 5);
  for (const [x, y, rx, ry, px, pr] of [[34, -586, 25, 28, 43, 8], [78, -588, 19, 26, 84, 7]]) {
    const id = "pe" + uid++;
    s += `<clipPath id="${id}"><ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}"/></clipPath>` + el(x, y, rx, ry, "#fff9ea", 0) + `<circle cx="${px + lx}" cy="${y + 5 + ly}" r="${pr}" fill="${K}"/><circle cx="${px + 3 + lx}" cy="${y + 1 + ly}" r="2.5" fill="#fff"/>`;
    if (blink > .01) { const ly2 = y - ry + 2 * ry * blink; s += `<g clip-path="url(#${id})"><rect x="${x - 40}" y="${y - 60}" width="80" height="${ly2 - y + 60}" fill="${SK}"/>${l(`M${x - 40},${ly2} H${x + 40}`, 5)}</g>`; }
    if (st.sly) s += `<g clip-path="url(#${id})"><rect x="${x - 40}" y="${y - 60}" width="80" height="54" fill="${SK}"/>${l(`M${x - 40},${y - 6} l80,6`, 5)}</g>`;
    s += el(x, y, rx, ry, "none", 5);
  }
  s += `<g transform="translate(0,${st.brow || 0})">`;
  s += p("M4,-622 Q28,-648 58,-632 L55,-624 Q30,-634 8,-614Z", "#4d2b3c", 3.5) + p("M68,-636 Q90,-648 106,-628 L99,-622 Q86,-636 70,-628Z", "#4d2b3c", 3.5) + `</g>`;
  s += p("M62,-572 Q92,-550 126,-530 Q136,-512 104,-512 Q84,-508 72,-518", SK) + l("M104,-520 q10,-6 16,2", 3.5);
  s += mouth === "grin" ? p("M30,-502 Q60,-488 92,-504 Q80,-468 54,-470 Q36,-474 30,-502Z", "#5e1f2a", 4.5) + n("M37,-498 Q60,-488 86,-500 L82,-492 Q60,-481 42,-491Z", "#fff3dc") + n("M46,-479 Q60,-488 74,-478 Q64,-470 52,-472Z", "#dd6b72") : mouth === "smile" ? l("M40,-496 Q64,-478 92,-500", 6) : el(62, -488, 17, 21, "#5e1f2a", 4.5);
  s += `</g>`;
  // front arm up with the penny
  const F = st.front, elbow = F ? F[0] : mix([88, -300], [112, -318]), wrist = F ? F[1] : mix([92, -214], [152, -424]), ang = F ? F[2] : 84 + (-72 - 84) * raise;
  s += limb([[34, -408], elbow, wrist], [50, 38, 28], J, JD);
  s += hand(wrist[0] + 2, wrist[1] - 10, ang, SK, F ? F[3] : "pinch") + ((st.coin ?? 1) && !(F && F[3] !== "pinch") ? penny(wrist[0] + 16, wrist[1] - 68 + (st.bob || 0), st.coin ?? 1) : "") + `</g>`;
  return s;
}

// ---------- Mrs. Oduya: facing right here (mirrored in the scene). Waist at (0,0), sits behind the counter
function oduya(st = {}) {
  const lid = st.lid ?? .55, lx = st.lx ?? 0, brow = st.brow ?? 0, browR = st.browR ?? 0, mouth = st.mouth || "flat", pop = st.pop ?? 0;
  const SK = "#9c5a3c", SD = "#74392a", D = "#7d3f6b", DD = "#5a2b4e", H = "#e6e0ea";
  let s = "";
  const body = "M-92,-258 Q-20,-296 62,-262 Q110,-200 104,-90 L118,60 L-126,60 L-112,-90 Q-124,-200 -92,-258Z";
  s += p(body, D) + n("M62,-262 Q110,-200 104,-90 L118,60 L60,60 Q84,-90 46,-200Z", DD) + hatch("M-108,-190 Q-96,-80 -122,60 L-64,60 Q-80,-80 -70,-220Z");
  for (let i = 0; i < 60; i++) { const x = rnd(-105, 100), y = rnd(-240, 40); s += `<circle cx="${x}" cy="${y}" r="3" fill="#c884ad" opacity=".55"/>`; }
  s += p("M-64,-184 L52,-186 L70,60 L-78,60Z", "#f4ebd6") + l("M-64,-184 L-70,-262 M52,-186 L46,-264", 17) + l("M-64,-184 L-70,-262 M52,-186 L46,-264", 9, "#f4ebd6") + p("M-44,-70 L34,-72 L30,-6 Q-6,8 -40,-6Z", "#e6d8bb", 4) + l("M-40,-62 L30,-64", 2.5, "#a8946f", 'stroke-dasharray="6 6"') + hatch("M20,-184 L52,-186 L70,60 L36,60Z", "h2");
  s += p("M-24,-300 L26,-300 L30,-258 Q0,-238 -28,-260Z", SD);
  s += `<g transform="translate(0,${st.headY || 0}) rotate(${st.tilt || 0},0,-290)">`;
  s += el(-50, -490, 56, 50, H) + l("M-82,-500 q16,-28 46,-22 M-70,-478 q20,-20 48,-10", 4, "#b3a8c0");
  const head = "M-86,-390 Q-90,-482 4,-486 Q92,-482 92,-392 Q98,-290 24,-274 Q-70,-268 -86,-390Z";
  s += p(head, SK) + n("M-80,-380 Q-72,-290 8,-276 Q-30,-300 -42,-350 Q-50,-390 -80,-380Z", SD) + hatch("M-80,-370 Q-68,-300 -12,-278 L8,-290 Q-42,-320 -44,-390Z") + l(head, 5);
  s += el(-72, -372, 19, 26, SK) + l("M-74,-384 q14,8 2,26", 3.5) + el(-74, -340, 8, 8, "#efc256", 3.5);
  const hair = "M-86,-378 Q-112,-500 6,-500 Q104,-498 96,-396 Q80,-452 34,-444 Q8,-420 -28,-446 Q-66,-440 -62,-388Z";
  s += p(hair, H) + l("M-74,-448 Q-40,-486 10,-482 M20,-464 Q58,-482 82,-452 M-78,-416 Q-64,-448 -34,-458", 4, "#b3a8c0");
  s += p("M-30,-496 Q4,-528 36,-494 Q6,-482 -30,-496Z", "#cc4a3d", 4.5);
  for (const [x, rx] of [[14, 24], [62, 19]]) {
    const id = "o" + uid++;
    s += `<clipPath id="${id}"><ellipse cx="${x}" cy="-386" rx="${rx}" ry="25"/></clipPath>` + el(x, -386, rx, 25, "#fff9ea", 0) + `<circle cx="${x + 7 + lx}" cy="-381" r="7.5" fill="${K}"/><g clip-path="url(#${id})"><rect x="${x - 30}" y="-440" width="60" height="${29 + 50 * lid}" fill="${SK}"/>${l(`M${x - 30},${-411 + 50 * lid} h60`, 5)}</g>` + el(x, -386, rx, 25, "none", 4);
  }
  s += `<g transform="translate(0,${-pop * 16})"><g fill="none" stroke="#d9ab45" stroke-width="5.5"><circle cx="14" cy="-386" r="32"/><circle cx="66" cy="-386" r="27"/>${"<path d='M45,-392 q5,-6 9,0 M-18,-388 L-66,-378'/>"}</g>` + l("M-4,-404 l10,-8 M50,-403 l8,-7", 3, "#fff");
  s += `</g><g transform="translate(0,${brow})">` + p("M-10,-424 Q14,-438 40,-428 L38,-421 Q14,-427 -8,-417Z", "#c9c0d3", 3) + `</g><g transform="translate(0,${brow + browR})">` + p("M50,-430 Q68,-440 86,-426 L81,-421 Q68,-430 52,-423Z", "#c9c0d3", 3) + `</g>`;
  s += p("M46,-366 Q66,-358 78,-338 Q88,-318 60,-320 Q42,-318 40,-330", SD);
  s += mouth === "smirk" ? l("M26,-298 Q52,-290 76,-312 M72,-318 q10,0 10,12", 5.5) : mouth === "o" ? el(48, -298, 18, 6 + 18 * pop, "#5e1f2a", 5)
    : l("M24,-302 Q48,-306 74,-300", 5.5) + l("M22,-308 q-5,6 1,12 M76,-306 q6,5 1,11", 3.5) + l("M34,-291 q16,4 30,0", 3, SD);
  s += `</g>`;
  if (st.arms) { // [elbow, wrist, hand angle, hand pose] left then right
    [[-82, st.arms[0]], [58, st.arms[1]]].forEach(([sx, [e, w, ang, hp]], i) => { s += limb([[sx, -222], e, w], [60, 46, 30], D, DD) + hand(w[0], w[1], ang, SK, hp, i ? -1 : 1); });
  } else {
  // elbows out, forearms resting on the counter, hands apart
  s += limb([[-82, -222], [-138, -70], [-70, -34]], [62, 46, 32], D, DD) + limb([[-86, -36], [-60, -28], [-30, -26]], [32, 28, 24], SK) + hand(-32, -26, 4, SK, "rest");
  s += limb([[58, -222], [134, -70], [88, -32]], [58, 46, 32], D, DD) + limb([[100, -34], [80, -26], [58, -26]], [32, 28, 24], SK) + hand(60, -26, 176, SK, "rest", -1);
  }
  return s;
}

// ---------- the bakery
function loaf(x, y, kind, s = 1) {
  let g = `<g transform="translate(${x},${y}) scale(${s})">`;
  if (kind === 0) g += p("M-46,0 Q-52,-44 0,-46 Q52,-44 46,0Z", "#cf8a41", 4) + l("M-22,-34 l12,18 M-2,-40 l12,20 M18,-36 l10,18", 5, "#f4cf8a") + n("M-44,-8 Q0,-2 45,-8 L46,0 L-46,0Z", "#a4622c");
  else if (kind === 1) g += el(0, -24, 54, 24, "#d99a4c", 4) + l("M-30,-34 l14,20 M-6,-38 l14,22 M18,-36 l12,20", 4, "#f8dca0");
  else g += p("M-38,0 L-38,-34 Q-52,-58 -22,-58 Q-12,-72 6,-58 Q30,-70 32,-52 Q54,-48 38,-32 L38,0Z", "#c57c38", 4) + l("M-20,-44 q10,-8 20,0", 4, "#eec07c");
  return g + `</g>`;
}
function background() {
  let s = `<rect width="1920" height="1080" fill="#24505a"/>`;
  for (let x = 0; x < 1920; x += 76) s += `<rect x="${x}" y="0" width="30" height="760" fill="#2b5c66"/>` + l(`M${x + 53},0 V760`, 2, "#3a717a");
  for (let y = 40; y < 700; y += 90) for (let x = 53; x < 1920; x += 76) s += `<path d="M${x},${y - 7} l6,7 -6,7 -6,-7Z" fill="#4c8289"/>`;
  s += r(-10, 700, 1940, 180, "#3a2a3c", 6, 0); for (let x = 30; x < 1920; x += 190) s += r(x, 726, 150, 120, "#4a374a", 4) + l(`M${x + 12},738 H${x + 138}`, 3, "#66506a");
  // floor
  s += `<rect y="876" width="1920" height="204" fill="#7b4a33"/>` + l("M0,876 H1920", 7);
  for (let y = 920; y < 1080; y += 52) s += l(`M0,${y} H1920`, 3, "#4f2c22");
  for (let i = 0; i < 46; i++) { const x = rnd(0, 1920), y = 876 + 44 * Math.floor(rnd(0, 4)); s += l(`M${x},${y + 4} v36`, 3, "#4f2c22") + l(`M${x + 20},${y + rnd(10, 32)} h${rnd(30, 110)}`, 2, "#9a6244"); }
  // window with morning street
  s += r(70, 130, 420, 500, "#6b3f31", 7, 10);
  const win = "M96,156 H464 V604 H96Z";
  s += `<clipPath id="win"><path d="${win}"/></clipPath><g clip-path="url(#win)"><rect x="96" y="156" width="368" height="448" fill="url(#sky)"/><circle cx="380" cy="250" r="44" fill="#fff0b8"/>`;
  for (let i = 0, x = 80; i < 7; i++) { const w = rnd(56, 92), h = rnd(130, 290); s += r(x, 604 - h, w, h, i % 2 ? "#c4705a" : "#a9584f", 3, 0); for (let yy = 604 - h + 18; yy < 570; yy += 42) for (let xx = x + 12; xx < x + w - 20; xx += 28) s += r(xx, yy, 14, 22, rnd() > .4 ? "#ffdf8f" : "#6d3b42", 2, 1); x += w - 6; }
  s += n("M96,156 L230,156 L96,420Z", "#fff", 'opacity=".16"') + `</g>` + l(win, 6) + l("M280,156 V604 M96,336 H464", 14, "#6b3f31") + l("M280,156 V604 M96,336 H464", 3);
  s += r(52, 624, 456, 30, "#8a5540", 6);
  // awning scallops
  for (let i = 0; i < 9; i++) s += p(`M${70 + i * 47},100 h47 v46 q-23.5,28 -47,0Z`, i % 2 ? "#f1e3c4" : "#c34b40", 4.5);
  // shelves of bread
  for (const [y, k] of [[270, 0], [430, 1], [590, 2]]) {
    s += r(1180, y, 680, 24, "#9a6240", 5) + r(1180, y + 24, 680, 14, "#6b3f31", 4, 0) + `<rect x="1184" y="${y + 38}" width="672" height="26" fill="#000" opacity=".22"/>`;
    for (let x = 1240, i = 0; x < 1830; x += 112, i++) if (k === 2 || x < 1200 || x > 1520) s += loaf(x, y, (i + k) % 3, rnd(.88, 1.06));
    s += p(`M1210,${y + 38} v26 l34,-26Z`, "#6b3f31", 4) + p(`M1830,${y + 38} v26 l-34,-26Z`, "#6b3f31", 4);
  }
  // clock
  s += el(930, 190, 82, 82, "#8a5540", 6) + el(930, 190, 64, 64, "#f6ead0", 5);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; s += l(`M${930 + Math.cos(a) * 50},${190 + Math.sin(a) * 50} L${930 + Math.cos(a) * 58},${190 + Math.sin(a) * 58}`, 4); }
  s += l("M930,190 L930,148 M930,190 L958,206", 7) + el(930, 190, 7, 7, "#c34b40", 3);
  // sign
  s += l("M600,0 V70 M760,0 V70", 4) + r(550, 70, 260, 96, "#e2ab47", 6, 14) + r(566, 86, 228, 64, "#f6ead0", 3, 6) + `<text x="680" y="133" text-anchor="middle" font-size="46" font-weight="700" fill="${K}" font-family="Londrina Solid, Trebuchet MS">BREAD 5¢</text>`;
  // lamp and light
  s += `<path d="M1032,180 L800,900 L1390,900 L1108,180Z" fill="url(#beam)"/>` + l("M1070,0 V128", 6) + p("M1006,184 Q1014,122 1070,122 Q1126,122 1134,184Z", "#c34b40", 6) + el(1070, 188, 30, 15, "#fff2b0", 4) + l("M1026,166 Q1036,136 1062,132", 5, "#e7786a");
  return s;
}
function counter() {
  let s = `<rect x="900" y="1018" width="1040" height="30" fill="#000" opacity=".35"/>`;
  s += r(930, 760, 1010, 270, "#8b4e35", 6, 6);
  for (let x = 960; x < 1900; x += 158) s += r(x, 800, 126, 196, "#a0603f", 5, 8) + r(x + 16, 818, 94, 160, "#8b4e35", 3, 5);
  s += hatch("M930,760 H1940 V800 H930Z", "h2") + r(906, 730, 1040, 40, "#c98a52", 6, 8) + l("M922,742 H1920", 4, "#ebb675");
  // scale
  s += p("M1010,730 L1024,690 L1106,690 L1120,730Z", "#4c8289") + el(1065, 650, 46, 46, "#3b6c73") + el(1065, 650, 31, 31, "#f6ead0", 3) + l("M1065,650 L1082,632", 5, "#c34b40") + l("M1065,604 V582", 8) + p("M1012,566 H1118 Q1108,588 1065,588 Q1022,588 1012,566Z", "#b9b3bd");
  // till
  s += p("M1700,730 L1706,628 L1850,628 L1860,730Z", "#c9973f") + r(1720, 574, 116, 54, "#e2ab47", 5, 8) + r(1736, 586, 84, 28, "#f6ead0", 3);
  for (let i = 0; i < 12; i++) s += el(1730 + (i % 4) * 34, 652 + Math.floor(i / 4) * 24, 9, 9, "#f6ead0", 3);
  s += hatch("M1800,628 L1850,628 L1860,730 L1806,730Z", "h2");
  s += loaf(1590, 730, 0, 1.15) + loaf(1650, 732, 2, .8);
  return s;
}
function hud(h) {
  return `<g transform="translate(1600,34)">` + l("M40,-40 V10 M240,-40 V10", 5) + `<g transform="translate(140,64) scale(${h.bump || 1}) translate(-140,-64)">` + r(0, 0, 280, 128, "#e2ab47", 6, 20) + `<text x="140" y="34" text-anchor="middle" font-size="24" font-weight="700" fill="${K}">${h.title}</text>` + r(12, 46, 256, 66, "#f6ead0", 4, 8) + `<text x="140" y="95" text-anchor="middle" font-size="${h.value.length > 8 ? 40 : 50}" font-weight="700" fill="${K}">${h.value}</text></g>` + r(70, 136, 140, 40, K, 0, 6) + `<text x="140" y="164" text-anchor="middle" font-size="24" font-weight="700" fill="#f6ead0">DAY ${h.day}</text></g>`;
}
window.parts = { K, p, n, l, r, el, hatch, rnd, pip, oduya, background, counter, penny, loaf, reset: (s = 7) => { uid = 0; seed = s; } };
window.scene = (st = {}) => {

  uid = 0; seed = 7;
  const defs = `<defs>
  <pattern id="h" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-30)"><rect width="10" height="3.2" fill="${K}" opacity=".28"/></pattern>
  <pattern id="h2" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><rect width="8" height="2.2" fill="${K}" opacity=".22"/></pattern>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd0cf"/><stop offset="1" stop-color="#ffd59a"/></linearGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".34"/><stop offset="1" stop-color="#ffe9a8" stop-opacity=".03"/></linearGradient>
  <radialGradient id="glow"><stop offset=".35" stop-color="#ffe29a" stop-opacity=".75"/><stop offset="1" stop-color="#ffe29a" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx=".5" cy=".48" r=".72"><stop offset=".55" stop-color="#160b18" stop-opacity="0"/><stop offset="1" stop-color="#160b18" stop-opacity=".62"/></radialGradient>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .13  0 0 0 0 .08  0 0 0 0 .14  0 0 0 1.5 -.6"/></filter></defs>`;
  const c = st.cam || { x: 960, y: 540, z: 1 };
  const world = background() + `<g transform="translate(1340,736) scale(-1.04,1.04)"><g transform="translate(0,${st.breathe || 0})">${oduya(st.oduya)}</g></g>` + counter() +
    `<g transform="translate(650,990) scale(1.04)"><g transform="translate(0,${st.hop || 0})">${pip(st.pip)}</g></g>`;
  return defs + `<g transform="translate(960,540) scale(${c.z}) translate(${-c.x},${-c.y})">${world}</g>` +
    `<rect width="1920" height="1080" fill="url(#vig)"/><rect width="1920" height="1080" filter="url(#grain)" opacity=".38"/>` + hud(st.hud || { title: "PAYMENT", value: "$0.01", day: 1 });
};
})();
