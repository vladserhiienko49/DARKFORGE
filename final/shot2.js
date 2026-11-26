const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 414, height: 900 }, deviceScaleFactor: 2.6 });
  const p = await ctx.newPage();
  await p.goto('file:///home/user/vladserhiienko49/embers-of-the-spire/docs/index.html', { waitUntil: 'load' }); await p.waitForTimeout(2000);
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 100)); } window.scrollTo(0, 0); });
  await p.waitForTimeout(1200);
  const bb = await p.evaluate(() => { const e = [...document.querySelectorAll('*')].find(n => n.children.length === 0 && n.textContent.includes('Godot 4.7')); const r = e.getBoundingClientRect(); return { y: r.top + window.scrollY, h: r.height }; });
  console.log(JSON.stringify(bb));
  await p.screenshot({ path: 'site_engine.png', fullPage: true, clip: { x: 0, y: Math.max(0, bb.y - 330), width: 414, height: 736 } });
  await b.close();
})();
