// The shot: frameState(t, timing) -> the state scene() draws. Pure function of time, so renders are repeatable.
(function () {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
  const back = (x) => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
  const tw = (t, a, d, from, to, f = ease) => from + (to - from) * f((t - a) / d);
  const blink = (t, times) => times.reduce((m, b) => Math.max(m, t > b && t < b + .2 ? 1 - Math.abs((t - b) / .1 - 1) : 0), 0);
  const money = (c) => "$" + (c / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const cam = (x, y, z) => ({ z, x: clamp(x, 960 / z, 1920 - 960 / z), y: clamp(y, 540 / z, 1080 - 540 / z) });

  window.cues = (T) => {
    const [a, b, c, d] = T.lines.map((l) => l.start);
    const land = d + 2.7;
    return { a, b, c, d, land, raise: a + .1, days: [b + 1.45, b + 2.05, b + 2.6], thirty: b + 3.25, brow: c + 2.25, smirk: c + 3.0,
      count: Array.from({ length: 30 }, (_, i) => d + .15 + (land - d - .15) * (1 - (1 - i / 29) ** 1.8)), end: T.duration };
  };

  window.frameState = (t, T) => {
    const K = window.cues(T), shot = t < K.c - .12 ? 1 : t < K.d - .12 ? 2 : 3, after = t - K.land;
    const breathe = Math.sin(t * 2.1) * 2.2;
    const pip = { raise: tw(t, K.raise, .6, 0, 1, back), blink: blink(t, [1.6, 4.4, 9.2, 12.3, 15.2]), mouth: t < K.raise + .15 ? "smile" : "grin",
      bob: Math.sin(t * 3.4) * 4, coin: 1, tilt: Math.sin(t * 1.3) * 1.2, lx: 0, ly: 0, brow: tw(t, K.raise, .35, 6, -5, back) };
    const oduya = { lid: .55, lx: 0, brow: 0, browR: 0, mouth: "flat", pop: 0, tilt: 0, headY: 0, blink: 0 };
    let view, hop = 0, hud = { title: "PAYMENT", value: "$0.01", day: 1, bump: 1 };

    if (shot === 1) {
      const p = ease((t - K.b + .1) / 3.6);
      view = cam(960 - 190 * p, 540 - 70 * p, 1 + .5 * p + t * .004);
      K.days.forEach((at, i) => { if (t >= at) hud = { title: "PAYMENT", value: money(2 ** (i + 1)), day: i + 2, bump: 1 + .14 * Math.max(0, 1 - (t - at) / .25) }; });
      if (t >= K.thirty) hud = { title: "PAYMENT", value: "?", day: 30, bump: 1 + .18 * Math.max(0, 1 - (t - K.thirty) / .3) };
    } else if (shot === 2) {
      const u = t - K.c + .12;
      view = cam(1330, 455 - u * 3, 2.0 + u * .05);
      hud = { title: "PAYMENT", value: "?", day: 30, bump: 1 };
      oduya.lx = tw(t, K.c + .5, .25, 0, 4) - tw(t, K.c + 1.9, .2, 0, 7);
      oduya.lid = clamp(.55 + blink(t, [K.c + 1.5]) * .5 - tw(t, K.brow, .25, 0, .18));
      oduya.browR = tw(t, K.brow, .3, 0, -16, back);
      oduya.tilt = tw(t, K.brow, .6, 0, -4);
      if (t >= K.smirk) oduya.mouth = "smirk";
    } else {
      const hit = clamp(after / .12), punch = ease(after / .25);
      view = cam(960 + 140 * punch, 540 - 40 * punch, 1.02 + (t - K.d) * .008 + .22 * punch);
      let day = 1; K.count.forEach((at, i) => { if (t >= at) day = i + 1; });
      hud = { title: "PAYMENT", value: money(2 ** (day - 1)), day, bump: after > 0 ? 1.22 + .2 * Math.max(0, 1 - after / .35) : 1 };
      oduya.lid = clamp(.55 - .55 * hit);
      oduya.brow = tw(t, K.land, .22, 0, -14, back); oduya.browR = 0;
      oduya.pop = back(after / .3) * hit; oduya.mouth = after > 0 ? "o" : day > 20 ? "flat" : "smirk";
      oduya.lx = after > 0 ? 3 : 0;
      oduya.headY = after > 0 ? -14 * Math.sin(clamp(after / .35) * Math.PI) : 0;
      const h = after - .55;
      hop = h > 0 && h < 1.0 ? -Math.abs(Math.sin(h * Math.PI * 2)) * 34 * (1 - h * .5) : 0;
      pip.brow = after > .4 ? -10 : -5;
      if (after > 0 && after < .45) { view.x += Math.sin(after * 80) * 10 * (1 - after / .45); view = cam(view.x, view.y, view.z); }
    }
    return { cam: view, pip, oduya, hud, hop, breathe };
  };
})();
