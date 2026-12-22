// PART 01: 0.000–68.800 с аудіо (кадри 0–2063). Межі сцен — по тактах (126 BPM).
const PART_END = 2064 / FPS;
const SCENES = [
  { t0: 0, draw: s1, name: 'Телевізор-скарбничка' },
  { t0: barT(0), draw: s2, name: 'Явлення Капітала' },
  { t0: barT(4), draw: s3, name: 'Парад' },
  { t0: barT(8), draw: s4, name: 'Капітал співає' },
  { t0: barT(12), draw: s5, name: 'Фабрика в короні' },
  { t0: barT(16), draw: s6, name: 'Банкнота 1' },
  { t0: barT(20), draw: s7, name: 'Банкнота 2' },
  { t0: barT(24), draw: s8, name: 'Грошовий сад' },
  { t0: barT(28), draw: s9, name: 'Крилаті скарбнички' },
];
SCENES.forEach((s, i) => s.t1 = i + 1 < SCENES.length ? SCENES[i + 1].t0 : PART_END);

function renderFrame(t) {
  const sc = SCENES.find(s => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  ctx.save(); sc.draw(t, sc.t0, sc.t1); ctx.restore();
  // переходи, кожен свій
  flash(t, barT(0), '#fff0c8', 8);
  billStorm(t, barT(4));
  flowerWipe(t, barT(8));
  gearWipe(t, barT(12));
  coinWipe(t, barT(16), .3);
  flash(t, barT(24), CREAM, 9);
  billStorm(t, barT(28), .28);
  flash(t, barT(10), CREAM, 16); flash(t, barT(11), CREAM, 16); flash(t, barT(26), CREAM, 14);
  post(t);
}
