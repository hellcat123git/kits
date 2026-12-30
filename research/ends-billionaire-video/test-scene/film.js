// The six-shot sequence. filmFrame(t, timing) -> SVG for that instant. Pure function of time.
(function () {
  const { K, p, n, l, r, el, pip, oduya, background, counter, penny, reset } = window.parts;
  const { folk, heap, pigeon, cat, coin } = window.story;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
  const out = (x) => 1 - (1 - clamp(x)) ** 3;
  const back = (x) => { x = clamp(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
  const lerp = (a, b, u) => Array.isArray(a) ? a.map((v, i) => lerp(v, b[i], u)) : typeof a === "number" && typeof b === "number" ? a + (b - a) * u : u < .5 ? a : b;
  const hh = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const at = (x, y, s, body, rot = 0, flip = 1) => `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s * flip},${s})">${body}</g>`;
  const txt = (x, y, t, s, c = K) => `<text x="${x}" y="${y}" font-size="${s}" font-weight="700" text-anchor="middle" fill="${c}">${t}</text>`;
  const cam = (body, x, y, z) => { x = clamp(x, 960 / z, 1920 - 960 / z); y = clamp(y, 540 / z, 1080 - 540 / z); return `<g transform="translate(960,540) scale(${z}) translate(${-x},${-y})">${body}</g>`; };
  const money = (c) => "$" + (c / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const hud = (title, v, day, bump = 1) => at(1735, 104, bump, at(-145, -70, 1, r(0, 0, 290, 130, "#e2ab47", 6, 20) + txt(145, 36, title, 24) + r(12, 48, 266, 66, "#f6ead0", 4, 8) + txt(145, 97, v, v.length > 8 ? 40 : 50) + r(70, 138, 150, 40, K, 0, 6) + txt(145, 167, "DAY " + day, 24, "#f6ead0")));
  const blink = (t) => [1.9, 4.6, 8.3, 14.9, 21.8].reduce((m, b) => Math.max(m, t > b && t < b + .2 ? 1 - Math.abs((t - b) / .1 - 1) : 0), 0);

  // Pip poses (all keys present so they can be blended)
  const STAND = [[[-42, -170], [-50, -44], 0], [[62, -170], [76, -44], 0]];
  const P = (o) => Object.assign({ drop: 0, legs: STAND, front: [[88, -300], [92, -214], 84, "pinch"], back: [[-96, -318], [-84, -232], 98, "rest"], mouth: "smile", brow: 0, ly: 0, lx: 0, coin: 0, sly: 0, raise: 1 }, o);
  const GRAB = P({ drop: 110, legs: [[[-110, -130], [-70, -44], 0], [[130, -150], [80, -44], 0]], front: [[150, -250], [190, -150], 60, "pinch"], mouth: "o", ly: 7, brow: -12 });
  const OFFER = P({ front: [[112, -318], [152, -424], -72, "pinch"], mouth: "grin", coin: 1, brow: -5 });
  const CHEER = P({ front: [[120, -420], [150, -540], -80, "open"], back: [[-130, -430], [-150, -545], -100, "open"], mouth: "o", brow: -14 });
  const SURF = P({ drop: 60, legs: [[[-150, -150], [-150, -44], -8], [[150, -170], [160, -60], 12]], front: [[150, -380], [250, -350], 10, "open"], back: [[-170, -400], [-250, -370], 190, "open"], mouth: "grin", brow: -8 });
  const SMUG = P({ front: [[110, -300], [60, -300], 150, "rest"], back: [[-120, -310], [-60, -290], 30, "rest"], mouth: "grin", sly: 1 });
  const walk = (ph) => [0, Math.PI].map((k, i) => { const s = Math.sin(ph + k), lift = Math.max(0, Math.cos(ph + k)) * 42, x = (i ? 30 : -20) + s * 92; return [[x * .62 + lift * .8, -172 - lift * .4], [x, -44 - lift], -s * 16]; });

  window.filmCues = (T) => {
    const L = T.lines, c = { l: L.map((x) => x.start), e: L.map((x) => x.end), end: T.duration };
    c.grab = L[0].start + .25; c.s2 = L[1].start - .3; c.double = L[1].start + (L[1].end - L[1].start) * .58;
    c.s3 = L[2].start - .2; c.stacks = [0, 1, 2, 3, 4, 5, 6].map((i) => L[2].start + .05 + i * .33);
    c.s4 = L[3].start - .2; c.burst = L[3].start + (L[3].end - L[3].start) * .62;
    c.s5 = L[4].start - .1; c.surge = L[4].start + (L[4].end - L[4].start) * .55;
    c.fly = L[5].start - .75; c.s6 = L[5].start - .25; c.rise = L[5].start + .1; c.land = L[5].end + .55;
    return c;
  };

  function shot1(t, c) {
    const u = ease((t - c.grab - .45) / 1.3), g = out((t - c.grab + .25) / .3), stand = ease((t - c.grab - .35) / .7);
    let pose = lerp(P({}), GRAB, g); if (stand > 0) pose = lerp(GRAB, OFFER, stand);
    const got = t > c.grab + .1; pose.coin = got ? 1 : 0; pose.blink = blink(t);
    const peck = t < c.grab - .2 ? Math.abs(Math.sin(t * 9)) * 26 : 0, flee = out((t - c.grab) / .5);
    let w = `<rect width="1920" height="1080" fill="#f4c27a"/>` + story.street("#f4c27a");
    for (let i = 0; i < 6; i++) { const dir = i % 2 ? -1 : 1, x = ((hh(i, 1) * 2300 + dir * t * (70 + i * 14)) % 2300 + 2300) % 2300 - 190; reset(40 + i); w += at(x, 824 + i * 6, .72, folk(0, 0, 1, { walk: (t * 1.4 + i / 5) % 1, flip: dir, coat: ["#3d4a78", "#6b4a3a", "#2f5d52", "#7a3f4a", "#54506b"][i % 5] })); }
    w += got ? "" : at(790, 935, 1, el(0, 30, 52, 12, "#000", 0, 'opacity=".35"') + penny(0, 0));
    w += at(1010 + flee * 330 - peck * .4, 965 - Math.sin(flee * Math.PI) * 160 + peck * .5, 1.5, pigeon(0, 0, 1), peck * .7 * -1 + (flee > 0 && flee < 1 ? Math.sin(t * 40) * 14 : 0), -1);
    w += at(560 - (1 - g) * 500, 1000, 1, pip(pose));
    return cam(w, lerp(830, 960, u), lerp(900, 540, u), lerp(2.3, 1, u) + (1 - u) * t * .06);
  }
  function bakery(t, c, odu, pose, pipX, extra = "") {
    reset(7);
    return background() + at(1340, 736, 1.04, oduya(odu), 0, -1) + counter() + at(pipX, 990, 1.04, pip(pose)) + extra;
  }
  function shot2(t, c) {
    const u = t - c.s2, arrive = out(u / 1.15), x = lerp(60, 650, arrive), raise = ease((u - 1.15) / .45);
    let pose = lerp(P({ legs: walk(u * 8.5), coin: 1, front: [[60, -320], [110, -270], 40, "pinch"] }), OFFER, raise);
    if (arrive < .99) pose.legs = walk(u * 8.5); pose.coin = 1; pose.blink = blink(t); pose.bob = Math.sin(t * 4) * 3;
    const d = t - c.double, odu = { lid: d > 0 ? .28 : .55, lx: u > 1.3 ? 4 : 0, brow: 0, browR: d > 0 ? -15 * back(d / .3) : 0, mouth: d > .5 ? "smirk" : "flat", tilt: d > 0 ? -4 * ease(d / .5) : 0, headY: Math.sin(t * 2) * 2 };
    const world = bakery(t, c, odu, pose, x, at(1600, 730, 1.1, cat(0, 0, 1), Math.sin(t * 3) * 3));
    return cam(world, 960 - 60 * ease(u / 4), 560, 1.02 + .1 * ease(u / 4)) + hud("TODAY", d > 0 ? "x 2" : "$0.01", d > 0 ? 2 : 1, 1 + .2 * Math.max(0, 1 - Math.abs(d) / .25));
  }
  function shot3(t, c) {
    let day = 0, stacks = "";
    c.stacks.forEach((when, i) => {
      if (t < when - .18) return; if (t >= when) day = i + 1;
      const fall = clamp((t - (when - .18)) / .18), squash = t > when ? Math.max(0, 1 - (t - when) / .18) : 0, count = [1, 2, 3, 5, 8, 12, 18][i], x = 975 + i * 66;
      let s = "";
      for (let k = 0; k < count; k++) s += `<ellipse cx="${(hh(k, i) - .5) * 5}" cy="${-k * 7}" rx="26" ry="9" fill="${k % 2 ? "#e09248" : "#c97636"}" stroke="${K}" stroke-width="2.5"/>`;
      stacks += `<g transform="translate(${x},${726 - (1 - fall * fall) * 420}) scale(${1 + squash * .25},${1 - squash * .2})">${s}</g>` + (t >= when ? txt(x, 790, i + 1, 26, "#fdf3dc") : "");
    });
    const late = t - c.stacks[6], odu = { lid: late > .15 ? .15 : .55, lx: 5, brow: late > .15 ? -9 * back((late - .15) / .3) : 0, mouth: late > .15 ? "flat" : "smirk", headY: Math.sin(t * 2) * 2 };
    reset(7);
    const world = background() + at(1340, 736, 1.04, oduya(odu), 0, -1) + counter() + stacks;
    return cam(world, 1220 + (t - c.s3) * 18, 580, 1.55 + (t - c.s3) * .025) + hud("PAID SO FAR", money(Math.max(0, 2 ** day - 1)), Math.max(1, day), day ? 1 + .1 * Math.max(0, 1 - (t - c.stacks[day - 1]) / .15) : 1);
  }
  function shot4(t, c) {
    const u = t - c.s4, b = t - c.burst, climb = ease((t - c.s4) / (c.burst - c.s4)), boom = out(b / .7);
    const day = Math.round(lerp(8, 20, climb));
    const level = .1 + climb * .22 + back(b / .6) * .58 * (b > 0 ? 1 : 0);
    const pose = lerp(lerp(OFFER, CHEER, ease(b / .25)), SURF, ease((b - .65) / .35)); pose.coin = b > 0 ? 0 : 1; pose.blink = blink(t);
    const odu = b > 0 ? { lid: 0, brow: -14, mouth: "o", pop: back(b / .3), lx: 6, arms: [[[-150, -200], [-90, -340], -70, "open"], [[140, -200], [100, -340], 250, "open"]] } : { lid: lerp(.45, .1, climb), lx: 6, brow: -8 * climb, mouth: "flat" };
    reset(7);
    let w = background() + at(1340, 736, 1.04, oduya(odu), 0, -1) + counter();
    reset(21); w += at(520, 1080, 1, `<g transform="scale(1,${level})">${heap(0, 0, 1200, 600, 520)}</g>`);
    reset(22); w += at(1620, 1080, 1, `<g transform="scale(1,${level * .9})">${heap(0, 0, 640, 320, 160)}</g>`);
    w += at(lerp(650, 520, boom), lerp(990, 560, b > 0 ? back(b / .6) : 0) + Math.sin(t * 9) * (b > .6 ? 8 : 0), lerp(1.04, .58, boom), pip(pose), b > .65 ? Math.sin(t * 7) * 5 : 0);
    w += at(lerp(1600, 1150, boom), lerp(730, 800, boom) - Math.sin(clamp(b / .8) * Math.PI) * 420, 1.3, cat(0, 0, 1), boom * 360);
    for (let i = 0; i < 90; i++) {
      const born = i < 14 ? c.s4 + i * .1 : c.burst + hh(i, 3) * .35, a = t - born; if (a < 0) continue;
      const x = 500 + (i % 3) * 420 + (hh(i, 4) - .5) * 900 * a, y = 900 - (500 + hh(i, 5) * 900) * a + 900 * a * a;
      if (y < 1100) w += coin(x, y, .5 + hh(i, 6) * .8);
    }
    const shake = b > 0 && b < .6 ? Math.sin(b * 70) * 22 * (1 - b / .6) : 0;
    const wall = ease((t - (c.s5 - .28)) / .28);
    let o = cam(w, 960 + shake, 540 + shake * .6, 1.03 + .05 * clamp(u / 3)) + hud("TODAY", money(2 ** (day - 1)), day);
    if (wall > 0) { reset(31); o += at(960, 1300 + (1 - wall) * 900, 1, heap(0, 0, 3600, 1700, 900, 2.4)); }
    return o;
  }
  function shot5(t, c) {
    const u = t - c.s5, s = out((t - c.surge) / .9), day = Math.round(lerp(21, 30, ease(u / (c.surge - c.s5))));
    let w = story.street("#e58a63");
    reset(51); w = (reset(15), story.street("#e58a63"));
    const lift = s * 130;
    reset(52); w += at(420 + Math.sin(t * 2.2) * 60, 1090 - lift + Math.sin(t * 5) * 14, 1, heap(0, 0, 1600, 560, 620, 1.3));
    reset(53); w += at(1540 + Math.sin(t * 2.2 + 2) * 60, 1110 - lift + Math.sin(t * 5 + 2) * 14, 1, heap(0, 0, 1400, 430, 420, 1.3));
    for (let i = 0; i < 4; i++) {
      const x = ((250 + i * 470 + u * (150 + i * 20)) % 2150) - 100, y = 690 + (i % 2) * 90 - lift + Math.sin(t * 6 + i * 2) * 34;
      reset(60 + i); w += at(x, y, .9, folk(0, 0, 1, { panic: true, coat: ["#3d4a78", "#2f5d52", "#7a3f4a", "#54506b"][i] }), Math.sin(t * 4.5 + i) * 28);
    }
    const pose = Object.assign({}, SURF, { blink: blink(t) });
    w += at(lerp(-150, 940, out(u / 1.4)) + Math.sin(t * 2) * 40, 640 - lift * 1.4 + Math.sin(t * 6) * 18, .66, pip(pose), Math.sin(t * 5) * 7);
    reset(54); w += at(960, 1210 - lift * .7 + Math.sin(t * 4) * 16, 1, heap(0, 0, 2400, 330, 520, 1.6));
    w += at(1500 - u * 110, 250 + Math.sin(t * 7) * 30, 1.3, pigeon(0, 0, 1), Math.sin(t * 16) * 10, -1);
    for (let i = 0; i < 80; i++) { const y = ((hh(i, 8) * 1100 + u * (420 + hh(i, 9) * 500)) % 1100) - 60; w += coin((hh(i, 7) * 2100 + u * 200) % 2000 - 40, y, .35 + hh(i, 10) * .75); }
    const shake = s > 0 && s < 1 ? Math.sin(t * 55) * 14 * (1 - s) : 0;
    let o = cam(w, 960 + shake, 540, 1.03 + .06 * clamp(u / 3.5)) + hud("TODAY", money(2 ** (day - 1)), day, 1 + (day === 30 ? .16 : 0));
    const open = out(u / .45);
    if (open < 1) { reset(31); o += at(960, 1300 + open * 1900, 1, heap(0, 0, 3600, 1700, 900, 2.4)); }
    const fly = ease((t - c.fly) / (c.s6 - c.fly));
    if (fly > 0) o += at(lerp(1100, 960, fly), lerp(700, 540, fly), lerp(.6, 42, fly * fly), coin(0, 0, 1), fly * 360);
    return o;
  }
  function shot6(t, c) {
    const u = t - c.s6, m = out(u / .8), up = back((t - c.rise) / .7), land = t - c.land;
    const moon = at(lerp(960, 420, m), lerp(540, 260, m), lerp(42, 4.4, m), `<circle r="44" fill="url(#glow)" opacity="${m}"/>` + coin(0, 0, 1)) +
      (m > .9 ? [[370, 215, 16], [472, 300, 22], [398, 335, 10]].map(([x, y, q]) => el(x, y, q, q * .8, "#c97636", 0, 'opacity=".65"')).join("") : "");
    reset(15); let w = story.street("#2e3a63") + `<rect width="1920" height="800" fill="#1a1430" opacity=".4"/>`;
    for (let i = 0; i < 40; i++) w += el(hh(i, 11) * 1920, hh(i, 12) * 330, 3, 3, "#fff3c4", 0, `opacity="${.4 + .6 * Math.abs(Math.sin(t * 2 + i))}"`);
    w += moon;
    reset(71); w += heap(760, 1100, 1700, 620, 760, 1.2);
    const pose = lerp(Object.assign({}, OFFER), SMUG, ease((t - c.rise - .6) / .4)); pose.blink = blink(t); pose.coin = pose.sly > .5 ? 0 : 1;
    pose.sly = pose.sly > .5 ? 1 : 0;
    w += at(760, 520, .72, pip(pose));
    const held = { lid: land > 0 ? .2 : .55, mouth: "smirk", browR: -10 + (land > 0 ? -8 : 0), lx: 5, arms: [[[-150, -110], [-84, -168], -10, "rest"], [[150, -110], [92, -168], 190, "rest"]] };
    reset(7);
    const rise = (1 - up) * 620;
    w += at(1450, 800 + rise, 1.2, oduya(held), -6, -1) + at(1450, 640 + rise, .9, r(-230, -40, 460, 130, "#e2ab47", 8, 16) + r(-212, -22, 424, 94, "#f6ead0", 4, 8) + txt(0, 46, "YOUR BAKERY", 56), -3);
    reset(72); w += heap(1500, 1150, 760, 300, 260, 1.2);
    const fly = out((t - c.land + .5) / .5);
    w += at(lerp(2100, 1610, fly), lerp(200, 600 + rise, fly), 1.2, pigeon(0, 0, 1), fly < 1 ? Math.sin(t * 30) * 14 : 0, -1);
    return cam(w, 960 + 90 * ease((u - 1.5) / 2), 540 - 40 * ease((u - 1.5) / 2), 1.0 + .07 * ease((u - .8) / 3));
  }

  window.filmFrame = (t, T) => {
    const c = filmCues(T);
    reset(11);
    const defs = frame(0).split("</defs>")[0] + "</defs>";
    let body;
    if (t < c.s2) body = shot1(t, c); else if (t < c.s3) body = shot2(t, c); else if (t < c.s4) body = shot3(t, c);
    else if (t < c.s5) body = shot4(t, c); else if (t < c.s6) body = shot5(t, c); else body = shot6(t, c);
    const whip = 1 - Math.abs(t - c.s2) / .22; // whip pan into the bakery
    if (whip > 0) body = `<g transform="translate(${(t < c.s2 ? -1 : 1) * whip * whip * 700},0)">${body}</g>` + Array.from({ length: 26 }, (_, i) => `<rect x="${hh(i, 20) * 1900 - 300}" y="${i * 43}" width="${500 + hh(i, 21) * 700}" height="${6 + hh(i, 22) * 16}" fill="#fff3dc" opacity="${whip * .6}"/>`).join("");
    const fade = clamp((t - (c.end - .35)) / .35);
    return `<rect width="1920" height="1080" fill="#22161f"/>` + defs + body + `<rect width="1920" height="1080" filter="url(#grain)" opacity=".32"/>` + (fade ? `<rect width="1920" height="1080" fill="#000" opacity="${fade}"/>` : "");
  };
  window.cues = window.filmCues;
})();
