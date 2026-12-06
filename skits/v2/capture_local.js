// Capture a guide page for a sketch's screen card from a local run of the site (anglermind.com itself is not
// reachable from the cloud sandbox; the local dev server renders the same page from the same repo).
//   node capture_local.js <url> <out.png> "<text to find>" [more text ...]
// Writes the screenshot and <out>.json with the page URL and the pixel box of each text found.
const { chromium } = require('playwright');
const fs = require('fs');
const [url, out, ...needles] = process.argv.slice(2);
const BOX = (needle) => {
  const w = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const i = n.data.indexOf(needle);
    if (i < 0) continue;
    const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + needle.length);
    const b = r.getBoundingClientRect();
    return [b.x, b.y, b.width, b.height];
  }
  return null;
};
(async () => {
  const br = await chromium.launch();
  const ctx = await br.newContext({ viewport: { width: 390, height: 760 }, deviceScaleFactor: 3, locale: 'en-US', colorScheme: 'light' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.waitForTimeout(2000);
  await page.evaluate((t) => {
    const e = [...document.querySelectorAll('main *')].find((x) => x.children.length === 0 && x.textContent.includes(t));
    if (e) e.scrollIntoView({ block: 'center' });
  }, needles[0]);
  await page.waitForTimeout(800);
  const boxes = {};
  for (const n of needles) boxes[n] = await page.evaluate(BOX, n);
  await page.screenshot({ path: out });
  fs.writeFileSync(out.replace(/\.png$/, '.json'), JSON.stringify({ url, dsf: 3, boxes, title: await page.title() }, null, 1));
  console.log(JSON.stringify(boxes), await page.title());
  await br.close();
})();
