// Перевірка: однакові імена в модулях, помилки кадрів, пропорції персонажів. node part03/check.js [крок_кадрів]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const SCRIPTS = eval(fs.readFileSync(path.join(__dirname, 'render.js'), 'utf8').match(/const SCRIPTS = (\[.*?\]);/)[1]);
const seen = {};
for (const f of SCRIPTS) for (const m of fs.readFileSync(path.join(ROOT, f), 'utf8').matchAll(/^(?:function|const|let|var) ([A-Za-z_$][\w$]*)/gm)) (seen[m[1]] ||= []).push(f);
for (const [n, fsn] of Object.entries(seen)) if (fsn.length > 1 && fsn.some(f => f.startsWith('part03'))) console.log('ДУБЛЬ', n, fsn.join(' '));
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.setContent('<canvas id="c" width="1080" height="1920"></canvas>');
  for (const s of SCRIPTS) await p.addScriptTag({ content: fs.readFileSync(path.join(ROOT, s), 'utf8') });
  const res = await p.evaluate(step => {
    ctx = document.getElementById('c').getContext('2d'); initTextures();
    const worst = {}; let now = 0;
    for (const n of ['capital', 'head', 'centerFace', 'sideFace', 'miniCap', 'hand', 'worker', 'marx', 'courtier', 'musician', 'beast', 'porcPig', 'pear', 'martian']) {
      const f = window[n]; if (!f) { worst[n] = 'missing'; continue; }
      window[n] = function (...a) {
        const m = ctx.getTransform(), E = m.a * m.a + m.b * m.b, F = m.a * m.c + m.b * m.d, G = m.c * m.c + m.d * m.d;
        const d = Math.sqrt((E - G) ** 2 + 4 * F * F), l1 = (E + G + d) / 2, l2 = (E + G - d) / 2, r = l2 > 1e-9 ? Math.sqrt(l1 / l2) : 1;
        if (l1 > 1e-4 && (!worst[n] || r > worst[n].r)) worst[n] = { r: +r.toFixed(3), t: +now.toFixed(2) };
        return f.apply(this, a);
      };
    }
    const errs = [], times = [];
    for (let i = 3930; i < 5880; i += step) { now = i / 30; const a = performance.now(); try { renderFrame(now); } catch (e) { errs.push(now.toFixed(2) + ' ' + e.message); if (errs.length > 20) break; } ctx.getImageData(0, 0, 1, 1); times.push([performance.now() - a, now]); }
    times.sort((x, y) => y[0] - x[0]);
    return { worst, errs, slow: times.slice(0, 6).map(([ms, t]) => `${t.toFixed(2)}:${Math.round(ms)}ms`), mean: Math.round(times.reduce((s, x) => s + x[0], 0) / times.length) };
  }, +(process.argv[2] || 7));
  console.log(JSON.stringify(res), errors.slice(0, 5));
  await b.close();
})();
