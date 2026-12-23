// Повний кліп з новими губами:  node lipsync/render.js   (з capital/)  -> final/CAPITAL_FULL_v4.mp4
// node lipsync/render.js stills 23.0,84.5  -> PNG у STILLS_DIR (OLD=1: зі старими губами, для порівняння)
// Оригінальні частини й їхні скрипти не змінюються. Кадри рендеряться 4 процесами.
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..');
const P2 = 2064, P3 = 3930, END = 5880;   // перші кадри PART 02 і PART 03
const CLOUDS = 'for (let i = 0; i < 7; i++) cloud(((rand(i + 1) * 1600 + t * 60) % 1600) - 260, 90 + rand(i + 5) * 760, .55);';
const list = s => s.trim().split(/\s+/);
const HEAD = 'anim/core.js anim/characters.js anim/kit.js anim/capital.js';
const scenes = fs.readdirSync(path.join(ROOT, 'scenes')).filter(f => f.endsWith('.js')).sort().map(f => 'scenes/' + f).join(' ');
const SHARED = 'anim/actors.js anim/fx.js anim/absurd.js anim/props.js';
const RIGS = 'scenes/s1_tv.js scenes/s8_chorus.js part02/rig.js part02/fx2.js';
const LIFE = 'part02/chaos.js part02/circus.js part02/catmarx.js part02/life.js';
const PARTS = [
  list(`${HEAD} anim/lyrics_data.js anim/vocal.js LIPS ${SHARED} ${scenes} anim/timeline.js`),
  list(`${HEAD} part02/lyrics_data.js anim/vocal.js part02/lyrics_env.js part02/lips.js LIPS ${SHARED} ${RIGS} part02/beats.js ${LIFE} part02/a.js part02/b.js part02/c.js part02/d.js part02v5/over.js part02v6/over.js part02/timeline.js`),
  list(`${HEAD} part03/lyrics_data.js anim/vocal.js part03/lyrics_env.js part03/lips.js LIPS ${SHARED} ${RIGS} part03/beats.js ${LIFE} part02/c.js part02/d.js part03/rig3.js part03/gags.js part03/orch.js part03/s1.js part03/s2.js part03/s4.js part03/s5.js part03/s7.js part03/s8.js part03/timeline.js`),
];
const partOf = n => (n < P2 ? 0 : n < P3 ? 1 : 2);
const must = (s, a, b) => { if (!s.includes(a)) throw new Error('не знайдено: ' + a); return s.replace(a, b); };
function read(f, old) {
  let s = fs.readFileSync(path.join(ROOT, f), 'utf8');
  if (f === 'part02/b.js') s = must(s, CLOUDS, CLOUDS + ' beardSky(t);');
  if (f.startsWith('part02/') && s.includes('const BLACK_AT = 130.70;')) s = s.replace('const BLACK_AT = 130.70;', 'const BLACK_AT = 999;');
  // голова й жести рухаються як раніше: міняється тільки рот
  if (!old && f === 'anim/vocal.js') s = must(s, 'const singAt = t => visAt(t)?.o || 0;', 'const singAt = t => (window.OLDVIS || visAt)(t)?.o || 0;');
  if (!old && f === 'anim/capital.js') s = must(s, 'if (sung) { o.nod = (o.nod || 0) + sung.o * 10; o.brow = (o.brow || 0) + sung.o * 8; }',
    'const hv = window.OLDVIS(t); if (hv) { o.nod = (o.nod || 0) + hv.o * 10; o.brow = (o.brow || 0) + hv.o * 8; }');
  if (!old && f === 'part03/rig3.js') s = must(s, '(visAt(t)?.o || 0) * 10', '(window.OLDVIS(t)?.o || 0) * 10');
  return s;
}

