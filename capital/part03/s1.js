// Сцена 1 (131.0–144.92): удар молотка -> крізь уламок -> всесвіт навколо Капітала.
const HIT3 = 131.18;

// той самий кадр, яким закінчилась PART 02 (кімната, стіл, Робітник, свинка, кіт)
function impactRoom(t) {
  const u = t - HIT3, broke = u >= 0;
  const fall = broke ? 1 - .2 * eout(seg(u, .06, .5)) : lerp(.86, 1, ein(seg(t, 131.0, HIT3)));
  const sh = broke ? 26 * Math.exp(-u * 7) : 0;
  cam(650 + Math.sin(t * 61) * sh, 1030 + Math.cos(t * 53) * sh, 1.34 * (1 + .1 * eout(seg(u, 0, .5))), -.02, () => {
    room(t);
    const wx = 400, wy = 700, ws = .6, L = 250, wr = [lerp(690, 802, fall), lerp(700, 985, fall)];
    const loc = [(wr[0] - wx) / ws, (wr[1] - wy) / ws];
    const so = [232, 390], dx = loc[0] - so[0], dy = loc[1] - so[1], d = Math.hypot(dx, dy), h = Math.sqrt(Math.max(0, L * L - d * d / 4));
    const elbow = [so[0] + dx / 2 + dy / d * h, so[1] + dy / 2 - dx / d * h];
    const fa = Math.atan2(loc[1] - elbow[1], loc[0] - elbow[0]), G = [wr[0] + Math.cos(fa) * 48 * ws, wr[1] + Math.sin(fa) * 48 * ws];
    const rot = lerp(.42, -1.72, fall);
    at(wx, wy, 1, 0, () => worker({ t, x: 0, y: 0, s: ws, look: broke ? [.8, -.4] : [.55, .75], mouth: broke ? 'o' : 'grin', open: broke ? .7 : .55, brow: broke ? 44 : -20, lid: broke ? 0 : .25,
      hat: broke ? 190 * Math.sin(Math.min(1, u * 1.4) * Math.PI * .5) : 0, tilt: broke ? -.14 : .04, arms: [{ h: broke ? [-420, 250] : [-330, 640], pose: broke ? 'open' : 'fist' }, { h: loc, pose: 'grip', bend: -1, len: L }] }));
    path('M-200,1290 H1300 L1360,1360 H-260Z', '#8a5a30', 11); rect(-260, 1358, 1620, 70, '#6b4a33', 11);
    for (const x of [60, 960]) rect(x, 1424, 80, 500, '#5a2f22', 10);
    for (let i = 0; i < 6; i++) coin(120 + i * 62 - (broke ? u * 500 * rand(i) : 0), 1316 + (i % 2) * 14 - (broke ? Math.max(0, u * (900 + i * 120) - u * u * 900) : 0), 24, 0, .5 + i + (broke ? u * 16 : 0));
    ell(PIG16.x, 1310, 270, 30, 'rgba(0,0,0,.3)', 0);
    hammer(885, 1230, 1.06, -.1);
    cat(935 + (broke ? 90 * seg(u, 0, .4) : 0), 1190 - (broke ? 330 * Math.sin(seg(u, 0, .9) * Math.PI) : 0), .72, t * 3);
    if (!broke) { porcPig(PIG16.x, PIG16.y, PIG16.s, { rot: Math.sin(t * 50) * .012 }); insideHole(t, HOLE16[0], HOLE16[1], 76); }
    else porcShards(PIG16.x, PIG16.y, PIG16.s, u * .62, t);
    hammer(G[0], G[1], .82, rot);
    hand(G[0], G[1], .8, rot + 1.57, 'grip', -1, t, { col: SKIN, cuff: false, ring: false });
    if (!broke) { if (fall > .9) for (let i = 0; i < 5; i++) { const a = rot - .12 - i * .11; ctx.save(); ctx.globalAlpha = .35 - i * .06; line(`M${G[0] + Math.sin(a) * 270},${G[1] - Math.cos(a) * 270} L${G[0] + Math.sin(a - .14) * 270},${G[1] - Math.cos(a - .14) * 270}`, 30, CREAM); ctx.restore(); } }
    else {
      boom(600, 1060, t, HIT3, { kind: 'coin', n: 34, v: 1100, s: 1.1, dur: 1.4 }); boom(640, 1120, t, HIT3 + .05, { kind: 'bill', n: 18, v: 800, dur: 1.4, seed: 4 });
      // із тріснутої свинки росте Капітал і летить на камеру
      const g = eio(seg(u, .08, .75));
      if (g > 0) { glow(lerp(663, 650, g), lerp(1146, 960, g), 260 + 500 * g, '190,150,255', .8); capital({ t, x: lerp(663, 650, g), y: lerp(1146, 930, g), s: lerp(.1, .62, g), rot: (1 - g) * 2.6, body: g > .4, arms: 0, mood: 'smug', fear: true, lid: 0, brow: 36, vis: { o: .6, w: .8, r: .7 } }); }
    }
  });
}

