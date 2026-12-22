// Цирк поклоніння біля черевиків (сцена 8): повзуни, полірувальники, бійки, падіння, дари.
const COATS = [NAVY2, '#8e1f3a', '#3f6b4a', '#5a4a3a', '#2f5f86'];
const dust = (x, y, t, s = 1, n = 6) => { for (let i = 0; i < n; i++) { const q = (t * 2.4 + i / n) % 1; ctx.save(); ctx.globalAlpha = .75 * (1 - q); ell(x + Math.cos(i * 2.4) * q * 90 * s, y - Math.sin(q * 2.2) * 50 * s, (18 + q * 34) * s, (14 + q * 26) * s, '#e8dcc8', 0); ctx.restore(); } };
function hearts(x, y, t, s = 1) { for (let i = 0; i < 4; i++) { const q = (t * 1.6 + i / 4) % 1; ctx.save(); ctx.globalAlpha = 1 - q; at(x + Math.sin(q * 7 + i) * 30 * s, y - q * 150 * s, s * (.6 + q * .7), 0, () => path('M0,18 C-34,-4 -26,-34 0,-16 C26,-34 34,-4 0,18Z', RED, 5)); ctx.restore(); } }

// повзун рачки: (x,y) — підлога, dir: куди повзе; hand: куди тягнеться передня рука (локальні координати)
function crawler(x, y, s, kind, t, o = {}) {
  const i = o.i || 0, dir = o.dir || 1, coat = COATS[kind], step = Math.sin(t * 11 + i) * (o.still ? 0 : 1);
  at(x, y, s, 0, () => {
    ctx.scale(dir, 1); ell(0, 4, 170, 26, 'rgba(0,0,0,.3)', 0);
    for (const k of [1, -1]) { const d = step * k * 22; line(`M-62,-86 L${-66 + d},-16`, 46, k > 0 ? '#2b2233' : '#1d1726'); line(`M${-66 + d},-14 L${-150 + d},-12`, 38, k > 0 ? '#2b2233' : '#1d1726'); ell(-160 + d, -14, 20, 26, INK, 0); }
    line(`M44,-92 L${58 - step * 20},-10`, 34, coat); ell(64 - step * 20, -8, 24, 14, SKIN, 6);
    at(-4, -100, 1, .1 + .04 * step, () => { ell(0, 0, 100, 56, coat, 9); if (kind === 1) line('M-90,20 Q0,56 92,14', 16, CREAM); if (kind === 2) for (let k = 0; k < 4; k++) star(-20 + k * 24, -4, 11, GOLD); if (kind === 3) line('M10,-40 q30,50 70,30', 7, GOLD, [8, 7]); });
    const H = o.hand || [112 + step * 24, -10];
    line(`M62,-106 Q${(62 + H[0]) / 2 + 6},${(-106 + H[1]) / 2 + 34} ${H[0]},${H[1]}`, 36, coat); ell(H[0], H[1], 22, 17, SKIN, 6);
    at(104, -168 + (o.bob ?? Math.abs(step) * 8), .92, o.tilt ?? .14, () => { courtierHead(kind, i, { look: 1, happy: o.happy, sad: o.sad, tongue: o.tongue });
      if (o.kiss) ell(50, 36, 17, 14 + 5 * Math.abs(Math.sin(t * 14)), '#e8878d', 6); });
  });
}
// лежить килимом
function carpetMan(x, y, s, t, i = 4) {
  at(x, y, s, 0, () => {
    ell(0, 6, 220, 22, 'rgba(0,0,0,.3)', 0); rect(-190, -46, 130, 46, '#2b2233', 7, 20); ell(-196, -22, 18, 28, INK, 0); ell(10, -34, 112, 40, COATS[i % 5], 9);
    at(150, -44, .8, 1.45, () => courtierHead(i % 5, i, { happy: true }));
  });
}
// полірує черевик власним піджаком
function polisher(x, y, s, t) {
  const r = Math.sin(t * 16) * 46;
  at(x, y, s, 0, () => {
    rect(-120, -40, 120, 44, '#2b2233', 7, 20); ell(-124, -14, 22, 28, INK, 0); ell(-4, -30, 36, 30, '#2b2233', 7);
    at(-10, -56, 1, .42 + r * .001, () => { path('M-66,6 C-72,-90 -46,-140 -20,-150 H20 C46,-140 72,-90 66,6Z', '#fff6e4', 8); path('M-10,-146 L0,-60 L10,-146Z', RED, 4); line('M-48,-130 L-30,4 M48,-130 L30,4', 8, '#5a4a3a'); at(0, -204, .92, 0, () => courtierHead(3, 1, { look: 1, happy: true })); });
    const hx = 150 + r, hy = -20 - Math.abs(r) * .2;
    line(`M20,-160 Q${90 + r * .5},-150 ${hx - 26},${hy - 8}`, 30, '#fff6e4'); line(`M-20,-150 Q40,-70 ${hx - 60},${hy + 6}`, 30, '#fff6e4');
    at(hx, hy, 1, r * .004, () => { path('M-86,-22 Q-20,-54 62,-26 Q92,4 54,24 Q0,10 -60,30 Q-96,6 -86,-22Z', NAVY2, 8); for (const k of [-30, 0, 30]) ell(k, -6, 7, 7, GOLD, 3); line('M-86,6 q-40,20 -30,52', 16, NAVY2); });
    ell(hx - 36, hy - 18, 17, 17, SKIN, 6); ell(hx + 34, hy - 16, 17, 17, SKIN, 6);
    for (let k = 0; k < 3; k++) sparkle(hx + 30 + k * 34, hy + 10 - k * 34, 20, t, k);
  });
}
// щітка для взуття
function brush(x, y, s, rot) { at(x, y, s, rot, () => { rect(-56, -22, 112, 30, '#8a5a30', 7, 14); for (let k = 0; k < 9; k++) line(`M${-46 + k * 11.5},8 v24`, 6, INK); }); }
// двоє б'ються за щітку в клубку пилу
function tug(x, y, s, t) {
  const sh = Math.sin(t * 17) * 26;
  at(x + sh, y, s, 0, () => {
    dust(0, -30, t, 1.8, 9);
    for (const sd of [-1, 1]) at(sd * 120, 0, 1, sd * (.3 + .08 * Math.sin(t * 13)), () => courtier(0, 0, .56, sd > 0 ? 2 : 0, t, { i: sd > 0 ? 5 : 3, look: -sd, happy: false, tongue: sd > 0 }));
    brush(0, -190, 1.3, sh * .012);
    for (const sd of [-1, 1]) { line(`M${sd * 110},-150 L${sd * 44},-188`, 28, sd > 0 ? '#3f6b4a' : NAVY2); ell(sd * 40, -190, 19, 19, SKIN, 6); }
    for (let k = 0; k < 4; k++) star(Math.cos(t * 9 + k * 1.57) * 190, -250 + Math.sin(t * 9 + k * 1.57) * 60, 18, GOLDL, t * 6);
  });
}
// посковзнувся на монеті
function slipper(x, y, s, t, i = 2) {
  const q = ((t - 95.3) * 1.15 + i * .1) % 1, fly = q < .7 ? Math.sin(q / .7 * Math.PI) : 0;
  coin(x - 90 - q * 160, y - 6, 26, q * 4, t * 9);
  at(x + q * 60, y - fly * 170, 1, -fly * 2.3 - (q >= .7 ? 1.55 : 0), () => at(0, 130 * s, 1, 0, () => courtier(0, 0, s, i % 5, t, { i, happy: false, tongue: true })));
  if (q >= .7) { dizzy(x + q * 60 - 110 * s, y - 40, t, 60 * s); dust(x, y, t, s); }
}
// лізе драбиною цілувати пряжку — і летить униз
function ladder(t) {
  const fall = ein(seg(t, 98.33, 98.95)), B = [262, 1500], T = [452, 1150], a = -fall * 1.25;
  const rot = (p) => { const dx = p[0] - B[0], dy = p[1] - B[1]; return [B[0] + dx * Math.cos(a) - dy * Math.sin(a), B[1] + dx * Math.sin(a) + dy * Math.cos(a)]; };
  const d = [T[0] - B[0], T[1] - B[1]];
  for (const sd of [-26, 26]) { const p = rot([B[0] + sd, B[1]]), q = rot([T[0] + sd, T[1]]); line(`M${p[0]},${p[1]} L${q[0]},${q[1]}`, 18, '#8a5a30'); }
  for (let k = 1; k < 8; k++) { const p = rot([B[0] + d[0] * k / 8 - 26, B[1] + d[1] * k / 8]), q = rot([B[0] + d[0] * k / 8 + 26, B[1] + d[1] * k / 8]); line(`M${p[0]},${p[1]} L${q[0]},${q[1]}`, 12, '#8a5a30'); }
  const k = .45 + .45 * eio(seg(t, 95.6, 98.1)), m = rot([B[0] + d[0] * k, B[1] + d[1] * k]);
  at(m[0] - fall * 120, m[1] + fall * 120, 1, a * 2.4 + Math.sin(t * 9) * .08, () => courtier(0, 60, .42, 4, t, { i: 7, look: 1, happy: fall === 0 }));
  if (fall === 0) hearts(m[0] + 46, m[1] - 100, t, .55);
}
function toilet(x, y, s, t) { at(x, y, s, 0, () => { rect(-50, -150, 100, 100, lg(-50, 0, 50, 0, GOLD2, GOLDL, GOLD2), 8, 10); path('M-80,-56 H80 Q72,30 28,40 L38,80 H-38 L-28,40 Q-72,30 -80,-56Z', lg(-80, 0, 80, 0, GOLD2, GOLDL, GOLD2), 9); ell(0, -56, 84, 18, GOLDL, 7); sparkle(-40, -130, 26, t, 1); sparkle(60, -20, 22, t, 3); }); }
function capBust(x, y, s, t) { at(x, y, s, 0, () => { rect(-76, 66, 152, 40, GOLD2, 8, 8); ell(0, 0, 96, 96, GOLD, 8); ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 80, 0, 7); ctx.clip(); capital({ t: 0, x: 0, y: 12, s: .22, body: false, build: 1, mood: 'smug' }); ctx.restore(); ell(0, 0, 80, 80, null, 7); sparkle(70, -70, 28, t, 2); }); }
function cake(x, y, s, t) { at(x, y, s, 0, () => { for (const [w, yy, c] of [[190, 0, '#f3e4c4'], [140, -62, '#e8878d'], [90, -124, '#fdf6e0']]) { rect(-w / 2, yy, w, 62, c, 8, 12); line(`M${-w / 2},${yy + 12} q${w / 8},22 ${w / 4},0 t${w / 4},0 t${w / 4},0 t${w / 4},0`, 8, RED); } for (const k of [-24, 0, 24]) { line(`M${k},-124 v-34`, 8, JADE); star(k, -170, 14 + 4 * Math.sin(t * 22 + k), '#ff8a2a', t * 5, 5); } text('$', 0, 34, 46, GOLD, INK, 8); }); }

