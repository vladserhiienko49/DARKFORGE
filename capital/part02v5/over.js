// PART 02 v5: тільки два стики. Завантажується після part02/*.js і перед part02/timeline.js.
// 1) Вхід: камера пролітає в отвір свинки з останнього кадру PART 01 (без чорного кадру).
function insidePig(t) {
  const u = seg(t, 68.8, 70.72), fly = u * 1.3 + u * u, cy = lerp(962, 900, eio(seg(t, 69.0, 69.8)));
  ctx.fillStyle = rg(540, cy, 40, 1400, '#ffe9b0', '#e08a6a', '#8a2f4a', '#24101c'); ctx.fillRect(0, 0, W, H);
  cam(540, 960, 1, .5 * eio(u) - .12 * eio(seg(t, 69.0, 69.7)), () => {
    burst(540, cy, t * .5, 'rgba(255,230,170,.16)', 24);
    const N = 7, rings = Array.from({ length: N }, (_, i) => [i, ((i / N - fly) % 1 + 1) % 1]).sort((a, b) => b[1] - a[1]);
    let shown = false;
    const face = () => { shown = true; const s = .13 + .5 * ein(u); glow(540, cy, 900 * s, '255,240,190', .8); capital({ t, x: 540, y: cy, s, arms: 0, body: false, build: 4, mood: 'greed', brow: 14, look: [Math.sin(t * 5) * .5, 0] }); };
    for (const [i, d] of rings) {
      if (!shown && d < .45) face();
      ctx.save(); ctx.globalAlpha = clamp((1 - d) * 3); at(540, cy, .075 / (d + .045) + .02, i * .09 * (i % 2 ? 1 : -1), () => gearRing(i, t, d)); ctx.restore();
    }
    if (!shown) face();
    // горловина отвору: порцелянові кільця тієї ж форми, що й щілина, пролітають повз камеру
    for (let j = 2; j >= 0; j--) {
      const k = seg(t, 68.85 + j * .2, 69.75 + j * .2); if (k <= 0 || k >= 1) continue;
      const sc = .2 * Math.pow(34, k), hw = 430 * sc, hh = lerp(140, 520, eio(k)) * sc;   // щілина на льоту розкривається в горловину
      ctx.save(); ctx.globalAlpha = clamp(k * 5) * clamp((1 - k) * 2.5);
      ctx.beginPath(); ctx.roundRect(540 - hw, cy - hh, hw * 2, hh * 2, Math.min(hw, hh));
      ctx.lineWidth = 34 + 26 * k; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 20 + 20 * k; ctx.strokeStyle = '#b9566c'; ctx.stroke(); ctx.lineWidth = 6; ctx.strokeStyle = '#f7b3bf'; ctx.stroke();
      ctx.restore();
    }
    lensCoins(t, 69.45, 22, 540, cy, .75, 99);
  });
}
function p1(t) {
  const u = seg(t, 68.8, 69.45), z = 1 + 10 * Math.pow(u, 1.8), open = eio(seg(t, 68.8, 69.1));
  if (t >= 69.45) { insidePig(t); return; }
  ctx.save(); ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-540, -960); s9(t, barT(28), 68.8); ctx.restore();
  const hw = lerp(200, 500, open) * z, hh = lerp(90, 270, eio(seg(t, 68.93, 69.3))) * open * z;   // отвір обганяє чорний край
  if (hh < 1) return;
  const slot = () => { ctx.beginPath(); ctx.roundRect(540 - hw, 962 - hh, hw * 2, hh * 2, Math.min(hh, 90 * z)); };
  ctx.save(); slot(); ctx.clip(); insidePig(t); ctx.restore();
  slot(); ctx.lineWidth = Math.min(80, 24 * z); ctx.strokeStyle = INK; ctx.stroke();
  ctx.lineWidth = Math.min(30, 8 * z); ctx.strokeStyle = '#e98c9c'; ctx.stroke();
}