// великий уламок із діркою: за нею — всесвіт; камера пролітає крізь
function shardWindow(t) {
  const k = seg(t, 131.72, 132.9); if (k <= 0 || k >= 1) return;
  const s = .12 + 8.5 * Math.pow(k, 2.4), rot = -.5 + k * 1.1;
  const HOLE = [[-150, -170], [20, -235], [170, -150], [215, 20], [150, 185], [-20, 225], [-175, 160], [-230, -10]];
  const OUT = [[-330, -300], [-60, -470], [300, -360], [470, -40], [360, 320], [10, 460], [-340, 330], [-450, -20]];
  const to = ([x, y]) => { const c = Math.cos(rot), q = Math.sin(rot); return [540 + (x * c - y * q) * s, 960 + (x * q + y * c) * s]; };
  ctx.save(); ctx.beginPath(); HOLE.forEach((p, i) => { const q = to(p); i ? ctx.lineTo(...q) : ctx.moveTo(...q); }); ctx.closePath(); ctx.clip();
  uni3(t); ctx.restore();
  at(540, 960, s, rot, () => {
    ctx.beginPath(); OUT.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.closePath(); HOLE.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.closePath();
    ctx.fillStyle = rg(-120, -160, 20, 700, '#ffffff', '#f4ecdf', '#c9b7a6'); ctx.fill('evenodd'); ctx.strokeStyle = INK; ctx.lineWidth = 9; ctx.lineJoin = 'round'; ctx.stroke();
    for (const [fx, fy, r] of [[-310, -180, 56], [330, -150, 44], [300, 220, 64], [-260, 250, 38], [40, -340, 40]]) { for (let i = 0; i < 6; i++) ell(fx + Math.cos(i * 1.047) * r, fy + Math.sin(i * 1.047) * r, r * .55, r * .55, '#3d6fb0', 4); ell(fx, fy, r * .5, r * .5, GOLD, 4); }
    line('M-360,-240 C-200,-380 0,-420 80,-410', 26, 'rgba(255,255,255,.9)');
  });
}

