// TikTok PART 1: node tiktok/build_part01.js   (з capital/)
// node tiktok/build_part01.js sound : без звуку, під офіційний уривок «Капитал» 1:00 з бібліотеки TikTok
// (пісня 19.15–79.52 с): гачок із телевізором, далі з першого слова синхронно з уривком.
// Бере кадри з final/CAPITAL_FULL_FINAL.mp4; лише кадри з плашкою «КАПИТАЛ» рендерить заново,
// з плашкою вище зони опису TikTok. Оригінали не змінюються.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..'), OUT = path.join(__dirname, 'PART_01');
const SRC = path.join(ROOT, 'final/CAPITAL_FULL_FINAL.mp4'), MP3 = path.join(ROOT, 'audio/capital.mp3');
const FPS = 30, LIB = process.argv[2] === 'sound';
const SEG = LIB ? [[132, 236], [679, 2386]] : [[136, 2064]];  // кадри пісні [від, до)
const FRAMES = SEG.flatMap(([a, z]) => Array.from({ length: z - a }, (_, i) => a + i));
const WINDOWS = [[12.5, 16.5], [52.7, 54.1], [57.2, 58.8], [60.3, 61.7], [64.8, 66.5]];
const stampY = t => (t < 54.5 && t > 50 ? 1270 : 1420); // перший вигук вище, щоб не закрити Маркса
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8')
  .replace('at(540, 1745,', 'at(540, window.BY || 1745,')
  .replace('1700, lerp(2.2, 1, k)', 'window.SY || 1700, lerp(2.2, 1, k)');
const SCRIPTS = ['anim/core.js', 'anim/characters.js', 'anim/kit.js', 'anim/capital.js', 'anim/lyrics_data.js', 'anim/vocal.js', 'anim/actors.js', 'anim/fx.js', 'anim/absurd.js', 'anim/props.js',
  ...fs.readdirSync(path.join(ROOT, 'scenes')).filter(f => f.endsWith('.js')).sort().map(f => 'scenes/' + f), 'anim/timeline.js'];

(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tt1-'));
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
  if (errors.length) throw new Error(errors.join('\n'));

  // 1) кадри, де плашка справді видима (порівняння з оригінальним положенням)
  const moved = new Map();
  for (const [a, z] of WINDOWS) for (let f = Math.round(a * FPS); f < Math.round(z * FPS); f++) {
    const url = await p.evaluate(([t, y]) => {
      const c = document.getElementById('c'), shot = () => { renderFrame(t); return c.toDataURL('image/jpeg', .95); };
      window.BY = window.SY = 0; const orig = shot(); window.BY = window.SY = y; const up = shot();
      return orig === up ? null : up.split(',')[1];
    }, [f / FPS, stampY(f / FPS)]);
    if (!url) continue;
    const jpg = path.join(tmp, `${f}.jpg`); fs.writeFileSync(jpg, Buffer.from(url, 'base64'));
    moved.set(f, execFileSync('ffmpeg', ['-v', 'error', '-i', jpg, '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-f', 'rawvideo', '-'], { maxBuffer: 1 << 23 }));
  }

  // 2) обкладинка
  const cover = await p.evaluate(() => {
    window.BY = window.SY = 0; renderFrame(9.6); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    at(540, 300, 1, -.035, () => { rect(-330, -52, 660, 104, RED, 10, 20); text('КАПИТАЛ · ЧАСТИНА 1', 0, 4, 52, CREAM, INK, 9); });
    at(540, 455, 1, -.035, () => text('ТЕЛЕК ЙОГО', 0, 0, 128, CREAM, INK, 34));
    at(540, 610, 1, -.035, () => text('ЗАБРАВ', 0, 0, 176, GOLD, INK, 38));
    const c = document.getElementById('c'); return [c.toDataURL('image/png'), c.toDataURL('image/jpeg', .95)];
  });
  fs.writeFileSync(path.join(OUT, 'CAPITAL_PART1_cover.png'), Buffer.from(cover[0].split(',')[1], 'base64'));
  fs.writeFileSync(path.join(OUT, 'CAPITAL_PART1_cover.jpg'), Buffer.from(cover[1].split(',')[1], 'base64'));
  await b.close();

  // 3) склейка: кадри з готового файлу + замінені кадри; звук з оригінального треку
  const N = 1080 * 1920 * 3 / 2, dur = FRAMES.length / FPS;
  const pick = SEG.map(([a, z]) => `between(n\\,${a}\\,${z - 1})`).join('+');
  const dec = spawn('ffmpeg', ['-v', 'error', '-i', SRC, '-vf', `select=${pick}`, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], { stdio: ['ignore', 'pipe', 'inherit'] });
  const sound = LIB ? ['-an'] : ['-ss', String(SEG[0][0] / FPS), '-t', String(dur), '-i', MP3, '-map', '0:v', '-map', '1:a',
    '-af', `afade=t=in:d=0.015,afade=t=out:st=${(dur - .08).toFixed(3)}:d=0.08`, '-c:a', 'aac', '-b:a', '320k'];
  const name = LIB ? 'CAPITAL_TikTok_PART1_nosound.mp4' : 'CAPITAL_TikTok_PART1.mp4';
  const enc = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1080x1920', '-r', '30', '-i', '-', ...sound,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '20M', '-bufsize', '40M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', path.join(OUT, name)], { stdio: ['pipe', 'inherit', 'inherit'] });
  let buf = Buffer.alloc(0), n = 0;
  for await (const chunk of dec.stdout) {
    buf = Buffer.concat([buf, chunk]);
    while (buf.length >= N) {
      if (!enc.stdin.write(moved.get(FRAMES[n]) || buf.subarray(0, N))) await new Promise(r => enc.stdin.once('drain', r));
      buf = buf.subarray(N); n++;
    }
  }
  enc.stdin.end(); await new Promise((r, j) => enc.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log('frames written', n, 'of', FRAMES.length, 'replaced', moved.size, [...moved.keys()].filter((k, i, a) => a[i - 1] !== k - 1 || a[i + 1] !== k + 1).join(','));
})().catch(e => { console.error(e.message); process.exit(1); });
