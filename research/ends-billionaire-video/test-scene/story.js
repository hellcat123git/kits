// Storyboard: six setups for a 20 s sequence. Layout drafts, not final art.
(function () {
  const { K, p, n, l, r, el, rnd, pip, oduya, background, counter, penny, loaf, reset } = window.parts;
  const txt = (x, y, t, s = 40, c = K, a = "middle") => `<text x="${x}" y="${y}" font-size="${s}" font-weight="700" text-anchor="${a}" fill="${c}">${t}</text>`;
  const at = (x, y, sc, body, flip = 1) => `<g transform="translate(${x},${y}) scale(${sc * flip},${sc})">${body}</g>`;

  function folk(x, y, s, o = {}) {           // lined townsfolk: pale faces, striped coats
    const coat = o.coat || ["#3d4a78", "#6b4a3a", "#2f5d52", "#7a3f4a", "#54506b"][Math.floor(rnd(0, 5))];
    const up = o.panic;
    const ph = o.walk == null ? null : o.walk * Math.PI * 2;
    let g = el(0, 0, 60, 10, "#000", 0, 'opacity=".25"');
    for (const [hip, k] of [[-20, 0], [20, Math.PI]]) {
      const sw = ph == null ? 0 : Math.sin(ph + k) * 34, lift = ph == null ? 0 : Math.max(0, Math.cos(ph + k)) * 18;
      g += l(`M${hip},-90 Q${hip + sw * .4 + lift},-50 ${hip + sw},${-6 - lift}`, 17) + p(`M${hip + sw - 14},${-10 - lift} h34 v10 h-34Z`, K);
    }
    const body = "M-38,-224 Q0,-240 38,-224 L54,-86 Q0,-72 -54,-86Z";
    g += p(body, coat);
    for (let i = -28; i <= 28; i += 14) g += l(`M${i * .7},-216 L${i},-90`, 3, "#fff", 'opacity=".25"');
    const arm = up ? ["M-34,-212 Q-84,-230 -74,-300", "M34,-212 Q84,-230 74,-300", [-74, -306], [74, -306]] : ["M-34,-212 Q-58,-170 -50,-122", "M34,-212 Q58,-170 50,-122", [-50, -116], [50, -116]];
    g += l(arm[0], 24) + l(arm[0], 15, coat) + l(arm[1], 24) + l(arm[1], 15, coat) + el(...arm[2], 13, 13, "#f1e6cf", 4) + el(...arm[3], 13, 13, "#f1e6cf", 4);
    g += el(0, -274, 36, 44, "#f1e6cf");
    for (let i = 0; i < 5; i++) g += l(`M${-32 + i * 2},${-276 + i * 9} l16,4`, 2, K);
    g += el(-10, -280, 8, 9, "#fff", 3) + el(16, -280, 8, 9, "#fff", 3) + `<circle cx="-9" cy="-278" r="3.5" fill="${K}"/><circle cx="17" cy="-278" r="3.5" fill="${K}"/>`;
    g += up ? el(3, -248, 10, 13, "#5e1f2a", 4) : l("M-10,-248 q12,6 26,0", 4) + p("M-16,-262 q18,-10 36,0 q-18,8 -36,0Z", K, 2);
    g += p("M-48,-306 h96 v10 h-96Z M-30,-308 q0,-42 30,-42 q30,0 30,42Z", o.hat || "#2b2233");
    return at(x, y, s, g, o.flip || 1);
  }
  function pigeon(x, y, s) {
    return at(x, y, s, el(0, -40, 52, 34, "#8d8fa8") + p("M-40,-52 L-90,-30 L-44,-28Z", "#6e708c") + el(40, -78, 24, 24, "#8d8fa8") + p("M60,-80 l28,10 l-28,8Z", "#e8a13c", 4) +
      el(46, -84, 8, 8, "#fff", 3) + `<circle cx="49" cy="-83" r="4" fill="${K}"/>` + l("M-30,-42 q30,22 56,-4", 5) + l("M-8,-8 v10 M18,-8 v10", 6, "#c8473f"));
  }
  function cat(x, y, s) {
    return at(x, y, s, p("M-50,0 Q-66,-72 -10,-78 Q46,-86 52,-40 L56,0Z", "#2c2233") + el(30, -100, 36, 32, "#2c2233") + p("M2,-118 l-2,-36 l28,22Z M40,-128 l30,-20 l-4,36Z", "#2c2233") +
      el(20, -104, 9, 11, "#f2d35a", 3) + el(46, -104, 9, 11, "#f2d35a", 3) + l("M20,-110 v12 M46,-110 v12", 3) + l("M-50,-20 Q-100,-24 -86,-92", 14, "#2c2233"));
  }
  const coin = (x, y, s) => at(x, y, s, el(0, 0, 30, 30, "#d98742", 4) + el(0, 0, 19, 19, "#e9a05a", 3) + l("M-5,-5 l7,-7 v23", 4, "#7a3d18"));
  function heap(cx, base, w, h, count, s = 1) {       // a mound of pennies: coins with edges, shine and shade
    const d = `M${cx - w / 2},${base} Q${cx - w / 4},${base - h} ${cx},${base - h} Q${cx + w / 4},${base - h} ${cx + w / 2},${base}Z`;
    const coins = [];
    for (let i = 0; i < count; i++) { const u = rnd(-1, 1), top = h * .96 * (1 - u * u); coins.push([cx + u * w / 2 * .96, base - rnd(0, Math.max(6, top)), rnd(.8, 1.25) * s, rnd(-14, 14), rnd()]); }
    coins.sort((a, b) => a[1] - b[1]);
    let g = p(d, "#8f4a22", 6);
    for (const [x, y, k, rot, q] of coins) {
      const face = q > .93;
      g += `<g transform="translate(${x.toFixed(0)},${y.toFixed(0)}) rotate(${rot.toFixed(0)}) scale(${k.toFixed(2)})">` + (face
        ? el(0, 0, 27, 25, "#e39a52", 3.5) + el(0, 0, 17, 16, "#f0b271", 2) + l("M-3,-4 l6,-6 v19", 4, "#7a3d18")
        : el(0, 6, 29, 12, "#8a4a20", 3.5) + el(0, 0, 29, 12, q > .5 ? "#e09248" : "#c97636", 3.5) + l("M-19,-3 Q-6,-10 12,-7", 3, "#ffd39a")) + `</g>`;
    }
    return g + n(d, "url(#mound)");
  }
  function street(tone = "#8fd0cf") {
    let g = `<rect width="1920" height="1080" fill="${tone}"/><circle cx="1500" cy="190" r="80" fill="#fff0b8"/>`;
    const cols = ["#c4705a", "#d9a25e", "#7d9c8a", "#a9584f", "#8c6f9e", "#c98f5c"];
    for (let x = -40, i = 0; x < 1940; i++) {
      const w = rnd(250, 340), h = rnd(520, 700);
      g += r(x, 800 - h, w, h, cols[i % 6], 5, 0) + r(x - 8, 800 - h - 24, w + 16, 30, "#6b3f31", 5);
      for (let yy = 800 - h + 40; yy < 560; yy += 110) for (let xx = x + 30; xx < x + w - 60; xx += 82) g += r(xx, yy, 46, 70, rnd() > .7 ? "#ffdf8f" : "#3f4f66", 4) + l(`M${xx + 23},${yy} v70`, 3) + r(xx - 6, yy + 70, 58, 10, "#e6d3a8", 3);
      for (let k = 0; k < w - 20; k += 40) g += p(`M${x + 10 + k},610 h40 v34 q-20,22 -40,0Z`, (k / 40) % 2 ? "#f1e3c4" : "#c34b40", 4);
      g += r(x + 26, 664, w - 52, 136, "#4b5d6e", 5) + txt(x + w / 2, 600, ["BAKERY", "HATS", "SOAP", "SHOES", "TAILOR", "FISH"][i % 6], 38, "#fdf3dc");
      x += w;
    }
    g += `<rect y="800" width="1920" height="280" fill="#8d7f88"/>` + l("M0,800 H1920", 7);
    for (let y = 836, row = 0; y < 1080; y += 46, row++) for (let x = (row % 2) * 50 - 50; x < 1920; x += 100) g += `<ellipse cx="${x + 50}" cy="${y}" rx="44" ry="19" fill="#a2929a" stroke="#5e505c" stroke-width="3"/>`;
    return g;
  }
  const P = (x, y, s, st) => at(x, y, s, pip(st));
  const hud = (v, d) => at(1590, 40, 1, r(0, 0, 290, 130, "#e2ab47", 6, 20) + txt(145, 36, "PAYMENT", 24) + r(12, 48, 266, 66, "#f6ead0", 4, 8) + txt(145, 97, v, v.length > 8 ? 40 : 50) + r(70, 138, 150, 40, K, 0, 6) + txt(145, 167, "DAY " + d, 24, "#f6ead0"));

  const FRAMES = [
    () => street("#f4c27a") + `<rect width="1920" height="1080" fill="#20121f" opacity=".12"/>` + [120, 320, 1500, 1720].map((x) => folk(x, 830, .8, { flip: x > 960 ? -1 : 1 })).join("") +
      at(960, 800, 7, el(0, 24, 46, 11, "#000", 0, 'opacity=".35"')) + at(960, 800, 7, penny(0, 0)) + pigeon(1420, 1010, 2.4).replace(/scale\(2.4,2.4\)/, "scale(-2.4,2.4)") + P(330, 1560, 1.7, { raise: .1, mouth: "o", lx: 4, ly: 6, brow: -12 }),
    () => background() + at(1340, 736, 1.04, oduya({ lid: .5, brow: -6 }), -1) + counter() + P(650, 990, 1.04, { mouth: "grin" }) + cat(1600, 730, 1.1) + hud("$0.01", 1),
    () => `<g transform="translate(960,540) scale(1.5) translate(-1280,-560)">` + background() + at(1340, 736, 1.04, oduya({ lid: .55, mouth: "smirk" }), -1) + counter() + [0, 1, 2, 3, 4, 5, 6].map((i) => { let g = ""; for (let k = 0; k < 2 ** i; k++) g += `<ellipse cx="${990 + i * 62 + (k % 4) * 9 - 14}" cy="${728 - Math.floor(k / 4) * 6}" rx="11" ry="5" fill="#d98742" stroke="${K}" stroke-width="2"/>`; return g + txt(990 + i * 62, 790, i + 1, 26, "#fdf3dc"); }).join("") + `</g>` + hud("$0.64", 7),
    () => background() + at(1340, 736, 1.04, oduya({ lid: 0, brow: -14, mouth: "o", pop: .7, lx: 6 }), -1) + counter() + heap(520, 1080, 1200, 620, 520) + heap(1600, 1080, 620, 280, 160) + P(520, 505, .62, { mouth: "o", coin: 0, front: [[120, -420], [150, -540], -80, "open"], back: [[-130, -430], [-150, -545], -100, "open"] }) + cat(1190, 800, 1.5) + [[820, 250], [930, 380], [760, 130], [1010, 210]].map(([x, y]) => coin(x, y, .9)).join("") + hud("$5,242.88", 20),
    () => { let g = street("#e58a63") + heap(420, 1080, 1500, 640, 700, 1.3) + heap(1500, 1100, 1300, 420, 420, 1.3);
      for (const [x, y, s, a] of [[300, 640, .95, -28], [700, 520, .8, 18], [1180, 800, 1, -12], [1560, 760, .85, 30]]) g += `<g transform="rotate(${a},${x},${y})">${folk(x, y, s, { panic: true })}</g>`;
      g += heap(960, 1180, 2100, 320, 500, 1.6) + pigeon(1700, 260, 1.5);
      for (let i = 0; i < 70; i++) g += coin(rnd(0, 1920), rnd(120, 760), rnd(.5, 1.3));
      return g + hud("$5,368,709.12", 30); },
    () => { let g = street("#2e3a63") + `<rect width="1920" height="800" fill="#1a1430" opacity=".35"/>` + el(420, 260, 130, 130, "#d98742", 8) + el(420, 260, 90, 90, "#e9a05a", 5) + txt(420, 305, "1", 130, "#7a3d18") + heap(760, 1100, 1700, 620, 760, 1.2) + P(760, 520, .72, { mouth: "grin", sly: 1, coin: 0, front: [[110, -300], [60, -300], 150, "rest"], back: [[-120, -310], [-60, -290], 30, "rest"] });
      const held = { lid: .55, mouth: "smirk", browR: -10, arms: [[[-150, -110], [-84, -168], -10, "rest"], [[150, -110], [92, -168], 190, "rest"]] };
      g += at(1450, 800, 1.2, oduya(held), -1) + at(1450, 640, .9, r(-230, -40, 460, 130, "#e2ab47", 8, 16) + r(-212, -22, 424, 94, "#f6ead0", 4, 8) + txt(0, 46, "YOUR BAKERY", 56)) + heap(1500, 1150, 760, 300, 260, 1.2);
      return g; },
  ];
  window.story = { folk, heap, pigeon, cat, coin, street };
  window.frame = (i) => {
    reset(11 + i);
    const d = `<defs><pattern id="h" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-30)"><rect width="10" height="3.2" fill="${K}" opacity=".28"/></pattern><pattern id="h2" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><rect width="8" height="2.2" fill="${K}" opacity=".22"/></pattern>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd0cf"/><stop offset="1" stop-color="#ffd59a"/></linearGradient><linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".34"/><stop offset="1" stop-color="#ffe9a8" stop-opacity=".03"/></linearGradient>
      <radialGradient id="glow"><stop offset=".35" stop-color="#ffe29a" stop-opacity=".75"/><stop offset="1" stop-color="#ffe29a" stop-opacity="0"/></radialGradient>
      <linearGradient id="mound" x1="0" y1="0" x2="1" y2="1"><stop offset=".2" stop-color="#ffdca0" stop-opacity=".18"/><stop offset=".55" stop-color="#ffdca0" stop-opacity="0"/><stop offset="1" stop-color="#2a0f1c" stop-opacity=".45"/></linearGradient><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .13  0 0 0 0 .08  0 0 0 0 .14  0 0 0 1.5 -.6"/></filter></defs>`;
    return d + FRAMES[i]() + `<rect width="1920" height="1080" filter="url(#grain)" opacity=".32"/>`;
  };
  window.sheet = () => {
    const caps = [["1 · 0.0s  Penny close-up; camera pulls up to Pip", "Pip finds a penny."], ["2 · 2.5s  Whip pan into the bakery", "He offers the baker a deal: double it daily for a month."], ["3 · 7.0s  Stacks grow along the counter", "The first week costs her a dollar twenty-seven."],
      ["4 · 10.0s  Coins burst out; cat and Pip ride them", "By day twenty, it's over a ton of pennies."], ["5 · 13.0s  Wall bursts: coin flood down the street", "Day thirty alone is over thirteen hundred tons."], ["6 · 17.0s  Flood penny becomes the moon; reveal", "Mrs. Oduya would like to renegotiate."]];
    return caps.map(([a, b], i) => { const x = 20 + (i % 2) * 970, y = 20 + Math.floor(i / 2) * 660;
      return `<svg x="${x}" y="${y}" width="950" height="534" viewBox="0 0 1920 1080">${frame(i)}</svg>` + r(x, y, 950, 534, "none", 6, 4) + txt(x + 8, y + 575, a, 30, "#fdf3dc", "start") + txt(x + 8, y + 618, "“" + b + "”", 28, "#ffd27a", "start"); }).join("");
  };
})();
