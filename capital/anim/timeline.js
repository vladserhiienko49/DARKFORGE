// PART 01: 0.000–68.800 с аудіо (кадри 0–2063). Межі сцен — по тактах (126 BPM).
const PART_END = 2064 / FPS;
const SCENES = [
  { t0: 0, draw: s1, name: 'Телевізор-скарбничка' },
  { t0: barT(0), draw: s2, name: 'Явлення Капітала' },
  { t0: barT(4), draw: s3, name: 'Парад' },
  { t0: barT(8), draw: s4, name: 'Капітал співає' },
  { t0: barT(12), draw: s5, name: 'Вельзевул у стратосфері' },
  { t0: barT(16), draw: s6, name: 'Snickers і Mars' },
  { t0: barT(20), draw: s7, name: 'Піар-менеджер' },
  { t0: barT(24), draw: s8, name: 'Грошовий сад' },
  { t0: barT(28), draw: s9, name: 'Крилаті скарбнички' },
];
SCENES.forEach((s, i) => s.t1 = i + 1 < SCENES.length ? SCENES[i + 1].t0 : PART_END);

// удари камери: [момент, сила] — наїзд, тряска, лінії швидкості
const HITS = [[3.2, .06], [DROP + .48, .05], [barT(1), .04], [barT(3) + .3, .07], [barT(5), .06], [barT(6), .06], [barT(6) + BEAT * 2, .04], [barT(9), .05], [barT(10) + BEAT * 2, .05], [barT(13) + BEAT * 2, .06], [barT(14) + .09, .09], [barT(15), .1], [barT(17), .05], [barT(18) + BEAT * 2, .06], [barT(19) + BEAT * 2, .05], [barT(21), .08], [barT(22), .05], [barT(25), .06], [barT(27), .09], [barT(29) + BEAT * 2, .06], [barT(30) + BEAT * 2, .06], [barT(31) + BEAT, .05], [31.2, .07], [32.4, .09], [35.55, .06], [39.14, .05], [41.14, .05], [44.77, .05], [46.71, .04], [48.8, .04], [52.82, .08], [57.34, .09], [60.47, .08], [64.96, .1]];
function renderFrame(t) {
  const sc = SCENES.find(s => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  let k = 0; for (const [h, a] of HITS) if (t >= h && h >= sc.t0 && t < h + .6) k += a * Math.exp(-(t - h) * 8);
  const f = Math.round(t * FPS);
  ctx.save(); ctx.translate(W / 2 + (rand(f) - .5) * k * 260, H / 2 + (rand(f + 999) - .5) * k * 260); ctx.scale(1 + k * 1.3, 1 + k * 1.3); ctx.translate(-W / 2, -H / 2); sc.draw(t, sc.t0, sc.t1); ctx.restore();
  speedLines(k * 11);
  // переходи, кожен свій
  flash(t, barT(0), '#fff0c8', 8);
  billStorm(t, barT(4));
  flowerWipe(t, barT(8));
  gearWipe(t, barT(12));
  coinWipe(t, barT(16), .3);
  flash(t, barT(24), CREAM, 9);
  billStorm(t, barT(28), .28);
  flash(t, barT(10), CREAM, 16); flash(t, barT(11), CREAM, 16); flash(t, barT(26), CREAM, 14);
  shoutStamp(t);
  post(t);
}
