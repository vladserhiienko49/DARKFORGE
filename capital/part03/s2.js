// Сцени 2–3 (144.92–152.2): рекламна зірка зі Snickers і Марсом; Карл Маркс на режисерському кріслі.
function martian(x, y, s, t, i) {   // марсіанин-фотограф: (0,0) = ступні
  at(x, y - 14 * Math.abs(Math.sin(t * 7 + i)), s, Math.sin(t * 5 + i) * .07, () => {
    for (const sd of [-1, 1]) { line(`M${sd * 26},-90 L${sd * 44},-8`, 22); line(`M${sd * 26},-90 L${sd * 44},-8`, 12, '#7bbf6a'); ell(sd * 54, -4, 30, 13, INK, 0); }
    path('M-52,-80 C-64,-160 -30,-190 0,-190 C30,-190 64,-160 52,-80Z', '#c9485a', 8);
    ell(0, -260, 92, 78, rg(-30, -290, 10, 130, '#c8f0a0', '#7bbf6a', '#4a8a4a'), 9);
    for (const [ex, ey] of [[-40, -266], [0, -296], [40, -266]]) { ell(ex, ey, 19, 22, '#fff6e4', 5); ell(ex + 4 * Math.sin(t * 3 + i), ey + 3, 9, 10, INK, 0); }
    line(`M-30,-330 Q-50,-380 -20,-400 M30,-330 Q50,-380 20,-400`, 8); ell(-20, -402, 13, 13, RED, 5); ell(20, -402, 13, 13, GOLD, 5);
    line(`M-30,-222 q30,${16 + 8 * Math.sin(t * 9)} 60,0`, 7);
    rect(-62, -178, 124, 80, '#2b2233', 8, 12); ell(0, -138, 29, 29, '#7fc0d8', 7); rect(20, -196, 30, 20, STEEL, 5, 3);
    for (const sd of [-1, 1]) { line(`M${sd * 50},-150 q${sd * 34},24 ${-sd * 4},42`, 22); line(`M${sd * 50},-150 q${sd * 34},24 ${-sd * 4},42`, 11, '#7bbf6a'); }
    if ((t * 1.9 + i * .37) % 1 < .12) { star(36, -206, 90, '#fff', t * 6, 8); fs('#fff', 0); }
  });
}
function adRocket(x, y, s, t, i) {   // ракета тягне плакат із товаром
  at(x, y + Math.sin(t * 3 + i) * 20, s, 0, () => {
    line('M-70,0 H-170', 5); rect(-430, -92, 260, 184, GOLD, 9, 12); rect(-410, -74, 220, 148, i % 2 ? RED : TEAL, 6, 6);
    if (i % 2) chocoBar(-300, 8, .3, 1.35, 'SNICKERS'); else marsPlanet(-300, 0, 58, t, {});
    rocket(0, 0, 1.1, Math.PI / 2, t + i);
  });
}
function bannerPigs(x, y, s, t, i) {
  at(x, y + Math.sin(t * 4 + i) * 18, s, Math.sin(t * 2 + i) * .05, () => {
    line('M-250,0 L-180,30 M250,0 L180,30', 5);
    path(`M-190,10 Q0,${40 + 20 * Math.sin(t * 6)} 190,10 V120 Q0,${150 + 20 * Math.sin(t * 6)} -190,120Z`, CREAM, 8);
    for (let k = -2; k <= 2; k++) { if (k % 2) coin(k * 70, 80, 30, 0, t * 5 + k); else { star(k * 70, 80 + 10 * Math.sin(t * 6 + k), 34, RED, t + k); fs(RED, 6); } }
    wpig(-270, -20, .9, t, i); wpig(270, -20, .9, t, i + 1);
  });
}
function adStage(t) {
  skyBg('#241048', '#7a2a7a', '#e8708a', '#f6c25a'); halftone(-600, -600, 2300, 3100);
  burst(540, 760, t * .24, 'rgba(255,250,210,.22)', 32);
  for (let i = 0; i < 4; i++) at(90 + i * 300, -60, 1, Math.sin(t * 2.3 + i * 1.7) * .4, () => { ctx.save(); ctx.globalAlpha = .18 + .14 * pulse(t); path('M-30,0 H30 L220,1500 H-220Z', '#fff6cc', 0); ctx.restore(); });
  // конвеєрні полиці з товаром позаду
  for (const [y, dir] of [[330, 1], [1130, -1]]) { rect(-200, y + 62, 1500, 34, '#5a2f4a', 8); for (let i = 0; i < 9; i++) { const x = wrapR(i * 180 + dir * t * 170, -200, 1420); if ((i + (dir > 0 ? 0 : 1)) % 2) chocoBar(x, y, .24, .1 * Math.sin(t * 3 + i), 'SNICKERS'); else marsPlanet(x, y + 22, 42, t, {}); } for (let i = 0; i < 12; i++) gear(wrapR(i * 130 + dir * t * 170, -100, 1200), y + 80, 14, 8, dir * t * 6, BRASS, 4); }
  // подіум
  path('M-200,1420 H1280 L1400,2100 H-320Z', lg(0, 1420, 0, 2100, '#f3e4c4', '#c98a50'), 11);
  ell(540, 1420, 470, 90, lg(70, 0, 1010, 0, GOLD2, GOLDL, GOLD2), 10); ell(540, 1406, 410, 70, '#c8362c', 8);
  for (let i = 0; i < 18; i++) { const a = t * 1.6 + i * .349; if (Math.sin(a) > -.2) ell(540 + Math.cos(a) * 440, 1424 + Math.sin(a) * 80, 14, 14, i % 2 ? CREAM : GOLDL, 4); }
}
function s2ad(t) {
  const sn = back(seg(t, 145.79, 146.05)), mr = back(seg(t, 147.84, 148.1)), snOff = seg(t, 146.6, 146.9);
  const [cx, cy, z, rot] = shots(t, [[144.92, 540, 900, 1.12, -.05, .0], [145.79, 690, 720, 1.3, .05], [146.83, 540, 880, .96, -.02], [147.84, 380, 640, 1.26, -.06], [148.45, 540, 880, .98, .02]], .24);
  cam(cx, cy, z, rot, () => {
    adStage(t);
    adRocket(wrapR(t * 330 + 200, -200, 1700), 210, .62, t, 0); adRocket(wrapR(t * 280 + 1300, -200, 1700), 990, .48, t, 1);
    bannerPigs(230 + Math.sin(t) * 60, 540, .42, t, 0); bannerPigs(880 - Math.sin(t * 1.3) * 60, 880, .4, t, 3);
    gags(t, { seed: 14, n: 6, s: .4, kinds: ['octoSell', 'juggler', 'pigBrigade', 'clockHeart'], y0: 500, y1: 1350, top: 130 });
    const bob = Math.sin((t - DROP) / BEAT * Math.PI) * 16;
    const hr = { x: 450 + 20 * sn * (1 - snOff), y: 90 - 70 * sn * (1 - snOff) + bob, pose: 'grip', rot: .14, s: 1.35 + .2 * sn * (1 - snOff), front: false, item: (x, y) => chocoBar(x, y - 200, .8 + .22 * sn * (1 - snOff), .1, 'SNICKERS') };
    const R = 150 + 40 * mr;
    const hl = { x: -468, y: 130 - 40 * mr - bob, pose: 'point', rot: -.06, s: 1.4, item: (x, y) => { marsPlanet(x + 40, y - 186 - R, R, t, { rot: t * 5.2 }); for (let i = 0; i < 3; i++) line(`M${x + 40 - R * 1.15},${y - 186 - R + (i - 1) * 56} q-60,-20 -20,-60`, 7, CREAM); } };
    const c = { x: 540, y: 760 - 8 * pulse(t), s: .62 };
    capital({ t, ...c, arms: 0, hl, hr, ll: { x: -250, y: 690, pose: 'fist', rot: -.4 }, lr: { x: 250, y: 690, pose: 'thumb', rot: .3 }, mood: 'smug', brow: 14 * sn, wink: eio(seg(t, 146.6, 146.74)) * (1 - seg(t, 147.0, 147.14)), winkSide: -1,
      look: [t > 145.79 && t < 146.8 ? .9 : t > 147.84 ? -.9 : 0, t > 145.79 && t < 146.8 || t > 147.84 ? -.3 : 0], yaw: .2 * sn * (1 - snOff) - .3 * mr, nod: 6 * pulse(t) });
    boom(1010, 250, t, 145.82, { kind: 'conf', n: 18, v: 520, s: .8 }); boom(80, 220, t, 147.86, { kind: 'coin', n: 14, v: 480, s: .7 });
    for (let i = 0; i < 6; i++) martian([70, 210, 870, 1010, 110, 960][i], [1420, 1600, 1610, 1440, 1830, 1840][i], .42 + (i > 3 ? .14 : 0), t + i * .3, i);
  });
}

