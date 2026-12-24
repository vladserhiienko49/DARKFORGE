// БУНКЕР: кімната спостереження на рівні −3. Усе будується в метрах (X вправо, Y вниз, Z углиб),
// тому перспектива і паралакс камери чесні. Шари: коридор → задня стіна → стіни/стеля → монітори →
// персонаж → пульт → передній план → пил, світло, зерно.

const FLOOR = 1.55, CEIL = -2.15, WL = -2.3, WR = 2.35, BACK = 7.5;
const DOOR = { x0: 0.72, x1: 1.95, y0: -0.95 };

const quadZ = (g, x0, x1, y0, y1, z, c, ln) => face(g, [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], c, ln);
const quadX = (g, x, y0, y1, z0, z1, c, ln) => face(g, [[x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0]], c, ln);
const quadY = (g, y, x0, x1, z0, z1, c, ln) => face(g, [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], c, ln);
const rivet = (g, X, Y, Z) => { const p = P(X, Y, Z), r = 0.018 * scaleAt(Z); g.fillStyle = fogged(PAL.ink, Z); g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill(); g.fillStyle = fogged(PAL.steel3, Z); g.beginPath(); g.arc(p[0] - r * 0.25, p[1] - r * 0.3, r * 0.5, 0, 7); g.fill(); };

function stencil(g, str, X, Y, Z, size, color, alpha = 1, align = 'center') {
  const p = P(X, Y, Z);
  g.save(); g.globalAlpha = alpha * (1 - fogK(Z) * 0.6); g.font = `${size * scaleAt(Z)}px Russo`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = color; g.fillText(str, p[0], p[1]); g.restore();
}

// аварійний маяк: обертовий промінь дає нерівний пульс
const beacon = (t, ph = 0) => Math.pow(0.5 + 0.5 * Math.sin(t * 4.2 + ph), 2.2) * 0.75 + 0.25;
function lamp(g, X, Y, Z, t, k = 1, ph = 0) {
  const p = P(X, Y, Z), s = scaleAt(Z), a = beacon(t, ph) * k;
  quadZ(g, X - 0.13, X + 0.13, Y - 0.02, Y + 0.05, Z, PAL.steel2, 1);
  g.fillStyle = mix(PAL.redDeep, '#ff6a55', a); g.beginPath(); g.ellipse(p[0], p[1] + 0.09 * s, 0.085 * s, 0.07 * s, 0, 0, 7); g.fill();
  g.strokeStyle = PAL.ink; g.lineWidth = Math.max(1, 0.012 * s); g.stroke();
  for (const d of [-0.035, 0.035]) { g.beginPath(); g.moveTo(p[0] + d * s, p[1] + 0.03 * s); g.lineTo(p[0] + d * s, p[1] + 0.16 * s); g.stroke(); }
  glow(g, p[0], p[1] + 0.09 * s, 1.5 * s, PAL.red, 0.55 * a);
  glow(g, p[0], p[1] + 0.09 * s, 0.35 * s, '#ff9a80', 0.75 * a);
}

function corridor(g, t, fig) {
  quadZ(g, DOOR.x0 - 0.3, DOOR.x1 + 0.3, DOOR.y0 - 0.3, FLOOR, 19, '#05080d', 0);
  for (let i = 7; i >= 0; i--) {
    const z = BACK + 0.4 + i * 1.45, c = i % 2 ? PAL.steel1 : PAL.steel2;
    quadY(g, FLOOR, DOOR.x0 - 0.2, DOOR.x1 + 0.2, z, z + 1.45, i % 2 ? '#131a23' : '#18212c', 0.6);
    quadX(g, DOOR.x0 - 0.2, DOOR.y0 - 0.2, FLOOR, z, z + 1.45, PAL.steel1, 0.6);
    quadX(g, DOOR.x1 + 0.2, DOOR.y0 - 0.2, FLOOR, z, z + 1.45, PAL.steel0, 0.6);
    quadY(g, DOOR.y0 - 0.2, DOOR.x0 - 0.2, DOOR.x1 + 0.2, z, z + 1.45, '#0f141c', 0.6);
    // ребро-арка
    quadZ(g, DOOR.x0 - 0.2, DOOR.x0 - 0.02, DOOR.y0, FLOOR, z, c, 0.8);
    quadZ(g, DOOR.x1 + 0.02, DOOR.x1 + 0.2, DOOR.y0, FLOOR, z, c, 0.8);
    quadZ(g, DOOR.x0 - 0.2, DOOR.x1 + 0.2, DOOR.y0 - 0.2, DOOR.y0 + 0.02, z, c, 0.8);
    if (i === 2 || i === 5) lamp(g, (DOOR.x0 + DOOR.x1) / 2, DOOR.y0 + 0.02, z - 0.05, t, i === 2 ? 1 : 0.8, i);
  }
  // постать у глибині коридору (0..1: виходить з-за ребра)
  if (fig > 0) {
    const p = P(lerp(1.85, 1.38, ease(fig)), 0.35, 10.9), s = scaleAt(10.9);
    const half = [[0, -0.93], [0.085, -0.9], [0.1, -0.78], [0.075, -0.68], [0.09, -0.62], [0.27, -0.55], [0.34, -0.38], [0.37, 0.05], [0.4, 0.34], [0.33, 0.4], [0.28, 0.08], [0.2, -0.2], [0.18, 0.18], [0.22, 0.45], [0.2, 0.82], [0.19, 1.2], [0.05, 1.2], [0.045, 0.82], [0, 0.5]];
    const body = half.concat(half.slice(1, -1).reverse().map(([x, y]) => [-x, y]));
    poly(g, body.map(([x, y]) => [p[0] + x * s, p[1] + y * s]), '#010204');
    glow(g, p[0], p[1] - 0.8 * s, 0.2 * s, PAL.red, 0.8 * ease(fig));
  }
  // калюжі з червоним відблиском
  const p = P(1.3, FLOOR, 10.5); glow(g, p[0], p[1], 120, PAL.red, 0.35 * beacon(t, 2), 'screen', 0.25);
}

