const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1280, height: 1000 } })).newPage();
  const bad = []; p.on('requestfailed', r => bad.push(r.url().slice(0, 90)));
  const r = await p.goto('https://magichour.ai/products/lip-sync', { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(e => { console.log('ERR', e.message.slice(0, 120)); return null; });
  if (r) { console.log('status', r.status()); await p.waitForTimeout(5000); console.log('title:', await p.title());
    console.log((await p.evaluate(() => document.body.innerText)).replace(/\n+/g, ' | ').slice(0, 1500));
    console.log('inputs:', JSON.stringify(await p.evaluate(() => [...document.querySelectorAll('input[type=file]')].map(e => e.accept)))); }
  console.log('failed hosts:', [...new Set(bad.map(u => u.split('/')[2]))].slice(0, 8).join(','));
  await b.close();
})();
