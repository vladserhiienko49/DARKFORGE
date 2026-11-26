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
  let done = false; const seen = new Set();
  p.on('response', r => { const u = r.url(); if (/\.(mp4|webm)/.test(u) && !/samples|\/uploads\//.test(u) && !seen.has(u)) { seen.add(u); console.log('NEWVID', u.slice(0, 220)); } });
  for (let i = 0; i < 100; i++) {
    await p.waitForTimeout(8000);
    const st = await p.evaluate(() => ({ t: document.body.innerText.replace(/\n+/g, ' | ').slice(0, 1500) })).catch(() => ({ t: '' }));
    const prog = (st.t.match(/(\d+)%/) || [])[1]; const status = (st.t.match(/(Starting generation|Generating[^|]*|Processing[^|]*|Queue[^|]*|Waiting[^|]*)/i) || [])[1];
    console.log('tick', i, 'prog', prog, 'status', status);
    if (/fail|error|insufficient|credits|sign in to/i.test(st.t.replace(/Upgrade to HD & Longer Videos/g, '')) && i > 2) console.log('MSG', st.t.slice(0, 300));
    if (seen.size > 0 && (!prog || prog === '100')) { await p.waitForTimeout(4000); break; }
  }
  const urls = [...seen]; console.log('URLS', JSON.stringify(urls));
  for (const u of urls) { try { const r = await ctx.request.get(u); const body = await r.body(); fs.writeFileSync('result.mp4', body); console.log('saved', body.length); done = true; break; } catch (e) { console.log('dl err', e.message.slice(0, 100)); } }
  console.log('done', done);
  await p.screenshot({ path: 'state2.png' }); await b.close();
})();
