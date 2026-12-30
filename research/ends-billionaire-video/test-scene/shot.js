// One 7-second counter shot, redrawn from scratch: flat muted set, solid-colour hero, engraved baker. Pure function of t.
(function () {
  const INK = "#2a1d18";
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const hh = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const path = (d, f, sw = 0, c = INK, x = "") => `<path d="${d}" fill="${f}" stroke="${sw ? c : "none"}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
  const line = (d, sw, c = INK, x = "") => path(d, "none", sw, c, x);
  const rect = (x, y, w, h, f, rx = 4, sw = 0, c = INK) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${f}" stroke="${sw ? c : "none"}" stroke-width="${sw}"/>`;
  const oval = (x, y, rx, ry, f, sw = 0, x2 = "") => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${f}" stroke="${sw ? INK : "none"}" stroke-width="${sw}" ${x2}/>`;
  const word = (x, y, t, s, c = INK, a = "middle") => `<text x="${x}" y="${y}" font-family="Hand" font-size="${s}" text-anchor="${a}" fill="${c}">${t}</text>`;
  const g = (tr, body) => `<g transform="${tr}">${body}</g>`;

  // Keyframes with a small overshoot: [[time, value, "snap"|"ease"], ...]
  const spring = (u) => u <= 0 ? 0 : u >= 1 ? 1 : 1 - Math.exp(-6.2 * u) * Math.cos(9.5 * u);
  const smooth = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
  const kf = (t, keys, dur = 0.42) => {
    let v = keys[0][1];
    for (const [at, to, mode] of keys.slice(1)) {
      if (t <= at) break;
      const u = (t - at) / (mode === "slow" ? dur * 2 : dur), e = mode === "slow" ? smooth(u) : spring(u);
      v = Array.isArray(to) ? v.map((a, i) => a + (to[i] - a) * e) : v + (to - v) * e;
    }
    return v;
  };

  // two-bone arm: shoulder -> hand, elbow solved
  function arm(S, H, a, b, bend, sleeve, shade, w, extra = "") {
    let dx = H[0] - S[0], dy = H[1] - S[1], d = Math.hypot(dx, dy) || 1;
    const dd = clamp(d, Math.abs(a - b) + 1, a + b - 1);
    const x = (a * a - b * b + dd * dd) / (2 * dd), y = Math.sqrt(Math.max(0, a * a - x * x)) * bend;
    const E = [S[0] + dx / d * x - dy / d * y, S[1] + dy / d * x + dx / d * y];
    const up = `M${S} Q${(S[0] + E[0]) / 2},${(S[1] + E[1]) / 2} ${E}`, lo = `M${E} L${S[0] + dx / d * dd},${S[1] + dy / d * dd}`;
    const svg = line(up, w + 12) + line(lo, w * .72 + 12) + line(up, w, sleeve) + line(lo, w * .72, sleeve) +
      line(`M${E[0]},${E[1] + w * .22} L${(E[0] + H[0]) / 2},${(E[1] + H[1]) / 2 + w * .2}`, w * .22, shade) + extra;
    return { svg, ang: Math.atan2(S[1] + dy / d * dd - E[1], S[0] + dx / d * dd - E[0]) * 180 / Math.PI, E };
  }
  const HANDS = {
    open: "M-6,-24 Q22,-34 40,-30 L86,-40 Q100,-40 96,-28 L62,-18 L106,-16 Q118,-8 104,-2 L64,0 L102,8 Q110,18 98,22 L58,17 L82,28 Q86,40 72,38 L36,28 Q10,34 -6,22Z",
    pinch: "M-6,-24 Q24,-34 46,-26 L84,-14 Q94,-6 86,2 L60,0 Q76,10 70,20 Q62,26 46,18 Q56,32 44,36 Q30,36 24,28 Q6,32 -6,22Z",
    two: "M-6,-24 Q20,-32 36,-26 L84,-58 Q98,-62 98,-48 L58,-16 L110,-18 Q122,-8 108,0 L58,6 Q66,18 54,24 Q62,36 46,38 Q18,40 -6,22Z",
    fist: "M-6,-24 Q22,-36 48,-28 Q70,-20 66,0 Q74,14 58,22 Q56,36 38,34 Q10,40 -6,22Z",
  };
  const hand = (H, ang, kind, fill, flip = 1) => g(`translate(${H}) rotate(${ang}) scale(1,${flip})`, path(HANDS[kind], fill, 6) + line("M20,-6 Q36,-2 48,-8", 4));
  const coin = (x, y, s, rot = 0, squash = 1) => g(`translate(${x},${y}) rotate(${rot}) scale(${s},${s * squash})`, oval(0, 7, 44, 44, "#7c3f1c", 5) + oval(0, 0, 44, 44, "#cf7a38", 5) + oval(0, 0, 33, 33, "#e19350", 3) + line("M-6,-12 L7,-22 L7,22 M-9,22 H22", 7, "#7c3f1c") + line("M-32,-16 Q-18,-36 6,-37", 5, "#ffd9a0"));

  let MOUTH = () => 0; // 0..1 loudness of each speaker at this frame, from the real audio

  // ---------- set: flat, pale, no outlines so the actors separate from it
  function shelves(t) {
    let s = rect(0, 0, 1920, 1080, "#d3a367", 0);
    for (let x = 0; x < 1920; x += 64) s += rect(x, 0, 3, 860, "#c69459", 0);
    const cols = ["#b98a5c", "#a9a184", "#c98863", "#e0c28c", "#93a79a", "#bf7f63", "#d9b57a"];
    for (let row = 0; row < 3; row++) {
      const base = 210 + row * 205;
      for (let x = -20, i = 0; x < 1920; i++) {
        const k = Math.floor(hh(i, row) * 5), c = cols[Math.floor(hh(i, row + 7) * cols.length)];
        if (k === 0) { const w = 74, h = 122; s += rect(x, base - h, w, h, "#e3c690", 18) + rect(x + 9, base - h - 16, w - 18, 20, "#9c7450") + oval(x + 37, base - 42, 29, 30, c) + rect(x + 14, base - h + 14, 9, 70, "#f3dfae", 4); x += w + 14; }
        else if (k === 1) { const w = 62; for (let n = 0; n < 3; n++) s += rect(x, base - 46 * (n + 1), w, 43, c, 6) + rect(x + 9, base - 46 * (n + 1) + 11, w - 18, 20, "#ecd9ab", 3); x += w + 16; }
        else if (k === 2) { const w = 138; s += path(`M${x},${base} q-6,-70 38,-76 q30,-30 66,0 q40,6 34,76Z`, "#bd8148") + line(`M${x + 38},${base - 62} l16,26 M${x + 70},${base - 72} l16,28 M${x + 100},${base - 62} l14,26`, 8, "#e5bd80"); x += w + 18; }
        else if (k === 3) { const w = 46; s += path(`M${x},${base} v-84 q0,-22 15,-26 v-28 h16 v28 q15,4 15,26 v84Z`, "#8f7656") + rect(x + 6, base - 68, 34, 34, "#e8d3a2", 2); x += w + 12; }
        else { const w = 92, h = 100; s += rect(x, base - h, w, h, c, 8) + rect(x + 14, base - h + 24, w - 28, 44, "#ecd9ab", 3) + word(x + w / 2, base - h + 56, ["OATS", "RYE", "TEA", "SALT", "FLOUR"][i % 5], 28, "#8a6a48"); x += w + 14; }
      }
      s += rect(0, base, 1920, 22, "#a8774b", 0) + rect(0, base + 22, 1920, 12, "#9c6c43", 0, 0);
    }
    for (const x of [-10, 620, 1240, 1860]) s += rect(x, 0, 30, 860, "#b08052", 0) + rect(x + 6, 0, 6, 860, "#c3945f", 0);
    s += path("M1180,0 L1420,0 L980,900 L640,900Z", "#fff0c4", 0, INK, 'opacity=".13"') + path("M1500,0 L1600,0 L1240,900 L1090,900Z", "#fff0c4", 0, INK, 'opacity=".10"');
    for (let i = 0; i < 40; i++) { const y = (hh(i, 3) * 800 + t * (8 + hh(i, 4) * 12)) % 800; s += oval((hh(i, 5) * 1700 + Math.sin(t + i) * 20) % 1920, y, 3, 3, "#fff3cf", 0, 'opacity=".6"'); }
    // hanging shop sign
    s += line(`M820,-10 V40 M1100,-10 V40`, 5, "#6e5038") + g(`rotate(${Math.sin(t * 1.3) * .5},960,40)`, rect(760, 36, 400, 96, "#2f4a43", 10, 6) + word(960, 104, "ODUYA'S BREAD", 62, "#f4e3b8"));
    return s;
  }
  function counterTop() {
    let s = rect(-20, 850, 1960, 56, "#c58a52", 8, 7) + line("M20,866 H640 M760,872 H1500 M1560,862 H1900", 4, "#9d673c") + line("M0,856 H1920", 5, "#e8b97d");
    s += rect(-20, 906, 1960, 200, "#42685a", 0, 7);
    for (let x = 40; x < 1920; x += 370) s += rect(x, 944, 310, 180, "#4d7867", 8, 5, "#2b463c") + rect(x + 22, 966, 266, 150, "#456d5e", 6);
    return s;
  }

  // ---------- Pip: one solid blue, no outline, cream rim light
  function pip(t) {
    const BL = "#1d6c86", BD = "#14485d", RIM = "#f6e6bd", JK = "#283552", JS = "#1b2540";
    const x = kf(t, [[0, -330], [0.05, 0, "slow"], [2.05, 34], [3.3, -12], [4.55, 16]], .55);
    const lean = kf(t, [[0, 7], [0.9, -3], [1.62, -8], [1.86, 11], [2.5, 2], [4.5, -4], [5.4, 3]]);
    const squash = kf(t, [[0, 1], [1.62, 1.05], [1.86, .93], [2.02, 1], [4.55, 1.04], [4.8, 1]]);
    const tilt = kf(t, [[0, 2], [1.5, -5], [1.86, 6], [2.9, -3], [4.5, -8], [5.5, 4]]);
    const headY = Math.sin(t * 2.6) * 3;
    let s = "";
    // torso
    s += path("M392,640 Q470,596 556,628 Q640,668 646,790 L668,1100 L330,1100 L342,790 Q340,682 392,640Z", JK, 0);
    s += path("M560,632 Q638,672 646,790 L668,1100 L600,1100 Q612,860 560,632Z", JS);
    s += path("M466,622 L560,630 L524,900 L486,900Z", "#f1dfb4") + path("M505,650 L528,652 L544,688 L530,696 L548,830 L520,868 L496,828 L508,696 L494,686Z", "#c4523f", 4);
    s += path("M466,622 L424,656 L462,700 L436,718 L510,838 L498,700Z", "#34456a", 4) + path("M560,630 L600,664 L566,706 L590,722 L512,838 L536,700Z", "#34456a", 4);
    s += line("M398,646 Q500,760 632,852", 32) + line("M398,646 Q500,760 632,852", 22, "#cf9a3f");
    s += line("M394,650 Q352,700 348,820", 7, RIM);
    s += path("M478,556 L540,560 L548,634 Q512,662 470,628Z", BD);
    // head
    let h = "";
    h += path("M392,392 Q390,282 500,270 Q612,262 628,372 Q640,418 632,458 Q636,540 570,584 Q520,616 462,586 Q398,546 392,392Z", BL);
    h += path("M396,430 Q404,546 470,588 Q510,610 548,598 Q470,574 452,496 Q440,430 396,430Z", BD);
    h += line("M396,388 Q398,292 494,272", 9, RIM) + line("M398,470 Q410,540 450,574", 7, RIM);
    h += oval(404, 448, 28, 38, BL) + line("M398,436 q22,6 6,34", 6, BD);
    h += path("M384,420 Q344,330 396,288 Q402,222 488,232 Q548,188 606,240 Q674,236 652,310 Q690,336 646,362 Q640,318 604,318 Q560,294 500,318 Q452,330 446,378 Q436,388 434,414 L416,398Z", "#123248");
    h += line("M420,300 Q470,250 546,252 M452,314 Q490,284 540,282 M586,262 Q626,262 640,292", 6, "#2b5a74");
    h += path("M486,226 q4,-44 46,-50 q-22,20 -8,42Z", "#123248");
    // face
    const look = kf(t, [[0, 6], [1.86, 10], [3.0, 12], [4.5, 2], [5.6, 12]]), blink = [1.0, 3.55, 5.9].reduce((m, b) => Math.max(m, 1 - Math.abs(t - b) / .09), 0);
    const open = kf(t, [[0, 1], [1.86, 1.18], [2.3, 1], [4.55, .52], [5.6, 1]]);
    for (const [ex, ey, rx, ry] of [[532, 410, 30, 33], [600, 412, 22, 31]]) {
      const hgt = ry * open * (1 - .94 * clamp(blink));
      h += oval(ex, ey, rx, Math.max(3, hgt), "#fbf3dc") + oval(ex + look, ey + 3, 11, Math.min(12, hgt), "#10222e") + oval(ex + look + 4, ey - 2, 3.5, 3.5, "#fff") + line(`M${ex - rx},${ey - hgt * .55} Q${ex},${ey - hgt - 9} ${ex + rx},${ey - hgt * .5}`, 7, "#0f2c3b");
    }
    const bl = kf(t, [[0, 0], [1.5, -10], [1.86, -28], [2.6, -6], [4.45, 8], [5.6, -14]]), br = kf(t, [[0, 0], [1.86, -28], [2.6, -6], [4.45, -26], [5.6, -14]]);
    h += line(`M500,${362 + bl} Q530,${344 + bl} 564,${360 + bl - br * .1}`, 13, "#0f2c3b") + line(`M590,${362 + br} Q610,${348 + br} 630,${360 + br}`, 12, "#0f2c3b");
    h += path("M592,428 Q612,470 652,484 Q664,506 628,508 Q606,512 590,500Z", BL) + line("M596,436 Q614,472 652,486 Q662,504 630,508", 5, BD);
    // mouth: talks while he speaks
    const say = MOUTH("pip");
    const m = say > .04 ? 6 + 28 * say : kf(t, [[0, 0], [1.86, 26], [2.0, 0], [3.0, 0], [5.9, 20]]);
    h += m > 4 ? path(`M516,534 Q556,520 602,528 Q596,${546 + m} 560,${548 + m} Q526,${544 + m} 516,534Z`, "#2a1016", 5) + path("M530,532 Q558,524 590,529 L584,538 Q560,534 536,542Z", "#fbf3dc") + (m > 16 ? oval(562, 540 + m, 20, 7, "#c4523f") : "")
      : line("M516,536 Q556,556 600,522 M596,516 q14,4 10,18", 7, "#0f2c3b");
    s += g(`translate(0,${headY}) rotate(${tilt},500,590)`, h);
    // far arm (holds the strap) and near arm (penny, slap, two fingers)
    const far = arm([404, 668], kf(t, [[0, [440, 752]], [1.86, [372, 770]], [2.6, [440, 752]], [4.45, [384, 640]], [5.5, [440, 752]]]), 150, 140, 1, JS, "#141b30", 74);
    const farS = far.svg + hand(kf(t, [[0, [440, 752]], [1.86, [372, 770]], [2.6, [440, 752]], [4.45, [384, 640]], [5.5, [440, 752]]]), kf(t, [[0, -20], [4.45, -100], [5.5, -20]]), "fist", BD);
    const H = kf(t, [[0, [650, 640]], [0.95, [700, 590]], [1.6, [686, 470]], [1.78, [850, 818]], [2.55, [760, 700]], [3.0, [712, 746]], [4.45, [738, 500]], [5.55, [760, 690]]], .34);
    const near = arm([590, 672], H, 170, 165, 1, "#2f3f62", JS, 84);
    const kind = t < 1.95 ? "pinch" : t < 4.45 ? "open" : t < 5.6 ? "two" : "open";
    const ha = kf(t, [[0, -40], [1.6, -80], [1.78, 8], [2.55, -15], [3.0, 20], [4.45, -52], [5.55, -6]], .34);
    const held = t < 1.83 ? coin(H[0] + 80, H[1] - 6, .9, Math.sin(t * 5) * 6) : "";
    return { back: g(`translate(${x},0) rotate(${lean},500,1100) translate(500,1100) scale(${2 - squash},${squash}) translate(-500,-1100)`, farS + s),
      front: g(`translate(${x},0) rotate(${lean},500,1100) translate(500,1100) scale(${2 - squash},${squash}) translate(-500,-1100)`, near.svg + held + hand(H, ha, kind, BL)) };
  }

  // ---------- Mrs. Oduya: heavy ink, engraved contour shading
  const hatchDef = () => { let s = ""; for (const [id, c, w, ang] of [["sk", "#5a2c1c", 3, 24], ["cl", "#14241f", 3.4, -38], ["hr", "#6d6578", 3.2, 62]]) s += `<pattern id="${id}" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(${ang})"><rect width="11" height="${w}" fill="${c}"/></pattern>`; return s; };
  function oduya(t) {
    const SK = "#a9673f", D = "#3f6255", H = "#e7e0d4";
    const lean = kf(t, [[0, 0], [1.9, 7], [2.2, 3], [2.8, -5], [3.75, -2], [5.75, 6], [6.05, -3]]);
    const tilt = kf(t, [[0, 9], [1.95, -7], [2.8, -3], [3.6, 6], [4.6, -5], [5.45, 8], [6.2, 3]]);
    const jump = kf(t, [[0, 0], [1.86, -26], [2.05, 0]], .25);
    let s = "";
    const body = "M1228,662 Q1330,590 1460,612 Q1600,626 1642,760 Q1668,830 1672,1100 L1180,1100 Q1180,800 1228,662Z";
    s += path(body, D) + path("M1470,616 Q1600,630 1642,760 Q1668,830 1672,1100 L1500,1100 Q1560,800 1470,616Z", "url(#cl)") + path("M1228,664 Q1200,760 1192,1100 L1240,1100 Q1220,800 1268,660Z", "url(#cl)") + path(body, "none", 8);
    s += path("M1288,700 L1476,698 L1500,1100 L1262,1100Z", "#efe2c2", 6) + path("M1440,700 L1476,698 L1500,1100 L1450,1100Z", "url(#hr)") + line("M1292,704 L1268,640 M1472,702 L1490,630", 22) + line("M1292,704 L1268,640 M1472,702 L1490,630", 12, "#efe2c2") + rect(1326, 800, 112, 64, "#e2d2ab", 10, 5);
    s += path("M1318,556 L1420,552 L1428,640 Q1376,690 1322,648Z", SK, 6) + path("M1322,590 Q1370,640 1424,588 L1428,640 Q1376,690 1322,648Z", "url(#sk)") + path("M1296,626 L1368,672 L1330,716 L1280,650Z", "#f5ecd4", 6) + path("M1450,624 L1376,672 L1420,718 L1474,646Z", "#f5ecd4", 6) + oval(1374, 682, 13, 13, "#e0a83c", 4);
    let h = "";
    h += oval(1462, 250, 86, 72, H, 8) + path("M1446,190 Q1540,200 1544,268 Q1520,318 1466,322 Q1510,270 1446,190Z", "url(#hr)") + line("M1402,236 Q1440,200 1496,214 M1404,268 Q1450,236 1520,258", 5);
    const face = "M1240,390 Q1240,286 1354,276 Q1484,272 1496,404 Q1506,520 1416,576 Q1366,602 1312,578 Q1236,530 1240,390Z";
    h += path(face, SK) + path("M1470,330 Q1506,420 1488,480 Q1462,560 1380,590 Q1440,530 1446,450 Q1452,380 1470,330Z", "url(#sk)") + path("M1262,500 Q1290,560 1340,584 Q1310,590 1286,566Z", "url(#sk)") + path(face, "none", 8);
    h += oval(1484, 430, 28, 40, SK, 7) + line("M1488,414 q-24,10 -2,40", 5) + oval(1488, 476, 10, 12, "#e0a83c", 4);
    const hair = "M1236,396 Q1208,270 1330,240 Q1470,204 1514,330 Q1532,388 1500,420 Q1500,350 1450,334 Q1406,296 1350,318 Q1300,300 1272,336 Q1246,356 1246,420Z";
    h += path(hair, H, 8) + path("M1440,250 Q1520,300 1500,416 Q1490,340 1420,300Z", "url(#hr)") + line("M1262,318 Q1300,260 1368,262 M1292,330 Q1350,276 1430,290 M1380,246 Q1460,250 1494,320", 5);
    h += path("M1300,262 Q1348,226 1404,250 Q1356,262 1300,262Z", "#c4523f", 6);
    const lid = kf(t, [[0, .62], [1.95, .04], [2.9, .34], [3.7, .5], [4.6, .1], [5.45, .46]]), look = kf(t, [[0, 2], [1.95, -13], [3.4, -9], [4.6, -13], [5.5, -6]]), down = kf(t, [[0, 9], [1.95, 8], [3.0, 0], [3.7, 0], [6.2, 0]]);
    const blink = [0.6, 3.1, 6.45].reduce((m, b) => Math.max(m, 1 - Math.abs(t - b) / .09), 0), cl = clamp(lid + blink);
    for (const [ex, rx] of [[1296, 25], [1388, 31]]) {
      const id = "le" + ex;
      h += `<clipPath id="${id}"><ellipse cx="${ex}" cy="428" rx="${rx}" ry="24"/></clipPath>` + oval(ex, 428, rx, 24, "#fbf3dc") + oval(ex + look, 430 + down, 9, 10, INK) + oval(ex + look + 3, 426 + down, 3, 3, "#fff") + `<g clip-path="url(#${id})">${rect(ex - 40, 366, 80, 38 + 48 * cl, SK, 0)}${line(`M${ex - 40},${404 + 48 * cl} h80`, 7)}</g>` + oval(ex, 428, rx, 24, "none", 5);
    }
    const bn = kf(t, [[0, 0], [1.95, -22], [2.9, 4], [4.6, -20], [5.45, 2]]), bf = kf(t, [[0, 0], [1.95, -22], [2.9, -12], [3.7, 6], [4.6, -30], [5.45, -18]]);
    h += line(`M1264,${388 + bn} Q1292,${372 + bn} 1322,${382 + bn}`, 11, "#4a4152") + line(`M1356,${380 + bf} Q1394,${364 + bf} 1426,${384 + bf}`, 12, "#4a4152");
    h += path("M1334,424 Q1310,480 1286,496 Q1280,522 1316,520 Q1338,530 1356,512", SK, 7);
    const say = MOUTH("oduya"), mo = say > .04 ? 6 + 22 * say : kf(t, [[0, 0], [1.95, 22], [2.5, 0]]);
    const smile = kf(t, [[0, -4], [3.4, -8], [5.45, 20]]);
    h += mo > 4 ? oval(1336, 551, 24, mo * .8, "#3a1410", 6) : line(`M1298,${548 - smile * .5} Q1338,${552 + smile} 1384,${544 - smile}`, 8) + line("M1388,536 q10,8 6,20", 5);
    // glasses slide down her nose when she looks over them
    const gl = kf(t, [[0, 24], [3.0, 0], [4.55, 20], [5.6, 4]]);
    h += `<g transform="translate(0,${gl})" fill="none" stroke="#d6a43e" stroke-width="7"><circle cx="1294" cy="434" r="42"/><circle cx="1394" cy="434" r="48"/><path d="M1335,428 q6,-10 12,0 M1442,428 L1488,416"/></g>`;
    h += line(`M1270,${408 + gl} l14,-12 M1368,${404 + gl} l16,-12`, 5, "#fff");
    s += g(`rotate(${tilt},1370,620) translate(0,${Math.sin(t * 2.1 + 1) * 3})`, h);
    const whole = (b) => g(`translate(0,${jump}) rotate(${lean},1420,1100)`, b);
    // arms
    const Lh = kf(t, [[0, [1190, 806]], [1.95, [1210, 740]], [2.55, [1196, 812]], [2.85, [1010, 800]], [3.2, [1150, 600]], [4.6, [1120, 640]], [5.4, [1168, 700]], [6.3, [1150, 720]]], .36);
    const Rh = kf(t, [[0, [1372, 800]], [1.95, [1480, 760]], [2.6, [1400, 806]], [4.6, [1530, 660]], [5.35, [1560, 520]], [5.68, [1180, 838]], [6.3, [1230, 820]]], .3);
    const l = arm([1268, 706], Lh, 190, 175, -1, D, "#2b463c", 96), r = arm([1590, 712], Rh, 250, 240, -1, D, "#2b463c", 96);
    const picked = t > 3.02;
    const lk = t < 2.75 ? "open" : t < 5.3 ? "pinch" : "open", la = kf(t, [[0, 186], [2.85, 176], [3.2, 248], [5.4, 208]]), ra = kf(t, [[0, 180], [4.6, 250], [5.35, 270], [5.68, 110], [6.3, 160]], .3);
    // the far hand writes in her ledger until the penny lands, later stamps the card
    const pencil = t < 1.9 ? g(`translate(${Rh[0] - 54 + Math.sin(t * 17) * 9},${Rh[1] - 6}) rotate(-38)`, rect(-12, -96, 18, 110, "#e5b33e", 3, 5) + path("M-12,14 L6,14 L-3,38Z", "#e8c9a0", 4)) : "";
    const stamp = t > 4.7 && t < 6.35 ? g(`translate(${Rh[0] - 40},${Rh[1] + 6})`, rect(-18, -70, 36, 60, "#6b3b2a", 12, 6) + rect(-46, -14, 92, 34, "#8c4b33", 8, 6) + rect(-50, 16, 100, 12, "#b83a2e", 3, 4)) : "";
    const far = r.svg + pencil + stamp + hand(Rh, ra, "fist", SK, -1);
    const near = l.svg + hand(Lh, la, lk, SK, -1) + (picked ? coin(Lh[0] - 62, Lh[1] - 46, .86, Math.sin(t * 3) * 10, 1) : "");
    return { back: whole(s), far: whole(far), near: whole(near) };
  }

  function cat(t) {
    const wake = kf(t, [[0, 0], [1.88, 1]], .3), br = Math.sin(t * 2.4) * 4 * (1 - wake);
    const tail = Math.sin(t * (wake ? 4 : 1.6)) * (10 + 22 * wake);
    let s = line(`M1810,842 Q1900,${850 - wake * 90} ${1852 + tail},${760 - wake * 80}`, 30, "#1c171f");
    s += path(`M1600,852 Q1590,${778 - br - wake * 24} 1700,${768 - br - wake * 30} Q1822,${760 - br - wake * 24} 1836,852Z`, "#1c171f") + line(`M1668,${792 - br} Q1724,${772 - br} 1786,${796 - br} M1700,${814 - br} Q1748,${800 - br} 1808,${822 - br}`, 4, "#6d6570");
    let h = oval(0, 0, 58, 50, "#1c171f") + path("M-52,-22 L-58,-84 L-10,-46Z M14,-48 L58,-86 L52,-18Z", "#1c171f");
    h += wake > .5 ? oval(-20, -6, 14, 17, "#f0cf55") + oval(22, -6, 14, 17, "#f0cf55") + line("M-20,-18 v24 M22,-18 v24", 6) : line("M-34,-2 q14,10 28,0 M8,-2 q14,10 28,0", 5, "#cfc4a6");
    h += path("M-6,14 h14 l-7,9Z", "#c4746a") + line("M-18,24 l-44,-4 M-18,32 l-40,10 M20,24 l44,-4 M20,32 l40,10", 3, "#cfc4a6");
    return s + g(`translate(1650,${806 - wake * 46 - br}) rotate(${-wake * 8})`, h);
  }

  function overlayCounter(t) {
    let s = "";
    // ledger
    s += g("translate(1290,826) rotate(-3)", path("M-96,-8 L0,6 L96,-8 L108,34 L0,48 L-108,34Z", "#f5ecd2", 6) + line("M0,8 V46 M-84,8 h62 M-86,20 h58 M22,10 h64 M24,22 h50", 3, "#9a8a6c"));
    // penny on the counter after the slap, until she takes it
    if (t >= 1.83 && t <= 3.02) { const d = t - 1.83, sq = 1 - .35 * Math.max(0, 1 - d / .16); s += coin(922, 838 - Math.abs(Math.sin(d * 14)) * 46 * Math.exp(-d * 6), .9, d * 40 * Math.exp(-d * 4), .62 * sq); }
    // impact lines and flour puff
    const d = t - 1.83;
    if (d >= 0 && d < .7) {
      for (let i = 0; i < 9; i++) { const a = Math.PI * (1.05 + i * .1125), r0 = 80 + d * 520, r1 = r0 + 90 * (1 - d / .35); if (d < .32) s += line(`M${922 + Math.cos(a) * r0},${842 + Math.sin(a) * r0 * .8} L${922 + Math.cos(a) * r1},${842 + Math.sin(a) * r1 * .8}`, 10); }
      for (let i = 0; i < 14; i++) { const dir = i % 2 ? 1 : -1, x = 922 + dir * (40 + hh(i, 9) * 260 * (1 - Math.exp(-d * 6))); s += oval(x, 848 - hh(i, 8) * 60 * d * 3, (12 + hh(i, 7) * 26) * (1 - d / .7), (10 + hh(i, 7) * 18) * (1 - d / .7), "#f7edd4", 0, 'opacity=".85"'); }
    }
    // the offer card, then the stamp
    const pop = kf(t, [[0, 0], [4.55, 1]], .45);
    if (pop > .01) {
      let c = rect(-230, -150, 460, 300, "#f6ead0", 14, 8) + word(0, -72, "TODAY  1¢", 66) + word(0, 4, "TOMORROW  2¢", 62) + word(0, 76, "…for 30 days", 54, "#8a5a34") + oval(0, -150, 12, 12, "#c4523f", 5);
      const st = t - 5.74;
      if (st > 0) c += g(`translate(60,150) rotate(-12) scale(${1 + .7 * Math.max(0, 1 - st / .12)})`, rect(-170, -62, 340, 124, "none", 16, 12, "#b83a2e") + word(0, 36, "DEAL!", 112, "#b83a2e"));
      s += g(`translate(930,330) rotate(${-4 + Math.sin(t * 2) * 1.2}) scale(${pop})`, c);
    }
    return s;
  }

  window.cues = () => ({ slap: 1.83, pick: 3.02, card: 4.55, stamp: 5.74 });
  window.draw = (t, T) => {
    MOUTH = (who) => ((T && T.mouth && T.mouth[who]) || [])[Math.round(t * 30)] || 0;
    const p = pip(t), o = oduya(t);
    const hit = (at, amp) => { const d = t - at; return d > 0 && d < .4 ? Math.sin(d * 60) * amp * Math.exp(-d * 11) : 0; };
    const shake = hit(1.83, 20) + hit(5.74, 14);
    const zoom = kf(t, [[0, 1.02], [1.9, 1.09, "slow"], [3.9, 1.05, "slow"], [5.7, 1.1]], .7);
    const boil = Math.floor(t * 8) % 3;
    const svg = document.getElementById("s");
    svg.innerHTML = `<defs>${hatchDef()}<filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="${boil + 2}"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G"/></filter>
      <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" seed="9"/><feColorMatrix values="0 0 0 0 .2  0 0 0 0 .12  0 0 0 0 .08  0 0 0 1.4 -.62"/></filter>
      <radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#3a1d10" stop-opacity="0"/><stop offset="1" stop-color="#3a1d10" stop-opacity=".45"/></radialGradient></defs>
      <g transform="translate(${960 + shake},${560 + shake * .6}) scale(${zoom}) translate(-960,-560)">
        ${shelves(t)}
        <g filter="url(#ink)">${o.back}${o.far}${p.back}${counterTop()}${cat(t)}${overlayCounter(t)}${o.near}${p.front}</g>
      </g>
      <rect width="1920" height="1080" fill="url(#vig)"/><rect width="1920" height="1080" filter="url(#paper)" opacity=".28"/>`;
  };
})();
