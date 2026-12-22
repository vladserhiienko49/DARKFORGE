// PART 03: нові мешканці неба й тла. Кожен жарт у своїй сцені; центр кадру лишається Капіталу.
// Усі речі: центр (0,0), розмір ~220 px, сигнатура (t, i).
const GAG3 = {
  jetPig(t, i) {   // свиня з реактивними двигунами
    for (const sd of [-1, 1]) { path(`M-96,${sd * 46} q${-70 - 40 * Math.abs(Math.sin(t * 19 + i + sd))},${sd * 2} 0,${sd * 24}Z`, '#ff8a2a', 6); rect(-100, sd * 46 - 6, 92, 36, STEEL, 7, 16); }
    wpig(10, 0, 1.15, t, i); ell(70, -46, 28, 24, 'rgba(160,220,240,.6)', 6); line('M42,-46 H-40', 8, '#5a3a22');
  },
  chuteMan(t, i) { chute(-150, [RED, JADE, GOLD, '#8a5a9e'][i % 4], t, i); at(0, 110, .5, Math.sin(t * 3 + i) * .16, () => courtier(0, 0, 1, i % 4, t, { i: i + 1, sad: i % 2, happy: i % 3 === 0 })); rect(36, 30, 56, 40, '#5a2f22', 6, 6); for (let k = 0; k < 3; k++) { const q = frac(t * .8 + k / 3); bill(70 + q * 40, 60 + q * 120, .32, q * 4, t * 9); } },
  walkTank(t, i) {   // танк на механічних ногах
    const w = t * 9 + i;
    for (let k = 0; k < 4; k++) { const x = -110 + k * 72, up = Math.max(0, Math.sin(w + k * 1.6)) * 26; line(`M${x},40 L${x + (k < 2 ? -34 : 34)},${78 - up} L${x},${132 - up}`, 22); line(`M${x},40 L${x + (k < 2 ? -34 : 34)},${78 - up} L${x},${132 - up}`, 10, BRASS); rect(x - 26, 124 - up, 52, 22, STEELD, 5, 8); }
    rect(-140, -24, 280, 74, '#5a7a48', 9, 34); for (let k = 0; k < 5; k++) ell(-96 + k * 48, 14, 17, 17, '#3a5232', 5);
    path('M-70,-24 Q-60,-86 10,-86 Q74,-80 78,-24Z', '#6a8a55', 8); rect(60, -74, 130, 24, '#5a7a48', 7, 6); ell(196, -62, 14, 22, INK, 0);
    courtier(-6, -62, .34, 2, t, { i: i + 2, happy: true });
    const q = frac(t * 1.1 + i * .3); if (q < .5) { star(220 + q * 40, -62, 50 * (1 - q * 2), GOLDL, t * 8, 9); fs(GOLDL, 4); }
  },
  island(t, i) {   // місто на уламку скелі
    path('M-150,20 H150 L96,70 L60,130 L20,86 L-20,150 L-62,88 L-110,110Z', '#7a5a4a', 9); rect(-158, 2, 316, 30, '#6fa858', 8, 12);
    for (let k = 0; k < 4; k++) house(-102 + k * 68, 6, 52, 56 + rand(i + k) * 70, ['#e8a04a', '#c9485a', '#8a5a9e', '#3f8a80'][(i + k) % 4], k % 2 ? RED : DRED);
    for (const x of [-70, 40]) smoke(x, -120, t * 1.2 + i + x, .6, CREAM, 3);
    const q = frac(t * .5 + i * .2); ell(-140 + q * 280, -14, 9, 11, SKIN, 4); rect(-148 + q * 280, -6, 16, 16, BLUE, 3, 4);
  },
  upHouse(t, i) { at(0, 0, 1, Math.PI + Math.sin(t * 2 + i) * .24, () => { house(0, 70, 170, 150, ['#e8a04a', '#c9485a', '#3f8a80'][i % 3], RED); rect(-22, 10, 44, 60, '#5a3a22', 6, 6); }); beast('frog', 0, -76, .48, t, { coat: '#8a3a5a', hat: 'top', i }); for (let k = 0; k < 3; k++) { const q = frac(t * .9 + k / 3); rect(-60 + k * 60, -60 + q * 200, 26, 34, CREAM, 4, 3); } },
  deskFly(t, i) {   // чиновник штампує в польоті
    for (const sd of [-1, 1]) wing(sd * 96, 20, .7, sd, Math.sin(t * 14 + i) * .5);
    courtier(0, 60, .52, 0, t, { i: i + 3, happy: true });
    rect(-120, -20, 240, 34, '#8a4b2a', 8, 8); for (const x of [-90, 90]) line(`M${x},14 v66`, 12);
    const h = Math.abs(Math.sin(t * Math.PI / BEAT * 2 + i)); at(56, -52 - h * 60, 1, 0, () => { rect(-20, -40, 40, 40, '#5a2f22', 6, 10); rect(-40, 0, 80, 22, BRASS, 6, 6); });
    for (let k = 0; k < 4; k++) rect(-112, -36 - k * 12, 76, 12, CREAM, 3, 2);
  },
  pigBrigade(t, i) {   // свині-пожежники гасять монетами
    for (let k = 0; k < 2; k++) at(-70 + k * 130, k * 18, .72, 0, () => { wpig(0, 0, 1, t + k, i + k); path('M10,-70 A46,40 0 0 1 100,-70Z', RED, 7); rect(2, -74, 108, 14, RED, 6, 6); });
    line('M150,10 q50,-30 96,-4', 22); line('M150,10 q50,-30 96,-4', 10, RED);
    for (let k = 0; k < 7; k++) { const q = frac(t * 1.5 + k / 7); coin(250 + q * 120, 6 + q * q * 130 - q * 40, 15, k, t * 8 + k); }
  },
  ratUfo(t, i) {   // пацюк краде корону на літаючій монеті
    ell(0, 76, 140, 40, GOLD, 9); ell(0, 68, 108, 24, GOLDL, 4); text('$', 0, 70, 36, INK);
    beast('rat', -20, 66, .66, t, { coat: '#3a2f45', hat: 'cap', hand: [70, -200], i, item: () => at(0, -20, .42, .2, tinyCrown) });
    ctx.save(); ctx.globalAlpha = .4; path('M-80,100 L80,100 L130,220 L-130,220Z', GOLDL, 0); ctx.restore();
  },
  frogCoin(t, i) { coin(0, 66, 84, .16 * Math.sin(t * 3 + i), 0); beast('frog', 0, 10, .62, t, { coat: '#c8362c', i, hand: [70, -210], item: () => { line('M0,20 V-70', 9); path('M-96,-64 Q0,-170 96,-64 Q48,-88 0,-64 Q-48,-88 -96,-64Z', '#2b2233', 7); } }); },
  coinBath(t, i) {   // міністр купається в монетах
    at(0, -46, .56, 0, () => { courtierHead(0, i, { happy: true }); });
    for (const sd of [-1, 1]) line(`M${sd * 30},-6 L${sd * (90 + 14 * Math.sin(t * 8 + i))},${-70 - 26 * Math.sin(t * 8 + sd)}`, 24, SKIN);
    path('M-130,-6 H130 Q122,80 70,86 H-70 Q-122,80 -130,-6Z', lg(-130, 0, 130, 0, '#d9d4c8', '#fff', '#b9b0a4'), 9);
    for (let k = 0; k < 9; k++) coin(-108 + k * 27, -12 - 9 * Math.abs(Math.sin(t * 5 + k)), 19, k, t * 3 + k);
    for (const x of [-76, 76]) ell(x, 98, 20, 15, GOLD, 6);
  },
  paperPilot(t, i) { at(0, 0, 1, Math.sin(t * 2 + i) * .14, () => { path('M-160,20 L150,-30 L-70,80 L-60,30Z', '#b3cc8a', 8); path('M-160,20 L150,-30 L-60,30Z', '#d8e8b4', 6); beast('goose', -36, 30, .56, t, { hat: 'helmet', coat: '#2f5f86', i }); line('M-170,20 h-70 M-150,44 h-60', 5, CREAM); }); },
  moleBrick(t, i) { rect(-90, 20, 180, 86, '#c9704a', 9, 8); line('M0,20 v86 M-90,62 H90', 6); const k = .5 + .5 * Math.sin(t * 5 + i); ctx.save(); ctx.beginPath(); ctx.rect(-120, -220, 240, 244); ctx.clip(); beast('mole', -4, 30 + (1 - k) * 110, .62, t, { hat: 'hard', coat: BLUE, i, item: toolHammer(t) }); ctx.restore(); },
  snailHouse(t, i) {
    hose(-110, 70, -10, 96, 110, 66, 52, '#c9a2c0'); ell(120, 40, 36, 34, '#c9a2c0', 8); for (const sd of [-1, 1]) { line(`M${120 + sd * 16},16 l${sd * 14},-40`, 8); ell(120 + sd * 30, -28, 14, 14, '#fff', 5); ell(120 + sd * 30, -28, 5, 5, INK, 0); }
    house(-20, 50, 130, 118, '#e8a04a', RED); smoke(10, -130, t * 1.3 + i, .7); line('M-80,-40 q-40,-20 -30,-60', 5); path('M-110,-100 l44,10 -44,22Z', RED, 5);
  },
  juggler(t, i) {
    courtier(0, 100, .66, 1, t, { i: i + 1, happy: true });
    for (let k = 0; k < 4; k++) { const a = t * 4.2 + k * 1.571, x = Math.cos(a) * 110, y = -110 + Math.sin(a) * 74; if (k % 2) marsPlanet(x, y, 34, t); else earth(x, y, 34, t); }
  },
  dogBand(t, i) {   // пес диригує оркестром ложок
    beast('dog', -70, 80, .7, t, { coat: '#2b2233', hat: 'top', i, hand: [70 + 14 * Math.sin(t * 13), -130 - 30 * Math.abs(Math.sin(t * 6.6))], item: () => line('M0,0 L34,-54', 9, CREAM) });
    for (let k = 0; k < 4; k++) { const x = 20 + k * 46, y = 60 - 14 * Math.abs(Math.sin(t * 9 + k)); line(`M${x},${y} v-58`, 15, STEEL); ell(x, y - 78, 18, 26, STEEL, 6); ell(x - 6, y - 82, 4, 5, INK, 0); ell(x + 6, y - 82, 4, 5, INK, 0); ell(x, y - 70, 6, 5, '#57161a', 0); }
  },
  cowChute(t, i) { chute(-200, [JADE, RED][i % 2], t, i); at(0, 10, 1, Math.sin(t * 2.4 + i) * .14, () => { cow(0, 0, .62, 0, t); at(150, -110, 1, -.3, () => { path('M-24,-30 H24 L40,26 H-40Z', GOLD, 6); ell(0, 34, 9, 9, GOLD2, 4); }); }); },
  octoSell(t, i) { octopus(0, 0, .5, t + i); for (let k = 0; k < 6; k++) { const a = -2.9 + k * .56; at(Math.cos(a) * 150, Math.sin(a) * 120 + 30, 1, a + 1.57, () => { rect(-24, -16, 48, 32, k % 2 ? CREAM : '#b3cc8a', 4, 5); text('$', 0, 2, 22); }); } },
  samovarWorks(t, i) {
    path('M-90,-60 C-130,40 -80,90 0,90 C80,90 130,40 90,-60Z', lg(-100, 0, 100, 0, GOLD2, GOLDL, GOLD), 9); rect(-60, -100, 120, 40, BRASS, 8, 10);
    for (const x of [-30, 30]) { rect(x - 15, -176, 30, 76, '#8a4a5a', 7); smoke(x, -190, t * 1.4 + i + x, .8); }
    gear(-60, 20, 32, 10, t * 2, STEEL, 5); gear(8, 40, 24, 9, -t * 2.6, BRASS, 5); line('M90,0 h50 v34', 20); line('M90,0 h50 v34', 9, BRASS); for (let k = 0; k < 4; k++) { const q = frac(t * 1.2 + k / 4); coin(140, 44 + q * 130, 16, 0, t * 7 + k); }
    for (const x of [-50, 50]) rect(x - 16, 90, 32, 26, BRASS, 6, 8);
  },
  clockHeart(t, i) { const p = 1 + .12 * pulse(t); at(0, 0, p, Math.sin(t + i) * .1, () => { path('M0,100 C-170,-10 -120,-150 0,-70 C120,-150 170,-10 0,100Z', lg(-100, -100, 100, 100, '#e8575a', RED, DRED), 10); gear(-46, -30, 34, 10, t * 3, BRASS, 5); gear(34, 6, 26, 9, -t * 4, GOLD, 5); ell(46, -54, 30, 30, '#fdf0d0', 6); line(`M46,-54 l${Math.cos(t * 7) * 20},${Math.sin(t * 7) * 20}`, 5); }); for (const sd of [-1, 1]) wing(sd * 110, -40, .7, sd, Math.sin(t * 10 + i) * .5); },
  ropeCart(t, i) { line('M-260,86 H260', 9); beast('rabbit', -60, 80, .66, t, { walk: true, rate: 16, coat: '#2f8a80', i, hat: 'cap' }); rect(20, 14, 120, 48, '#8a5a30', 8, 6); for (let k = 0; k < 5; k++) coin(38 + k * 22, 10 - (k % 2) * 14, 17, k, 0); for (const x of [44, 116]) { ell(x, 70, 17, 17, INK, 0); ell(x, 70, 6, 6, GOLD, 0); } },
  penguinRocket(t, i) { rocket(30, 0, .9, .5 + Math.sin(t * 3 + i) * .1, t + i); beast('penguin', -20, 56, .6, t, { hat: 'top', i, rot: .3 }); for (let k = 0; k < 4; k++) sparkle(-40 - k * 26, 90 + k * 30, 22, t, k + i); },
  beaverSaw(t, i) { rect(-46, -140, 92, 280, CREAM, 8); for (const x of [-20, 4, 28]) line(`M${x},-128 v256`, 5, '#d9b98c'); rect(-64, -164, 128, 28, '#e3c795', 7, 6); const s = Math.sin(t * 17) * 26; line(`M${-10 + s},10 h130`, 22); line(`M${-10 + s},10 h130`, 10, STEEL); beast('beaver', 150 + s * .3, 90, .66, t, { dir: -1, hat: 'hard', coat: '#c8362c', i }); },
  billDragon(t, i) {   // дракон із купюр
    for (let k = 9; k >= 0; k--) { const x = -k * 42, y = Math.sin(t * 6 - k * .7) * 34; bill(x, y, .62 - k * .02, Math.cos(t * 6 - k * .7) * .4, 0); }
    ell(46, Math.sin(t * 6 + .5) * 34 - 6, 54, 44, '#93b56f', 8); for (const sd of [-1, 1]) path(`M${40 + sd * 26},${-34} l${sd * 14},-46 l12,40Z`, GOLD, 5);
    ell(62, -18 + Math.sin(t * 6 + .5) * 34, 15, 17, '#fff6e4', 5); ell(66, -16 + Math.sin(t * 6 + .5) * 34, 6, 7, INK, 0);
    for (let k = 0; k < 4; k++) { const q = frac(t * 1.8 + k / 4); coin(100 + q * 130, Math.sin(t * 6 + .5) * 34 + (k - 1.5) * q * 40, 10 + q * 16, k, t * 9); }
  },
  pianoFly(t, i) {
    for (const sd of [-1, 1]) wing(sd * 120, -20, .9, sd, Math.sin(t * 9 + i) * .5);
    path('M-140,-50 C-40,-130 130,-110 140,-30 V26 H-140Z', '#2b2233', 9); line('M-110,-70 q80,-40 180,-10', 8, '#6a5a70');
    rect(-140, 14, 280, 40, '#fdf6e6', 7, 4); for (let k = 0; k < 13; k++) line(`M${-128 + k * 21},16 v36`, 3); for (let k = 0; k < 9; k++) if (k % 3 !== 2) rect(-116 + k * 28, 14, 12, 22, INK, 0);
    beast('cat', -170, 90, .62, t, { coat: '#8e1f3a', i, hand: [100 + 20 * Math.sin(t * 14), -100] });
    for (let k = 0; k < 3; k++) { const q = frac(t * .9 + k / 3); at(60 + q * 100, -90 - q * 110, 1 - q * .4, q, () => { ell(0, 0, 17, 13, INK, 0, -.4); line('M15,-2 v-46 q18,4 22,22', 7); }); }
  },
};
const GAG3_ALL = Object.keys(GAG3);
function gag(name, x, y, s, t, i = 0, rot = 0) { at(x, y, s, rot, () => GAG3[name](t, i)); }

