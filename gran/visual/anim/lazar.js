// ЛАЗАР. Одна модель голови й тіла для всіх ракурсів: кут задається yaw,
// тому пропорції, зачіска, шрам і одяг однакові в кожній сцені.
// Одиниця довжини = висота голови. yaw = 0: обличчям до камери, <0: дивиться ліворуч.

// переріз голови на висоті y: [y, пів-ширина, глибина спереду, глибина ззаду]
const HEAD = [
  [-0.515, 0.04, 0.05, 0.09], [-0.48, 0.19, 0.19, 0.26], [-0.40, 0.29, 0.285, 0.37], [-0.28, 0.335, 0.335, 0.43],
  [-0.14, 0.34, 0.35, 0.44], [-0.09, 0.337, 0.368, 0.43], [-0.02, 0.33, 0.318, 0.40], [0.07, 0.34, 0.338, 0.35],
  [0.16, 0.315, 0.335, 0.28], [0.25, 0.285, 0.34, 0.20], [0.33, 0.262, 0.332, 0.13], [0.41, 0.215, 0.338, 0.06],
  [0.47, 0.15, 0.335, 0.02], [0.505, 0.075, 0.27, 0.0],
];
function row(y) {
  if (y <= HEAD[0][0]) return HEAD[0];
  for (let i = 1; i < HEAD.length; i++) if (y <= HEAD[i][0]) {
    const a = HEAD[i - 1], b = HEAD[i], k = (y - a[0]) / (b[0] - a[0]);
    return [y, lerp(a[1], b[1], k), lerp(a[2], b[2], k), lerp(a[3], b[3], k)];
  }
  return HEAD[HEAD.length - 1];
}
// точка на поверхні: th = кут від носа (0) у бік лівої щоки героя (+)
function surf(th, y, grow = 0, ext = 0) {
  const [, a, f, b] = row(y), d = Math.cos(th) >= 0 ? f : b;
  return { x: (a + grow) * Math.sin(th), y, z: (d + grow + ext) * Math.cos(th) };
}
const rot = (p, yaw) => ({ x: p.x * Math.cos(yaw) + p.z * Math.sin(yaw), y: p.y, z: -p.x * Math.sin(yaw) + p.z * Math.cos(yaw) });
const pr = (th, y, yaw, grow = 0, ext = 0) => { const p = rot(surf(th, y, grow, ext), yaw); return [p.x, p.y, p.z]; };

const TH = Array.from({ length: 96 }, (_, i) => -Math.PI + i * Math.PI * 2 / 96);
function rowSpan(y, yaw, grow) {
  let lo = 1e9, hi = -1e9;
  // об'єм волосся лише на потилиці, скронях і маківці — не вздовж лиця
  for (const th of TH) { const x = pr(th, y, yaw, grow && (y < -0.3 || Math.abs(th) > 1.5) ? grow : 0)[0]; lo = Math.min(lo, x); hi = Math.max(hi, x); }
  return [lo, hi];
}
function outline(yaw, grow = 0, y0 = -0.515, y1 = 0.505, n = 26) {
  const L = [], R = [];
  for (let i = 0; i <= n; i++) {
    const y = lerp(y0, y1, i / n), [lo, hi] = rowSpan(y, yaw, grow);
    const lift = grow * clamp((-y - 0.25) / 0.25) * 1.2;           // об'єм волосся зверху
    L.push([lo, y - lift]); R.push([hi, y - lift]);
  }
  return [L, R];
}

// нижня межа волосся залежно від кута
function hairline(th) {
  const a = Math.abs(th);
  const pts = [[0, -0.335], [0.45, -0.345], [0.75, -0.30], [1.05, -0.25], [1.22, -0.12], [1.34, 0.07], [1.46, -0.04], [1.62, -0.07], [1.85, 0.1], [2.4, 0.24], [3.15, 0.29]];
  for (let i = 1; i < pts.length; i++) if (a <= pts[i][0]) return lerp(pts[i - 1][1], pts[i][1], (a - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]));
  return 0.29;
}

// Тіньова половина: там, де поверхня відвернута від джерела світла L
function shadeSpans(yaw, L, thr, y0, y1) {
  const a = [], b = [];
  for (let i = 0; i <= 30; i++) {
    const y = lerp(y0, y1, i / 30), [, w, f, bk] = row(y);
    let lo = 1e9, hi = -1e9;
    for (const th of TH) {
      const d = Math.cos(th) >= 0 ? f : bk;
      const n = rot({ x: Math.sin(th) / w, y: 0, z: Math.cos(th) / Math.max(0.05, d) }, yaw), l = Math.hypot(n.x, n.z);
      if (n.z / l < -0.02) continue;
      const lit = (n.x * L[0] + n.z * L[1]) / l;
      if (lit < thr + 0.12 * Math.sin((y + 0.1) * 9)) { const x = pr(th, y, yaw)[0]; lo = Math.min(lo, x); hi = Math.max(hi, x); }
    }
    if (hi > lo) { a.push([lo - 0.012, y]); b.push([hi + 0.012, y]); }
  }
  return a.concat(b.reverse());
}

