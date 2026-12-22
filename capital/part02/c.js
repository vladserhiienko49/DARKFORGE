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
  const v = singAt(t);
  const [qx, qy, qz, qr] = shots(t, [[95.22, 330, 930, 2.3, -.08, .06], [95.72, 300, 1330, 1.55, .06, .05], [96.3, 250, 1400, 1.5, -.07], [96.65, 390, 1440, 1.3, .06], [97.2, 740, 1500, 1.34, -.06], [97.9, 540, 960, 1, .02], [98.5, 540, 1150, .93, -.02]], .3);
  cam(qx, qy, qz, qr + .012 * Math.sin((t - 95.2) * 3), () => {
    skyBg('#3a1420', '#8e1f3a', '#d9704a', '#f6c98a'); burst(560, 700, t * .08, 'rgba(255,220,150,.18)', 26); halftone(-500, -500, 2100, 2900);
    for (const x of [-140, 40, 1040, 1220]) { rect(x - 46, -300, 92, 1200, lg(x - 46, 0, x + 46, 0, '#d9b98c', '#fdf0d0', '#a98a60'), 9); rect(x - 70, 870, 140, 50, '#d9b98c', 9); }
    for (const s of [-1, 1]) path(`M${540 + s * 800},-300 H${540 + s * 420} Q${540 + s * 470},300 ${540 + s * 560},560 Q${540 + s * 640},380 ${540 + s * 800},640Z`, DRED, 10);
    // підлога й килим
    path('M-300,880 H1400 V2200 H-300Z', lg(0, 880, 0, 1900, '#7a5a4a', '#3a2826'), 9);
    path('M420,884 H700 L1240,2100 H-160Z', '#8e1f1d', 9); path('M452,884 H668 L1100,2100 H-20Z', RED, 4);
    const domino = p => eio(seg(t, 98.5 + p * .34, 98.78 + p * .34));
    const guest = q => courtier(q.x, q.y, q.s, q.kind, t, { i: q.i, bow: domino(q.p), ticket: q.i % 2 === 0, look: q.x < 540 ? 1 : -1, happy: domino(q.p) > .5 });
    chaos(t, { seed: 8, cx: qx, cy: qy, y0: -300, y1: 760, kinds: ['airship', 'brolly', 'pigChute', 'clock', 'megaphone', 'sofa', 'plane', 'toilet'], layers: [[.4, 9, .3, false], [.7, 4, .42, true]] });
    circusBack(t);
    for (let i = QUEUE.length - 1; i > 2; i--) guest(QUEUE[i]);
    for (let i = QUEUE2.length - 1; i > 1; i--) guest(QUEUE2[i]);
    circusMid(t);
    // Капітал угорі: байдужий, поправляє запонку
    const c = { x: 580, y: 360 - 5 * pulse(t), s: .5 };
    const flick = hit(t, 98.46, 7), fiddle = Math.sin(t * 7) * 14;
    // нога й манжет
    for (const sd of [-1, 1]) path(`M${580 + sd * 6},780 L${580 + sd * 130},780 L${590 + sd * 118},945 L${590 + sd * 14},945Z`, lg(450, 0, 710, 0, '#5b4872', NAVY, '#1d1726'), 10); line('M515,800 L528,930 M648,800 L652,930', 4, 'rgba(243,228,196,.35)');
    at(800, 1330, .55, .05, () => bigBoot(0, 0, t));
    capital({ t, ...c, arms: 0, hl: { x: -200, y: 530 - 50 * flick, pose: 'fist', rot: -1.45, s: 1.6, cx: -470, cy: 620 }, hr: { x: 100 + fiddle, y: 440 - 70 * flick, pose: 'pinch', rot: -2.0, s: 1.4, cx: 500, cy: 560 },
      sing: v, mood: 'smug', lid: .5 - .2 * flick, brow: 22 + 20 * flick, pitch: -.2, look: [.7, t > 98.46 ? .9 : -.25], tilt: -.06, nod: 6 * v });
    { const [ux, uy] = CP(c, 0, 530 - 50 * flick); ell(ux + 4 + fiddle * .5, uy, 13, 13, GOLDL, 4); sparkle(ux + 4, uy - 6, 24, t, 3); }
    bigBoot(590 - 4 * flick, 1372 - 22 * flick, t);
    // спалах софіта на носку
    sparkle(290, 1262, 34, t, 1); sparkle(520, 1080, 22, t, 2);
    for (let i = 2; i > 1; i--) guest(QUEUE[i]);
    // оксамитовий канат
    for (const x of [60, 250]) { rect(x - 12, 1360, 24, 200, GOLD, 8, 10); ell(x, 1356, 26, 26, GOLDL, 7); ell(x, 1566, 46, 14, GOLD2, 7); }
    line('M60,1372 Q155,1452 250,1372', 30); line('M60,1372 Q155,1452 250,1372', 16, DRED);
    circusFront(t);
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
    // доміно: передній ряд валиться через увесь кадр
    for (let i = 0; i < 10; i++) { const up = back(seg(t, 98.0 + i * .025, 98.22 + i * .025)); if (up <= 0) continue;
      const k = ein(seg(t, 98.5 + i * .055, 98.72 + i * .055)), x = 1150 - i * 135;
      at(x, 1960 - up * 140, 1, -k * (1.35 - i * .02), () => courtier(0, 0, .62, (i * 3) % 5, t, { i, look: 1, happy: k > .1 }));
      boom(x - 190, 1810, t, 98.72 + i * .055, { kind: 'conf', n: 7, v: 300, s: .5, dur: .3 }); }
    // туман розходиться
    const part = eio(seg(t, 95.22, 95.75));
    if (part < 1) for (const s of [-1, 1]) for (let i = 0; i < 9; i++) soft(330 + s * (120 + part * 760 + rand(i) * 180), 720 + i * 120 + rand(i + 5) * 60, 260 + rand(i + 2) * 120, 150 + rand(i + 3) * 70, '222,214,232', .9 * (1 - part));
  });
  if (t >= 98.2 && t < 98.34) { ctx.fillStyle = `rgba(255,255,255,${.35 * (1 - seg(t, 98.2, 98.34))})`; ctx.fillRect(0, 0, W, H); }
  // поки камера біля черги, співаюче обличчя лишається в кадрі — у медальйоні
  const med = back(seg(t, 95.25, 95.55)) * (1 - eio(seg(t, 97.75, 97.95)));
  if (med > 0) portrait(540, 470, 240 * med, t, { mood: 'smug', lid: .35 });
}

