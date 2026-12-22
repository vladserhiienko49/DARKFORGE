// Спільне: кольори, музична сітка, easing, малювання, пост-ефекти
const W = 1080, H = 1920, FPS = 30;
const INK = '#1c1210', CREAM = '#f3e4c4', RED = '#c8362c', DRED = '#8e1f1d', YEL = '#f0b23a',
  SKIN = '#eab087', SHADE = '#c9825f', NAVY = '#2b2233', NAVY2 = '#453658', HAIR = '#4a3a38', TEAL = '#2f7f7a', BLUE = '#3d5f8f';

// 126 BPM; DROP = перший удар біту (виміряно по аудіо)
const BEAT = 0.47618, BAR = BEAT * 4, DROP = 7.862;
const barT = n => DROP + n * BAR;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = k => k * k * (3 - 2 * k);
const eout = k => 1 - Math.pow(1 - k, 3);
const ein = k => k * k * k;
const back = k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
const beatPhase = t => (((t - DROP) / BEAT) % 1 + 1) % 1;
const beatNo = t => Math.floor((t - DROP) / BEAT);
const pulse = (t, d = 6) => Math.exp(-beatPhase(t) * d);                      // удар на кожну долю
const barPulse = (t, d = 3) => Math.exp(-((((t - DROP) % BAR) + BAR) % BAR) / BEAT * d);
const hit = (t, t0, d = 9) => t < t0 ? 0 : Math.exp(-(t - t0) * d);           // разовий акцент
const rand = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

let ctx;
function fs(fill, sw = 7) {
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (sw) { ctx.strokeStyle = INK; ctx.lineWidth = sw; ctx.lineJoin = ctx.lineCap = 'round'; ctx.stroke(); }
}
function path(d, fill, sw = 7) {
  const p = new Path2D(d);
  if (fill) { ctx.fillStyle = fill; ctx.fill(p); }
  if (sw) { ctx.strokeStyle = INK; ctx.lineWidth = sw; ctx.lineJoin = ctx.lineCap = 'round'; ctx.stroke(p); }
}
function line(d, sw = 6, col = INK, dash) {
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = sw; ctx.lineCap = ctx.lineJoin = 'round';
  if (dash) ctx.setLineDash(dash); ctx.stroke(new Path2D(d)); ctx.restore();
}
// м'яка пляма світла/тіні (об'єм): rgb = 'r,g,b'
function soft(x, y, rx, ry, rgb, a, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(.55, `rgba(${rgb},${a * .62})`); g.addColorStop(1, `rgba(${rgb},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 1, 0, 7); ctx.fill(); ctx.restore();
}
const LIGHT = '255,224,188', DARK = '112,44,26';
function ell(cx, cy, rx, ry, fill, sw = 7, rot = 0) { ctx.beginPath(); ctx.ellipse(cx, cy, Math.max(0, rx), Math.max(0, ry), rot, 0, 7); fs(fill, sw); }
function rect(x, y, w, h, fill, sw = 6, r = 0) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); fs(fill, sw); }
function at(x, y, s, rot, fn, sy) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.scale(s, sy === undefined ? s : sy); fn(); ctx.restore(); }
function text(str, x, y, size, col = INK, stroke, sw = 12) {
  ctx.font = `${size}px Russo`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (stroke) { ctx.lineWidth = sw; ctx.strokeStyle = stroke; ctx.lineJoin = 'round'; ctx.strokeText(str, x, y); }
  ctx.fillStyle = col; ctx.fillText(str, x, y);
}
// рука-"шланг": контур + заливка
function hose(x0, y0, cx, cy, x1, y1, w, col) {
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(cx, cy, x1, y1); ctx.lineCap = 'round';
  ctx.strokeStyle = INK; ctx.lineWidth = w + 16; ctx.stroke(); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke();
}
function plaque(str, x, y, t, t0, col = CREAM, size = 110, rot = -0.05) {
  if (t < t0) return;
  const k = back(seg(t, t0, t0 + 0.22));
  at(x, y, k * (1 + 0.04 * pulse(t)), rot + 0.02 * Math.sin(t * 6), () => {
    ctx.font = `${size}px Russo`; const w = ctx.measureText(str).width + 90, h = size * 1.45;
    rect(-w / 2 + 12, -h / 2 + 14, w, h, INK, 0, 14); rect(-w / 2, -h / 2, w, h, col, 9, 14);
    text(str, 0, size * 0.06, size, col === CREAM || col === YEL ? INK : CREAM);
  });
}
function rays(cx, cy, c0, c1, rot, n = 18) {
  ctx.fillStyle = c0; ctx.fillRect(-200, -200, W + 400, H + 400); ctx.fillStyle = c1;
  for (let i = 0; i < n; i++) {
    const a = rot + i * 2 * Math.PI / n;
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, 2600, a, a + Math.PI / n); ctx.fill();
  }
}
function coin(x, y, r, rot, spin = 0) {
  const sx = Math.max(0.12, Math.abs(Math.cos(spin)));
  at(x, y, 1, rot, () => {
    ctx.scale(sx, 1); ell(0, 0, r, r, YEL, 5); ell(0, 0, r * .7, r * .7, null, 3); text('$', 0, r * .07, r * 1.05);
  });
}

let grain = [], dots;
function initTextures() {
  for (let k = 0; k < 3; k++) {
    const c = new OffscreenCanvas(540, 960), g = c.getContext('2d'), im = g.createImageData(540, 960);
    for (let i = 0; i < im.data.length; i += 4) {
      const v = rand(i * 0.013 + k * 91.7);
      im.data[i] = im.data[i + 1] = im.data[i + 2] = v > .5 ? 255 : 0;
      im.data[i + 3] = Math.abs(v - .5) * 36;
    }
    g.putImageData(im, 0, 0); grain.push(c);
  }
  const d = new OffscreenCanvas(18, 18), g = d.getContext('2d');
  g.fillStyle = 'rgba(28,18,16,.13)'; g.beginPath(); g.arc(9, 9, 3.4, 0, 7); g.fill(); dots = d;
}
function halftone(x, y, w, h) { ctx.fillStyle = ctx.createPattern(dots, 'repeat'); ctx.fillRect(x, y, w, h); }
function post(t) {
  ctx.drawImage(grain[Math.floor(t * 12) % 3], 0, 0, W, H);
  const g = ctx.createRadialGradient(W / 2, H * .45, H * .3, W / 2, H * .45, H * .68);
  g.addColorStop(0, 'rgba(26,8,6,0)'); g.addColorStop(1, 'rgba(26,8,6,.55)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
// переходи: спалах і "монетна хвиля"
function flash(t, t0, col = CREAM, d = 11) {
  const a = hit(t, t0, d); if (a < .02) return;
  ctx.save(); ctx.globalAlpha = a * .9; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore();
}
function coinWipe(t, t0, half = 0.27) {
  const k = seg(t, t0 - half, t0 + half); if (k <= 0 || k >= 1) return;
  for (let i = 0; i < 150; i++) {
    const col = i % 10, row = Math.floor(i / 10);
    const x = col * 120 + (row % 2) * 60 + rand(i) * 24;
    const y = lerp(-2300, 2350, k) + row * 140 + rand(i + 5) * 50;
    coin(x, y, 108, rand(i + 9) - .5, (t * 9 + i) * (rand(i + 3) > .8 ? 1 : 0));
  }
}
