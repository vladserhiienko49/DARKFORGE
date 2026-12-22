// PART 03: Міні-Капітал, відкрита голова, попдіва, груші, уламки. Спільні риги не змінюються.

var LIP = null;   // помада діви: фарбує губи лише поки задана
(() => { const src = lips.toString().split("'#b55a52'").join("(LIP||'#b55a52')"); lips = new Function('return (' + src + ')')(); })();

// корона Міні-Капітала: (0,0) = низ обруча
function tinyCrown() {
  path('M-96,0 L-118,-126 L-56,-70 L0,-156 L56,-70 L118,-126 L96,0Z', lg(-110, -150, 110, 0, GOLDL, GOLD, GOLD2), 11);
  rect(-100, -24, 200, 34, GOLD2, 8, 10);
  for (const [x, y] of [[-118, -126], [0, -156], [118, -126]]) ell(x, y - 8, 17, 17, RED, 6);
  for (const [x, c] of [[-60, JADE], [0, RED], [60, JADE]]) ell(x, -7, 13, 13, c, 4);
  text('$', 0, -58, 46, INK);
}
// Міні-Капітал: одна голова, крихітна корона, монокль, фрак. (0,0) = центр обличчя, ступні на y≈712.
function miniCap(x, y, s, t, o = {}) {
  at(x, y, s, o.rot || 0, () => {
    if (!o.noLegs) for (const sd of [-1, 1]) { line(`M${sd * 56},540 L${sd * 80},690`, 70); line(`M${sd * 56},540 L${sd * 80},690`, 52, NAVY); ell(sd * 100, 704, 66, 28, INK, 0); ell(sd * 116, 696, 18, 7, '#6a5a70', 0); }
    path('M-140,250 C-176,400 -150,500 -196,650 L-70,570 L0,590 L70,570 L196,650 C150,500 176,400 140,250 C90,220 -90,220 -140,250Z', lg(-180, 240, 180, 600, '#5b4872', NAVY, '#1d1726'), 11);
    path('M-64,238 L0,480 L64,238Z', CREAM, 7); for (const k of [330, 385, 440]) ell(0, k, 9, 9, GOLD, 3);
    path('M-6,276 L-58,248 L-56,306Z M6,276 L58,248 L56,306Z', RED, 6); ell(0, 277, 15, 17, DRED, 5);
    const aL = o.armL || [-250, 430], aR = o.armR || [250, 430];
    const A = { w: 82, len: 170, sleeve: NAVY, fore: NAVY, skin: null, roll: false, cuff: true, t, hs: 1.3 };
    arm(-128, 300, aL[0], aL[1], { ...A, bend: o.bendL ?? 1, pose: o.poseL || 'open', flip: 1 });
    rect(-62, 170, 124, 110, SKIN2, 8, 30);
    at(0, 0, .96, o.tilt || 0, () => {
      centerFace({ t, vis: o.vis, mood: o.mood || 'smug', look: o.look, lid: o.lid ?? .3, wink: o.wink || 0, winkSide: -1, brow: o.brow || 0 });
      at(o.crownX || 0, -238 + (o.crownY || 0), 1, o.crownRot || 0, tinyCrown);
    });
    arm(128, 300, aR[0], aR[1], { ...A, bend: o.bendR ?? -1, pose: o.poseR || 'grip', flip: -1 });
    if (o.baton !== undefined) at(aR[0] + (o.bx ?? 24), aR[1] + (o.by ?? -46), 1, o.baton, () => {
      line('M0,30 L0,-270', 24); line('M0,30 L0,-270', 12, '#fff6e0'); ell(0, 34, 17, 17, BRASS, 6); ell(0, -274, 11, 11, GOLDL, 4);
    });
    if (o.coin) at(o.coin[0], o.coin[1], 1, 0, () => coin(0, 0, 62, 0, o.coin[2] || 0));
  });
}
// помах палички в такт: повертає [рука, кут палички]
function conduct(t, big = 1, rate = 1) {
  const q = (t - DROP) / BEAT * rate, a = Math.sin(q * Math.PI), b = Math.cos(q * Math.PI * 2);
  return [[300 + 70 * a * big, 150 - 190 * Math.abs(a) * big + 40 * b], .5 + .9 * a * big];
}

