// Обкладинка PART 2 у стилі PART 1:  node tiktok/cover_part2.js   (з capital/)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), OUT = path.join(__dirname, 'PART_02');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const SCRIPTS = ['anim/core.js', 'anim/characters.js', 'anim/kit.js', 'anim/capital.js', 'part02/lyrics_data.js', 'anim/vocal.js', 'part02/lyrics_env.js', 'part02/lips.js', 'anim/actors.js', 'anim/fx.js', 'anim/absurd.js', 'anim/props.js', 'scenes/s1_tv.js', 'scenes/s8_chorus.js', 'part02/rig.js', 'part02/fx2.js', 'part02/beats.js', 'part02/chaos.js', 'part02/circus.js', 'part02/catmarx.js', 'part02/life.js', 'part02/a.js', 'part02/b.js', 'part02/c.js', 'part02/d.js', 'part02/timeline.js'];

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  for (const s of SCRIPTS) await p.addScriptTag({ content: read(s) });
  const fonts = ['cyrillic', 'latin'].map(n => fs.readFileSync(path.join(ROOT, `fonts/russo-one-${n}-400-normal.woff2`)).toString('base64'));
  await p.evaluate(async f => {
    const rng = ['U+0400-04FF', 'U+0000-00FF, U+2000-206F'];
    for (let i = 0; i < 2; i++) { const ff = new FontFace('Russo', `url(data:font/woff2;base64,${f[i]})`, { unicodeRange: rng[i] }); document.fonts.add(await ff.load()); }
    ctx = document.getElementById('c').getContext('2d'); initTextures();
  }, fonts);
  const url = await p.evaluate(() => {
    const t = 83.4;   // «Я ем города»: виделка, ніж і місто на тарілці
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
    ctx.save(); ctx.translate(0, 330); p4(t); ctx.restore();   // сцену опущено, щоб угорі стало місце під назву
    post(t); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    at(540, 300, 1, -.035, () => { rect(-330, -52, 660, 104, RED, 10, 20); text('КАПИТАЛ · ЧАСТИНА 2', 0, 4, 52, CREAM, INK, 9); });
    at(540, 455, 1, -.035, () => text('ВІН ЇСТЬ', 0, 0, 128, CREAM, INK, 34));
    at(540, 610, 1, -.035, () => text('МІСТА', 0, 0, 176, GOLD, INK, 38));
    return document.getElementById('c').toDataURL('image/jpeg', .95);
  });
  if (errors.length) throw new Error(errors.join('\n'));
  fs.writeFileSync(path.join(OUT, 'CAPITAL_PART2_cover.jpg'), Buffer.from(url.split(',')[1], 'base64'));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
