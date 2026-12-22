// PART 02: доповнення до спільних ригів (файли PART 01 не змінюються) і нові предмети.

// бічні обличчя можуть жувати/пити, поки співає середнє: o.visL / o.visR (null = власна форма)
function head(o) {
  const t = o.t || 0, spread = 246 + (o.spread || 0);
  halo(t, back(clamp(o.build ?? 4)));
  const mane = `M-232,-30 C-290,-190 -150,-262 0,-262 C150,-262 290,-190 232,-30 C262,40 222,70 250,${130 + Math.sin(t * 3) * 8} C190,128 176,70 160,40 L-160,40 C-176,70 -190,128 -250,${130 + Math.sin(t * 3 + 1) * 8} C-222,70 -262,40 -232,-30Z`;
  path(mane, HAIRD, 9); hatch(mane, 1.4, 12, '#5c4038', 3);
  const neck = 'M-122,150 C-116,230 -122,290 -152,340 L152,340 C122,290 116,230 122,150Z', yaw = o.yaw || 0;
  path(neck, lg(-150, 0, 150, 0, SKIN3, SKIN2, SKIN, SKIN2, '#8a4a34'), 9);
  ctx.save(); ctx.clip(new Path2D(neck)); soft(yaw * 40, 236, 190, 88, '70,22,12', .78); soft(-30, 312, 30, 46, LIGHT, .18); ctx.restore();
  line(`M${-84 + yaw * 20},236 Q-52,300 -16,338 M${84 + yaw * 20},236 Q52,300 16,338`, 5, 'rgba(110,46,28,.55)');
  for (const [s, v] of [[-1, 0], [1, 1]]) at(s * spread, 6 + (o.nod || 0) * .5, 1, s * (.04 + (o.fan || 0)), () => {
    if (s > 0) ctx.scale(-1, 1);
    const own = v ? o.visR : o.visL;
    // коли співає середнє, бічні роти рухаються стриманіше, щоб не відтягувати увагу
    sideFace({ t, vis: own === undefined ? o.vis && { ...o.vis, o: o.vis.o * .5 } : own, sing: (v ? o.singR : o.singL) ?? o.sing, brow: o.brow, lid: o.fear ? 0 : v ? (o.sing > .4 ? .9 : .3) : .28, glance: o.glance }, v);
  });
  at((o.yaw || 0) * 30, (o.nod || 0) + (o.pitch || 0) * 16, 1, (o.tilt || 0), () => {
    centerFace(o);
    earpieces(t); crown(t, o.build ?? 4);
  });
}
// середнє обличчя: можна зняти монокль (noMono) і звузити зіниці від страху (fear)
(() => {
  let src = centerFace.toString();
  const edit = (a, b) => { if (!src.includes(a)) throw new Error('rig: не знайдено ' + a); src = src.replace(a, b); };
  edit('ctx.save(); ctx.globalAlpha = .16;', 'if (!o.noMono) { ctx.save(); ctx.globalAlpha = .16;');
  edit('[3, 11]);', '[3, 11]); }');
  edit('else { ell(lx, ly, 23, 23', 'else if (o.fear) { ell(lx, ly, 10, 10, INK, 0); ell(lx + 3, ly - 3, 3, 3, \'#fff\', 0); } else { ell(lx, ly, 23, 23');
  // середнє обличчя співає: щелепа й губи мають бути читабельні на телефоні
  edit('clamp(o.vis.o) * 24', 'clamp(o.vis.o) * 36');
  edit('lips(0, 152 + jaw * .25, o.vis)', 'lips(0, 152 + jaw * .25, o.vis, 1.08)');
  centerFace = new Function('return (' + src + ')')();
})();

