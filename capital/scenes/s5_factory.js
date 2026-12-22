// 30.719–38.338: куплет — роги, стратосфера, окуляри, медалі, рулетки
function factory(t) {
  const q = beatPhase(t), u = t;
  ctx.fillStyle = lg(0, 0, 0, H, '#2b1d3a', '#6d2a35', '#3a1d22'); ctx.fillRect(-500, -600, W + 1000, H + 1200);
  for (let x = -480; x < 1600; x += 120) for (let y = -600; y < 2500; y += 80) { ctx.strokeStyle = 'rgba(243,228,196,.09)'; ctx.lineWidth = 4; ctx.strokeRect(x + ((y / 80) % 2 ? 60 : 0), y, 120, 80); }
  for (const [x, y, r, d, c] of [[60, 320, 170, 1, '#8a5a3a'], [330, 120, 110, -1, '#6d5573'], [1040, 520, 200, -1, '#8a5a3a'], [40, 1150, 120, 1, '#5b6870'], [900, 150, 90, 1, '#6d5573']]) gear(x, y, r, 14, d * (Math.floor(beatNo(t)) + eout(seg(q, 0, .35))) * .24 * 200 / r, c, 9);
  for (const d of ['M-400,620 H170 V760 H420', 'M1500,1060 H940 V900 H720']) { line(d, 74); line(d, 58, BRASS); line(d, 10, GOLDL); }
  gauge(170, 640, 74, .3 + .6 * pulse(t)); gauge(940, 990, 64, .5 + .4 * Math.sin(u * 5)); smoke(200, 500, t * 2, 1.3); smoke(930, 720, t * 1.7, 1.1);
  const step = Math.floor((t - DROP) / BEAT), move = eio(seg(q, .5, 1));
  rect(-500, 1760, 2100, 110, INK, 8, 55);
  for (let i = -3; i <= 3; i++) cow(540 + (i + move) * 420, 1650, .7, Math.sin(t * 6 + step - i) * .03, t);
}
function flames(t, k) {
  if (k <= 0) return;
  for (let i = 0; i < 13; i++) { const x = -40 + i * 98, h = (260 + 130 * Math.sin(t * 9 + i * 1.7)) * k; path(`M${x - 80},2050 C${x - 90},${1980 - h * .5} ${x + 10},${1950 - h * .6} ${x - 10},${1900 - h} C${x + 70},${1940 - h * .4} ${x + 100},${1990 - h * .3} ${x + 80},2050Z`, i % 2 ? '#ff8a2a' : RED, 8); path(`M${x - 36},2050 Q${x - 20},${1990 - h * .5} ${x},${1970 - h * .6} Q${x + 30},1990 ${x + 36},2050Z`, GOLDL, 0); }
}
function globe(x, y, r, rot) {
  ell(x, y, r, r, rg(x - r * .3, y - r * .3, r * .1, r * 1.3, '#7fd0e8', '#2b6a9a'), r > 500 ? 12 : 8);
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r - 4, 0, 7); ctx.clip();
  for (let i = 0; i < 9; i++) { const a = i * .7 + rot, d = .25 + .65 * rand(i), px = x + Math.sin(a) * r * d * 1.5, py = y - Math.cos(a) * r * d; at(px, py, r / 100, a, () => path('M-24,-6 C-20,-26 6,-24 14,-14 C34,-14 30,8 14,10 C12,28 -8,24 -10,12 C-28,14 -34,4 -24,-6Z', i % 3 ? '#6fae5a' : '#e3b56a', 3)); }
  ctx.restore();
}
function strato(t) {
  ctx.fillStyle = lg(0, -200, 0, 1900, '#05040f', '#161a52', '#2d5a9a', '#9fd8e8'); ctx.fillRect(-500, -600, W + 1000, H + 1200);
  for (let i = 0; i < 90; i++) star(rand(i) * 1600 - 260, rand(i + 50) * 1700 - 400, 5 + 9 * Math.abs(Math.sin(t * 3 + i)), CREAM, t + i, 4);
  ell(930, 330, 110, 110, '#f3e4c4', 8); for (const [dx, dy, r] of [[-30, -20, 22], [34, 30, 30], [20, -50, 14]]) ell(930 + dx, 330 + dy, r, r, '#d9c9a6', 4);
  circus(t, { seed: 2, n: 6, y0: 80, y1: 1200, s: .4, speed: 1.3, tumble: true });
  at(((t * 110) % 1700) - 300, 560, .8, Math.sin(t) * .2, () => { rect(-40, -30, 80, 60, BRASS, 7, 10); for (const s of [-1, 1]) { rect(s * 110 - 60, -24, 120, 48, '#48bddb', 6); line(`M${s * 110 - 20},-24 v48 M${s * 110 + 20},-24 v48`, 4); line(`M${s * 40},0 h${s * 12}`, 10); } line('M0,-30 v-50', 6); ell(0, -86, 11, 11, RED, 4); });
  ell(540, 3150, 1590, 1590, 'rgba(160,230,255,.35)', 0); globe(540, 3150, 1530, t * .05);
  for (let i = 0; i < 7; i++) cloud(((rand(i) * 1700 + t * (40 + i * 8)) % 1700) - 300, 1680 + rand(i + 3) * 260, .7 + rand(i) * .5);
}
function bower(x, y, s, bow) { at(x, y, s, 0, () => { line('M-24,80 v70 M24,80 v70', 24); at(0, 80, 1, bow, () => { rect(-48, -150, 96, 150, NAVY, 7, 24); path('M-12,-146 L0,-80 L12,-146Z', CREAM, 4); ell(0, -188, 42, 46, SKIN, 7); rect(-40, -282, 80, 62, '#2b2233', 7, 6); rect(-60, -230, 120, 16, '#2b2233', 6); line('M-26,-190 q12,8 22,0 M4,-190 q12,8 22,0', 4); }); }); }
function s5(t, t0, t1) {
  const vel = word(2, 2)[0], owner = word(2, 3)[0], stratoW = word(2, 4)[0], me = word(3, 0)[0], unreal = word(3, 1)[0], cool = word(3, 2)[0], my = word(3, 3)[0], resp = word(3, 4)[0], noM = word(3, 5)[0];
  const up = eio(seg(t, owner - .1, owner + .55));
  const z = t < owner ? lerp(1.0, 1.16, eio(seg(t, t0, vel + .4))) : t < cool - .15 ? lerp(1.25, .9, eio(seg(t, owner, stratoW + .7))) : t < resp ? lerp(1.3, 1.22, seg(t, cool, resp)) : lerp(1.02, .94, eio(seg(t, resp, t1)));
  const cy = t < owner ? 880 : t < cool - .15 ? lerp(880, 980, up) : t < resp ? 800 : 960;
  cam(540, cy, z * (1 + .016 * pulse(t)), t < owner ? .03 * Math.sin(t * 2) : .045 * Math.sin((t - DROP) / BAR * Math.PI), () => {
    if (up > 0) strato(t);
    if (up < 1) { ctx.save(); ctx.translate(0, up * 2700); factory(t); ctx.restore(); }
    // червоне марево на «Вельзевул»
    const hell = seg(t, vel, vel + .15) * (1 - up);
    if (hell > 0) { burst(540, 800, t * .5, `rgba(255,70,30,${.3 * hell})`, 26); flames(t, back(hell)); }
    if (t > unreal && t < resp) burst(540, 830, -t * .9, `rgba(${Math.floor(128 + 127 * Math.sin(t * 7))},120,230,.28)`, 22);
    if (t > noM) { const k = eout(seg(t, noM, noM + .45));
      for (let i = 0; i < 6; i++) { const y = 150 + i * 260, dir = i % 2 ? -1 : 1, x0 = dir > 0 ? -300 : 1380; at(x0, y, 1, dir * (i % 3 - 1) * .22, () => { const L = dir * 1800 * k; rect(Math.min(0, L), -34, Math.abs(L), 68, GOLDL, 7); for (let j = 1; j * 36 < Math.abs(L); j++) line(`M${dir * j * 36},-34 v${j % 5 ? 22 : 40}`, 5); gear(L, 0, 52, 10, t * 9 * dir, BRASS, 5); }); } }
    const shade = seg(t, cool - .2, cool + .08);
    const hl = kp(t, [[t0, { x: -300, y: 360, pose: 'point', rot: 1.5, flip: -1 }], [vel, { x: -500, y: -60, pose: 'open', rot: -.7 }], [stratoW, { x: -540, y: -40, pose: 'open', rot: -1.3 }],
      [me, { x: -300, y: 340, pose: 'point', rot: 1.4, flip: -1 }], [unreal, { x: -500, y: 40, pose: 'open', rot: -.5 }], [cool, { x: -460, y: 100, pose: 'thumb', rot: -.2, flip: -1 }], [my, { x: -300, y: 340, pose: 'point', rot: 1.4, flip: -1 }], [resp, { x: -480, y: 110, pose: 'thumb', rot: -.1, flip: -1 }], [noM, { x: -540, y: -40, pose: 'open', rot: -1.1 }]], -1);
    const hr = kp(t, [[t0, { x: 450, y: 260, pose: 'fist', rot: .2 }], [vel, { x: 500, y: -60, pose: 'open', rot: .7 }], [owner, { x: 440, y: 90, pose: 'grip', rot: .3, item: (x, y) => globe(x, y - 130, 125, t * 1.6) }],
      [me, { x: 470, y: 200, pose: 'fist', rot: .2 }], [unreal, { x: 500, y: 40, pose: 'open', rot: .5 }], [cool, { x: 460, y: 100, pose: 'point', rot: .5 }], [resp, { x: 480, y: 110, pose: 'thumb', rot: .1, flip: 1 }], [noM, { x: 540, y: -40, pose: 'open', rot: 1.1 }]], 1);
    const wob = t > unreal && t < cool ? Math.sin(t * 16) : 0;
    capital({ t, x: 540 + wob * 16, y: 870 - 60 * Math.sin(up * Math.PI) + Math.sin(t * 2.6) * 14 * up, s: .8, hl, hr, horns: back(seg(t, vel, vel + .3)) * (1 - seg(t, me - .2, me)), shades: eout(shade), rot: wob * .05,
      mood: t >= vel - .1 && t < owner ? 'angry' : t >= owner && t < me ? 'greed' : 'smug', brow: 14 * pulse(t, 5) + (t >= resp && t < noM ? 18 : 0), lid: t >= me && t < unreal ? .45 : .22,
      tilt: t >= my && t < noM ? .12 * Math.sin((t - my) * 9) : .05 * Math.sin((t - DROP) / BEAT * Math.PI), spread: 34 * Math.abs(wob) + 20 * hit(t, vel, 3), pull: barPulse(t, 2), reelSpin: barPulse(t, 1.2), sy: 1 + .03 * pulse(t) });
    // «мой респект»: натовп у циліндрах вклоняється, медалі
    if (t > my - .2) { const rise = back(seg(t, my - .2, resp + .2)); for (let i = 0; i < 6; i++) { const x = [70, 230, 390, 690, 850, 1010][i]; bower(x, lerp(2300, 1720 + (i % 2) * 60, rise), .8, (x < 540 ? 1 : -1) * .7 * eio(seg(t, resp + i * .03, resp + .3 + i * .03))); } }
    if (t > resp) for (let i = 0; i < 5; i++) { const k = back(seg(t, resp + i * .07, resp + .25 + i * .07)); at(540 - 176 + i * 88, 1215 + (i % 2) * 34, k, Math.sin(t * 6 + i) * .15, () => { path('M-20,-64 H20 L12,-12 H-12Z', [RED, JADE, PINK, '#5b6fc0', RED][i], 5); star(0, 16, 36, GOLD, 0, 5); }); }
    // «без меры»: рулетки тікають за край, стрілки зашкалюють
    if (t > noM) {
      for (const [x, y, i] of [[150, 270, 0], [930, 270, 1], [110, 1420, 2], [970, 1420, 3]]) at(x, y, back(seg(t, noM + i * .05, noM + .25 + i * .05)), Math.sin(t * 40 + i) * .08, () => { gauge(0, 0, 96, (t * 5 + i * .3) % 1.4); }); }
    boom(540, 1900, t, vel, { kind: 'mix', n: 30, v: 1200 }); boom(540, 1900, t, owner, { kind: 'gear', n: 24, v: 1300 });
    boom(100, 1300, t, resp, { kind: 'conf', n: 30, v: 800 }); boom(980, 1300, t, resp, { kind: 'conf', n: 30, v: 800 });
  });
}