function eye(g, s, side, o) {
  const th = side * 0.42, yaw = o.yaw, vis = Math.cos(th + yaw);
  if (vis < 0.12) return;
  const c = pr(th, 0.015, yaw, 0, -0.012), w = 0.078 * clamp(vis * 1.15, 0.3, 1) * s, h = 0.036 * s * (1 - o.blink) * (1 - 0.28 * o.frown);
  const x = c[0] * s, y = c[1] * s;
  blob(g, [[x - w * 1.35, y - 0.052 * s], [x, y - 0.068 * s], [x + w * 1.35, y - 0.05 * s], [x + w * 1.05, y - 0.022 * s], [x, y - 0.042 * s], [x - w * 1.05, y - 0.022 * s]], rgba(PAL.skinDeep, 0.42));
  const white = [[x - w, y + 0.004 * s], [x - w * 0.45, y - h], [x + w * 0.45, y - h * 0.92], [x + w, y - 0.002 * s], [x + w * 0.4, y + h * 0.72], [x - w * 0.5, y + h * 0.7]];
  if (o.blink < 0.85) {
    blob(g, white, '#b9c2c6');
    g.save(); trace(g, spline(white, true)); g.clip();
    const ix = x + o.look[0] * w * 0.5 + Math.sin(yaw) * w * 0.35, iy = y + o.look[1] * h * 0.5 - 0.004 * s;
    g.beginPath(); g.arc(ix, iy, 0.036 * s, 0, 7); g.fillStyle = '#35576a'; g.fill(); g.lineWidth = 0.008 * s; g.strokeStyle = PAL.ink; g.stroke();
    g.beginPath(); g.arc(ix, iy, 0.017 * s, 0, 7); g.fillStyle = PAL.ink; g.fill();
    g.fillStyle = 'rgba(190,250,255,.95)'; g.fillRect(ix - 0.024 * s, iy - 0.02 * s, 0.013 * s, 0.01 * s);
    poly(g, [[x - w * 1.2, y - h * 2], [x + w * 1.2, y - h * 2], [x + w * 1.2, y - h * 0.42], [x - w * 1.2, y - h * 0.42]], 'rgba(20,10,14,.45)');
    g.restore();
  }
  ink(g, [[x - w * 1.1, y + 0.006 * s], [x - w * 0.45, y - h - 0.004 * s], [x + w * 0.45, y - h - 0.002 * s], [x + w * 1.18, y - 0.006 * s]], 0.022 * s);
  ink(g, [[x - w * 0.6, y + h * 0.9 + 0.006 * s], [x + w * 0.1, y + h + 0.008 * s], [x + w * 0.75, y + h * 0.6]], 0.008 * s, rgba(PAL.ink, 0.6));
  ink(g, [[x - w * 0.95, y - h - 0.03 * s], [x, y - h - 0.043 * s], [x + w * 0.95, y - h - 0.028 * s]], 0.007 * s, rgba(PAL.ink, 0.5));
}

function brow(g, s, side, o) {
  const yaw = o.yaw, f = o.frown;
  const pts = [[0.13, -0.078 + 0.028 * f], [0.33, -0.108 + 0.006 * f], [0.55, -0.11 - 0.004 * f], [0.78, -0.077]]
    .filter(([th]) => Math.cos(side * th + yaw) > 0.05).map(([th, y]) => { const p = pr(side * th, y, yaw, 0.004); return [p[0] * s, p[1] * s]; });
  if (pts.length < 2) return;
  ink(g, pts, 0.046 * s, PAL.hair, false, 0.7);
  if (side > 0 && pts.length > 2) {                                  // шрам на лівій брові — прикмета героя
    const p = pts[2];
    ink(g, [[p[0] - 0.012 * s, p[1] - 0.05 * s], [p[0] + 0.008 * s, p[1] + 0.042 * s]], 0.014 * s, '#d9ac96');
  }
}

