// SVG -> PNG (tam boyut) ve önizleme sayfası. Kullanım: node render.js
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch(); const d = process.cwd();
  const shot = async (svg, w, h, png, transparent) => {
    const p = await b.newPage({viewport: {width: w, height: h}, deviceScaleFactor: 1});
    await p.goto(`file://${d}/${svg}`); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({path: png, omitBackground: !!transparent}); await p.close();
  };
  for (const v of ['B1', 'B2', 'B3']) await shot(`profil-${v}.svg`, 800, 800, `profil-${v}.png`);
  await shot('banner.svg', 2560, 1440, 'banner.png');
  await shot('filigran.svg', 150, 150, 'filigran.png', true);
  const p = await b.newPage({viewport: {width: 1700, height: 900}, deviceScaleFactor: 2});
  await p.goto(`file://${d}/onizleme.html`); await p.screenshot({path: 'onizleme.png', fullPage: true});
  await b.close();
})();
