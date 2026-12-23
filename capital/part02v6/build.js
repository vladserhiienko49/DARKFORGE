// node part02v6/build.js  -> final/v6/CAPITAL_PART_02_v6.mp4   (з capital/)
// node part02v6/build.js stills 78.2,80.0  -> PNG у STILLS_DIR (час — за піснею)
// 60 с = пісня 78.2–138.2. Перемальовано вступ і «небо заслоняет»; решта — кадри v5 і PART 03.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..');
const V5 = path.join(ROOT, 'final/v5/CAPITAL_PART_02_v5.mp4'), P3 = path.join(ROOT, 'final/CAPITAL_PART_03.mp4');
const OUT = path.join(ROOT, 'final/v6/CAPITAL_PART_02_v6.mp4');
const FIRST = 2346, END = 4146, P2 = 2064, P3AT = 3930;       // кадри пісні (30 fps)
const INTRO = [2346, 2472], SKY = [2690, 2747];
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
  const inIntro = n => n >= INTRO[0] && n < INTRO[1];
  const grab = async (n, type) => {
    const u = await p.evaluate(([t, intro, type]) => { (intro ? renderIntro : renderFrame)(t); return document.getElementById('c').toDataURL(type, .95); }, [n / 30, inIntro(n), type]);
    if (errors.length) throw new Error(errors.join('\n'));
    return Buffer.from(u.split(',')[1], 'base64');
  };
  if (process.argv[2] === 'stills') {
    for (const t of process.argv[3].split(',')) fs.writeFileSync(path.join(process.env.STILLS_DIR, `${t}.png`), await grab(Math.round(+t * 30), 'image/png'));
    return b.close();
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'v6-')), N = 1080 * 1920 * 3 / 2;
  const toYuv = jpg => { const f = path.join(tmp, 'f.jpg'); fs.writeFileSync(f, jpg); return execFileSync('ffmpeg', ['-v', 'error', '-i', f, '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-f', 'rawvideo', '-'], { maxBuffer: 1 << 23 }); };
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const enc = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1080x1920', '-r', '30', '-i', '-',
    '-ss', String(FIRST / 30), '-t', String((END - FIRST) / 30), '-i', path.join(ROOT, 'audio/capital.mp3'), '-map', '0:v', '-map', '1:a',
    '-af', 'afade=t=in:d=0.015,afade=t=out:st=59.9:d=0.1', '-c:a', 'aac', '-b:a', '320k',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '20M', '-bufsize', '40M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const send = async buf => { if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once('drain', r)); };
  let n = FIRST;
  // кадри з готового файлу [from, to) за номерами кадрів самого файлу; перемальовані замінюються
  const feed = async (file, base, stop) => {
    const dec = spawn('ffmpeg', ['-v', 'error', '-i', file, '-vf', `select=between(n\\,${n - base}\\,${stop - 1 - base})`, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], { stdio: ['ignore', 'pipe', 'inherit'] });
    let buf = Buffer.alloc(0);
    for await (const chunk of dec.stdout) {
      buf = Buffer.concat([buf, chunk]);
      while (buf.length >= N) { await send(n >= SKY[0] && n < SKY[1] ? toYuv(await grab(n, 'image/jpeg')) : buf.subarray(0, N)); buf = buf.subarray(N); n++; }
    }
  };
  for (; n < INTRO[1]; n++) await send(toYuv(await grab(n, 'image/jpeg')));
  await feed(V5, P2, P3AT);
  await feed(P3, P3AT, END);
  enc.stdin.end(); await new Promise((r, j) => enc.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  await b.close(); fs.rmSync(tmp, { recursive: true, force: true });
  console.log('frames', n - FIRST, OUT);
})().catch(e => { console.error(e.message); process.exit(1); });
