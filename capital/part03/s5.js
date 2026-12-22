// Сцени 5–6 (156.1–174.65): «Все на колени!», розкол землі, оркестр, Міні-Капітал і перші чотири «Капитал!».
const BIG = { x: 540, y: 560, s: .6 };
const PODIUM_MINI = { x: 540, y: 851, s: .42 };   // ступні на верху пульта (y≈1150)
const crackW = (y, k) => k * lerp(14, 330, clamp((y - 1000) / 900));
function hallSky(t) {
  skyBg('#2a0e3a', '#8e1f3a', '#e8603c', '#f6c25a'); burst(540, 560, t * .09, 'rgba(255,240,180,.17)', 34); halftone(-600, -600, 2300, 2400);
  for (let i = 0; i < 6; i++) cloud(wrapR(rand(i + 21) * 1700 + t * (40 + i * 12), -300, 1400), 110 + rand(i) * 620, .5);
}
const CRACK_Y = [990, 1040, 1100, 1150, 1225, 1300, 1370, 1470, 1545, 1640, 1730, 1830, 1960, 2100, 2400];
// бруківка, розколота надвоє
function ground3(t, k) {
  skyline(1010, t, 0, 57, '#4a2448', '#5d3050', 24, 110, 92);
  for (const sd of [-1, 1]) {
    const E = CRACK_Y.map((y, i) => [540 + sd * crackW(y, k) + (i && i < CRACK_Y.length - 1 ? (i % 2 ? 1 : -1) * (26 + rand(i * 3 + sd + 2) * 46) : 0) * Math.min(1, k * 3), y]);
    const d = `M${540 + sd * 900},990 L${E.map(p => p.join(',')).join(' L')} L${540 + sd * 900},2400Z`;
    path(d, lg(0, 990, 0, 1900, '#8a5a6a', '#5d3a4a', '#3a2432'), 9);
    ctx.save(); ctx.clip(new Path2D(d));
    for (let y = 1030, n = 0; y < 2000; y += 38 + n * 9, n++) { line(`M${-100 + (sd > 0 ? k * 60 : -k * 60)},${y} H1200`, 5, 'rgba(28,18,16,.4)'); for (let x = -200 + (n % 2) * 60; x < 1300; x += 90 + n * 22) line(`M${x + sd * crackW(y, k)},${y} v${38 + n * 9}`, 5, 'rgba(28,18,16,.4)'); }
    ctx.restore();
    if (k > 0) { let e = `M${E[0][0]},${E[0][1]}`; E.slice(1, -1).forEach(p => e += ` L${p[0]},${p[1]}`); line(e, 40, '#3a1a1a'); line(e, 16, '#c9704a'); line(e, 6); }
  }
}
function chasm3(t, k) {
  if (k <= 0) return;
  const d = `M${540 - crackW(990, k) - 6},990 L${540 - crackW(1500, k) - 40},1500 L${540 - crackW(2200, k) - 40},2300 L${540 + crackW(2200, k) + 40},2300 L${540 + crackW(1500, k) + 40},1500 L${540 + crackW(990, k) + 6},990Z`;
  path(d, lg(0, 990, 0, 2000, '#fff1b0', '#e8803a', '#4a1020'), 0);
  for (const sd of [-1, 1]) for (let l = 0; l < 2; l++) {   // пласти ґрунту на стінах провалля
    let w = `M${540 + sd * (crackW(990, k) + 90)},990`;
    CRACK_Y.forEach((y, i) => { if (y < 2400) w += ` L${540 + sd * Math.max(0, crackW(y, k) * (l ? .58 : .8) + (i % 2 ? -22 : 16))},${y + 26 + l * 30}`; });
    path(w + ` L${540 + sd * 420},2400Z`, l ? 'rgba(46,10,20,.8)' : 'rgba(122,48,36,.75)', 5);
  }
  glow(540, 1150, 520, '255,210,120', .7 * k);
}
// уламки асфальту, будинки й монети летять угору
function debris(t, t0, n = 40) {
  const u = t - t0; if (u < 0) return;
  for (let i = 0; i < n; i++) {
    const d = rand(i + 3) * .35, q = u - d; if (q < 0) continue;
    const sd = i % 2 ? 1 : -1, x = 540 + sd * (30 + rand(i) * 120) + sd * (90 + rand(i + 9) * 380) * eout(Math.min(1, q / 1.4)), y = 1050 + rand(i + 5) * 500 - (500 + rand(i + 7) * 950) * eout(Math.min(1, q / 1.3)) + 40 * q * q, r = q * (rand(i + 2) - .5) * 7;
    if (y < -300) continue;
    const kk = i % 5;
    if (kk === 0) at(x, y, .8 + rand(i) * .7, r, () => path('M-70,-24 L20,-52 L80,-6 L40,44 L-48,34Z', '#6a4a5a', 8));
    else if (kk === 1) at(x, y, .42 + rand(i) * .3, r * .4, () => { house(0, 60, 130, 130, ['#e8a04a', '#c9485a', '#8a5a9e'][i % 3], DRED); path('M-86,60 H86 L40,110 L-30,100Z', '#7a5a4a', 7); });
    else if (kk === 2) coin(x, y, 28 + rand(i) * 30, r, u * 8 + i);
    else if (kk === 3) at(x, y, .7, r, () => { rect(-44, -26, 88, 52, '#d9704a', 7, 6); line('M0,-26 V0 M-44,0 H44', 5); });
    else bill(x, y, .55, r, u * 9 + i);
  }
}
// натовп навколішки: кожен падає у свій момент; все на двох половинах бруківки
const CROWD3 = (() => {
  const out = [];
  [[1045, .2, 92], [1125, .27, 120], [1250, .35, 150], [1410, .44, 184], [1600, .54, 215], [1830, .66, 250]].forEach(([y, s, gap], r) => {
    for (let x = 540 - gap * 4; x <= 540 + gap * 4; x += gap) { if (Math.abs(x - 540) < 40) continue; const i = out.length; out.push([x + (rand(i) - .5) * 30, y + (rand(i + 7) - .5) * 26, s, (i * 7 + r) % 9]); }
  });
  return out;
})();
const kneelAt = (t, i) => eout(seg(t, 156.86 + rand(i + 31) * .42, 157.1 + rand(i + 31) * .42));
function crowd3(t, k, clear) {
  CROWD3.forEach(([x, y, s, ty], i) => {
    const sd = x < 540 ? -1 : 1, X = x + sd * crackW(y, k) * .92; if (X < -160 || X > 1240 || (clear && y > 1100 && y < 1720 && Math.abs(x - 540) < 300)) return;
    const q = kneelAt(t, i), bow = q * (.7 + .18 * Math.sin(t * 7 + i));
    if (ty < 5) courtier(X, y, s, ty, t, { i: i + 1, kneel: q > .5 ? 1 : 0, bow: bow * .9, happy: i % 4 === 0, sad: i % 3 === 0 });
    else if (ty === 5 || ty === 6) musician(X, y, s, t, i % 8, i, { kneel: q, still: q > .5 });
    else if (ty === 7) at(X, y - 90 * s, s, -sd * q * .5, () => porcPig(0, 0, .9));
    else courtier(X, y, s, 2, t, { i: i + 1, kneel: q > .5 ? 1 : 0, bow: bow * .9 });
  });
  // колона, що валиться доміно, і той, хто падає на сусіда
  for (let j = 0; j < 6; j++) {
    const f = ein(seg(t, 157.12 + j * .11, 157.36 + j * .11)), y = 1520, x = 20 + j * 74 - crackW(y, k) * .92;
    at(x, y, 1, f * (j === 5 ? 1.2 : 1.36), () => courtier(0, 0, .4, j % 5, t, { i: j + 2, happy: false, tongue: f > .5 }));
  }
  const f2 = ein(seg(t, 157.3, 157.66)), x2 = 880 + crackW(1520, k) * .92;
  courtier(x2 - 96, 1530, .42, 3, t, { i: 9, kneel: f2 > .7 ? 1 : 0, sad: true });
  at(x2 + 60, 1520, 1, -f2 * 1.25, () => courtier(0, 0, .42, 1, t, { i: 7, happy: false, tongue: true }));
  if (t > 157.66 && t < 158.3) for (let i = 0; i < 3; i++) { star(x2 - 90 + Math.cos(t * 9 + i * 2.1) * 56, 1320 + Math.sin(t * 9 + i * 2.1) * 20, 18, GOLDL, t * 5); fs(GOLDL, 4); }
}
// навіть ті, хто летить, пікірують і кланяються
function flyers3(t) {
  const q = eio(seg(t, 156.95, 157.35));
  [['chuteMan', 110, 300, .55], ['jetPig', 965, 250, .6], ['deskFly', 130, 620, .46], ['ratUfo', 950, 600, .46], ['paperPilot', 250, 140, .44], ['cowChute', 840, 150, .4]].forEach(([n, x, y, s], i) => {
    gag(n, x + Math.sin(t * 2 + i) * 16, y + q * (210 + i * 22) + Math.sin(t * 3 + i) * 12, s, t, i, (x < 540 ? 1 : -1) * q * .75);
  });
}
// великий Капітал із піднятими руками
function lordArms(t, k) {
  const b = 14 * Math.sin((t - DROP) / BEAT * Math.PI), A = (x, y, rot, pose, s, rest) => ({ x: lerp(rest[0], x, k), y: lerp(rest[1], y, k) + b, rot: rot * k, pose, s });
  return { hl: A(-490, -10, -.5, 'open', 1.5, [-430, 420]), hr: A(490, -10, .5, 'open', 1.5, [430, 420]), ll: A(-540, 330, -1.1, 'fist', 1.3, [-340, 760]), lr: A(540, 330, 1.1, 'fist', 1.3, [340, 760]) };
}
// політ Міні-Капітала з тріщини на пульт
function miniFlight(t) {
  const u = seg(t, 158.98, 159.56); if (u <= 0) return null;
  const [sx, sy] = CP(BIG, 40, -190);
  return { x: lerp(sx, PODIUM_MINI.x, eio(u)) + Math.sin(u * Math.PI) * 270, y: lerp(sy, PODIUM_MINI.y, u) - Math.sin(u * Math.PI) * 210, s: lerp(.09, PODIUM_MINI.s, eout(u)), rot: u < 1 ? (1 - eout(u)) * 12.566 : 0, u };
}
// диригент на пульті (o: look, wink, big, adjust)
function maestro(t, o = {}) {
  const p = o.pos || PODIUM_MINI, [h, a] = conduct(t, o.big ?? 1);
  const adj = o.adjust || 0;
  if (!o.pos) { glow(p.x, p.y + 40, 280, '255,236,170', .75); for (let i = 0; i < 12; i++) { const a = t * .7 + i * .5236, r0 = 150 + 20 * pulse(t); line(`M${p.x + Math.cos(a) * r0},${p.y + 40 + Math.sin(a) * r0} L${p.x + Math.cos(a) * (r0 + 60 + (i % 2) * 40)},${p.y + 40 + Math.sin(a) * (r0 + 60 + (i % 2) * 40)}`, 9, 'rgba(255,246,204,.55)'); } }
  miniCap(p.x, p.y - 8 * pulse(t), p.s, t, { armR: h, baton: a, armL: adj > 0 ? [lerp(-290, -110, adj), lerp(250, -230, adj)] : [-290 - 40 * Math.sin((t - DROP) / BEAT * Math.PI), 220 + 60 * Math.cos((t - DROP) / BEAT * Math.PI)],
    poseL: adj > 0 ? 'pinch' : 'open', bendL: adj > 0 ? -1 : 1, look: o.look, wink: o.wink, lid: o.lid, crownRot: o.crownRot ?? Math.sin(t * 7) * .08, brow: o.brow, mood: 'smug', vis: o.vis, tilt: Math.sin((t - DROP) / BEAT * Math.PI) * .08 });
}
function cityInHead(t) {
  ctx.fillStyle = lg(0, -420, 0, -90, '#5fa8d8', '#f6d58a', '#d9704a'); ctx.beginPath(); ctx.ellipse(0, -116, 180, 300, 0, 3.14, 6.283); ctx.fill();
  burst(70, -330, t * .4, 'rgba(255,250,200,.35)', 16); ell(70, -330, 36, 36, '#fff6cc', 6);
  for (let i = 0; i < 9; i++) { const x = -176 + i * 44, h = 70 + rand(i + 3) * 110, up = back(seg(t, 159.6 + i * .04, 160.0 + i * .04)); rect(x - 18, -122 - h * up, 38, h * up + 20, ['#8a5a9e', '#3f8a80', '#c9485a', '#e8a04a'][i % 4], 5); for (let k = 0; k < 3; k++) rect(x - 9, -108 - h * up + k * 28, 18, 14, (Math.floor(t * 4) + i + k) % 3 ? GOLDL : '#5a4a6a', 2); if (i % 3 === 0) { rect(x - 8, -150 - h * up, 16, 30, RED, 4); smoke(x, -160 - h * up, t * 1.3 + i, .36, CREAM, 3); } }
  line('M-180,-104 Q0,-150 180,-104', 30, '#453658'); line('M-180,-104 Q0,-150 180,-104', 4, CREAM, [18, 16]);
  for (let i = 0; i < 7; i++) { const q = frac(t * .34 * (1 + (i % 3) * .3) + i / 7), x = -170 + q * 340, y = -104 - 92 * q * (1 - q); if (i % 3) { ell(x, y - 30, 10, 11, SKIN, 3); rect(x - 9, y - 20, 18, 20, [RED, BLUE, JADE][i % 3], 3, 4); } else { rect(x - 24, y - 26, 48, 20, [GOLD, RED][i % 2], 4, 6); ell(x - 13, y - 4, 7, 7, INK, 0); ell(x + 13, y - 4, 7, 7, INK, 0); } }
}
// корона-мегаполіс відлітає
function skyCity(t, k) {
  if (k <= 0) return;
  const x = 540 + Math.sin(t * 1.7) * 40 * k, y = lerp(BIG.y - 190 * BIG.s, 150, eout(k)) + Math.sin(t * 3) * 14;
  const s = lerp(BIG.s, .74, k);
  for (const sd of [-1, 0, 1]) at(x + sd * 130 * s, y + 20, s, sd * .12, () => path(`M-40,0 Q${Math.sin(t * 29 + sd) * 22},${200 + 50 * Math.sin(t * 17 + sd)} 40,0Z`, '#ff8a2a', 8));
  at(x, y + 190 * s, s, Math.sin(t * 2) * .05 * k, () => crown(t, 4));
  // міністри й вожді вилітають із вікон
  for (let i = 0; i < 10; i++) {
    const u = t - (168.0 + i * .22); if (u < 0 || u > 2.2) continue;
    const sd = i % 2 ? 1 : -1, px = x + sd * (60 + u * (210 + rand(i) * 130)), py = y - 220 * s + rand(i + 2) * 200 - u * 240 + u * u * 200;
    at(px, py, .3 + u * .16, sd * u * 2.4, () => { courtier(0, 200, 1, i % 5, t, { i: i + 1, happy: i % 2, sad: !(i % 2) }); });
    if (i % 3 === 0) wpig(px - sd * 60, py + 60, .28, t, i);
  }
}
// спільна сцена «площа з оркестром»
function hall(t, o) {
  hallSky(t);
  if (o.sky) o.sky();
  farSwarm(t, 22, 11, .8);
  if (o.big) o.big();
  ground3(t, o.crack);
  chasm3(t, o.crack);
  crowd3(t, o.crack, o.clear);
  if (o.debris) debris(t, 158.14);
  if (o.rise > 0) {
    glow(540, 1300, 760, '255,220,130', .6 * (1 - seg(t, 159.2, 160)));
    ctx.save(); ctx.translate(0, (1 - eout(clamp(o.rise))) * 1150);
    orchestra3(o.ot ?? t, { extras: o.extras ?? 1, conductor: o.conductor });
    ctx.restore();
    if (o.rise < 1) for (let i = 0; i < 16; i++) { const q = frac(t * 1.6 + i / 16); ctx.save(); ctx.globalAlpha = .5 * (1 - q); ell(540 + (i - 8) * 130 * (.5 + q), 1120 + (i % 3) * 90 - q * 130, 60 + q * 80, 44 + q * 56, '#e8dcc8', 0); ctx.restore(); }
  }
}
function a5(t) {
  const raise = back(seg(t, 156.18, 156.5)), crack = eout(seg(t, 158.12, 158.9)), rise = seg(t, 158.55, 159.12), m = miniFlight(t);
  const [cx, cy, z, rot] = shots(t, [[156.1, 540, 880, 1.0, -.02, .02], [156.28, 540, 640, 1.2, .03], [156.86, 540, 1180, .92, -.04], [157.55, 430, 1100, 1.06, .06], [158.12, 540, 1130, 1.0, 0], [158.62, 540, 980, .9, .02], [159.45, 540, 800, 1.05, -.02]], .26);
  const sh = t > 158.12 && t < 159.2 ? 14 * (1 - seg(t, 158.9, 159.2)) : 0;
  cam(cx + Math.sin(t * 71) * sh, cy + Math.cos(t * 63) * sh, z, rot, () => {
    hall(t, {
      crack, rise, clear: rise > .2, debris: true, sky: () => flyers3(t),
      big: () => {
        const down = t > 156.86;
        const o = { t, ...BIG, y: BIG.y - 8 * pulse(t), arms: 0, ...lordArms(t, raise), mood: 'smug', brow: 26 * raise, lid: .3, look: [down ? Math.sin(t * 4) * .6 : 0, down ? .9 : 0], nod: 8 * pulse(t) };
        const pop = .38 * back(seg(t, 158.92, 159.16));
        if (pop > 0) capitalOpen(o, pop, null, { lift: 220 }); else capital(o);
        faceCracks(BIG, t, seg(t, 158.55, 158.95) * (pop > 0 ? .5 : 1));
        boom(...CP(BIG, 40, -190), t, 158.98, { kind: 'coin', n: 20, v: 620, s: .8 });
      },
      conductor: () => { if (m && m.u >= 1) maestro(t, { look: [0, -.4] }); },
    });
    if (m && m.u < 1) miniCap(m.x, m.y, m.s, t, { rot: m.rot, armL: [-330, 120], armR: [330, 120], poseR: 'open', mood: 'smug' });
    boom(120, 1150, t, 159.05, { kind: 'mix', n: 18, v: 900, s: 1.1, dur: 1.3 }); boom(960, 1150, t, 159.05, { kind: 'mix', n: 18, v: 900, s: 1.1, dur: 1.3, seed: 6 });
  });
}
// лічильна кімнатка в голові: ще один маленький Капітал рахує гроші
function countRoom(t) {
  const z = lerp(1.5, 1.05, eout(seg(t, 172.25, 173.0))) + .04 * seg(t, 173.0, 174.65);
  cam(540, 980, z, .03 * Math.sin(t * 1.6), () => {
    ctx.fillStyle = rg(540, 800, 40, 1400, '#c8603c', '#6d2430', '#2a0f18'); ctx.fillRect(-500, -500, 2100, 2900);
    // склепіння черепа з цегли та шестерень
    for (let r = 0; r < 4; r++) ell(540, 960, 700 + r * 90, 940 + r * 110, null, 4);
    for (const [x, y, r, d] of [[90, 330, 120, 1], [990, 420, 150, -1], [60, 1180, 90, -1], [1020, 1260, 100, 1], [300, 170, 70, -1], [800, 190, 80, 1]]) gear(x, y, r, 14, d * t * 1.4, BRASS, 7);
    for (const sx of [130, 950]) for (let r = 0; r < 4; r++) { rect(sx - 130, 640 + r * 150, 260, 24, '#5a2f22', 6); for (let k = 0; k < 4; k++) for (let h = 0; h < 2 + ((k + r) % 3); h++) ell(sx - 90 + k * 60, 630 + r * 150 - h * 16, 26, 10, h % 2 ? GOLD : GOLDL, 4); }
    at(540, 250, 1, Math.sin(t * 2.4) * .12, () => { line('M0,-300 V90', 8); path('M-110,190 Q-90,80 0,80 Q90,80 110,190Z', TEAL, 9); ell(0, 196, 46, 30, '#fff6cc', 6); });
    glow(540, 640, 620, '255,224,160', .45);
    for (let i = 0; i < 8; i++) { const x = 250 + i * 84, q = frac(t * .5 + i / 8); if (i % 2) mouse3(x, 1650 + (i % 3) * 60, t, i); else bill(wrapR(i * 170 + t * 90, -100, 1180), 300 + q * 500, .5, q * 3, t * 7 + i); }
    const v = singAt(t), count = Math.sin(t * 15) * 34, wk = eio(seg(t, 173.62, 173.76)) * (1 - seg(t, 174.2, 174.32));
    miniCap(540, 800, .86, t, { noLegs: true, vis: visAt(t) || undefined, look: wk > 0 || t > 173.4 ? [0, 0] : [.2 * Math.sin(t * 6), 1], wink: wk, lid: .34, brow: v * 26, armL: [-260, 520 - Math.max(0, count)], armR: [250, 520 - Math.max(0, -count)], poseL: 'pinch', poseR: 'pinch' });
    // стіл
    path('M150,1330 H930 L990,1420 H90Z', '#8a5a30', 11); rect(90, 1420, 900, 90, '#6b4a33', 11); for (const x of [150, 850]) rect(x, 1508, 80, 420, '#5a2f22', 10);
    for (let k = 0; k < 7; k++) for (let h = 0; h < 2 + (k * 3) % 5; h++) ell(200 + k * 56 + (k > 3 ? 270 : 0), 1340 - h * 18, 30, 11, h % 2 ? GOLD : GOLDL, 4);
    for (let k = 0; k < 5; k++) at(470 + k * 34, 1356, 1, -.4 + k * .16 + .08 * Math.sin(t * 15 + k), () => bill(0, 0, .5, 0, 0));
    const q = frac(t * 1.9); coin(600 + q * 220, 1330 - Math.sin(q * 3.14) * 150, 30, q * 4, t * 9);
  });
}
function mouse3(x, y, t, i) { at(x, y - 10 * Math.abs(Math.sin(t * 9 + i)), .34, 0, () => beast('rat', 0, 0, 1, t, { walk: true, dir: i % 4 === 1 ? 1 : -1, hat: 'cap', i, item: sack })); }