// ── відкрита голова: c = {x,y,s} того самого capital(). Зубчаста лінія зрізу — над бровами, рот не чіпається.
const RIM = [[-192, -112], [-160, -134], [-128, -112], [-96, -136], [-62, -114], [-30, -138], [4, -112], [36, -136], [70, -114], [102, -138], [134, -112], [166, -132], [192, -112]];
const rimPath = () => 'M' + RIM.map(p => p.join(',')).join(' L');
const headDy = (c, t) => (c.nod || 0) + (visAt(t)?.o || 0) * 10;
function lidShape(t, crownOn, blond) {
  const d = rimPath() + ' C200,-206 106,-242 0,-242 C-106,-242 -200,-206 -192,-112Z';
  path(d, lg(-190, -240, 190, -112, SKINL, SKIN, SKIN2), 9);
  const hair = 'M-182,-108 C-198,-220 -108,-256 0,-256 C108,-256 198,-220 182,-108 C150,-168 120,-156 96,-170 C60,-150 40,-196 6,-168 C-24,-198 -72,-150 -124,-172 C-152,-160 -170,-148 -182,-108Z';
  path(hair, blond ? BLOND() : lg(0, -255, 0, -110, '#4a332c', HAIRD), 8);
  for (let i = 0; i < 26; i++) line(`M${-170 + i * 13},-150 q${-i + 12},-50 ${-(i - 13) * 6},-86`, 2.5, blond ? '#fff6cc' : i % 4 ? '#5c4038' : '#9a7058');
  if (crownOn) crown(t, 4);
  if (blond) at(0, -244, 1, 0, () => { path('M-110,20 L-96,-44 L-52,-14 L-30,-78 L0,-28 L30,-78 L52,-14 L96,-44 L110,20 Q0,-6 -110,20Z', lg(-100, -70, 100, 20, '#fff', '#bfeaf5', '#fff'), 7); for (const x of [-52, 0, 52]) ell(x, 2, 11, 11, RED, 4); });
}
// o — параметри capital(); k — наскільки відкрито; inside(t) малюється в порожнині (локальні координати голови)
function capitalOpen(o, k, inside, lid = {}) {
  const t = o.t || 0; if (k <= 0) { capital(o); return; }
  const c = { x: o.x, y: o.y, s: o.s || 1 }, dy = headDy(o, t);
  ctx.save(); ctx.beginPath(); ctx.rect(-3000, -3000, 8000, 9000);
  const P = [[-196, -112], [-240, -900], [240, -900], [196, -112], ...[...RIM].reverse()];
  P.forEach(([x, y], i) => { const [sx, sy] = CP(c, x, y + dy); i ? ctx.lineTo(sx, sy) : ctx.moveTo(sx, sy); }); ctx.closePath(); ctx.clip('evenodd');
  capital({ ...o, build: 0 }); ctx.restore();
  at(c.x, c.y, c.s, 0, () => {
    ctx.translate(0, dy);
    ell(0, -116, 190, 30 + 26 * k, '#2a0f18', 9);
    if (inside) { ctx.save(); ctx.beginPath(); ctx.rect(-260, -900, 520, 790); ctx.ellipse(0, -116, 182, 26 + 24 * k, 0, 0, Math.PI); ctx.clip(); inside(t); ctx.restore(); }
    line(rimPath(), 30, SKIN2); line(rimPath(), 8, INK);
    if (lid.none) return;
    const a = -(lid.rot ?? .42) * k, lift = (lid.lift ?? 250) * k;
    at(-192 + (lid.dx || 0), -112 - lift, 1, a, () => { ctx.translate(192, 112); lidShape(t, lid.crown ?? true, lid.blond); });
  });
}
// тріщини на обличчі, повз очі й рот
const FACE_CRACKS = [[[24, -232], [-8, -196], [30, -170], [-4, -140], [18, -112]], [[-178, -96], [-146, -70], [-168, -30], [-138, 6], [-158, 44]], [[182, -20], [150, 20], [166, 66], [128, 96], [140, 140]], [[-120, 176], [-92, 196], [-110, 222], [-78, 246]]];
function faceCracks(c, t, k) {
  if (k <= 0) return;
  const dy = headDy(c, t);
  at(c.x, c.y, c.s, 0, () => { ctx.translate(0, dy); FACE_CRACKS.forEach((pts, i) => seamCrack(pts, clamp(k * 1.6 - i * .2), 7, INK, 'rgba(255,240,190,.55)')); });
}

