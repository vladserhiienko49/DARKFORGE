// Спільне: кольори, криві, туш змінної товщини, перспектива, світло.
const W = 1080, H = 1920, FPS = 30;

const PAL = {
  ink: '#07090d', fog: '#0b121c', steel0: '#10151d', steel1: '#1a222d', steel2: '#27323f', steel3: '#3a4857',
  rust: '#3b2a24', red: '#e23b32', redDeep: '#7d1418', cyan: '#7fd6e0', cyanDeep: '#1d5866', amber: '#e2a24a',
  skin: '#c99a80', skinShade: '#8a5c52', skinDeep: '#5c3a39', lip: '#8d5750',
  hair: '#14131a', hairMid: '#242532', hairHi: '#4a5670',
  jacket: '#232a35', jacketShade: '#161b24', jacketHi: '#39465a', shirt: '#12151c', strap: '#2e2a26', strapHi: '#4d453b',
};

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeIO = (t, a, b) => ease(seg(t, a, b));
const rand = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, k) => {
  const A = hex(a), B = hex(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k))).toString(16).padStart(2, '0')).join('');
};
const rgba = (c, a) => `rgba(${hex(c).join(',')},${a})`;

function layer(w = W, h = H) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  return [c, c.getContext('2d')];
}

// Catmull-Rom: згладжені точки кривої
function spline(pts, closed = false, n = 10) {
  const out = [], L = pts.length, at = i => closed ? pts[(i + L) % L] : pts[Math.max(0, Math.min(L - 1, i))];
  for (let i = 0; i < (closed ? L : L - 1); i++) {
    const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
    for (let j = 0; j < n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(k => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)));
    }
  }
  if (!closed) out.push(pts[L - 1]);
  return out;
}
function trace(g, pts) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); }
function poly(g, pts, fill) { trace(g, pts); g.closePath(); g.fillStyle = fill; g.fill(); }
function blob(g, pts, fill) { poly(g, spline(pts, true), fill); }

// "туш": лінія, товща посередині й гостра на кінцях, як від пера
function ink(g, pts, w, color = PAL.ink, closed = false, taper = 0.85) {
  const s = spline(pts, closed, 12), n = s.length, a = [], b = [];
  for (let i = 0; i < n; i++) {
    const p = s[i], q = s[Math.min(n - 1, i + 1)], r = s[Math.max(0, i - 1)];
    const dx = q[0] - r[0], dy = q[1] - r[1], d = Math.hypot(dx, dy) || 1;
    const u = i / (n - 1), prof = closed ? 1 : (1 - taper) + taper * Math.pow(Math.max(0, Math.sin(Math.PI * u)), 0.55);
    const ww = w * prof / 2;
    a.push([p[0] - dy / d * ww, p[1] + dx / d * ww]); b.push([p[0] + dy / d * ww, p[1] - dx / d * ww]);
  }
  poly(g, a.concat(b.reverse()), color);
}

function glow(g, x, y, r, color, a, comp = 'screen', sy = 1) {
  if (a <= 0 || r <= 0) return;
  g.save(); g.globalCompositeOperation = comp; g.translate(x, y); g.scale(1, sy);
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, r);
  gr.addColorStop(0, rgba(color, a)); gr.addColorStop(0.4, rgba(color, a * 0.45)); gr.addColorStop(1, rgba(color, 0));
  g.fillStyle = gr; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore();
}
function lin(g, x0, y0, x1, y1, stops) {
  const gr = g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([k, c]) => gr.addColorStop(k, c)); return gr;
}

// ---- перспектива ----
const CAM = { x: 0, y: 0, z: 0, f: 1700, px: 540, py: 760 };
function P(X, Y, Z) {
  const d = Math.max(0.15, Z - CAM.z);
  return [CAM.px + CAM.f * (X - CAM.x) / d, CAM.py + CAM.f * (Y - CAM.y) / d];
}
const scaleAt = Z => CAM.f / Math.max(0.15, Z - CAM.z);
const fogK = Z => 1 - Math.exp(-Math.max(0, Z - 3) / 15);
const fogged = (c, Z) => mix(c, PAL.fog, fogK(Z) * 0.92);

// багатокутник у світових координатах; лінія тоншає з відстанню
function face(g, pts3, color, line = 1) {
  const z = pts3.reduce((s, p) => s + p[2], 0) / pts3.length, pts = pts3.map(p => P(...p));
  poly(g, pts, color === null ? 'transparent' : fogged(color, z));
  if (line) {
    trace(g, pts); g.closePath(); g.strokeStyle = rgba(PAL.ink, 0.9 * (1 - fogK(z) * 0.8));
    g.lineWidth = clamp(line * scaleAt(z) * 0.008, 0.6, 9); g.lineJoin = 'round'; g.stroke();
  }
}
function beam(g, a, b, r, color, z) {
  const p = P(...a), q = P(...b), w = Math.max(1, r * 2 * scaleAt(z));
  g.lineCap = 'butt';
  g.strokeStyle = rgba(PAL.ink, 1 - fogK(z) * 0.8); g.lineWidth = w + clamp(w * 0.14, 1, 6); g.beginPath(); g.moveTo(...p); g.lineTo(...q); g.stroke();
  g.strokeStyle = fogged(color, z); g.lineWidth = w; g.beginPath(); g.moveTo(...p); g.lineTo(...q); g.stroke();
  const off = w * 0.22;
  g.strokeStyle = rgba('#8fb0cc', 0.22 * (1 - fogK(z))); g.lineWidth = w * 0.2; g.beginPath(); g.moveTo(p[0] - off, p[1] - off); g.lineTo(q[0] - off, q[1] - off); g.stroke();
}

// накласти текстуру на чотирикутник (lt, rt, rb, lb) двома афінними трикутниками
function warp(g, img, q) {
  const w = img.width, h = img.height;
  const tri = (s, d) => {
    const [[x0, y0], [x1, y1], [x2, y2]] = s, [[u0, v0], [u1, v1], [u2, v2]] = d;
    const den = x0 * (y1 - y2) + x1 * (y2 - y0) + x2 * (y0 - y1);
    const A = (u0 * (y1 - y2) + u1 * (y2 - y0) + u2 * (y0 - y1)) / den, B = (v0 * (y1 - y2) + v1 * (y2 - y0) + v2 * (y0 - y1)) / den;
    const C = (u0 * (x2 - x1) + u1 * (x0 - x2) + u2 * (x1 - x0)) / den, D = (v0 * (x2 - x1) + v1 * (x0 - x2) + v2 * (x1 - x0)) / den;
    const E = (u0 * (x1 * y2 - x2 * y1) + u1 * (x2 * y0 - x0 * y2) + u2 * (x0 * y1 - x1 * y0)) / den;
    const F = (v0 * (x1 * y2 - x2 * y1) + v1 * (x2 * y0 - x0 * y2) + v2 * (x0 * y1 - x1 * y0)) / den;
    g.save(); g.beginPath();
    const cx = (u0 + u1 + u2) / 3, cy = (v0 + v1 + v2) / 3;
    d.forEach(([u, v], i) => { const l = Math.hypot(u - cx, v - cy) || 1, x = u + (u - cx) / l * 1.2, y = v + (v - cy) / l * 1.2; i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.closePath(); g.clip(); g.transform(A, B, C, D, E, F); g.drawImage(img, 0, 0); g.restore();
  };
  tri([[0, 0], [w, 0], [w, h]], [q[0], q[1], q[2]]);
  tri([[0, 0], [w, h], [0, h]], [q[0], q[2], q[3]]);
}