// ззаду: балкони з прапорцями, люстра, катапультовані міністри
function circusBack(t) {
  const K = kick(t);
  for (const sd of [-1, 1]) {   // балкони
    const x = 540 + sd * 455;
    for (let k = 0; k < 3; k++) { const px = x - 90 + k * 90, hop = 40 * Math.abs(Math.sin(t * 7 + k * 2 + sd)) + 30 * K;
      courtier(px, 660 - hop, .3, (k + (sd > 0 ? 2 : 0)) % 5, t, { i: k, happy: true });
      line(`M${px + 16},${600 - hop} l${Math.sin(t * 9 + k) * 30},-86`, 6); path(`M${px + 16 + Math.sin(t * 9 + k) * 30},${514 - hop} l${-sd * 58},${14 + Math.sin(t * 14 + k) * 8} ${sd * 58},22Z`, [RED, GOLD, JADE][k], 5); }
    rect(x - 150, 610, 300, 34, GOLD2, 8, 10); for (let k = 0; k < 6; k++) rect(x - 134 + k * 50, 644, 20, 70, '#d9b98c', 6, 8); rect(x - 150, 712, 300, 24, GOLD2, 8, 8);
  }
  // люстра з міністром, що гойдається на ній
  const sw = Math.sin(t * 2.6) * .42;
  at(220, -60, 1, sw, () => { line('M0,0 V300', 10, GOLD2); ell(0, 310, 110, 26, GOLD, 8); for (let k = -2; k <= 2; k++) { line(`M${k * 48},310 v-34`, 8, CREAM); star(k * 48, 262, 16 + 5 * Math.sin(t * 19 + k), '#ff8a2a', t * 4, 5); } at(0, 470, 1, -sw * 1.4, () => { line('M-10,-140 L-20,-70 M10,-140 L20,-70', 12, '#2b2233'); courtier(0, 110, .42, 1, t, { i: 3, happy: false }); }); });
  // катапульта: міністри летять дугою
  at(1010, 870, 1, 0, () => { line('M-70,0 L0,-60 L70,0', 18, '#8a5a30'); line(`M20,-60 L${-90 + 40 * Math.sin(t * 8)},${-130 - 50 * Math.abs(Math.sin(t * 4))}`, 16, '#8a5a30'); });
  for (let k = 0; k < 4; k++) { const q = ((t - 95.3) * .62 + k / 4) % 1; at(lerp(930, -120, q), 820 - Math.sin(q * Math.PI) * (600 + k * 40), .9, -q * 9 - k, () => courtier(0, 90, .36, (k + 1) % 5, t, { i: k + 2, happy: false, tongue: true })); }
  beatFireworks(t, 95.2, 99.1, 120, 620);
}
// середній план: хода повзунів углиб килима
function circusMid(t) {
  for (let k = 0; k < 5; k++) { const q = ((t - 95.0) * .09 + k / 5) % 1; crawler(lerp(-160, 430, q), 1040 + k % 2 * 34, .34, (k + 2) % 5, t, { i: k, dir: 1, happy: true }); }
  for (let k = 0; k < 4; k++) { const q = ((t - 95.0) * .1 + k / 4) % 1; crawler(lerp(1260, 690, q), 1060 + k % 2 * 30, .32, k % 5, t + 1, { i: k + 3, dir: -1, sad: true }); }
  slipper(150, 1180, .36, t, 2);
  tug(975, 1185, .62, t);
  // людина-килим, по якій іде черговий даритель
  carpetMan(850, 1545, .66, t, 4);
  const walk = ((t - 95.4) * .22) % 1; courtier(lerp(1060, 660, walk), 1508 - 14 * Math.abs(Math.sin(t * 8)), .4, 3, t, { i: 6, look: -1, happy: true }); toilet(lerp(1060, 660, walk), 1372 - 14 * Math.abs(Math.sin(t * 8)), .55, t);
}
// перед черевиком і на ньому
function circusFront(t) {
  ladder(t);
  polisher(285, 1262, .7, t);
  // щітка: повзун треться біля каблука
  const r = Math.sin(t * 15) * 50;
  crawler(880, 1470, .72, 2, t, { i: 5, dir: -1, still: true, hand: [170 + r * .6, -66], sad: true, bob: r * .12 });
  brush(880 - (170 + r * .6) * .72, 1470 - 66 * .72, .72, r * .004); dust(720 - r * .3, 1420, t, .7, 4);
  // цілує підметку знизу
  const kq = eout(seg(t, 95.55, 95.95)); if (kq > 0) { const x = lerp(-200, 300, kq), peck = Math.abs(Math.sin(t * 7)); crawler(x, 1545, .66, 3, t, { i: 2, still: kq >= 1, kiss: true, tilt: -.5 - .12 * peck, bob: -10 - 26 * peck, happy: true }); if (kq >= 1) hearts(x + 130, 1390, t, .8); }
  // дари
  const g = eout(seg(t, 95.7, 96.2)); if (g > 0) { const x = lerp(1250, 1000, g), hop = 12 * Math.abs(Math.sin(t * 9)); courtier(x, 1340, .48, 1, t, { i: 8, look: -1, happy: true }); cake(x - 30, 1150 - hop, .6, t); }
  const g2 = eout(seg(t, 96.1, 96.6)); if (g2 > 0) { const x = lerp(-220, 100, g2); courtier(x, 1400, .5, 0, t, { i: 9, look: 1, happy: true }); capBust(x + 20, 1190 - 10 * Math.abs(Math.sin(t * 8)), .72, t); }
  // передній край килима: черга повзунів, що лізуть один по одному
  for (let k = 0; k < 4; k++) { const q = ((t - 95.0) * .16 + k / 4) % 1; crawler(lerp(-240, 1320, q), 1840 + (k % 2) * 90, .62 + (k % 2) * .08, (k * 2 + 1) % 5, t + k, { i: k + 6, dir: 1, happy: k % 2 === 0, sad: k % 2 === 1, tongue: k === 2 }); }
  for (let k = 0; k < 3; k++) { const q = ((t - 95.0) * .13 + k / 3) % 1; crawler(lerp(1300, -220, q), 1700 + (k % 2) * 40, .5, (k + 2) % 5, t, { i: k + 2, dir: -1, happy: true }); }
  slipper(640, 1770, .52, t + .35, 4);
  tug(170, 1930, .7, t + .2);
  // хтось виповзає з-під халяви із щіткою в зубах
  const p = back(seg(t, 97.3, 97.6)); if (p > 0) { crawler(lerp(560, 700, p), 1420, .46, 4, t, { i: 1, dir: 1, happy: true }); brush(lerp(560, 700, p) + 76, 1420 - 46, .42, .2); }
}