function fan(g, t) {
  const X = -0.45, Y = -1.42, Z = BACK - 0.01, p = P(X, Y, Z), s = scaleAt(Z), R = 0.56 * s;
  const disc = (r, c) => { g.fillStyle = c; g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill(); g.strokeStyle = PAL.ink; g.lineWidth = 4; g.stroke(); };
  disc(R * 1.18, fogged(PAL.steel2, Z)); disc(R, '#3d6673');
  glow(g, p[0], p[1], R, '#bfeaf0', 0.55);
  g.save(); g.translate(p[0], p[1]); g.rotate(t * 1.9);
  for (let i = 0; i < 5; i++) { g.rotate(Math.PI * 2 / 5); blob(g, [[0, 0], [R * 0.95, -R * 0.08], [R * 0.85, R * 0.42], [R * 0.3, R * 0.25]], '#0b1017'); }
  g.restore();
  disc(R * 0.17, fogged(PAL.steel3, Z));
  g.strokeStyle = fogged(PAL.steel1, Z); g.lineWidth = 0.035 * s;
  for (const r of [0.45, 0.72, 0.98]) { g.beginPath(); g.arc(p[0], p[1], R * r, 0, 7); g.stroke(); }
  for (let i = 0; i < 14; i++) { const a = Math.PI * 2 * (i + 0.5) / 14; g.fillStyle = PAL.ink; g.beginPath(); g.arc(p[0] + Math.cos(a) * R * 1.09, p[1] + Math.sin(a) * R * 1.09, 4, 0, 7); g.fill(); }
}

