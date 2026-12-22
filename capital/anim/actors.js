// Другорядні персонажі та реквізит
const singAt = t => {
  if (t < 22.8) return 0;
  const i = t * VOC_FPS, a = Math.floor(i), f = i - a;
  return clamp(lerp(+VOC[a] || 0, +VOC[a + 1] || 0, f) / 9);
};
function cow(x, y, s, rot, t = 0) {
  at(x, y, s, rot, () => {
    for (const lx of [-110, -55, 55, 110]) { rect(lx - 18, 40, 36, 108, '#fff6e0', 7, 10); rect(lx - 20, 124, 40, 26, INK, 0, 8); }
    line(`M-148,-40 q-70,${20 + Math.sin(t * 8) * 30} -50,100`, 12);
    rect(-154, -84, 308, 164, '#fff6e0', 8, 72); path('M-96,-74 q50,10 40,60 q-40,30 -70,-5Z', INK, 0); path('M30,-30 q60,-30 92,20 q-30,55 -78,30Z', INK, 0); path('M-60,40 q30,-20 52,6 q-22,34 -52,-6Z', INK, 0);
    ell(-20, 92, 44, 22, '#f2a9a0', 6);
    ell(164, -70, 72, 64, '#fff6e0', 8); ell(184, -38, 54, 36, '#f2a9a0', 7); ell(168, -40, 7, 10, INK, 0); ell(202, -40, 7, 10, INK, 0);
    for (const [ex, ey] of [[142, -90], [192, -94]]) { ell(ex, ey, 21, 21, '#fff6e4', 5); ell(ex + 4, ey + 3, 8, 8, INK, 0); }
    line('M112,-120 q-30,-32 -6,-50 M208,-124 q36,-24 16,-50', 16, GOLD); ell(96, -92, 30, 14, '#f2a9a0', 6, -.5);
    gauge(-20, -20, 30, .5 + .4 * Math.sin(t * 5));
  });
}
function elephant(x, y, s, t) {
  at(x, y, s, 0, () => {
    const w = t * Math.PI / BEAT;
    for (const [lx, ph] of [[-170, 0], [-60, Math.PI], [80, Math.PI / 2], [185, Math.PI * 1.5]]) at(lx, 60, 1, Math.sin(w + ph) * .2, () => { rect(-46, 0, 92, 200 - Math.max(0, Math.cos(w + ph)) * 30, '#8a7ba0', 9, 30); line('M-30,160 q30,14 60,0', 5); });
    ell(0, 0, 260, 180, rg(-60, -60, 30, 340, '#b9a8cf', '#8a7ba0', '#55486d'), 11);
    path('M-190,-150 Q0,-210 190,-150 L215,20 Q0,70 -215,20Z', lg(0, -200, 0, 60, '#2f8a80', '#1d5b55'), 9); line('M-205,-10 Q0,40 205,-10', 20, GOLD); for (let i = -4; i <= 4; i++) star(i * 44, 10 - i * i * 2.6, 12, CREAM);
    // каса на спині
    rect(-120, -310, 240, 150, BRASS, 9, 16); rect(-96, -296, 192, 56, '#fdf3d8', 6, 8); text(['$$$', '$ $', '$$$'][beatNo(t) % 3 === 1 ? 1 : 0], 0, -266, 44); for (let i = 0; i < 12; i++) ell(-80 + (i % 6) * 32, -218 + Math.floor(i / 6) * 30 + (i === ((beatNo(t) % 12) + 12) % 12 ? 7 : 0), 12, 11, CREAM, 4);
    for (let i = 0; i < 5; i++) bill(-20 + i * 20, -330 - 14 * pulse(t) - i * 5, .5, -.4 + i * .2);
    at(250, -60, 1, 0, () => {
      ell(0, 0, 130, 120, '#8a7ba0', 10); path('M-60,-80 C-150,-130 -190,20 -80,60 Q-40,30 -40,-20Z', '#9d8db5', 9);
      const sw = Math.sin(w) * 50; hose(80, 40, 210, 120, 150 + sw, 260, 58, '#8a7ba0'); for (let i = 0; i < 4; i++) line(`M${112 + i * 14},${90 + i * 36} q18,-4 32,8`, 4);
      coin(150 + sw, 292, 34, 0, t * 6); path('M40,70 q70,40 120,-4 q-50,70 -110,30Z', CREAM, 7);
      ell(30, -30, 26, 28, '#fff6e4', 6); ell(36, -28, 12, 12, INK, 0); line('M0,-70 q30,-16 60,0', 9);
    });
  });
}
function giraffe(x, y, s, t) {
  at(x, y, s, 0, () => {
    const w = t * Math.PI / BEAT;
    for (const [lx, ph] of [[-90, 0], [-20, Math.PI], [60, Math.PI / 2], [120, Math.PI * 1.5]]) at(lx, 40, 1, Math.sin(w + ph) * .18, () => { rect(-17, 0, 34, 260, GOLD, 7, 10); rect(-20, 240, 40, 30, HAIRD, 4, 8); });
    ell(20, 0, 160, 110, GOLD, 10);
    const nod = Math.sin(w / 2) * 40;
    hose(110, -40, 150 + nod, -300, 90 + nod, -520, 92, GOLD);
    for (const [a, b] of [[-60, -10], [10, 30], [70, -30], [130, -130], [140, -250], [125, -360], [105, -440]]) ell(a + (b < -100 ? nod * .5 : 0), b, 26, 32, '#b5651f', 0);
    at(100 + nod, -550, 1, -.2 + .1 * Math.sin(w), () => { ell(20, 0, 112, 76, GOLD, 9); ell(94, 22, 46, 34, '#f6d58a', 7); ell(6, -30, 30, 32, '#fff6e4', 6); ell(14, -28, 13, 13, INK, 0); line('M-30,-64 v-60 M20,-72 v-60', 13); ell(-30, -130, 18, 18, RED, 6); ell(20, -138, 18, 18, RED, 6); bill(130, 50 + 6 * Math.sin(t * 9), .6, .4); });
    line('M-40,-100 H-330 M-330,-100 v220', 12); line('M-40,-190 L-330,-100 M-40,-190 v90', 8); rect(-380, 120, 100, 76, '#8a4b2a', 8, 8); text('$', -330, 160, 54, GOLD);
  });
}
function octopus(x, y, s, t) {
  at(x, y + Math.sin(t * 3) * 20, s, Math.sin(t * 1.4) * .05, () => {
    for (let i = 0; i < 6; i++) { const a = -1.3 + i * .52, wv = Math.sin(t * 6 + i) * 50, ex = a * 250, ey = 260 + wv; hose(a * 90, 60, ex * 1.5, 100, ex + wv * .4, ey, 56, '#a5466a'); for (const k of [.45, .65, .84]) ell((1 - k) ** 2 * a * 90 + 2 * k * (1 - k) * ex * 1.5 + k * k * (ex + wv * .4), (1 - k) ** 2 * 60 + 2 * k * (1 - k) * 100 + k * k * ey, 10, 10, '#f2a9a0', 3); if (i % 2 === 0) at(ex + wv * .4, ey + 20, 1, Math.sin(t * 6 + i) * .3, () => { rect(-18, -40, 36, 44, '#8a4b2a', 6, 10); rect(-40, 0, 80, 34, '#5a2f22', 6, 6); }); }
    ell(0, -70, 150, 170, rg(-40, -130, 20, 250, '#c96a8c', '#a5466a', '#6d2a48'), 10);
    for (const ex of [-56, 56]) { ell(ex, -60, 40, 44, '#fff6e4', 6); ell(ex + Math.sin(t * 2) * 10, -54, 17, 17, INK, 0); }
    ell(56, -60, 52, 54, null, 9); line('M108,-60 q40,40 20,110', 4, GOLD, [3, 8]); path('M-40,20 L0,44 L40,20 L34,66 L0,44 L-34,66Z', GOLD, 6); path('M-60,-214 L-40,-300 L50,-300 L70,-214Z', NAVY, 8); line('M-90,-214 H100', 22);
  });
}
// маленька крилата скарбничка
function wpig(x, y, s, t, i = 0, rot = 0) {
  at(x, y, s, rot, () => {
    const f = Math.sin(t * 11 + i * 2) * .5;
    for (const sd of [-1, 1]) at(sd * 40, -70, 1, sd * (-.15 - f * .6), () => { ctx.scale(sd, 1); path('M0,0 C30,-80 110,-110 190,-92 C160,-70 166,-56 176,-48 C140,-42 138,-28 142,-14 C104,-18 94,-4 92,10 C62,-4 30,2 0,26Z', CREAM, 6); line('M20,-8 Q80,-60 160,-82 M30,6 Q80,-30 140,-40', 4, '#d9b98c'); });
    for (const lx of [-60, 46]) rect(lx, 56, 34, 46, PINKD, 6, 10);
    ell(0, 0, 112, 84, rg(-30, -30, 10, 150, '#ffc2c0', PINK, PINKD), 8); rect(-34, -86, 68, 14, INK, 0, 7);
    path('M50,-64 L96,-100 L92,-42Z', PINKD, 6); ell(88, 6, 34, 28, '#f2a9a0', 6); ell(80, 6, 6, 9, INK, 0); ell(98, 6, 6, 9, INK, 0); ell(52, -24, 13, 14, '#fff6e4', 5); ell(56, -22, 7, 7, INK, 0);
    line('M-112,0 c-40,-6 -36,-44 -10,-30', 9, PINK); star(-20, 10, 26, GOLD, t * 2 + i);
  });
}
function koi(x, y, s, t, i = 0, rot = 0) {
  at(x, y, s, rot + Math.sin(t * 4 + i) * .08, () => {
    const tail = Math.sin(t * 9 + i) * 26;
    path(`M-130,0 L-230,${-76 + tail} L-200,${tail * .5} L-230,${76 + tail}Z`, '#f08a45', 7);
    const b = 'M-150,0 C-90,-100 80,-104 160,0 C80,104 -90,100 -150,0Z'; path(b, lg(0, -80, 0, 80, '#f9a94a', '#e85a34', CREAM), 8);
    ctx.save(); ctx.clip(new Path2D(b)); for (let r = 0; r < 5; r++) for (let c = 0; c < 8; c++) ell(-120 + c * 30 + (r % 2) * 15, -48 + r * 24, 16, 14, null, 2.5); ctx.restore();
    path('M-20,-74 q30,-70 80,-50 q-20,30 -20,56Z', '#e85a34', 6); ell(96, -20, 22, 22, '#fff6e4', 6); ell(100, -20, 10, 10, INK, 0); line('M150,8 q-20,14 -30,4', 6); line('M150,14 q30,20 14,46 M140,22 q6,30 -20,40', 5, GOLD2);
  });
}
function billStorm(t, t0, half = .34) {
  const k = seg(t, t0 - half, t0 + half); if (k <= 0 || k >= 1) return;
  for (let i = 0; i < 110; i++) {
    const col = i % 7, row = Math.floor(i / 7);
    bill(col * 190 - 30 + rand(i) * 70 + Math.sin(k * 6 + i) * 40, lerp(-2800, 2250, k) + row * 150 + rand(i + 4) * 80, 1.5 + rand(i + 2) * .4, (rand(i + 9) - .5) * 1.4 + k * (rand(i) - .5) * 3, k * 5 + i);
  }
}
// велика квітка проноситься перед об'єктивом і закриває кадр
function flowerWipe(t, t0, half = .3) {
  const k = seg(t, t0 - half, t0 + half); if (k <= 0 || k >= 1) return;
  const x = lerp(2700, -1600, k);
  at(x, 960, 1, k * 3, () => { for (let j = 0; j < 12; j++) at(0, 0, 1, j * Math.PI / 6, () => ell(0, -1000, 330, 560, j % 2 ? RED : '#e85a6a', 12)); ell(0, 0, 900, 900, GOLD, 14); for (let j = 0; j < 90; j++) { const a = j * 2.4, r = Math.sqrt(j) * 88; ell(Math.cos(a) * r, Math.sin(a) * r, 36, 36, j % 3 ? GOLD2 : '#ffe08a', 6); } text('$', 0, 30, 620); });
}
function gearWipe(t, t0, half = .34) {
  const k = seg(t, t0 - half, t0 + half); if (k <= 0 || k >= 1) return;
  const q = 1 - Math.abs(k * 2 - 1), r = eout(q);
  for (const [x, y, rr, d] of [[-60, 200, 640, 1], [1140, 560, 600, -1], [-40, 1180, 600, -1], [1120, 1600, 660, 1], [540, 900, 560, 1], [420, 1960, 520, -1], [700, -40, 520, -1]]) gear(x, y, rr * r, 18, d * k * 3, d > 0 ? BRASS : STEEL, 12);
}
