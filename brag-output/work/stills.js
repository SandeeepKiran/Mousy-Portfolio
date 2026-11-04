// Capture still images of the other designs for the "many looks" scenes.
// Usage: node stills.js <base-url-of-exported-branches> <output-assets-dir>
// The base URL serves the exported branches as /david/, /jonny/, /MousyGenshinPreview/.
const { chromium } = require('playwright');
const [base, out] = process.argv.slice(2);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });


  async function open(path) {
    await page.goto(`${base}/${path}/`, { waitUntil: 'load', timeout: 60000 });
    // Blur every link that shows an email address as text, so the video shows no contact details.
    // Icon-only mail links (no address on screen) stay sharp.
    await page.evaluate(() => document.querySelectorAll('a').forEach((a) => {
      if (a.textContent.includes('@')) a.style.filter = 'blur(9px)';
    }));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(1500);
  }

  await open('david');
  await page.screenshot({ path: `${out}/david-hero.jpg`, type: 'jpeg', quality: 90 });

  for (const theme of ['dark', 'light', 'mondstadt']) {
    await open('jonny');
    await page.evaluate(t => document.documentElement.setAttribute('data-theme', t), theme);
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${out}/jonny-${theme}.jpg`, type: 'jpeg', quality: 90 });
  }

  await page.emulateMedia({ colorScheme: 'dark' });
  await open('MousyGenshinPreview');
  await page.screenshot({ path: `${out}/genshin.jpg`, type: 'jpeg', quality: 90 });

  await browser.close();
})();
