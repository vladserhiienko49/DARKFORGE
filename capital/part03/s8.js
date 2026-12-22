// Сцена 8 (188.6–196.0): оркестр завмирає, Міні-Капітал, монета -> корона.
// час оркестру сповільнюється сходинками на останніх ударах і зупиняється на 190.05
function warp(t) {
  let out = Math.min(t, 188.98);
  for (const [a, b, sp] of [[188.98, 189.41, .45], [189.41, 189.79, .2], [189.79, 190.05, .08]]) if (t > a) out += (Math.min(t, b) - a) * sp;
  return out;
}
let SNAP = null;   // знімок великого Капітала, який розлітається на уламки
function bigSnapshot() {
  if (SNAP) return SNAP;
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d'), old = ctx; ctx = g;
  const tt = 188.98;
  capital({ t: tt, ...BIG, arms: 0, ...lordArms(tt, 1), mood: 'smug', brow: 20, lid: .3, look: [0, .9] });
  ctx = old; return SNAP = c;
}
function vanishing(t) {
  const k = seg(t, 188.98, 190.45), img = bigSnapshot(), cx = 540, cy = 560;
  const n = 18;
  for (let i = 0; i < n; i++) {
    const a0 = i / n * 6.283, a1 = (i + 1) / n * 6.283, am = (a0 + a1) / 2;
    for (const [r0, r1, j] of [[0, 190, 0], [190, 900, 1]]) {
      const q = clamp(k * 1.5 - rand(i * 2 + j) * .4 - (j ? 0 : .3)), d = eout(q) * (90 + rand(i + j * 40) * 280);
      ctx.save(); ctx.globalAlpha = 1 - seg(q, .45, 1);
      ctx.translate(Math.cos(am) * d, Math.sin(am) * d - q * 110);
      const mr = (r0 + r1) / 2, px = cx + Math.cos(am) * mr, py = cy + Math.sin(am) * mr;
      ctx.translate(px, py); ctx.rotate((rand(i + 9 + j) - .5) * q * 1.6); ctx.translate(-px, -py);
      ctx.beginPath(); ctx.moveTo(cx + Math.cos(a0) * r0, cy + Math.sin(a0) * r0); ctx.lineTo(cx + Math.cos(a0) * r1, cy + Math.sin(a0) * r1); ctx.lineTo(cx + Math.cos(a1) * r1, cy + Math.sin(a1) * r1); ctx.lineTo(cx + Math.cos(a1) * r0, cy + Math.sin(a1) * r0); ctx.closePath();
      if (q > 0) { ctx.strokeStyle = 'rgba(28,18,16,.8)'; ctx.lineWidth = 7; ctx.stroke(); }
      ctx.clip(); ctx.drawImage(img, 0, 0); ctx.restore();
    }
  }
}
// усе, що зависло в повітрі
function hanging(tf, back4) {
  const L = [['coin', 90, 330, 1], ['pig', 190, 560, .42], ['plane', 930, 300, .5], ['house', 960, 640, .5], ['violin', 70, 820, .46], ['coin', 870, 470, .8], ['horn', 200, 200, .3], ['shard', 330, 420, 1], ['coin', 760, 180, .7], ['pig', 1000, 900, .34], ['house', 90, 1120, .4], ['shard', 760, 640, .9], ['coin', 200, 1000, .7], ['plane', 180, 90, .42], ['violin', 1010, 1150, .4], ['shard', 420, 150, .7], ['coin', 650, 330, .5], ['pig', 640, 110, .3]];
  L.forEach(([k, x, y, s], i) => {
    if (back4 !== (i % 3 === 0)) return;
    const yy = y + Math.sin(tf * 3 + i) * 26, r = tf * 1.4 + i * 2;
    if (k === 'coin') coin(x, yy, 46 * s, r, i * 1.3 + tf * 2);
    else if (k === 'pig') wpig(x, yy, s, tf, i, Math.sin(r) * .2);
    else if (k === 'plane') plane(x, yy, s, Math.sin(i) * .3, [RED, JADE, GOLD][i % 3]);
    else if (k === 'house') at(x, yy, s, Math.sin(r) * .5, () => { house(0, 70, 150, 130, '#c9485a', DRED); path('M-92,70 H92 L40,130 L-44,116Z', '#7a5a4a', 7); });
    else if (k === 'violin') at(x, yy, s * 1.6, Math.sin(r) * .8, () => { path('M-30,-6 C-60,-44 -4,-62 16,-34 C34,-58 92,-50 84,-6 C92,40 34,48 16,22 C-4,50 -60,34 -30,-6Z', '#b5561f', 7); line('M-20,-4 H150', 16, '#5a2f22'); });
    else if (k === 'horn') megaHorn(x, yy, s, tf, Math.sin(r) * 1.4, false);
    else at(x, yy, s, r, () => path('M-60,-30 L-6,-66 L58,-36 L64,30 L0,62 L-52,34Z', i % 2 ? '#d9704a' : SKIN, 8));
  });
}
const MINI_END = { x: 540, y: 820, s: .5 };
function coinPath(t) {   // монета: з руки вгору, падає на останньому акорді
  const x0 = MINI_END.x - 300 * MINI_END.s, y0 = MINI_END.y + 180 * MINI_END.s;
  if (t < 189.6) return [x0, y0, 0];
  if (t < 189.92) { const q = eout(seg(t, 189.6, 189.92)); return [lerp(x0, 540, q), lerp(y0, 300, q), 1]; }
  const q = ein(seg(t, 189.92, 190.2)); return [540, lerp(300, 960, q), 1];
}
function stage8(t) {
  const tf = warp(t), rise = eio(seg(t, 188.6, 189.15)), dim = seg(t, 188.98, 190.05);
  const zoom = ein(seg(t, 190.05, 190.5));
  const [px, py] = coinPath(Math.min(t, 190.05));
  let cx = 540, cy = lerp(900, 860, rise), z = lerp(.94, 1.1, eio(seg(t, 188.6, 190.0)));
  z *= 1 + .5 * zoom;
  cam(cx, cy, z, 0, () => {
    hall(tf, { crack: 1, rise: 1, clear: true, ot: tf, sky: () => hanging(tf, true), big: () => { if (t < 190.45) vanishing(t); }, extras: 1 });
    ctx.fillStyle = `rgba(30,26,80,${.46 * dim})`; ctx.fillRect(-900, -900, W + 1800, H + 1800);
    hanging(tf, false);
    ctx.save(); ctx.globalAlpha = .1 + .13 * dim; path(`M${MINI_END.x - 90},-200 H${MINI_END.x + 90} L${MINI_END.x + 290},1250 H${MINI_END.x - 290}Z`, '#fff6cc', 0); ctx.restore();
    glow(540, 860, 430, '255,240,190', .5 * dim);
    const pos = { x: 540, y: lerp(PODIUM_MINI.y, MINI_END.y, rise), s: lerp(PODIUM_MINI.s, MINI_END.s, rise) };
    podium3(540, pos.y + 712 * pos.s, tf);
    const fix = eio(seg(t, 188.98, 189.2)) * (1 - eio(seg(t, 189.32, 189.46))), take = eio(seg(t, 189.4, 189.55)), toss = seg(t, 189.6, 189.72);
    const armR = fix > 0 ? [lerp(290, 140, fix), lerp(240, -250, fix)] : [290 - 30 * toss, 330];
    const armL = take > 0 ? [lerp(-250, -300, take), lerp(430, 200, take) - 120 * Math.sin(toss * Math.PI)] : [-290, 260];
    miniCap(pos.x, pos.y, pos.s, tf, { armR, armL, poseR: fix > 0 ? 'pinch' : 'open', bendR: fix > 0 ? 1 : -1, poseL: toss > 0 ? 'open' : take > 0 ? 'pinch' : 'open',
      look: t > 189.6 && t < 190.0 ? [0, -1] : [0, 0], crownRot: fix * -.1 + (t < 189.2 ? .2 : 0), lid: .34, brow: 14, wink: eio(seg(t, 189.45, 189.55)) * (1 - seg(t, 189.62, 189.7)) });
    if (t >= 189.45 && t < 190.05) { const spin = t < 189.6 ? 0 : (tf - 188) * 0 + (t - 189.6) * 22; coin(px, t < 189.6 ? py - 70 * take : py, 44, 0, spin);
      if (t > 189.6) for (let i = 0; i < 4; i++) sparkle(px + Math.cos(i * 1.57 + t * 6) * 90, py + Math.sin(i * 1.57 + t * 6) * 90, 26, t, i); }
  });
  if (t >= 190.05) {   // падає на камеру, росте на весь екран
    const sx = W / 2 + (px - cx) * z, sy = H / 2 + (py - cy) * z, q = seg(t, 190.05, 190.5);
    const r = lerp(44 * z, 1250, Math.pow(q, 2.2)), x = lerp(sx, 540, eio(q)), y = lerp(sy, 960, eio(q));
    coin(x, y, r, Math.sin(q * 5) * .1 * (1 - q), 0);
  }
}
// корона на весь кадр
function crownEnd(t) {
  const g = seg(t, 190.5, 191.05), k = back(g), push = seg(t, 191.0, 195.6);
  ctx.fillStyle = rg(540, 760, 40, 1500, '#f6c25a', '#c8362c', '#3a0a18'); ctx.fillRect(0, 0, W, H);
  burst(540, 720, t * .12, 'rgba(255,235,170,.2)', 32); halftone(0, 0, W, H);
  for (let i = 0; i < 40; i++) { const q = frac(t * .12 + rand(i)); coin(rand(i + 3) * 1080, -80 + q * 2100, 18 + rand(i + 6) * 30, i, t * 2 + i); }
  const pull = eio(seg(t, 191.3, 192.6));
  const s = lerp(lerp(.25, 3.25, k), 1.36, pull) + .1 * push;
  glow(540, 800, 900, '255,240,180', .7 * (1 - .5 * push));
  at(540, lerp(lerp(960, 1760, eout(g)), 1500, pull) + 30 * push, s, Math.sin(t * 1.1) * .012, () => crown(t * .7, 4));
  // коштовності поблискують
  for (let i = 0; i < 16; i++) { const q = frac(t * .5 + rand(i)); if (q < .4 && g >= 1) sparkle(90 + rand(i + 2) * 900, 150 + rand(i + 8) * 1400, 70 * Math.sin(q / .4 * 3.14), t, i); }
  // тиша: у брамі корони з'являється Міні-Капітал, поправляє монокль і підморгує
  const open = eio(seg(t, 193.15, 193.55));
  if (open > 0) {
    const d = 'M390,1180 V950 C390,750 690,750 690,950 V1180Z';
    path(d, '#2a0f18', 16); ctx.save(); ctx.clip(new Path2D(d));
    glow(540, 980, 260, '255,220,140', .6);
    const up = back(seg(t, 193.55, 194.0)), mono = eio(seg(t, 194.05, 194.3)) * (1 - eio(seg(t, 194.55, 194.75))), wk = eio(seg(t, 194.72, 194.86)) * (1 - eio(seg(t, 195.12, 195.28)));
    miniCap(540, lerp(1500, 985, up), .6, t, { noLegs: true, look: [0, 0], lid: .34, wink: wk, brow: 14 * wk, armL: [-250, 420], armR: [lerp(260, 215, mono), lerp(420, -20, mono)], poseR: mono > 0 ? 'pinch' : 'grip', bendR: mono > 0 ? 1 : -1 });
    for (const sd of [-1, 1]) at(540 + sd * 150, 970, 1, 0, () => { ctx.scale(1 - .92 * open, 1); rect(sd > 0 ? -150 : 0, -250, 150, 480, lg(-150, 0, 150, 0, GOLD2, GOLDL, GOLD2), 10, 8); ell(sd > 0 ? -124 : 124, 0, 15, 15, RED, 6); });
    ctx.restore(); line(d, 34); line(d, 18, GOLD); line(d, 4, GOLDL);
    path('M360,1180 H720 L742,1232 H338Z', lg(338, 0, 742, 0, GOLD2, GOLDL, GOLD2), 10);
    if (t > 194.8) sparkle(400, 800, 50, t, 3);
  }
}
function a8(t) {
  if (t < 190.5) stage8(t); else crownEnd(t);
}