function nose(g, s, o) {
  const yaw = o.yaw, sn = Math.sin(yaw), side = sn < 0 ? -1 : 1;
  const at = (th, y, ext) => { const p = pr(th, y, yaw, 0, ext); return [p[0] * s, p[1] * s]; };
  const bridge = at(0, -0.035, 0.012), mid = at(0, 0.075, 0.058), tip = at(0, 0.155, 0.128), under = at(0, 0.2, 0.035);
  const wingN = at(side * 0.23, 0.175, 0.012), wingF = at(-side * 0.23, 0.175, 0.012);
  const turn = clamp(Math.abs(sn) * 0.95);
  if (turn > 0.75) blob(g, [bridge, mid, tip, under, [under[0] - side * 0.1 * s, under[1] - 0.01 * s], [mid[0] - side * 0.11 * s, mid[1]]], PAL.skin);   // профіль: ніс зливається з обличчям
  else blob(g, [bridge, mid, tip, under, [wingF[0], wingF[1]], [lerp(mid[0], wingF[0], 0.7), mid[1]]], PAL.skin);
  // бічна площина носа в тіні (бік, протилежний світлу)
  blob(g, [bridge, mid, tip, under, wingN, [lerp(bridge[0], wingN[0], 0.6), lerp(bridge[1], wingN[1], 0.5)]], rgba(PAL.skinDeep, o.lightSide === side ? 0.12 : 0.55));
  ink(g, [[lerp(bridge[0], mid[0], 0.2), lerp(bridge[1], mid[1], 0.2)], mid, tip, [lerp(tip[0], under[0], 0.75), lerp(tip[1], under[1], 0.8)]], lerp(0.007, 0.017, clamp(turn * 2.3)) * s, PAL.ink);
  ink(g, [[wingN[0], wingN[1] - 0.025 * s], [wingN[0] + side * 0.008 * s, wingN[1] + 0.012 * s], [under[0], under[1]]], 0.013 * s);
  if (turn <= 0.75) ink(g, [[under[0], under[1]], [wingF[0], wingF[1] + 0.006 * s]], 0.01 * s);
  blob(g, [[tip[0] - 0.05 * s, under[1] + 0.012 * s], [under[0], under[1] + 0.036 * s], [tip[0] + 0.05 * s, under[1] + 0.012 * s], [under[0], under[1] + 0.008 * s]], rgba(PAL.skinDeep, 0.4 * clamp(1 - turn * 1.2)));
  blob(g, [[mid[0] - 0.016 * s, mid[1]], [tip[0], tip[1] - 0.035 * s], [mid[0] + 0.016 * s, mid[1] + 0.01 * s]], 'rgba(230,205,190,.35)');
}

function mouth(g, s, o) {
  const yaw = o.yaw, open = o.open;
  const pts = (arr) => arr.filter(([th]) => Math.cos(th + yaw) > 0.05).map(([th, y, e]) => { const p = pr(th, y, yaw, 0, e || 0); return [p[0] * s, p[1] * s]; });
  const top = pts([[-0.4, 0.29], [-0.18, 0.282, 0.008], [0, 0.288, 0.012], [0.18, 0.282, 0.008], [0.4, 0.29]]);
  const low = pts([[-0.3, 0.3 + open * 0.07], [0, 0.335 + open * 0.09, 0.012], [0.3, 0.3 + open * 0.07]]);
  if (top.length < 3 || low.length < 2) return;
  if (open > 0.05) blob(g, top.concat(low.slice().reverse()), '#2a1216');
  blob(g, [top[0], ...low, top[top.length - 1]].map(p => [p[0], p[1] + open * 0.02 * s]), rgba(PAL.lip, 0.55));
  ink(g, top, 0.017 * s);
  const under = pts([[-0.2, 0.375 + open * 0.08], [0, 0.385 + open * 0.08, 0.008], [0.2, 0.375 + open * 0.08]]);
  if (under.length > 1) ink(g, under, 0.012 * s, rgba(PAL.ink, 0.55));
}

function ear(g, s, side, yaw) {
  const at = (th, y, gr = 0) => { const p = pr(side * th, y, yaw, gr); return [p[0] * s, p[1] * s, p[2]]; };
  if (at(1.62, 0.07)[2] < -0.12) return;
  const o = [at(1.56, -0.03, 0.01), at(1.82, -0.07, 0.055), at(2.02, 0.02, 0.05), at(1.86, 0.15, 0.03), at(1.68, 0.19, 0.005), at(1.52, 0.11)];
  blob(g, o, PAL.skin); ink(g, o.concat([o[0]]), 0.017 * s);
  ink(g, [at(1.66, 0.0, 0.02), at(1.86, 0.0, 0.03), at(1.8, 0.09, 0.02), at(1.64, 0.13)], 0.016 * s, rgba(PAL.skinDeep, 0.9));
}

