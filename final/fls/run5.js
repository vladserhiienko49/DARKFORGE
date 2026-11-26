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
  let done = false;
  for (let i = 0; i < 80; i++) {
    await p.waitForTimeout(8000);
    const ready = await p.getByText(/Download w\/o watermark/i).first().isVisible().catch(() => false);
    console.log('tick', i, 'ready', ready);
    if (ready) {
      await p.waitForTimeout(3000);
      const vids = await p.evaluate(() => [...document.querySelectorAll('video')].map(v => ({ s: v.currentSrc || v.src, d: v.duration })));
      console.log('VIDS', JSON.stringify(vids));
      for (const v of vids.reverse()) {
        if (!v.s || /samples/.test(v.s)) continue;
        const data = await p.evaluate(async (u) => { try { const r = await fetch(u); const buf = new Uint8Array(await r.arrayBuffer()); let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return btoa(s); } catch (e) { return 'ERR ' + e.message; } }, v.s.split('#')[0]);
        if (data.startsWith('ERR')) { console.log(data.slice(0, 80)); continue; }
        fs.writeFileSync('cand_' + Math.abs(v.s.length) + '.mp4', Buffer.from(data, 'base64')); console.log('saved cand', v.s.slice(0, 60), data.length);
      }
      done = true; break;
    }
  }
  console.log('done', done);
  await p.screenshot({ path: 'state2.png' }); await b.close();
})();
