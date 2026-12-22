// PART 02 v2: камера, шари глибини, профільна голова для їжі, панелі, масовка й декорації.

// кадри камери: [t0, cx, cy, z, rot, дрейф]; між ними швидкий перекид за dur с
function shots(t, keys, dur = .26) {
  let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  const at1 = (j, tt) => { const [t0, cx, cy, z, rot = 0, d = .025] = keys[j], u = Math.max(0, tt - t0); return [cx, cy, z * (1 + d * u), rot * (1 + .3 * u)]; };
  const b = at1(i, t); if (!i) return b;
  const k = eio(seg(t, keys[i][0], keys[i][0] + dur)), a = at1(i - 1, t);
  return a.map((v, j) => lerp(v, b[j], k));
}

// монети летять в об'єктив
function lensCoins(t, t0, n = 26, cx = 540, cy = 900, dur = .8, loop = 0) {
  for (let i = 0; i < n; i++) {
    let q = (t - t0) / dur - rand(i + 41) * .9; if (loop && t < loop) q = ((q % 1.4) + 1.4) % 1.4;
    if (q <= 0 || q >= 1) continue;
    const a = rand(i + 5) * 6.283, d = 120 + q * q * 1500, r = 8 + q * q * q * (90 + rand(i) * 130);
    ctx.save(); ctx.globalAlpha = q > .85 ? (1 - q) / .15 : 1; coin(cx + Math.cos(a) * d * .8, cy + Math.sin(a) * d * 1.2, r, a, t * 6 + i); ctx.restore();
  }
}

// панель коміксу: багатокутник із товстою рамкою
function panel(pts, fn) {
  const d = 'M' + pts.map(p => p.join(',')).join(' L') + 'Z';
  ctx.save(); ctx.clip(new Path2D(d)); fn(); ctx.restore();
  line(d, 34); line(d, 18, GOLD); line(d, 5, CREAM);
}

