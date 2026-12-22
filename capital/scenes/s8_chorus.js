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
    const y = lerp(2500, 905, rise) + 16 * pulse(t);
    pig(590 + sway * 20, y + 800 - 60 * Math.abs(Math.sin((t - barT(27)) * 14)) * hit(t, barT(27), 2.5), .84, t, { walk: t * 7, rot: .12 * hit(t, barT(27), 3) * Math.sin((t - barT(27)) * 15) });
    capital({ t, x: 540 + sway * 34, y: y - 40 * Math.abs(sway), s: .74, sing: v, mood: 'sing', lid: v > .6 ? .55 : .2, brow: v * 24 + 8 * pulse(t), tilt: sway * .09, nod: 16 * v, spread: 20 * pulse(t), fan: .09 * sway, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.3) });
    garden(t, t0 + BEAT * 2, 2010, 8, 11, 1.0);
    // Робітник: стрибки по квітах -> Капітал ловить і жонглює ним -> запускає феєрверком
    const catchAt = barT(25), flyAt = barT(27), hx = 540 + sway * 34 - .74 * 470, hy = y - 40 * Math.abs(sway) + .74 * 140 - 130;
    let wx, wy, wr = 0, ws = .3, hop = beatPhase(t);
    if (t < catchAt - BEAT) { wx = 150 + 60 * Math.sin(u * 3); wy = 1650 - Math.sin(hop * Math.PI) * 330; wr = Math.floor((t - DROP) / BEAT) % 2 ? hop * Math.PI * 2 : 0; coin(wx, 1860, 80, 0); }
    else if (t < catchAt) { const q = seg(t, catchAt - BEAT, catchAt), x0 = 150 + 60 * Math.sin((catchAt - BEAT - t0) * 3); wx = lerp(x0, hx, q); wy = lerp(1650, hy, q) - Math.sin(q * Math.PI) * 420; wr = -q * Math.PI * 4; }
    else if (t < flyAt) { const q = ((t - catchAt) / (BEAT * 2)) % 1, h = Math.sin(q * Math.PI); wx = hx + Math.sin(q * Math.PI * 2) * 60; wy = hy - h * 520; wr = eio(q) * Math.PI * 2 * (Math.floor((t - catchAt) / (BEAT * 2)) % 2 ? -1 : 1); ws = .26; }
    else { const q = seg(t, flyAt, t1), e = eout(q); wx = lerp(hx, 900, e) + Math.sin(q * 14) * 80 * (1 - q); wy = lerp(hy, 260, e); wr = q * Math.PI * 6; ws = .3; }
    const inHand = t >= catchAt && t < flyAt;
    at(wx, wy, 1, wr, () => { if (t >= flyAt) rocket(0, 190, .9, 0, t); worker({ t, x: 0, y: 0, s: ws, squash: .14 * pulse(t, 9), mouth: 'o', open: .55 + .3 * pulse(t), brow: 30, look: [.4, -1], hat: 130 * Math.sin(hop * Math.PI), legs: t * 18,
      arms: inHand || t >= flyAt ? [{ h: [-420, -170], pose: 'open' }, { h: [420, -170], pose: 'open' }] : [{ h: [-430, 120 - 260 * Math.sin(hop * Math.PI)], pose: 'fist' }, { h: [430, 120 - 260 * Math.sin(hop * Math.PI)], pose: 'thumb' }] }); });
    boom(hx, hy + 60, t, catchAt, { kind: 'conf', n: 24, v: 620 });
    for (let i = 0; i < 4; i++) skyRocket(t, barT(24) + BEAT * (i * 3 + 1), 540 + (i % 2 ? 130 : -130), y - 420, i % 2 ? 930 : 150, 180 + i * 90, i + 2);
    for (const [bt, x, by] of [[barT(25) + BEAT * 2, 1000, 1350], [barT(26), 80, 1400], [flyAt, 1000, 1150], [flyAt, 90, 1000]]) boom(x, by, t, bt, { kind: 'mix', n: 26, v: 1000, s: 1.2 });
    for (let i = 0; i < 26; i++) { const q = (u * .28 + rand(i + 2)) % 1; bill(rand(i + 9) * 1300 - 100 + Math.sin(u * 2 + i) * 50, -250 + q * 2300, .42 + rand(i) * .3, q * 8 + i, q * 14 + i); }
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
    // Капітал унизу диригує
    const sway = Math.sin((t - DROP) / BAR * Math.PI);
    pig(580, 1780, .56, t); capital({ t, x: 540 + sway * 26, y: 1240, s: .48, sing: v, mood: 'sing', lid: v > .6 ? .55 : .2, brow: v * 24, look: [sway, -1], tilt: sway * .1, nod: 14 * v, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.3) });
    // Робітник на крилатій скарбничці
    const a = u * 1.25 - .5, wx = 540 + Math.sin(a) * 300, wy = 560 + Math.sin(a * 2) * 190 + Math.sin(t * 6) * 14, bank = Math.cos(a) * .25;
    const loop = eio(seg(t, barT(29), barT(29) + BEAT * 3)) * Math.PI * 2 + eio(seg(t, barT(30) + BEAT, barT(30) + BEAT * 3)) * Math.PI * 2;
    at(wx, wy, 1, bank + loop, () => { wpig(0, 90, 1.5, t, 1); worker({ t, x: -20, y: -130, s: .4, tilt: -bank * .6, mouth: 'o', open: .7, brow: 40, worry: -1, look: [Math.cos(a), 0], hat: 70 + 30 * Math.sin(t * 9), arms: false, legs: t * 14 }); arm(-112, 26, -96, 96, { w: 40, len: 66, bend: 1, pose: 'grip', flip: 1, rot: 2.6 }); arm(72, 26, 176, -96 + 30 * Math.sin(t * 9), { w: 40, len: 80, bend: 1, pose: 'open' }); });
    // дві свинки таранять одна одну й сиплють монетами
    for (const [bt, x, y] of [[barT(28) + BEAT * 3, 200, 1150], [barT(29) + BEAT * 2, 860, 330], [barT(30) + BEAT * 2, 220, 420], [barT(31) + BEAT, 850, 1250]]) {
      const q = seg(t, bt - .7, bt); if (q > 0 && q < 1) for (const sd of [-1, 1]) wpig(x + sd * (1 - ein(q)) * 700, y - (1 - q) * 120 * sd, .85, t, sd, sd * (1 - q) * 1.5);
      boom(x, y, t, bt, { kind: 'coin', n: 34, v: 950, s: 1.15 });
    }
    // кої вистрибує й ковтає свинку
    const kq = seg(t, barT(30), barT(30) + BAR), eat = barT(30) + BAR * .5;
    if (kq > 0 && kq < 1) { const x = lerp(-300, 1350, kq), y = 1250 - Math.sin(kq * Math.PI) * 520; if (t < eat) wpig(lerp(800, 560, seg(t, barT(30), eat)), 720, .7, t, 9); koi(x, y, 2, t, 3, (kq - .5) * 1.6); }
    boom(540, 730, t, eat, { kind: 'conf', n: 30, v: 700 });
    for (let i = 0; i < 4; i++) skyRocket(t, barT(28) + BEAT * (i * 4 + 1), 300 + i * 160, 1500, 140 + ((i * 431) % 800), 250 + (i % 2) * 220, i + 7);
    for (let i = 0; i < 6; i++) { const q = (u * (.13 + rand(i + 40) * .09) + rand(i + 42)) % 1; wpig(-250 + q * 1600, 1560 + rand(i + 44) * 300 + Math.sin(u * 3 + i) * 60, .55 + rand(i) * .3, t, i + 5, -.15); }
  });
  // фінал: скарбничка летить у камеру
  if (end > 0) { const sc = lerp(.5, 17, end); wpig(lerp(1500, 540, eout(end)), lerp(200, 960 + 79 * sc, eout(end)), sc, t * (1 - end), 2, (1 - end) * -.6); }
}