// голова в локальних координатах: центр (0,0), s = пікселів на "голову"
function lazarHead(g, s, o) {
  const yaw = o.yaw, px = pts => pts.map(p => [p[0] * s, p[1] * s]);
  const [L, R] = outline(yaw), skinShape = px(L.concat(R.slice().reverse()));
  const [hL, hR] = outline(yaw, 0.04, -0.515, 0.33), hairOuter = px(hL.concat(hR.slice().reverse()));

  // волосся: задній об'єм
  poly(g, hairOuter, PAL.hair);
  ear(g, s, -Math.sign(Math.sin(yaw) || 1) * -1, yaw);

  // шкіра нижче лінії волосся
  g.save(); poly(g, skinShape, PAL.skin); trace(g, skinShape); g.closePath(); g.clip();
  const L2 = o.light || [-0.8, 0.6];
  poly(g, px(shadeSpans(yaw, L2, 0.16, -0.45, 0.51)), rgba(PAL.skinShade, 0.92));
  poly(g, px(shadeSpans(yaw, L2, -0.22, -0.45, 0.51)), rgba(PAL.skinDeep, 0.85));
  // западини під вилицями, під нижньою губою та щетина
  for (const side of [-1, 1]) {
    const a = pr(side * 1.12, 0.07, yaw), b = pr(side * 0.82, 0.17, yaw), c = pr(side * 0.56, 0.29, yaw), d = pr(side * 0.88, 0.24, yaw);
    if (a[2] > 0.02 && b[2] > 0.02) blob(g, px([a, b, c, d]), rgba(PAL.skinDeep, 0.24));
  }
  g.fillStyle = 'rgba(28,24,34,.34)';
  for (let i = 0; i < 900; i++) {
    const th = (rand(i) - 0.5) * 2.5, y = 0.2 + rand(i + 7) * 0.3;
    if (y < 0.3 && Math.abs(th) < 0.4 && y > 0.25) continue;
    if (y < 0.25 && Math.abs(th) > 0.2) continue;
    const p = pr(th, y, yaw);
    if (p[2] > 0) g.fillRect(p[0] * s, p[1] * s, Math.max(1, 0.007 * s), Math.max(1, 0.007 * s));
  }
  g.restore();

  // лінії обличчя
  const near = Math.sin(yaw) < 0 ? R : L, far = Math.sin(yaw) < 0 ? L : R;
  ink(g, px(far.slice(9, 26)), 0.024 * s);
  ink(g, px(near.slice(13, 25)), 0.02 * s);
  ink(g, px([far[24], far[26], near[26], near[23]]), 0.022 * s);
  if (Math.cos(yaw) > 0.2) nose(g, s, { ...o, lightSide: L2[0] < 0 ? -1 : 1 });
  eye(g, s, -1, o); eye(g, s, 1, o);
  brow(g, s, -1, o); brow(g, s, 1, o);
  mouth(g, s, o);
  if (o.frown > 0.2) {
    const a = pr(0.04, -0.1, yaw), b = pr(0.06, -0.035, yaw);
    ink(g, px([a, b]), 0.01 * s, rgba(PAL.ink, 0.7 * o.frown));
  }

  // волосся: передня частина з лінією росту та пасмами
  const fr = [];
  for (const th of TH) { const p = pr(th, hairline(th), yaw, 0.012); if (p[2] > -0.015) fr.push(p); }
  fr.sort((a, b) => a[0] - b[0]);
  const topY = fr.length ? Math.max(fr[0][1], fr[fr.length - 1][1]) : 0;
  const [tL, tR] = outline(yaw, 0.04, -0.515, Math.min(0.3, Math.max(-0.05, topY)), 16);
  const crown = tL.slice().reverse().concat(tR);
  const cap = px(crown.concat(fr.slice().reverse()));
  poly(g, cap, PAL.hair);
  g.save(); trace(g, cap); g.closePath(); g.clip();
  // відблиски пасмами, зачесаними вбік
  for (let i = 0; i < 26; i++) {
    const th = -2.6 + rand(i * 3) * 5.2, y = -0.5 + rand(i * 3 + 1) * 0.24;
    const a = pr(th, y, yaw, 0.05), b = pr(th + 0.35, y + 0.01, yaw, 0.06), c = pr(th + 0.7, y + 0.1, yaw, 0.04);
    if (a[2] > 0 && c[2] > -0.05) ink(g, px([a, b, c]), (0.012 + 0.022 * rand(i * 3 + 2)) * s, i % 3 ? PAL.hairMid : PAL.hairHi, false, 0.98);
  }
  g.restore();
  ink(g, px(fr), 0.012 * s, PAL.ink);
  // чуб: кілька пасом, що спадають на лоб
  for (const [t0, len, w, sway] of [[0.55, 0.11, 0.075, -0.13], [0.3, 0.15, 0.085, -0.17], [0.05, 0.1, 0.065, -0.12]]) {
    const a = pr(t0, -0.42, yaw, 0.075), b = pr(t0 - 0.22, -0.37, yaw, 0.085), c = pr(t0 + sway * 2.2, -0.36 + len, yaw, 0.04);
    if (a[2] > 0.05 && c[2] > 0.05) {
      ink(g, px([a, b, c]), w * s, PAL.hair, false, 0.97);
      ink(g, px([[a[0], a[1] + 0.01], [b[0], b[1] + 0.012]]), 0.014 * s, PAL.hairHi, false, 1);
    }
  }
  ink(g, px(crown), 0.022 * s, PAL.ink, false, 0.3);
  ear(g, s, Math.sin(yaw) < 0 ? 1 : -1, yaw);
}

// ---- тіло ----
function torsoShape(s, yaw) {
  // [y, пів-ширина, глибина]
  const R = [[0.66, 0.36, 0.3], [0.8, 0.72, 0.36], [0.96, 0.99, 0.42], [1.25, 0.95, 0.5], [1.65, 0.8, 0.52], [2.15, 0.66, 0.44], [2.6, 0.62, 0.4], [3.25, 0.7, 0.44], [4.2, 0.66, 0.4]];
  const half = r => Math.hypot(r[1] * Math.cos(yaw), r[2] * Math.sin(yaw));
  const L = R.map(r => [-half(r) * s, r[0] * s]), Rr = R.map(r => [half(r) * s, r[0] * s]);
  const front = y => { let d = R[R.length - 1][2]; for (let i = 1; i < R.length; i++) if (y <= R[i][0]) { d = lerp(R[i - 1][2], R[i][2], clamp((y - R[i - 1][0]) / (R[i][0] - R[i - 1][0]))); break; } return Math.sin(yaw) * d * 0.85 * s; };
  return { L, R: Rr, front };
}

