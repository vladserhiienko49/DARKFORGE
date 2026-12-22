// 68.8–83.8: щілина, падіння, монетний двір, стіл накрито

// 1. Щілина: продовження останнього кадру PART 01
function p1(t) {
  if (t < 69.36) {
    const k = ein(seg(t, 68.8, 69.36)), z = lerp(1, 11, k);
    ctx.save(); ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-540, -960); s9(t, barT(28), 68.8); ctx.restore();
    shade(seg(k, .55, 1), '28,18,16'); return;
  }
  tunnel(t);
}
function gearRing(i, t, d) {
  const col = [BRASS, GOLD2, STEEL, '#8a5a30'][i % 4];
  const rr = () => { ctx.beginPath(); ctx.roundRect(-430, -660, 860, 1320, 190); };
  rr(); ctx.lineWidth = 150; ctx.strokeStyle = INK; ctx.stroke(); rr(); ctx.lineWidth = 122; ctx.strokeStyle = col; ctx.stroke(); rr(); ctx.lineWidth = 10; ctx.strokeStyle = GOLDL; ctx.stroke();
  for (const [x, y, k] of [[-430, -520, 1], [430, -300, -1], [-430, 380, -1], [430, 520, 1]]) gear(x, y, 130 + (i % 3) * 20, 12, k * t * 2.4 + i, k > 0 ? BRASS : STEEL, 9);
  // водоспади монет по боках
  for (const sd of [-1, 1]) for (let k = 0; k < 9; k++) { const q = (t * 1.1 + k / 9 + i * .13) % 1; coin(sd * (335 + 16 * Math.sin(k * 2.3 + i)), -600 + q * 1200, 30 + rand(k + i) * 14, q * 6 + k, t * 8 + k); }
  // карнизи: будинки з шестерень і клерки
  rect(-370, 470, 240, 34, '#5a2f22', 8, 8); rect(130, -240, 240, 34, '#5a2f22', 8, 8);
  if (i % 2) { house(-300, 470, 90, 130, '#8a5a9e', RED); house(-190, 470, 80, 90, '#3f8a80', DRED); courtier(250, -240, .42, i % 5, t + i, { i, happy: true, look: -1 }); }
  else { house(190, -240, 90, 120, '#d9704a', '#453658'); house(300, -240, 80, 170, '#c9485a', DRED); courtier(-250, 470, .46, (i + 2) % 5, t + i, { i, bow: .5 * beatPhase(t), look: 1 }); }
  gear(-250, -560, 70, 10, -t * 3, GOLD, 6); gear(280, 620, 90, 11, t * 3, BRASS, 7);
}
function tunnel(t) {
  const u = seg(t, 69.36, 70.72), fly = u * .9 + u * u * .7;
  ctx.fillStyle = rg(540, 900, 40, 1400, '#ffe9b0', '#d9704a', '#5d2440', '#1c1020'); ctx.fillRect(0, 0, W, H);
  cam(540, 960, 1 + .05 * pulse(t), .5 * eio(u) - .12, () => {
    burst(540, 900, t * .5, 'rgba(255,230,170,.16)', 24);
    const N = 7, rings = Array.from({ length: N }, (_, i) => [i, ((i / N - fly) % 1 + 1) % 1]).sort((a, b) => b[1] - a[1]);
    let shown = false;
    const face = () => { shown = true; const s = .13 + .5 * ein(u); glow(540, 900, 900 * s, '255,240,190', .8); capital({ t, x: 540, y: 900, s, arms: 0, body: false, build: 4, mood: 'greed', brow: 14, look: [Math.sin(t * 5) * .5, 0] }); };
    for (const [i, d] of rings) {
      if (!shown && d < .45) face();
      ctx.save(); ctx.globalAlpha = clamp((1 - d) * 3); at(540, 900, .075 / (d + .045) + .02, i * .09 * (i % 2 ? 1 : -1), () => gearRing(i, t, d)); ctx.restore();
    }
    if (!shown) face();
    lensCoins(t, 69.45, 22, 540, 900, .75, 99);
  });
  if (t < 69.5) shade(1 - seg(t, 69.36, 69.5), '28,18,16');
}
// 2. Падіння крізь пласти монет
function strata(t, scroll, x0, w, seed, sp, col) {
  const off = (scroll * sp) % 180;
  for (let i = -1; i < 13; i++) {
    const y = i * 180 - off, id = i + Math.floor(scroll * sp / 180) + seed;
    rect(x0, y, w, 176, col[((id % col.length) + col.length) % col.length], 6);
    for (let k = 0; k < 5; k++) coin(x0 + 24 + rand(id * 7 + k) * (w - 48), y + 30 + rand(id * 3 + k) * 116, 18 + rand(id + k) * 18, rand(k + id), rand(id * 5 + k) * 1.2);
  }
}
function belt(x, y, w, rot, t, seed, k = 1) {
  at(x, y, k, rot, () => {
    rect(-w / 2, 0, w, 80, '#3a3440', 9, 40);
    for (let i = 0; i * 150 < w - 60; i++) gear(-w / 2 + 50 + i * 150, 40, 30, 9, t * 5, STEEL, 4);
    for (let i = 0; i < Math.floor(w / 190); i++) { const px = ((i * 190 + t * 210) % (w - 80) + (w - 80)) % (w - 80) - w / 2 + 40, kind = (i + seed) % 4;
      if (kind === 0) coin(px, -40, 42, 0, t * 4 + i); else if (kind === 1) goldBar(px, -30, .55, 0); else if (kind === 2) wpig(px, -44, .42, t, i); else courtier(px, 0, .3, (i + seed) % 5, t + i, { i, happy: true }); }
  });
}
function p2(t) {
  const u = t - 70.72, sc = u * 1150 + 260 * u * u;
  const [cx0, cy0, cz, cr] = shots(t, [[70.72, 540, 960, 1.04, -.1], [72.1, 540, 1010, .9, .12], [72.63, 540, 880, 1.2, -.16], [73.57, 540, 970, .95, .1]]);
  cam(cx0, cy0, cz * (1 + .02 * pulse(t)), cr + .07 * Math.sin(u * 2.4), () => {
    ctx.fillStyle = lg(0, 0, 0, H, '#f08a8a', '#7a2a6a', '#2b1648', '#1c1020'); ctx.fillRect(-300, -300, 1700, 2500);
    // щілина нагорі
    glow(540, -40, 640, '255,224,160', .85); rect(300, 30, 480, 70, '#fff6cc', 12, 35);
    for (let i = 0; i < 34; i++) { const y = ((rand(i) * 2300 - sc * (.35 + rand(i + 1) * .5)) % 2300 + 2300) % 2300 - 150; line(`M${120 + rand(i + 2) * 840},${y} v${60 + rand(i + 3) * 140}`, 5, 'rgba(255,230,190,.3)'); }
    strata(t, sc, -260, 420, 3, .5, ['#3a2448', '#452a50', '#33203c']); strata(t, sc, 920, 420, 11, .5, ['#3a2448', '#452a50', '#33203c']);
    for (let i = 0; i < 4; i++) { const k = i % 2 ? .62 : .42, y = (((i * 690 - sc * k) % 2760) + 2760) % 2760 - 420; belt(i % 2 ? 760 : 320, y, 560, (i % 2 ? -1 : 1) * .2, t, i, k + .2); }
    strata(t, sc, -200, 290, 21, 1, ['#8a5a30', '#6b4a33', '#9a6a2a']); strata(t, sc, 990, 290, 33, 1, ['#8a5a30', '#6b4a33', '#9a6a2a']);
    // скелет динозавра з монетою (лівий пласт)
    const dy = 1000 - (t - 71.95) * 700, slap = 72.15, hurt = t > slap;
    if (dy > -500 && dy < 2300) at(170, dy, 1, 0, () => {
      ell(0, 40, 230, 250, '#2a1c28', 9);
      for (let i = 0; i < 6; i++) line(`M-70,${-20 + i * 34} q90,${-24} 130,${34 - i * 2}`, 17, '#e8dcc0');
      line('M-70,-40 Q-100,90 -60,200 Q-20,270 70,250', 24, '#e8dcc0'); line('M-70,-40 Q-60,-130 10,-150', 24, '#e8dcc0');
      at(40 + (hurt ? -20 : 0), -170, 1, hurt ? -.3 : .1, () => { path('M-60,-40 Q60,-90 130,-10 L60,6 L130,30 Q40,70 -50,30Z', '#e8dcc0', 8); ell(-4, -20, 22, 22, INK, 0); if (hurt) line('M-18,-34 l28,28 M10,-34 l-28,28', 6, '#e8dcc0'); else ell(2, -24, 6, 6, GOLDL, 0); for (let i = 0; i < 5; i++) path(`M${40 + i * 17},6 l8,18 8,-18Z`, '#fff6e4', 3); });
      const reach = hurt ? 1 - seg(t, slap, slap + .2) : eio(seg(t, 71.5, slap));
      line(`M20,60 L${80 + reach * 110},${90 + reach * 10} L${110 + reach * 190},${60 - reach * 10}`, 20, '#e8dcc0');
      for (let k = -1; k < 2; k++) line(`M${110 + reach * 190},${60 - reach * 10} l34,${k * 24}`, 9, '#e8dcc0');
      coin(-20, 120, 26, 0, t * 3); if (hurt) { dizzy(40, -250, t, 70); }
    });
    // сейф із павуком-бухгалтером
    const sy = 1000 - (t - 72.3) * 850;
    if (sy > -400 && sy < 2300) at(900, sy, 1, -.1, () => {
      rect(-140, -140, 280, 290, lg(-140, -140, 140, 150, STEEL, STEELD), 11, 24); ell(10, 20, 74, 74, '#3a3440', 9); gear(10, 20, 44, 10, t * 3, BRASS);
      line('M-60,-140 V-330', 4, CREAM); at(-60, -200 + Math.sin(t * 5) * 14, 1, 0, () => { for (const sd of [-1, 1]) for (let i = 0; i < 4; i++) line(`M${sd * 30},${-10 + i * 12} q${sd * 46},${-40 + i * 14} ${sd * 74},${-6 + i * 22 + Math.sin(t * 9 + i) * 8}`, 8); ell(0, 0, 46, 40, '#2b2233', 7); for (const sd of [-1, 1]) { ell(sd * 17, -8, 17, 17, 'rgba(180,230,255,.6)', 5); ell(sd * 17, -8, 6, 6, INK, 0); } line('M-4,-8 h8', 5); path('M-44,-30 q44,-30 88,0 l14,6 -116,0Z', JADE, 5); });
    });
    // затонула яхта
    const yy = 900 - (t - 73.5) * 1000; if (yy > -300 && yy < 2200) at(930, yy, 1.1, -.5, () => { path('M-200,0 H180 Q200,80 90,100 H-130Z', CREAM, 9); line('M-190,20 H186', 14, RED); line('M-20,0 V-240', 12); path('M-20,-230 L130,-40 H-20Z', '#d9d4c8', 7); for (let i = 0; i < 4; i++) ell(-120 + i * 60, 56, 15, 15, BLUE, 5); });
    // Капітал падає, хапає монети чотирма руками; корона-місто злітає і він її ловить
    const sway = Math.sin(u * 3.1), fly = seg(t, 70.95, 72.05), air = Math.sin(clamp(fly) * Math.PI), grab = (p) => .5 + .5 * Math.sin(t * 9 + p);
    const c = { x: 540 + sway * 34, y: 850 + Math.sin(u * 2.2) * 60 + lerp(-520, 0, eout(seg(t, 70.72, 71.15))), s: .58 };
    const H4 = [[-1, 'hl', 440, 60], [1, 'hr', 440, 60], [-1, 'll', 440, 700], [1, 'lr', 440, 700]], gs = {};
    H4.forEach(([sd, key, x, y], i) => gs[key] = { x: sd * (x - 90 * grab(i * 1.7)), y: y - 80 * grab(i * 1.7 + 1), pose: grab(i * 1.7) > .5 ? 'grip' : 'open', rot: sd * .4, s: 1.25 });
    if (air > .05) gs.hr = { x: 300, y: lerp(60, -330, air), pose: 'pinch', rot: -.3, s: 1.3, cx: 560, cy: 160 };
    capital({ t, ...c, rot: sway * .1, build: air > .03 ? .0001 : 4, ...gs, mood: t > 73 ? 'greed' : 'smug', brow: 40 * air, look: air > .1 ? [.3, -1] : [Math.sin(t * 4), .4], lid: .1, spread: 30 * air });
    if (air > .03) at(c.x + 110 * air, c.y - 420 * c.s * air, c.s, Math.sin(fly * 7) * .35, () => crown(t, 4));
    for (const [i, key] of ['hl', 'hr', 'll', 'lr'].entries()) if (grab(i * 1.7) > .5) { const [x, y] = CP(c, gs[key].x, gs[key].y - 70); coin(x, y, 34, sway, t * 6 + i); }
    for (let i = 0; i < 24; i++) { const y = ((rand(i + 8) * 2300 - sc * (.2 + rand(i) * .4)) % 2300 + 2300) % 2300 - 150; (i % 3 ? coin : (a, b, r, rot, sp) => bill(a, b, .5, rot, sp))(120 + rand(i + 3) * 840, y, 20 + rand(i + 5) * 26, i + t, t * 7 + i); }
    // Робітник на крилатій свинці — тікає вгору, у щілину
    const wk = seg(t, 72.45, 73.9);
    if (wk > 0 && wk < 1) { const wx = lerp(190, 540, ein(seg(wk, .45, 1))) + Math.sin(wk * 9) * 30, wy = lerp(2050, 40, wk), ws = lerp(1, .42, wk);
      at(wx, wy, ws, -.12, () => { wpig(0, 110, 1.5, t, 1); worker({ t, x: -10, y: -130, s: .42, mouth: 'grin', open: .5, brow: 24, look: [-.6, .4], legs: t * 14, arms: [{ h: [-440, -60 + 60 * Math.sin(t * 14)], pose: 'open' }, { h: [380, 560], pose: 'grip' }] }); });
      for (let i = 0; i < 5; i++) star(wx + 40 * Math.sin(i * 3), wy + 180 * ws + i * 60, 14 - i * 2, CREAM, t * 5 + i); }
    speedLines(.35 * seg(t, 73.6, 74.4));
  });
}
// 3. Монетний двір: прес карбує його обличчя
function medal(x, y, r, t, rot = 0) {
  at(x, y, 1, rot, () => {
    ell(0, 0, r, r, rg(-r * .4, -r * .4, r * .1, r * 1.4, GOLDL, GOLD, GOLD2), Math.max(4, r * .08));
    ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r * .86, 0, 7); ctx.clip(); capital({ t: 0, x: 0, y: r * .12, s: r / 440, body: false, build: 1, mood: 'smug' }); ctx.restore();
    ell(0, 0, r * .86, r * .86, null, Math.max(3, r * .06));
  });
}
const STAMPS = [75.00, 75.48, 75.96, 76.43, 77.38, 77.86];
function mintItem(i, x, t, hit1, hit2) {
  const done = t >= hit1;
  if (i === 0) { if (done) medal(x, 1330, 120, t); else coin(x, 1330, 120, 0); }
  else if (i === 1) { cow(x, 1310, .9, 0, t); if (done) medal(x - 20, 1292, 82, t); }
  else if (i === 2) { house(x, 1440, 270, 210, '#e8a04a', RED); if (done) medal(x, 1330, 96, t); }
  else if (i === 3) { cat(x, 1340, .95, t); if (done) medal(x - 8, 1340, 74, t); }
  else { ell(x, 1290, 190, 190, rg(x - 60, 1230, 20, 300, '#fdf6e0', '#cfc6b2', '#8a8078'), 11); for (const [a, b, r] of [[-110, -60, 34], [96, -90, 26], [110, 70, 40], [-70, 110, 22]]) ell(x + a, 1290 + b, r, r, '#b3a998', 6); if (done) medal(x - 52, 1260, 108, t, -.2); if (t >= hit2) medal(x + 62, 1330, 108, t, .2); }
}
function p3(t) {
  const u = t - 74.53, up = ein(seg(t, 78.02, 78.34));
  let punch = 0; for (const h of STAMPS) punch += .05 * hit(t, h, 8);
  const [mx0, my0, mz, mr] = shots(t, [[74.53, 540, 960, 1, 0], [75.48, 480, 1180, 1.3, -.09], [76.43, 640, 640, 1.2, .08], [76.95, 540, 960, .94, 0], [77.38, 540, 1240, 1.38, .1], [77.86, 540, 940, 1.04, -.03]], .2);
  cam(mx0 + 16 * Math.sin(u * 1.4), my0 - up * 300, mz * (1 + punch), mr + .012 * Math.sin(u * 2), () => {
    skyBg('#2b1648', '#5d3a50', '#9a5328', '#6b4a33'); burst(540, 560, t * .12, 'rgba(255,190,90,.14)', 24); halftone(-500, -500, 2100, 2900);
    for (const [x, y, r, d] of [[60, 300, 170, 1], [1030, 250, 140, -1], [1000, 930, 110, 1], [60, 1010, 130, -1]]) gear(x, y, r, 18, d * t * .9, d > 0 ? BRASS : STEEL, 8);
    for (const x of [40, 960]) { rect(x, -200, 90, 1700, lg(x, 0, x + 90, 0, '#5b6870', '#9aa7ad', '#3a4248'), 8); rivets(Array.from({ length: 14 }, (_, i) => [x + 45, -100 + i * 120]), 10); }
    for (const [y, dir, i] of [[300, 1, 0], [640, -1, 2]]) belt(540, y, 1500, dir * .04, t * dir, i, .62);
    for (let i = 0; i < 6; i++) { let j = 0; for (const h of STAMPS) j = Math.max(j, hit(t, h + .02 * i, 7)); courtier(150 + (i % 3) * 70 + (i > 2 ? 640 : 0), 1020 - (i % 3) * 34 - j * 90, .34, i % 5, t + i, { i, look: i > 2 ? -1 : 1, happy: j > .3 }); }
    // конвеєр
    rect(-300, 1450, 1700, 110, '#3a3440', 10, 55);
    for (let i = 0; i < 9; i++) gear(-160 + i * 180, 1505, 40, 9, -t * 5, STEEL, 5);
    for (let i = 0; i < 24; i++) line(`M${((i * 90 - t * 190) % 2160 + 2160) % 2160 - 400},1452 v22`, 8, '#8a8078');
    // речі: кожна стає під прес на свій удар
    const hits = [75.00, 75.48, 75.96, 76.43, 77.38];
    hits.forEach((h, i) => {
      const inK = eio(seg(t, h - .36, h - .08)), out = eio(seg(t, i < 4 ? hits[i] + .14 : 78.05, i < 4 ? Math.min(hits[i + 1] - .1, hits[i] + .42) : 78.34));
      const x = lerp(lerp(1500, 540, inK), -480, out);
      if (inK > 0 && out < 1) mintItem(i, x, t, h, 77.86);
    });
    // прес: поршень униз точно в долю
    let drop = 0; for (const h of STAMPS) drop = Math.max(drop, t < h ? ein(seg(t, h - .14, h)) : 1 - eout(seg(t, h + .02, h + .2)));
    const py = lerp(975, 1215, drop);
    rect(500, 880, 80, py - 880, lg(500, 0, 580, 0, '#5b6870', '#d9e0e4', '#5b6870'), 8);
    rect(400, py, 280, 84, lg(0, py, 0, py + 84, GOLDL, BRASS, GOLD2), 10, 18); rivets([[430, py + 24], [650, py + 24], [430, py + 60], [650, py + 60]], 9);
    for (const h of STAMPS) boom(540, 1450, t, h, { kind: 'conf', n: 12, v: 560, s: .35, dur: .35 });
    // Капітал-контролер якості стоїть на машині
    const n = STAMPS.filter(h => t >= h).length, last = STAMPS[n - 1] || 0, nod = hit(t, last, 6);
    const verdict = n % 3;                 // кивок, «фе», великий палець
    const hr = n === 0 ? { x: 430, y: 120, pose: 'point', rot: .5 } : verdict === 0 ? { x: 420, y: 40, pose: 'thumb', rot: .1, flip: -1 } : verdict === 2 ? { x: 450, y: 180, pose: 'open', rot: 1.2 + .4 * Math.sin(t * 16) } : { x: 400, y: 200, pose: 'pinch', rot: .2 };
    const c = { x: 540, y: 560 - 8 * pulse(t) - up * 900, s: .6 };
    capital({ t, ...c, hr: { ...hr, s: 1.4 }, hl: { x: -430, y: 180, pose: 'fist', rot: -.3, s: 1.3 }, arms: 0, mood: verdict === 2 ? 'angry' : 'smug', lid: verdict === 2 ? .6 : .2, brow: 26 * nod, nod: 26 * nod, look: [0, .9], tilt: verdict === 2 ? -.07 : .03 });
    rect(250, 790, 580, 130, lg(0, 790, 0, 920, BRASS, GOLD2), 11, 26); rivets([[290, 822], [790, 822], [290, 888], [790, 888]], 11);
    gauge(380, 855, 44, pulse(t)); gauge(700, 855, 44, .3 + .5 * nod); gear(540, 855, 40, 10, t * 4, STEEL);
    boom(540, 1200, t, 78.3, { kind: 'mix', n: 26, v: 900 });
    speedLines(up);
  });
}
// 4. Стіл накрито: ще все всередині великої свинки
function cityPlate(x, y, s, t) {
  at(x, y, s, 0, () => {
    ell(0, 40, 360, 96, '#f8f1e2', 10); ell(0, 36, 280, 68, '#e8ddc6', 5); for (let i = 0; i < 24; i++) ell(Math.cos(i * .262) * 322, 40 + Math.sin(i * .262) * 82, 9, 6, '#3d6fb0', 2);
    for (let i = 0; i < 9; i++) { const bx = -220 + i * 55, h = 70 + rand(i + 2) * 130 - Math.abs(i - 4) * 6, by = 40 + (i % 2) * 24; rect(bx - 24, by - h, 48, h, ['#8a5a9e', '#3f8a80', '#d9704a', '#5d3a50'][i % 4], 5); if (i % 3 === 1) path(`M${bx - 24},${by - h} l24,-38 24,38Z`, RED, 5); ctx.fillStyle = GOLDL; for (let yy = by - h + 12; yy < by - 10; yy += 24) ctx.fillRect(bx - 10, yy, 8, 11), ctx.fillRect(bx + 4, yy, 8, 11); }
    for (let i = 0; i < 12; i++) { const px = ((rand(i) * 520 + t * 90 * (i % 2 ? 1 : -1)) % 520 + 520) % 520 - 260; ell(px, 70 + (i % 3) * 12 - 8 * Math.abs(Math.sin(t * 14 + i)), 6, 8, INK, 0); }
  });
}
function p4(t) {
  const pull = eio(seg(t, 78.34, 80.6)), snap = back(seg(t, 82.15, 82.45)), point = seg(t, 83.55, 83.8);
  const z = lerp(1.5, 1, pull) + .1 * snap + .12 * eio(point);
  const [bx, by, bz, br] = shots(t, [[78.34, 540, 760, 1.55, .06], [79.3, 540, 990, .98, -.04], [80.25, 640, 1180, 1.34, -.08], [81.2, 470, 830, 1.22, .07], [82.15, 540, 900, 1.1, 0], [83.3, 520, 1090, 1.2, 0]], .3);
  cam(bx, by, bz * (1 + .012 * pulse(t)), br + .012 * Math.sin((t - 78.34) * 1.3), () => {
    skyBg('#3f7ab0', '#7fc0d8', '#f6c98a', '#f08a8a'); halftone(-500, -500, 2100, 2900);
    // «сонце» — щілина скарбнички, і ледь помітний порцеляновий шов
    glow(830, 320, 330, '255,240,190', .9); ell(830, 320, 120, 120, '#fff6cc', 8); rect(766, 306, 128, 28, INK, 0, 14);
    line('M-200,430 C120,120 420,40 560,120 C700,200 860,30 1300,150', 5, 'rgba(255,255,255,.45)'); line('M-200,444 C120,134 420,54 560,134 C700,214 860,44 1300,164', 3, 'rgba(90,70,90,.22)');
    for (let i = 0; i < 6; i++) cloud(((rand(i) * 1500 + t * (20 + i * 6)) % 1500) - 200, 160 + rand(i + 3) * 620, .5 + rand(i + 1) * .5);
    for (let i = 0; i < 5; i++) wpig(((rand(i + 2) * 1500 - t * 90) % 1500 + 1500) % 1500 - 200, 240 + rand(i + 7) * 500, .28, t, i);
    skyline(1330, t, t * 6, 17, '#8a6a9a', '#a07aa8', 120, 380, 100);
    const rise = eio(seg(t, 82.15, 82.55)), tooth = seg(t, 81.2, 81.55), chew = beatPhase(t);
    const c = { x: 540, y: 720 - 12 * pulse(t) * seg(t, 82.15, 82.2), s: .7 };
    const sharp = t < 82.15 ? Math.sin(t * Math.PI / BEAT * 2) * 40 : 0;
    const fork = (x, y) => at(x, y - 40, .8, -.12, () => { rect(-20, -60, 40, 190, STEEL, 9, 18); path('M-66,-200 V-100 Q-66,-50 0,-50 Q66,-50 66,-100 V-200 H42 V-116 H21 V-200 H-3 V-116 H-22 V-200 H-44 V-116 H-66Z', STEEL, 9); });
    const knife = (x, y) => at(x, y - 40, .8, .12, () => { rect(-20, 0, 40, 130, HAIRD, 8, 14); path('M-24,0 V-220 Q50,-170 26,0Z', lg(-20, -100, 30, -100, '#fff', STEEL), 9); });
    let hl = { x: lerp(-190 + sharp, -430, rise), y: lerp(170, -20, rise), pose: 'grip', rot: -.15, s: 1.3, item: fork }, hr = { x: lerp(190 - sharp, 430, rise), y: lerp(170, -20, rise), pose: 'grip', rot: .15, s: 1.3, item: knife };
    if (tooth > 0 && t < 82.15) hr = { x: lerp(400, 150, eio(tooth)), y: lerp(60, 250, eio(tooth)), pose: 'pinch', rot: -1, s: 1.3, item: (x, y) => { line(`M${x - 50},${y - 80} L${x - 190},${y - 30}`, 9, '#c8955a'); path(`M${x - 50},${y - 80} l56,-10 -20,44Z`, '#fff', 5); } };
    if (t >= 83.5) hr = { x: lerp(430, 130, eio(point)), y: lerp(-20, 420, eio(point)), pose: 'point', rot: lerp(.15, -1.2, eio(point)), s: 1.5 };
    capital({ t, ...c, hl, hr, arms: 0, mood: t > 82.15 ? 'greed' : 'smug', lid: .15, brow: 30 * snap, look: [Math.sin(t * 2) * .6, t < 83.5 ? .9 : 0], sing: 0, vis: t < 83.6 ? { o: (t > 80.9 ? .2 + .14 * Math.sin(t * 11) : 0), w: 1.2, teeth: 2 } : undefined, nod: 8 * pulse(t) });
    // серветка
    path('M448,900 Q540,940 632,900 L604,1066 Q540,1120 478,1066Z', '#fdf6e6', 8); line('M480,930 q60,30 122,0 M496,1040 q44,22 88,0', 4, '#d9b98c');
    // стіл зі скатертиною-картою
    path('M-200,1190 Q540,1120 1280,1190 L1340,2100 H-260Z', '#e8d8b0', 11);
    ctx.save(); ctx.clip(new Path2D('M-200,1190 Q540,1120 1280,1190 L1340,2100 H-260Z'));
    for (const [x, y, k, col] of [[60, 1360, 1.5, '#8fbf78'], [960, 1300, 1.2, '#d9a86a'], [820, 1640, 1.8, '#8fbf78'], [220, 1700, 1.4, '#c88a9a'], [520, 1900, 1.3, '#d9a86a']]) at(x, y, k, 0, () => path('M-80,-30 C-40,-90 30,-60 60,-70 C100,-40 60,0 80,30 C50,80 20,40 -10,70 C-50,60 -40,20 -70,20Z', col, 3));
    for (let x = -200; x < 1300; x += 170) line(`M${x},1140 L${x * 1.3 - 160},2100`, 3, 'rgba(90,60,40,.3)', [14, 12]);
    for (let y = 1280; y < 2100; y += 150) line(`M-200,${y} Q540,${y - 60} 1280,${y}`, 3, 'rgba(90,60,40,.3)', [14, 12]);
    ctx.restore();
    cityPlate(540, 1300, 1, t);
    // крани-виделки знімають квартали з тарілки
    for (const [sd, i, t0] of [[-1, 0, 79.1], [1, 1, 80.5], [-1, 2, 81.7]]) {
      const q = seg(t, t0, t0 + 1.7); if (q <= 0) continue;
      const down = eio(seg(q, 0, .35)), lift = eio(seg(q, .45, 1)), x = 540 + sd * (200 + lift * 250), y = lerp(-200, 1235, down) - lift * 460, ax = 540 + sd * 700;
      line(`M${ax},1750 V180 L${x},120`, 40); line(`M${ax},1750 V180 L${x},120`, 24, GOLD); for (let k = 0; k < 9; k++) line(`M${lerp(ax, x, k / 9)},${180 - k * 7} l${(x - ax) / 9},18`, 6);
      line(`M${x},122 V${y - 190}`, 7);
      at(x, y, 1, Math.sin(t * 5 + i) * .08, () => { rect(-18, -200, 36, 120, STEEL, 8, 12); path('M-66,-90 H66 L60,40 H38 L34,-42 H16 L12,40 H-12 L-16,-42 H-34 L-38,40 H-60Z', STEEL, 8); if (q > .42) tower(0, 150, .8, .06 * Math.sin(t * 7)); });
    }
    // мешканці тікають на повітряних кульках
    for (let i = 0; i < 9; i++) { const q = seg(t, 79.4 + i * .42, 83.4 + i * .42); if (q > 0 && q < 1) { const sd = i % 2 ? 1 : -1; balloon(lerp(540 + sd * (60 + (i * 47) % 200), 540 + sd * (400 + (i * 31) % 90), eout(clamp(q * 2.4))), lerp(1270, -200, ein(q * .8 + .2 * q * q)) - 60 * q, .46 + .4 * q, t, i); } }
    // мер виходить із білим прапором; прапор стає зубочисткою
    const mk = eout(seg(t, 80.1, 80.8));
    if (mk > 0 && t < 83.8) { const mx = lerp(540, 800, mk), my = lerp(1330, 1420, mk);
      courtier(mx, my, .5, 3, t, { i: 0, sad: true, look: -1 });
      if (t < 81.2) { const wave = Math.sin(t * 12) * .15; at(mx - 30, my - 130, 1, -.2 + wave, () => { line('M0,0 V-150', 9, '#c8955a'); path(`M0,-150 q44,${-14 + wave * 60} 92,0 v60 q-46,${14} -92,0Z`, '#fff', 6); }); } }
    for (let i = 0; i < 14; i++) coin(((rand(i + 30) * 1300) % 1300) - 100, 1560 + rand(i + 33) * 300, 22, rand(i), rand(i + 5));
  });
}
