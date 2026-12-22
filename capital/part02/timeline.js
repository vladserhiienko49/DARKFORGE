// PART 02: 68.800–131.000 с аудіо (кадри 2064–3929). Межі — по долях і словах.
const BLACK_AT = 130.70;
const SCENES = [
  { t0: 68.8, draw: p1 }, { t0: barT(33), draw: p2 }, { t0: barT(35), draw: p3 }, { t0: barT(37), draw: p4 },
  { t0: 83.8, draw: p5 }, { t0: 87.8, draw: p6 }, { t0: 91.55, draw: p7 }, { t0: 95.22, draw: p8 }, { t0: 99.14, draw: p9 },
  { t0: 113.74, draw: p10 }, { t0: 118.26, draw: p11 }, { t0: 121.40, draw: p12 }, { t0: 124.04, draw: p13 }, { t0: 127.25, draw: p15 }, { t0: 128.70, draw: p16 },
];
const HITS = [[barT(33), .05], [75.0, .04], [75.48, .03], [75.96, .04], [76.43, .03], [77.38, .05], [77.86, .06], [barT(37), .05], [82.15, .05], [91.58, .07], [92.57, .05], [96.43, .02], [98.5, .05], [102.11, .05], [105.74, .03], [109.71, .04], [111.45, .05], [113.74, .08], [118.26, .06], [119.76, .05], [121.40, .07], [125.95, .04], [126.9, .03]];
// ривок кадру на сильний удар: 3 кадри, без наближення
function jolt(t) {
  const f = Math.round(t * FPS);
  for (let i = 0; i < BEATS.length; i++) {
    const [h, a] = BEATS[i], d = f - Math.round(h * FPS); if (h < 68.9 || d < 0 || d > 2) continue;
    const m = [1, -.62, .28][d], A = (16 + 26 * a) * m, sd = i % 2 ? 1 : -1;
    ctx.save(); ctx.translate(W / 2 + A * .4 * sd, H / 2 + A); ctx.rotate(.007 * a * m * sd); ctx.drawImage(ctx.canvas, -W / 2, -H / 2); ctx.restore();   // краї закриває кадр без зсуву
  }
}
function renderFrame(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  if (t >= BLACK_AT - .001) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); return; }
  let i = SCENES.length - 1; while (i > 0 && t < SCENES[i].t0) i--;
  const sc = SCENES[i];
  let k = 0; for (const [h, a] of HITS) if (t >= h && h >= sc.t0 - .001 && t < h + .6) k += a * Math.exp(-(t - h) * 8);
  ctx.save(); sc.draw(t); ctx.restore();
  jolt(t);
  speedLines(k * 5);
  flash(t, barT(33), '#f7c0c4', 9); coinWipe(t, barT(35), .24); flash(t, barT(37), CREAM, 10); flash(t, 99.14, CREAM, 12);
  flash(t, 113.74, CREAM, 10); flash(t, 118.26, CREAM, 16); flash(t, 119.76, GOLDL, 14); flash(t, 125.95, '#fff', 18);
  stamp2(t);
  post(t);
}