// рука: постійні довжини кісток, лікоть за двоточковою кінематикою
function armIK(S, T, l1, l2, bend) {
  const dx = T[0] - S[0], dy = T[1] - S[1], d = clamp(Math.hypot(dx, dy), Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3);
  const a = Math.atan2(dy, dx), b = Math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d));
  const E = [S[0] + l1 * Math.cos(a + b * bend), S[1] + l1 * Math.sin(a + b * bend)];
  const k = Math.atan2(T[1] - E[1], T[0] - E[0]);
  return [E, [E[0] + l2 * Math.cos(k), E[1] + l2 * Math.sin(k)]];
}
function limb(g, a, b, w0, w1, color) {
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), n = [-Math.sin(ang), Math.cos(ang)];
  const pts = [[a[0] + n[0] * w0, a[1] + n[1] * w0], [lerp(a[0], b[0], 0.5) + n[0] * (w0 + w1) * 0.54, lerp(a[1], b[1], 0.5) + n[1] * (w0 + w1) * 0.54], [b[0] + n[0] * w1, b[1] + n[1] * w1],
    [b[0] + Math.cos(ang) * w1 * 0.5, b[1] + Math.sin(ang) * w1 * 0.5], [b[0] - n[0] * w1, b[1] - n[1] * w1], [lerp(a[0], b[0], 0.5) - n[0] * (w0 + w1) * 0.52, lerp(a[1], b[1], 0.5) - n[1] * (w0 + w1) * 0.52],
    [a[0] - n[0] * w0, a[1] - n[1] * w0], [a[0] - Math.cos(ang) * w0 * 0.7, a[1] - Math.sin(ang) * w0 * 0.7]];
  blob(g, pts, color);
  return pts;
}
// кисть у рукавичці без пальців: долоня, 4 пальці по три фаланги, великий палець
function hand(g, at, ang, s, o = {}) {
  const dir = o.flip ? -1 : 1, press = o.press || 0;
  g.save(); g.translate(at[0], at[1]); g.rotate(ang); g.scale(s, s * dir);
  const finger = (x, y, a, lens, w) => {
    let p = [x, y], aa = a;
    const pts = [p];
    for (let i = 0; i < lens.length; i++) { aa += lens[i][1]; p = [p[0] + Math.cos(aa) * lens[i][0], p[1] + Math.sin(aa) * lens[i][0]]; pts.push(p); }
    for (const [col, extra] of [[PAL.ink, 0.028], [PAL.skin, 0]]) {
      g.strokeStyle = col; g.lineCap = g.lineJoin = 'round';
      for (let i = 0; i < pts.length - 1; i++) { g.lineWidth = w * (1 - i * 0.13) + extra; g.beginPath(); g.moveTo(...pts[i]); g.lineTo(...pts[i + 1]); g.stroke(); }
    }
    g.strokeStyle = rgba(PAL.skinDeep, 0.75); g.lineWidth = w * 0.3; g.beginPath(); g.moveTo(pts[1][0], pts[1][1] + w * 0.25); g.lineTo(pts[pts.length - 1][0], pts[pts.length - 1][1] + w * 0.25); g.stroke();
  };
  finger(0.25, -0.085, -0.05, [[0.12, 0.1], [0.09, 0.32 - press * 0.3], [0.075, 0.35 - press * 0.34]], 0.074);
  if (!o.point) { finger(0.27, -0.02, 0.05, [[0.13, 0.15], [0.1, 0.4], [0.08, 0.4]], 0.078); finger(0.26, 0.05, 0.12, [[0.12, 0.25], [0.09, 0.45], [0.07, 0.4]], 0.074); finger(0.23, 0.11, 0.22, [[0.1, 0.35], [0.075, 0.5], [0.06, 0.4]], 0.064); }
  else { finger(0.26, -0.01, 0.5, [[0.09, 0.9], [0.07, 1.2], [0.05, 0.6]], 0.078); finger(0.23, 0.05, 0.6, [[0.08, 1.0], [0.06, 1.2], [0.04, 0.6]], 0.072); finger(0.2, 0.1, 0.7, [[0.07, 1.0], [0.05, 1.2], [0.04, 0.6]], 0.062); }
  const palm = [[-0.03, -0.11], [0.13, -0.135], [0.29, -0.11], [0.31, 0.02], [0.24, 0.135], [0.08, 0.14], [-0.04, 0.1]];
  blob(g, palm, PAL.shirt);
  ink(g, palm.concat([palm[0]]), 0.022);
  ink(g, [[0.27, -0.09], [0.24, 0.02], [0.2, 0.11]], 0.018, '#2b313d');
  finger(0.07, 0.1, o.point ? 0.3 : 0.55, [[0.11, -0.2], [0.09, -0.35]], 0.086);
  g.restore();
}

