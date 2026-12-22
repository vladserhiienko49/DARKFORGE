// PART 03: 131.000–196.000 с аудіо (кадри 3930–5879). Межі — по долях і словах.
const BLACK_AT = 195.6;
const SCENES = [
  { t0: 131.0, draw: a1 }, { t0: 144.92, draw: s2ad }, { t0: 148.7, draw: s3marx }, { t0: 152.2, draw: a4 }, { t0: 156.1, draw: a5 },
  { t0: 159.45, draw: a6 }, { t0: 174.65, draw: a7 }, { t0: 188.6, draw: a8 },
];
const HITS = [[131.18, .09], [145.79, .05], [147.84, .05], [150.96, .06], [154.62, .06], [156.28, .05], [158.14, .1], [159.05, .09], [159.47, .07], [163.99, .09], [167.07, .07], [171.63, .06], [174.72, .06], [176.6, .05], [179.23, .07], [182.35, .07], [186.86, .07], [190.5, .08]];
// ривок кадру на сильний удар: 3 кадри, без наближення
function jolt(t) {
  const f = Math.round(t * FPS);
  for (let i = 0; i < BEATS.length; i++) {
    const [h, a] = BEATS[i], d = f - Math.round(h * FPS); if (d < 0 || d > 2) continue;
    const m = [1, -.62, .28][d], A = (16 + 26 * a) * m, sd = i % 2 ? 1 : -1;
    ctx.save(); ctx.translate(W / 2 + A * .4 * sd, H / 2 + A); ctx.rotate(.007 * a * m * sd); ctx.drawImage(ctx.canvas, -W / 2, -H / 2); ctx.restore();
  }
}
// «КАПИТАЛ!» — вісім вигуків, щоразу інакше: [початок, кінець, x, y, масштаб, нахил]
const SHOUTS3 = [[159.47, 160.55, 500, 330, .78, -.05], [163.99, 165.3, 500, 1400, .9, .08], [167.07, 168.15, 500, 1440, .78, -.02], [171.63, 172.02, 500, 300, .72, .06],
  [174.71, 175.75, 500, 1420, .8, -.08], [179.22, 180.55, 500, 1440, .9, .04], [182.34, 183.4, 500, 250, .76, -.05], [186.85, 188.15, 500, 260, .84, .06]];
function stamp3(t) {
  SHOUTS3.forEach(([a, b, x, y, s, rot], n) => {
    if (t < a || t >= b + .18) return;
    const q = seg(t, a, a + .16), k = back(q), out = seg(t, b, b + .18), beat = 1 + .05 * pulse(t);
    ctx.save(); ctx.globalAlpha = 1 - out;
    at(x + Math.sin(t * 60) * 4, y, lerp(s * (n % 2 ? .3 : 2), s, k) * beat, rot + (n === 1 ? (1 - q) * 1.2 : 0), () => {
      if (n % 4 === 2) { for (let i = 0; i < 8; i++) { const ch = 'КАПИТАЛ!'[i]; at(-336 + i * 96, Math.sin(t * 13 + i) * 14, 1, Math.sin(t * 9 + i) * .12, () => { rect(-46, -82, 92, 164, i % 2 ? RED : GOLD2, 9, 14); text(ch, 0, 6, 104, CREAM, INK, 14); }); } }
      else { rect(-430, -92, 860, 184, n % 2 ? GOLD2 : RED, 12, 28); rect(-406, -70, 812, 140, null, 5, 18); text('КАПИТАЛ!', 0, 6, 138, CREAM, INK, 16); }
    });
    ctx.restore();
  });
}
function renderFrame(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  if (t >= BLACK_AT - .001) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); return; }
  let i = SCENES.length - 1; while (i > 0 && t < SCENES[i].t0) i--;
  const sc = SCENES[i];
  let k = 0; for (const [h, a] of HITS) if (t >= h && h >= sc.t0 - .03 && t < h + .6) k += a * Math.exp(-(t - h) * 8);
  ctx.save(); sc.draw(t); ctx.restore();
  jolt(t);
  speedLines(k * 5);
  flash(t, HIT3, '#fff', 12); flash(t, 144.92, CREAM, 11); flash(t, 148.7, CREAM, 14); flash(t, 152.2, '#ffd0e8', 10); flash(t, 156.1, CREAM, 12); flash(t, 158.14, GOLDL, 16); flash(t, 159.05, '#fff', 14);
  flash(t, 172.27, CREAM, 8); flash(t, 174.65, CREAM, 14); flash(t, 176.6, CREAM, 14); flash(t, 179.22, GOLDL, 14); flash(t, 182.34, '#fff', 16); flash(t, 184.2, CREAM, 14); flash(t, 185.7, CREAM, 14); flash(t, 186.86, CREAM, 16); flash(t, 190.5, '#fff6cc', 7);
  stamp3(t);
  post(t);
}
