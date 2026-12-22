// 53.575–68.800: приспів — грошовий сад і велет-Капітал, далі рій крилатих скарбничок
function firework(t, t0, x, y, seed) {
  const k = seg(t, t0, t0 + 1.1); if (k <= 0 || k >= 1) return;
  ctx.save(); ctx.globalAlpha = 1 - k * k;
  for (let i = 0; i < 26; i++) { const a = i * .2417 + seed, r = eout(k) * (240 + (i % 3) * 70); const px = x + Math.cos(a) * r, py = y + Math.sin(a) * r + k * k * 180; line(`M${x + Math.cos(a) * r * .7},${y + Math.sin(a) * r * .7 + k * k * 120} L${px},${py}`, 7, [GOLDL, PINK, '#9fe0d0'][i % 3]); if (i % 2) coin(px, py, 20, 0, k * 14 + i); }
  ctx.restore();
}
function garden(t, t0, baseY, n, seed, scale) {
  for (let i = 0; i < n; i++) {
    const grow = back(seg(t, t0 + rand(i + seed) * BAR, t0 + rand(i + seed) * BAR + .5));
    if (grow <= 0) continue;
    const x = -60 + i * (1200 / (n - 1)) + (rand(i + seed + 1) - .5) * 60, h = (120 + rand(i + seed + 2) * 260) * scale;
    moneyFlower(x + Math.sin(t * 2 + i) * 14, baseY - h * grow, (52 + rand(i + seed + 3) * 44) * scale * grow, [RED, GOLD, PINK, '#8a4a9e', '#e85a34', '#3f9ad0'][(i + seed) % 6], t, i + seed, h * grow + 60);
  }
}
function s8(t, t0, t1) {
  const u = t - t0, k = eio(seg(t, t0, barT(26))), close = t >= barT(26);
  const rise = eout(seg(t, t0, barT(25) + BEAT * 2)), v = singAt(t);
  const z = close ? lerp(1.5, 1.28, seg(t, barT(26), t1)) : lerp(1.32, .93, k);
  const cy = close ? lerp(880, 940, seg(t, barT(26), t1)) : lerp(1280, 940, k);
  const rot = close ? lerp(.06, -.04, seg(t, barT(26), t1)) : lerp(-.08, .02, k);
  cam(540, cy, z * (1 + .022 * pulse(t)), rot, () => {
    skyBg('#1c1648', '#7a2a6a', '#e8578a', '#f6b25a'); burst(540, 900, t * .16, 'rgba(255,220,140,.22)', 30); halftone(-500, -500, 2100, 2900);
    for (let i = 0; i < 40; i++) star(rand(i) * 1300 - 110, rand(i + 50) * 800 - 100, 7 + 7 * Math.abs(Math.sin(t * 3 + i)), CREAM, t + i, 4);
    circus(t, { seed: 1, n: 8, y0: 120, y1: 1300, s: .46, speed: 1.4, tumble: true });
    for (let i = 0; i < 6; i++) firework(t, t0 + i * BEAT * 3, 140 + rand(i + 20) * 800, 200 + rand(i + 31) * 560, i);
    plane(((u * 320) % 1900) - 400, 420, .75, .1); plane(1450 - ((u * 250) % 1900), 250, .55, -.12, JADE); zeppelin(890 - u * 26, 560, .55, t);
    skyline(1560, t, u * 20, 31, '#4a2a5a', '#5d3a6a', 220, 620, 112);
    garden(t, t0, 1690, 9, 3, 1.15);
    const sway = Math.sin((t - DROP) / BAR * Math.PI);
    const y = lerp(2500, 930, rise) + 16 * pulse(t);
    const beat = Math.floor((t - DROP) / BEAT), pose = back(clamp(beatPhase(t) * 1.5 + (beat % 2)));
    const G = [[[-520, -60, 'open', -.55], [520, -60, 'open', .55]], [[-420, 250, 'fist', -.3], [500, -90, 'point', .15]], [[-500, -90, 'point', -.15], [420, 250, 'thumb', .2]], [[-530, 90, 'open', -1], [530, 90, 'open', 1]]][Math.floor(beat / 2) % 4];
    const g = (a, sx) => ({ x: lerp(sx * 380, a[0], pose), y: lerp(240, a[1], pose), pose: a[2], rot: a[3], s: 1.35, flip: a[2] === 'thumb' ? -sx : sx });
    pig(590 + sway * 20, y + 870 - 60 * Math.abs(Math.sin((t - barT(27)) * 14)) * hit(t, barT(27), 2.5), .9, t, { walk: t * 7, rot: .12 * hit(t, barT(27), 3) * Math.sin((t - barT(27)) * 15) });
    capital({ t, x: 540 + sway * 24, y: y - 40 * Math.abs(sway), s: .84, sing: v, hl: g(G[0], -1), hr: g(G[1], 1), mood: 'sing', lid: v > .6 ? .55 : .2, brow: v * 24 + 8 * pulse(t), tilt: sway * .09, nod: 16 * v, spread: 20 * pulse(t), fan: .09 * sway, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.3) });
    garden(t, t0 + BEAT * 2, 2060, 8, 11, .9);
    // Робітник: один кульбіт по дузі над квітами
    const w0 = barT(25) - BEAT, k2 = seg(t, w0, w0 + BEAT * 4);
    if (k2 > 0 && k2 < 1) at(lerp(-200, 1300, k2), 340 - Math.sin(k2 * Math.PI) * 170, 1, k2 * Math.PI * 4, () => worker({ t, x: 0, y: 0, s: .18, mouth: 'o', open: .7, brow: 30, hat: 170 * Math.sin(k2 * Math.PI), legs: t * 18, arms: [{ h: [-420, -170], pose: 'open' }, { h: [420, -170], pose: 'open' }] }));
    boom(60, 420, t, w0, { kind: 'conf', n: 24, v: 620 });
    const flyAt = barT(27);
    for (let i = 0; i < 4; i++) skyRocket(t, barT(24) + BEAT * (i * 3 + 1), 540 + (i % 2 ? 130 : -130), y - 420, i % 2 ? 930 : 150, 180 + i * 90, i + 2);
    for (const [bt, x, by] of [[barT(25) + BEAT * 2, 1000, 1350], [barT(26), 80, 1400], [flyAt, 1040, 1450], [flyAt, 40, 1350]]) boom(x, by, t, bt, { kind: 'mix', n: 20, v: 650 });
    for (let i = 0; i < 26; i++) { const q = (u * .28 + rand(i + 2)) % 1; bill((i % 2 ? 930 : -60) + rand(i + 9) * 210 + Math.sin(u * 2 + i) * 30, -250 + q * 2300, .42 + rand(i) * .3, q * 8 + i, q * 14 + i); }
  });
}
function s9(t, t0, t1) {
  const u = t - t0, k = eio(seg(t, t0, barT(30))), end = ein(seg(t, t1 - 1.25, t1 - .06)), v = singAt(t);
  cam(540, lerp(1040, 900, k), lerp(1.2, 1.0, k) * (1 + .016 * pulse(t)), lerp(.07, -.045, eio(seg(t, t0, t1))), () => {
    skyBg('#123a6a', '#2b8a9a', '#f6c06a', '#f08a8a'); burst(540, 640, -t * .13, 'rgba(255,240,190,.24)', 30); halftone(-500, -500, 2100, 2900);
    ell(540, 640, 300, 300, rg(540, 640, 30, 310, '#fff6cc', GOLD), 9); ell(540, 640, 338, 338, null, 7); for (let i = 0; i < 20; i++) { const a = t * .5 + i * .314; coin(540 + Math.cos(a) * 390, 640 + Math.sin(a) * 390, 28, 0, t * 4 + i); }
    for (let i = 0; i < 9; i++) cloud(((rand(i) * 1500 - u * (30 + i * 9)) % 1500 + 1500) % 1500 - 210, 250 + rand(i + 4) * 1200, .55 + rand(i) * .6);
    circus(t, { seed: 5, n: 7, y0: 150, y1: 1500, s: .42, speed: 1.5, tumble: true });
    // далекі рої
    for (let i = 0; i < 16; i++) { const q = (u * (.07 + rand(i) * .05) + rand(i + 3)) % 1; wpig(rand(i + 6) * 1200 - 60 + Math.sin(u * 2 + i) * 50, 2100 - q * 2400, .3 + rand(i + 1) * .2, t, i, Math.sin(u + i) * .2); }
    for (let i = 0; i < 4; i++) { const a = u * .7 + i * 1.571; koi(540 + Math.cos(a) * 460, 900 + Math.sin(a) * 620, .72, t, i, a + Math.PI / 2); }
    skyline(1800, t, -u * 24, 41, '#2b4a6a', '#3a5a7a', 140, 420, 112);
    for (let i = 0; i < 4; i++) skyRocket(t, barT(28) + BEAT * (i * 4 + 1), 300 + i * 160, 1500, 140 + ((i * 431) % 800), 250 + (i % 2) * 220, i + 7);
    // Капітал — головний, диригує цирком
    const sway = Math.sin((t - DROP) / BAR * Math.PI), beat = Math.floor((t - DROP) / BEAT), pose = back(clamp(beatPhase(t) * 1.6));
    const up = beat % 2 ? 1 : 0;
    pig(580, 1920, .86, t, { walk: t * 6 });
    capital({ t, x: 540 + sway * 24, y: 1060 + 14 * pulse(t), s: .8, sing: v, mood: beat % 8 === 7 ? 'greed' : 'sing', lid: v > .6 ? .55 : .2, brow: v * 24 + 14 * pulse(t),
      hl: { x: -500, y: up ? lerp(200, -110, pose) : lerp(-110, 200, pose), pose: up ? 'point' : 'open', rot: -.4, s: 1.35 }, hr: { x: 500, y: up ? lerp(-110, 200, pose) : lerp(200, -110, pose), pose: up ? 'open' : 'point', rot: .4, s: 1.35 },
      look: [sway, -.3], tilt: sway * .1, nod: 16 * v, spread: 20 * barPulse(t, 3), fan: .08 * sway, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.3) });
    // Робітник пролітає на крилатій скарбничці один раз
    const wk = seg(t, barT(29), barT(29) + BAR * 1.1);
    if (wk > 0 && wk < 1) { const wx = lerp(-250, 1330, wk), wy = 330 - Math.sin(wk * Math.PI * 2) * 130, loop = eio(seg(wk, .3, .7)) * Math.PI * 2;
      at(wx, wy, .7, loop, () => { wpig(0, 90, 1.5, t, 1); worker({ t, x: -20, y: -130, s: .4, mouth: 'o', open: .7, brow: 40, hat: 80 + 30 * Math.sin(t * 9), arms: false, legs: t * 14 }); }); }
    // дві свинки таранять одна одну й сиплють монетами
    for (const [bt, x, y] of [[barT(28) + BEAT * 3, 90, 1500], [barT(29) + BEAT * 2, 940, 260], [barT(30) + BEAT * 2, 140, 300], [barT(31) + BEAT, 980, 1520]]) {
      const q = seg(t, bt - .7, bt); if (q > 0 && q < 1) for (const sd of [-1, 1]) wpig(x + (sd > 0 ? (x < 540 ? -1 : 1) * (1 - ein(q)) * 600 : 0), y + (sd < 0 ? (y < 900 ? -1 : 1) * (1 - ein(q)) * 600 : 0), .75, t, sd, sd * (1 - q) * 1.5);
      boom(x, y, t, bt, { kind: 'coin', n: 34, v: 950, s: 1.15 });
    }
    // кої вистрибує й ковтає свинку
    const kq = seg(t, barT(30), barT(30) + BAR), eat = barT(30) + BAR * .5;
    if (kq > 0 && kq < 1) { const x = lerp(-300, 1350, kq), y = 520 - Math.sin(kq * Math.PI) * 340; if (t < eat) wpig(lerp(800, 560, seg(t, barT(30), eat)), 170, .7, t, 9); koi(x, y, 1.4, t, 3, (kq - .5) * 1.6); }
    boom(560, 180, t, eat, { kind: 'conf', n: 30, v: 700 });
    for (let i = 0; i < 6; i++) { const q = (u * (.13 + rand(i + 40) * .09) + rand(i + 42)) % 1; wpig(-250 + q * 1600, 1560 + rand(i + 44) * 300 + Math.sin(u * 3 + i) * 60, .55 + rand(i) * .3, t, i + 5, -.15); }
  });
  // фінал: скарбничка летить у камеру
  if (end > 0) { const sc = lerp(.5, 17, end); wpig(lerp(1500, 540, eout(end)), lerp(200, 960 + 79 * sc, eout(end)), sc, t * (1 - end), 2, (1 - end) * -.6); }
}
