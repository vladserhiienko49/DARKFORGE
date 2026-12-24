// ТЕСТОВА СЦЕНА «КАМЕРА 07»: 3 плани, 12 секунд.
//  A  0.0–5.0  середній план: Лазар біля пульта, натискає кнопку, виводить камеру 07
//  B  5.0–8.4  з-за плеча: двері на рівні −3 відчиняються зсередини
//  C  8.4–12.6 середній план з іншої точки: двері за спиною, Лазар повертає голову
const DUR = 12.6, CUT1 = 5.0, CUT2 = 8.4;
const PRESS_T = 2.05;
let FG = null, NOISE = null, MOUTH = [];

// плавні ключі: [[t, v], ...]
function key(t, k) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t <= k[i][0]) {
    const u = ease((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]));
    return Array.isArray(k[i][1]) ? k[i][1].map((v, j) => lerp(k[i - 1][1][j], v, u)) : lerp(k[i - 1][1], k[i][1], u);
  }
  return k[k.length - 1][1];
}
const blinkAt = (t, times) => times.reduce((m, b) => Math.max(m, t >= b && t < b + 0.17 ? Math.sin(Math.PI * (t - b) / 0.17) : 0), 0);
const mouthAt = t => MOUTH[Math.round(t * FPS)] || 0;

function initScene(mouth) {
  MOUTH = mouth || [];
  FG = buildForeground();
  const [c, g] = layer(540, 960), d = g.createImageData(540, 960);
  for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (rand(i) - 0.5) * 120; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0); NOISE = c;
}

function post(g, t, red) {
  g.save();
  const v = g.createRadialGradient(540, 820, 420, 540, 960, 1250);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(1,3,7,.6)');
  g.fillStyle = v; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'screen'; g.fillStyle = rgba(PAL.redDeep, 0.1 * red); g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = 0.09;
  const f = Math.floor(t * 24); g.drawImage(NOISE, -Math.floor(rand(f) * 40), -Math.floor(rand(f + 3) * 40), W + 60, H + 60);
  g.restore();
}

function room(g, t, open, st, fig = 0) {
  renderFeeds(t, st);
  g.fillStyle = PAL.fog; g.fillRect(0, 0, W, H);
  corridor(g, t, fig);
  backWall(g, t, open);
  fan(g, t);
  shell(g, t);
  beamsAndPipes(g);
  lamp(g, 0.78, -1.3, 4.6, t, 0.85, 0);
  rack(g, t);
  const mist = P(0.2, 0.6, 6); glow(g, mist[0], mist[1], 620, '#2a4a62', 0.45, 'screen', 0.6);
  shafts(g, t);
  monitorWall(g, t);
}

// Лазар за пультом; hands — цілі для зап'ясть в екранних координатах
function character(g, t, pose, hands) {
  const Z = 1.65, [x, y] = P(0.125, -0.09, Z), s = 0.255 * scaleAt(Z);
  const conv = p => p && [(p[0] - x) / s, (p[1] - y) / s];
  const clipY = P(0, DESK.y0, DESK.z0)[1];
  litCharacter(g, cg => lazar(cg, x, y, s, { ...pose, clipY, hands: { near: conv(hands.near), far: conv(hands.far) } }),
    { top: y - s * 0.6, bottom: y + s * 3.2, left: x - s * 1.4, right: x + s * 1.4, rim: s * 0.045, key: 0.55 + 0.1 * Math.sin(t * 11), red: 0.45 + 0.55 * beacon(t, 1.3) });
}