function backWall(g, t, open) {
  // панелі навколо прорізу
  const xs = [WL, -1.55, -0.8, -0.05, DOOR.x0, DOOR.x1, WR], ys = [CEIL, DOOR.y0, -0.05, 0.8, FLOOR];
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length - 1; j++) {
    if (xs[i] === DOOR.x0 && ys[j] >= DOOR.y0) continue;
    quadZ(g, xs[i], xs[i + 1], ys[j], ys[j + 1], BACK, rand(i * 9 + j) > 0.5 ? PAL.steel1 : '#1e2833', 1);
    for (const [ax, ay] of [[0.07, 0.07], [-0.07, 0.07], [0.07, -0.07], [-0.07, -0.07]]) rivet(g, (ax > 0 ? xs[i] : xs[i + 1]) + ax, (ay > 0 ? ys[j] : ys[j + 1]) + ay, BACK - 0.01);
  }
  // рама гермодверей
  const fr = 0.22;
  quadZ(g, DOOR.x0 - fr, DOOR.x0, DOOR.y0 - fr, FLOOR, BACK - 0.05, PAL.steel3, 1.2);
  quadZ(g, DOOR.x1, DOOR.x1 + fr, DOOR.y0 - fr, FLOOR, BACK - 0.05, PAL.steel2, 1.2);
  quadZ(g, DOOR.x0 - fr, DOOR.x1 + fr, DOOR.y0 - fr, DOOR.y0, BACK - 0.05, PAL.steel3, 1.2);
  for (let i = 0; i < 9; i++) face(g, [[DOOR.x0 + i * 0.16 - 0.18, DOOR.y0 - fr, BACK - 0.07], [DOOR.x0 + i * 0.16 - 0.1, DOOR.y0 - fr, BACK - 0.07], [DOOR.x0 + i * 0.16 - 0.04, DOOR.y0, BACK - 0.07], [DOOR.x0 + i * 0.16 - 0.12, DOOR.y0, BACK - 0.07]], '#a9822f', 0);
  // стулка відчиняється в наш бік (петлі праворуч)
  const a = 0.03 + open * 1.42, w = DOOR.x1 - DOOR.x0, hx = DOOR.x1, hz = BACK - 0.1;
  const ex = hx - Math.cos(a) * w, ez = hz - Math.sin(a) * w * 0.85;
  face(g, [[hx, DOOR.y0, hz], [ex, DOOR.y0, ez], [ex, FLOOR, ez], [hx, FLOOR, hz]], '#232e3a', 1.5);
  for (const v of [0.12, 0.5, 0.88]) {
    const A = [hx, lerp(DOOR.y0, FLOOR, v), hz - 0.01], B = [ex, A[1], ez - 0.01];
    beam(g, A, B, 0.035, PAL.steel3, (hz + ez) / 2);
  }
  const hc = P((hx + ex) / 2, 0.2, (hz + ez) / 2 - 0.02), r = 0.3 * scaleAt((hz + ez) / 2);
  g.strokeStyle = fogged('#8a3a32', 6); g.lineWidth = r * 0.22; g.beginPath(); g.ellipse(hc[0], hc[1], r * Math.max(0.25, Math.cos(a)), r, 0, 0, 7); g.stroke();
  for (let i = 0; i < 6; i++) { const an = i * Math.PI / 3 + 0.3; g.lineWidth = r * 0.14; g.beginPath(); g.moveTo(hc[0], hc[1]); g.lineTo(hc[0] + Math.cos(an) * r * Math.max(0.25, Math.cos(a)), hc[1] + Math.sin(an) * r); g.stroke(); }
  stencil(g, 'СЕКТОР Б', 0.98, -1.38, BACK - 0.1, 0.16, '#c9a04a', 0.85);
  lamp(g, DOOR.x1 - 0.1, DOOR.y0 - 0.85, BACK - 0.15, t, 0.9, 1.3);
}

function shell(g, t) {
  // бокові стіни, стеля й підлога секціями
  for (let z = BACK - 1.1; z >= 1.8; z -= 1.1) {
    const k = Math.round(z * 10);
    quadY(g, FLOOR, WL, WR, z, z + 1.1, k % 2 ? '#1b232e' : '#171f29', 1);
    quadY(g, CEIL, WL, WR, z, z + 1.1, '#131a23', 1);
    // решітка кабельного каналу в підлозі
    quadY(g, FLOOR - 0.005, -0.5, 0.55, z + 0.08, z + 1.02, '#0b1017', 1);
    for (let v = 0; v < 6; v++) beam(g, [-0.47, FLOOR - 0.015, z + 0.16 + v * 0.16], [0.52, FLOOR - 0.015, z + 0.16 + v * 0.16], 0.018, PAL.steel2, z + 0.5);
    for (const x of [-1.5, 1.5]) beam(g, [x, FLOOR - 0.01, z], [x, FLOOR - 0.01, z + 1.1], 0.03, '#7a5f22', z + 0.5);
    for (const x of [WL, WR]) {
      quadX(g, x, CEIL, FLOOR, z, z + 1.1, PAL.steel1, 1);
      quadX(g, x * 0.995, -1.0, 0.55, z + 0.14, z + 0.96, PAL.steel2, 0.8);
      quadX(g, x * 0.99, 0.7, 1.35, z + 0.14, z + 0.96, '#141b25', 0.8);
      for (let v = 0; v < 5; v++) beam(g, [x * 0.985, 0.8 + v * 0.11, z + 0.2], [x * 0.985, 0.8 + v * 0.11, z + 0.9], 0.012, PAL.ink, z + 0.5);
    }
  }
}
function beamsAndPipes(g) {
  for (let z = BACK - 0.6; z >= 2.6; z -= 1.5) {
    quadZ(g, WL, WR, CEIL, CEIL + 0.22, z, PAL.steel2, 1.2);
    for (let x = WL + 0.2; x < WR; x += 0.42) rivet(g, x, CEIL + 0.11, z - 0.01);
    for (const x of [WL, WR - 0.16]) quadZ(g, x, x + 0.16, CEIL, FLOOR, z, PAL.steel2, 1.2);
  }
  for (const [x, y, r, c] of [[-1.5, -1.9, 0.09, '#2e3a47'], [-1.2, -1.94, 0.05, PAL.rust], [1.62, -1.86, 0.11, '#34404d'], [0.55, -1.96, 0.04, '#5a2a24']]) {
    for (let z = BACK - 0.9; z >= 2.2; z -= 0.9) {
      beam(g, [x, y, z + 0.9], [x, y, z], r, c, z);
      beam(g, [x, y, z + 0.06], [x, y, z], r * 1.25, PAL.steel3, z);
    }
  }
  // провисаючі кабелі
  for (const [a, b, s] of [[[-2.3, -1.7, 6], [0.2, -2.1, 5], 0.5], [[0.3, -2.1, 6.6], [2.3, -1.5, 4.6], 0.45]]) {
    const pts = []; for (let i = 0; i <= 10; i++) { const k = i / 10; pts.push(P(lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(Math.PI * k) * s, lerp(a[2], b[2], k))); }
    ink(g, pts, 0.035 * scaleAt(5.5), '#06080c', false, 0.1);
  }
}

