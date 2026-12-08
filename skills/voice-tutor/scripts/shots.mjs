// Screenshot the tutorial widget at given times, in light and dark mode.
//   node shots.mjs <page.html> <out-dir> [seconds...]   (default: one per scene)
// Needs playwright-core; NODE_PATH or a repo with it installed works.
import { createRequire } from "module";
import fs from "fs";
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require("playwright-core");
const [, , pagePath, outDir, ...times] = process.argv;
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const p = await browser.newPage({ viewport: { width: 1100, height: 900 } });
  await p.goto("file://" + pagePath);
  await p.waitForSelector("#pbt-root");
  const starts = times.length ? times.map(Number) : await p.evaluate(() => {
    const scenes = [...document.querySelectorAll(".pbt-scene")];
    return scenes.map((_, i) => i); // replaced below by cue starts
  });
  const cueStarts = await p.evaluate(() => window.__pbtCues ? window.__pbtCues.scenes.map((s) => s.start) : null);
  const list = times.length ? starts : (cueStarts || starts).map((t, i, all) => (all[i + 1] ? (t + all[i + 1]) / 2 : t + 5));
  for (const theme of ["light", "dark"]) {
    await p.evaluate((t) => document.documentElement.setAttribute("data-doc-theme", t), theme);
    for (const t of list) {
      await p.evaluate((t) => { const a = document.getElementById("pbt-audio"); a.currentTime = t; a.dispatchEvent(new Event("timeupdate")); }, t);
      await p.waitForTimeout(700);
      await (await p.$("#pbt-root")).screenshot({ path: `${outDir}/${theme}-${Math.round(t)}.png` });
    }
  }
  console.log(`${list.length * 2} screenshots in ${outDir}`);
} finally {
  await browser.close();
}
