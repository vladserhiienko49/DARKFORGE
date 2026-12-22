// 95.2–113.7: черга до черевика й рекламна зйомка

// 8. «Мои ботинки лижут министры и вожди»
function bigBoot(x, y, t) {   // (x,y) = каблук знизу; носок дивиться ліворуч
  at(x, y, 1, 0, () => {
    const d = 'M150,-470 L-110,-470 C-104,-360 -108,-280 -124,-232 C-170,-176 -250,-168 -320,-146 C-400,-120 -404,-60 -382,-28 L190,-28 C206,-120 196,-220 160,-320Z';
    path(d, lg(-380, -400, 190, 0, '#7a4a3a', '#2a1a18', '#0f0808', '#3a2420'), 13);
    ctx.save(); ctx.clip(new Path2D(d)); soft(-270, -108, 90, 40, '255,255,255', .7, -.3); soft(-60, -320, 26, 130, '255,255,255', .45); soft(120, -150, 30, 110, '255,190,150', .3); ctx.restore();
    line('M-280,-134 q60,-30 130,-32', 9, 'rgba(255,255,255,.8)'); line('M-116,-236 C-40,-200 90,-210 164,-300', 6, 'rgba(255,230,200,.35)');
    rect(-400, -32, 600, 34, '#5a2f22', 10, 14); rect(80, 0, 120, 28, INK, 0, 8);
    rect(-140, -488, 312, 52, lg(0, -488, 0, -436, GOLDL, GOLD, GOLD2), 10, 18);
    rect(-116, -262, 130, 84, GOLD, 9, 14); rect(-92, -242, 82, 44, '#2a1a18', 6, 8); line('M-52,-258 v70', 9, GOLDL);
  });
}
const QUEUE = Array.from({ length: 15 }, (_, i) => {
  const p = i / 14, q = 1 - Math.pow(1 - p, 1.8);
  return { x: lerp(120, 330, q) + Math.sin(i * 1.9) * 70 * (1 - q), y: lerp(1650, 880, q), s: lerp(.82, .13, q), kind: (i * 3 + 1) % 5, i, p };
});
const QUEUE2 = Array.from({ length: 11 }, (_, i) => {
  const p = i / 10, q = 1 - Math.pow(1 - p, 1.8);
  return { x: lerp(1010, 760, q) + Math.sin(i * 2.3) * 50 * (1 - q), y: lerp(1640, 882, q), s: lerp(.72, .12, q), kind: (i * 2 + 3) % 5, i: i + 3, p };
});
function p8(t) {
  const out = eio(seg(t, 95.22, 96.2)), along = eio(seg(t, 96.0, 96.45)) * (1 - eio(seg(t, 96.45, 96.9)));
  const z = lerp(1.75, 1, out) * (1 + .012 * pulse(t)), v = singAt(t);
  cam(lerp(330, 540, out) - 60 * along, lerp(1240, 960, out) - 70 * along, z, .02 * Math.sin((t - 95.2) * 1.5), () => {
    skyBg('#3a1420', '#8e1f3a', '#d9704a', '#f6c98a'); burst(560, 700, t * .08, 'rgba(255,220,150,.18)', 26); halftone(-500, -500, 2100, 2900);
    for (const x of [-140, 40, 1040, 1220]) { rect(x - 46, -300, 92, 1200, lg(x - 46, 0, x + 46, 0, '#d9b98c', '#fdf0d0', '#a98a60'), 9); rect(x - 70, 870, 140, 50, '#d9b98c', 9); }
    for (const s of [-1, 1]) path(`M${540 + s * 800},-300 H${540 + s * 420} Q${540 + s * 470},300 ${540 + s * 560},560 Q${540 + s * 640},380 ${540 + s * 800},640Z`, DRED, 10);
    // підлога й килим
    path('M-300,880 H1400 V2200 H-300Z', lg(0, 880, 0, 1900, '#7a5a4a', '#3a2826'), 9);
    path('M420,884 H700 L1240,2100 H-160Z', '#8e1f1d', 9); path('M452,884 H668 L1100,2100 H-20Z', RED, 4);
    const domino = p => eio(seg(t, 98.5 + p * .34, 98.78 + p * .34));
    const guest = q => courtier(q.x, q.y, q.s, q.kind, t, { i: q.i, bow: domino(q.p), ticket: q.i % 2 === 0, look: q.x < 540 ? 1 : -1, happy: domino(q.p) > .5 });
    for (let i = QUEUE.length - 1; i > 2; i--) guest(QUEUE[i]);
    for (let i = QUEUE2.length - 1; i > 1; i--) guest(QUEUE2[i]);
    // Капітал угорі: байдужий, поправляє запонку
    const c = { x: 580, y: 360 - 5 * pulse(t), s: .5 };
    const flick = hit(t, 98.46, 7), fiddle = Math.sin(t * 7) * 14;
    // нога й манжет
    for (const sd of [-1, 1]) path(`M${580 + sd * 6},780 L${580 + sd * 130},780 L${590 + sd * 118},945 L${590 + sd * 14},945Z`, lg(450, 0, 710, 0, '#5b4872', NAVY, '#1d1726'), 10); line('M515,800 L528,930 M648,800 L652,930', 4, 'rgba(243,228,196,.35)');
    at(800, 1330, .55, .05, () => bigBoot(0, 0, t));
    capital({ t, ...c, arms: 0, hl: { x: -200, y: 470 - 50 * flick, pose: 'fist', rot: -1.45, s: 1.6, cx: -470, cy: 620 }, hr: { x: 100 + fiddle, y: 370 - 70 * flick, pose: 'pinch', rot: -2.0, s: 1.4, cx: 500, cy: 560 },
      sing: v, mood: 'smug', lid: .5 - .2 * flick, brow: 22 + 20 * flick, pitch: -.2, look: [.7, t > 98.46 ? .9 : -.25], tilt: -.06, nod: 6 * v });
    { const [ux, uy] = CP(c, 0, 470 - 50 * flick); ell(ux + 4 + fiddle * .5, uy, 13, 13, GOLDL, 4); sparkle(ux + 4, uy - 6, 24, t, 3); }
    bigBoot(590 - 4 * flick, 1372 - 22 * flick, t);
    // спалах софіта на носку
    sparkle(290, 1262, 34, t, 1); sparkle(520, 1080, 22, t, 2);
    for (let i = 2; i > 1; i--) guest(QUEUE[i]);
    // оксамитовий канат
    for (const x of [60, 250]) { rect(x - 12, 1360, 24, 200, GOLD, 8, 10); ell(x, 1356, 26, 26, GOLDL, 7); ell(x, 1566, 46, 14, GOLD2, 7); }
    line('M60,1372 Q155,1452 250,1372', 30); line('M60,1372 Q155,1452 250,1372', 16, DRED);
    // міністр старанно полірує носок язиком
    const lick = eio(seg(t, 96.15, 96.5)), rub = Math.sin(t * 13) * 30 * seg(t, 96.45, 96.55);
    if (lick > 0) { const mx = lerp(-220, 95, lick) + rub * .4, my = 1520, hx = mx + 46, hy = 1300;
      courtier(mx, my, .72, 0, t, { i: 1, bow: Math.max(.32, domino(0)), tongue: true, look: 1, kneel: 1 });
      const tx = 262 + rub;
      path(`M${hx - 12},${hy + 6} C${hx + 40},${hy + 4} ${tx - 40},${hy - 22} ${tx},${hy - 6} C${tx + 24},${hy + 8} ${tx},${hy + 30} ${tx - 30},${hy + 18} C${hx + 50},${hy + 34} ${hx + 10},${hy + 38} ${hx - 14},${hy + 26}Z`, '#e8878d', 7);
      line(`M${tx - 44},${hy + 4} q28,-10 50,0`, 4, '#b8555f'); for (let i = 0; i < 3; i++) sparkle(tx + 30 + i * 34, hy - 40 - i * 14, 14, t, i + 4); }
    // король на колінах простягає руку й чекає дозволу доторкнутися
    const kg = eout(seg(t, 96.6, 97.05)); if (kg > 0) { const kx = lerp(-260, 400, kg);
      courtier(kx, 1660, .72, 1, t, { i: 0, kneel: 1, bow: domino(0) * .8, sad: true, look: 1 });
      const tremble = Math.sin(t * 17) * 6; arm(kx + 34, 1505, kx + 70 + tremble, 1400, { w: 34, len: 74, sleeve: '#8e1f3a', fore: '#8e1f3a', roll: false, pose: 'open', rot: .15, t }); }
    // другий несе золоту гуску, третій — завод на таці
    const g2 = eout(seg(t, 96.9, 97.35)); if (g2 > 0) { courtier(lerp(-260, 640, g2), 1690, .76, 3, t, { i: 2, bow: domino(0), happy: true }); goose(lerp(-180, 610, g2), 1515 - 6 * Math.abs(Math.sin(t * 8)), 1.05, t); }
    const g3 = eout(seg(t, 97.2, 97.65)); if (g3 > 0) { courtier(lerp(1300, 920, g3), 1690, .74, 4, t, { i: 4, bow: domino(0), look: -1 }); factoryTray(lerp(1240, 850, g3), 1510, 1.05, t); }
    // крадькома селфі з черевиком
    const sf = back(seg(t, 97.95, 98.2)) * (1 - seg(t, 98.46, 98.6));
    if (sf > 0) { const sx = lerp(1250, 930, sf), sy = 1420;
      courtier(sx, sy, .62, 2, t, { i: 5, look: -1, happy: true });
      arm(sx - 40, sy - 210, sx - 120, sy - 250, { w: 30, len: 80, sleeve: '#3f6b4a', fore: '#3f6b4a', roll: false, pose: 'grip', t });
      at(sx - 150, sy - 290, 1, -.2, () => { rect(-48, -80, 96, 160, INK, 7, 18); rect(-38, -66, 76, 132, '#7fc0d8', 0, 8); at(8, 30, .16, 0, () => bigBoot(0, 0, t)); ell(0, -72, 6, 6, CREAM, 0); });
      if (t >= 98.2 && t < 98.34) { star(sx - 150, sy - 370, 130 * (1 - seg(t, 98.2, 98.34)) + 30, '#fff', t * 9, 9); } }
    // туман розходиться
    const part = eio(seg(t, 95.22, 95.75));
    if (part < 1) for (const s of [-1, 1]) for (let i = 0; i < 9; i++) soft(330 + s * (120 + part * 760 + rand(i) * 180), 720 + i * 120 + rand(i + 5) * 60, 260 + rand(i + 2) * 120, 150 + rand(i + 3) * 70, '222,214,232', .9 * (1 - part));
  });
  if (t >= 98.2 && t < 98.34) { ctx.fillStyle = `rgba(255,255,255,${.35 * (1 - seg(t, 98.2, 98.34))})`; ctx.fillRect(0, 0, W, H); }
}

