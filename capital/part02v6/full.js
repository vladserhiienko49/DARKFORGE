// Повний кліп:  node part02v6/full.js   (з capital/)  -> final/CAPITAL_FULL_v2.mp4
// PART 01 + PART 02 (v5 з «небо заслоняет» із v6) + PART 03. Один суцільний звук з оригінального треку.
// Перемальовується лише шматок PART 02 [571,683) (цілі GOP), решта кадрів копіюється без перекодування.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..'), F = f => path.join(ROOT, 'final', f);
const V5 = F('v5/CAPITAL_PART_02_v5.mp4'), OUT = F('CAPITAL_FULL_v2.mp4');
const BASE = 2064, A = 571, Z = 683, END = 1866;
const CLOUDS = 'for (let i = 0; i < 7; i++) cloud(((rand(i + 1) * 1600 + t * 60) % 1600) - 260, 90 + rand(i + 5) * 760, .55);';
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8').replace('const BLACK_AT = 130.70;', 'const BLACK_AT = 999;').replace(CLOUDS, CLOUDS + ' beardSky(t);');
const SCRIPTS = ['anim/core.js', 'anim/characters.js', 'anim/kit.js', 'anim/capital.js', 'part02/lyrics_data.js', 'anim/vocal.js', 'part02/lyrics_env.js', 'part02/lips.js', 'anim/actors.js', 'anim/fx.js', 'anim/absurd.js', 'anim/props.js', 'scenes/s1_tv.js', 'scenes/s8_chorus.js', 'part02/rig.js', 'part02/fx2.js', 'part02/beats.js', 'part02/chaos.js', 'part02/circus.js', 'part02/catmarx.js', 'part02/life.js', 'part02/a.js', 'part02/b.js', 'part02/c.js', 'part02/d.js', 'part02v5/over.js', 'part02v6/over.js', 'part02/timeline.js'];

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
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'full-')), at = f => path.join(tmp, f);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-an',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', at('mid.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = A; n < Z; n++) {
    const u = await p.evaluate(t => { renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, (BASE + n) / 30);
    if (errors.length) throw new Error(errors.join('\n'));
    if (!ff.stdin.write(Buffer.from(u.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  await b.close();
  const run = args => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args]);
  const copy = ['-map', '0:v', '-c', 'copy', '-video_track_timescale', '15360'];
  run(['-i', V5, ...copy, '-frames:v', String(A), at('a.mp4')]);
  run(['-ss', String(Z / 30), '-i', V5, ...copy, '-frames:v', String(END - Z), at('z.mp4')]);
  // без звукових доріжок частин: їхній AAC-priming зсував би відео на 23 мс
  run(['-i', F('CAPITAL_PART_01.mp4'), ...copy, at('p1.mp4')]);
  run(['-i', F('CAPITAL_PART_03.mp4'), ...copy, at('p3.mp4')]);
  const list = [at('p1.mp4'), at('a.mp4'), at('mid.mp4'), at('z.mp4'), at('p3.mp4')];
  fs.writeFileSync(at('list.txt'), list.map(f => `file '${f}'`).join('\n'));
  run(['-f', 'concat', '-safe', '0', '-i', at('list.txt'), '-i', path.join(ROOT, 'audio/capital.mp3'), '-t', '196', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-video_track_timescale', '15360', '-movflags', '+faststart', OUT]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(OUT);
})().catch(e => { console.error(e.message); process.exit(1); });