// ── гнила груша з обличчям: (0,0) = центр, ~220 px заввишки
function pear(x, y, s, t, i = 0, o = {}) {
  at(x, y, s, o.rot || 0, () => {
    const d = 'M0,-122 C32,-120 34,-70 48,-48 C100,-18 108,44 82,80 C54,116 -54,116 -82,80 C-108,44 -100,-18 -48,-48 C-34,-70 -32,-120 0,-122Z';
    path(d, rg(-30, -10, 10, 170, '#e8dc78', '#b0a83c', '#6a6a26'), 9);
    ctx.save(); ctx.clip(new Path2D(d));
    for (let k = 0; k < 5; k++) ell(-70 + rand(i * 7 + k) * 140, -40 + rand(i * 3 + k) * 140, 12 + rand(k + i) * 26, 10 + rand(k * 2 + i) * 20, 'rgba(96,56,20,.75)', 0, k);
    soft(-30, -20, 30, 44, '255,255,220', .7); ctx.restore();
    line(`M0,-120 q4,-30 22,-40`, 13, '#5a3a1a'); path('M14,-140 q34,-26 60,0 q-30,22 -60,0Z', '#6a7a30', 5);
    if (o.face !== false) {
      for (const sd of [-1, 1]) { ell(sd * 30, -4, 19, 22, '#fff6e4', 5); ell(sd * 30 + Math.sin(t * 4 + i) * 6, 0, 8, 9, INK, 0); line(`M${sd * 52},-36 L${sd * 12},${-28 + (i % 2) * 10}`, 7); }
      const m = o.open ?? Math.abs(Math.sin(t * 8 + i)) * .5;
      ell(0, 46, 22 + 8 * m, 6 + 30 * m, '#4a1014', 7); if (m > .3) ell(0, 52 + 12 * m, 14, 8 * m, '#c4474a', 0);
    }
    if (o.worm) { const w = Math.sin(t * 9 + i) * 14, d2 = `M50,30 q40,${-10 + w} 54,${-44} q10,-24 ${30 + w},-22`; line(d2, 26); line(d2, 15, '#e8a0a0'); ell(136 + w, -38, 13, 13, '#e8a0a0', 5); ell(140 + w, -42, 3.5, 3.5, INK, 0); }
  });
}
// пюре-бризки
function pulp(x, y, t, t0, n = 16, v = 700) {
  const u = t - t0; if (u < 0 || u > 1) return;
  for (let i = 0; i < n; i++) { const a = -3.14 * rand(i + 5), sp = v * (.3 + rand(i)); ctx.save(); ctx.globalAlpha = 1 - u * u; ell(x + Math.cos(a) * sp * u, y + Math.sin(a) * sp * u + 900 * u * u, 10 + rand(i + 2) * 22, 8 + rand(i + 3) * 18, i % 3 ? '#b0a83c' : '#7a4a22', 4, i); ctx.restore(); }
}

