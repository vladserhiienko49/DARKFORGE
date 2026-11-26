const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 1000 }, acceptDownloads: true }); const p = await ctx.newPage();
  p.on('response', r => { const u = r.url(); if (/\.(mp4|webm)(\?|$)/.test(u) && !/sample|avatar|demo/i.test(u)) console.log('VIDEO_URL', u.slice(0, 200)); });
  await p.goto('https://freelipsync.com/', { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(3000);
  const inputs = await p.evaluate(() => [...document.querySelectorAll('input[type=file]')].map(e => e.accept));
  console.log('file inputs:', JSON.stringify(inputs));
  const fi = p.locator('input[type=file]');
  await fi.nth(0).setInputFiles('/home/user/DARKFORGE/final/for_lipsync/wizard_night.mp4'); await p.waitForTimeout(6000);
  await p.getByText('Upload Audio').first().click().catch(() => {}); await p.waitForTimeout(1000);
  const n = await fi.count(); console.log('n inputs', n);
  for (let i = 0; i < n; i++) { const acc = await fi.nth(i).getAttribute('accept'); if (acc && /mp3|wav|audio/i.test(acc)) { await fi.nth(i).setInputFiles('/home/user/DARKFORGE/final/for_lipsync/line_00.wav'); console.log('audio set on', i); break; } }
  await p.waitForTimeout(5000);
  await p.screenshot({ path: 'state1.png' });
  console.log((await p.evaluate(() => document.body.innerText)).slice(0, 900));
  const gen = p.getByRole('button', { name: /Generate Free/i }); console.log('gen enabled:', await gen.isEnabled().catch(() => 'n/a'));
  await gen.click({ timeout: 8000 }).catch(e => console.log('click err', e.message.slice(0, 100)));
  for (let i = 0; i < 40; i++) { await p.waitForTimeout(6000); const txt = await p.evaluate(() => document.body.innerText.slice(0, 600)); if (/login|sign up|upgrade|credit|limit|error|fail/i.test(txt) && i > 1) { console.log('TXT', txt.replace(/\n+/g, ' | ').slice(0, 500)); } const v = await p.evaluate(() => [...document.querySelectorAll('video')].map(v => v.src).filter(s => s && !/sample|avatar|demo/i.test(s))); if (v.length) { console.log('RESULT_VIDEOS', JSON.stringify(v)); break; } }
  await p.screenshot({ path: 'state2.png' }); await b.close();
})();
