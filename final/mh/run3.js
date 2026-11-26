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
  let ok = false;
  for (let i = 0; i < 80; i++) {
    await p.waitForTimeout(8000);
    const t = (await p.evaluate(() => document.body.innerText).catch(() => '')).replace(/\n+/g, ' | ');
    const snip = (t.match(/Your vi.{0,120}/) || [''])[0]; const vids = await p.evaluate(() => [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src)).catch(() => []);
    console.log('tick', i, snip.slice(0, 110), '| vids', JSON.stringify(vids.filter(u => u && !/demo|samples/.test(u)).map(u => u.slice(0, 90))));
    const dl = await p.getByRole('button', { name: /download/i }).first().isVisible().catch(() => false);
    if (dl) { fs.writeFileSync('urls.json', JSON.stringify(vids)); await p.waitForTimeout(500); console.log('DOWNLOAD BUTTON'); await p.screenshot({ path: 'ready.png' });
      const [d] = await Promise.all([p.waitForEvent('download', { timeout: 60000 }).catch(() => null), p.getByRole('button', { name: /download/i }).first().click().catch(() => {})]);
      if (d) { await d.saveAs('result.mp4'); console.log('saved', fs.statSync('result.mp4').size); ok = true; }
      else console.log('no download event; URLS', JSON.stringify([...urls]).slice(0, 500)); break; }
  }
  console.log('fails', [...fails].join(',')); await p.screenshot({ path: 'final_state.png' }); console.log('done'); await b.close();
})();