// ПРОФІЛЬ Капітала (дивиться праворуч): щелепа на шарнірі, їжа між губами, губи й зуби поверх.
// o.a — кут щелепи (0..0.22), o.food() — малюється в роті, o.front() — кухоль/предмет перед губою.
function profileHead(x, y, s, t, o = {}) {
  const a = clamp(o.a || 0, 0, .24), H0 = [-40, 40], ca = Math.cos(a), sa = Math.sin(a);
  const R = (px, py) => [H0[0] + (px - H0[0]) * ca - (py - H0[1]) * sa, H0[1] + (px - H0[0]) * sa + (py - H0[1]) * ca];
  const P = (px, py) => R(px, py).join(',');
  const corner = [98, 92 + a * 40];
  at(x, y, s, o.rot || 0, () => {
    ctx.scale(o.flip || 1, 1);
    // піджак і комір
    path('M-390,620 L-340,400 C-260,300 -160,262 -100,250 L20,262 C90,280 180,330 230,430 L260,620Z', lg(-300, 260, 200, 600, '#5b4872', NAVY, '#1d1726'), 11);
    path('M-120,250 L-30,330 L40,262 L20,240 L-100,236Z', CREAM, 8);
    path('M-52,322 L-96,300 L-90,356Z M-30,322 L16,304 L6,360Z', RED, 6); ell(-40, 326, 14, 16, DRED, 5);
    // ротова порожнина
    const cav = `M${corner} L180,86 L${P(178, 98)}Z`;
    path(cav, '#4a1014', 0);
    if (a > .07) { const [tx, ty] = R(146, 104); ell(tx, ty - 3, 26, 9, '#c4474a', 0, a); }
    if (o.food) o.food();
    const skin = `M-60,-240 C40,-250 122,-212 140,-140 C150,-118 160,-100 148,-82 Q128,-68 140,-55 C168,-30 214,-2 232,22 C244,40 232,54 212,52 C196,50 180,48 172,56 Q168,70 180,86 Q140,84 ${corner} Q130,${96 + a * 90} ${P(174, 100)} C${P(172, 112)} ${P(152, 114)} ${P(158, 124)} C${P(184, 150)} ${P(176, 188)} ${P(150, 202)} C${P(110, 214)} ${P(40, 196)} ${P(-20, 160)} C${P(-50, 140)} -66,130 -70,170 L-62,262 L-196,268 C-182,190 -190,150 -224,70 C-260,-60 -220,-230 -60,-240Z`;
    path(skin, rg(70, -60, 30, 420, SKINL, SKIN, SKIN3), 10);
    ctx.save(); ctx.clip(new Path2D(skin));
    soft(-170, 40, 130, 260, '80,26,14', .55); soft(30, 20, 100, 70, LIGHT, .6, -.3); soft(70, 46, 58, 44, '214,82,62', .34);
    soft(112, -62, 56, 34, DARK, .45); soft(10, 190, 150, 44, DARK, .45, .28); soft(120, -150, 50, 50, LIGHT, .55);
    if (o.cheek) soft(52, 70, 54 + 10 * o.cheek, 50 + 10 * o.cheek, LIGHT, .7 * clamp(o.cheek));
    ctx.fillStyle = 'rgba(58,40,38,.4)';
    for (let i = 0; i < 150; i++) { const [px, py] = R(-30 + rand(i) * 200, 122 + rand(i + 300) * 76); ctx.fillRect(px, py, 3, 5); }
    ctx.restore();
    line(`M${P(-30, 130)} C${P(20, 188)} ${P(90, 206)} ${P(146, 198)}`, 5, 'rgba(100,40,24,.55)');
    // ніс і носогубна складка
    line('M182,34 q18,-10 26,8', 6); ell(194, 45, 10, 6, DRED, 0, .2); line('M178,26 C150,40 128,70 116,102', 5, 'rgba(110,46,28,.6)');
    // око
    const lid = clamp(o.lid ?? .25), br = o.brow || 0;
    const eye = 'M70,-52 Q104,-84 136,-60 Q108,-40 70,-52Z';
    path(eye, '#fff6e4', 6); ctx.save(); ctx.clip(new Path2D(eye)); ell(118 + (o.look ? o.look[0] * 6 : 0), -59 + (o.look ? o.look[1] * 6 : 0), 13, 14, '#8a5a2c', 0); ell(121, -59, 7, 8, INK, 0); ell(124, -63, 3.5, 3.5, '#fff', 0); rect(66, -90, 80, 14 + lid * 34, SKIN2, 5); ctx.restore();
    line('M70,-52 Q104,-84 136,-60', 9); line('M76,-34 q28,12 52,-6', 4, SKIN3); line('M66,-56 l-20,-10 M68,-46 l-22,4', 4, SKIN3);
    at(104, -104 - br, 1, .08 - br * .004, () => { path('M-52,12 C-30,-22 24,-26 50,-4 L46,16 C18,-2 -20,0 -52,12Z', HAIRD, 5); });
    // вухо
    ell(-84, -18, 40, 58, SKIN2, 8, -.1); line('M-98,-42 q34,-10 30,30 q-4,22 -20,28 M-88,-20 q14,6 4,24', 6);
    // волосся
    const hair = 'M140,-156 C166,-246 90,-306 -30,-304 C-160,-318 -268,-240 -274,-112 C-292,0 -268,70 -214,112 C-206,70 -180,62 -176,40 C-150,56 -134,20 -130,-20 C-128,-70 -112,-96 -82,-100 C-66,-80 -64,-40 -52,-6 L-34,-16 C-34,-70 -44,-128 -6,-156 C40,-188 80,-140 140,-156Z';
    path(hair, lg(0, -310, 0, 60, '#4a332c', HAIRD), 10);
    ctx.save(); ctx.clip(new Path2D(hair));
    for (let i = 0; i < 17; i++) line(`M${150 - i * 4},${-168 - i * 3} C${60 - i * 10},${-320 + i * 16} ${-180 - i * 2},${-260 + i * 22} ${-250 + i * 3},${-40 + i * 12}`, 3.5, i % 4 ? '#5c4038' : '#9a7058');
    ctx.restore();
    // зуби: верхні й нижні, лише коли рот відкритий
    if (a > .03) {
      path(`M112,${90} L172,86 L168,${98} L116,${100}Z`, '#fff6e0', 3); line('M128,90 v8 M144,89 v9 M158,88 v9', 2, '#b9a588'); rect(146, 88, 11, 10, GOLD, 2);
      path(`M${P(114, 98)} L${P(168, 99)} L${P(166, 88)} L${P(118, 90)}Z`, '#f4ead4', 3);
    }
    // губи поверх їжі
    const upper = () => path(`M178,70 C196,76 196,90 182,93 Q146,94 ${corner} Q132,76 154,76 Q166,66 178,70Z`, '#a84f4c', 5);
    const lower = () => path(`M${corner} Q${P(142, 94)} ${P(174, 96)} C${P(194, 102)} ${P(188, 118)} ${P(168, 120)} Q${P(134, 116)} ${corner}Z`, '#c0685f', 5);
    lower(); upper();
    if (o.front) { o.front(); upper(); }
    line(`M${corner[0] - 2},${corner[1] - 10} q-12,10 0,22`, 4, SKIN3);
  });
}

