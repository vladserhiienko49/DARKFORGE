// Трюки та ефекти
// шлях по ключах [t, x, y, rot, висота_дуги]; дуга — на відрізку, що закінчується в цьому ключі
function keys(t, k) {
  if (t <= k[0][0]) return { x: k[0][1], y: k[0][2], rot: k[0][3] || 0, air: 0, i: 0 };
  for (let i = 1; i < k.length; i++) if (t < k[i][0]) {
    const a = k[i - 1], b = k[i], p = (t - a[0]) / (b[0] - a[0]), e = b[4] ? p : eio(p), air = b[4] ? Math.sin(p * Math.PI) : 0;
    return { x: lerp(a[1], b[1], e), y: lerp(a[2], b[2], e) - (b[4] || 0) * air, rot: lerp(a[3] || 0, b[3] || 0, p), air, i };
  }
  const z = k[k.length - 1]; return { x: z[1], y: z[2], rot: z[3] || 0, air: 0, i: k.length };
}
// вибух: спалах, кільце і предмети з гравітацією. kind: coin | bill | gear | petal | mix | conf
function boom(x, y, t, t0, o = {}) {
  const u = t - t0, dur = o.dur || 1.2; if (u < 0 || u > dur) return;
  const n = o.n || 18, v = o.v || 900, s = o.s || 1, kind = o.kind || 'mix';
  if (u < .2) { const k = u / .2; ctx.save(); ctx.globalAlpha = 1 - k * k; star(x, y, (90 + 190 * eout(k)) * s, GOLDL, t * 2, 12); star(x, y, (50 + 110 * eout(k)) * s, '#fff6e4', -t * 3, 9); ctx.restore(); }
  if (u < .4) { ctx.save(); ctx.globalAlpha = 1 - u / .4; ell(x, y, (60 + u * 900) * s, (60 + u * 900) * s, null, 16 * (1 - u / .4)); ctx.restore(); }
  for (let i = 0; i < n; i++) {
    const a = i * 2.399 + (o.seed || 0), sp = v * (.45 + rand(i + 7) * .75);
    const px = x + Math.cos(a) * sp * u * .8, py = y + Math.sin(a) * sp * u * .8 - 320 * u + 1250 * u * u;
    const k = kind === 'mix' ? ['coin', 'bill', 'coin', 'gear'][i % 4] : kind, sz = s * (1 - .35 * u / dur);
    ctx.save(); ctx.globalAlpha = 1 - seg(u, dur * .72, dur);
    if (k === 'coin') coin(px, py, 30 * sz, 0, u * 14 + i);
    else if (k === 'bill') bill(px, py, .6 * sz, a + u * 5, u * 16 + i);
    else if (k === 'gear') gear(px, py, 34 * sz, 9, u * 9 * (i % 2 ? 1 : -1), i % 2 ? BRASS : STEEL, 5);
    else if (k === 'petal') at(px, py, sz, a + u * 6, () => path('M0,-34 C26,-20 22,22 0,34 C-22,22 -26,-20 0,-34Z', i % 2 ? RED : PINK, 4));
    else at(px, py, sz, a + u * 9, () => rect(-14, -8, 28, 16, [RED, GOLD, JADE, PINK, CREAM][i % 5], 3));
    ctx.restore();
  }
}
// зірочки навколо голови після удару
function dizzy(x, y, t, r = 90) { for (let i = 0; i < 3; i++) { const a = t * 7 + i * 2.09; star(x + Math.cos(a) * r, y + Math.sin(a) * r * .32, r * .22, GOLDL, t * 4, 5); } }
// лінії швидкості по краях кадру (екранні координати)
function speedLines(k) {
  if (k <= .03) return;
  ctx.save(); ctx.globalAlpha = Math.min(1, k) * .7; ctx.fillStyle = CREAM;
  for (let i = 0; i < 46; i++) { const a = i * .1366 + rand(i) * .08, r0 = 760 + rand(i + 3) * 260, c = Math.cos(a), s = Math.sin(a), w = .006 + rand(i + 5) * .008;
    ctx.beginPath(); ctx.moveTo(540 + c * r0, 960 + s * r0 * 1.5); ctx.lineTo(540 + Math.cos(a - w) * 1800, 960 + Math.sin(a - w) * 2700); ctx.lineTo(540 + Math.cos(a + w) * 1800, 960 + Math.sin(a + w) * 2700); ctx.fill(); }
  ctx.restore();
}
function rocket(x, y, s, rot, t) {
  at(x, y, s, rot, () => {
    path(`M-30,70 Q${Math.sin(t * 31) * 14},${190 + Math.sin(t * 23) * 30} 30,70Z`, '#ff8a2a', 7); path('M-16,70 Q0,140 16,70Z', GOLDL, 0);
    for (const sd of [-1, 1]) path(`M${sd * 34},10 L${sd * 72},84 L${sd * 26},66Z`, RED, 7);
    path('M0,-112 C46,-60 46,20 32,72 L-32,72 C-46,20 -46,-60 0,-112Z', CREAM, 8); path('M0,-112 C20,-90 30,-72 33,-56 L-33,-56 C-30,-72 -20,-90 0,-112Z', RED, 6); ell(0, -16, 20, 20, '#48bddb', 7);
  });
}
// феєрверк-ракета: злітає з (x0,y0) у (x1,y1) і вибухає
function skyRocket(t, t0, x0, y0, x1, y1, seed = 0) {
  const k = seg(t, t0, t0 + .7);
  if (k > 0 && k < 1) { const e = ein(k), x = lerp(x0, x1, e) + Math.sin(k * 9 + seed) * 30, y = lerp(y0, y1, e); smoke(x, y + 110, t * 2 + seed, .7, CREAM, 3); rocket(x, y, .7, (x1 - x0) / 900, t); }
  boom(x1, y1, t, t0 + .7, { kind: 'conf', n: 34, v: 620, seed });
}
// пружинна "гармошка" з клешнею
function claw(x0, y0, x1, y1, open, t) {
  const n = 9, dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1, nx = -dy / d * 30, ny = dx / d * 30;
  for (const sd of [1, -1]) { let p = `M${x0},${y0}`; for (let i = 1; i < n; i++) p += ` L${x0 + dx * i / n + nx * sd * (i % 2 ? 1 : -1)},${y0 + dy * i / n + ny * sd * (i % 2 ? 1 : -1)}`; p += ` L${x1},${y1}`; line(p, 18); line(p, 9, STEEL); }
  at(x1, y1, 1, Math.atan2(dy, dx), () => { for (const sd of [-1, 1]) at(0, 0, 1, sd * open * .6, () => { line(`M0,0 q50,${sd * 60} 104,${sd * 16}`, 34); line(`M0,0 q50,${sd * 60} 104,${sd * 16}`, 20, BRASS); }); ell(0, 0, 30, 30, BRASS, 8); ell(0, 0, 10, 10, INK, 0); });
}