// стійка з апаратурою праворуч
function rack(g, t) {
  const x0 = 0.92, x1 = 1.46, z = 3.4;
  quadX(g, x0, -0.85, FLOOR, z, z + 0.6, '#141b24', 1.2);
  quadZ(g, x0, x1, -0.85, FLOOR, z, PAL.steel1, 1.4);
  for (let j = 0; j < 8; j++) {
    const y = -0.78 + j * 0.21;
    quadZ(g, x0 + 0.04, x1 - 0.04, y, y + 0.17, z - 0.01, j % 3 ? '#222c38' : '#1b242f', 0.8);
    for (let i = 0; i < 6; i++) {
      const on = rand(i * 13 + j * 7 + Math.floor(t * (1.5 + rand(i + j)) * 2)) > 0.45;
      const p = P(x0 + 0.09 + i * 0.045, y + 0.05, z - 0.02), c = j === 2 ? PAL.red : i % 4 === 3 ? PAL.amber : '#57d7a8';
      if (on) glow(g, p[0], p[1], 14, c, 0.9);
      g.fillStyle = on ? c : '#0c1118'; g.fillRect(p[0] - 3, p[1] - 3, 6, 5);
    }
    for (let i = 0; i < 7; i++) beam(g, [x0 + 0.34 + i * 0.026, y + 0.04, z - 0.02], [x0 + 0.34 + i * 0.026, y + 0.13, z - 0.02], 0.004, PAL.ink, z);
  }
}