function shotA(g, t) {
  CAM.x = lerp(-0.035, 0.02, easeIO(t, 0, CUT1)); CAM.y = 0; CAM.z = lerp(0, 0.075, easeIO(t, 0, CUT1)); CAM.px = 540; CAM.py = 760;
  const st = { door: 0, sil: 0, alert: false };
  if (t > PRESS_T + 0.1) st.alert = t > 3.3;
  st.door = key(t, [[3.4, 0], [5.0, 0.16]]);
  const pressed = t >= PRESS_T && t < PRESS_T + 0.45;
  room(g, t, 0, st);
  // виклик камери 07 на пульт: спалах по кабелю до монітора
  const flash = Math.exp(-Math.max(0, t - PRESS_T) * 4) * (t >= PRESS_T ? 1 : 0);
  const m = P(...onWall(0.26, -0.13, 0.08)); glow(g, m[0], m[1], 320, '#c9fbff', 0.7 * flash);

  // руки: ліва (дальня) тягнеться до червоної кнопки, права спирається на пульт
  const btn = P(...desk(PRESS.x, PRESS.v));
  const rest = P(...desk(-0.1, 0.45, 0.035));
  const farW = key(t, [[0.9, [rest[0] - 20, rest[1] - 25]], [1.6, [btn[0] + 92, btn[1] - 78]], [PRESS_T, [btn[0] + 80, btn[1] - 40]], [2.45, [btn[0] + 82, btn[1] - 46]], [3.2, [rest[0], rest[1] - 30]]]);
  const near = P(...desk(0.27, 0.3, 0.05));
  const talk = mouthAt(t);
  const pose = {
    yaw: key(t, [[0, -0.5], [1.2, -0.52], [1.7, -0.62], [2.5, -0.6], [3.1, -0.82], [5, -0.88]]),
    body: key(t, [[0, -0.42], [2, -0.5], [5, -0.55]]),
    tilt: key(t, [[0, 0.02], [1.7, 0.09], [2.6, 0.06], [3.4, -0.02], [5, 0.03]]),
    frown: key(t, [[0, 0.25], [2.8, 0.3], [3.5, 0.95]]),
    blink: blinkAt(t, [0.55, 2.75, 4.55]),
    look: key(t, [[0.3, [-0.7, -0.2]], [0.8, [-0.9, 0.35]], [1.5, [-0.8, 0.8]], [2.3, [-0.8, 0.7]], [2.8, [-0.7, -0.15]]]),
    open: talk, breath: Math.sin(t * 2.2), press: pressed ? 1 : 0, pointFar: true,
  };
  consoleDesk(g, t, pressed);
  // тіні кистей на пульті
  for (const h of [farW, near]) glow(g, h[0] - 40, h[1] + 62, 90, '#000000', 0.5, 'source-over', 0.35);
  character(g, t, pose, { near, far: farW });
  dust(g, t);
  g.drawImage(FG, lerp(14, -18, t / CUT1), 0);
}

// план B: монітор крупно, Лазар зі спини
function shotB(g, t) {
  const u = t - CUT1, k = 1 + 0.075 * easeIO(t, CUT1, CUT2);
  const st = { door: key(u, [[0, 0.16], [0.5, 0.2], [2.2, 0.78], [3.4, 0.86]]), sil: easeIO(u, 1.7, 2.9), alert: true };
  renderFeeds(t, st);
  g.fillStyle = '#0b1119'; g.fillRect(0, 0, W, H);
  g.save(); g.translate(540, 700); g.scale(k, k); g.translate(-540, -700);
  const box = (x, y, w, h, c, r = 14, ln = 7) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = c; g.fill(); g.strokeStyle = PAL.ink; g.lineWidth = ln; g.stroke(); };
  const screen = (i, x, y, w, h) => { box(x - 22, y - 22, w + 44, h + 58, '#2a3542'); box(x - 8, y - 8, w + 16, h + 16, PAL.ink, 8, 2); g.drawImage(FEEDS[i][0], x, y, w, h); poly(g, [[x, y], [x + w * 0.4, y], [x + w * 0.15, y + h], [x, y + h]], 'rgba(180,240,250,.05)'); glow(g, x + w / 2, y + h / 2, w * 0.85, PAL.cyan, 0.2, 'screen', h / w); };
  for (let i = 0; i < 12; i++) { const x = -90 + (i % 4) * 330, y = Math.floor(i / 4) * 620 - 40; box(x, y, 316, 604, i % 3 ? '#1a222d' : '#1e2733'); for (const [a, b] of [[24, 24], [292, 24], [24, 580], [292, 580]]) { g.fillStyle = PAL.ink; g.beginPath(); g.arc(x + a, y + b, 7, 0, 7); g.fill(); } }
  screen(0, -130, 150, 380, 238); screen(2, 290, 130, 380, 238); screen(3, 712, 160, 380, 238);
  screen(4, 92, 486, 900, 562);
  screen(1, -150, 1140, 360, 225); screen(5, 870, 1150, 360, 225);
  for (let i = 0; i < 22; i++) { const x = 250 + i * 28, on = rand(i + Math.floor(t * 3) * 11) > 0.45; box(x, 1148, 18, 26, on ? (i % 6 ? PAL.amber : PAL.red) : '#0c1118', 4, 3); }
  for (const [a, b, c] of [[260, 1200, 1500], [760, 1210, 1460], [520, 1190, 1540]]) ink(g, [[a, b], [a - 40, (b + c) / 2], [a + 90, c]], 16, '#06090d', false, 0.1);
  g.restore();
  // пульт унизу
  poly(g, [[-20, 1560], [1100, 1500], [1100, 1920], [-20, 1920]], '#222c38'); ink(g, [[-20, 1560], [540, 1528], [1100, 1500]], 12, PAL.ink, false, 0);
  for (let i = 0; i < 9; i++) { const x = 560 + (i % 3) * 120, y = 1600 + Math.floor(i / 3) * 90; box(x, y, 74, 44, ['#5a6b7c', '#8a3a32', '#3f8d77'][i % 3], 10, 6); }
  glow(g, 560, 1600, 700, PAL.cyan, 0.2, 'screen', 0.35);
  // Лазар: потилиця й плечі, ледь подається до екрана
  const x = 250 + 14 * easeIO(u, 0.3, 2.4), y = 1225 - 26 * easeIO(u, 0.3, 2.4), s = 372;
  const talk = mouthAt(t);
  litCharacter(g, cg => lazar(cg, x, y, s, { body: 2.75, yaw: 2.42 - 0.1 * easeIO(u, 1.9, 2.8), tilt: 0.05 * easeIO(u, 0.4, 2.2), frown: 0.8, open: talk, breath: Math.sin(t * 2.2), light: [0.8, 0.6] }),
    { top: y - s * 0.6, bottom: y + s * 2.4, left: x - s * 1.3, right: x + s * 1.3, rim: s * 0.045, key: 0.45, red: 0.4 + 0.6 * beacon(t, 1.3) });
  const l = beacon(t, 0); glow(g, 1040, 60, 520, PAL.red, 0.5 * l);
  dust(g, t, 120);
}