// кульки з утікачами
function balloon(x, y, s, t, i = 0) {
  at(x + Math.sin(t * 2 + i) * 16, y, s, Math.sin(t * 1.7 + i) * .08, () => {
    line('M-40,66 L-26,170 M40,66 L26,170 M0,84 V170', 4);
    const col = [RED, JADE, GOLD, '#8a5a9e', '#2f5f86'][i % 5];
    path('M0,-150 C80,-150 116,-90 106,-30 C96,30 40,66 0,88 C-40,66 -96,30 -106,-30 C-116,-90 -80,-150 0,-150Z', col, 8);
    line('M0,-150 C-60,-70 -50,30 0,88 M0,-150 C60,-70 50,30 0,88', 6, CREAM); soft(-44, -96, 30, 40, '255,255,255', .7);
    ell(0, 160, 24, 26, SKIN, 6); ell(-8, 156, 4, 5, INK, 0); ell(8, 156, 4, 5, INK, 0); ell(0, 171, 6, 7, DRED, 3);
    line(`M-22,176 L-56,${140 + Math.sin(t * 12 + i) * 16}`, 8, SKIN);
    path('M-38,172 H38 L28,226 H-28Z', '#8a5a30', 7); line('M-34,190 H34', 4);
  });
}
// кит і корабель
function whale(x, y, s, t, rot = 0) {
  at(x, y, s, rot, () => {
    const w = Math.sin(t * 7) * 22;
    path(`M150,0 C190,-10 210,-60 ${250},${-90 + w} C262,-50 250,-20 ${224},${w * .2} C260,20 272,56 ${256},${84 + w} C210,60 190,22 150,28Z`, '#3a5f93', 9);
    path('M-190,10 C-180,-96 -20,-124 80,-80 C150,-50 170,-14 170,14 C150,70 40,96 -60,88 C-150,82 -194,56 -190,10Z', lg(0, -110, 0, 90, '#6f9fd0', '#2b4a7a'), 10);
    path('M-188,26 C-110,56 30,64 164,30 C130,74 40,94 -60,88 C-140,82 -182,60 -188,26Z', CREAM, 6);
    for (let i = 0; i < 5; i++) line(`M${-150 + i * 40},${54 + i * 2} q30,10 60,0`, 3, '#8a8078');
    ell(-120, -20, 20, 22, '#fff6e4', 6); ell(-124, -18, 10, 11, INK, 0); line('M-190,8 q50,14 90,-2', 6);
    path('M-10,30 q20,70 90,66 q-30,-30 -30,-66Z', '#3a5f93', 7);
    for (let i = 0; i < 7; i++) { const q = (t * 1.8 + i / 7) % 1; ell(-60 + (i - 3) * q * 34, -104 - Math.sin(q * 2.6) * 150, 11 * (1 - q * .6), 15 * (1 - q * .6), '#9fdcea', 4); }
  });
}
function ship(x, y, s, t, i = 0) {
  at(x, y + Math.sin(t * 4 + i) * 10, s, Math.sin(t * 3 + i) * .12, () => {
    line('M0,0 V-210', 10); line('M-90,0 V-150', 8);
    path(`M6,-200 Q${120 + Math.sin(t * 5) * 14},-130 10,-60Z`, CREAM, 7); path('M-84,-140 Q-10,-90 -82,-40Z', CREAM, 7);
    path('M0,-214 l60,12 -60,18Z', RED, 5);
    path('M-150,-10 H150 L104,62 H-110Z', '#8a5a30', 9); line('M-136,14 H132', 10, GOLD); for (let k = 0; k < 4; k++) ell(-70 + k * 46, 36, 12, 12, INK, 0);
  });
}
// хвиля, що накриває камеру (k: 0..1)
function wave(t, k) {
  if (k <= 0) return;
  const y = lerp(2150, -460, ein(k));
  let d = `M-300,2400 V${y}`;
  for (let i = 0; i < 8; i++) { const x = -300 + i * 240 + (t * 300) % 240; d += ` C${x + 30},${y - 190} ${x + 210},${y - 190} ${x + 170},${y - 40} C${x + 150},${y + 20} ${x + 210},${y + 30} ${x + 240},${y}`; }
  d += ` V2400Z`;
  path(d, lg(0, y - 180, 0, y + 1300, '#9fdcea', '#2f6fb0', '#1b3a66'), 12);
  for (let i = 0; i < 40; i++) ell(rand(i) * 1100 - 10 + Math.sin(t * 8 + i) * 20, y - 40 + rand(i + 7) * 320, 8 + rand(i + 3) * 22, 8 + rand(i + 3) * 22, 'rgba(255,255,255,.55)', 0);
}
// потяг по кривій Безьє
const bez = (p, u) => { const m = 1 - u; return [0, 1].map(j => m * m * m * p[0][j] + 3 * m * m * u * p[1][j] + 3 * m * u * u * p[2][j] + u * u * u * p[3][j]); };
function train(p, u0, t, s = 1) {
  for (let i = 4; i >= 0; i--) {
    const u = u0 - i * .075 * s; if (u <= 0 || u >= 1) continue;
    const [x, y] = bez(p, u), [x2, y2] = bez(p, u + .01); let ang = Math.atan2(y2 - y, x2 - x);
    const fl = Math.abs(ang) > 1.571; if (fl) ang -= Math.PI;
    at(x, y, s, ang, () => {
      ctx.scale(fl ? -1 : 1, 1);
      if (i === 0) { rect(-60, -100, 100, 62, RED, 7, 14); rect(20, -130, 30, 40, INK, 0, 6); rect(-54, -130, 46, 36, DRED, 6, 6); rect(-46, -122, 26, 22, GOLDL, 4); smoke(36, -140, t * 2, .8, CREAM, 4); path('M40,-48 L76,-24 H40Z', GOLD, 5); }
      else { rect(-54, -92, 104, 56, [JADE, GOLD, '#8a5a9e', TEAL][i % 4], 7, 10); for (let k = 0; k < 3; k++) { rect(-44 + k * 32, -82, 22, 22, CREAM, 3, 4); ell(-33 + k * 32, -68, 6, 7, SKIN, 0); } }
      for (const wx of [-32, 28]) { ell(wx, -30, 18, 18, STEELD, 6); line(`M${wx},-30 l${Math.cos(t * 14) * 14},${Math.sin(t * 14) * 14}`, 4, CREAM); }
    });
  }
}
// супутник-каса
function satellite(x, y, s, t, i = 0) {
  at(x, y, s, Math.sin(t * 2 + i) * .3, () => {
    for (const sd of [-1, 1]) { line(`M${sd * 60},0 H${sd * 100}`, 8); rect(sd * 150 - 56, -40, 112, 80, BLUE, 6, 6); line(`M${sd * 150 - 56},0 h112 M${sd * 150 - 18},-40 v80 M${sd * 150 + 20},-40 v80`, 3, CREAM); }
    rect(-66, -46, 132, 104, lg(-66, -46, 66, 58, GOLDL, BRASS, GOLD2), 8, 16); rect(-44, -82, 88, 34, '#2b2233', 6, 6); text('$$$', 0, -62, 26, GOLDL);
    for (let k = 0; k < 6; k++) ell(-36 + (k % 3) * 36, -12 + Math.floor(k / 3) * 30, 10, 10, CREAM, 4);
    if (Math.sin(t * 9 + i) > 0) rect(-70, 60, 140, 26, STEEL, 5, 4), coin(0, 96, 18, 0, t * 9);
  });
}
// картонна декорація, що складається (k: 0..1) і летить у точку to
function cardboard(x, y, s, k, to, i, fn) {
  const f = ein(seg(k, 0, .55)), g = ein(seg(k, .35, 1)); if (g >= 1) return;
  const px = lerp(x, to[0], g), py = lerp(y, to[1], g);
  at(px, py, s * (1 - .92 * g), g * (i % 2 ? 7 : -7) + f * (i % 2 ? .18 : -.18), () => { ctx.transform(1, 0, Math.sin(f * 2.4) * (i % 2 ? .45 : -.45), 1 - .62 * Math.sin(Math.min(1, f) * 1.4), 0, 0); fn(); });
}
