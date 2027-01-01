// node render.js <timing.json> <out dir> [t1,t2,...]: every frame, or only the listed moments. WORKERS=n
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const [tf, out, stills] = process.argv.slice(2), T = JSON.parse(fs.readFileSync(tf)), fps = T.fps || 24, N = +process.env.WORKERS || 3; fs.mkdirSync(out, { recursive: true });
  const times = stills ? stills.split(",").map(Number) : Array.from({ length: Math.round(T.duration * fps) }, (_, i) => i / fps);
  await Promise.all(Array.from({ length: Math.min(N, times.length) }, async (_, w) => {
    const b = await chromium.launch(), p = await b.newPage(); let bad = null; p.on("pageerror", (e) => (bad = e.message));
    await p.goto("file://" + path.join(__dirname, "film.html")); await p.evaluate(() => window.ready); await p.evaluate((T) => { window.TT = T; }, T);
    for (let i = w; i < times.length; i += N) { const u = await p.evaluate(([t, f]) => shot(t, window.TT, f), [times[i], Math.round(times[i] * fps)]); fs.writeFileSync(`${out}/f${String(i).padStart(5, "0")}.jpg`, Buffer.from(u.split(",")[1], "base64")); if (bad) throw new Error(bad); }
    await b.close();
  }));
})().catch((e) => { console.error(e); process.exit(1); });