function a6(t) {
  const dive = ein(seg(t, 171.66, 172.3));
  if (t >= 172.25) { countRoom(t); return; }
  const open = lerp(.38, 1, back(seg(t, 159.5, 159.95))), boomK = t >= 163.98 && t < 167.06, fly = seg(t, 167.1, 168.3);
  let [cx, cy, z, rot] = shots(t, [[159.45, 540, 800, 1.05, -.02, .0], [159.62, 540, 500, 1.45, .04], [160.66, 540, 720, 1.12, -.03, .02], [162.6, 540, 640, 1.0, .05], [163.98, 540, 1080, .9, -.08], [165.0, 420, 860, 1.14, .09], [165.94, 640, 980, 1.1, -.07], [167.06, 540, 560, 1.1, .02], [168.0, 540, 560, .9, -.03, .02], [169.77, 540, 500, 1.0, .05], [171.63, 540, 640, 1.0, 0]], .3);
  if (dive > 0) { const [hx, hy] = CP(BIG, 0, -130); cx = lerp(cx, hx, eio(seg(t, 171.66, 171.95))); cy = lerp(cy, hy, eio(seg(t, 171.66, 171.95))); z = lerp(z, 12, dive); }
  const glance = seg(t, 160.6, 160.9) * (1 - seg(t, 162.5, 162.9));
  const sh = boomK ? 16 * Math.exp(-(t - 163.98) * 2.4) : 0;
  cam(cx + Math.sin(t * 67) * sh, cy + Math.cos(t * 59) * sh, z, rot, () => {
    hall(t, {
      crack: 1, rise: 1, clear: true,
      sky: () => { gags(t, { seed: 4, n: 8, s: .44, kinds: ['jetPig', 'billDragon', 'ratUfo', 'frogCoin', 'snailHouse', 'penguinRocket', 'samovarWorks', 'ropeCart'], y0: 60, y1: 900, top: 90 }); if (boomK) beatFireworks(t, 163.9, 167.0, 120, 700); },
      big: () => {
        const arms = lordArms(t, 1);
        if (glance > 0) { arms.ll = { x: -250, y: 620, pose: 'point', rot: -2.5, s: 1.4 }; arms.lr = { x: 270, y: 640, pose: 'thumb', rot: .3, s: 1.4 }; }
        if (t > 171.4) { arms.hl = { x: -340, y: -40, pose: 'grip', rot: .3, s: 1.3 }; arms.hr = { x: 340, y: -40, pose: 'grip', rot: -.3, s: 1.3 }; }
        const o = { t, ...BIG, y: BIG.y - 8 * pulse(t), arms: 0, ...arms, mood: 'smug', brow: 16, lid: glance ? .45 : .24, look: [fly > 0 && t < 171.4 ? Math.sin(t * 2) * .4 : 0, glance ? 1 : fly > 0 && t < 171.4 ? -1 : 0], wink: eio(seg(t, 161.62, 161.76)) * (1 - seg(t, 162.2, 162.34)), winkSide: -1, nod: 8 * pulse(t) };
        capitalOpen(o, open, t >= 171.4 ? tt => { glow(0, -150, 180, '255,224,150', .9); } : cityInHead, { lift: 260, crown: fly <= 0, dx: -40 * fly });
        if (t < 164) boom(...CP(BIG, 0, -200), t, 159.5, { kind: 'mix', n: 12, v: 800, s: .6 });
      },
      conductor: () => maestro(t, { big: boomK ? 1.45 : 1, look: glance ? [.1, -1] : [0, -.2], wink: eio(seg(t, 162.0, 162.12)) * (1 - seg(t, 162.4, 162.52)), lid: glance ? .5 : .3 }),
    });
    skyCity(t, fly);
    if (boomK) for (const [x, y, d] of [[60, 980, 0], [1020, 960, .06], [20, 700, .5], [1060, 740, .55], [540, 1520, 1.0], [80, 300, 1.45], [1000, 340, 1.5], [540, 20, 2.0]]) boom(x, y, t, 163.99 + d, { kind: d % 1 ? 'conf' : 'coin', n: 30, v: 900, s: 1, seed: d * 9 });
    if (boomK) for (let i = 0; i < 8; i++) skyRocket(t, 164.0 + i * .28, i % 2 ? 990 : 90, 1100, [170, 910, 300, 780, 110, 970, 230, 850][i], 220 + (i % 3) * 150, i);
  });
}
