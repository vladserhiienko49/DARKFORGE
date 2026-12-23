// node part02v5/build.js            -> final/v5/CAPITAL_PART_02_v5.mp4   (з capital/)
// node part02v5/build.js stills 68.8,69.0  -> PNG у STILLS_DIR
// Перемальовуються лише два шматки (цілі GOP), решта v4 копіюється без перекодування.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..'), V4 = path.join(ROOT, 'final/v4/CAPITAL_PART_02_v4.mp4');
const OUT = path.join(ROOT, 'final/v5/CAPITAL_PART_02_v5.mp4');
const BASE = 2064, HEAD = 60, TAIL = 1754, END = 1866;   // кадри PART 02: перемалювати [0,HEAD) і [TAIL,END)
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8').replace('const BLACK_AT = 130.70;', 'const BLACK_AT = 999;');
const SCRIPTS = ['anim/core.js', 'anim/characters.js', 'anim/kit.js', 'anim/capital.js', 'part02/lyrics_data.js', 'anim/vocal.js', 'part02/lyrics_env.js', 'part02/lips.js', 'anim/actors.js', 'anim/fx.js', 'anim/absurd.js', 'anim/props.js', 'scenes/s1_tv.js', 'scenes/s8_chorus.js', 'part02/rig.js', 'part02/fx2.js', 'part02/beats.js', 'part02/chaos.js', 'part02/circus.js', 'part02/catmarx.js', 'part02/life.js', 'part02/a.js', 'part02/b.js', 'part02/c.js', 'part02/d.js', 'part02v5/over.js', 'part02/timeline.js'];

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
  const grab = async (t, type) => { const u = await p.evaluate(([t, type]) => { renderFrame(t); return document.getElementById('c').toDataURL(type, .95); }, [t, type]); if (errors.length) throw new Error(errors.join('\n')); return Buffer.from(u.split(',')[1], 'base64'); };
  if (process.argv[2] === 'stills') {
    for (const t of process.argv[3].split(',')) fs.writeFileSync(path.join(process.env.STILLS_DIR, `${t}.png`), await grab(+t, 'image/png'));
    return b.close();
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'v5-')), at = f => path.join(tmp, f);
  const encode = async (from, to, out) => {   // ті самі налаштування, що в part02/render.js
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-an',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let n = from; n < to; n++) { const buf = await grab((BASE + n) / 30, 'image/jpeg'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  };
  await encode(0, HEAD, at('0.mp4'));
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(HEAD / 30), '-i', V4, '-map', '0:v', '-frames:v', String(TAIL - HEAD), '-c', 'copy', '-video_track_timescale', '15360', at('1.mp4')]);
  await encode(TAIL, END, at('2.mp4'));
  await b.close();
  fs.writeFileSync(at('list.txt'), ['0', '1', '2'].map(n => `file '${n}.mp4'`).join('\n'));
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', at('list.txt'), '-i', V4, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-video_track_timescale', '15360', '-movflags', '+faststart', OUT]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(OUT);
})().catch(e => { console.error(e.message); process.exit(1); });
