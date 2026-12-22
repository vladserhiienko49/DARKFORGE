// 113.7–131.0: приспів «Капитал!», порожнеча, тріщина, око, молоток

function space(t, k = 1) {
  ctx.fillStyle = lg(0, 0, 0, H, '#0e0a24', '#241648', '#4a2058'); ctx.fillRect(-900, -900, W + 1800, H + 1800);
  for (let i = 0; i < 110; i++) star(rand(i) * 1700 - 310, rand(i + 50) * 2500 - 300, (3 + 8 * Math.abs(Math.sin(t * 2 + i))) * k, CREAM, t + i, 4);
}
// 10. «Капитал!» №1: голова-планета
function p10(t) {
  const v = singAt(t), pull = eout(seg(t, 113.74, 115.3)), z = lerp(1.5, .92, pull) + .03 * seg(t, 115.3, 118.26);
  const reach = eio(seg(t, 116.9, 117.9));
  const c = { x: 540, y: 780 - 6 * pulse(t), s: 1.0 };
  const [ox, oy, oz, or] = shots(t, [[113.74, 540, 780, 1.45, -.12, .0], [114.3, 540, 900, .94, .04], [115.25, 420, 760, 1.18, -.12], [116.2, 660, 980, 1.16, .12], [116.9, 540, 1060, 1.26, -.05], [117.7, 540, 880, .88, .03]], .34);
  cam(ox, oy, oz, or + .06 * Math.sin((t - 113.74) * 1.1), () => {
    space(t); glow(540, 700, 900, '240,140,110', .35); burst(540, 780, t * .09, 'rgba(255,200,140,.1)', 30);
    chaos(t, { seed: 31, cx: ox, cy: oy, haze: 'rgba(30,16,56,.3)', kinds: SPACE_KINDS, layers: [[.4, 12, .3, false], [.66, 8, .46, false], [.86, 5, .62, true]] });
    lifeOrbit(t);
    for (let i = 0; i < 5; i++) zeppelin(((rand(i) * 1500 + t * (30 + i * 9)) % 1600) - 260, 150 + i * 330, .28, t + i);
    // супутники-«мухи»: Земля й надкушений Марс
    const a = t * 1.5, ex = lerp(540 + Math.cos(a) * 470, 850, reach), ey = lerp(1320 + Math.sin(a) * 120, 1200, reach);
    const mx = 540 + Math.cos(a + 3.1) * 520, my = 300 + Math.sin(a + 3.1) * 130;
    const orbiter = () => { earth(ex, ey, 104, t * .6); };
    const bitten = () => { ctx.save(); ctx.beginPath(); ctx.rect(mx - 200, my - 200, 400, 400); ctx.arc(mx + 62, my - 34, 42, 0, 7); ctx.arc(mx + 72, my + 14, 30, 0, 7); ctx.clip('evenodd'); marsPlanet(mx, my, 80, t); ctx.restore(); };
    if (Math.sin(a + 3.1) < 0) bitten();
    if (Math.sin(a) < 0 && reach === 0) orbiter();
    glow(c.x, c.y - 420, 420, '255,224,138', .3 + .35 * pulse(t));
    // ракети злітають по боках, на кожну долю — салют
    for (let i = 0; i < 6; i++) { const q = ((t - 113.74) * (.34 + rand(i) * .12) + i / 6) % 1, sd = i % 2 ? 1 : -1; rocket(540 + sd * (400 + rand(i + 2) * 190) + Math.sin(q * 9 + i) * 26, lerp(2100, -300, q), .55 + rand(i + 4) * .3, sd * -.08, t + i); }
    for (let i = 0; i < 8; i++) skyRocket(t, 113.8 + i * BEAT, i % 2 ? 1000 : 80, 1700, [150, 930, 250, 820, 90, 990, 200, 880][i], 240 + (i % 3) * 190, i);
    const orbit = front => { for (let i = 0; i < 5; i++) { const a = t * 1.25 + i * 1.257, y = 250 + Math.sin(a) * 130; if ((Math.sin(a) >= 0) === front) satellite(540 + Math.cos(a) * 500, y, .5 + .16 * Math.sin(a), t, i); } };
    orbit(false); orbit(true); if (Math.sin(a + 3.1) >= 0) bitten();   // усе за Капітаном: корона й обличчя чисті
    const open = eout(seg(t, 113.74, 114.2)), long = seg(t, 114.3, 114.5) * (1 - seg(t, 114.75, 115.2));
    capital({ t, ...c, arms: 0,
      hl: { x: -430 - 80 * open, y: 200 - 210 * open + 30 * pulse(t), pose: 'open', rot: -.6, s: 1.35 },
      hr: reach > 0 ? { x: lerp(510, 320, reach), y: lerp(-10, 340, reach), pose: 'pinch', rot: lerp(.6, -.4, reach), s: 1.45, flip: -1 } : { x: 430 + 80 * open, y: 200 - 210 * open + 30 * pulse(t), pose: 'open', rot: .6, s: 1.35 },
      sing: v, mood: 'sing', lid: v > .6 ? .5 : .15, brow: 20 + 24 * v, pitch: -.8 * long, spread: 40 * long + 16 * pulse(t), fan: .06 * Math.sin(t * 2), look: reach > 0 ? [.9 * reach, .9 * reach] : [0, -.6 * long], nod: 6 * v, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.3) });
    // космонавт ставить прапорець, його здмухує звуком
    const land = eout(seg(t, 114.2, 114.7)), blow = ein(seg(t, 115.25, 116.0));
    if (land > 0 && blow < 1) { const [fx, fy] = CP(c, -130, -555); const x = fx - 60 - blow * 500, y = lerp(-100, fy, land) - blow * 380;
      at(x, y, .9, blow * -7, () => { rect(-34, -10, 68, 86, '#e8e2d6', 7, 20); rect(-54, 0, 24, 60, STEEL, 6, 8); ell(0, -46, 46, 44, '#e8e2d6', 7); ell(8, -46, 30, 28, '#2f5f86', 5); line('M0,-58 q14,2 18,14', 5, '#fff'); for (const s of [-1, 1]) rect(s * 20 - 13, 70, 26, 40, '#e8e2d6', 6, 8); });
      if (t > 114.7) at(fx + 20 - blow * 200, fy + 60 - blow * 300, 1, -blow * 5, () => { line('M0,0 V-120', 8, CREAM); path(`M0,-120 q40,${-10 + Math.sin(t * 9) * 10} 84,0 v48 q-44,10 -84,0Z`, TEAL, 6); }); }
    if (Math.sin(a) >= 0 || reach > 0) orbiter();
    for (let i = 0; i < 3; i++) { const q = ((t - 113.74) * .9 + i / 3) % 1; if (t < 115.6) { ctx.save(); ctx.globalAlpha = .24 * (1 - q); ell(540, 930, 120 + q * 760, 120 + q * 760, null, 14 * (1 - q)); ctx.restore(); } }
  });
}
// 11. «Капитал!» №2: Земля -> монета -> у щілину свинки
const PIG11 = { x: 540, y: 1270, s: .78 };
const SLOT11 = [PIG11.x + 32 * PIG11.s, PIG11.y - 148 * PIG11.s];
function p11(t) {
  const v = singAt(t), c = { x: 540, y: 640 - 6 * pulse(t), s: .66 };
  const press = eio(seg(t, 119.1, 119.7)), opened = back(seg(t, 119.76, 120.0));
  const pig = eout(seg(t, 120.0, 120.3)), over = eio(seg(t, 120.3, 120.68)), dropK = eio(seg(t, 120.74, 121.19));
  const zoom = eio(seg(t, 120.4, 120.85)) * (1 - .3 * eio(seg(t, 121.2, 121.4)));
  const [ex0, ey0, ez0, er0] = shots(t, [[118.26, 540, 940, 1.22, -.1], [118.72, 540, 860, .96, .06], [119.1, 540, 1040, 1.34, -.06], [119.76, 540, 920, 1.02, .02]], .2);
  cam(lerp(ex0, SLOT11[0], zoom), lerp(ey0, SLOT11[1] - 60, zoom), lerp(ez0, 1.75, zoom), er0 * (1 - zoom) + .015 * Math.sin(t * 2), () => {
    space(t, 1); glow(540, 900, 800, '240,160,110', .3); burst(540, 1060, -t * .1, 'rgba(255,200,140,.1)', 30);
    vortex(t, { cx: 540, cy: 950, n: 24, speed: .17, s: .5, r1: 300, kinds: RUIN_KINDS });
    chaos(t, { seed: 37, y0: -250, y1: 2200, speed: 1.3, kinds: ['airship', 'brolly', 'toilet', 'pigChute', 'house', 'sofa', 'broom', 'rider'], layers: [[.5, 10, .42, false], [.85, 8, .6, true]] });
    coinfall(30, -150, 2100, t, 2, 90, 30); coinfall(1050, -150, 2100, t, 8, 90, 30);
    lifeRuin(t);
    const E = [540, 1080], r = lerp(165, 74, press);
    // руки: долоні стискають -> розкривають -> тримають свинку -> монета над щілиною
    const HL = (x, y, pose, rot) => ({ x: (x - c.x) / c.s, y: (y - c.y) / c.s, pose, rot, s: 1.45 });
    let hl, hr, ll, lr;
    if (t < 119.76) { const d = lerp(230, 66, press); hl = HL(E[0] - d, E[1] + 20, 'open', 1.35 - .15 * press); hr = HL(E[0] + d, E[1] + 20, 'open', -1.35 + .15 * press); }
    else if (t < 120.0) { hl = HL(E[0] - 90 - 90 * opened, E[1] + 90, 'open', .9); hr = HL(E[0] + 90 + 90 * opened, E[1] + 90, 'open', -.9); }
    else {
      const cx = lerp(E[0] + 140, SLOT11[0] + 24, over), cy = lerp(E[1] - 40, SLOT11[1] - 150, over), away = eio(seg(t, 120.74, 120.95));
      hr = HL(cx + 46 + 70 * away, cy + 10 - 40 * away, away > .3 ? 'open' : 'pinch', -1.25); hr.flip = 1;
      hl = HL(300 - 20 * pig, 930, 'open', -.6);
    }
    if (t >= 120.0) { ll = HL(PIG11.x - 190, PIG11.y + 140 + (1 - pig) * 500, 'open', .9); lr = HL(PIG11.x + 190, PIG11.y + 140 + (1 - pig) * 500, 'open', -.9); }
    capital({ t, ...c, arms: 0, hl, hr, ll, lr, sing: v, mood: t >= 119.76 ? 'smug' : 'sing', lid: t > 120.0 && t < 120.3 ? .9 : .18, brow: 22 * v + 24 * hit(t, 119.76, 3), look: [0, .95], nod: 8 * v + 10 * press * (1 - opened), pitch: .35 });
    if (t < 119.76) {
      // ракети-втікачі
      for (let i = 0; i < 5; i++) { const q = seg(t, 118.5 + i * .17, 119.6 + i * .17); if (q > 0 && q < 1) { const a = [3.05, 3.5, 2.6, -.05, .4][i]; rocket(E[0] + Math.cos(a) * (r + q * 800), E[1] + Math.sin(a) * (r + q * 800), .42, a + 1.571, t + i); } }
      earth(E[0], E[1], r, t * .7);
      // міста на поверхні тріщать і злітають
      for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283 + t * .25, t0 = 118.75 + rand(i + 3) * .75, u = Math.max(0, t - t0), d = r + u * 420, x = E[0] + Math.cos(a) * d, y = E[1] + Math.sin(a) * d + u * u * 900;
        if (u < .9) at(x, y, .34 * (1 - u * .4), a + 1.571 + u * (i % 2 ? 9 : -9), () => { if (i % 3) tower(0, -90, 1, 0); else house(0, 0, 120, 130, '#e8a04a', RED); });
        if (u > 0 && u < .35) boom(E[0] + Math.cos(a) * r, E[1] + Math.sin(a) * r, t, t0, { kind: 'conf', n: 6, v: 300, s: .4, dur: .35 }); }
      if (press > .4) for (let i = 0; i < 10; i++) { const a = i * .628 + t; const q = seg(press, .4, 1); star(E[0] + Math.cos(a) * (r + 40 + q * 90), E[1] + Math.sin(a) * (r + 40 + q * 90), 20, GOLDL, t * 7, 4); }
      // долоні спереду накривають планету
      if (press > .55) { const k = seg(press, .55, 1); for (const sd of [-1, 1]) hand(E[0] + sd * lerp(150, 40, k), E[1] + sd * 8, 1.05, -sd * 1.45, 'open', sd, t); }
    } else if (t < 120.3) {
      glow(E[0], E[1] - 20, 260, '255,224,138', .8 * (1 - seg(t, 120.1, 120.3)));
      earthCoin(E[0], E[1] - 20 - 40 * opened, 96 * opened, Math.sin(t * 6) * .06);
      boom(E[0], E[1], t, 119.76, { kind: 'conf', n: 16, v: 800, s: .5, dur: .5 });
    }
    if (t >= 120.0) {
      porcPig(PIG11.x, PIG11.y + (1 - pig) * 600, PIG11.s, { rot: Math.sin(t * 40) * .03 * hit(t, 121.19, 6) });
      if (t >= 120.3 && t < 121.19) {
        const cx = lerp(E[0] + 140, SLOT11[0], over), cy = lerp(E[1] - 40, SLOT11[1] - 130, over) + dropK * 210;
        ctx.save(); ctx.beginPath(); ctx.rect(-400, -600, 1900, SLOT11[1] + 600); ctx.clip();   // монета заходить у щілину
        earthCoin(cx, cy, 68, 0, 0); ctx.restore();
      }
      if (t >= 121.19) { boom(SLOT11[0], SLOT11[1], t, 121.19, { kind: 'coin', n: 12, v: 420, s: .7 }); const k = seg(t, 121.2, 121.7); if (k > 0) at(SLOT11[0] + k * 150, SLOT11[1] - 40 - Math.sin(k * 2.4) * 240, .8, k * 6, () => { rect(-22, -18, 44, 36, STEEL, 6, 8); for (const sd of [-1, 1]) { rect(sd * 66 - 34, -15, 68, 30, BLUE, 5, 4); line(`M${sd * 22},0 h${sd * 12}`, 7); } line('M0,-18 v-28', 5); ell(0, -50, 8, 8, RED, 4); }); }
    }
  });
}
// 12. Порожнеча
function emptyReels(c, t) {
  const [x, y] = CP(c, 0, 560);
  at(x, y, c.s, 0, () => {
    rect(-114, -50, 228, 100, '#fdf3d8', 9, 16);
    for (let i = 0; i < 3; i++) { rect(-102 + i * 72, -38, 60, 76, '#e8d8b0', 4, 8); if (i < 2) line(`M${-36 + i * 72},-48 v96`, 6); }
    for (let i = 0; i < 5; i++) line(`M-102,-38 q${10 + i * 14},${56 - i * 9} ${70 - i * 6},${4 + i * 11}`, 2.5, '#8a8078'); line('M-102,-38 L-44,26 M-102,-38 L-70,38 M-102,-38 L-30,-8', 2.5, '#8a8078');
    const q = seg(t, 123.0, 123.5); if (q > 0) { const mx = 30 + q * 130, my = -20 - q * 110 + Math.sin(t * 20) * 14; for (const s of [-1, 1]) at(mx, my, 1, s * (.5 + .4 * Math.sin(t * 40)), () => ell(s * 18, 0, 18, 11, '#b9a588', 4)); ell(mx, my, 5, 12, INK, 0); }
  });
}
function p12(t) {
  const suck = ein(seg(t, 121.4, 122.35)), dark = eio(seg(t, 121.9, 122.4));
  const reg = eio(seg(t, 122.85, 123.15)) * (1 - eio(seg(t, 123.3, 123.5))), far = eio(seg(t, 123.3, 124.04));
  const c = { x: 540, y: 700, s: .68 }, P = { x: 540, y: 1345, s: .6 }, slot = [P.x + 32 * P.s, P.y - 148 * P.s];
  const [rx, ry] = CP(c, 0, 560);
  const z = lerp(1, 1.85, reg) * lerp(1, .86, far);
  cam(lerp(540, rx, reg), lerp(960, ry, reg), z, .03 * Math.sin(t * 2) * (1 - dark), () => {
    space(t, 1 - dark * .6); shade(dark * .42, '12,7,10');
    // картонні декорації попередньої сцени
    const stageSet = [[180, 520, 0, () => { rect(-160, -200, 320, 520, '#8a5a9e', 12, 6); for (let y = -160; y < 280; y += 80) for (let x = -120; x < 100; x += 76) rect(x, y, 44, 48, GOLDL, 4); path('M-180,-200 L0,-320 L180,-200Z', RED, 10); }],
      [880, 420, 1, () => { ell(0, 0, 150, 150, '#fff6cc', 12); for (let i = 0; i < 12; i++) line(`M${Math.cos(i * .524) * 170},${Math.sin(i * .524) * 170} L${Math.cos(i * .524) * 230},${Math.sin(i * .524) * 230}`, 18, GOLD); }],
      [900, 980, 2, () => { rect(-140, -320, 280, 640, '#3f8a80', 12, 6); for (let y = -270; y < 280; y += 90) for (let x = -100; x < 80; x += 70) rect(x, y, 42, 56, CREAM, 4); }],
      [170, 1180, 3, () => { rect(-140, -180, 280, 360, GOLD, 10, 10); rect(-116, -156, 232, 312, RED, 6); burst(0, 0, 0, 'rgba(255,240,200,.25)', 12); coin(0, 0, 80, 0, 0); }],
      [530, 210, 4, () => { cloud(0, 0, 1.5); }],
      [870, 1560, 5, () => { path('M-300,200 L-60,-190 L60,10 L160,-110 L320,200Z', '#d9704a', 12); }],
      [200, 1640, 6, () => { house(0, 100, 260, 220, '#e8a04a', RED); }]];
    for (const [x, y, i, draw] of stageSet) cardboard(x, y, 1, seg(t, 121.66 + i * .05, 122.5 + i * .04), slot, i, () => { rect(-12, 120, 24, 420, '#8a5a30', 7); draw(); });
    // усе засмоктується в щілину
    if (t < 122.4) for (let i = 0; i < 34; i++) {
      const k = clamp(suck * 1.5 - rand(i + 3) * .5); if (k >= 1) continue;
      const a0 = rand(i) * 6.283, r0 = 320 + rand(i + 1) * 800, a = a0 + k * k * 4, r = r0 * (1 - ein(k)), x = slot[0] + Math.cos(a) * r, y = slot[1] + Math.sin(a) * r, s = 1 - ein(k) * .9;
      if (i === 0) ell(x, y, 120 * s, 120 * s, '#fdf6e0', 8); else if (i === 1) marsPlanet(x, y, 90 * s, t); else if (i === 2) poster(x, y, 200 * s, 250 * s, t, 3); else if (i === 3) poster(x, y, 180 * s, 220 * s, t, 5);
      else if (i % 3 === 0) bill(x, y, .8 * s, a, t * 9 + i); else if (i % 3 === 1) coin(x, y, 34 * s, a, t * 8 + i); else at(x, y, s, a, () => house(0, 30, 90, 70, '#e8a04a', RED));
    }
    // світ розвалюється: усе крутиться довкола нього
    const loose = seg(t, 121.75, 122.6);
    if (loose > 0) {
      vortex(t, { cx: 540, cy: 880, n: 30, speed: .2 + .1 * seg(t, 123, 124), s: .62, r1: 330, kinds: RUIN_KINDS, alpha: loose });
      rubble(t, 540, 880, 34, loose);
      ctx.save(); ctx.globalAlpha = loose * .14; ctx.fillStyle = '#120a14'; ctx.fillRect(-900, -900, W + 1800, H + 1800); ctx.restore();
      lifeRuin(t, loose);
      chaos(t, { seed: 41, y0: -250, y1: 2200, speed: 1.5 * loose, kinds: RUIN_KINDS, layers: [[.88, Math.round(9 * loose), .66, true]] });
    }
    // сцена під софітом
    ctx.save(); ctx.globalAlpha = .2 * dark; path('M430,-300 H650 L1060,1620 H20Z', '#ffe9b0', 0); ctx.restore(); ell(540, 1620, 560, 90, `rgba(255,225,160,${.2 * dark})`, 0);
    glow(540, 900, 700, '200,130,130', .45 * dark);
    const look = t < 122.2 ? [0, .9] : t < 122.9 ? [Math.sin((t - 122.2) * Math.PI / .35), .1] : t < 123.3 ? [0, 1] : [0, .7];
    const yaw = t >= 122.25 && t < 122.9 ? Math.sin((t - 122.25) * Math.PI / .33) * .9 : 0;
    const pass = eio(seg(t, 123.34, 123.62)), back1 = eio(seg(t, 123.66, 123.86));
    const HL = (x, y, pose, rot, s = 1.3) => ({ x: (x - c.x) / c.s, y: (y - c.y) / c.s, pose, rot, s });
    const coinPos = [lerp(330, 750, pass) - 0, 1010 - Math.sin(pass * Math.PI) * 90];
    const hl = t > 123.3 ? HL(330, 1060, 'open', -.5) : HL(280, 1130, 'open', -.8), hr = t > 123.3 ? HL(750, 1060, 'open', .5) : HL(800, 1130, 'open', .8);
    const ll = HL(P.x - 140, P.y + 90, 'open', .9, 1.15), lr = HL(P.x + 140, P.y + 90, 'open', -.9, 1.15);
    capital({ t: t < 122.3 ? t : 122.3 + (t - 122.3) * .12, ...c, arms: 0, hl, hr, ll, lr, sing: singAt(t), mood: 'smug', lid: t > 123.66 ? .55 : .22, brow: t < 122.3 ? 24 * singAt(t) : -14, look, yaw, pitch: t > 123.7 ? .3 : 0 });
    porcPig(P.x, P.y, P.s, { rot: .05 * hit(t, 122.4, 5) * Math.sin(t * 30) });
    if (t >= 122.85) emptyReels(c, t);
    if (t > 123.3) { coin(coinPos[0], coinPos[1], 36, 0, pass > 0 && pass < 1 ? t * 12 : 0); if (back1 > 0) coin(lerp(750, 330, back1), 1040 - Math.sin(back1 * Math.PI) * 60, 18, 0, t * 12); }
    // сльоза
    const tk = seg(t, 123.7, 124.04);
    if (tk > 0) { const [ex, ey] = CP(c, -82, -8); const y = ey + ein(tk) * 150; path(`M${ex},${y - 26} C${ex + 8},${y - 8} ${ex + 17},${y} ${ex + 17},${y + 10} C${ex + 17},${y + 30} ${ex - 17},${y + 30} ${ex - 17},${y + 10} C${ex - 17},${y} ${ex - 8},${y - 8} ${ex},${y - 26}Z`, '#9fdcea', 6); line(`M${ex},${ey} V${y - 22}`, 6, 'rgba(159,220,234,.7)'); }
  });
}
// 13–15. порцелянове небо
function dome(t, a, light) {   // стеля всесвіту: порцеляна з тим самим синім розписом, що й на свинці
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.fillStyle = rg(540, 1000, 100, 1500, 'rgba(90,70,80,0)', 'rgba(150,128,130,.55)'); ctx.fillRect(-500, -500, 2100, 2900);
  for (const [x, y, r] of [[130, 300, 70], [960, 520, 54], [60, 1180, 44], [890, 130, 40]]) { for (let i = 0; i < 6; i++) ell(x + Math.cos(i * 1.047) * r, y + Math.sin(i * 1.047) * r, r * .55, r * .55, 'rgba(70,115,185,.65)', 0); ell(x, y, r * .5, r * .5, 'rgba(240,190,90,.6)', 0); line(`M${x - r * 1.9},${y + r} q${r * .8},${r} ${r * 2.2},${r * .7}`, 9, 'rgba(70,115,185,.6)'); }
  line('M-100,560 C100,120 420,30 640,60', 22, `rgba(255,255,255,${.14 + light * .2})`);
  ctx.restore();
}
const CRACK = [[560, -80], [520, 90], [590, 190], [505, 300], [575, 385], [530, 470], [566, 540]];
const BRANCH = [[[505, 300], [390, 330], [330, 440], [210, 470], [120, 590]], [[590, 190], [720, 250], [760, 370], [890, 420], [980, 560]], [[520, 90], [380, 120], [300, 60], [170, 140]], [[575, 385], [660, 430], [700, 540]]];
function cracks(t) {
  const k0 = eout(seg(t, 125.95, 126.25)), k1 = eout(seg(t, 126.9, 127.2)), pink = 'rgba(255,170,190,.6)';
  if (k1 > 0) { glow(540, 320, 620, '255,160,190', .55 * k1); for (const b of BRANCH) seamCrack(b, k1, 9, '#fff0f4', pink); }
  if (k0 > 0) seamCrack(CRACK, k0, 14, '#fff6f8', pink);
}
function sweat(c, t, a) { if (a <= 0) return; for (let i = 0; i < 6; i++) { const q = (t * 1.3 + i / 6) % 1, sd = i % 2 ? 1 : -1; const [x, y] = CP(c, sd * (150 + (i % 3) * 110), -150 + q * 190); ctx.save(); ctx.globalAlpha = a * (1 - q * .6); path(`M${x},${y - 16} q14,22 0,32 q-14,-10 0,-32Z`, '#9fdcea', 4); ctx.restore(); } }
function shard(x, y, s, rot, i) {
  at(x, y, s, rot, () => { const d = 'M-40,-26 L18,-44 L46,6 L4,40 L-34,22Z'; path(d, lg(-40, -40, 40, 40, '#fff', '#cfc6b8'), 6); ctx.save(); ctx.clip(new Path2D(d)); for (let k = 0; k < 5; k++) ell((i % 3 - 1) * 16 + Math.cos(k * 1.256) * 13, (i % 2) * 14 + Math.sin(k * 1.256) * 13, 9, 9, '#3d6fb0', 2); ctx.restore(); });
}
function driftCoins(t, a) {
  for (let i = 0; i < 14; i++) { const q = i / 14 * 6.283 + t * (.35 + rand(i) * .3), R = 420 + rand(i + 3) * 260, x = 540 + Math.cos(q) * R * .95, y = 930 + Math.sin(q) * R * .6 + (i % 3 - 1) * 260;
    ctx.save(); ctx.globalAlpha = a; if (i % 3) coin(x, y, 20 + rand(i + 5) * 24, q, t * 3 + i); else bill(x, y, .55, q, t * 4 + i); ctx.restore(); }
}
function p13(t) {   // 124.04–125.95 стук і 125.95–127.85 тріщина
  const cracked = t >= 125.95, fear = eout(seg(t, 125.95, 126.1));
  const push = eio(seg(t, 124.04, 125.9)), climb = eio(seg(t, 126.35, 126.75)) * (1 - eio(seg(t, 126.95, 127.25)));
  const z = cracked ? lerp(1.28, 1.02, eout(seg(t, 125.95, 126.5))) : lerp(.9, 1.3, push);
  const cy = cracked ? lerp(880, 620, climb) : lerp(960, 900, push);
  const c = { x: 540, y: 850, s: .62 };
  const rattle = t > 124.5 && t < 125.05 ? Math.sin(t * 34) * 26 : 0;
  const lift = eio(seg(t, 124.35, 124.55)) * (1 - eio(seg(t, 125.1, 125.35)));
  const tremble = fear * Math.sin(t * 46) * 7;
  const P = { x: lerp(540, 800, lift) + rattle * .5 + tremble, y: lerp(1330, 860, lift) + rattle * .3, s: .56 };
  cam(540, cy, z, cracked ? .02 * Math.sin(t * 9) * fear : 0, () => {
    ctx.fillStyle = '#0c070a'; ctx.fillRect(-900, -900, W + 1800, H + 1800);
    ctx.save();
    dome(t, .22 + .2 * hit(t, 124.04, 2) + .65 * seg(t, 125.95, 126.2), seg(t, 126.9, 127.2)); cracks(t);
    vortex(t, { cx: 540, cy: 930, n: 30, speed: cracked ? .34 : .17, s: .62, r1: 340, kinds: RUIN_KINDS });
    rubble(t, 540, 930, cracked ? 54 : 30);
    ctx.save(); ctx.globalAlpha = .16; ctx.fillStyle = '#0c070a'; ctx.fillRect(-900, -900, W + 1800, H + 1800); ctx.restore();
    chaos(t, { seed: 43, y0: -250, y1: 2200, speed: cracked ? 2.4 : 1.2, kinds: RUIN_KINDS, layers: [[.86, 10, .64, true]] });
    lifeRuin(t);
    for (const h of [124.06, 126.01, 126.91]) for (const [x, y, d] of [[110, 520, 0], [960, 760, .08], [150, 1430, .14]]) boom(x, y, t, h + d, { kind: 'mix', n: 12, v: 620, s: .6, dur: .7 });
    driftCoins(t, .75);
    for (const h of [125.95, 126.9]) { const u = t - h; if (u < 0 || u > 1.2) continue; for (let i = 0; i < 26; i++) { const sx = i % 2 ? 560 - rand(i) * 380 : 540 + rand(i) * 380; shard(sx + (rand(i + 4) - .5) * 700 * u, 120 + rand(i + 9) * 420 + (rand(i + 2) - .8) * 500 * u + 1500 * u * u, .5 + rand(i + 6) * .9 + u * .5, u * (rand(i) - .5) * 12 + i, i); } }
    // пил сиплеться згори
    for (const h of [124.04, 125.95, 126.9]) { const u = t - h; if (u > 0 && u < 1.3) for (let i = 0; i < 34; i++) { const x = rand(i + h) * 1100 - 10, y = -40 + u * (260 + rand(i) * 340) + u * u * 500; ctx.save(); ctx.globalAlpha = .85 * (1 - u / 1.3); ell(x, y, 5 + rand(i + 2) * 9, 5 + rand(i + 2) * 9, '#e8dcc8', 0); ctx.restore(); } }
    ctx.restore();
    glow(540, 1000, 640, '150,110,120', .35);
    // сам Капітал і свинка стоять нерухомо (трусить тільки довкола)
    const eyesUp = eio(seg(t, 125.05, 125.35));
    const HL = (x, y, pose, rot, s = 1.3) => ({ x: (x - c.x) / c.s, y: (y - c.y) / c.s, pose, rot, s });
    const hl = t < 124.3 ? HL(330, 1180, 'open', -.5) : lift > 0 ? HL(lerp(330, 660, lift), lerp(1180, 930, lift), 'open', .9) : HL(P.x - 150, P.y + 40, 'open', .9);
    const hr = lift > 0 ? HL(P.x + 130 - (1 - lift) * 60, lerp(1180, P.y + 50, lift), 'open', -.9) : HL(P.x + 150, P.y + 40, 'open', -.9);
    const coinHang = t < 125.95;
    capital({ t: cracked ? t : 122.6, ...c, arms: 0, hl, hr, sing: singAt(t), mood: 'smug', fear: cracked, lid: cracked ? 0 : .22 - .2 * eyesUp,
      brow: cracked ? 34 + 10 * Math.sin(t * 11) : -10 + 30 * eyesUp, look: cracked ? [Math.sin(t * 13) * .5, -.5] : lift > 0 ? [.9 * lift, .2] : [0, -1.6 * eyesUp], pitch: cracked ? -.4 : -.7 * eyesUp,
      spread: cracked ? 40 * fear : 0, fan: cracked ? .12 * fear : 0, glance: cracked ? Math.sin(t * 17) * 12 : undefined,
      vis: cracked ? { o: .5 + .3 * Math.sin(t * 9), w: .9 } : t > 125.0 ? { o: .1, w: .8, r: .3 } : undefined });
    emptyReels(c, t);
    porcPig(P.x, P.y, P.s, { rot: rattle * .006 });
    if (coinHang) { coin(215, 1120, 34, .2, .6); line('M186,1070 v-30 M215,1064 v-42 M244,1070 v-30', 4, 'rgba(255,230,190,.45)'); }
    sweat(c, t, fear);
  });
}
// 127.85–129.76: банкнота, дірка, око
const HOLE = 'M400,190 L505,150 L590,200 L700,185 L720,310 L780,390 L680,470 L690,560 L560,535 L470,590 L430,480 L330,450 L385,350Z';
function workerEye(t, open) {
  ctx.save(); ctx.clip(new Path2D(HOLE));
  ctx.fillStyle = SKIN; ctx.fillRect(250, 80, 600, 600);
  soft(560, 420, 300, 180, DARK, .3); for (let i = 0; i < 40; i++) ell(340 + rand(i) * 440, 470 + rand(i + 8) * 100, 7, 7, '#b5653c', 0);
  const e = `M360,380 Q555,${380 - 190 * open} 750,380 Q555,${380 + 150 * open} 360,380Z`;
  path(e, '#fff6e4', 12); ctx.save(); ctx.clip(new Path2D(e)); const lx = 555 + Math.sin(t * 5) * 8 * (1 - seg(t, 129.4, 129.55));
  ell(lx, 378, 92, 92, '#3f8a80', 8); for (let i = 0; i < 18; i++) line(`M${lx},378 l${Math.cos(i * .35) * 86},${Math.sin(i * .35) * 86}`, 4, '#1d5b55'); ell(lx, 378, 46, 46, INK, 0); ell(lx + 28, 350, 18, 18, '#fff', 0); ctx.restore();
  line(`M352,${372 - 110 * open} Q550,${230 - 100 * open} 756,${368 - 120 * open}`, 36, '#c8672c');
  ctx.restore(); path(HOLE, null, 12); line(HOLE, 5, '#fff6f8');
}
// 127.25–128.70: та сама дія, що йшла 1,9 с, стиснута в 1,45 с
function p15(t) { p15at(127.85 + (t - 127.25) * 1.317); }
function p15at(t) {
  const hole = seg(t, 128.81, 128.83), fall = seg(t, 128.81, 129.12), eye = eio(seg(t, 129.05, 129.45)), into = ein(seg(t, 129.45, 129.76));
  const back1 = eio(seg(t, 129.1, 129.5));
  const c = { x: 540, y: 1040 + 70 * back1, s: .5 - .05 * back1 };
  cam(lerp(540, 555, into), lerp(lerp(760, 820, seg(t, 127.85, 129.1)), 378, into), lerp(1, 7.5, into), 0, () => {
    ctx.fillStyle = '#0c070a'; ctx.fillRect(-900, -900, W + 1800, H + 1800);
    dome(t, 1, 1); cracks(t);
    // усе, що лишилося від світу, затягує в дірку
    const hk = eio(seg(t, 128.75, 129.05));
    vortex(t, { cx: lerp(540, 555, hk), cy: lerp(930, 390, hk), n: 28, speed: .34 + .3 * hk, s: .6, r1: lerp(340, 130, hk), kinds: RUIN_KINDS });
    rubble(t, lerp(540, 555, hk), lerp(930, 390, hk), 40);
    ctx.save(); ctx.globalAlpha = .14; ctx.fillStyle = '#0c070a'; ctx.fillRect(-900, -900, W + 1800, H + 1800); ctx.restore();
    lifeRuin(t, 1 - hk);
    chaos(t, { seed: 47, y0: -250, y1: 2200, speed: 2.6, kinds: RUIN_KINDS, layers: [[.86, 10, .64, true]] });
    if (hole > 0) { glow(555, 370, 560, '255,190,140', .7); workerEye(t, .12 + .88 * eye); }
    // латки з банкнот
    const patches = [[127.95, 540, 320, 1.5, -.3, 0], [128.33, 440, 420, 1.2, .5, 1], [128.4, 650, 270, 1.2, .9, 2], [128.47, 600, 470, 1.15, -.8, 3], [128.54, 470, 240, 1.1, .2, 4]];
    const from = [[760, 920], [330, 960], [760, 920], [300, 1220], [790, 1220]];
    for (const [t0, x, y, s, r, i] of patches) {
      const k = eout(seg(t, t0 - .14, t0)); if (k <= 0) continue;
      const u = Math.max(0, t - 128.81), px = lerp(from[i][0], x, k) + u * (i % 2 ? 240 : -240) * u, py = lerp(from[i][1], y, k) + u * u * 1700;
      bill(px, py, s, r + (1 - k) * 4 + u * (i - 2) * 3, u * 7); if (k >= 1 && u === 0) boom(x, y, t, t0, { kind: 'conf', n: 6, v: 260, s: .35, dur: .25 });
    }
    // уламок неба
    if (fall > 0 && fall < 1) at(555 + fall * 1150, 370 + ein(fall) * 700, 1, fall * 1.8, () => { ctx.translate(-555, -370); path(HOLE, '#d9cfc4', 10); ctx.save(); ctx.clip(new Path2D(HOLE)); dome(t, 1, 0); ctx.restore(); });
    const HL = (x, y, pose, rot, s = 1.35) => ({ x: (x - c.x) / c.s, y: (y - c.y) / c.s, pose, rot, s });
    const slap1 = hit(t, 127.95, 7), slap2 = hit(t, 128.4, 6), smooth = t < 128.3 ? Math.sin(t * 22) * 20 : 0;
    const clutch = eio(seg(t, 129.1, 129.35));
    const P = { x: 540, y: lerp(1420, 1300, clutch) + Math.sin(t * 46) * 4, s: .5 };
    const hr = clutch > 0 ? HL(lerp(800, P.x + 110, clutch), lerp(1000, P.y + 40, clutch), 'open', -.9) : HL(760 + smooth, 920 - 110 * slap1 - 90 * slap2, 'open', .3);
    const hl = clutch > 0 ? HL(lerp(320, P.x - 110, clutch), lerp(1000, P.y + 40, clutch), 'open', .9) : t < 128.2 ? HL(360, 1330, 'open', -.6) : HL(320, 960 - 90 * slap2, 'open', -.3);
    const four = t >= 128.2 && clutch === 0;
    const ll = four ? HL(300, 1220 - 80 * slap2, 'pinch', -.9, 1.15) : undefined, lr = four ? HL(790, 1220 - 80 * slap2, 'pinch', .9, 1.15) : undefined;
    capital({ t, ...c, arms: 0, hl, hr, ll, lr, mood: 'smug', fear: true, lid: 0, brow: 36 + 10 * Math.sin(t * 13), look: [Math.sin(t * 15) * .5, -.55], pitch: -.5, spread: 30 + 20 * back1, fan: .1, glance: Math.sin(t * 19) * 12,
      vis: { o: t > 129.1 ? .75 : .22 + .12 * Math.sin(t * 14), w: t > 129.1 ? .75 : 1.1, r: t > 129.1 ? .8 : 0, teeth: 1 } });
    emptyReels(c, t);
    porcPig(P.x, P.y, P.s, { rot: Math.sin(t * 40) * .025 });
    sweat(c, t, 1);
  });
  if (into > .7) shade(seg(into, .7, 1), '28,18,16');
}
// 16. 129.76–131.0: кімната, свинка, Робітник, кіт, молоток
const PIG16 = { x: 600, y: 1130, s: 1.02 }, HOLE16 = [600 + 62 * 1.02, 1130 + 16 * 1.02];
function insideHole(t, x, y, r) {
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
  ctx.fillStyle = rg(x, y, 0, r, '#4a2058', '#0e0a24'); ctx.fillRect(x - r, y - r, r * 2, r * 2);
  for (let i = 0; i < 14; i++) star(x - r + rand(i) * r * 2, y - r + rand(i + 3) * r * 2, 4, CREAM, i, 4);
  capital({ t, x: x + Math.sin(t * 40) * 2, y: y + r * .2, s: r / 450, body: false, build: 4, mood: 'smug', fear: true, lid: 0, brow: 40, look: [0, -1], pitch: -.4, vis: { o: .7, w: .75, r: .8 } });
  ctx.restore();
  ctx.beginPath(); for (let i = 0; i <= 16; i++) { const a = i / 16 * 6.283, rr = r * (i % 2 ? 1.14 : .98); ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, 7, true); ctx.fillStyle = '#f4ecdf'; ctx.fill('evenodd'); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.stroke();
}
function p16(t) {
  const pullK = eout(seg(t, 128.7, 129.14)), push = eio(seg(t, 129.6, 130.7)), fall = ein(seg(t, 130.36, 130.69));
  const z = lerp(8, 1, pullK) * (1 + .34 * push);
  cam(lerp(HOLE16[0], lerp(540, 650, push), pullK), lerp(HOLE16[1], lerp(960, 1030, push), pullK), z, -.02 * push, () => {
    room(t);
    // Робітник за столом
    const lift = back(seg(t, 129.45, 129.95));
    const wx = 400, wy = 700, ws = .6, L = 250;
    const W1 = [lerp(730, 690, lift), lerp(820, 700, lift)];            // зап'ястя: унизу -> замах
    const wr = [lerp(W1[0], 802, fall), lerp(W1[1], 985, fall)];          // -> удар
    const loc = [(wr[0] - wx) / ws, (wr[1] - wy) / ws];
    const sh = [232, 390], dx = loc[0] - sh[0], dy = loc[1] - sh[1], d = Math.hypot(dx, dy), h = Math.sqrt(Math.max(0, L * L - d * d / 4));
    const elbow = [sh[0] + dx / 2 + dy / d * h, sh[1] + dy / 2 - dx / d * h];
    const fa = Math.atan2(loc[1] - elbow[1], loc[0] - elbow[0]), G = [wr[0] + Math.cos(fa) * 48 * ws, wr[1] + Math.sin(fa) * 48 * ws];
    const rot = lerp(lerp(.9, .42, lift), -1.72, fall);
    at(wx, wy, 1, 0, () => worker({ t, x: 0, y: 0, s: ws, look: [.55, .75], mouth: 'grin', open: .25 + .3 * fall, brow: 10 - 30 * lift, lid: .25 * lift,
      tilt: -.04 + .08 * fall, arms: [{ h: [-330, 640], pose: 'fist' }, { h: loc, pose: 'grip', bend: -1, len: L }] }));
    // стіл
    path('M-200,1290 H1300 L1360,1360 H-260Z', '#8a5a30', 11); rect(-260, 1358, 1620, 70, '#6b4a33', 11);
    for (const x of [60, 960]) rect(x, 1424, 80, 500, '#5a2f22', 10);
    for (let i = 0; i < 6; i++) coin(120 + i * 62, 1316 + (i % 2) * 14, 24, 0, .5 + i);
    ell(PIG16.x, 1310, 270, 30, 'rgba(0,0,0,.3)', 0);
    porcPig(PIG16.x, PIG16.y, PIG16.s, { rot: Math.sin(t * 50) * .012 });
    insideHole(t, HOLE16[0], HOLE16[1], 76);
    // кіт підсуває ще більший молоток
    const give = eout(seg(t, 129.25, 129.6));
    hammer(lerp(1200, 885, give), 1230, 1.06, lerp(.5, -.1, give));
    cat(lerp(1220, 935, give), 1190, .72, t);
    hammer(G[0], G[1], .82, rot);
    hand(G[0], G[1], .8, rot + 1.57, 'grip', -1, t, { col: SKIN, cuff: false, ring: false });
    if (fall > .4) for (let i = 0; i < 5; i++) { const a = rot - .12 - i * .11; ctx.save(); ctx.globalAlpha = .35 - i * .06; line(`M${G[0] + Math.sin(a) * 270},${G[1] - Math.cos(a) * 270} L${G[0] + Math.sin(a - .14) * 270},${G[1] - Math.cos(a - .14) * 270}`, 30, CREAM); ctx.restore(); }
  });
  if (t < 128.84) shade(1 - seg(t, 128.7, 128.84), '28,18,16');
}