// план C: камера праворуч, видно гермодвері; Лазар обертається на звук
function shotC(g, t) {
  const u = t - CUT2;
  CAM.x = lerp(0.33, 0.29, easeIO(u, 0, 3.6)); CAM.y = 0.01; CAM.z = lerp(0.1, 0.27, easeIO(u, 0.9, 4.2)); CAM.px = 590; CAM.py = 760;
  const open = easeIO(u, 0.25, 2.8);
  room(g, t, open, { door: 0.86, sil: 1, alert: true }, seg(u, 2.45, 3.4));
  consoleDesk(g, t, false);
  const pose = {
    yaw: key(u, [[0, -0.85], [0.75, -0.85], [1.25, -0.7], [1.95, 0.58], [2.2, 0.52], [3.4, 0.55], [4.0, 0.3]]),
    body: key(u, [[0.9, -0.55], [2.4, -0.12], [3.6, -0.1]]),
    tilt: key(u, [[0.8, 0.02], [1.3, 0.08], [2.1, -0.04], [3.6, -0.02]]),
    frown: key(u, [[0, 0.9], [1.9, 0.55], [2.9, 1]]),
    blink: blinkAt(u, [0.3, 1.45, 2.4, 3.95]),
    look: key(u, [[0.6, [-0.6, -0.1]], [0.85, [0.95, -0.05]], [1.95, [0.8, -0.05]], [2.3, [0.45, 0]], [3.5, [0.45, 0]], [3.8, [-0.5, 0]]]),
    open: mouthAt(t), breath: Math.sin(t * 2.2) * 1.3, light: [-0.8, 0.6], clipArms: true,
  };
  // руки опущені вздовж тіла, кисті за пультом
  const [x, y] = P(0.125, -0.09, 1.65), s = 0.255 * scaleAt(1.65), sh = 0.86 * Math.cos(pose.body) * s;
  character(g, t, pose, { near: [x + sh + 0.12 * s, y + 3.45 * s], far: [x - sh - 0.12 * s, y + 3.45 * s] });
  dust(g, t);
  g.drawImage(FG, 40 - 20 * u / 4.2, 0);
}

function renderFrame(g, t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  (t < CUT1 ? shotA : t < CUT2 ? shotB : shotC)(g, t);
  post(g, t, beacon(t, 0));
  const fade = Math.max(1 - t / 0.35, (t - (DUR - 0.3)) / 0.3);
  if (fade > 0) { g.fillStyle = `rgba(0,0,0,${clamp(fade)})`; g.fillRect(0, 0, W, H); }
}
