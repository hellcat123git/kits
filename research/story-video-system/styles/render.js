// node render.js <collage|flat|comic|theatre|pixel> <out dir> [t1,t2,...]   WORKERS=n
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => { const [style, out, stills] = process.argv.slice(2), N = +process.env.WORKERS || 3, fps = 24; fs.mkdirSync(out, { recursive: true });
  const times = stills ? stills.split(",").map(Number) : Array.from({ length: Math.round(9.79 * fps) }, (_, i) => i / fps);
  await Promise.all(Array.from({ length: Math.min(N, times.length) }, async (_, w) => { const b = await chromium.launch(), p = await b.newPage(); let bad = null; p.on("pageerror", (e) => (bad = e.stack));
    await p.goto("file://" + path.join(__dirname, "page.html") + "?style=" + style); await p.evaluate(() => window.ready).catch((e) => { throw new Error(bad || e); }); if (bad) throw new Error(bad);
    for (let i = w; i < times.length; i += N) { const u = await p.evaluate((t) => shot(t), times[i]); fs.writeFileSync(`${out}/f${String(i).padStart(5, "0")}.jpg`, Buffer.from(u.split(",")[1], "base64")); } await b.close(); }));
})().catch((e) => { console.error(String(e).slice(0, 900)); process.exit(1); });
