// Деталі: градієнти, штрихування, заклепки, шестерні, руки, реквізит
const GOLD = '#f0b23a', GOLD2 = '#b9781d', GOLDL = '#ffe08a', PINK = '#e8878d', PINKD = '#b8555f', JADE = '#2f8a80',
  SKINL = '#f6cba6', SKIN2 = '#d4946c', SKIN3 = '#a96a4c', HAIRD = '#2a1d1b', HAIRL = '#6b4a3c', BRASS = '#d89b45', STEEL = '#9aa7ad', STEELD = '#5b6870';

function lg(x0, y0, x1, y1, ...c) { const g = ctx.createLinearGradient(x0, y0, x1, y1); c.forEach((v, i) => g.addColorStop(i / (c.length - 1), v)); return g; }
function rg(x, y, r0, r1, ...c) { const g = ctx.createRadialGradient(x, y, r0, x, y, r1); c.forEach((v, i) => g.addColorStop(i / (c.length - 1), v)); return g; }
// гравюрне штрихування всередині контуру
function hatch(d, ang = .7, gap = 11, col = 'rgba(28,18,16,.22)', lw = 2.5, R = 700, cx = 0, cy = 0) {
  ctx.save(); ctx.clip(typeof d === 'string' ? new Path2D(d) : d); ctx.translate(cx, cy); ctx.rotate(ang);
  ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
  for (let y = -R; y <= R; y += gap) { ctx.moveTo(-R, y); ctx.lineTo(R, y); }
  ctx.stroke(); ctx.restore();
}
const rivets = (pts, r = 6, col = GOLDL) => { for (const [x, y] of pts) ell(x, y, r, r, col, 3); };
function gear(x, y, r, n, rot, col = BRASS, sw = 5) {
  at(x, y, 1, rot, () => {
    ctx.beginPath();
    for (let i = 0; i < n; i++) {
      const a = i * Math.PI * 2 / n, s = Math.PI / n;
      for (const [k, rr] of [[0, r], [.2, r * 1.22], [.8, r * 1.22], [1, r]]) ctx.lineTo(Math.cos(a + k * s) * rr, Math.sin(a + k * s) * rr);
      ctx.lineTo(Math.cos(a + 2 * s) * r, Math.sin(a + 2 * s) * r);
    }
    ctx.closePath(); fs(col, sw);
    ell(0, 0, r * .64, r * .64, null, 3);
    for (let i = 0; i < 4; i++) ell(Math.cos(i * 1.571) * r * .42, Math.sin(i * 1.571) * r * .42, r * .13, r * .13, INK, 0);
    ell(0, 0, r * .16, r * .16, GOLDL, 3);
  });
}
function gauge(x, y, r, v) {
  ell(x, y, r, r, BRASS, 6); ell(x, y, r * .76, r * .76, '#fdf0d0', 4);
  for (let i = 0; i <= 6; i++) { const a = Math.PI * (.8 + i * .233); line(`M${x + Math.cos(a) * r * .52},${y + Math.sin(a) * r * .52} L${x + Math.cos(a) * r * .68},${y + Math.sin(a) * r * .68}`, 3); }
  const a = Math.PI * (.8 + clamp(v) * 1.4); line(`M${x},${y} L${x + Math.cos(a) * r * .66},${y + Math.sin(a) * r * .66}`, 5, RED); ell(x, y, 5, 5, INK, 0);
}
function star(x, y, r, col = GOLD, rot = 0, n = 5) {
  ctx.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot - Math.PI / 2 + i * Math.PI / n, rr = i % 2 ? r * .45 : r; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.closePath(); fs(col, 3);
}
function smoke(x, y, t, s = 1, col = CREAM, n = 4) {
  for (let i = 0; i < n; i++) { const k = (t * .55 + i / n) % 1; ctx.save(); ctx.globalAlpha = 1 - k * k; ell(x + Math.sin(k * 7 + i) * 22 * s + k * 30 * s, y - k * 170 * s, (16 + k * 38) * s, (14 + k * 32) * s, col, 4); ctx.restore(); }
}
// купюра з "гравюрою"
function bill(x, y, s, rot, flap = 0, col = '#93b56f') {
  at(x, y, s, rot, () => {
    ctx.scale(1, 1 - .5 * Math.abs(Math.sin(flap)));
    rect(-90, -46, 180, 92, col, 6, 8); ctx.strokeStyle = '#4e6b42'; ctx.lineWidth = 3; ctx.strokeRect(-80, -37, 160, 74);
    ell(0, 0, 28, 33, '#cfe0aa', 3); text('$', 0, 3, 42, '#2f4a2c');
    for (const s2 of [-1, 1]) { ell(s2 * 62, -18, 9, 9, null, 3); ell(s2 * 62, 18, 9, 9, null, 3); line(`M${s2 * 44},-8 v16 M${s2 * 36},-14 v28`, 3, '#4e6b42'); }
  });
}
// палець-"ковбаска"
// один палець: ламана з круглими кінцями, власний контур — пальці ніколи не зливаються
function digit(pts, w, col, ring) {
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(...pts[0]); for (const p of pts.slice(1)) ctx.lineTo(...p);
  ctx.strokeStyle = INK; ctx.lineWidth = w + 12; ctx.stroke(); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke();
  const n = pts.length - 1, [ax, ay] = pts[n - 1], [bx, by] = pts[n], d = Math.hypot(bx - ax, by - ay) || 1, ux = (bx - ax) / d, uy = (by - ay) / d;
  if (n > 1) line(`M${ax - uy * w * .28},${ay + ux * w * .28} L${ax + uy * w * .28},${ay - ux * w * .28}`, 3, 'rgba(60,30,20,.45)');
  if (ring) at(ax - (ax - pts[n - 2 < 0 ? 0 : n - 2][0]) * .4, ay - (ay - pts[n - 2 < 0 ? 0 : n - 2][1]) * .4, 1, Math.atan2(uy, ux) + Math.PI / 2, () => { rect(-w / 2 - 3, -8, w + 6, 16, GOLD, 4, 7); ell(0, 0, 6, 6, ring, 3); });
}
// прямий трохи зігнутий палець із основи під кутом a (0 = вгору)
function ray(x, y, a, len, bend = 0) {
  const m = [x + Math.sin(a) * len * .55, y - Math.cos(a) * len * .55];
  return [[x, y], m, [m[0] + Math.sin(a + bend) * len * .45, m[1] - Math.cos(a + bend) * len * .45]];
}
// кисть: open | point | fist | grip | pinch | thumb. Долоня в (0,0), пальці вгору (-y). o: {col, cuff, ring}
function hand(x, y, s, rot, pose = 'open', flip = 1, t = 0, o = {}) {
  const col = o.col || '#fdf1da', glove = !o.col, cuff = o.cuff ?? glove, ring = o.ring ?? glove;
  at(x, y, s, rot, () => {
    ctx.scale(flip, 1);
    if (cuff) { path('M-44,46 L44,46 L56,122 L-56,122Z', '#fdf6e6', 7); line('M-50,84 H50', 4); ell(30, 102, 12, 12, GOLD, 4); ell(30, 102, 5, 5, RED, 0); }
    const palm = () => {
      path('M-48,-30 C-60,14 -46,58 -12,62 L14,62 C48,58 60,18 52,-30 C30,-46 -28,-46 -48,-30Z', col, 6);
      if (glove) line('M-20,6 v26 M2,2 v32 M24,6 v26', 4, '#c4ab84'); else line('M-36,6 Q-6,14 -10,50', 4, 'rgba(60,30,20,.4)');
    };
    const curled = (xs, len = 30) => xs.forEach(fx => digit([[fx, -8], [fx, -8 - len]], 23, col));
    const wig = i => Math.sin(t * 7 + i * 1.3) * .035;
    if (pose === 'open') {
      [[-37, -.24, 80], [-13, -.08, 98], [13, .08, 92], [37, .25, 72]].forEach(([fx, a, len], i) => digit(ray(fx, -26, a + wig(i), len), 23, col, ring && i === 1 ? RED : null));
      digit([[-32, 32], [-66, 8], [-82, -30]], 27, col); palm();
    } else if (pose === 'point') {
      digit(ray(-27, -26, -.03, 104), 25, col, ring ? RED : null); palm(); curled([2, 27, 47], 28);
      digit([[-44, 34], [-22, 16], [12, 10]], 26, col);
    } else if (pose === 'pinch') {
      [[4, .16, 84], [27, .36, 74], [45, .58, 58]].forEach(([fx, a, len], i) => digit(ray(fx, -26, a + wig(i), len, .12), 22, col, ring && i === 0 ? JADE : null));
      palm(); digit([[-26, -28], [-36, -76], [-60, -92]], 23, col); digit([[-36, 34], [-78, 0], [-76, -68]], 27, col);
    } else {
      palm(); curled([-35, -12, 12, 35], pose === 'grip' ? 36 : 28);
      if (pose === 'thumb') digit([[-44, 28], [-60, -18], [-58, -62]], 27, col);
      else digit([[-48, 32], [-24, 14], [18, 14]], 27, col);
    }
  });
}
// рука з ліктем: плече -> зап'ястя (двосегментна IK), потім кисть, що продовжує передпліччя
function arm(sx, sy, wx, wy, o = {}) {
  const L = o.len || 230, w = o.w || 80, hs = o.hs || w / 80;
  let dx = wx - sx, dy = wy - sy, d = Math.hypot(dx, dy) || 1;
  const L2 = Math.max(L, d / 2 + 1), h = Math.sqrt(Math.max(0, L2 * L2 - d * d / 4));
  const bend = o.bend ?? 1, ex = sx + dx / 2 - dy / d * h * bend, ey = sy + dy / 2 + dx / d * h * bend;
  const seg2 = (pts, width, col) => { ctx.beginPath(); ctx.moveTo(...pts[0]); for (const p of pts.slice(1)) ctx.lineTo(...p); ctx.strokeStyle = col; ctx.lineWidth = width; ctx.stroke(); };
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  seg2([[sx, sy], [ex, ey], [wx, wy]], w + 16, INK);
  seg2([[ex, ey], [wx, wy]], w * .8, o.fore || SKIN);
  seg2([[sx, sy], [ex, ey]], w, o.sleeve || '#d9c9a6');
  const a = Math.atan2(wy - ey, wx - ex);
  if (o.roll !== false) at(ex + Math.cos(a) * w * .35, ey + Math.sin(a) * w * .35, 1, a, () => rect(-w * .2, -w * .52, w * .4, w * 1.04, o.sleeve || '#d9c9a6', 6, w * .14));
  hand(wx + Math.cos(a) * 42 * hs, wy + Math.sin(a) * 42 * hs, hs, o.rot ?? a + Math.PI / 2, o.pose || 'open', o.flip || 1, o.t || 0, { col: o.skin === undefined ? SKIN : o.skin, cuff: o.cuff, ring: o.ring ?? false });
}
function cloud(x, y, s) { at(x, y, s, 0, () => { const c = [[-90, 22, 60], [-20, -18, 86], [68, 2, 70], [132, 32, 44]]; for (const [a, b, r] of c) ell(a, b, r, r, CREAM, 8); for (const [a, b, r] of c) ell(a, b, r - 5, r - 5, CREAM, 0); for (const [a, b, r] of c) line(`M${a - r * .6},${b + r * .3} q${r * .6},${r * .45} ${r * 1.2},0`, 4, '#d9b98c'); }); }
function plane(x, y, s, rot, col = RED) {
  at(x, y, s, rot, () => {
    path('M-20,-4 L-60,-78 L-28,-80 L40,-16Z', col, 6); path('M-124,0 Q-104,-36 60,-32 Q134,-18 124,0 Q102,22 -104,18Z', CREAM, 7); path('M-20,2 L-80,96 L-38,98 L52,2Z', col, 7); path('M-114,-10 L-144,-80 L-108,-78 L-72,-24Z', col, 7);
    for (let i = 0; i < 6; i++) ell(-30 + i * 23, -14, 6, 6, JADE, 3); line('M-100,8 H100', 4, col); ell(132, -2, 7, 40 * Math.abs(Math.sin(x * .3 + y)), '#d9c9a6', 3);
  });
}
function zeppelin(x, y, s, t) { at(x, y + Math.sin(t * 2) * 12, s, -.04, () => { ell(0, 0, 190, 70, lg(0, -70, 0, 70, '#f3e4c4', '#c98a22'), 7); for (const k of [.35, .7]) ell(0, 0, 190 * k, 70, null, 3); path('M-185,0 l-70,-55 10,55 -10,55Z', RED, 7); rect(-50, 74, 100, 34, '#5d3a50', 6, 14); for (const i of [-24, 0, 24]) ell(i, 90, 7, 7, GOLD, 3); text('$', 0, 0, 80, RED); }); }
function moneyFlower(x, y, r, col, t, i, stem = 300) {
  if (stem) { line(`M${x},${y} q${40 * (rand(i) - .5)},${stem * .4} 0,${stem}`, 18, '#356047'); for (const s of [-1, 1]) at(x, y + stem * .45, 1, s * (1.0 + .1 * Math.sin(t * 2 + i)), () => { path('M0,0 C-34,-30 -30,-110 0,-140 C30,-110 34,-30 0,0Z', '#6f9c58', 5); line('M0,-6 V-124', 4, '#356047'); }); }
  at(x, y, 1 + .05 * pulse(t), t * .35 * (i % 2 ? 1 : -1), () => {
    for (let k = 0; k < 8; k++) at(0, 0, 1, k * Math.PI / 4 + .39, () => ell(0, -r * .9, r * .34, r * .48, '#f3e4c4', 4));
    for (let k = 0; k < 8; k++) at(0, 0, 1, k * Math.PI / 4, () => { ell(0, -r * .7, r * .36, r * .56, col, 5); line(`M0,${-r * .45} V${-r * 1.02}`, 4, 'rgba(28,18,16,.35)'); });
    ell(0, 0, r * .52, r * .52, GOLD, 5); ell(0, 0, r * .36, r * .36, null, 3); text('$', 0, 3, r * .55);
  });
}
function skyline(base, t, shift, seed, col, col2, hMin, hMax, w = 118) {
  const n = Math.ceil(W / w) + 3, off = ((shift % w) + w) % w, first = Math.floor(shift / w);
  for (let i = -1; i < n; i++) {
    const id = i + first, x = i * w - off, h = hMin + rand(id + seed) * (hMax - hMin), top = base - h, ty = Math.floor(rand(id * 3 + seed) * 3);
    rect(x + 4, top, w - 14, h + 500, rand(id + seed * 2) > .5 ? col : col2, 5);
    if (ty === 0) { path(`M${x + 18},${top} L${x + w / 2 - 3},${top - 70} L${x + w - 24},${top}Z`, col, 5); line(`M${x + w / 2 - 3},${top - 70} v-40`, 5); }
    else if (ty === 1) { rect(x + 22, top - 34, w - 50, 34, col2, 5); rect(x + 40, top - 62, w - 86, 28, col, 5); }
    else path(`M${x + 14},${top} C${x + 14},${top - 62} ${x + w - 20},${top - 62} ${x + w - 20},${top}Z`, col2, 5);
    ctx.fillStyle = GOLD; for (let y = top + 22; y < Math.min(base + 60, H + 60); y += 44) for (let c = 0; c < 3; c++) if (rand(id * 11 + y * .7 + c + seed) > .48) ctx.fillRect(x + 18 + c * 29, y, 14, 24);
    line(`M${x + 4},${top + 10} h${w - 14}`, 4);
  }
}
function burst(cx, cy, rot, col = 'rgba(255,233,174,.26)', n = 24) {
  ctx.fillStyle = col; for (let i = 0; i < n; i++) { const a = rot + i * Math.PI * 2 / n; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, 2600, a, a + Math.PI / n); ctx.fill(); }
}
function skyBg(c0, c1, c2, c3) { ctx.fillStyle = lg(0, 0, 0, H, c0, c1, c2, c3); ctx.fillRect(-600, -600, W + 1200, H + 1200); }
// камера: дивитись у (cx,cy) з масштабом z
function cam(cx, cy, z, rot, fn) { ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(rot || 0); ctx.scale(z, z); ctx.translate(-cx, -cy); fn(); ctx.restore(); }
