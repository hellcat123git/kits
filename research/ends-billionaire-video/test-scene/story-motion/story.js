// Illustrated motion story: painted stills moved in 2.5D with a depth map, plus code-drawn coins, lettering and transitions.
// window.ASSETS (assets.js) holds data URIs; window.draw(t, timing) paints one frame.
(function () {
  const W = 1920, H = 1080, A = window.ASSETS;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const smooth = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
  const out = (u) => 1 - (1 - clamp(u)) ** 3;
  const back = (u) => { u = clamp(u); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2; };
  const hh = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const lerp = (a, b, u) => a + (b - a) * u;

  const main = document.getElementById("c"), ctx = main.getContext("2d");
  const glc = document.createElement("canvas"); glc.width = W; glc.height = H;
  const gl = glc.getContext("webgl", { preserveDrawingBuffer: true });
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 p; varying vec2 v; void main(){ v = p*.5+.5; v.y = 1.-v.y; gl_Position = vec4(p,0,1); }"));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `precision highp float; varying vec2 v; uniform sampler2D img, dep; uniform vec2 pan; uniform float zoom, push, blur;
    vec3 at(float z){ vec2 q = (v - .5) / z + .5; vec2 s = q;
      for (int i = 0; i < 8; i++) { float d = texture2D(dep, s).r - .45; s = q + pan * d - (q - .5) * push * d; }
      return texture2D(img, s).rgb; }
    void main(){ vec3 c = at(zoom); if (blur > 0.) { for (int i = 1; i < 8; i++) c += at(zoom + float(i) * blur); c /= 8.; } gl_FragColor = vec4(c, 1); }`));
  gl.linkProgram(pr); gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  gl.uniform1i(gl.getUniformLocation(pr, "img"), 0); gl.uniform1i(gl.getUniformLocation(pr, "dep"), 1);
  const u = (n) => gl.getUniformLocation(pr, n);

  const images = {}, textures = {};
  const tex = (img) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  window.ready = Promise.all(Object.entries(A).map(([k, src]) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { images[k] = i; ok(); }; i.onerror = no; i.src = src; })))
    .then(() => document.fonts.load("80px Hand")).then(() => { for (const k in images) if (images[k + "-d"]) textures[k] = [tex(images[k]), tex(images[k + "-d"])]; });

  function painting(name, o) { // depth-parallax camera move over one painting
    const [a, b] = textures[name];
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, b);
    gl.uniform2f(u("pan"), o.x || 0, o.y || 0); gl.uniform1f(u("zoom"), o.z); gl.uniform1f(u("push"), o.push || 0); gl.uniform1f(u("blur"), o.blur || 0);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); ctx.drawImage(glc, 0, 0);
  }
  function coin(x, y, r, spin, rot) {
    const w = Math.max(.12, Math.abs(Math.cos(spin)));
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(w, 1); ctx.lineWidth = r * .13; ctx.strokeStyle = "#2a160d";
    ctx.fillStyle = "#7c3f1c"; ctx.beginPath(); ctx.arc(r * .16, 0, r, 0, 7); ctx.fill(); ctx.stroke();
    const g = ctx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, "#ffd09a"); g.addColorStop(.45, "#cf7a38"); g.addColorStop(1, "#8a4520");
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke();
    ctx.lineWidth = r * .07; ctx.beginPath(); ctx.arc(0, 0, r * .72, 0, 7); ctx.stroke();
    ctx.fillStyle = "#6b3416"; ctx.font = `${r * 1.25}px Hand`; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("1", 0, r * .08); ctx.restore();
  }
  function rain(t, n, speed, size, spread = 1, seed = 1) { // tumbling coins, near ones bigger and blurred
    for (let i = 0; i < n; i++) {
      const near = hh(i, seed) ** 3, r = size * (.35 + near * 1.8), v = speed * (.6 + near);
      const y = ((hh(i, seed + 1) * (H + 400) + t * v) % (H + 400)) - 200, x = W / 2 + (hh(i, seed + 2) - .5) * W * spread + Math.sin(t * 2 + i) * 30;
      ctx.filter = near > .55 ? "blur(5px)" : "none"; coin(x, y, r, t * (3 + hh(i, seed + 3) * 5) + i, t * (hh(i, seed + 4) - .5) * 4 + i);
    }
    ctx.filter = "none";
  }
  function dust(t, n = 70) { for (let i = 0; i < n; i++) { const x = (hh(i, 31) * W + Math.sin(t * .5 + i) * 60 + t * 12) % W, y = (hh(i, 32) * H - t * (8 + hh(i, 33) * 20) + H * 9) % H;
    ctx.fillStyle = `rgba(255,236,190,${.15 + .35 * Math.abs(Math.sin(t + i))})`; ctx.beginPath(); ctx.arc(x, y, 1.5 + hh(i, 34) * 3, 0, 7); ctx.fill(); } }
  function letters(text, x, y, size, age, color = "#fff3d6", rot = -2) {
    if (age < 0) return;
    const k = back(age / .35);
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot * Math.PI / 180); ctx.scale(k, k); ctx.font = `${size}px Hand`; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
    ctx.lineWidth = size * .2; ctx.strokeStyle = "#2a160d"; ctx.strokeText(text, 0, 0); ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.restore();
  }
  function cutout(name, cx, bottom, h, rot = 0, sy = 1) { // a painted character, breathing, with a drop shadow
    const i = images[name], w = h * i.width / i.height;
    ctx.save(); ctx.translate(cx, bottom); ctx.rotate(rot); ctx.scale(2 - sy, sy); ctx.shadowColor = "rgba(35,15,8,.55)"; ctx.shadowBlur = 40; ctx.shadowOffsetX = -18;
    ctx.drawImage(i, -w / 2, -h, w, h); ctx.restore();
  }

  window.cues = (T) => { const l = T.lines.map((x) => x.start), e = T.lines.map((x) => x.end);
    return { l, e, s: [0, l[1] - .35, l[2] - .3, l[3] - .3, l[4] - .25, l[5] - .45], end: T.duration }; };

  const SHOTS = [
    (t, p, c) => { painting("cob", { z: lerp(1.32, 1.06, smooth(p * 1.3)), x: lerp(.05, -.03, p), y: .02, push: lerp(.02, .09, p) }); dust(t, 40);
      letters("1¢", 1500, 300, 190, t - c.l[0] - .45, "#f2a65a", 6); },
    (t, p, c) => { const d = t - c.l[1], two = c.l[1] + (c.e[1] - c.l[1]) * .56;
      painting("bgA", { z: lerp(1.12, 1.22, p), x: lerp(-.04, .04, p), push: .03, blur: .0015 });
      const br = 1 + Math.sin(t * 2.3) * .008;
      cutout("pip", lerp(-500, 520, out(d / .7)) + p * 60, 1250, 1180, lerp(-.08, .01, out(d / .9)), br);
      cutout("od", lerp(2500, 1440, out((d - .25) / .7)) - p * 60, 1190, 1120, lerp(.08, -.01, out((d - .25) / .9)) + (t > two ? -.02 * Math.sin((t - two) * 9) * Math.exp(-(t - two) * 3) : 0), 2 - br);
      dust(t, 40); letters("DOUBLE IT", 970, 120, 130, t - two, "#fff3d6", -4); letters("every day, for a month", 970, 975, 72, t - two - .5, "#ffd27a", -2); },
    (t, p, c) => { painting("counter", { z: lerp(1.3, 1.1, smooth(p)), x: lerp(-.06, .05, smooth(p)), y: .01, push: .04 });
      const day = Math.min(7, Math.floor(1 + clamp((t - c.l[2]) / 1.9) * 6.999));
      for (let i = 0; i < 7; i++) { const at = c.l[2] + i * .3, a = t - at; if (a < -.2) continue; const fall = clamp((a + .2) / .2), x = 360 + i * 200;
        for (let k = 0; k <= i; k++) coin(x, 900 - k * 34 - (1 - fall * fall) * 700, 62, 1.05, 1.5708);
        if (a > 0) letters(`${2 ** i}¢`, x, 990, 56, a, "#ffd27a", 0); }
      letters(`DAY ${day}`, 330, 150, 96, 1); letters(day >= 7 ? "$1.27" : `$${((2 ** day - 1) / 100).toFixed(2)}`, 1560, 180, 150, 1, "#f2a65a", 3); },
    (t, p, c) => { const hit = c.l[3] + (c.e[3] - c.l[3]) * .6, a = t - hit, shake = a > 0 ? Math.sin(a * 55) * 30 * Math.exp(-a * 5) : 0;
      ctx.save(); ctx.translate(shake, shake * .6);
      painting("flood", { z: lerp(1.1, 1.3, smooth(p)) + (a > 0 ? .08 * Math.exp(-a * 4) : 0), x: lerp(.05, -.05, p), push: .08 }); ctx.restore();
      rain(t, a > 0 ? 90 : 14, a > 0 ? 900 : 420, 34, 1.1, 5); dust(t);
      letters("DAY 20", 330, 150, 96, t - c.l[3]); letters("$5,242.88", 960, 540, 230, a, "#fff3d6", -5); letters("over a ton of pennies", 960, 730, 80, a - .25, "#ffd27a"); },
    (t, p, c) => { const hit = c.l[4] + (c.e[4] - c.l[4]) * .55, a = t - hit, rush = smooth(p);
      const shake = Math.sin(t * 47) * (4 + (a > 0 ? 22 * Math.exp(-a * 3) : 0));
      ctx.save(); ctx.translate(shake, Math.cos(t * 39) * 4);
      painting("street", { z: lerp(1.08, 1.45, rush), y: lerp(.03, -.02, p), push: lerp(0, .16, rush), blur: .002 + .004 * rush }); ctx.restore();
      rain(t, 110, 1300, 40, 1.3, 11);
      letters("DAY 30", 330, 150, 96, t - c.l[4]); letters("$5,368,709.12", 960, 520, 200, a, "#fff3d6", -4); letters("1,300+ tons in ONE day", 960, 710, 90, a - .3, "#ffd27a"); },
    (t, p, c) => { const d = t - c.s[5];
      painting("night", { z: lerp(1.35, 1.08, out(d / 2.6)), y: lerp(-.04, .03, out(d / 2.6)), x: .02 * p, push: .05 }); dust(t, 50);
      const a = t - c.e[5] + .55;
      cutout("od", 1500, lerp(2400, 1220, back((t - c.l[5] + .1) / .7)), 1000, -.03, 1 + Math.sin(t * 2.2) * .008);
      letters("YOUR BAKERY?", 700, 200, 130, a, "#fff3d6", -4); },
  ];

  function transition(t, c) { // a burst of huge coins sweeps across every cut
    for (let k = 1; k < 6; k++) { const d = t - c.s[k]; if (Math.abs(d) > .28) continue; const q = (d + .28) / .56;
      for (let i = 0; i < 46; i++) { const x = lerp(-700, 2600, q) + (hh(i, k) - .5) * 900 - (i % 3) * 120, y = hh(i, k + 9) * H * 1.2 - 100;
        coin(x, y, 110 + hh(i, k + 3) * 130, q * 7 + i, q * 3 + i); } }
  }

  window.draw = (t, T) => {
    const c = window.cues(T);
    let k = 0; while (k < 5 && t >= c.s[k + 1]) k++;
    const p = clamp((t - c.s[k]) / ((k < 5 ? c.s[k + 1] : c.end) - c.s[k]));
    ctx.clearRect(0, 0, W, H); SHOTS[k](t, p, c); transition(t, c);
    const v = ctx.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, H * 1.05); v.addColorStop(0, "rgba(30,12,6,0)"); v.addColorStop(1, "rgba(30,12,6,.55)"); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) { ctx.fillStyle = hh(i, Math.floor(t * 12)) > .5 ? "rgba(255,240,210,.07)" : "rgba(40,20,10,.09)"; ctx.fillRect(hh(i, 40 + Math.floor(t * 12)) * W, hh(i, 41 + Math.floor(t * 12)) * H, 3, 3); }
    const f = clamp((t - c.end + .4) / .4); if (f) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, W, H); }
  };
})();