// ---- відеосигнали камер ----
const FEEDS = Array.from({ length: 6 }, () => layer(480, 300));
function feedBase(g, t, i, label) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  g.fillStyle = '#0c2229'; g.fillRect(0, 0, 480, 300);
}
function feedHUD(g, t, i, label) {
  for (let y = 0; y < 300; y += 4) { g.fillStyle = 'rgba(0,10,14,.28)'; g.fillRect(0, y, 480, 1.6); }
  const bar = (t * 70 + i * 97) % 360 - 40; g.fillStyle = 'rgba(160,240,245,.07)'; g.fillRect(0, bar, 480, 34);
  for (let k = 0; k < 140; k++) { g.fillStyle = `rgba(190,245,250,${rand(k + i * 31 + Math.floor(t * 30)) * 0.16})`; g.fillRect(rand(k * 3 + Math.floor(t * 30) + i) * 480, rand(k * 5 + Math.floor(t * 30)) * 300, 3, 2); }
  g.font = '22px Russo'; g.textBaseline = 'top'; g.textAlign = 'left'; g.fillStyle = '#c9f6f8'; g.fillText(label, 14, 12);
  g.textAlign = 'right'; const sec = 40 + Math.floor(t); g.fillText(`03:17:${String(sec % 60).padStart(2, '0')}`, 466, 266);
  if (Math.floor(t * 2) % 2) { g.fillStyle = PAL.red; g.beginPath(); g.arc(452, 24, 8, 0, 7); g.fill(); }
}
const Q = (g, pts, c) => { poly(g, pts, c); trace(g, pts); g.closePath(); g.strokeStyle = '#04141a'; g.lineWidth = 3; g.stroke(); };
function drawCorridorFeed(g, t, vx, vy) {
  for (let i = 0; i < 7; i++) {
    const k0 = Math.pow(0.72, i), w = 300 * k0, h = 210 * k0, c = mix('#2f6470', '#0a1c22', i / 7);
    Q(g, [[vx - w, vy - h], [vx + w, vy - h], [vx + w, vy + h], [vx - w, vy + h]], c);
    const k1 = k0 * 0.72; Q(g, [[vx - w, vy + h], [vx - 300 * k1, vy + 210 * k1], [vx + 300 * k1, vy + 210 * k1], [vx + w, vy + h]], mix('#1d4750', '#08171c', i / 7));
    g.fillStyle = 'rgba(200,250,252,.7)'; if (i % 2 === 0) g.fillRect(vx - 34 * k0, vy - h + 6 * k0, 68 * k0, 10 * k0);
  }
}
function doorFeed(g, t, open, sil) {
  drawCorridorFeed(g, t, 300, 150);
  // дверний проріз у торці
  Q(g, [[196, 58], [356, 58], [356, 270], [196, 270]], '#3a7682');
  Q(g, [[208, 70], [344, 70], [344, 270], [208, 270]], '#02080a');
  if (sil > 0) {
    g.save(); g.globalAlpha = sil; glow(g, 270, 150, 90, PAL.red, 0.55);
    blob(g, [[262, 108], [282, 112], [285, 134], [300, 150], [303, 215], [288, 270], [256, 270], [246, 205], [250, 152], [263, 136]], '#000203');
    g.fillStyle = '#e9ffff'; g.fillRect(266, 120, 4, 3); g.fillRect(277, 120, 4, 3); g.restore();
  }
  const w = 136 * (1 - open * 0.72), skew = open * 30;
  Q(g, [[208, 70], [208 + w, 70 + skew], [208 + w, 270 + skew * 0.6], [208, 270]], mix('#4c8a94', '#2b5a64', open));
  for (const v of [0.18, 0.5, 0.82]) { g.strokeStyle = '#0b2228'; g.lineWidth = 6; g.beginPath(); g.moveTo(212, 70 + v * 200); g.lineTo(204 + w, 70 + v * 200 + skew * (1 - v * 0.4)); g.stroke(); }
  g.strokeStyle = '#c9f6f8'; g.lineWidth = 4; g.beginPath(); g.ellipse(208 + w * 0.72, 175 + skew * 0.5, 14 * (1 - open * 0.5), 18, 0, 0, 7); g.stroke();
}
function renderFeeds(t, st) {
  FEEDS.forEach(([c, g], i) => {
    feedBase(g, t, i);
    if (i === 0) drawCorridorFeed(g, t, 240, 150);
    if (i === 1) {                                                 // сходи
      for (let k = 0; k < 11; k++) { const y = 300 - k * 24, x = 30 + k * 22; Q(g, [[x, y], [450 - k * 8, y], [450 - k * 8, y - 14], [x, y - 14]], mix('#3a727c', '#0d252c', k / 11)); Q(g, [[x + 11, y - 14], [450 - k * 8, y - 14], [450 - k * 8, y - 24], [x + 22, y - 24]], '#0a1c22'); }
      g.strokeStyle = '#7fc4cc'; g.lineWidth = 5; g.beginPath(); g.moveTo(40, 240); g.lineTo(280, 20); g.stroke();
      for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(60 + k * 40, 222 - k * 36.7); g.lineTo(60 + k * 40, 268 - k * 30); g.stroke(); }
    }
    if (i === 2) {                                                 // генераторна
      for (const [x, w] of [[30, 140], [185, 110], [310, 150]]) { Q(g, [[x, 90], [x + w, 90], [x + w, 260], [x, 260]], '#23525c'); Q(g, [[x + 8, 60], [x + w - 8, 60], [x + w, 90], [x, 90]], '#35707a'); for (let k = 0; k < 6; k++) { g.fillStyle = '#081b20'; g.fillRect(x + 16, 108 + k * 20, w - 32, 8); } }
      glow(g, 240, 70, 190, '#cffcff', 0.25 + 0.3 * (Math.sin(t * 17) > -0.6 ? 1 : 0));
    }
    if (i === 3) {                                                 // архів
      for (let k = 0; k < 4; k++) { const x = 20 + k * 118; Q(g, [[x, 40], [x + 92, 52], [x + 92, 272], [x, 286]], '#1b424b'); for (let r = 0; r < 4; r++) for (let n = 0; n < 6; n++) { g.fillStyle = mix('#3f7d87', '#163740', rand(k * 40 + r * 7 + n)); g.fillRect(x + 8 + n * 13, 62 + r * 52, 10, 36 + rand(n + r) * 8); } }
    }
    if (i === 4) doorFeed(g, t, st.door, st.sil);
    if (i === 5) {                                                 // втрачений сигнал
      for (let y = 0; y < 300; y += 6) for (let x = 0; x < 480; x += 8) { const v = Math.floor(rand(x * 7 + y * 13 + Math.floor(t * 18)) * 90); g.fillStyle = `rgb(${v * 0.6},${v},${v + 6})`; g.fillRect(x, y, 8, 6); }
      g.fillStyle = '#041216'; g.fillRect(120, 120, 240, 56); g.fillStyle = '#e8ffff'; g.font = '26px Russo'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('НЕТ СИГНАЛА', 240, 149);
    }
    feedHUD(g, t, i, ['CAM 01 · ШЛЮЗ', 'CAM 02 · ЛЕСТНИЦА', 'CAM 03 · ГЕНЕРАТОР', 'CAM 05 · АРХИВ', 'CAM 07 · УРОВЕНЬ −3', 'CAM 06'][i]);
    if (i === 4 && st.alert && Math.floor(t * 3) % 2 === 0) { g.strokeStyle = PAL.red; g.lineWidth = 12; g.strokeRect(6, 6, 468, 288); g.fillStyle = PAL.red; g.fillRect(12, 42, 236, 34); g.fillStyle = '#fff'; g.font = '22px Russo'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('ДВЕРЬ ОТКРЫТА', 24, 60); }
  });
}

