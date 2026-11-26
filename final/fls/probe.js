const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1280, height: 900 } })).newPage();
  const r = await p.goto('https://freelipsync.com/', { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(e => { console.log('ERR', e.message.slice(0, 120)); return null; });
  if (r) { console.log('status', r.status()); await p.waitForTimeout(3000); console.log('title:', await p.title());
    console.log((await p.evaluate(() => document.body.innerText)).slice(0, 1800));
    console.log('controls:', await p.evaluate(() => [...document.querySelectorAll('input,button,a')].slice(0, 40).map(e => (e.tagName + ':' + (e.type || '') + ':' + (e.innerText || e.placeholder || e.href || '').slice(0, 40))).join(' | '))); }
  await b.close();
})();
