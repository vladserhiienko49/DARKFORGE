// Сцена 7 (174.65–188.6): абсолютне божевілля.
const singing = (t, extra = {}) => ({ t, mood: 'smug', brow: 16, lid: .24, nod: 8 * pulse(t), ...extra });
// 7а: оркестр вкрив увесь світ
function w7a(t) {
  const k = eio(seg(t, 174.65, 175.9)), z = lerp(2.3, 1.0, k) - .04 * seg(t, 175.9, 176.6);
  cam(540, lerp(560, 940, k), z, lerp(-.2, .02, k), () => {
    space(t); glow(540, 1400, 1100, '255,180,120', .4); farSwarm(t, 40, 5);
    gags(t, { seed: 31, n: 9, s: .4, kinds: ['cowChute', 'snailHouse', 'billDragon', 'jetPig', 'samovarWorks', 'island'], y0: 100, y1: 1100 });
    capital(singing(t, { x: 540, y: 520 - 8 * pulse(t), s: .62, arms: 0, hl: { x: -500, y: 100, pose: 'open', rot: -.7, s: 1.45 }, hr: { x: 500, y: 100, pose: 'open', rot: .7, s: 1.45 }, ll: { x: -430, y: 560, pose: 'open', rot: -1.6 }, lr: { x: 430, y: 560, pose: 'open', rot: 1.6 } }));
    const P = [540, 1640], R = 640;
    ell(P[0], P[1], R * 1.07, R * 1.07, 'rgba(140,220,255,.22)', 0); earth(P[0], P[1], R, t * .16);
    for (const [ring, n, s, off] of [[R, 26, .3, 0], [R - 190, 18, .36, .09], [R - 410, 10, .42, .02]]) for (let i = 0; i < n; i++) {
      const a = wrapR(i / n * 6.283 + t * .2 + off, -3.14, 3.14); if (Math.abs(a) > 1.7 || (ring === R && Math.abs(a) < .24)) continue;
      at(P[0], P[1], 1, a, () => farPlayer(0, -ring + 4, s, t, i, i));
    }
    podium3(540, 1000, t); maestro(t, { pos: { x: 540, y: 1000 - 712 * .27, s: .27 }, big: 1.3 });
    megaHorn(130, 1500, .6, t, -.5, true); megaHorn(950, 1500, .6, t + .4, .5, true);
  });
}
// 7б: контрабаси стають ракетами
function bassRocket(x, y, s, t, i) {
  at(x, y, s, Math.sin(t * 3 + i) * .07, () => {
    for (const sd of [-1, 0, 1]) path(`M${sd * 44 - 26},90 Q${sd * 60 + Math.sin(t * 33 + i + sd) * 18},${330 + 70 * Math.sin(t * 21 + sd)} ${sd * 44 + 26},90Z`, sd ? '#ff8a2a' : GOLDL, 7);
    for (const sd of [-1, 1]) path(`M${sd * 90},-40 L${sd * 190},130 L${sd * 70},80Z`, RED, 9);
    path('M0,100 C-130,100 -124,-40 -68,-80 C-116,-118 -98,-222 0,-222 C98,-222 116,-118 68,-80 C124,-40 130,100 0,100Z', lg(-120, -180, 120, 60, '#e0904a', '#b5561f', '#7a3a18'), 11);
    line('M0,-180 V-500', 38); line('M0,-180 V-500', 22, '#5a2f22'); ell(0, -516, 32, 32, '#5a2f22', 7); for (const k of [-8, 8]) line(`M${k},-480 V50`, 4, CREAM);
    for (const sd of [-1, 1]) line(`M${sd * 46},-100 q${sd * 18},40 0,82`, 9);
    if (i % 2) pigRider(0, -250, t, i); else musician(0, -200, .46, t, 5 + (i % 3), i, { still: true });
  });
}
function pigRider(x, y, t, i) { porcPig(x, y, .42); beast(i % 4 === 1 ? 'dog' : 'frog', x - 10, y - 30, .46, t, { coat: '#2f5f86', hat: 'hard', i }); }
function w7b(t) {
  const u = t - 176.6, up = eio(seg(t, 176.6, 179.2)) * 1400;
  const [cx, cy, z, rot] = shots(t, [[176.6, 540, 1080, 1.06, -.05, .0], [177.4, 540, 860, .94, .05], [178.35, 540, 760, 1.08, -.06]], .4);
  cam(cx, cy, z, rot, () => {
    skyBg('#14103a', '#3a3a8a', '#e8708a', '#f6c25a'); halftone(-600, -600, 2300, 3100);
    for (let i = 0; i < 9; i++) cloud(rand(i + 3) * 1200 - 60, wrapR(rand(i) * 2300 + up * (.5 + rand(i + 8)), -200, 2100), .6 + rand(i + 1) * .7);
    farSwarm(t, 26, 7);
    ctx.save(); ctx.translate(0, up * .5); skyline(1900, t, 0, 77, '#3a2448', '#452a50', 100, 420, 108); ctx.restore();
    gags(t, { seed: 37, n: 7, s: .42, kinds: ['penguinRocket', 'cowChute', 'paperPilot', 'chuteMan', 'deskFly'], y0: -100, y1: 1700 });
    for (let i = 0; i < 4; i++) bassRocket([230, 860, 60, 1030][i], 2200 - Math.pow(Math.max(0, u - i * .2 + .35), 2) * 560 - 200, .42, t, i + 1);
    const look = [Math.sin(t * 2.2), -1];
    capital(singing(t, { x: 540, y: 800 - 10 * pulse(t), s: .62, arms: 0, look, yaw: .3 * Math.sin(t * 2.2), hl: { x: -470, y: -30, pose: 'point', rot: -.35, s: 1.45 }, hr: { x: 470, y: -30, pose: 'point', rot: .35, s: 1.45 }, ll: { x: -420, y: 620, pose: 'open', rot: -1.5 }, lr: { x: 420, y: 620, pose: 'open', rot: 1.5 } }));
    for (let i = 0; i < 6; i++) { const x = [120, 960, 330, 760, 90, 990][i], d = .1 + i * .28, q = u - d; if (q > 0) { const y = 2200 - q * q * 700 - q * 420; bassRocket(x, y, .62, t, i); for (let k = 0; k < 6; k++) { const a = frac(t * 1.7 + k / 6); ctx.save(); ctx.globalAlpha = .7 * (1 - a); ell(x + Math.sin(k * 5) * a * 60, y + 160 + a * 420, 26 + a * 56, 22 + a * 46, CREAM, 0); ctx.restore(); } } }
    for (const x of [110, 350, 730, 970]) { const y = 1668 + Math.sin(t * 5 + x) * 14; ell(x, y + 24, 122, 40, GOLD2, 9); ell(x, y, 122, 36, GOLD, 9); ell(x, y, 86, 23, GOLDL, 4); }
    orchRow(4, t, { seed: 3 });
  });
}
// 7в: труби стають повітряними тунелями, з яких вилітають міста
function tubeTunnel(t, cx, cy, speed) {
  for (let i = 11; i >= 0; i--) {
    const q = frac(t * speed + i / 12), r = 60 * Math.pow(30, q), a = t * .7 + q * 3;
    const x = cx + Math.cos(a) * 60 * q, y = cy + Math.sin(a) * 60 * q;
    ell(x, y, r, r * 1.22, null, 30 + r * .16); ctx.strokeStyle = i % 2 ? GOLD : GOLD2; ctx.lineWidth = 14 + r * .13; ctx.stroke(); ell(x, y, r * .93, r * 1.13, null, 3 + r * .006);
    for (let k = 0; k < 8; k++) ell(x + Math.cos(a + k * .785) * r, y + Math.sin(a + k * .785) * r * 1.22, 5 + r * .022, 5 + r * .022, GOLDL, 3);
  }
}
function cityStream(t, cx, cy, speed, n, front) {
  for (let i = 0; i < n; i++) {
    const q = frac(t * speed + i / n), a = i * 2.399 + .5, r = 40 + q * q * 1150, x = cx + Math.cos(a) * r * .8, y = cy + Math.sin(a) * r * 1.15;
    if ((q > .55) !== front) continue;
    const s = .06 + q * q * 1.15; ctx.save(); ctx.globalAlpha = Math.min(1, q * 6);
    if (i % 4 === 0) gag('island', x, y, s, t, i, a * .1); else if (i % 4 === 1) gag('upHouse', x, y, s * .8, t, i, q); else if (i % 4 === 2) thing('factory', x, y, s, t, i, q * 2); else gag('island', x, y, s * .8, t, i + 1, -q);
    ctx.restore();
  }
}
function w7c(t) {
  const past = ein(seg(t, 180.72, 181.45)), back3 = eout(seg(t, 181.5, 182.2)), speed = .42 + 1.3 * seg(t, 180.6, 181.3) * (1 - seg(t, 181.7, 182.34));
  cam(540, 920, 1.0 + .08 * pulse(t), .12 * Math.sin(t * 1.9), () => {
    ctx.fillStyle = rg(540, 860, 30, 1300, '#fff1b0', '#c8603c', '#3a1030'); ctx.fillRect(-600, -600, W + 1200, H + 1200);
    burst(540, 860, t * .5, 'rgba(255,255,255,.14)', 26);
    tubeTunnel(t, 540, 860, speed);
    cityStream(t, 540, 860, speed * .8, 14, false);
    // музиканти, що летять уздовж стінок
    for (let i = 0; i < 6; i++) { const a = t * .9 + i * 1.047, x = 540 + Math.cos(a) * 470, y = 880 + Math.sin(a) * 800; at(x, y, 1, a + 1.571, () => musician(0, 60, .4, t, [0, 1, 6, 7, 2, 4][i], i, { still: true })); }
    let c = { x: 540, y: 800, s: .62 };
    if (t >= 180.72 && t < 181.5) c = { x: lerp(540, -520, past), y: lerp(800, 1150, past), s: lerp(.62, 2.2, past) };
    else if (t >= 181.5) c = { x: 540, y: lerp(860, 800, back3), s: lerp(.05, .62, back3) };
    capital(singing(t, { ...c, y: c.y - 8 * pulse(t), arms: 0, look: [past > 0 && back3 === 0 ? 1 : 0, 0], hl: { x: -480, y: 160, pose: 'open', rot: -.9 + .2 * Math.sin(t * 8), s: 1.45 }, hr: { x: 480, y: 160, pose: 'open', rot: .9 - .2 * Math.sin(t * 8), s: 1.45 }, ll: { x: -300, y: 700, pose: 'fist', rot: -.4 }, lr: { x: 300, y: 700, pose: 'fist', rot: .4 } }));
    cityStream(t, 540, 860, speed * .8, 14, true);
    megaHorn(60, 1900, .8, t, .35, false); megaHorn(1020, 1900, .8, t, -.35, false);
  });
}
// 7г: барабани-планети й свинячий стройовий марш
function marchPig(x, y, s, t, i, dir) {
  const q = (t - DROP) / BEAT * Math.PI + (i % 2) * Math.PI;
  at(x, y - 12 * Math.abs(Math.sin(q)), s, 0, () => {
    ctx.scale(dir, 1);
    for (const [lx, ph] of [[-70, 0], [-20, 3.14], [40, 1.57], [90, 4.7]]) at(lx, 40, 1, Math.sin(q + ph) * .55, () => { rect(-18, 0, 36, 90, '#f4ecdf', 7, 14); rect(-22, 78, 44, 26, INK, 0, 8); });
    porcPig(0, -20, .5);
    path('M-60,-96 A70,44 0 0 1 56,-96Z', '#2f5238', 7); rect(-70, -102, 140, 16, INK, 0, 6); star(0, -122, 18, GOLDL); fs(GOLDL, 4);
    const a = -.9 + Math.sin(q) * .7;
    at(92, -30, 1, a, () => { line('M0,0 L0,-150', 18); line('M0,0 L0,-150', 9, CREAM); ell(0, 0, 18, 18, '#f4ecdf', 6); });
  });
}
function w7d(t) {
  const [cx, cy, z, rot] = shots(t, [[182.34, 540, 820, 1.14, -.05, .0], [183.1, 540, 1000, .9, .04], [183.7, 640, 1350, 1.2, -.06]], .28);
  cam(cx, cy, z, rot, () => {
    space(t); glow(540, 700, 900, '255,150,120', .35); farSwarm(t, 30, 13);
    gags(t, { seed: 41, n: 7, s: .4, kinds: ['pianoFly', 'frogCoin', 'juggler', 'clockHeart', 'penguinRocket'], y0: 100, y1: 1300, top: 100 });
    planetDrum(130, 380, 150, t, 0, false); planetDrum(950, 420, 140, t, 1, true); planetDrum(90, 1020, 120, t, 2, true); planetDrum(1000, 1060, 130, t, 3, false);
    capital(singing(t, { x: 540, y: 700 - 8 * pulse(t), s: .6, arms: 0, hl: { x: -420, y: 80, pose: 'fist', rot: -.3, s: 1.4 }, hr: { x: 420, y: 80, pose: 'fist', rot: .3, s: 1.4 }, ll: { x: -400, y: 640, pose: 'open', rot: -1.4 }, lr: { x: 400, y: 640, pose: 'open', rot: 1.4 } }));
    rect(-400, 1330, 1900, 900, '#3a2448', 10);
    for (const [y, s, n, dir, sp] of [[1350, .5, 8, 1, 110], [1500, .66, 6, -1, 140], [1720, .86, 5, 1, 180]]) for (let i = 0; i < n; i++) marchPig(wrapR(i * 1500 / n + dir * t * sp, -220, 1280), y, s, t, i, dir);
  });
}
// 7д: жива піраміда з міністрів і вождів, зверху Міні-Капітал
function w7e(t) {
  const k = eio(seg(t, 184.25, 185.5));
  cam(540, lerp(1060, 860, k), lerp(1.12, .98, k), .03 * Math.sin(t * 3), () => {
    hallSky(t); farSwarm(t, 26, 17);
    gags(t, { seed: 43, n: 8, s: .44, kinds: ['chuteMan', 'ratUfo', 'billDragon', 'jetPig', 'cowChute'], y0: 100, y1: 1300 });
    capital(singing(t, { x: 540, y: 430 - 8 * pulse(t), s: .5, arms: 0, look: [0, 1], lid: .45, hl: { x: -500, y: 250, pose: 'open', rot: -1.1, s: 1.4 }, hr: { x: 500, y: 250, pose: 'open', rot: 1.1, s: 1.4 }, ll: { x: -520, y: 640, pose: 'open', rot: -1.7 }, lr: { x: 520, y: 640, pose: 'open', rot: 1.7 } }));
    rect(-400, 1720, 1900, 600, '#5d3a4a', 10);
    const ROW = [[6, 1780, .56], [5, 1590, .54], [4, 1410, .52], [3, 1240, .5], [2, 1085, .48]];
    ROW.forEach(([n, y, s], r) => { for (let i = 0; i < n; i++) { const x = 540 + (i - (n - 1) / 2) * 172 + Math.sin(t * 7 + r) * 8 * r; courtier(x, y + Math.sin(t * 11 + i + r) * 6, s, (i + r) % 5, t, { i: i + r * 3 + 1, sad: (i + r) % 3 === 0, happy: (i + r) % 4 === 0, tongue: (i + r) % 7 === 0 }); } });
    const sway = Math.sin(t * 7 + 5) * 30;
    maestro(t, { pos: { x: 540 + sway, y: 905 - 712 * .3, s: .3 }, big: 1.3, look: [0, 0] });
    // один не втримався й летить униз
    const q = seg(t, 185.0, 185.7); if (q > 0 && q < 1) at(800 + q * 240, 1300 + q * q * 560, 1, q * 7, () => courtier(0, 100, .42, 3, t, { i: 5, sad: true, tongue: true }));
    for (const [x, y, s, i] of [[60, 1210, .4, 0], [190, 1330, .44, 1], [1020, 1210, .4, 6], [890, 1330, .44, 4], [80, 1500, .5, 3], [1000, 1500, .5, 5]]) musician(x, y, s, t, i, i + 20);
  });
}
// 7е: Маркс диригує другим оркестром не в такт
function w7f(t) {
  const off = (t - DROP) * 1.41 + DROP + .27;
  cam(540, 930, 1.04, .05 * Math.sin(t * 4), () => {
    hallSky(t);
    path('M620,-300 H1500 V2300 H430Z', lg(540, 0, 1100, 0, '#1d1746', '#3a5a8a'), 0); line('M620,-300 L430,2300', 26); line('M620,-300 L430,2300', 12, GOLD);
    farSwarm(t, 20, 19);
    capital({ t, x: 540, y: 470, s: .54, arms: 0, mood: 'smug', fear: true, lid: .75, brow: -26, look: [Math.sin(t * 6), 0], tilt: .07 * Math.sin(t * 13), vis: { o: .25, w: 1.25, r: 0 },
      hl: { x: -262, y: 0, pose: 'open', rot: .35, s: 1.3 }, hr: { x: 262, y: 0, pose: 'open', rot: -.35, s: 1.3 } });
    for (const [x, y, s, i, k] of [[60, 1330, .42, 0, 0], [230, 1370, .42, 1, 1], [400, 1330, .42, 2, 2], [140, 1560, .52, 3, 6], [350, 1590, .52, 4, 0], [70, 1800, .6, 5, 3], [330, 1830, .6, 6, 1]]) musician(x, y, s, t, k, i);
    for (const [x, y, s, i, k] of [[690, 1330, .42, 7, 4], [860, 1370, .42, 8, 7], [1020, 1330, .42, 9, 0], [730, 1560, .52, 10, 3], [940, 1590, .52, 11, 1], [760, 1820, .6, 12, 5], [1010, 1810, .6, 13, 6]]) musician(x, y, s, off + i * .31, k, i, { rot: Math.sin(off * 3 + i) * .14 });
    podium3(250, 1110, t); maestro(t, { pos: { x: 250, y: 1110 - 712 * .3, s: .3 }, big: 1.2, look: [1, -.3], brow: -20 });
    podium3(830, 1150, off);
    const h = Math.sin(off * 9), mx = 830, my = 960, ms = .54;
    marx(mx, my, ms, t, { look: [-1, -.2], talk: .5 + .5 * Math.abs(h) });
    for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * (150 + 40 * h), my - 20 - 110 * Math.abs(Math.sin(off * 7 + sd)), sd < 0 ? 'open' : 'grip', t);
    at(mx + 150 + 40 * h, my - 40 - 110 * Math.abs(Math.sin(off * 7 + 1)), 1, .7 * h, () => { line('M0,0 L40,-170', 18); line('M0,0 L40,-170', 9, CREAM); });
    // ноти двох оркестрів стикаються посередині
    for (let i = 0; i < 12; i++) { const q = frac(t * 1.3 + i / 12), sd = i % 2 ? 1 : -1; at(540 + sd * (330 - q * 330), 990 + Math.sin(i * 3.1) * 170, 1, sd * q * 3, () => { ell(0, 0, 20, 15, sd > 0 ? '#9fdcea' : GOLDL, 6, -.4); line('M17,-2 v-52 q20,6 24,26', 8); }); }
    if (pulse(t) > .4) { star(540, 990, 130 * pulse(t), GOLDL, t * 7, 11); fs('#fff6cc', 6); }
  });
}
// 7є: Капітал збирає голову, а уламки перетворюються на будинки, механізми й істот
const PIECES = [['house', -330, -250], ['gear', 340, -270], ['frog', -420, 90], ['mole', 420, 70], ['crownlet', -110, -420], ['pig', 150, -430], ['clock', -350, 420], ['snail', 360, 410]];
function headPiece(i, x, y, s, t, morph) {
  if (morph < .5) at(x, y, s * (1 - morph), t * 3 + i, () => { path('M-70,-40 L-10,-76 L64,-44 L78,30 L6,70 L-58,40Z', lg(-60, -60, 60, 60, SKINL, SKIN, SKIN2), 9); path('M-70,-40 L-10,-76 L64,-44 L40,-24 L0,-46 L-44,-20Z', HAIRD, 6); });
  else {
    const k = back(seg(morph, .5, 1)), n = PIECES[i][0];
    at(x, y, s * k, Math.sin(t * 6 + i) * .14, () => {
      if (n === 'house') { house(0, 80, 160, 150, '#e8a04a', RED); smoke(30, -110, t + i, .6); }
      else if (n === 'gear') { gear(0, 0, 90, 14, t * 5, BRASS, 8); gear(100, 60, 46, 10, -t * 7, STEEL, 6); }
      else if (n === 'frog') beast('frog', 0, 110, 1, t, { coat: '#c8362c', hat: 'top' });
      else if (n === 'mole') beast('mole', 0, 110, 1, t, { coat: BLUE, hat: 'hard', item: toolHammer(t) });
      else if (n === 'crownlet') tinyCrown();
      else if (n === 'pig') wpig(0, 0, 1.2, t, i);
      else if (n === 'clock') GAG3.clockHeart(t, i);
      else gag('snailHouse', 0, 0, .8, t, i);
    });
    if (morph < .75) { star(x, y, 150 * s * (1 - (morph - .5) * 4), GOLDL, t * 6, 9); fs('#fff6cc', 4); }
  }
}
function w7g(t) {
  const u = seg(t, 186.86, 188.6), orbit = Math.sin(u * Math.PI * 2);
  cam(540 + orbit * 90, 880, 1.06 - .1 * Math.sin(u * Math.PI), .09 * orbit, () => {
    hallSky(t);
    gags(t, { seed: 47, n: 8, s: .42, kinds: ['jetPig', 'dogBand', 'walkTank', 'beaverSaw', 'pigBrigade', 'coinBath'], y0: 80, y1: 1200 });
    // оркестр обертається навколо героя
    platform3(t);
    for (const [r, sp] of [[0, 520], [1, 760]]) { ctx.save(); ctx.translate(-orbit * sp * .5, 0); for (let i = -1; i < 2; i++) { ctx.save(); ctx.translate(i * 1180, 0); orchRow(r, t, { seed: i + 4 }); ctx.restore(); } ctx.restore(); }
    ctx.save(); ctx.translate(-orbit * 330, 0); orchRow(2, t, { seed: 5 }); ctx.restore();
    const c = { x: 540 - orbit * 40, y: 800 - 8 * pulse(t), s: .66 };
    const get = i => eio(seg(t, 187.0 + i * .16, 187.3 + i * .16));
    const catchArm = (n, hx, hy, i) => { const g = get(i); const [, px, py] = PIECES[i]; return { x: lerp(hx, px * .82, g), y: lerp(hy, py * .82 + 60, g), pose: g > .7 ? 'grip' : 'open', rot: (hx < 0 ? -1 : 1) * (.7 + .3 * g), s: 1.4 }; };
    capitalOpen(singing(t, { ...c, arms: 0, fear: true, lid: 0, brow: 34, look: [Math.sin(t * 9) * .9, -.6], hl: catchArm(0, -480, 80, 0), hr: catchArm(1, 480, 80, 1), ll: catchArm(2, -380, 600, 2), lr: catchArm(3, 380, 600, 3) }), 1 - .45 * seg(t, 187.6, 188.5), tt => { glow(0, -150, 200, '255,224,150', .9); for (let i = 0; i < 5; i++) coin(-100 + i * 50, -150 - 60 * Math.abs(Math.sin(tt * 8 + i)), 24, 0, tt * 8 + i); }, { lift: 200 });
    PIECES.forEach(([, px, py], i) => {
      const morph = seg(t, 187.32 + (i % 4) * .16 + (i > 3 ? .3 : 0), 187.76 + (i % 4) * .16 + (i > 3 ? .3 : 0)), a = (1 - get(i % 4)) * 1.6;
      const x = c.x + (px * Math.cos(a) - py * .4 * Math.sin(a)) * c.s * 1.05, y = c.y + (py + px * .4 * Math.sin(a)) * c.s + Math.sin(t * 5 + i) * 16;
      headPiece(i, x, y - (i < 4 ? 70 * morph : 0), .62, t, morph);
    });
    podium3(175 - orbit * 90, 1330, t); maestro(t, { pos: { x: 175 - orbit * 90, y: 1330 - 712 * .3, s: .3 }, big: 1.4, look: [1, -1] });
    ctx.save(); ctx.translate(-orbit * 520, 0); orchRow(4, t, { seed: 7 }); ctx.restore();
  });
}
function a7(t) {
  if (t < 176.6) w7a(t); else if (t < 179.22) w7b(t); else if (t < 182.34) w7c(t); else if (t < 184.2) w7d(t); else if (t < 185.7) w7e(t); else if (t < 186.86) w7f(t); else w7g(t);
}
