const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 1000 }, acceptDownloads: true }); const p = await ctx.newPage();
  const fails = new Set(); p.on('requestfailed', r => fails.add(r.url().split('/')[2]));
  const urls = new Set(); p.on('response', r => { const u = r.url(); if (/\.(mp4|webm)(\?|$)/.test(u)) urls.add(u); });
  await p.goto('https://magichour.ai/products/lip-sync', { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(5000);
  const fi = p.locator('input[type=file]'); console.log('inputs', await fi.count());
  await fi.nth(0).setInputFiles('/home/user/DARKFORGE/final/for_lipsync/wizard_night.mp4'); await p.waitForTimeout(8000);
  await fi.nth(1).setInputFiles('/home/user/DARKFORGE/final/for_lipsync/line_00.wav'); await p.waitForTimeout(6000);
  console.log((await p.evaluate(() => document.body.innerText)).replace(/\n+/g, ' | ').slice(0, 500));
  const btn = p.getByRole('button', { name: /Sync Lips/i }); console.log('btn enabled', await btn.isEnabled().catch(() => 'n/a'));
  await btn.click({ timeout: 10000 }).catch(e => console.log('click err', e.message.slice(0, 100))); await p.waitForTimeout(5000);
  await p.screenshot({ path: 'after_click.png' });
  for (let i = 0; i < 70; i++) {
    await p.waitForTimeout(8000);
    const t = (await p.evaluate(() => document.body.innerText).catch(() => '')).replace(/\n+/g, ' | ');
    const vids = await p.evaluate(() => [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src)).catch(() => []);
    console.log('tick', i, (t.match(/(\d+)%/) || [])[1], /sign|log in|credit|upgrade|limit/i.test(t) ? 'GATE:' + (t.match(/.{0,60}(sign up|log in|credits?|upgrade|limit).{0,60}/i) || [''])[0] : '', 'vids', vids.length);
    const cand = vids.filter(u => u && !/blob:|samples|demo|static\.magichour\.ai\/(videos|assets)/.test(u));
    if (cand.length || /Download/i.test(t) && i > 3) { console.log('CAND', JSON.stringify(cand).slice(0, 400)); console.log('URLS', JSON.stringify([...urls]).slice(0, 600)); break; }
  }
  console.log('fails', [...fails].join(',')); await p.screenshot({ path: 'final_state.png' }); console.log('done'); await b.close();
})();