async function page(b, part, old) {
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  for (const s of PARTS[part]) {
    if (s !== 'LIPS') await p.addScriptTag({ content: read(s, old) });
    else if (!old) for (const l of ['lipsync/track.js', 'lipsync/lips.js']) await p.addScriptTag({ content: read(l) });
  }
  const fonts = ['cyrillic', 'latin'].map(n => fs.readFileSync(path.join(ROOT, `fonts/russo-one-${n}-400-normal.woff2`)).toString('base64'));
  await p.evaluate(async f => {
    const rng = ['U+0400-04FF', 'U+0000-00FF, U+2000-206F'];
    for (let i = 0; i < 2; i++) { const ff = new FontFace('Russo', `url(data:font/woff2;base64,${f[i]})`, { unicodeRange: rng[i] }); document.fonts.add(await ff.load()); }
    ctx = document.getElementById('c').getContext('2d'); initTextures();
  }, fonts);
  // де на екрані рот середнього обличчя (лише для перевірки)
  await p.evaluate(() => { const L = lips; lips = function (cx, cy, vis, sc = 1) { if (sc >= 1) { const m = ctx.getTransform(); window.MOUTH = [m.a * cx + m.c * cy + m.e, m.b * cx + m.d * cy + m.f, Math.hypot(m.a, m.b) * sc]; } return L(cx, cy, vis, sc); }; });
  p.mouthAt = () => p.evaluate(() => { const v = window.MOUTH; window.MOUTH = null; return v; });
  const grab = async (n, type) => {
    const u = await p.evaluate(([t, type]) => { renderFrame(t); return document.getElementById('c').toDataURL(type, .95); }, [n / 30, type]);
    if (errors.length) throw new Error(errors.join('\n'));
    return Buffer.from(u.split(',')[1], 'base64');
  };
  grab.mouthAt = p.mouthAt;
  return grab;
}
const X264 = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360',
  '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709'];

async function chunk(from, to, out) {
  const { chromium } = require('playwright'), b = await chromium.launch(), grab = await page(b, partOf(from));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-an', ...X264, out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = from; n < to; n++) { const buf = await grab(n, 'image/jpeg'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  await b.close(); console.log('готово кадри', from, to);
}

(async () => {
  const [cmd, ...args] = process.argv.slice(2);
  if (cmd === 'chunk') return chunk(+args[0], +args[1], args[2]);
  if (cmd === 'stills') {
    const { chromium } = require('playwright'), b = await chromium.launch(), pages = [], old = !!process.env.OLD;
    const mouths = {};
    for (const t of args[0].split(',')) {
      const n = Math.round(+t * 30), k = partOf(n); pages[k] ??= await page(b, k, old);
      fs.writeFileSync(path.join(process.env.STILLS_DIR, `${t}.png`), await pages[k](n, 'image/png'));
      mouths[t] = await pages[k].mouthAt();
    }
    fs.writeFileSync(path.join(process.env.STILLS_DIR, 'mouth.json'), JSON.stringify(mouths));
    return b.close();
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lip-'));
  const cuts = [0, 688, 1376, P2, 2686, 3308, P3, 4580, 5230, END], jobs = cuts.slice(1).map((z, i) => [cuts[i], z, path.join(tmp, `${i}.mp4`)]);
  const queue = [...jobs];
  await Promise.all([0, 1, 2, 3].map(async () => {
    for (let j; (j = queue.shift());) await new Promise((r, rej) => spawn(process.execPath, [__filename, 'chunk', ...j.map(String)], { stdio: 'inherit' }).on('close', c => c ? rej(new Error('шматок ' + j[0])) : r()));
  }));
  fs.writeFileSync(path.join(tmp, 'list.txt'), jobs.map(j => `file '${j[2]}'`).join('\n'));
  const OUT = path.join(ROOT, 'final/CAPITAL_FULL_v4.mp4'), bare = path.join(tmp, 'full.mp4');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-i', path.join(ROOT, 'audio/capital.mp3'), '-t', '196', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-video_track_timescale', '15360', '-movflags', '+faststart', bare]);
  execFileSync(process.execPath, [path.join(ROOT, 'part02v6/intro.js'), bare, OUT], { stdio: 'inherit' });   // та сама вставка на початку
  fs.rmSync(tmp, { recursive: true, force: true });
})().catch(e => { console.error(e.message); process.exit(1); });