// потік жартів по краях і вгорі: o = {kinds, n, seed, s, speed, y0, y1, top}
function gags(t, o = {}) {
  const kinds = o.kinds || GAG3_ALL, n = o.n || 10, seed = o.seed || 0, K = kick(t), y0 = o.y0 ?? -150, y1 = o.y1 ?? 1800, sp = o.speed || 1;
  for (let j = 0; j < n; j++) {
    const i = j + seed, dir = j % 2 ? 1 : -1, v = (60 + rand(i + 3) * 120) * sp;
    let x, y, s = (o.s || .5) * (.7 + rand(i + 9) * .6);
    if (j % 3 === 0) { x = wrapR(rand(i + 1) * 1700 + dir * v * 1.3 * t, -320, 1400); y = (o.top ?? 210) + rand(i + 7) * 260 + Math.sin(t * 2 + i) * 30; s *= .82; }
    else { x = (j % 3 === 1 ? 40 + rand(i + 2) * 180 : 860 + rand(i + 2) * 190) + Math.sin(t * 1.3 + i) * 46; y = wrapR(y0 + (j + rand(i + 5) * .6) / n * (y1 - y0) + dir * v * t, y0, y1); }
    gag(kinds[(j * 5 + seed) % kinds.length], x, y - 40 * K, s * (1 + .08 * K), t, i, Math.sin(t * 1.8 + i) * .12 + (j % 2 ? .1 : -.1) * K);
  }
}
// дальній шар дрібних силуетів: багато руху за копійки
function farSwarm(t, n = 34, seed = 0, a = .8) {
  ctx.save(); ctx.globalAlpha = a;
  for (let i = 0; i < n; i++) {
    const k = (i + seed) % 4, dir = i % 2 ? 1 : -1, x = wrapR(rand(i + seed) * 1900 + dir * t * (30 + rand(i) * 70), -120, 1200), y = 60 + rand(i + seed + 8) * 1300 + Math.sin(t * 2 + i) * 16, s = .12 + rand(i + 4) * .1;
    if (k === 0) wpig(x, y, s * 1.6, t, i); else if (k === 1) coin(x, y, 8 + s * 60, i, t * 5 + i); else if (k === 2) zeppelin(x, y, s, t + i); else plane(x, y, s * 1.3, 0, [RED, JADE, GOLD][i % 3]);
  }
  ctx.restore();
}