// 9. Реклама: одна послідовність
function studio(t) {   // знімальний павільйон: мальований задник, оператор на крані, мікрофон, освітлювачі
  skyBg('#2b1648', '#8e1f3a', '#c8362c', '#f0b23a'); burst(560, 820, t * .1, 'rgba(255,230,170,.16)', 28); halftone(-500, -500, 2100, 2900);
  const bd = 'M90,330 Q90,230 200,230 H920 Q1030,230 1030,330 V1330 Q1030,1520 1400,1640 H-300 Q90,1520 90,1330Z';
  path(bd, lg(0, 230, 0, 1640, '#5fa8d8', '#f6d58a', '#d9704a'), 10);
  ctx.save(); ctx.clip(new Path2D(bd));
  burst(830, 420, -t * .3, 'rgba(255,250,210,.35)', 20); ell(830, 420, 96, 96, '#fff6cc', 8);
  for (let i = 0; i < 5; i++) cloud(((rand(i + 30) * 1500 + t * 90) % 1500) - 200, 340 + rand(i + 2) * 420, .5);
  skyline(1270, t, t * 26, 71, '#8a5a9e', '#a06aa0', 110, 330, 96);
  path(`M-300,1300 Q200,1150 560,1260 Q900,1360 1400,1200 V1700 H-300Z`, '#3f8a80', 9);
  for (let i = 0; i < 7; i++) house(((i * 230 - t * 70) % 1610 + 1610) % 1610 - 260, 1350 + (i % 2) * 40, 90, 90, ['#e8a04a', '#c9485a', '#8a5a9e'][i % 3], DRED);
  ctx.restore();
  path('M-300,1600 H1400 V2200 H-300Z', '#3a2826', 9);
  for (let i = 0; i < 4; i++) line(`M${-200 + i * 420},1650 q200,${120 + 30 * Math.sin(t * 2 + i)} 340,10 t300,60`, 14, INK);
  for (const s of [-1, 1]) at(540 + s * 500, 250, 1, -s * (.5 + .12 * Math.sin(t * 2 + s)), () => { line('M0,0 V-400', 16, STEELD); path('M-90,-20 H90 L130,120 H-130Z', '#2b2233', 10); ell(0, 122, 128, 32, '#fffbe6', 7); });
  for (const s of [-1, 1]) glow(540 + s * 440, 430, 330, '255,250,220', .4 + .3 * pulse(t));
  // мікрофон на «вудці»
  const mx = 210 + Math.sin(t * 1.7) * 90, my = 200 + Math.sin(t * 3.1) * 30;
  line(`M-300,-60 L${mx},${my}`, 18); line(`M-300,-60 L${mx},${my}`, 9, STEEL); ell(mx + 30, my + 14, 62, 34, '#4a4048', 8, .35); for (let k = -1; k < 2; k++) line(`M${mx + 30 + k * 24},${my - 14} l8,58`, 3, STEEL);
}
function crew(t) {   // оператор на крані й хлопавка-асистенти: попереду, але не на обличчі
  const bx = 930 - 40 * Math.sin(t * 1.3), by = 1330 + 60 * Math.sin(t * 1.9);
  line(`M1350,1900 L${bx + 60},${by + 70}`, 46); line(`M1350,1900 L${bx + 60},${by + 70}`, 28, GOLD);
  at(bx, by, 1, -.12 + .06 * Math.sin(t * 2), () => {
    rect(-60, -60, 170, 120, STEELD, 10, 18); rect(-130, -36, 74, 72, '#2b2233', 9, 10); ell(-132, 0, 22, 40, '#7fc0d8', 7);
    for (const [x, r] of [[-20, 46], [70, 52]]) { ell(x, -106, r, r, '#2b2233', 8); for (let k = 0; k < 4; k++) ell(x + Math.cos(t * 6 + k * 1.57) * r * .55, -106 + Math.sin(t * 6 + k * 1.57) * r * .55, 9, 9, CREAM, 0); }
    if ((t * 2) % 1 < .6) ell(84, -36, 13, 13, RED, 4);
    courtier(150, 160, .56, 3, t, { i: 2, look: -1, happy: true });
  });
  courtier(70, 1780 - 20 * pulse(t), .66, 2, t, { i: 4, look: 1, happy: true });
  at(175, 1560 - 20 * pulse(t), 1, -.35 + .1 * Math.sin(t * 4), () => { ell(0, 0, 90, 130, lg(-90, -130, 90, 130, '#fff', STEEL), 9); });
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
function portrait(x, y, r, t, o = {}) {
  ell(x, y, r + 26, r + 26, INK, 0); ell(x, y, r + 18, r + 18, lg(x - r, y - r, x + r, y + r, GOLDL, GOLD, GOLD2), 6);
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
  ctx.fillStyle = rg(x, y, 0, r, '#e8907a', '#8e1f3a'); ctx.fillRect(x - r, y - r, r * 2, r * 2); burst(x, y, t * .4, 'rgba(255,230,170,.2)', 20);
  const v = singAt(t); capital({ t, x, y: y + r * .02, s: r / 390, body: false, arms: 0, build: 0, sing: v, brow: v * 26, nod: 10 * v, look: [Math.sin(t * 2) * .5, .8], ...o });
  ctx.restore();
  for (let i = 0; i < 16; i++) ell(x + Math.cos(i * .393) * (r + 18), y + Math.sin(i * .393) * (r + 18), 8, 8, (Math.floor(t * 8) + i) % 3 ? CREAM : GOLDL, 3);
}
// білборд на хмарочосі
function setBillboard(t) {
  skyBg('#1d1746', '#5d3a7a', '#d9704a', '#f6c98a'); halftone(-600, -600, 2300, 3100);
  for (let i = 0; i < 6; i++) cloud(((rand(i + 21) * 1700 + t * 120) % 1700) - 300, 200 + rand(i) * 1300, .6);
  skyline(1960, t, t * 40, 61, '#3a2448', '#452a50', 140, 520, 110);
  for (const x of [210, 870]) { line(`M${x},1500 V2200`, 56); line(`M${x},1500 V2200`, 36, STEELD); for (let y = 1540; y < 2200; y += 120) line(`M${x - 60},${y} L${x + 60},${y + 100}`, 10, STEELD); }
  rect(40, 210, 1000, 1310, GOLD2, 14, 30); rect(84, 254, 912, 1222, lg(0, 254, 0, 1476, '#fff1cc', '#f0b23a', '#c8362c'), 10, 12);
  ctx.save(); ctx.beginPath(); ctx.rect(84, 254, 912, 1222); ctx.clip(); burst(540, 800, -t * .35, 'rgba(255,255,255,.28)', 24); ctx.restore();
  for (let i = 0; i < 38; i++) { const k = i / 38, P = k < .25 ? [62 + 956 * k * 4, 232] : k < .5 ? [1018, 232 + 1266 * (k - .25) * 4] : k < .75 ? [1018 - 956 * (k - .5) * 4, 1498] : [62, 1498 - 1266 * (k - .75) * 4]; ell(P[0], P[1], 17, 17, (Math.floor(t * 10) + i) % 4 ? '#fff6cc' : '#8a5a30', 5); }
  zeppelin(((t * 260) % 1800) - 300, 150, .5, t);
  for (let i = 0; i < 3; i++) plane(((rand(i) * 1700 + t * (300 + i * 90)) % 1700) - 300, 90 + i * 620 + (i === 1 ? 950 : 0), .45, -.08);
  for (let i = 0; i < 5; i++) wpig(((rand(i + 7) * 1500 + t * 130) % 1500) - 200, 330 + i * 190, .3, t, i);
}
// подіум
function setCatwalk(t) {
  skyBg('#14091c', '#3a1430', '#8e1f3a', '#d9704a'); halftone(-600, -600, 2300, 3100);
  for (let i = 0; i < 14; i++) { const x = -260 + i * 120; path(`M${x},-300 H${x + 120} Q${x + 90 + Math.sin(t * 2 + i) * 14},500 ${x + 130},1340 H${x} Q${x + 40},500 ${x},-300Z`, i % 2 ? '#6d1626' : '#8e1f3a', 7); }
  for (const [x, i] of [[60, 0], [360, 1], [720, 2], [1020, 3]]) { const a = Math.sin(t * 2.6 + i * 1.7) * .5 + (540 - x) / 1600;
    at(x, 40, 1, -a, () => { ctx.save(); ctx.globalAlpha = .2 + .14 * pulse(t); path('M-24,0 H24 L200,1600 H-200Z', '#fff6cc', 0); ctx.restore(); path('M-50,-60 H50 L70,30 H-70Z', '#2b2233', 8); ell(0, 32, 66, 20, '#fffbe6', 6); }); }
  path('M250,1300 H830 L1300,2100 H-220Z', lg(0, 1300, 0, 2100, '#f3e4c4', '#b98a50'), 12); path('M330,1310 H750 L1060,2100 H20Z', RED, 7);
  for (const sd of [-1, 1]) for (let i = 0; i < 9; i++) { const q = (i + (t * 2) % 1) / 9; ell(540 + sd * (290 + q * q * 560), 1300 + q * q * 720, 8 + q * 18, 6 + q * 12, (Math.floor(t * 8) + i) % 2 ? '#fff6cc' : GOLD, 4); }
  for (let i = 0; i < 80; i++) { const q = (t * (.3 + rand(i) * .3) + rand(i + 5)) % 1; at(rand(i + 2) * 1200 - 60 + Math.sin(t * 3 + i) * 30, -100 + q * 2000, 1, t * 5 + i, () => rect(-9, -15, 18, 30, [GOLDL, RED, JADE, CREAM][i % 4], 3, 3)); }
}
function paparazzi(t) {
  for (let i = 0; i < 8; i++) { const x = i < 4 ? -20 + i * 100 : 800 + (i - 4) * 100, y = 1750 + (i % 2) * 90, j = -26 * Math.abs(Math.sin(t * 7 + i));
    at(x, y + j, 1, Math.sin(t * 5 + i) * .08, () => { ell(0, 120, 100, 130, '#1d1420', 8); ell(0, -30, 56, 60, '#241c2c', 8); rect(-46, -130, 92, 62, STEELD, 7, 10); ell(0, -100, 20, 20, '#7fc0d8', 5); });
    if ((t * 3.1 + i * .37) % 1 < .12) star(x, y - 100 + j, 90, '#fff', t * 9 + i, 9); }
}
// переліт до Марса
function setFlight(t) {
  space(t); glow(560, 1150, 900, '230,110,80', .5);
  for (let i = 0; i < 70; i++) { const a = rand(i) * 6.283, q = (t * (.9 + rand(i + 3)) + rand(i + 9)) % 1, d0 = 160 + q * q * 1500, d1 = d0 + 30 + q * 260; line(`M${540 + Math.cos(a) * d0},${900 + Math.sin(a) * d0 * 1.4} L${540 + Math.cos(a) * d1},${900 + Math.sin(a) * d1 * 1.4}`, 2 + q * 7, 'rgba(255,240,220,.6)'); }
  for (let i = 0; i < 4; i++) satellite(((rand(i) * 1600 + t * (90 + i * 40) * (i % 2 ? 1 : -1)) % 1600 + 1600) % 1600 - 260, [200, 520, 1520, 1700][i], .55, t, i);
  earth(150 - (t - 110.69) * 60, 1750 + (t - 110.69) * 90, 200 - (t - 110.69) * 40, t);
}
// профіль відкушує Snickers (вставка-крупний план)
function biteInset(t) {
  const k = back(seg(t, 107.82, 108.04)) * (1 - ein(seg(t, 108.56, 108.7))); if (k <= 0) return;
  const q = seg(t, 107.9, 108.62), open = q < .4 ? eout(q / .4) : q < .52 ? 1 - ein((q - .4) / .12) : .15 * Math.abs(Math.sin(q * 34));
  const bit = q >= .52, x0 = bit ? 232 : lerp(230, 138, eio(seg(q, 0, .4)));
  const bar = () => { ctx.save(); ctx.beginPath(); ctx.moveTo(x0 + (bit ? 20 : 0), 60);
    if (bit) ctx.lineTo(x0, 80), ctx.lineTo(x0 + 26, 96), ctx.lineTo(x0 + 2, 116); ctx.lineTo(x0 + (bit ? 20 : 0), 132); ctx.lineTo(700, 132); ctx.lineTo(700, 60); ctx.closePath(); ctx.clip();
    rect(x0, 74, 330, 46, '#5a2f22', 6, 20); line(`M${x0 + 20},88 q30,14 60,0 t60,0 t60,0`, 5, '#a86432'); for (let i = 0; i < 6; i++) ell(x0 + 16 + i * 24, 104, 8, 6, '#e3b56a', 2);
    rect(x0 + 74, 68, 270, 58, '#2f4a8a', 6, 10); text('SNICKERS', x0 + 205, 99, 40, CREAM, INK, 8); ctx.restore(); };
  at(540, 1330, k, -.04, () => { panel([[-470, -250], [450, -280], [470, 250], [-450, 280]], () => {
    ctx.fillStyle = '#c98a22'; ctx.fillRect(-500, -320, 1000, 640); burst(0, 0, t * .8, 'rgba(255,240,190,.3)', 18);
    profileHead(-170, 20, .94, t, { a: .03 + .19 * open, food: bar, front: () => hand(x0 + 318, 112, 1.1, -1.35, 'grip', 1, t), lid: bit ? .65 : .1, brow: 18, cheek: bit ? 1 : 0, look: [1, .5] });
    if (bit && q < .8) for (let i = 0; i < 12; i++) { const u = (q - .52) * .7; at(40 + (rand(i) - .4) * 700 * u, 120 + (rand(i + 9) * 200 - 60) * u + 1600 * u * u, 1 - u * 2, u * 14 + i, () => rect(-10, -8, 20, 16, i % 2 ? '#7a4020' : '#e3b56a', 4, 3)); }
  }); });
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
  if (t >= 103.07 && t < 106.76) [cx, cy, z, rot] = shots(t, [[103.07, 540, 950, 1.3, -.09], [103.55, 520, 900, 1.0, .02], [104.35, 620, 800, 1.2, .07], [105.28, 540, 850, 1.34, -.05], [105.74, 430, 1060, 1.22, .06], [106.2, 540, 900, 1.08, 0]], .24);
  else if (D) [cx, cy, z, rot] = shots(t, [[106.76, 540, 1000, .9, .08], [107.2, 540, 930, 1.1, -.04], [107.72, 640, 860, 1.24, .05], [108.2, 540, 960, 1.04, 0]], .22);
  const cat = catState(t);
  if (cat.on > 0) { cx = lerp(lerp(cx, 480, cat.on), 440, cat.push); cy = lerp(lerp(cy, 1045, cat.on), 1145, cat.push); z = lerp(lerp(z, 1.14, cat.on), 1.5, cat.push); rot *= 1 - cat.on; }
  cam(cx, cy, z, rot, () => {
    if (t < 103.07) studio(t); else if (t < 106.76) setBillboard(t); else if (t < 110.69) setCatwalk(t); else setFlight(t);
    adBack(t, cx, cy);
    if (t >= 110.69) lifeFlight(t);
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
      hr = { x: 450, y: 120 - 30 * pulse(t), pose: 'grip', rot: .15, s: 1.3, item: (x, y) => chocoBar(x, y - 200, .8, .1, 'SNICKERS'), front: false }; }
    else if (E) { hl = { x: -470, y: 60 + 40 * pulse(t), pose: 'open', rot: -.6, s: 1.35 }; hr = { x: 470, y: 60 + 40 * pulse(t), pose: 'point', rot: .4, s: 1.35 }; look = [0, .9]; mood = 'sing'; brow += 16; }
    else { const take = eio(seg(t, 112.5, 112.95));
      hr = { x: 470, y: 60, pose: 'open', rot: .5, s: 1.3 };
      hl = { x: lerp(-470, -190, take), y: lerp(60, 520, take), pose: 'open', rot: lerp(-.6, .5, take), s: 1.35, item: t >= 112.5 && t < 113.0 ? (x, y) => porcPig(x + 40, y - 40, .55) : undefined, front: true };
      if (t >= 113.0) hl = { x: -190, y: 520, pose: 'fist', rot: .4, s: 1.35 };
      look = [t < 112.5 ? 0 : -.3, .9]; mood = t < 111.6 ? 'sing' : 'smug'; brow += 30 * hit(t, 111.6, 3); }
    // Маркс під час жесту: ближче й більший
    const kx = 290, ky = 1450, ks = .9;
    const gx = kx + 22 + 44 * Math.sin(cat.ph), gy = ky - 272 * ks + 16 * Math.cos(cat.ph) + 10 * cat.purr;   // долоня ковзає по маківці
    if (cat.on > 0) {
      const lx = (gx - c.x) / c.s, ly = (gy - c.y) / c.s, m = cat.on;
      hl = { ...hl, x: lerp(hl.x, lx, m), y: lerp(hl.y, ly, m), wx: lerp(hl.x, lx + 112, m), wy: lerp(hl.y + 70, ly - 44, m), cx: lerp(-450, 10, m), cy: lerp(600, 610, m), pose: 'open', rot: lerp(hl.rot, -1.9 + .14 * Math.sin(cat.ph), m), s: lerp(hl.s, 1.4, m) };
      yaw = lerp(yaw, -.55, m); look = [lerp(look[0], -1, m), lerp(look[1], .9, m)]; mood = 'smug'; lid = lerp(lid, .42, cat.happy); brow = lerp(brow, 14, m);
      wink = eio(seg(t, 110.75, 110.9)) * (1 - seg(t, 111.35, 111.5));
    }
    capital({ t, ...c, arms: 0, hl, hr, ll, lr, sing: v, mood, lid: v > .6 ? .45 : lid, brow, look, wink, winkSide: -1, yaw, spread, fan, visR, singR, nod: 10 * v + 6 * pulse(t), tilt: yaw * .06 });
    if (A && t > 100.0) for (const [dx, dy, i] of [[-70, -260, 0], [90, -60, 1]]) sparkle(850 + dx, 870 + dy, 26, t, i);
    if (t >= 101.45 && t < 102.11) { const [hx, hy] = CP(c, -520, 330 - planetR * .9); const k = ein(fly); marsPlanet(lerp(-250, hx, k), lerp(150, hy, k), planetR * c.s, t, { rot: (1 - k) * 3 }); }
    boom(235, 870, t, 102.11, { kind: 'conf', n: 22, v: 560 });

    // пудра: чхає — і всі три обличчя білі; потім рум'янець валиком
    const pw = t >= 106.2 && t < 106.95 ? seg(t, 106.2, 106.27) * (1 - seg(t, 106.55, 106.95)) : 0; powder(c, pw);
    if (t >= 106.2 && t < 106.6) for (let i = 0; i < 14; i++) { const q = seg(t, 106.2, 106.6); const a = i * .45; ctx.save(); ctx.globalAlpha = .7 * (1 - q); ell(330 + Math.cos(a) * q * 330, 1000 - Math.abs(Math.sin(a)) * q * 260, 40 + q * 50, 34 + q * 40, '#fff', 0); ctx.restore(); }

    // планета на крутному подіумі: бант, пульверизатор, марсохід, сюрприз усередині
    if (low) {
      ctx.save(); ctx.translate(185 * eio(seg(t, CAT_ON, 109.0)) * (1 - eio(seg(t, 112.0, 112.4))), 0);
      const px = 560, py = 1180, R = 150 * back(seg(t, 108.75, 109.0)), wrap = t < 110.95 ? eout(seg(t, 108.85, 109.15)) : 0;
      // подіум
      if (F) rocket(560 + Math.sin(t * 5) * 12, 1520 + Math.sin(t * 9) * 8, 1.15, Math.sin(t * 3) * .06, t);
      else { path('M400,1330 H720 L760,1470 H360Z', lg(360, 0, 760, 0, GOLD2, GOLDL, GOLD2), 10); ell(560, 1330, 170, 34, BRASS, 8); for (let i = 0; i < 6; i++) { const a = t * 3 + i * 1.047; if (Math.sin(a) > -.1) ell(560 + Math.cos(a) * 150, 1340 + Math.sin(a) * 22, 13, 13, CREAM, 4); } }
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
      ctx.restore();
    }
    // Маркс — піар-менеджер
    let mx = 190, my = 1340, ms = .56; const talk = v < .1 ? .5 * Math.abs(Math.sin(t * 9)) : .2, mo = { look: [1, -.6], talk, joy: 0 };
    if (t >= 101.9 && t < 102.9) { const r = back(seg(t, 102.11, 102.35)) * (1 - seg(t, 102.6, 102.9)); mx -= 60 * r; my += 20 * r; }
    if (C) { const k = eio(seg(t, 103.07, 103.6)); mx = lerp(190, 215, k); my = lerp(1340, 1150, k); ms = lerp(.56, .48, k); mo.look = [1, -.8]; mo.joy = seg(t, 105.74, 105.9) * (1 - seg(t, 106.1, 106.2)); }
    if (t >= 106.2 && t < 106.5) mo.talk = 1;
    if (D) mo.look = t > 108.2 ? [0, 1] : [1, -.7];
    if (F) { const k = seg(t, 112.6, 112.9); mx = lerp(180, 200, k); mo.look = [1, -.5]; }
    const feline = t >= CAT_ON;                    // після погладжування Маркс лишається котом
    if (feline) { const m = cat.on; if (t >= CAT_OFF) { ms = .64; mx = lerp(340, 230, eio(seg(t, 112.8, 113.2))); }   // камера тут наближена — не даємо краю його обрізати
       mx = lerp(mx, kx, m); my = lerp(my, ky, m); ms = lerp(ms, ks, m); }
    if (feline) {
      const k = t >= CAT_OFF ? { ...cat, happy: 0, purr: 0, surprise: 0 } : cat;
      if (cat.on > 0) { mo.look = [1, -.8]; mo.talk = 0; mo.joy = .5 * cat.surprise; }
      const lean = (.1 + .07 * Math.sin(cat.ph)) * k.purr, rub = 26 * k.purr * Math.sin(cat.ph);
      catMarx(mx + rub, my + 8 * Math.max(0, Math.cos(cat.ph)) * cat.on, ms, t, mo, k, lean);
      if (k.ears <= 0) for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 175 * ms, my + (140 - 90 * k.surprise) * ms, 'open', t);
      else if (t < 113.32) catPaws(mx + rub, my, ms, t, k);
      if (cat.on > 0) {   // рука Капітала поверх Маркса й планети
        at(c.x, c.y, c.s, 0, () => suitArm(-220, 390, hl.cx ?? -450, hl.cy ?? 600, hl.wx ?? hl.x, hl.wy ?? hl.y + 70));
        hand(c.x + hl.x * c.s, c.y + hl.y * c.s, hl.s * c.s, hl.rot, 'open', -1, t); purrFx(mx, my, ms, t, k); }
    } else marx(mx, my, ms, t, mo);
    if (t < 101.2) { const snap = eio(seg(t, 99.14, 99.3)); clapper(mx + 110, my + 30, .9, t, snap); marxArm(mx, my, ms, 1, mx + 100, my + 130, 'grip', t); if (t >= 99.3 && t < 99.5) star(mx + 110, my - 20, 60 * (1 - seg(t, 99.3, 99.5)) + 14, GOLDL, t * 8, 8);
      const beckon = Math.sin(t * 14) * 26; if (t > 99.5) marxArm(mx, my, ms, -1, mx - 120, my - 40 + beckon, 'open', t); }
    else if (t >= 102.11 && t < 103.07) { const r = seg(t, 102.11, 102.35); for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 150, my + lerp(150, -40, r), 'open', t); }
    else if (C && t < 105.95) { const k = eio(seg(t, 103.3, 103.8)), wx = lerp(mx + 120, 330, k), wy = lerp(my + 100, 915, k); marxArm(mx, my, ms, 1, wx, wy, 'grip', t);
      at(wx + 20, wy - 70, 1, -.2, () => { rect(-44, -56, 88, 112, STEEL, 8, 14); gauge(0, -8, 30, .4 + .4 * Math.sin(t * 7)); ell(0, -68, 22, 22, '#fffbe6', 6); }); }
    else if (C) { const dab = Math.sin(t * 24) * 26; marxArm(mx, my, ms, 1, 350 + dab, 930 - Math.abs(dab), 'grip', t); ell(385 + dab, 885 - Math.abs(dab), 52, 52, PINK, 8); for (let i = 0; i < 6; i++) ell(385 + dab + Math.cos(i) * 30, 885 - Math.abs(dab) + Math.sin(i) * 30, 9, 9, '#fff', 0); }
    else if (D && t < 106.95) { const roll = Math.sin(t * 26) * 90; marxArm(mx, my, ms, 1, 380, 960 + roll, 'grip', t); at(430, 900 + roll, 1, 0, () => { rect(-60, -26, 120, 52, '#e8578a', 8, 20); line('M0,26 V90', 9); }); }
    else if (D && t < 108.2) { const n = Math.floor(seg(t, 106.95, 108.2) * 4); marxArm(mx, my, ms, 1, mx + 140, my - 10, n % 2 ? 'open' : 'point', t); marxArm(mx, my, ms, -1, mx - 60, my + 120, 'pinch', t); }
    else if (D) marxArm(mx, my, ms, 1, mx + 40, my - 60, 'open', t);       // долоня в лоба
    else if (E && !feline) { for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 130 + (sd > 0 ? 60 : 0), my + 10 + Math.sin(t * 13 + sd) * 40, 'pinch', t); }
    else if (F && t < 113.32 && t >= 112.6) { const beg = Math.sin(t * 11) * 8; const ry = my + (feline ? 140 : 40); if (t > 112.6) { line(`M${mx - 190},${ry} q190,${90 + beg} 390,-30 q-200,160 -350,60 q140,-160 330,-120`, 20); line(`M${mx - 190},${ry} q190,${90 + beg} 390,-30 q-200,160 -350,60 q140,-160 330,-120`, 9, '#5a4e80'); }
      if (!feline) for (const sd of [-1, 1]) marxArm(mx, my, ms, sd, mx + sd * 46, my + 60 + beg, 'open', t); if (t > 111.3) at(mx + 20, my - 250 * ms - 40, 1, .3, () => path('M-80,-10 L70,-44 L50,30 L-60,34Z', RED, 7)); }
    else if (F && t >= 113.32) marxArm(mx, my, ms, 1, 545, lerp(1330, 1420, eio(seg(t, 113.32, 113.55))), 'grip', t);
    if (t < 103.07) crew(t);
    if (t >= 106.76 && t < 110.69) { ctx.save(); ctx.translate(0, 170 * cat.on); paparazzi(t); ctx.restore(); }
    if (t >= 103.07 && t < 106.76) { for (const sd of [-1, 1]) line(`M${mx + sd * 150},${my + 250} V-300`, 6); rect(mx - 180, my + 236, 360, 34, '#8a5a30', 8, 8); }
    // софіти падають, рубильник
    if (t > 112.6 && F) for (const [x, i] of [[300, 0], [860, 1]]) { const k = ein(seg(t, 112.6 + i * .2, 113.2 + i * .2)); at(x + i * 40, lerp(-200, 1500 - i * 60, k), 1, k * (i ? 2.6 : -2.2), () => { line('M0,0 V-200', 14, STEELD); path('M-70,-20 H70 L100,90 H-100Z', '#2b2233', 9); ell(0, 92, 98, 24, '#fffbe6', 6); }); boom(x + i * 40, 1500 - i * 60, t, 113.2 + i * .2, { kind: 'conf', n: 12, v: 420 }); }
    if (F) { const pull = eio(seg(t, 113.32, 113.55)); at(640, 1470, 1, 0, () => { rect(-60, 0, 120, 70, STEELD, 9, 12); at(0, 10, 1, lerp(-.6, .7, pull), () => { line('M0,0 V-170', 22); line('M0,0 V-170', 10, STEEL); ell(0, -180, 32, 32, RED, 8); }); }); }
    // стіна білбордів, що складається в гігантську голову
    if (t > 113.32) { const rise = eout(seg(t, 113.32, 113.55)), fold = ein(seg(t, 113.56, 113.74));
      for (let i = 0; i < 12; i++) { const gx = 180 + (i % 3) * 360, gy = 250 + Math.floor(i / 3) * 440; poster(lerp(gx, 540, fold), lerp(gy + (1 - rise) * 2000, 820, fold), 320 * (1 - .55 * fold), 400 * (1 - .55 * fold), t, i); } }
  });
  biteInset(t);
  for (const t0 of [103.07, 106.76, 110.69]) { const w = seg(t, t0 - .14, t0 + .16); if (w > 0 && w < 1) { const x = lerp(1900, -900, w); path(`M${x - 260},-100 H${x + 560} L${x + 160},2020 H${x - 660}Z`, GOLD, 16); path(`M${x - 120},-100 H${x + 240} L${x - 160},2020 H${x - 520}Z`, RED, 10); } }
}