// стіна моніторів: похила площина від (ax, az) до (bx, bz)
const WALL = { ax: -0.8, az: 2.35, bx: -0.08, bz: 3.3 };
const onWall = (u, y, lift = 0) => [lerp(WALL.ax, WALL.bx, u) + lift * 0.8, y, lerp(WALL.az, WALL.bz, u) - lift * 0.6];
const ORDER = [[0, 2], [4, 1], [3, 5]];                             // ряд за рядом: які камери
function monitorWall(g, t) {
  const panel = (u0, u1, y0, y1, c, lift, ln = 1) => face(g, [onWall(u0, y0, lift), onWall(u1, y0, lift), onWall(u1, y1, lift), onWall(u0, y1, lift)], c, ln);
  // корпус і бокова грань
  face(g, [onWall(1.04, -0.78), onWall(1.04, -0.78, -0.3), onWall(1.04, FLOOR, -0.3), onWall(1.04, FLOOR)], '#0f151d', 1.2);
  panel(-0.4, 1.04, -0.78, FLOOR, '#1b232e', 0, 1.6);
  face(g, [onWall(-0.4, -0.78), onWall(1.04, -0.78), onWall(1.04, -0.78, -0.3), onWall(-0.4, -0.78, -0.3)], PAL.steel3, 1.2);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) {
    const u0 = 0.03 + c * 0.49, u1 = u0 + 0.46, y0 = -0.69 + r * 0.39, y1 = y0 + 0.35;
    panel(u0, u1, y0, y1, '#2b3643', 0.03, 1.4);
    const q = [onWall(u0 + 0.03, y0 + 0.028, 0.05), onWall(u1 - 0.03, y0 + 0.028, 0.05), onWall(u1 - 0.03, y1 - 0.045, 0.05), onWall(u0 + 0.03, y1 - 0.045, 0.05)].map(p => P(...p));
    warp(g, FEEDS[ORDER[r][c]][0], q);
    trace(g, q); g.closePath(); g.strokeStyle = PAL.ink; g.lineWidth = 4; g.stroke();
    poly(g, [q[0], [lerp(q[0][0], q[1][0], 0.42), lerp(q[0][1], q[1][1], 0.42)], [lerp(q[3][0], q[2][0], 0.12), lerp(q[3][1], q[2][1], 0.12)], q[3]], 'rgba(180,240,250,.05)');
    const mid = P(...onWall((u0 + u1) / 2, (y0 + y1) / 2, 0.06)); glow(g, mid[0], mid[1], 190, PAL.cyan, 0.16);
    const led = P(...onWall(u1 - 0.05, y1 - 0.02, 0.05)); g.fillStyle = r === 1 && c === 0 ? PAL.red : '#4fd39b'; g.fillRect(led[0] - 4, led[1] - 3, 8, 5);
  }
  // смужка індикаторів і перемикачів під екранами
  for (let i = 0; i < 16; i++) {
    const p = P(...onWall(0.04 + i * 0.062, 0.55, 0.03)), on = rand(i + Math.floor(t * 2.3) * 17) > 0.4;
    g.fillStyle = on ? (i % 5 === 0 ? PAL.red : PAL.amber) : '#0c1118'; g.fillRect(p[0] - 5, p[1] - 4, 10, 8);
  }
}