// ── попдіва: платинові кучері позаду й спереду, макіяж, коштовності
const BLOND = () => lg(-260, -260, 260, 260, '#fff3b8', '#f4cf5a', '#c98a22');
function curl(x, y, r, i, t) { ell(x, y + 5 * Math.sin(t * 4 + i), r, r * .92, BLOND(), 8); line(`M${x - r * .55},${y} a${r * .55},${r * .5} 0 1,1 ${r * .7},${r * .34} a${r * .25},${r * .22} 0 0,1 ${-r * .2},${-r * .26}`, 5, '#a86f14'); }
function divaBack(c, k, t) {
  if (k <= 0) return;
  at(c.x, c.y, c.s * k, 0, () => {
    for (let i = 0; i < 17; i++) { const a = 2.55 + i / 16 * 4.32; curl(Math.cos(a) * 236, Math.sin(a) * 244 - 10, 92, i, t); }
    for (const sd of [-1, 1]) for (let i = 0; i < 4; i++) curl(sd * (226 + (i % 2) * 34), 190 + i * 66, 66 - i * 6, i + sd, t);
  });
}
function divaFront(c, k, t, noTop) {
  if (k <= 0) return;
  const dy = headDy(c, t);
  at(c.x, c.y, c.s, 0, () => {
    ctx.translate(0, dy); ctx.save(); ctx.globalAlpha = Math.min(1, k);
    for (const sd of [-1, 1]) {   // тіні, вії, рум'янець
      const x = sd * 80, y = -32;
      path(`M${x - 58},${y - 6} Q${x},${y - 56} ${x + 58},${y - 10} Q${x},${y - 98} ${x - 58},${y - 6}Z`, sd < 0 ? 'rgba(122,62,190,.78)' : 'rgba(60,150,190,.7)', 0);
      for (let i = 0; i < 6; i++) { const bx = x + sd * (8 + i * 10), by = y - 30 + i * i * .9; line(`M${bx},${by} q${sd * 16},-18 ${sd * (24 + i * 3)},${-24 + i * 2}`, 6); }
      soft(sd * 118, 58, 56, 40, '255,70,110', .5);
    }
    ell(-106, 112, 9, 9, INK, 0);
    if (!noTop) {
    const hair = 'M-188,-70 C-204,-228 -108,-262 0,-262 C108,-262 204,-228 188,-70 C150,-190 90,-130 40,-176 C10,-206 -20,-150 -66,-160 C-130,-176 -164,-140 -188,-70Z';
    path(hair, BLOND(), 8); for (let i = 0; i < 9; i++) line(`M${-150 + i * 36},-190 q22,-44 60,-38`, 4, '#fff6cc');
    curl(96, -184, 54, 3, t); curl(-132, -150, 44, 5, t);
    at(0, -250, 1, Math.sin(t * 3) * .03, () => { path('M-110,20 L-96,-44 L-52,-14 L-30,-78 L0,-28 L30,-78 L52,-14 L96,-44 L110,20 Q0,-6 -110,20Z', lg(-100, -70, 100, 20, '#fff', '#bfeaf5', '#fff'), 7); for (const x of [-52, 0, 52]) ell(x, 2, 11, 11, RED, 4); sparkle(-30, -84, 34, t, 1); sparkle(96, -50, 26, t, 4); });
    }
    for (const sd of [-1, 1]) at(sd * 196, 84, 1, Math.sin(t * 6 + sd) * .16, () => { line('M0,0 V34', 6, GOLD); path('M0,30 L30,70 L0,132 L-30,70Z', lg(-30, 30, 30, 130, '#fff', '#8fdcf0', '#3f9ac0'), 7); line('M-30,70 H30 M0,30 L-10,70 L0,132 L10,70Z', 3, '#2b7f9a'); sparkle(22, 50, 22, t, sd); });
    for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI; ell(-Math.cos(a) * 136, 300 + Math.sin(a) * 66, 17, 17, '#fdf6ee', 5); ell(-Math.cos(a) * 136 - 5, 295 + Math.sin(a) * 66, 5, 5, '#fff', 0); }
    ctx.restore();
  });
}

// ── уламки порцелянової свинки: клинці розлітаються від удару
function porcShards(x, y, s, u, t) {
  const n = 13;
  for (let i = 0; i < n; i++) {
    const a0 = i / n * 6.283 + .2, a1 = (i + 1) / n * 6.283 + .2, am = (a0 + a1) / 2;
    const sp = (560 + rand(i) * 620) * s, q = Math.max(0, u);
    const dx = Math.cos(am) * sp * q, dy = Math.sin(am) * sp * q * .9 - 260 * q * s + 420 * q * q * s;
    at(x + dx, y + dy, s * (1 + q * (rand(i + 4) * .9)), 0, () => {
      ctx.translate(Math.cos(am) * 120, Math.sin(am) * 120); ctx.rotate((rand(i + 2) - .5) * q * 7); ctx.translate(-Math.cos(am) * 120, -Math.sin(am) * 120);
      const P = [[0, 0], [Math.cos(a0 + .06) * 110, Math.sin(a0 + .06) * 110], [Math.cos(a0) * 360, Math.sin(a0) * 360], [Math.cos(am) * 380, Math.sin(am) * 380], [Math.cos(a1) * 360, Math.sin(a1) * 360], [Math.cos(a1 - .08) * 120, Math.sin(a1 - .08) * 120]];
      ctx.beginPath(); P.forEach((p, j) => j ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath();
      ctx.save(); ctx.clip(); porcPig(0, 0, 1); ctx.restore();
      ctx.beginPath(); P.forEach((p, j) => j ? ctx.lineTo(p[0] * .66, p[1] * .66) : ctx.moveTo(0, 0)); ctx.strokeStyle = 'rgba(28,18,16,.5)'; ctx.lineWidth = 4; ctx.stroke();
    });
  }
}