function sleeve(g, s, S, T, bend, o) {
  const [E, Wr] = armIK(S, T, 1.28 * s, 1.12 * s, bend);
  const up = limb(g, S, E, 0.27 * s, 0.19 * s, PAL.jacket);
  ink(g, up.slice(0, 3), 0.028 * s); ink(g, up.slice(4, 7), 0.028 * s);
  const fo = limb(g, E, Wr, 0.2 * s, 0.125 * s, PAL.jacket);
  ink(g, fo.slice(0, 3), 0.028 * s); ink(g, fo.slice(4, 7), 0.028 * s);
  // складки біля ліктя та манжета
  const a = Math.atan2(Wr[1] - E[1], Wr[0] - E[0]), n = [-Math.sin(a), Math.cos(a)], u = [Math.cos(a), Math.sin(a)];
  for (const [d, k] of [[0.08, 1], [0.2, 0.7], [0.33, 0.45]])
    ink(g, [[E[0] + u[0] * d * s + n[0] * 0.17 * k * s, E[1] + u[1] * d * s + n[1] * 0.17 * k * s], [E[0] + u[0] * (d + 0.07) * s, E[1] + u[1] * (d + 0.07) * s], [E[0] + u[0] * (d + 0.04) * s - n[0] * 0.13 * k * s, E[1] + u[1] * (d + 0.04) * s - n[1] * 0.13 * k * s]], 0.022 * s, rgba(PAL.ink, 0.85));
  const c0 = [Wr[0] - u[0] * 0.2 * s, Wr[1] - u[1] * 0.2 * s], cf = limb(g, c0, Wr, 0.15 * s, 0.14 * s, PAL.jacketShade);
  ink(g, cf.concat([cf[0]]), 0.02 * s);
  hand(g, Wr, a + (o.handTilt || 0), s, o);
  return Wr;
}

