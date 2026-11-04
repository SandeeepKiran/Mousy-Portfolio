// Render the composition frame by frame with Playwright (headless Chromium).
// Usage:
//   node render.js <composition-url> <out-dir> all            -> every frame as f00000.jpg ...
//   node render.js <composition-url> <out-dir> 1.0,4.2,9.9    -> one PNG per listed time (checks)
// The composition must be served over http (it loads the david page in an iframe).
const { chromium } = require('playwright');
const [url, out, which] = process.argv.slice(2);
const FPS = 30, DURATION = 21.5;

(async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    await page.evaluate(() => window.ready());

    // Always step through every frame in order: the page's CSS transitions are
    // driven by the video clock and start at the frame where they first appear.
    const total = Math.round(DURATION * FPS);
    const times = Array.from({ length: total }, (_, i) => i / FPS);
    const wanted = which === 'all' ? null : new Set(which.split(',').map((s) => Math.round(Number(s) * FPS)));
    const last = wanted ? Math.max(...wanted) : total - 1;

    for (let i = 0; i <= last; i++) {
      const t = times[i];
      const cursor = await page.evaluate((t) => window.seek(t), t);
      // Move the real mouse so CSS hover states inside the page react to the drawn cursor.
      if (cursor) await page.mouse.move(cursor.x, cursor.y);
      else await page.mouse.move(1915, 1075);
      if (cursor) await page.evaluate((t) => window.seek(t), t); // pick up the hover transition
      if (wanted && !wanted.has(i)) continue;
      const name = which === 'all'
        ? `${out}/f${String(i).padStart(5, '0')}.jpg`
        : `${out}/check-${t.toFixed(2)}.png`;
      await page.screenshot(which === 'all' ? { path: name, type: 'jpeg', quality: 95 } : { path: name });
      if (which === 'all' && i % 60 === 0) console.log(`frame ${i}/${times.length}`);
    }
  } finally {
    await browser.close();
  }
})();