function directorChair(x, y, t) {   // (x,y) = середина сидіння
  for (const sd of [-1, 1]) { line(`M${x + sd * 170},${y} L${x - sd * 150},${y + 330}`, 34); line(`M${x + sd * 170},${y} L${x - sd * 150},${y + 330}`, 20, '#b5804a'); line(`M${x + sd * 190},${y - 340} V${y + 10}`, 34); line(`M${x + sd * 190},${y - 340} V${y + 10}`, 20, '#b5804a'); ell(x + sd * 190, y - 350, 22, 22, GOLD, 6); }
  rect(x - 190, y - 320, 380, 150, RED, 9, 14); star(x, y - 244, 52, GOLDL, 0); fs(GOLDL, 6);
  rect(x - 200, y - 14, 400, 50, RED, 9, 16);
  for (const sd of [-1, 1]) rect(x + sd * 190 - 40, y - 100, 80, 26, '#b5804a', 7, 10);
}
function fan3(x, y, s, t) {
  at(x, y, s, 0, () => {
    line('M0,0 V300', 34); line('M0,0 V300', 18, STEELD); ell(0, 310, 130, 34, STEELD, 9);
    ell(0, 0, 190, 190, 'rgba(160,180,190,.25)', 12);
    for (let i = 0; i < 4; i++) at(0, 0, 1, t * 26 + i * 1.571, () => path('M0,0 C40,-70 120,-160 40,-176 C-30,-160 -20,-70 0,0Z', TEAL, 7));
    for (let r = 60; r < 190; r += 44) ell(0, 0, r, r, null, 3); ell(0, 0, 34, 34, BRASS, 7);
  });
}
function selfFilmer(x, y, s, t) {   // оператор, що знімає власну ногу
  at(x, y, s, 0, () => {
    courtier(0, 0, 1, 3, t, { i: 6, happy: true });
    at(-4, -236, 1, .5 + .04 * Math.sin(t * 5), () => { rect(20, -40, 150, 100, '#2b2233', 9, 14); path('M80,60 L60,120 L130,120 L120,60Z', STEELD, 8); ell(96, 132, 40, 20, '#7fc0d8', 7); ell(46, -62, 34, 34, '#2b2233', 8); ell(128, -62, 34, 34, '#2b2233', 8); });
    text('?', 120, -420, 90, GOLDL, INK, 10);
  });
}
function s3marx(t) {
  const fly = seg(t, 150.96, 152.12), back2 = t > 148.84;
  const [cx, cy, z, rot] = shots(t, [[148.7, 430, 1000, 1.24, -.05, .0], [149.5, 540, 920, .98, .02], [150.55, 620, 760, 1.16, -.04], [150.96, 500, 760, .96, .05], [152.05, 600, 700, 1.12, -.02]], .26);
  cam(cx, cy, z, rot, () => {
    skyBg('#1d1430', '#4a2a5a', '#c8605a', '#f6c25a'); burst(760, 600, -t * .1, 'rgba(255,230,170,.14)', 26); halftone(-600, -600, 2300, 3100);
    // паперовий задник із намальованим Марсом
    const bd = 'M-60,180 H1140 V1330 Q540,1420 -60,1330Z';
    path(bd, lg(0, 180, 0, 1400, '#f6c9a0', '#e8906a', '#a8503a'), 11);
    ctx.save(); ctx.clip(new Path2D(bd)); for (let i = 0; i < 6; i++) ell(rand(i + 4) * 1080, 320 + rand(i) * 900, 60 + rand(i + 9) * 90, 40 + rand(i) * 50, 'rgba(150,60,40,.35)', 6); for (let i = 0; i < 9; i++) sparkle(rand(i + 2) * 1080, 220 + rand(i + 7) * 300, 26, t, i); skyline(1360, t, 0, 41, '#8a4a5a', '#a05a5a', 60, 240, 100); ctx.restore();
    for (const x of [-30, 1110]) { line(`M${x},150 V1520`, 30); line(`M${x},150 V1520`, 16, STEELD); }
    if (t > 151.22) { const d = 'M80,250 L190,210 L230,260 L340,240 L310,340 L390,400 L290,440 L300,540 L200,480 L100,520 L130,410 L40,370 L120,330Z'; path(d, '#140e2a', 10); ctx.save(); ctx.clip(new Path2D(d)); for (let i = 0; i < 24; i++) star(60 + rand(i) * 340, 220 + rand(i + 3) * 320, 9, CREAM, t + i, 4); ctx.restore(); }
    rect(-400, 1400, 1900, 900, '#3a2826', 10); for (let i = 0; i < 5; i++) line(`M${-200 + i * 320},1470 q200,${110 + 20 * Math.sin(t * 2 + i)} 340,10 t300,60`, 14, INK);
    for (let i = 0; i < 4; i++) { const x = 90 + i * 300; at(x, 70, 1, Math.sin(t * 2 + i) * .2, () => { line('M0,-200 V0', 12, STEELD); path('M-56,0 H56 L84,80 H-84Z', '#2b2233', 9); ell(0, 82, 82, 20, '#fffbe6', 6); }); }
    gags(t, { seed: 19, n: 6, s: .42, kinds: ['cowChute', 'dogBand', 'paperPilot', 'moleBrick', 'penguinRocket'], y0: 300, y1: 1200, top: 110 });
    // Капітал: байдуже поправляє монокль
    const mono = eio(seg(t, 151.3, 151.6)), bob = Math.sin((t - DROP) / BEAT * Math.PI) * 12;
    const c = { x: 660, y: 680 - 6 * pulse(t), s: .58 };
    const hl = { x: -470, y: 90 + bob, pose: 'point', rot: -.06, s: 1.3, item: (x, y) => marsPlanet(x + 36, y - 175 - 118, 118, t, { rot: t * 5 }) };
    const hr = mono > 0 ? { x: lerp(440, 236, mono), y: lerp(160, -10, mono), wx: lerp(440, 310, mono), wy: lerp(230, 40, mono), cx: 520, cy: 360, pose: 'pinch', rot: lerp(.2, -1.5, mono), s: 1.15, flip: 1 }
      : { x: 440, y: 160 - bob, pose: 'grip', rot: .14, s: 1.25, item: (x, y) => chocoBar(x, y - 190, .68, .1, 'SNICKERS') };
    capital({ t, ...c, arms: 0, hl, hr, ll: { x: -240, y: 700, pose: 'fist', rot: -.3 }, mood: 'smug', lid: mono > .5 ? .55 : .2, brow: mono * 16, look: [mono > .3 ? .3 : -.7, mono > .3 ? 0 : .5], yaw: mono > .3 ? 0 : -.2 });
    fan3(985, 1130, .72, t);
    // знімальна група
    at(905, 1655, .8, 0, () => { courtier(0, 0, 1, 2, t, { i: 3, happy: true }); at(-60, -300, 1, -.34, () => { rect(-150, -80, 220, 150, '#2b2233', 10, 20); path('M-150,-40 L-230,-80 V70 L-150,30Z', '#453658', 9); ell(-232, -5, 26, 76, '#7fc0d8', 8); for (const [x, r] of [[-90, 66], [30, 72]]) { ell(x, -148, r, r, '#2b2233', 9); for (let k = 0; k < 4; k++) ell(x + Math.cos(t * 7 + k * 1.57) * r * .55, -148 + Math.sin(t * 7 + k * 1.57) * r * .55, 11, 11, CREAM, 0); } if ((t * 2) % 1 < .6) ell(44, -46, 15, 15, RED, 4); }); });
    // кіт під кріслом: пам'ять про PART 02
    line(`M360,1590 q90,${20 * Math.sin(t * 4)} 110,-70`, 30); line(`M360,1590 q90,${20 * Math.sin(t * 4)} 110,-70`, 15, '#cfc8bd');
    directorChair(290, 1390, t);
    selfFilmer(560, 1650, .68, t);
    // Маркс: сидить і командує, потім вентилятор несе його крізь декорації
    let mx = 290, my = 1140, mr = 0, ms = .72;
    if (fly > 0) {
      const P = [[290, 1140], [150, 760], [230, 370], [90, 300], [330, 830], [290, 1140]], u = fly * (P.length - 1), i = Math.min(P.length - 2, Math.floor(u)), f = eio(u - i);
      mx = lerp(P[i][0], P[i + 1][0], f); my = lerp(P[i][1], P[i + 1][1], f); mr = Math.sin(fly * Math.PI * 4) * .55; ms = .72 - .18 * Math.sin(fly * Math.PI);
      for (let n = 0; n < 9; n++) { const q = frac(t * 2.6 + n / 9); line(`M${900 - q * 900},${700 + n * 70 - q * 160} h-${90 + n * 6}`, 8, 'rgba(255,250,230,.7)'); }
    }
    const talk = .35 + .55 * Math.abs(Math.sin(t * 11));
    at(mx, my, 1, mr, () => {
      marx(0, 0, ms, t, { look: [.9, -.5], talk, joy: fly > 0 && fly < 1 ? .2 : 0 });
      // навушники
      line(`M${-196 * ms},${-112 * ms} C${-200 * ms},${-340 * ms} ${200 * ms},${-340 * ms} ${196 * ms},${-112 * ms}`, 26 * ms); line(`M${-196 * ms},${-112 * ms} C${-200 * ms},${-340 * ms} ${200 * ms},${-340 * ms} ${196 * ms},${-112 * ms}`, 13 * ms, BRASS);
      for (const sd of [-1, 1]) { rect(sd * 188 * ms - 34 * ms, -150 * ms, 68 * ms, 110 * ms, '#2b2233', 8, 26 * ms); ell(sd * 188 * ms, -96 * ms, 16 * ms, 30 * ms, RED, 4); }
      // мегафон і сценарій
      const lift = Math.sin(t * 9) * 16;
      marxArm(0, 0, ms, 1, 186 * ms, 66 * ms + lift, 'grip', t);
      at(196 * ms, 30 * ms + lift, ms, -.18, () => { path('M-20,-24 L150,-96 V96 L-20,24Z', RED, 10); ell(150, 0, 26, 98, CREAM, 9); rect(-62, -28, 46, 56, CREAM, 8, 10); for (let k = 0; k < 3; k++) { const q = frac(t * 2.4 + k / 3); ctx.save(); ctx.globalAlpha = 1 - q; line(`M${180 + q * 90},${-60 - q * 30} q${40},60 0,${120 + q * 60}`, 9, CREAM); ctx.restore(); } });
      marxArm(0, 0, ms, -1, -150 * ms, 190 * ms, 'grip', t);
      at(-180 * ms, 190 * ms, ms, -.2 + .1 * Math.sin(t * 7), () => { rect(-78, -104, 156, 208, CREAM, 8, 8); for (let k = 0; k < 8; k++) line(`M-58,${-78 + k * 23} h${100 - (k % 3) * 24}`, 6, '#8a8078'); });
    });
    if (fly > .12) for (let n = 0; n < 10; n++) { const q = seg(fly, .12 + n * .05, 1); if (q > 0 && q < 1) at(260 - q * 200 + Math.sin(n * 7) * 130 * q, 1240 - q * 760 + Math.cos(n * 5) * 120, .5, q * 9 + n, () => { rect(-56, -74, 112, 148, CREAM, 8, 6); for (let k = 0; k < 4; k++) line(`M-36,${-44 + k * 26} h70`, 6, '#8a8078'); }); }
  });
}