// точка капітала (локальні координати) -> екран
const CP = (c, x, y) => [c.x + x * c.s, c.y + y * c.s];
function monocle(x, y, s, rot) {
  at(x, y, s, rot, () => {
    ell(0, 0, 76, 74, 'rgba(187,221,255,.22)', 0); ell(0, 0, 80, 77, null, 26); ctx.strokeStyle = BRASS; ctx.lineWidth = 16; ctx.stroke();
    for (let i = 0; i < 8; i++) { const a = i * .785; ell(Math.cos(a) * 80, Math.sin(a) * 77, 5, 5, GOLDL, 2.5); }
    line('M-36,-38 q20,-18 44,-14', 8, '#fff'); line('M76,30 q40,50 10,110', 7, GOLD, [3, 11]);
  });
}
// невидима камера проти пустого: темний шар поверх
function shade(a, col = '10,5,6') { if (a <= 0) return; ctx.fillStyle = `rgba(${col},${a})`; ctx.fillRect(-900, -900, W + 1800, H + 1800); }
function glow(x, y, r, rgb, a) { if (a <= 0) return; ctx.fillStyle = rg(x, y, 0, r, `rgba(${rgb},${a})`, `rgba(${rgb},0)`); ctx.fillRect(x - r, y - r, r * 2, r * 2); }
function seamCrack(pts, k, w = 9, col = INK, light) {   // ламана, що прорізається на частку k
  if (k <= 0) return;
  const L = []; let total = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); total += d; }
  let left = total * clamp(k), d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 1; i < pts.length && left > 0; i++) { const q = Math.min(1, left / L[i - 1]); d += ` L${lerp(pts[i - 1][0], pts[i][0], q)},${lerp(pts[i - 1][1], pts[i][1], q)}`; left -= L[i - 1]; }
  if (light) line(d, w * 3.4, light);
  line(d, w, col);
}
// порцелянова свинка — одна й та сама в Марсі, в руках і на столі. (0,0) = центр тулуба, ширина ~460
function porcPig(x, y, s, o = {}) {
  at(x, y, s, o.rot || 0, () => {
    const white = () => rg(-70, -70, 10, 330, '#ffffff', '#f4ecdf', '#c9b7a6');
    for (const [lx, h] of [[-135, 74], [-55, 86], [70, 86], [145, 74]]) rect(lx - 30, 90, 60, h, white(), 8, 20);
    line('M205,-20 c60,-30 70,50 30,50 c-34,-4 -6,-56 34,-28', 20); line('M205,-20 c60,-30 70,50 30,50 c-34,-4 -6,-56 34,-28', 9, '#f4ecdf');
    ell(0, 0, 218, 158, white(), 10);
    path('M-138,-118 L-168,-204 L-82,-148Z', '#f2b9b7', 9); path('M-40,-150 L-18,-222 L40,-152Z', '#f2b9b7', 9);
    // синій розпис
    for (const [fx, fy, r] of [[70, 20, 34], [140, -48, 22], [10, 78, 18]]) { for (let i = 0; i < 6; i++) ell(fx + Math.cos(i * 1.047) * r, fy + Math.sin(i * 1.047) * r, r * .55, r * .55, '#3d6fb0', 3); ell(fx, fy, r * .5, r * .5, GOLD, 3); line(`M${fx - r * 1.6},${fy + r} q${r * .6},${r * .8} ${r * 1.8},${r * .5}`, 6, '#3d6fb0'); }
    ell(-168, 20, 66, 54, rg(-190, 0, 6, 90, '#ffd9d4', '#e8a09c'), 8); ell(-188, 20, 11, 19, '#7a3040', 0); ell(-148, 20, 11, 19, '#7a3040', 0);
    for (const ex of [-134, -66]) { ell(ex, -52, 18, 20, '#fff', 5); ell(ex - 4, -50, 9, 11, INK, 0); ell(ex - 1, -55, 3.5, 3.5, '#fff', 0); }
    rect(-34, -160, 132, 24, '#d9c7b5', 6, 12); rect(-18, -154, 100, 11, INK, 0, 5);   // щілина
    line('M-150,-80 C-110,-138 -40,-146 -10,-144', 18, 'rgba(255,255,255,.9)'); ell(150, 60, 10, 26, 'rgba(255,255,255,.75)', 0, .8);
  });
}
// Земля й монета із Землі
function continents(r) {
  for (const [x, y, k, a] of [[-.42, -.3, .42, .3], [.3, -.42, .3, -.4], [.36, .22, .4, .9], [-.2, .42, .3, -.2], [-.72, .28, .18, 0]]) {
    at(x * r, y * r, k * r / 100, a, () => path('M-80,-30 C-40,-90 30,-60 60,-70 C100,-40 60,0 80,30 C50,80 20,40 -10,70 C-50,60 -40,20 -70,20Z', '#6fa858', 100 / (k * r) * 4));
  }
}
function earth(x, y, r, rot = 0) {
  at(x, y, 1, 0, () => {
    ell(0, 0, r * 1.1, r * 1.1, 'rgba(140,220,255,.22)', 0);
    ell(0, 0, r, r, rg(-r * .4, -r * .4, r * .1, r * 1.5, '#7fd0ea', '#2f6fb0', '#1b3a66'), 0);
    ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip(); ctx.rotate(rot); continents(r);
    for (const [cx, cy, w] of [[-.3, -.6, .4], [.5, 0, .3], [-.4, .15, .35]]) line(`M${cx * r - w * r / 2},${cy * r} q${w * r / 2},${-r * .08} ${w * r},0`, r * .07, 'rgba(255,255,255,.7)');
    ctx.restore(); ell(0, 0, r, r, null, Math.max(4, r * .045));
  });
}
function earthCoin(x, y, r, rot = 0, spin = 0) {
  at(x, y, 1, rot, () => {
    ctx.scale(Math.max(.14, Math.abs(Math.cos(spin))), 1);
    ell(0, 0, r, r, rg(-r * .4, -r * .4, r * .1, r * 1.4, GOLDL, GOLD, GOLD2), Math.max(4, r * .07));
    for (let i = 0; i < 28; i++) { const a = i * .2244; line(`M${Math.cos(a) * r * .84},${Math.sin(a) * r * .84} L${Math.cos(a) * r * .95},${Math.sin(a) * r * .95}`, r * .035, '#8a5a10'); }
    ell(0, 0, r * .74, r * .74, null, r * .045);
    ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r * .72, 0, 7); ctx.clip(); ctx.globalAlpha = .85;
    for (const [x0, y0, k] of [[-.3, -.22, .34], [.26, .14, .32], [-.12, .36, .22], [.22, -.34, .2]]) at(x0 * r, y0 * r, k * r / 100, 0, () => path('M-80,-30 C-40,-90 30,-60 60,-70 C100,-40 60,0 80,30 C50,80 20,40 -10,70 C-50,60 -40,20 -70,20Z', '#a86f14', 0));
    ctx.restore();
  });
}
// Марс: o.bite, o.wrap (0..1 обгортка), o.tab (висмикнутий язичок), o.perfume, o.split (розкол)
function marsBall(r) {
  if (r < 1) return;
  ell(0, 0, r, r, rg(-r * .4, -r * .4, r * .1, r * 1.5, '#f6a06a', '#c8502c', '#6d2416'), 0);
  ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip();
  for (const [x, y, k] of [[-.45, -.2, .2], [.3, -.45, .14], [.42, .28, .24], [-.2, .5, .13], [.05, .02, .1], [-.6, .34, .09]]) { ell(x * r, y * r, k * r, k * r * .86, '#9a3a22', r * .02); ell(x * r + k * r * .15, y * r + k * r * .15, k * r * .62, k * r * .5, '#b8482a', 0); }
  ell(0, -r * .96, r * .4, r * .2, '#f6ece0', r * .025); ctx.restore(); ell(0, 0, r, r, null, Math.max(4, r * .045));
}
function marsPlanet(x, y, r, t, o = {}) {
  at(x, y, 1, o.rot || 0, () => {
    const split = o.split || 0;
    if (split > 0) {
      for (const sd of [-1, 1]) at(sd * split * r * 1.15, split * r * .5, 1, sd * split * .9, () => { ctx.beginPath(); ctx.moveTo(0, -r * 1.2); for (let i = 0; i <= 6; i++) ctx.lineTo((i % 2 ? .16 : -.06) * r * (i > 0 && i < 6), -r + i * r / 3); ctx.lineTo(0, r * 1.2); ctx.lineTo(sd * r * 1.3, r * 1.2); ctx.lineTo(sd * r * 1.3, -r * 1.2); ctx.closePath(); ctx.save(); ctx.clip(); marsBall(r); ctx.restore(); });
      return;
    }
    marsBall(r);
    const w = o.wrap || 0;
    if (w > 0) {
      ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r * 1.02, 0, 7); ctx.clip();
      const h = r * .86 * w;
      rect(-r * 1.1, -h / 2 + r * .08, r * 2.2, h, lg(0, -h / 2, 0, h / 2, '#e2554a', '#c8323a', '#8e1f1d'), 7);
      line(`M${-r * 1.1},${-h / 2 + r * .14} H${r * 1.1} M${-r * 1.1},${h / 2 + r * .02} H${r * 1.1}`, r * .06, GOLDL);
      if (w > .7) text('MARS', -r * .08, r * .09, r * .36, GOLDL, INK, r * .07);
      ctx.restore(); ell(0, 0, r, r, null, Math.max(4, r * .045));
      if (w > .9 && !o.noEnds) for (const sd of [-1, 1]) path(`M${sd * r * .95},${-r * .16} L${sd * r * 1.34},${-r * .4} L${sd * r * 1.24},${r * .08} L${sd * r * 1.36},${r * .5} L${sd * r * .95},${r * .28}Z`, '#c8323a', 6);
      if (o.tab !== undefined) at(r * .78, r * .42, 1, .5 + o.tab, () => { path(`M0,0 l${r * .3},${r * .02} l${-r * .02},${r * .16} l${-r * .28},${-r * .02}Z`, '#ff5a3a', 5); line(`M${r * .3},${r * .02} q${r * .2},${r * .1} ${r * .1},${r * .28}`, 4, GOLD); });
    }
    if (o.bow) at(0, -r * .98, o.bow, 0, () => { for (const sd of [-1, 1]) path(`M0,0 C${sd * r * .2},${-r * .46} ${sd * r * .7},${-r * .36} ${sd * r * .5},${-r * .02} C${sd * r * .5},${r * .1} ${sd * r * .18},${r * .08} 0,0Z`, GOLD, 6); ell(0, 0, r * .12, r * .12, GOLDL, 5); });
    if (o.cap) at(0, -r * 1.02, o.cap, 0, () => { rect(-r * .16, -r * .26, r * .32, r * .3, BRASS, 7, 8); rect(-r * .24, -r * .42, r * .48, r * .18, GOLD, 7, 10); ell(r * .5, -r * .34, r * .17, r * .2, PINK, 7); line(`M${r * .23},${-r * .34} h${r * .12}`, 9); });
  });
}
function rover(x, y, s, t, rot = 0) {
  at(x, y, s, rot, () => {
    for (const wx of [-52, 0, 52]) at(wx, 26, 1, t * 12, () => { ell(0, 0, 24, 24, '#3a3440', 6); line('M-16,0 H16 M0,-16 V16', 5, STEEL); });
    rect(-76, -26, 152, 42, '#e8e2d6', 7, 10); rect(-66, -44, 70, 16, JADE, 5, 4);
    line('M36,-26 V-84', 10); rect(16, -116, 56, 36, '#e8e2d6', 6, 10); ell(54, -98, 11, 11, INK, 0); ell(57, -101, 4, 4, '#fff', 0);
    line('M-60,-44 L-84,-86', 5); ell(-86, -90, 8, 8, RED, 4);
  });
}
// придворні: 0 міністр, 1 король, 2 генерал, 3 банкір, 4 оратор. (0,0) = ступні, зріст ~430
// голова міністра/вождя (центр у 0,0)
function courtierHead(kind, i, o = {}) {
  const skin = [SKIN, SKINL, SKIN2][i % 3];
  ell(0, 0, 62, 68, skin, 8); soft(30, 10, 34, 56, DARK, .4);
  const lk = o.look ?? 0, happy = o.happy;
  for (const sd of [-1, 1]) { if (happy) line(`M${sd * 24 - 12},-8 q12,-16 24,0`, 6); else { ell(sd * 24, -10, 13, 14, '#fff6e4', 4); ell(sd * 24 + lk * 5, -8, 6, 6, INK, 0); } }
  ell(0, 8, 13, 16, SKIN2, 5);
  if (o.tongue) { path('M-24,30 Q0,56 24,30Z', '#57161a', 5); } else line(`M-22,36 q22,${o.sad ? -12 : 16} 44,0`, 6);
  if (i % 3 === 0) path('M0,22 C-18,12 -42,16 -46,34 C-28,24 -12,34 0,28 C12,34 28,24 46,34 C42,16 18,12 0,22Z', HAIRD, 3);
  if (kind === 4) path('M-30,44 Q0,120 30,44 Q0,66 -30,44Z', '#8a8078', 5);
  if (kind === 0) { rect(-44, -128, 88, 72, INK, 6, 8); rect(-66, -66, 132, 14, INK, 4, 6); rect(-44, -86, 88, 14, RED, 0); }
  else if (kind === 1) { path('M-52,-54 L-62,-126 L-28,-92 L0,-138 L28,-92 L62,-126 L52,-54Z', GOLD, 6); ell(0, -74, 9, 9, RED, 3); }
  else if (kind === 2) { path('M-62,-48 Q-62,-112 0,-112 Q62,-112 62,-48Z', '#2f5238', 6); rect(-68, -56, 136, 16, INK, 0, 6); star(0, -82, 18, GOLD); }
  else if (kind === 3) { path('M-60,-30 Q-64,-76 0,-72 Q64,-76 60,-30 Q40,-58 0,-56 Q-40,-58 -60,-30Z', '#b9b0a4', 5); ell(24, -10, 22, 22, null, 5); line('M44,0 q16,30 -4,60', 3, GOLD); }
  else { path('M-58,-20 Q-70,-80 0,-72 Q70,-80 58,-20 Q30,-52 0,-48 Q-30,-52 -58,-20Z', '#c8672c', 5); }
}
function courtier(x, y, s, kind, t, o = {}) {
  const bow = o.bow || 0, i = o.i || 0, kneel = o.kneel || 0;
  at(x, y, s, 0, () => {
    const coat = [NAVY2, '#8e1f3a', '#3f6b4a', '#5a4a3a', '#2f5f86'][kind], leg = kneel ? 70 : 150;
    ell(0, 6, 110, 22, 'rgba(0,0,0,.28)', 0);
    for (const sd of [-1, 1]) { rect(sd * 34 - 22, -leg, 44, leg, '#2b2233', 7, 12); ell(sd * 46, 0, 40, 18, INK, 0); }
    if (kneel) { rect(-150, -34, 150, 38, '#2b2233', 7, 18); ell(-152, -8, 20, 24, INK, 0); ell(8, -28, 34, 28, '#2b2233', 7); }
    at(0, -leg, 1, bow * .95 * (i % 2 ? 1 : -1), () => {
      path('M-86,6 C-90,-100 -66,-160 -30,-176 L30,-176 C66,-160 90,-100 86,6Z', coat, 8);
      if (kind === 0) { path('M-18,-174 L0,-70 L18,-174Z', CREAM, 5); path('M-8,-160 L0,-96 L8,-160Z', RED, 3); }
      else if (kind === 1) { path('M-88,6 C-92,-90 -70,-150 -40,-170 L-22,6Z M88,6 C92,-90 70,-150 40,-170 L22,6Z', '#f3e4c4', 6); for (let k = 0; k < 5; k++) ell((k % 2 ? 1 : -1) * 56, -30 - k * 24, 5, 8, INK, 0); }
      else if (kind === 2) { for (let k = 0; k < 9; k++) star(-56 + (k % 3) * 26, -128 + Math.floor(k / 3) * 30, 14, k % 2 ? GOLD : '#d9d4c8'); line('M-66,-168 h44 M22,-168 h44', 22, GOLD); }
      else if (kind === 3) { line('M-40,-70 Q0,-30 44,-70', 7, GOLD, [8, 7]); ell(48, -70, 16, 16, GOLD, 4); for (const k of [-126, -100, -74]) ell(0, k, 6, 6, GOLDL, 2); }
      else { path('M-60,-168 L60,-12 L30,6 L-80,-140Z', RED, 5); ell(6, -82, 17, 17, GOLD, 4); }
      at(0, -234, 1, 0, () => courtierHead(kind, i, o));
    });
    if (o.ticket) at(-78, -leg - 80, 1, -.2 + .1 * Math.sin(t * 3 + i), () => { rect(-30, -20, 60, 40, CREAM, 5, 6); text(String(100 + i * 37 % 899), 0, 2, 22); });
  });
}
function goose(x, y, s, t) { at(x, y, s, 0, () => { ell(0, 0, 70, 46, lg(0, -40, 0, 40, GOLDL, GOLD, GOLD2), 7); hose(44, -10, 80, -70, 54, -96, 26, GOLD); ell(58, -102, 26, 22, GOLD, 6); path('M80,-106 l34,8 -32,12Z', '#e8803a', 5); ell(62, -108, 5, 5, INK, 0); path('M-20,-14 q40,-10 56,22 q-36,14 -56,-22Z', GOLDL, 4); sparkle(-50, -50, 22, t, 2); }); }
function factoryTray(x, y, s, t) { at(x, y, s, 0, () => { rect(-100, 40, 200, 18, '#d9d4c8', 6, 9); path('M-84,40 V-20 L-48,-44 V-20 L-12,-44 V-20 L24,-44 V40Z', '#8a4a5a', 6); rect(36, -70, 26, 110, RED, 6); smoke(48, -84, t, .5); for (let i = 0; i < 4; i++) rect(-72 + i * 30, 0, 14, 18, GOLD, 3); }); }
// кімната з PART 01 (та сама, що в intro) з темним телевізором
function room(t) {
  ctx.fillStyle = lg(0, 0, 0, 1500, '#1f3b45', '#3a5560'); ctx.fillRect(-500, -500, 2100, 2700);
  for (let x = -440; x < 1540; x += 90) { line(`M${x},-500 V1500`, 26, 'rgba(20,35,42,.55)'); line(`M${x + 45},-500 V1500`, 4, 'rgba(240,178,58,.25)'); for (let y = -380 + (x % 180 ? 90 : 0); y < 1450; y += 180) { ell(x + 45, y, 15, 15, 'rgba(240,178,58,.28)', 0); text('$', x + 45, y + 2, 20, '#1f3b45'); } }
  rect(60, 170, 330, 460, '#8a4b2a', 12, 165); ctx.save(); ctx.beginPath(); ctx.roundRect(78, 188, 294, 424, 147); ctx.clip(); ctx.fillStyle = lg(0, 188, 0, 612, '#141a3a', '#4a3a68'); ctx.fillRect(78, 188, 294, 424);
  ell(270, 280, 54, 54, CREAM, 5); ell(292, 264, 46, 46, '#1f2448', 0); for (let i = 0; i < 26; i++) ell(90 + rand(i) * 270, 200 + rand(i + 30) * 230, 2 + 2 * Math.abs(Math.sin(t * 2 + i)), 2.5, CREAM, 0);
  skyline(600, t, t * 8, 9, '#2b2233', '#372a48', 80, 230, 66); ctx.restore(); line('M225,190 V612 M80,420 H370', 14, '#8a4b2a');
  for (const s of [0, 1]) at(s ? 372 : 78, 150, 1, Math.sin(t * 2 + s * 3) * .03 + (s ? -1 : 1) * .12, () => path(`M0,0 q${s ? 90 : -90},260 ${s ? 20 : -20},520 q${s ? 60 : -60},-20 ${s ? 80 : -80},-10 L${s ? 68 : -68},0Z`, DRED, 7));
  at(880, 260, 1, 0, () => { gear(0, 0, 100, 16, t * .2, BRASS, 7); ell(0, 0, 84, 84, '#fdf0d0', 6); for (let i = 0; i < 12; i++) line(`M${Math.cos(i * .524) * 62},${Math.sin(i * .524) * 62} L${Math.cos(i * .524) * 74},${Math.sin(i * .524) * 74}`, 6); line('M0,0 L0,-50', 10); line(`M0,0 L${Math.cos(t * 3) * 60},${Math.sin(t * 3) * 60}`, 6, RED); at(0, 110, 1, .3 * Math.sin(t * Math.PI), () => { line('M0,0 V110', 7, GOLD); coin(0, 140, 34, 0); }); });
  rect(470, 190, 190, 230, GOLD2, 8, 8); rect(488, 208, 154, 194, CREAM, 5); ell(565, 300, 52, 62, PINK, 6); ell(565, 310, 24, 20, '#f2a9a0', 5); ell(546, 280, 7, 7, INK, 0); ell(584, 280, 7, 7, INK, 0); line('M525,240 l14,30 M605,240 l-14,30', 10);
  rect(-500, 1420, 2100, 1000, '#6b4a33', 10); for (let x = -500; x < 1600; x += 150) line(`M${x},1430 L${x * 1.5 - 270},2500`, 5, '#4d3424');
  ell(560, 1640, 520, 150, DRED, 9); ell(560, 1640, 440, 118, null, 6); ell(560, 1640, 360, 88, '#2f6b66', 6);
  // телевізор-скарбничка з PART 01
  at(845, 800, .6, 0, () => {
    for (const s of [-1, 1]) path(`M${s * 250},420 L${s * 320},1040 L${s * 250},1040 L${s * 170},420Z`, '#5a2f22', 9);
    for (const s of [-1, 1]) at(s * 270, -300, 1, 0, () => path(`M${-s * 60},10 L${s * 60},-140 L${s * 80},30Z`, PINKD, 10));
    path('M-340,-300 Q0,-360 340,-300 Q372,70 340,420 Q0,460 -340,420 Q-372,70 -340,-300Z', lg(-340, -300, 340, 420, '#c8763c', '#9a5328', '#6d3418'), 12);
    rect(-290, -270, 580, 520, BRASS, 10, 90); rivets([[-270, -250], [270, -250], [-270, 230], [270, 230], [0, -260], [0, 240]], 10);
    ctx.save(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.clip(); tvScreen(t, 0); ctx.restore(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.stroke();
    ell(0, 340, 108, 70, '#f2a9a0', 10); ell(-36, 340, 17, 30, '#6a2233', 6); ell(36, 340, 17, 30, '#6a2233', 6);
    for (const s of [-1, 1]) { gauge(s * 220, 335, 56, .1); for (let i = 0; i < 3; i++) line(`M${s * 130},${310 + i * 28} h${s * 40}`, 9); }
    at(-200, -330, 1, 0, () => { line('M0,0 L-70,-170', 9); ell(-74, -180, 20, 20, RED, 6); }); at(200, -330, 1, 0, () => { line('M0,0 L70,-170', 9); ell(74, -180, 20, 20, RED, 6); });
  });
}
function cat(x, y, s, t, o = {}) {
  at(x, y, s, 0, () => {
    line(`M70,60 q120,${Math.sin(t * 3) * 40} 90,-110`, 34);
    ell(0, 0, 100, 110, '#2b2233', 9);
    for (const sd of [-1, 1]) hose(sd * 50, 60, sd * 80, 100, sd * 52, 112, 34, '#2b2233');
    ell(-10, -130, 78, 68, '#2b2233', 9); path('M-78,-160 L-72,-240 L-24,-186Z M20,-192 L66,-244 L68,-158Z', '#2b2233', 8);
    for (const ex of [-40, 20]) { ell(ex, -140, 17, 20, GOLD, 4); ell(ex, -140, 4, 16, INK, 0); }
    line('M-16,-104 h-70 M-16,-92 l-64,18 M4,-104 h70 M4,-92 l64,18', 3, CREAM); line('M-30,-96 q20,16 40,0', 4, CREAM);
  });
}
function hammer(x, y, s, rot) {   // (x,y) = місце хвата, боєк угорі
  at(x, y, s, rot, () => {
    rect(-20, -300, 40, 370, lg(-20, 0, 20, 0, '#8a5a30', '#c8955a'), 8, 16);
    rect(-120, -380, 240, 116, lg(0, -380, 0, -264, '#c8d2d6', STEEL, STEELD), 10, 22); rect(-142, -370, 34, 96, STEELD, 8, 12); rect(108, -370, 34, 96, STEELD, 8, 12);
    line('M-90,-356 H60', 10, 'rgba(255,255,255,.7)');
  });
}
// один напис приспіву, вище, ніж у PART 01
const SHOUTS2 = [[113.74, 115.1], [118.26, 119.4], [121.40, 122.3]];   // на четвертому вигуку напису нема: кадр віддано тріщині
function stamp2(t) {
  for (const [a, b] of SHOUTS2) if (t >= a && t < b + .2) {
    const k = back(seg(t, a, a + .16)), out = seg(t, b, b + .2);
    ctx.save(); ctx.globalAlpha = 1 - out;
    const low = a > 120; at(500 + Math.sin(t * 60) * 4, low ? 1468 : 1420, lerp(low ? 1.4 : 1.9, low ? .6 : .82, k), -.04, () => { rect(-430, -92, 860, 184, RED, 12, 28); rect(-406, -70, 812, 140, null, 5, 18); text('КАПИТАЛ!', 0, 6, 138, CREAM, INK, 16); });
    ctx.restore();
  }
}