// ---- пульт ----
const DESK = { z0: 1.54, z1: 1.2, y0: 0.5, y1: 0.585, x0: -1.3, x1: 0.95 };
const desk = (X, v, up = 0) => [X, lerp(DESK.y0, DESK.y1, v) - up, lerp(DESK.z0, DESK.z1, v)];
function deskRect(g, x0, x1, v0, v1, c, ln = 1, up = 0) { face(g, [desk(x0, v0, up), desk(x1, v0, up), desk(x1, v1, up), desk(x0, v1, up)], c, ln); }
function button(g, X, v, r, c, lit) {
  const p = P(...desk(X, v)), s = scaleAt(desk(X, v)[2]), R = r * s;
  g.fillStyle = PAL.ink; g.beginPath(); g.ellipse(p[0], p[1], R * 1.25, R * 0.72, 0, 0, 7); g.fill();
  g.fillStyle = mix(c, '#000000', 0.45); g.beginPath(); g.ellipse(p[0], p[1] - R * 0.12, R, R * 0.55, 0, 0, 7); g.fill();
  g.fillStyle = lit ? mix(c, '#ffffff', 0.3) : c; g.beginPath(); g.ellipse(p[0], p[1] - R * 0.34, R, R * 0.52, 0, 0, 7); g.fill();
  g.strokeStyle = PAL.ink; g.lineWidth = 2.5; g.stroke();
  if (lit) glow(g, p[0], p[1] - R * 0.3, R * 3.4, c, 0.8);
}
const PRESS = { x: -0.27, v: 0.4 };
function consoleDesk(g, t, pressed) {
  // передня стінка
  face(g, [[DESK.x0, DESK.y1, DESK.z1], [DESK.x1, DESK.y1, DESK.z1], [DESK.x1, FLOOR, DESK.z1], [DESK.x0, FLOOR, DESK.z1]], '#19212b', 1.6);
  for (let x = -0.62; x < 0.7; x += 0.34) {
    face(g, [[x, 0.68, DESK.z1 - 0.005], [x + 0.3, 0.68, DESK.z1 - 0.005], [x + 0.3, 0.98, DESK.z1 - 0.005], [x, 0.98, DESK.z1 - 0.005]], '#141b24', 1);
    for (let i = 0; i < 6; i++) beam(g, [x + 0.04, 0.72 + i * 0.03, DESK.z1 - 0.01], [x + 0.26, 0.72 + i * 0.03, DESK.z1 - 0.01], 0.006, PAL.ink, DESK.z1);
  }
  deskRect(g, DESK.x0, DESK.x1, 0, 1, '#27313e', 1.8);
  deskRect(g, DESK.x0, DESK.x1, 0.96, 1.08, '#3d4a59', 1.2);
  deskRect(g, DESK.x0, DESK.x1, 0, 0.07, '#151c25', 1);
  // вбудований план рівня −3
  deskRect(g, -0.2, 0.14, 0.14, 0.74, '#06171b', 1.4);
  const ln = (a, b, c, w = 2.5) => { const p = P(...desk(...a)), q = P(...desk(...b)); g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(...p); g.lineTo(...q); g.stroke(); };
  for (const [x0, v0, x1, v1] of [[-0.17, 0.2, 0.1, 0.2], [-0.17, 0.2, -0.17, 0.66], [-0.17, 0.66, -0.02, 0.66], [-0.02, 0.66, -0.02, 0.46], [-0.02, 0.46, 0.1, 0.46], [0.1, 0.46, 0.1, 0.2], [-0.09, 0.2, -0.09, 0.42]]) ln([x0, v0], [x1, v1], '#4fb9c4');
  const dp = P(...desk(0.05, 0.33)); if (Math.floor(t * 3) % 2) glow(g, dp[0], dp[1], 36, PAL.red, 1); g.fillStyle = PAL.red; g.fillRect(dp[0] - 6, dp[1] - 4, 12, 8);
  // кнопки, тумблери, регулятори
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) button(g, -0.5 + i * 0.058, 0.22 + j * 0.24, 0.018, ['#5a6b7c', PAL.amber, '#3f8d77'][(i + j) % 3], rand(i * 5 + j + Math.floor(t * 1.4)) > 0.82);
  button(g, PRESS.x, PRESS.v, 0.032, PAL.red, pressed);
  for (let i = 0; i < 5; i++) {
    const a = desk(0.22 + i * 0.07, 0.3), b = [a[0] + 0.008 * (i % 2 ? 1 : -1), a[1] - 0.045, a[2]];
    beam(g, a, b, 0.008, '#8793a3', a[2]);
    deskRect(g, 0.2 + i * 0.07, 0.24 + i * 0.07, 0.3, 0.36, '#10151d', 0.8);
  }
  for (let i = 0; i < 3; i++) { const p = P(...desk(0.26 + i * 0.12, 0.66)), R = 0.028 * scaleAt(1.33); g.fillStyle = PAL.ink; g.beginPath(); g.ellipse(p[0], p[1], R * 1.2, R * 0.75, 0, 0, 7); g.fill(); g.fillStyle = '#4a5767'; g.beginPath(); g.ellipse(p[0], p[1] - 7, R, R * 0.6, 0, 0, 7); g.fill(); g.strokeStyle = '#cfe0ee'; g.lineWidth = 3; g.beginPath(); g.moveTo(p[0], p[1] - 7); g.lineTo(p[0] + Math.cos(i * 1.7 + 0.5) * R * 0.9, p[1] - 7 - Math.sin(i * 1.7 + 0.5) * R * 0.5); g.stroke(); }
  // червоний телефон
  deskRect(g, -0.82, -0.62, 0.2, 0.66, '#7d231f', 1.4, 0.02);
  beam(g, desk(-0.8, 0.3, 0.075), desk(-0.64, 0.3, 0.075), 0.022, '#a0302a', 1.45);
  const cord = [[-0.8, 0.3], [-0.87, 0.5], [-0.84, 0.75], [-0.9, 0.95]].map(([x, v]) => P(...desk(x, v, 0.03))); ink(g, cord, 6, '#3a1310', false, 0.1);
  // паперова карта з позначкою
  face(g, [desk(0.57, 0.14), desk(0.84, 0.2), desk(0.8, 0.82), desk(0.53, 0.74)], '#8d8573', 1);
  for (let i = 0; i < 5; i++) ln([0.59, 0.24 + i * 0.1], [0.77, 0.28 + i * 0.1], '#3d392f', 2);
  // відблиски моніторів і лампи на столі
  const gl = P(...desk(-0.62, 0.45)); glow(g, gl[0], gl[1], 420, PAL.cyan, 0.28, 'screen', 0.4);
  const gr = P(...desk(0.6, 0.4)); glow(g, gr[0], gr[1], 360, PAL.red, 0.3 * beacon(t, 1.3), 'screen', 0.4);
}

