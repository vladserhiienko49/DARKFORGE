// Обкладинка PART 3 у стилі перших двох:  node tiktok/cover_part3.js   (з capital/)
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), OUT = path.join(__dirname, 'PART_03');

(async () => {
  // кадр із PART 3: голова тріснула, але хто всередині — ще не видно
  const frame = execFileSync('ffmpeg', ['-v', 'error', '-ss', '34.0', '-i', path.join(OUT, 'CAPITAL_PART_03_from_2m18s2.mp4'), '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], { maxBuffer: 1 << 25 });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  for (const s of ['anim/core.js', 'anim/kit.js']) await p.addScriptTag({ content: fs.readFileSync(path.join(ROOT, s), 'utf8') });
  const fonts = ['cyrillic', 'latin'].map(n => fs.readFileSync(path.join(ROOT, `fonts/russo-one-${n}-400-normal.woff2`)).toString('base64'));
  const url = await p.evaluate(async ([f, png]) => {
    const rng = ['U+0400-04FF', 'U+0000-00FF, U+2000-206F'];
    for (let i = 0; i < 2; i++) { const ff = new FontFace('Russo', `url(data:font/woff2;base64,${f[i]})`, { unicodeRange: rng[i] }); document.fonts.add(await ff.load()); }
    ctx = document.getElementById('c').getContext('2d');
    const img = new Image(); img.src = 'data:image/png;base64,' + png; await img.decode(); ctx.drawImage(img, 0, 0);
    at(540, 300, 1, -.035, () => { rect(-270, -52, 540, 104, RED, 10, 20); text('КАПИТАЛ · ФІНАЛ', 0, 4, 52, CREAM, INK, 9); });
    at(540, 455, 1, -.035, () => text('ХТО', 0, 0, 128, CREAM, INK, 34));
    at(540, 610, 1, -.035, () => text('ВСЕРЕДИНІ?', 0, 0, 132, GOLD, INK, 36));
    return document.getElementById('c').toDataURL('image/jpeg', .95);
  }, [fonts, frame.toString('base64')]);
  if (errors.length) throw new Error(errors.join('\n'));
  fs.writeFileSync(path.join(OUT, 'CAPITAL_PART3_cover.jpg'), Buffer.from(url.split(',')[1], 'base64'));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
