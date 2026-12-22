// PART 03 (копія part02/render.js зі своїм списком сцен)
// node part03/render.js <from_s> <to_s> <out.mp4>        відрізок з аудіо
// node render.js --stills <t1,t2,..> <out_prefix>  кадри PNG
// node render.js --board <out_prefix>              ескізи розкадрування
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const SCRIPTS = ['anim/core.js', 'anim/characters.js', 'anim/kit.js', 'anim/capital.js', 'part03/lyrics_data.js', 'anim/vocal.js', 'part03/lyrics_env.js', 'part03/lips.js', 'anim/actors.js', 'anim/fx.js', 'anim/absurd.js', 'anim/props.js', 'scenes/s1_tv.js', 'scenes/s8_chorus.js', 'part02/rig.js', 'part02/fx2.js', 'part03/beats.js', 'part02/chaos.js', 'part02/circus.js', 'part02/catmarx.js', 'part02/life.js', 'part02/c.js', 'part02/d.js', 'part03/rig3.js', 'part03/gags.js', 'part03/orch.js', 'part03/s1.js', 'part03/s2.js', 'part03/s4.js', 'part03/s5.js', 'part03/s7.js', 'part03/s8.js', 'part03/timeline.js'];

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
  if (errors.length) throw new Error(errors.join('\n'));
  const grab = (t, type) => p.evaluate(([t, type]) => { renderFrame(t); return document.getElementById('c').toDataURL(type, .95).split(',')[1]; }, [t, type]);
  const args = process.argv.slice(2);
  if (args[0] === '--board') {
    await p.addScriptTag({ content: read(args[2] || 'storyboard/panels.js') });
    const n = await p.evaluate(() => PANELS.length);
    for (let i = 0; i < n; i++) {
      const url = await p.evaluate(i => { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H); PANELS[i](); post(i); return document.getElementById('c').toDataURL('image/png'); }, i);
      fs.writeFileSync(`${args[1]}_${String(i + 1).padStart(2, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
    }
    if (errors.length) throw new Error(errors.join('\n'));
  } else if (args[0] === '--stills') {
    for (const t of args[1].split(',')) fs.writeFileSync(`${args[2]}_${t}.png`, Buffer.from(await grab(+t, 'image/png'), 'base64'));
  } else {
    const [from, to, out] = args, f0 = Math.round(from * 30), f1 = Math.round(to * 30);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-',
      ...(process.env.VIDEO_ONLY ? ['-an'] : ['-ss', String(f0 / 30), '-t', String((f1 - f0) / 30), '-i', path.join(ROOT, 'audio/capital.mp3'), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k']),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-level', '4.2', '-g', '60', '-video_track_timescale', '15360', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) {
      const buf = Buffer.from(await grab(f / 30, 'image/jpeg'), 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  }
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
