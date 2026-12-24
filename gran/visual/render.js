// Рендер тестової сцени.
//   node render.js --stills 1,6,11 <префікс>        кадри PNG
//   node render.js <from_s> <to_s> <out.mp4>        відрізок без звуку
//   node render.js --sheet <out.png>                аркуш персонажа (перевірка стабільності)
//   node render.js --bunker <out.png>               загальний вид інтер'єру
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const SCRIPTS = ['anim/lib.js', 'anim/lazar.js', 'anim/bunker.js', 'anim/scene.js', 'anim/sheet.js'];

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  for (const s of SCRIPTS) if (fs.existsSync(path.join(__dirname, s))) await p.addScriptTag({ content: read(s) });
  const fonts = ['cyrillic', 'latin'].map(n => fs.readFileSync(path.join(__dirname, `fonts/russo-one-${n}-400-normal.woff2`)).toString('base64'));
  const mouth = fs.existsSync(path.join(__dirname, 'audio/mouth.json')) ? JSON.parse(read('audio/mouth.json')) : [];
  await p.evaluate(async ([f, mouth]) => {
    const rng = ['U+0400-04FF, U+2116, U+2212', 'U+0000-00FF, U+2000-206F'];
    for (let i = 0; i < 2; i++) { const ff = new FontFace('Russo', `url(data:font/woff2;base64,${f[i]})`, { unicodeRange: rng[i] }); document.fonts.add(await ff.load()); }
    initScene(mouth);
  }, [fonts, mouth]);
  if (errors.length) throw new Error(errors.join('\n'));
  const grab = (t, type) => p.evaluate(([t, type]) => { const c = document.getElementById('c'); renderFrame(c.getContext('2d'), t); return c.toDataURL(type, .95).split(',')[1]; }, [t, type]);
  const args = process.argv.slice(2);
  if (args[0] === '--stills') {
    for (const t of args[1].split(',')) fs.writeFileSync(`${args[2]}_${t}.png`, Buffer.from(await grab(+t, 'image/png'), 'base64'));
  } else if (args[0] === '--sheet' || args[0] === '--bunker') {
    const url = await p.evaluate(a => a === '--sheet' ? drawSheet() : drawBunker(), args[0]);
    fs.writeFileSync(args[1], Buffer.from(url.split(',')[1], 'base64'));
  } else {
    const [from, to, out] = args, f0 = Math.round(from * 30), f1 = Math.round(to * 30);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-g', '60', '-video_track_timescale', '15360',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) {
      const buf = Buffer.from(await grab(f / 30, 'image/jpeg'), 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  }
  if (errors.length) throw new Error(errors.join('\n'));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