// ---- атмосфера ----
function shafts(g, t) {
  g.save(); g.globalCompositeOperation = 'screen'; g.filter = 'blur(26px)';
  const p = P(-0.45, -1.42, BACK), s = Math.sin(t * 1.9 * 5);
  for (let i = 0; i < 3; i++) {
    const a = 0.07 + 0.025 * Math.sin(t * 9.5 + i * 2.1);
    poly(g, [[p[0] - 60 + i * 34, p[1] - 30 + i * 26], [p[0] - 30 + i * 40, p[1] - 46 + i * 34], [p[0] - 420 + i * 260, 1750], [p[0] - 640 + i * 240, 1750]], rgba('#9fd8e2', a));
  }
  g.restore();
}
function dust(g, t, n = 260) {
  for (let i = 0; i < n; i++) {
    const depth = 0.3 + rand(i) * 0.7;
    const x = ((rand(i * 3 + 1) * 1200 + t * 14 * depth + Math.sin(t * 0.7 + i) * 18) % 1200) - 60;
    const y = ((rand(i * 3 + 2) * 1700 + t * (8 - 20 * rand(i + 5)) * depth) % 1700 + 1700) % 1700;
    const inBeam = Math.exp(-Math.pow((x - (520 - (y - 450) * 0.3)) / 200, 2));
    g.fillStyle = rgba('#cfeaf0', (0.1 + 0.55 * inBeam) * depth);
    g.beginPath(); g.arc(x, y, 0.6 + 2 * depth * depth, 0, 7); g.fill();
  }
}

// передній план: труба, клапан і кабель біля самої камери (розмиті)
function buildForeground() {
  const [c, g] = layer(); const [s, sg] = layer();
  const pipe = (pts, w) => { ink(sg, pts, w + 14, '#020305', false, 0.05); ink(sg, pts, w, '#0d1219', false, 0.05); ink(sg, pts.map(p => [p[0] - w * 0.3, p[1]]), w * 0.1, '#5a2622', false, 0.1); };
  pipe([[1062, -60], [1048, 520], [1066, 1100], [1050, 1960]], 130);
  sg.fillStyle = '#141b24'; sg.strokeStyle = '#020305'; sg.lineWidth = 8; for (const y of [300, 1010]) { sg.beginPath(); sg.roundRect(962, y, 180, 70, 14); sg.fill(); sg.stroke(); }
  pipe([[-60, 60], [240, 150], [560, 90], [800, -60]], 34);
  pipe([[-60, 150], [120, 250], [300, 120], [380, -60]], 18);
  g.filter = 'blur(7px)'; g.drawImage(s, 0, 0);
  return c;
}