// річ, яку Капітал ловить: тримає -> вислизає -> летить геть
const CATCH = ['earth', 'island', 'ship', 'factory'];
function caught(kind, x, y, s, t, i) {
  if (kind === 'earth') earth(x, y, 96 * s, t);
  else if (kind === 'island') gag('island', x, y, .62 * s, t, i);
  else if (kind === 'ship') ship(x, y + 30, .78 * s, t, i);
  else thing('factory', x, y, .8 * s, t, i);
}
const HOMES = [[-500, 60], [500, 40], [-500, 640], [500, 660]];
function grab3(t, k) {   // k = номер руки; повертає позу руки й намальовану річ
  const P = 2.1, u = ((t - 133.0) / P + k * .27) % 1, n = Math.floor((t - 133.0) / P + k * .27);
  const [hx, hy] = HOMES[k], sd = k % 2 ? 1 : -1;
  const reach = u < .18 ? eout(u / .18) : 1, slip = seg(u, .66, 1);
  const x = hx - sd * 70 * (1 - reach) + Math.sin(t * 23 + k) * 14 * seg(u, .45, .66), y = hy + 60 * (1 - reach) - 30 * slip;
  const pose = { x, y, pose: u < .18 || slip > .15 ? 'open' : 'grip', rot: sd * (k < 2 ? .5 : 1.2) + .2 * Math.sin(t * 5 + k), s: 1.35 };
  // річ прилітає здалеку, потім вислизає вгору й убік
  const inK = 1 - reach, ix = x + sd * inK * 520 + sd * slip * 430, iy = y - 130 - inK * 380 - Math.sin(slip * 2.6) * 340 + slip * slip * 260;
  return { pose, item: c => { if (u > .02) caught(CATCH[(n + k) % 4], c.x + ix * c.s, c.y + iy * c.s, c.s * (1.4 - .3 * slip), t + k, k + n); }, slipping: slip > 0 };
}
// кільце міст, планет і монет навколо Капітала; front = передня половина орбіти (проходить нижче обличчя)
function ring3(t, front, cy) {
  const items = 14;
  for (let i = 0; i < items; i++) {
    const a = t * .62 + i / items * 6.283, sn = Math.sin(a); if ((sn >= 0) !== front) continue;
    const x = 540 + Math.cos(a) * (560 + (i % 2) * 70), y = cy + sn * (330 + (i % 3) * 40) + Math.sin(t * 2 + i) * 18, s = .34 + .17 * sn + (i % 3) * .03;
    const k = i % 7;
    if (k === 0) gag('island', x, y, s * 1.3, t, i); else if (k === 1) earth(x, y, 150 * s, t + i); else if (k === 2) coin(x, y, 120 * s, a, t * 3 + i);
    else if (k === 3) plane(x, y, s * 1.5, Math.cos(a) * .3, [RED, JADE, GOLD][i % 3]); else if (k === 4) ship(x, y, s * 1.3, t, i); else if (k === 5) thing('factory', x, y, s * 1.4, t, i); else marsPlanet(x, y, 130 * s, t);
  }
}
// великі події всесвіту, щоб кожні дві секунди було щось нове; обличчя не закривають
const TINT3 = [[136.45, '255,70,130'], [138.36, '40,210,190'], [140.27, '255,110,40']];
function uniBack(t) {
  for (let i = TINT3.length - 1; i >= 0; i--) if (t >= TINT3[i][0]) { glow(540, 700, 1350, TINT3[i][1], .5 * seg(t, TINT3[i][0], TINT3[i][0] + .2)); break; }
  const z = seg(t, 136.45, 138.6);   // гігантський дирижабль із танками на тросах
  if (z > 0 && z < 1) { const x = lerp(1600, -500, z); zeppelin(x, 250, 1.7, t); for (const d of [-150, 150]) { line(`M${x + d},300 L${x + d},${440 + Math.sin(t * 5 + d) * 20}`, 6); gag('walkTank', x + d, 500 + Math.sin(t * 5 + d) * 20, .55, t, 3); } }
  const c = seg(t, 138.36, 139.25);   // дві планети стикаються лоб у лоб
  if (t >= 138.36 && t < 139.25) { marsPlanet(lerp(-260, 130, ein(c)), 360, 170, t, { rot: t * 2 }); earth(lerp(1340, 420, ein(c)), 360, 160, t * 2); }
  if (t >= 139.25) { boom(270, 360, t, 139.25, { kind: 'mix', n: 40, v: 1100, s: 1.2, dur: 1.5 }); const u = t - 139.25; if (u < .9) for (let i = 0; i < 9; i++) { const a = i * .698; at(270 + Math.cos(a) * u * 700, 360 + Math.sin(a) * u * 700, 1, u * 7 + i, () => path('M-60,-30 L20,-55 L65,10 L-10,50Z', i % 2 ? '#3d8fd0' : '#c8602c', 8)); } }
}
function uniFront(t) {
  const a = seg(t, 133.7, 135.7);   // свиня-реактивка тягне за собою чиновників
  if (a > 0 && a < 1) { const x = lerp(-500, 1650, a), y = 1530 - 90 * Math.sin(a * Math.PI); line(`M${x - 150},${y} Q${x - 330},${y + 110} ${x - 480},${y + 60}`, 9); gag('jetPig', x, y, 1.6, t, 1, -.1); gag('chuteMan', x - 470, y + 80, .85, t, 2, -.6); }
  const b = seg(t, 139.5, 141.6);   // танк-велетень крокує через передній план
  if (b > 0 && b < 1) at(lerp(1500, -450, b), 1620 - 40 * Math.abs(Math.sin(t * 9)), 2.1, Math.sin(t * 9) * .05, () => { ctx.scale(-1, 1); GAG3.walkTank(t, 1); });
  const d = seg(t, 141.3, 143.6);   // грошовий дракон
  if (d > 0 && d < 1) gag('billDragon', lerp(-350, 1700, d), 1430 + 90 * Math.sin(d * 9), 1.25, t, 0, .1 * Math.cos(d * 9));
}
function uni3(t) {
  const [cx, cy, z, rot] = shots(t, [[131.0, 540, 900, 1.3, -.1, .0], [132.55, 540, 960, .9, .06], [134.55, 420, 760, 1.14, -.08], [136.45, 640, 1060, 1.16, .1], [138.36, 540, 900, .86, -.04], [140.27, 540, 760, 1.3, .05], [141.21, 540, 940, .96, -.07], [143.12, 540, 640, 1.34, .03]], .42);
  const k = kick(t), crack = seg(t, 141.21, 144.3), scared = t > 142.15;
  cam(cx, cy, z, rot + .04 * Math.sin(t * 1.3), () => {
    space(t); glow(540, 700, 1000, '150,110,255', .35); burst(540, 820, t * .11, 'rgba(255,200,140,.09)', 30);
    farSwarm(t, 40, 3, .75);
    gags(t, { seed: 2, n: 14, s: .52, kinds: ['jetPig', 'chuteMan', 'walkTank', 'deskFly', 'jetPig', 'chuteMan', 'coinBath', 'upHouse', 'ratUfo', 'billDragon'], y0: -250, y1: 1900 });
    for (let i = 0; i < 3; i++) zeppelin(wrapR(t * (60 + i * 26) + i * 620, -300, 1400), 170 + i * 210, .42, t + i);
    uniBack(t);
    ring3(t, false, 930);
    const hands = [0, 1, 2, 3].map(n => grab3(t, n));
    const c = { x: 540 + Math.sin(t * 1.7) * 14, y: 800 - 10 * pulse(t), s: .66 };
    capital({ t, ...c, arms: 0, hl: hands[0].pose, hr: hands[1].pose, ll: hands[2].pose, lr: hands[3].pose, mood: scared ? 'smug' : 'smug', fear: scared, lid: scared ? 0 : .2, brow: scared ? 44 : 10 + 24 * k,
      look: [Math.sin(t * 3.1) * .9, Math.sin(t * 2.3) * .5], yaw: Math.sin(t * 2) * .25, nod: 8 * k });
    hands.forEach(h => h.item(c));
    faceCracks(c, t, crack);
    if (t > 142.15) for (let i = 0; i < 8; i++) { const q = frac(t * 1.3 + i / 8), sd = i % 2 ? 1 : -1; const [x, y] = CP(c, sd * (210 + q * 60), -150 + q * 190); path(`M${x},${y - 20} q14,22 0,30 q-14,-8 0,-30Z`, '#9fdcea', 4); }
    ring3(t, true, 1060);
    gags(t, { seed: 9, n: 5, s: .6, kinds: ['jetPig', 'walkTank', 'island', 'paperPilot'], y0: 1250, y1: 2100, top: 1500 });
    uniFront(t);
  });
}
function a1(t) {
  if (t < 132.35) impactRoom(t); else uni3(t);
  if (t >= 131.72 && t < 132.9) shardWindow(t);
  // рекламні панелі злітаються й замикаються навколо героя
  const k = seg(t, 144.2, 144.92);
  if (k > 0) for (let i = 0; i < 6; i++) {
    const q = eout(clamp(k * 1.6 - i * .1)), a = i * 1.047 + .4, x = 540 + Math.cos(a) * lerp(1500, 430, q), y = 960 + Math.sin(a) * lerp(2000, 760, q);
    at(x, y, .9 + .7 * ein(seg(k, .6, 1)), (1 - q) * 4 + (i % 2 ? .14 : -.14), () => {
      rect(-200, -260, 400, 520, GOLD, 12, 20); rect(-172, -232, 344, 464, [RED, TEAL, '#8a4a9e', GOLD2][i % 4], 8, 10);
      ctx.save(); ctx.beginPath(); ctx.rect(-172, -232, 344, 464); ctx.clip(); burst(0, 0, t * 2 + i, 'rgba(255,240,200,.28)', 14); ctx.restore();
      if (i % 2) chocoBar(0, 20, .76, .2, 'SNICKERS'); else marsPlanet(0, 0, 130, t, {});
    });
  }
}
