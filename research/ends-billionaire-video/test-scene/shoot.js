// usage: node shoot.js <page.html> <out.png> [width height]
const { chromium } = require("playwright");
(async () => {
  const [page_, out, w = 1920, h = 1400] = process.argv.slice(2);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on("pageerror", (e) => { console.error(e.message); process.exitCode = 1; });
  await p.goto("file://" + require("path").resolve(page_));
  await p.screenshot({ path: out }); await b.close();
})();