/*
 o: yaw (голова), body (тулуб), tilt, frown, blink, look [x,y], open, breath,
    hands: {near:[x,y], far:[x,y]} у головах від центра голови; press 0..1
*/
function lazar(g, x, y, s, o) {
  o = { yaw: -0.6, body: -0.45, tilt: 0, frown: 0.3, blink: 0, look: [0, 0], open: 0, breath: 0, press: 0, ...o };
  const br = o.breath * 0.018;
  g.save(); g.translate(x, y);
  const yaw = o.body, T = torsoShape(s, yaw), side = Math.sin(yaw) < 0 ? 1 : -1;  // side: ближчий до камери бік
  const shoulder = k => [k * 0.82 * Math.cos(yaw) * s, (1.13 - br * 1.5) * s];
  // пульт перекриває тіло нижче o.clipY (руки, що лежать на пульті, лишаються зверху)
  const cut = () => { if (o.clipY !== undefined) { g.beginPath(); g.rect(-4000, -4000, 8000, 4000 + o.clipY - y); g.clip(); } };
  // дальня рука (за тулубом)
  g.save(); if (o.clipArms) cut();
  if (o.hands && o.hands.far) sleeve(g, s, shoulder(-side), [o.hands.far[0] * s, o.hands.far[1] * s], side * -1, { point: o.pointFar, press: o.press, flip: true });
  g.restore();
  g.save(); cut(); g.translate(0, -br * s);
  // шия
  const nk = [[-0.175 * s, 0.22 * s], [0.175 * s, 0.22 * s], [0.23 * s + T.front(0.8) * 0.2, 0.9 * s], [-0.23 * s + T.front(0.8) * 0.2, 0.9 * s]];
  blob(g, nk, PAL.skinShade); ink(g, [nk[0], nk[3]], 0.02 * s); ink(g, [nk[1], nk[2]], 0.02 * s);
  blob(g, [[-0.22 * s, 0.34 * s], [0.02 * s, 0.56 * s], [0.22 * s, 0.34 * s], [0.2 * s, 0.6 * s], [-0.2 * s, 0.6 * s]], rgba(PAL.skinDeep, 0.85));
  // тулуб
  const body = spline(T.L).concat(spline(T.R).reverse());
  poly(g, body, PAL.jacket);
  g.save(); trace(g, body); g.closePath(); g.clip();
  const fx = T.front;
  const back = Math.cos(yaw) < -0.2;
  let st;
  if (back) {
    blob(g, [[side * 0.2 * s, 0.9 * s], [side * 1.3 * s, 0.6 * s], [side * 1.3 * s, 4.3 * s], [side * 0.3 * s, 4.3 * s], [side * 0.42 * s, 2.2 * s]], PAL.jacketShade);
    ink(g, [[-0.75 * s, 1.35 * s], [0, 1.5 * s], [0.75 * s, 1.33 * s]], 0.028 * s);
    ink(g, [[0, 1.5 * s], [0.02 * s, 2.3 * s], [0, 3.1 * s]], 0.018 * s, rgba(PAL.ink, 0.7));
    for (const k of [-1, 1]) {
      ink(g, [[k * 0.62 * s, 1.55 * s], [k * 0.4 * s, 2.1 * s], [k * 0.45 * s, 2.7 * s]], 0.022 * s, rgba(PAL.ink, 0.75));
      ink(g, [[k * 0.1 * s, 2.5 * s], [k * 0.33 * s, 2.44 * s], [k * 0.55 * s, 2.55 * s]], 0.018 * s, rgba(PAL.ink, 0.6));
    }
    st = [[0.66 * s, 0.9 * s], [0.05 * s, 1.85 * s], [-0.62 * s, 2.72 * s]];
    ink(g, st, 0.2 * s, PAL.ink, false, 0); ink(g, st, 0.165 * s, PAL.strap, false, 0);
    ink(g, [[-1.2 * s, 2.82 * s], [0, 2.9 * s], [1.2 * s, 2.8 * s]], 0.22 * s, PAL.strap, false, 0);
  } else {
  // светр у вирізі
  blob(g, [[fx(0.7) - 0.26 * s, 0.68 * s], [fx(1.0) + 0.02 * s, 1.34 * s], [fx(0.7) + 0.26 * s, 0.68 * s], [fx(0.7), 0.6 * s]], PAL.shirt);
  // тіньова половина куртки
  const sh = [[side * 1.3 * s, 0.6 * s], [side * 0.32 * s, 0.95 * s], [side * 0.46 * s, 1.7 * s], [side * 0.3 * s, 2.5 * s], [side * 0.42 * s, 4.3 * s], [side * 1.3 * s, 4.3 * s]];
  blob(g, sh, PAL.jacketShade);
  // блискавка, кишені, шви
  ink(g, [[fx(1.34), 1.34 * s], [fx(2.0), 2.0 * s], [fx(2.7), 2.7 * s], [fx(3.3), 3.3 * s]], 0.035 * s, PAL.ink, false, 0.2);
  ink(g, [[fx(1.34) + 0.035 * s, 1.36 * s], [fx(2.0) + 0.035 * s, 2.0 * s], [fx(2.8) + 0.035 * s, 2.8 * s]], 0.012 * s, PAL.jacketHi);
  for (const k of [-1, 1]) {
    const cx = fx(1.7) + k * 0.43 * s * Math.cos(yaw), w = 0.26 * s * (0.55 + 0.45 * Math.cos(yaw + k * 0.4));
    const flap = [[cx - w, 1.52 * s], [cx + w, 1.5 * s], [cx + w * 0.95, 1.69 * s], [cx, 1.76 * s], [cx - w * 0.95, 1.7 * s]];
    poly(g, flap, mix(PAL.jacket, PAL.jacketHi, 0.3)); ink(g, flap.concat([flap[0]]), 0.022 * s);
    ink(g, [[cx - w * 0.95, 1.72 * s], [cx - w * 0.9, 2.14 * s], [cx + w * 0.9, 2.12 * s], [cx + w * 0.95, 1.72 * s]], 0.017 * s, rgba(PAL.ink, 0.85));
    g.fillStyle = '#6d7684'; g.beginPath(); g.arc(cx, 1.68 * s, 0.022 * s, 0, 7); g.fill();
    ink(g, [[k * 0.34 * s + fx(0.9) * 0.5, 0.82 * s], [k * 0.7 * s * Math.cos(yaw) + fx(1.2), 1.2 * s], [k * 0.66 * s * Math.cos(yaw) + fx(1.4) * 0.6, 1.5 * s]], 0.02 * s, rgba(PAL.ink, 0.75));
  }
  for (const [y0, dx] of [[2.28, -0.3], [2.46, 0.22], [2.66, -0.12]])
    ink(g, [[dx * s - 0.3 * s, y0 * s], [dx * s, (y0 + 0.07) * s], [dx * s + 0.34 * s, (y0 - 0.02) * s]], 0.02 * s, rgba(PAL.ink, 0.7));
  // ремінь рації навскоси та поясний ремінь
  st = [[side * -0.62 * s * Math.cos(yaw), 0.86 * s], [fx(1.5) + side * 0.05 * s, 1.72 * s], [side * 0.62 * s * Math.cos(yaw) + fx(2.4) * 0.5, 2.62 * s]];
  ink(g, st, 0.2 * s, PAL.ink, false, 0); ink(g, st, 0.165 * s, PAL.strap, false, 0); ink(g, st.map(p => [p[0] - 0.045 * s, p[1]]), 0.014 * s, PAL.strapHi, false, 0);
  const belt = [[-1.2 * s, 2.82 * s], [fx(2.9), 2.9 * s], [1.2 * s, 2.8 * s]];
  ink(g, belt, 0.24 * s, PAL.ink, false, 0); ink(g, belt, 0.19 * s, PAL.strap, false, 0);
  g.fillStyle = '#59616d'; g.fillRect(fx(2.9) - 0.1 * s, 2.81 * s, 0.2 * s, 0.17 * s); g.fillStyle = PAL.strap; g.fillRect(fx(2.9) - 0.055 * s, 2.845 * s, 0.11 * s, 0.1 * s);
  }
  g.restore();
  ink(g, T.L, 0.034 * s, PAL.ink, false, 0.35); ink(g, T.R, 0.034 * s, PAL.ink, false, 0.35);
  if (!back) {
  // рація на ремені з червоним індикатором
  const rx = st[0][0] * 0.45 + st[1][0] * 0.55, ry = 1.34 * s;
  g.save(); g.translate(rx, ry); g.rotate(side * 0.55);
  g.fillStyle = PAL.ink; g.beginPath(); g.roundRect(-0.13 * s, -0.19 * s, 0.26 * s, 0.38 * s, 0.035 * s); g.fill();
  g.fillStyle = '#20252e'; g.beginPath(); g.roundRect(-0.105 * s, -0.165 * s, 0.21 * s, 0.33 * s, 0.025 * s); g.fill();
  g.fillStyle = PAL.ink; for (let i = 0; i < 4; i++) g.fillRect(-0.07 * s, -0.02 * s + i * 0.04 * s, 0.14 * s, 0.016 * s);
  g.fillRect(0.04 * s, -0.3 * s, 0.035 * s, 0.14 * s);
  glow(g, -0.05 * s, -0.1 * s, 0.16 * s, PAL.red, 0.9); g.fillStyle = '#ff8a7a'; g.beginPath(); g.arc(-0.05 * s, -0.1 * s, 0.022 * s, 0, 7); g.fill();
  g.restore();
  // комір-стійка
  for (const k of [-1, 1]) {
    const c = fx(0.7) * 0.6, col = [[c + k * 0.19 * s, 0.4 * s], [c + k * 0.4 * s, 0.62 * s], [c + k * 0.52 * s, 0.86 * s], [fx(1.0) + k * 0.2 * s, 1.14 * s], [fx(0.9) + k * 0.15 * s, 0.82 * s], [c + k * 0.17 * s, 0.6 * s]];
    blob(g, col, k === side ? PAL.jacketShade : mix(PAL.jacket, PAL.jacketHi, 0.25)); ink(g, col.concat([col[0]]), 0.028 * s);
  }
  }
  g.restore();
  // голова
  g.save(); g.translate(Math.sin(o.yaw) * 0.06 * s, -br * s); g.translate(0, 0.45 * s); g.rotate(o.tilt); g.translate(0, -0.45 * s);
  lazarHead(g, s, o);
  g.restore();
  if (back) {
    const col = [[-0.3 * s, 0.56 * s], [0, 0.66 * s], [0.3 * s, 0.56 * s], [0.52 * s, 0.86 * s], [0.2 * s, 1.0 * s], [-0.2 * s, 1.0 * s], [-0.52 * s, 0.86 * s]];
    blob(g, col, mix(PAL.jacket, PAL.jacketHi, 0.25)); ink(g, col.concat([col[0]]), 0.028 * s);
  }
  // ближня рука
  if (o.clipArms) cut();
  if (o.hands && o.hands.near) sleeve(g, s, shoulder(side), [o.hands.near[0] * s, o.hands.near[1] * s], side * -1, { flip: side > 0 });
  g.restore();
}

