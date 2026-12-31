// node cues.js <timing.json>: print the film's cuts, locations, numbers and sound effects for the mixer.
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }), p = await b.newPage();
  await p.goto("file://" + path.join(__dirname, "film.html")); await p.evaluate(() => window.ready);
  process.stdout.write(JSON.stringify(await p.evaluate((T) => cues(T), JSON.parse(fs.readFileSync(process.argv[2])))));
  await b.close();
})();
