// Вставка на початку повного кліпу:  node part02v6/intro.js   (з capital/)  -> final/CAPITAL_FULL_v3.mp4
// Накладена на перші 1.5 с (пісня грає без паузи). Перекодовуються лише кадри 0..59, решта копіюється.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..');
const [SRC, OUT] = ['final/CAPITAL_FULL_v2.mp4', 'final/CAPITAL_FULL_v3.mp4'].map((d, i) => path.resolve(ROOT, process.argv[2 + i] || d));

(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'intro-')), at = f => path.join(tmp, f);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  const fonts = ['cyrillic', 'latin'].map(n => fs.readFileSync(path.join(ROOT, `fonts/russo-one-${n}-400-normal.woff2`)).toString('base64'));
  await p.evaluate(async f => {
    const rng = ['U+0400-04FF', 'U+0000-00FF, U+2000-206F'];
    for (let i = 0; i < 2; i++) { const ff = new FontFace('Russo', `url(data:font/woff2;base64,${f[i]})`, { unicodeRange: rng[i] }); document.fonts.add(await ff.load()); }
    const c = document.getElementById('c'), g = c.getContext('2d');
    const txt = (s, x, y, size, fill, lw) => { g.font = `${size}px Russo`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = '#1d120f'; g.lineWidth = lw; g.strokeText(s, x, y); g.fillStyle = fill; g.fillText(s, x, y); };
    const plate = (y, h, fill) => { g.fillStyle = fill; g.strokeStyle = '#1d120f'; g.lineWidth = 10; g.beginPath(); g.roundRect(-410, y, 820, h, 26); g.fill(); g.stroke(); };
    window.intro = t => {
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      const out = Math.max(0, Math.min(1, (t - 1.3) / .2)), k = 1 + .08 * Math.pow(1 - Math.min(1, t / .25), 3);
      g.globalAlpha = 1 - out; g.fillStyle = 'rgba(29,18,15,.72)'; g.fillRect(0, 0, 1080, 1920);
      g.translate(540, 800); g.rotate(-.035); g.scale(k, k);
      txt('КАПИТАЛ', 0, -190, 188, '#f0b23a', 40);
      const block = (top, color, name, from, rec1, rec2) => {
        plate(top, 286, color);
        txt(name, 0, top + 62, 82, '#f6ead0', 12); txt(from, 0, top + 134, 46, '#ffe08a', 8);
        txt(rec1, 0, top + 198, 40, '#f6ead0', 8); txt(rec2, 0, top + 244, 40, '#f6ead0', 8);
      };
      block(-50, '#c8362c', 'ПОВНА ВЕРСІЯ', 'від мене', 'Рекомендовано дивитися до кінця', 'в чистому режимі екрана');
      block(264, '#2f5f8a', 'ПОЛНАЯ ВЕРСИЯ', 'от меня', 'Рекомендуется смотреть до конца', 'в режиме чистого экрана');
      return c.toDataURL('image/png').split(',')[1];
    };
  }, fonts);
  for (let n = 0; n < 46; n++) fs.writeFileSync(at(`i${String(n).padStart(3, '0')}.png`), Buffer.from(await p.evaluate(t => intro(t), n / 30), 'base64'));
  await b.close();
  const run = a => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a]);
  run(['-i', SRC, '-framerate', '30', '-i', at('i%03d.png'), '-filter_complex', '[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[i];[0:v][i]overlay=0:0:eof_action=pass,format=yuv420p[v]',
    '-map', '[v]', '-frames:v', '60', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', at('head.mp4')]);
  run(['-ss', '2', '-i', SRC, '-an', '-c', 'copy', '-video_track_timescale', '15360', at('tail.mp4')]);
  fs.writeFileSync(at('list.txt'), `file 'head.mp4'\nfile 'tail.mp4'`);
  run(['-f', 'concat', '-safe', '0', '-i', at('list.txt'), '-i', SRC, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-video_track_timescale', '15360', '-movflags', '+faststart', OUT]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(OUT);
})().catch(e => { console.error(e.message); process.exit(1); });
