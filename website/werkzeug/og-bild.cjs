// Erzeugt website/og-bild.png (1200 x 630 Pixel) aus website/werkzeug/og-bild.html.
// Aufruf aus dem Projektordner: node website/werkzeug/og-bild.cjs
// Braucht Playwright mit Chromium (einmalig: npm install playwright && npx playwright install chromium).
// Nach jeder Änderung an Name, Farben oder Titel neu erzeugen.
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const WEBSITE = path.resolve(__dirname, '..');
const TYPEN = { '.html': 'text/html', '.css': 'text/css', '.woff2': 'font/woff2' };

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  // Dateien direkt aus website/ liefern: über file:// würde Chromium die Schrift nicht laden.
  await page.route('http://vorlage.lokal/**', (route) => {
    const datei = path.join(WEBSITE, decodeURIComponent(new URL(route.request().url()).pathname));
    if (!datei.startsWith(WEBSITE + path.sep) || !fs.existsSync(datei)) return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ contentType: TYPEN[path.extname(datei)] ?? 'application/octet-stream', body: fs.readFileSync(datei) });
  });
  await page.goto('http://vorlage.lokal/werkzeug/og-bild.html');
  await page.evaluate(() => document.fonts.ready);
  const fehlend = await page.evaluate(() => [...document.fonts].filter((f) => f.status !== 'loaded').length);
  if (fehlend) throw new Error('Schrift nicht geladen, Bild wäre in einer Ersatzschrift');
  const ziel = path.join(WEBSITE, 'og-bild.png');
  await page.screenshot({ path: ziel });
  await browser.close();
  console.log(`${path.relative(process.cwd(), ziel)}: ${fs.statSync(ziel).size} Bytes`);
})().catch((fehler) => { console.error(fehler.message); process.exit(1); });