// Світло на персонажі окремим шаром: монітори (бірюза спереду) + аварійне (червоний контур ззаду).
function litCharacter(target, draw, L) {
  const [c, g] = layer(); draw(g);
  const rim = (dx, dy, color, blur) => {
    const [r, rg] = layer();
    rg.drawImage(c, 0, 0); rg.globalCompositeOperation = 'source-in'; rg.fillStyle = color; rg.fillRect(0, 0, W, H);
    rg.globalCompositeOperation = 'destination-out'; rg.filter = `blur(${blur}px)`; rg.drawImage(c, dx, dy);
    return r;
  };
  const shade = (fill, comp, a) => {
    const [t, tg] = layer(); tg.fillStyle = fill(tg); tg.fillRect(0, 0, W, H); tg.globalCompositeOperation = 'destination-in'; tg.drawImage(c, 0, 0);
    g.save(); g.globalCompositeOperation = comp; g.globalAlpha = a; g.drawImage(t, 0, 0); g.restore();
  };
  shade(tg => lin(tg, 0, L.top, 0, L.bottom, [[0, '#ffffff'], [0.55, '#98a0b4'], [1, '#2c3040']]), 'multiply', 1);
  shade(tg => lin(tg, L.left, 0, L.right, 0, [[0, rgba(PAL.cyan, 0.5)], [0.5, rgba(PAL.cyan, 0.04)], [0.75, rgba(PAL.red, 0)], [1, rgba(PAL.red, 0.35)]]), 'screen', L.key);
  const red = rim(-L.rim, L.rim * 0.25, PAL.red, 1.5), cyan = rim(L.rim * 0.55, L.rim * 0.3, PAL.cyan, 1.5);
  g.save(); g.globalCompositeOperation = 'source-atop'; g.globalAlpha = L.red; g.drawImage(red, 0, 0); g.globalAlpha = L.key * 0.5; g.drawImage(cyan, 0, 0); g.restore();
  // м'яка тінь під фігурою на оточення
  target.save(); target.filter = 'blur(34px) brightness(0)'; target.globalAlpha = 0.55; target.drawImage(c, 34, 16); target.restore();
  target.drawImage(c, 0, 0);
  target.save(); target.globalCompositeOperation = 'screen'; target.filter = 'blur(16px)'; target.globalAlpha = L.red * 0.7; target.drawImage(red, 0, 0); target.restore();
}
