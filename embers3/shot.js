const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 414, height: 900 }, deviceScaleFactor: 2.6 });
  const p = await ctx.newPage();
  await p.goto('file:///home/user/vladserhiienko49/embers-of-the-spire/docs/index.html', { waitUntil: 'load' });
  await p.waitForTimeout(2500);
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } window.scrollTo(0, 0); });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: 'stills/site_full.png', fullPage: true });
  console.log(await p.evaluate(() => document.body.scrollHeight));
  await b.close();
})();
