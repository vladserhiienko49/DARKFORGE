// PART 03: музиканти, інструменти, оркестр і платформа.
const COAT3 = [NAVY2, '#8e1f3a', '#3f6b4a', '#5a4a3a', '#2f5f86', '#7a3a7a'];
function hand3(x0, y0, x1, y1, col) { line(`M${x0},${y0} Q${(x0 + x1) / 2 + (x1 > x0 ? -20 : 20)},${Math.max(y0, y1) + 40} ${x1},${y1}`, 40); line(`M${x0},${y0} Q${(x0 + x1) / 2 + (x1 > x0 ? -20 : 20)},${Math.max(y0, y1) + 40} ${x1},${y1}`, 26, col); ell(x1, y1, 19, 19, '#fdf1da', 6); }
const brassFill = (a, b) => lg(a, 0, b, 0, GOLD2, GOLDL, GOLD);
// музикант: (0,0) = ступні, зріст ~440. kind 0..7: труба, туба, скрипка, барабан, тарілки, контрабас, тромбон, флейта
function musician(x, y, s, t, kind, i = 0, o = {}) {
  const q = beatPhase(t), beat = pulse(t), mood = i % 6, sw = Math.sin((t - DROP) / BEAT * Math.PI + (i % 2) * Math.PI), col = COAT3[i % 6];
  at(x, y - (o.still ? 0 : 16 * beat * (i % 2 ? 1 : .4)), s, o.rot ?? sw * .03, () => {
    const knee = o.kneel || 0, drop = 74 * knee;
    ell(0, 6, 110, 20, 'rgba(0,0,0,.28)', 0);
    for (const sd of [-1, 1]) { rect(sd * 34 - 22, -130 + drop, 44, 130 - drop, '#2b2233', 7, 12); ell(sd * 46, 0, 40, 18, INK, 0); }
    ctx.translate(0, drop); ctx.rotate(knee * .22 * (i % 2 ? 1 : -1));
    path('M-84,-112 C-94,-220 -64,-282 -28,-292 L28,-292 C64,-282 94,-220 84,-112Z', col, 8);
    path('M-16,-290 L0,-206 L16,-290Z', CREAM, 4); for (const k of [-176, -146]) ell(0, k, 7, 7, GOLD, 3);
    at(0, -350, .94, knee * .3 + (mood === 0 ? .2 : sw * .06), () => courtierHead(i % 5, i, { happy: mood === 0 || mood === 3, sad: mood === 4, tongue: mood === 2, look: i % 2 ? 1 : -1 }));
    if (mood === 1) { const w = frac(t * 1.3 + i); path(`M66,${-390 + w * 60} q14,22 0,30 q-14,-8 0,-30Z`, '#9fdcea', 4); }
    if (mood === 0 && !o.still) { const w = frac(t * .7 + i); text('z', 70 + w * 40, -420 - w * 60, 40 + w * 20, CREAM, INK, 7); }
    const k = kind % 8;
    if (k === 0) {
      line('M20,-322 H150', 30); line('M20,-322 H150', 18, GOLD); path('M140,-334 Q190,-340 214,-378 V-266 Q190,-304 140,-310Z', brassFill(140, 214), 7);
      for (const v of [58, 82, 106]) rect(v, -352 + (Math.floor(t * 9 + v) % 3) * 6, 14, 26, STEEL, 4, 5);
      hand3(-60, -250, 56, -312, col); hand3(60, -250, 108, -312, col);
      if (q < .5 && !o.still) for (let n = 0; n < 3; n++) coin(236 + q * 150, -322 + (n - 1) * q * 120, 14, n, t * 9);
    } else if (k === 1) {
      ell(30, -190, 92, 104, null, 56); ctx.strokeStyle = GOLD; ctx.lineWidth = 40; ctx.stroke(); ell(30, -190, 92, 104, null, 4); ctx.strokeStyle = GOLDL; ctx.stroke();
      path('M84,-270 Q96,-380 40,-450 Q120,-486 206,-440 Q150,-390 140,-270Z', brassFill(40, 206), 8); ell(122, -450, 82, 26, '#7a4a10', 7);
      hose(10, -316, 40, -300, 66, -276, 18, BRASS); hand3(-60, -250, -40, -190, col); hand3(60, -250, 116, -170, col);
      if (q < .4 && !o.still) coin(126, -480 - q * 160, 24, 0, t * 8);
    } else if (k === 2) {
      at(46, -272, 1, -.42, () => { path('M-30,-6 C-60,-44 -4,-62 16,-34 C34,-58 92,-50 84,-6 C92,40 34,48 16,22 C-4,50 -60,34 -30,-6Z', '#b5561f', 7); line('M-20,-4 H150', 16, '#5a2f22'); ell(154, -4, 14, 14, '#5a2f22', 4); line('M-20,-4 H148', 3, CREAM); });
      const b = sw * 56; line(`M${-10 + b},-330 L${90 + b},-210`, 8, '#5a2f22'); line(`M${-6 + b},-326 L${94 + b},-206`, 3, CREAM);
      hand3(60, -250, 130, -306, col); hand3(-60, -250, 20 + b, -296, col);
    } else if (k === 3) {
      ell(0, -150, 112, 112, '#c8362c', 9); ell(0, -150, 82, 82, '#fdf6e6', 7); for (let n = 0; n < 8; n++) { const a = n * .785; line(`M${Math.cos(a) * 84},${-150 + Math.sin(a) * 84} L${Math.cos(a + .39) * 108},${-150 + Math.sin(a + .39) * 108}`, 6, GOLDL); }
      text('$', 0, -146, 76, DRED);
      for (const sd of [-1, 1]) { const h = Math.abs(Math.sin((t - DROP) / BEAT * Math.PI + (sd > 0 ? 1.57 : 0))) * 90; const hx = sd * 130, hy = -200 - h; hand3(sd * 60, -260, hx, hy, col); line(`M${hx},${hy} L${sd * 50},${hy + 40}`, 14, '#d9b98c'); ell(sd * 46, hy + 42, 20, 20, CREAM, 6); }
    } else if (k === 4) {
      const d = 30 + 110 * Math.abs(Math.sin((t - DROP) / BEAT * Math.PI * .5));
      for (const sd of [-1, 1]) { ell(sd * d, -230, 22, 100, lg(sd * d - 22, -330, sd * d + 22, -130, GOLDL, GOLD, GOLD2), 8); ell(sd * d, -230, 8, 30, GOLD2, 3); hand3(sd * 62, -250, sd * (d + 26), -230, col); }
      if (d < 46 && !o.still) { star(0, -230, 150, GOLDL, t * 6, 10); fs('rgba(255,240,180,.8)', 5); }
    } else if (k === 5) {
      at(66, -10, 1, .05 * sw, () => { path('M0,-20 C-100,-20 -96,-130 -52,-160 C-90,-190 -76,-270 0,-270 C76,-270 90,-190 52,-160 C96,-130 100,-20 0,-20Z', lg(-90, -200, 90, -60, '#e0904a', '#b5561f', '#7a3a18'), 10);
        line('M0,-240 V-520', 30); line('M0,-240 V-520', 16, '#5a2f22'); ell(0, -534, 26, 26, '#5a2f22', 6); for (const x of [-6, 6]) line(`M${x},-500 V-60`, 3, CREAM); for (const sd of [-1, 1]) line(`M${sd * 34},-176 q${sd * 14},30 0,62`, 7); line('M0,-20 v34', 10); });
      line(`M${-30 + sw * 60},-176 L${170 + sw * 60},-160`, 9, '#5a2f22'); hand3(-60, -250, -26 + sw * 60, -176, col); hand3(60, -250, 66, -400, col);
    } else if (k === 6) {
      const e = 60 + 70 * Math.abs(sw);
      line(`M20,-320 H${170 + e} V-276 H60`, 26); line(`M20,-320 H${170 + e} V-276 H60`, 14, GOLD); path('M70,-262 Q110,-268 -30,-200 L-44,-290 Q10,-262 70,-290Z', brassFill(-44, 90), 7);
      hand3(-60, -250, 56, -300, col); hand3(60, -250, 120 + e * .7, -276, col);
    } else {
      line('M-10,-322 H190', 26); line('M-10,-322 H190', 15, '#d9e0e4'); for (let n = 0; n < 6; n++) ell(56 + n * 22, -322, 5, 5, INK, 0);
      hand3(-60, -250, 66, -308, col); hand3(60, -250, 140, -308, col);
    }
  });
}
// кешовані спрайти для задніх рядів (2 фази руху)
const SPR3 = {};
function farPlayer(x, y, s, t, kind, i) {
  const ph = Math.floor((t - DROP) / (BEAT / 2)) & 1, key = `${kind % 8}_${i % 10}_${ph}`;
  if (!SPR3[key]) {
    const c = new OffscreenCanvas(300, 330), g = c.getContext('2d'), old = ctx; ctx = g; g.scale(.5, .5);
    musician(280, 620, 1, DROP + ph * BEAT * .5 + .001, kind % 8, i % 10, { rot: ph ? .04 : -.04, still: true });
    ctx = old; SPR3[key] = c;
  }
  ctx.drawImage(SPR3[key], x - 280 * s, y - 620 * s - 10 * s * pulse(t), 600 * s, 660 * s);
}
// великий духовий розтруб, що стріляє: (0,0) = основа
function megaHorn(x, y, s, t, rot, what) {
  at(x, y, s, rot, () => {
    const p = 1 + .08 * pulse(t);
    line('M0,0 C-120,30 -150,-130 -40,-150 C40,-150 50,-60 0,-40', 84); line('M0,0 C-120,30 -150,-130 -40,-150 C40,-150 50,-60 0,-40', 62, GOLD);
    at(0, 0, p, 0, () => { path('M-44,-10 C-40,-220 -90,-320 -190,-390 H190 C90,-320 40,-220 44,-10Z', brassFill(-190, 190), 11); ell(0, -390, 192, 58, '#7a4a10', 11); ell(0, -382, 150, 40, '#3a2208', 0); line('M-20,-40 C-20,-220 -60,-300 -130,-360', 12, 'rgba(255,255,255,.55)'); });
    if (what) for (let n = 0; n < 9; n++) {
      const q = frac(t * .9 + n / 9), a = (n % 5 - 2) * .3, d = q * 700, px = Math.sin(a) * d, py = -400 - Math.cos(a) * d + q * q * 260;
      ctx.save(); ctx.globalAlpha = Math.min(1, (1 - q) * 3);
      const k = (n + Math.floor(t * .9 + n / 9)) % 5;
      if (k === 0) coin(px, py, 26 + q * 30, n, t * 8 + n); else if (k === 1) plane(px, py, .4 + q * .4, a * .6); else if (k === 2) { line(`M${px},${py} v70`, 8); path(`M${px},${py} l64,14 -64,28Z`, [RED, JADE, GOLD][n % 3], 6); } else if (k === 3) at(px, py, .34 + q * .3, a, () => GAG3.island(t, n)); else at(px, py, 1, t * 7 + n, () => rect(-16, -10, 32, 20, [RED, GOLD, JADE, PINK, CREAM][n % 5], 4));
      ctx.restore();
    }
  });
}
// ── платформа й оркестр на ній. o: {rise 0..1, podium, seed, cols}
// ряди: [y ступнів, масштаб, x-и, живі]
const ROWS3 = [
  [985, .24, [30, 120, 205, 290, 375, 705, 790, 875, 960, 1050], 0],
  [1075, .33, [70, 190, 310, 410, 670, 770, 890, 1010], 0],
  [1215, .43, [55, 200, 345, 735, 880, 1025], 1],
  [1400, .52, [70, 245, 415, 665, 835, 1010], 1],
  [1650, .64, [110, 350, 730, 970], 1],
];
function platform3(t) {
  for (const [y, x0, x1, h, c] of [[985, 0, 1080, 60, '#7a4a68'], [1075, -30, 1110, 90, '#8e1f3a'], [1215, -60, 1140, 120, '#5d3a50'], [1400, -110, 1190, 160, '#7a2a44'], [1650, -200, 1280, 700, '#452a50']]) {
    path(`M${x0},${y} Q540,${y - 56} ${x1},${y} V${y + h} Q540,${y + h - 56} ${x0},${y + h}Z`, c, 9);
    path(`M${x0},${y} Q540,${y - 56} ${x1},${y} Q540,${y + 26} ${x0},${y}Z`, lg(0, y - 40, 0, y + 20, '#f3e4c4', '#c98a22'), 7);
    for (let i = 0; i < 16; i++) { const u = (i + .5) / 16, x = lerp(x0, x1, u), yy = y + 40 - 112 * u * (1 - u); ell(x, yy, 9, 9, (Math.floor(t * 8) + i) % 3 ? GOLD : '#fff6cc', 4); }
  }
}
function orchRow(r, t, o = {}) {
  const [y, s, xs, live] = ROWS3[r], seed = (o.seed || 0) + r * 11;
  xs.forEach((x, j) => {
    const i = seed + j, kind = (j * 3 + r * 5 + (o.seed || 0)) % 8, k = o.kneel ? o.kneel(i) : 0;
    if (live || k > 0) musician(x, y - 12 * (j % 2), s, t, kind, i, { kneel: k }); else farPlayer(x, y - 8 * (j % 2), s, t, kind, i);
  });
}
function podium3(x, y, t) {   // (x,y) = верх пульта, на якому стоїть диригент
  path(`M${x - 130},${y} H${x + 130} L${x + 160},${y + 150} H${x - 160}Z`, lg(x - 160, 0, x + 160, 0, GOLD2, GOLDL, GOLD2), 10);
  ell(x, y, 134, 24, '#8e1f3a', 8); rect(x - 92, y + 38, 184, 78, '#8e1f3a', 7, 14); text('$', x, y + 80, 62, GOLDL, INK, 9);
  for (let i = 0; i < 6; i++) ell(x - 130 + i * 52, y + 136, 10, 10, (Math.floor(t * 8) + i) % 2 ? CREAM : RED, 4);
}
// танк із музикантом, свиня з музикантом, рояль, барабанщик по планеті
function tankPlayer(x, y, s, t, i, dir = 1) { at(x, y, s, 0, () => { ctx.scale(dir, 1); musician(-20, -40, .52, t, i % 8, i, {}); gag('walkTank', 0, 40, 1.05, t, i); }); }
function pigPlayer(x, y, s, t, i) { at(x, y - 18 * Math.abs(Math.sin(t * 6.6 + i)), s, Math.sin(t * 6.6 + i) * .05, () => { porcPig(0, 0, .62); musician(10, -70, .5, t, (i * 3) % 8, i, { still: true }); }); }
function planetDrum(x, y, r, t, i, mars) {
  if (mars) marsPlanet(x, y, r, t, { rot: t * .2 }); else earth(x, y, r, t * .3);
  const hit3 = Math.abs(Math.sin((t - DROP) / BEAT * Math.PI + i));
  at(x, y - r * .96, r / 190, 0, () => { beast('bear', 0, 0, 1.1, t, { coat: '#c8362c', hat: 'cap', i, hand: [70, -60 - 120 * hit3], item: () => { line('M0,0 L40,60', 14, '#d9b98c'); ell(44, 66, 24, 24, CREAM, 6); } }); });
  if (hit3 < .2) { star(x + r * .3, y - r, r * .5, GOLDL, t * 5, 10); fs('rgba(255,240,190,.85)', 5); }
}
// увесь оркестр (без диригента). extras — труби, роялі, танки, свині, барабани планет
function orchestra3(t, o = {}) {
  const ext = o.extras ?? 1;
  if (ext > 0) {
    planetDrum(96, 300 + 16 * Math.sin(t * 2), 84 * ext, t, 1, false); planetDrum(996, 420 + 16 * Math.cos(t * 2), 76 * ext, t, 2, true);
    gag('pianoFly', 150 + 30 * Math.sin(t * 1.4), 640, .56 * ext, t, 1, -.08); gag('pianoFly', 930 + 26 * Math.sin(t * 1.7), 690, .5 * ext, t, 4, .1);
    megaHorn(40, 1100, .66 * ext, t, -.26, true); megaHorn(1040, 1100, .66 * ext, t + .45, .26, true);
  }
  platform3(t);
  orchRow(0, t, o); orchRow(1, t, o); orchRow(2, t, o);
  if (o.podium !== false) podium3(540, 1150, t);
  if (o.conductor) o.conductor();
  orchRow(3, t, o);
  if (ext > 0) { pigPlayer(540, 1500, .7 * ext, t, 3); tankPlayer(150, 1780, .8 * ext, t, 2, 1); tankPlayer(930, 1790, .8 * ext, t, 5, -1); }
  orchRow(4, t, o);
  [50, 300, 540, 790, 1040].forEach((x, j) => musician(x, 1975 + (j % 2) * 40, .74, t, (j * 3 + 1) % 8, j + 60));
}
