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
  for (let i = 0; i < 90; i++) {
    await p.waitForTimeout(8000);
    const st = await p.evaluate(() => ({ t: document.body.innerText.replace(/\n+/g, ' | ').slice(0, 1500), v: [...document.querySelectorAll('video')].map(v => v.src) }));
    const prog = (st.t.match(/(\d+)%/) || [])[1]; console.log('tick', i, 'prog', prog, 'videos', st.v.length, /Starting generation|Generating|Processing/i.test(st.t));
    if (/fail|error|insufficient|upgrade to|sign in to/i.test(st.t) && i > 2 && !/Upgrade to HD & Longer/.test(st.t)) console.log('MSG', st.t.slice(0, 400));
    if (st.v.length >= 2 && !/Starting generation|Generating|Processing/i.test(st.t)) {
      const last = st.v[st.v.length - 1].split('#')[0]; console.log('RESULT', last.slice(0, 120));
      const data = await p.evaluate(async (u) => { const r = await fetch(u); const buf = new Uint8Array(await r.arrayBuffer()); let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return btoa(s); }, last);
      fs.writeFileSync('result.mp4', Buffer.from(data, 'base64')); console.log('saved result.mp4', fs.statSync('result.mp4').size); done = true; break;
    }
  }
  console.log('done', done);
  await p.screenshot({ path: 'state2.png' }); await b.close();
})();
