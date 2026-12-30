// usage: node render.js <timing.json> <frames-dir> [t1,t2,... for stills]
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const [tf, out, stills] = process.argv.slice(2), T = JSON.parse(fs.readFileSync(tf)), FPS = 30, N = 4;
  fs.mkdirSync(out, { recursive: true });
  const times = stills ? stills.split(",").map(Number) : Array.from({ length: Math.round(T.duration * FPS) }, (_, i) => i / FPS);
  await Promise.all(Array.from({ length: N }, async (_, w) => {
    const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    p.on("pageerror", (e) => { console.error(e.message); process.exit(1); });
    await p.goto("file://" + path.resolve(__dirname, process.env.PAGE || "anim.html"));
    await p.evaluate(() => window.ready || document.fonts.load("40px Hand").catch(() => {}));
    for (let i = w; i < times.length; i += N) {
      await p.evaluate(([t, T]) => draw(t, T), [times[i], T]);
      await p.screenshot({ path: `${out}/f${String(i).padStart(5, "0")}.jpg`, quality: 94, type: "jpeg" });
    }
    if (w === 0) fs.writeFileSync(`${out}/cues.json`, JSON.stringify(await p.evaluate((T) => cues(T), T)));
    await b.close();
  }));
})();