// 2) Вихід: молоток не ховається в чорний кадр, а доходить рівно до положення, з якого починається PART 03 (131.00).
BEATS.push([130.70, .6]);
function p16(t) {
  const pullK = eout(seg(t, 128.7, 129.14)), push = eio(seg(t, 129.6, 130.7));
  const fall = .8 * ein(seg(t, 130.36, 130.70)) + .06 * eio(seg(t, 130.70, 131.0)), q = fall / .86;
  const z = lerp(8, 1, pullK) * (1 + .34 * push);
  cam(lerp(HOLE16[0], lerp(540, 650, push), pullK), lerp(HOLE16[1], lerp(960, 1030, push), pullK), z, -.02 * push, () => {
    room(t);
    const lift = back(seg(t, 129.45, 129.95));
    const wx = 400, wy = 700, ws = .6, L = 250;
    const W1 = [lerp(730, 690, lift), lerp(820, 700, lift)];
    const wr = [lerp(W1[0], 802, fall), lerp(W1[1], 985, fall)];
    const loc = [(wr[0] - wx) / ws, (wr[1] - wy) / ws];
    const sh = [232, 390], dx = loc[0] - sh[0], dy = loc[1] - sh[1], d = Math.hypot(dx, dy), h = Math.sqrt(Math.max(0, L * L - d * d / 4));
    const elbow = [sh[0] + dx / 2 + dy / d * h, sh[1] + dy / 2 - dx / d * h];
    const fa = Math.atan2(loc[1] - elbow[1], loc[0] - elbow[0]), G = [wr[0] + Math.cos(fa) * 48 * ws, wr[1] + Math.sin(fa) * 48 * ws];
    const rot = lerp(lerp(.9, .42, lift), -1.72, fall);
    at(wx, wy, 1, 0, () => worker({ t, x: 0, y: 0, s: ws, look: [.55, .75], mouth: 'grin', open: lerp(.25, .55, q), brow: 10 - 30 * lift, lid: .25 * lift,
      tilt: lerp(-.04, .04, q), arms: [{ h: [-330, 640], pose: 'fist' }, { h: loc, pose: 'grip', bend: -1, len: L }] }));
    path('M-200,1290 H1300 L1360,1360 H-260Z', '#8a5a30', 11); rect(-260, 1358, 1620, 70, '#6b4a33', 11);
    for (const x of [60, 960]) rect(x, 1424, 80, 500, '#5a2f22', 10);
    for (let i = 0; i < 6; i++) coin(120 + i * 62, 1316 + (i % 2) * 14, 24, 0, .5 + i);
    ell(PIG16.x, 1310, 270, 30, 'rgba(0,0,0,.3)', 0);
    porcPig(PIG16.x, PIG16.y, PIG16.s, { rot: Math.sin(t * 50) * .012 });
    insideHole(t, HOLE16[0], HOLE16[1], 76);
    const give = eout(seg(t, 129.25, 129.6));
    hammer(lerp(1200, 885, give), 1230, 1.06, lerp(.5, -.1, give));
    cat(lerp(1220, 935, give), 1190, .72, t * 3);
    hammer(G[0], G[1], .82, rot);
    hand(G[0], G[1], .8, rot + 1.57, 'grip', -1, t, { col: SKIN, cuff: false, ring: false });
    const tr = 1 - seg(t, 130.70, 130.86);
    if (fall > .4 && tr > 0) for (let i = 0; i < 5; i++) { const a = rot - .12 - i * .11; ctx.save(); ctx.globalAlpha = (.35 - i * .06) * tr; line(`M${G[0] + Math.sin(a) * 270},${G[1] - Math.cos(a) * 270} L${G[0] + Math.sin(a - .14) * 270},${G[1] - Math.cos(a - .14) * 270}`, 30, CREAM); ctx.restore(); }
  });
  if (t < 128.84) shade(1 - seg(t, 128.7, 128.84), '28,18,16');
}
