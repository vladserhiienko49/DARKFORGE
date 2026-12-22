// node shot.js in.svg out.png
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [src, dst] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent('<style>body{margin:0}</style>' + fs.readFileSync(src, 'utf8'));
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: dst });
  await b.close();
})();