// 9. Реклама: одна послідовність
function studio(t) {
  skyBg('#2b1648', '#8e1f3a', '#c8362c', '#f0b23a'); burst(560, 820, t * .1, 'rgba(255,230,170,.16)', 28); halftone(-500, -500, 2100, 2900);
  path('M90,330 Q90,230 200,230 H920 Q1030,230 1030,330 V1330 Q1030,1520 1400,1640 H-300 Q90,1520 90,1330Z', lg(0, 230, 0, 1640, '#f8ecd0', '#f3e4c4', '#d9b98c'), 10);
  path('M-300,1600 H1400 V2200 H-300Z', '#3a2826', 9);
  for (const s of [-1, 1]) at(540 + s * 500, 250, 1, -s * .5, () => { line('M0,0 V-400', 16, STEELD); path('M-90,-20 H90 L130,120 H-130Z', '#2b2233', 10); ell(0, 122, 128, 32, '#fffbe6', 7); });
  for (const s of [-1, 1]) glow(540 + s * 440, 430, 330, '255,250,220', .5 + .2 * pulse(t));
}
function clapper(x, y, s, t, snap) {
  at(x, y, s, -.08, () => {
    rect(-110, -20, 220, 140, '#2b2233', 9, 8); for (let i = 0; i < 3; i++) line(`M-86,${18 + i * 34} H86`, 6, CREAM);
    at(-110, -22, 1, -.6 * (1 - snap), () => { rect(0, -40, 220, 40, CREAM, 8, 6); for (let i = 0; i < 5; i++) path(`M${14 + i * 44},-40 h22 l-22,40 h-22Z`, INK, 0); });
  });
}
function marxArm(mx, my, ms, side, wx, wy, pose, t) { arm(mx + side * 165 * ms, my + 170 * ms, wx, wy, { w: 86 * ms, len: 170 * ms, sleeve: '#241c2c', fore: '#241c2c', roll: false, pose, t, hs: 1.15 * ms, bend: side < 0 ? 1 : -1 }); }
function powder(c, k) {   // пудра на трьох обличчях: очі й рот лишаються чистими
  if (k <= 0) return;
  ctx.save(); ctx.globalAlpha = Math.min(1, k);
  const [x0, y0] = CP(c, 0, 0), S = c.s;
  const faceM = new Path2D(); faceM.ellipse(x0, y0 + 30 * S, 138 * S, 182 * S, 0, 0, 7);
  for (const s of [-1, 1]) faceM.ellipse(x0 + s * 80 * S, y0 - 32 * S, 58 * S, 36 * S, 0, 0, 7);
  faceM.ellipse(x0, y0 + 150 * S, 92 * S, 56 * S, 0, 0, 7);
  ctx.fillStyle = 'rgba(252,247,238,.86)'; ctx.fill(faceM, 'evenodd');
  for (const s of [-1, 1]) { ell(x0 + s * 222 * S, y0 + 34 * S, 56 * S, 112 * S, 'rgba(252,247,238,.62)', 0);
    line(`M${x0 + s * 80 * S - 62 * S},${y0 - 32 * S} a${62 * S},${40 * S} 0 1,0 ${124 * S},0 a${62 * S},${40 * S} 0 1,0 ${-124 * S},0`, 4, 'rgba(120,90,80,.55)'); }
  for (let i = 0; i < 46; i++) { const a = rand(i + 3) * 6.283, r = 1 + rand(i + 9) * .6, out = .3 * (1 - k);
    ell(x0 + Math.cos(a) * 250 * S * (r + out), y0 + Math.sin(a) * 190 * S * r, (5 + rand(i) * 13) * S, (5 + rand(i) * 12) * S, 'rgba(252,247,238,.9)', 0); }
  ctx.restore();
}
function poster(x, y, w, h, t, i) {
  rect(x - w / 2 - 8, y - h / 2 - 8, w + 16, h + 16, GOLD, 8, 8);
  ctx.save(); ctx.beginPath(); ctx.rect(x - w / 2, y - h / 2, w, h); ctx.clip();
  ctx.fillStyle = [RED, TEAL, '#8a4a9e', GOLD2][i % 4]; ctx.fillRect(x - w / 2, y - h / 2, w, h); burst(x, y, i, 'rgba(255,240,200,.2)', 14);
  if (i === 7) {   // підказка: замість обличчя чиєсь велике око
    ell(x, y, w * .46, h * .2, '#fff6e4', 6); ell(x, y, w * .14, w * .14, '#3f8a80', 4); ell(x, y, w * .07, w * .07, INK, 0); line(`M${x - w * .44},${y - h * .26} q${w * .44},${-h * .12} ${w * .88},0`, 16, '#c8672c');
  } else capital({ t: i * 1.7, x, y: y + h * .12, s: w / 820, body: false, mood: i % 3 === 1 ? 'greed' : 'smug', brow: (i % 2) * 20, lid: .2, wink: i % 4 === 2 ? 1 : 0 });
  ctx.restore();
}
function p9(t) {
  const v = singAt(t);
  const A = t < 101.07, C = t >= 103.07 && t < 106.76, D = t >= 106.76 && t < 108.7, E = t >= 108.7 && t < 110.69, F = t >= 110.69;
  // камера: батончик -> майданчик -> переглядка -> пекшот -> дуга -> свинка
  let cx = 540, cy = 960, z = 1, rot = .012 * Math.sin(t * 1.3);
  const bar0 = [850, 750];
  if (A) { const k = eio(seg(t, 99.9, 100.9)); cx = lerp(bar0[0] - 40, 540, k); cy = lerp(bar0[1], 960, k); z = lerp(1.55, 1, k); }
  else if (t < 103.07) { rot = lerp(-.06, .06, eio(seg(t, 101.07, 103.07))); z = 1.04; }
  else if (C) { const k = eio(seg(t, 103.07, 103.6)); cx = lerp(540, 480, k); cy = lerp(960, 920, k); z = lerp(1.04, 1.26, k) + .08 * eio(seg(t, 105.2, 105.6)); }
  else if (D) { z = 1.04 + .08 * back(seg(t, 107.65, 107.95)); }
  else if (E) { rot = lerp(.08, -.08, eio(seg(t, 108.7, 110.69))); z = 1.05; cy = 1000; }
  else { const k = eio(seg(t, 111.6, 112.2)) * (1 - eio(seg(t, 112.75, 113.2))); cy = lerp(960, 1180, k); z = lerp(1, 1.55, k); }
  cam(cx, cy, z * (1 + .01 * pulse(t)), rot, () => {
    studio(t);
    const low = E || F, lk = eio(seg(t, 108.7, 109.0));
    const c = { x: lerp(560, 560, lk), y: lerp(820, 730, lk) - 8 * pulse(t), s: lerp(.66, .62, lk) };
    // стан Капітала
    const snick = (x, y) => chocoBar(x, y - 200, .8, .1, 'SNICKERS');
    const rise = back(seg(t, 99.45, 100.1)), fly = eio(seg(t, 101.45, 102.11));
    let hr = { x: lerp(330, 450, rise), y: lerp(520, 120, rise), pose: 'grip', rot: .15, s: 1.3, item: snick, front: false };
    const planetR = 172, mars = (x, y) => marsPlanet(x, y - planetR * .9, planetR * (1 + .03 * pulse(t)), t, { rot: Math.sin(t) * .1 });
    let hl = { x: -520, y: lerp(420, 330, fly), pose: 'open', rot: lerp(-.4, -1.2, fly), s: 1.3, item: t >= 102.11 ? mars : undefined };
    let ll = undefined, lr = undefined, mood = 'smug', lid = .18, brow = v * 14, look = [0, 0], wink = 0, yaw = 0, spread = 0, fan = 0, visR, singR;
    if (A) yaw = .7 * eio(seg(t, 99.9, 100.3));
    else if (t < 103.07) { spread = 30 * Math.abs(Math.sin(t * 9)); fan = .1 * Math.sin(t * 12); yaw = -.5 * fly; look = [-.9 * fly, -.2]; brow += 24; }
    else if (C) { const at1 = seg(t, 103.3, 103.7); look = [-.9 * at1, .9 * at1]; yaw = -.55 * at1; wink = eio(seg(t, 105.28, 105.45)) * (1 - seg(t, 106.0, 106.15)); mood = 'smug';
      if (t >= 105.7 && t < 106.4) ll = { x: -215, y: 660, pose: 'point', rot: -1.75, s: 1.5 }; }
    else if (D) { mood = 'smug'; brow += 20 * back(seg(t, 107.65, 107.95)); yaw = .3;
      const bite = eio(seg(t, 107.9, 108.25));
      hr = { x: lerp(450, 420, bite), y: lerp(120, 280, bite), pose: 'grip', rot: lerp(.15, -.5, bite), s: 1.3, item: (x, y) => { at(x, y - 40, .8, lerp(.1, -.75, bite), () => { ctx.save(); const eaten = 170 * seg(t, 108.3, 108.6); ctx.beginPath(); ctx.moveTo(-200, -260 + eaten); for (let i = 0; i <= 8; i++) ctx.lineTo(-90 + i * 22, -250 + eaten + (i % 2) * 36 * (eaten > 0)); ctx.lineTo(200, -260 + eaten); ctx.lineTo(200, 300); ctx.lineTo(-200, 300); ctx.closePath(); ctx.clip(); chocoBar(0, -80, 1, 0, 'SNICKERS'); ctx.restore(); }); } };
      if (t > 108.2) { visR = null; singR = .3 + .5 * Math.abs(Math.sin(t * 16)); } }
    else if (E) { hl = { x: -470, y: 60 + 40 * pulse(t), pose: 'open', rot: -.6, s: 1.35 }; hr = { x: 470, y: 60 + 40 * pulse(t), pose: 'point', rot: .4, s: 1.35 }; look = [0, .9]; mood = 'sing'; brow += 16; }
    else { const take = eio(seg(t, 112.5, 112.95));
      hr = { x: 470, y: 60, pose: 'open', rot: .5, s: 1.3 };
      hl = { x: lerp(-470, -190, take), y: lerp(60, 520, take), pose: 'open', rot: lerp(-.6, .5, take), s: 1.35, item: t >= 112.5 && t < 113.0 ? (x, y) => porcPig(x + 40, y - 40, .55) : undefined, front: true };
      if (t >= 113.0) hl = { x: -190, y: 520, pose: 'fist', rot: .4, s: 1.35 };
      look = [t < 112.5 ? 0 : -.3, .9]; mood = t < 111.6 ? 'sing' : 'smug'; brow += 30 * hit(t, 111.6, 3); }
    capital({ t, ...c, arms: 0, hl, hr, ll, lr, sing: v, mood, lid: v > .6 ? .45 : lid, brow, look, wink, winkSide: -1, yaw, spread, fan, visR, singR, nod: 10 * v + 6 * pulse(t), tilt: yaw * .06 });
    if (A && t > 100.0) for (const [dx, dy, i] of [[-70, -260, 0], [90, -60, 1]]) sparkle(850 + dx, 870 + dy, 26, t, i);
    if (t >= 101.45 && t < 102.11) { const [hx, hy] = CP(c, -520, 330 - planetR * .9); const k = ein(fly); marsPlanet(lerp(-250, hx, k), lerp(150, hy, k), planetR * c.s, t, { rot: (1 - k) * 3 }); }
    boom(235, 870, t, 102.11, { kind: 'conf', n: 22, v: 560 });
    if (t > 108.25 && t < 108.7) for (let i = 0; i < 6; i++) { const [rx, ry] = CP(c, 340, 150); const q = (t * 2.2 + i / 6) % 1; rect(rx - 30 + i * 12, ry + q * q * 200, 12, 12, '#7a4020', 3); }
    // пудра: чхає — і всі три обличчя білі; потім рум'янець валиком
    const pw = t >= 106.2 && t < 106.95 ? seg(t, 106.2, 106.27) * (1 - seg(t, 106.55, 106.95)) : 0; powder(c, pw);
    if (t >= 106.2 && t < 106.6) for (let i = 0; i < 14; i++) { const q = seg(t, 106.2, 106.6); const a = i * .45; ctx.save(); ctx.globalAlpha = .7 * (1 - q); ell(330 + Math.cos(a) * q * 330, 1000 - Math.abs(Math.sin(a)) * q * 260, 40 + q * 50, 34 + q * 40, '#fff', 0); ctx.restore(); }

    // планета на крутному подіумі: бант, пульверизатор, марсохід, сюрприз усередині
    if (low) {
      const px = 560, py = 1180, R = 150 * back(seg(t, 108.75, 109.0)), wrap = t < 110.95 ? eout(seg(t, 108.85, 109.15)) : 0;
      // подіум
      path('M400,1330 H720 L760,1470 H360Z', lg(360, 0, 760, 0, GOLD2, GOLDL, GOLD2), 10); ell(560, 1330, 170, 34, BRASS, 8); for (let i = 0; i < 6; i++) { const a = t * 3 + i * 1.047; if (Math.sin(a) > -.1) ell(560 + Math.cos(a) * 150, 1340 + Math.sin(a) * 22, 13, 13, CREAM, 4); }
      const split1 = eio(seg(t, 111.45, 111.85)), split2 = eio(seg(t, 112.0, 112.3));
      if (t < 111.45) marsPlanet(px, py, R, t, { wrap, rot: Math.sin(t * 3) * .12, bow: wrap > .9 ? back(seg(t, 109.0, 109.25)) : 0, cap: t < 110.95 ? back(seg(t, 109.3, 109.55)) : 0, tab: wrap > .9 ? eio(seg(t, 110.42, 110.69)) * 1.4 : undefined });
      else {
        if (split1 < 1) marsPlanet(px, py, R, t, { split: split1 || .001 });
        if (split2 < .02) marsPlanet(px, py + 10, 92 * back(seg(t, 111.45, 111.75)), t, {});
        else if (split2 < 1) marsPlanet(px, py + 10, 92, t, { split: split2 });
        if (split2 > .2 && t < 112.5) { glow(px, py, 240, '255,240,180', .8); porcPig(px, py + 20 - 14 * Math.abs(Math.sin(t * 7)), .55 * back(seg(t, 112.05, 112.3))); for (let i = 0; i < 4; i++) sparkle(px + Math.cos(i * 1.57 + t) * 160, py + Math.sin(i * 1.57 + t) * 120, 26, t, i); }
      }
       if (t > 109.55 && t < 110.4) for (let i = 0; i < 18; i++) { const q = (t * 2.2 + i / 18) % 1; ctx.save(); ctx.globalAlpha = 1 - q; if (i % 3) ell(px + 110 + q * 320, py - 190 - q * 180 + Math.sin(i * 5) * q * 160, 10 + q * 18, 9 + q * 15, 'rgba(232,135,141,.75)', 0); else at(px + 110 + q * 340, py - 190 - q * 200 + Math.sin(i * 5) * q * 170, .5 + q, q * 7 + i, () => { path('M-26,-10 L-8,-28 L22,-18 L28,10 L4,26 L-22,16Z', '#9a6a52', 5); ell(-4, -4, 7, 6, '#6d4636', 0); }); ctx.restore(); }
      // марсохід шукає, де відкрити обгортку
      if (t > 109.1 && t < 111.3) { const k = seg(t, 109.1, 110.35), a = lerp(-2.6, .35, k) + (k < 1 ? Math.sin(t * 7) * .18 : 0); const jump = seg(t, 110.95, 111.3);
        rover(px + Math.cos(a) * (R + 36) + jump * 260, py + Math.sin(a) * (R + 36) - Math.sin(jump * Math.PI) * 180, .85, t, a + 1.571 + jump * 5); if (k < 1 && (t * 3) % 1 < .5) text('?', px + Math.cos(a) * (R + 120), py + Math.sin(a) * (R + 120), 60, GOLDL, INK, 9); }
      if (t >= 110.95) { const k = seg(t, 110.95, 111.6); if (k < 1) for (let i = 0; i < 9; i++) at(px + Math.cos(i * .7) * k * 520, py + Math.sin(i * .7) * k * 420 + k * k * 300, 1 - k * .4, k * 8 + i, () => path('M-60,-30 L60,-44 L40,34 L-46,40Z', i % 2 ? RED : GOLD, 6)); }
    }
    // Маркс — піар-менеджер
    let mx = 190, my = 1340, ms = .56; const talk = v < .1 ? .5 * Math.abs(Math.sin(t * 9)) : .2, mo = { look: [1, -.6], talk, joy: 0 };
    if (t >= 101.9 && t < 102.9) { const r = back(seg(t, 102.11, 102.35)) * (1 - seg(t, 102.6, 102.9)); mx -= 60 * r; my += 20 * r; }
    if (C) { const k = eio(seg(t, 103.07, 103.6)); mx = lerp(190, 215, k); my = lerp(1340, 1150, k); ms = lerp(.56, .48, k); mo.look = [1, -.8]; mo.joy = seg(t, 105.74, 105.9) * (1 - seg(t, 106.1, 106.2)); }
    if (t >= 106.2 && t < 106.5) mo.talk = 1;
    if (D) mo.look = t > 108.2 ? [0, 1] : [1, -.7];
    if (F) { const k = seg(t, 112.6, 112.9); mx = lerp(180, 200, k); mo.look = [1, -.5]; }
    marx(mx, my, ms, t, mo);
    if (t < 101.2) { const snap = eio(seg(t, 99.14, 99.3)); clapper(mx + 110, my + 30, .9, t, snap); marxArm(mx, my, ms, 1, mx + 100, my + 130, 'grip', t); if (t >= 99.3 && t < 99.5) star(mx + 110, my - 20, 60 * (1 - seg(t, 99.3, 99.5)) + 14, GOLDL, t * 8, 8);
      const beckon = Math.sin(t * 14) * 26; if (t > 99.5) marxArm(mx, my, ms, -1, mx - 120, my - 40 + beckon, 'open', t); }
    else if (t >= 102.11 && t < 103.07) { const r = seg(t, 102.11, 102.35); for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 150, my + lerp(150, -40, r), 'open', t); }
    else if (C && t < 105.95) { const k = eio(seg(t, 103.3, 103.8)), wx = lerp(mx + 120, 330, k), wy = lerp(my + 100, 915, k); marxArm(mx, my, ms, 1, wx, wy, 'grip', t);
      at(wx + 20, wy - 70, 1, -.2, () => { rect(-44, -56, 88, 112, STEEL, 8, 14); gauge(0, -8, 30, .4 + .4 * Math.sin(t * 7)); ell(0, -68, 22, 22, '#fffbe6', 6); }); }
    else if (C) { const dab = Math.sin(t * 24) * 26; marxArm(mx, my, ms, 1, 350 + dab, 930 - Math.abs(dab), 'grip', t); ell(385 + dab, 885 - Math.abs(dab), 52, 52, PINK, 8); for (let i = 0; i < 6; i++) ell(385 + dab + Math.cos(i) * 30, 885 - Math.abs(dab) + Math.sin(i) * 30, 9, 9, '#fff', 0); }
    else if (D && t < 106.95) { const roll = Math.sin(t * 26) * 90; marxArm(mx, my, ms, 1, 380, 960 + roll, 'grip', t); at(430, 900 + roll, 1, 0, () => { rect(-60, -26, 120, 52, '#e8578a', 8, 20); line('M0,26 V90', 9); }); }
    else if (D && t < 108.2) { const n = Math.floor(seg(t, 106.95, 108.2) * 4); marxArm(mx, my, ms, 1, mx + 140, my - 10, n % 2 ? 'open' : 'point', t); marxArm(mx, my, ms, -1, mx - 60, my + 120, 'pinch', t); }
    else if (D) marxArm(mx, my, ms, 1, mx + 40, my - 60, 'open', t);       // долоня в лоба
    else if (E) { for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 130 + (sd > 0 ? 60 : 0), my + 10 + Math.sin(t * 13 + sd) * 40, 'pinch', t); }
    else if (F && t < 113.32) { const beg = Math.sin(t * 11) * 8; if (t > 112.6) { line(`M${mx - 190},${my + 40} q190,${90 + beg} 390,-30 q-200,160 -350,60 q140,-160 330,-120`, 20); line(`M${mx - 190},${my + 40} q190,${90 + beg} 390,-30 q-200,160 -350,60 q140,-160 330,-120`, 9, '#5a4e80'); }
      for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 46, my + 60 + beg, 'open', t); if (t > 111.3) at(mx + 20, my - 140 * ms - 40, 1, .3, () => path('M-80,-10 L70,-44 L50,30 L-60,34Z', RED, 7)); }
    else if (F) marxArm(mx, my, ms, 1, 405, lerp(1270, 1420, eio(seg(t, 113.32, 113.55))), 'grip', t);
    // софіти падають, рубильник
    if (t > 112.6 && F) for (const [x, i] of [[300, 0], [860, 1]]) { const k = ein(seg(t, 112.6 + i * .2, 113.2 + i * .2)); at(x + i * 40, lerp(-200, 1500 - i * 60, k), 1, k * (i ? 2.6 : -2.2), () => { line('M0,0 V-200', 14, STEELD); path('M-70,-20 H70 L100,90 H-100Z', '#2b2233', 9); ell(0, 92, 98, 24, '#fffbe6', 6); }); boom(x + i * 40, 1500 - i * 60, t, 113.2 + i * .2, { kind: 'conf', n: 12, v: 420 }); }
    if (F) { const pull = eio(seg(t, 113.32, 113.55)); at(430, 1470, 1, 0, () => { rect(-60, 0, 120, 70, STEELD, 9, 12); at(0, 10, 1, lerp(-.6, .7, pull), () => { line('M0,0 V-170', 22); line('M0,0 V-170', 10, STEEL); ell(0, -180, 32, 32, RED, 8); }); }); }
    // стіна білбордів, що складається в гігантську голову
    if (t > 113.32) { const rise = eout(seg(t, 113.32, 113.55)), fold = ein(seg(t, 113.56, 113.74));
      for (let i = 0; i < 12; i++) { const gx = 180 + (i % 3) * 360, gy = 250 + Math.floor(i / 3) * 440; poster(lerp(gx, 540, fold), lerp(gy + (1 - rise) * 2000, 820, fold), 320 * (1 - .55 * fold), 400 * (1 - .55 * fold), t, i); } }
  });
}
