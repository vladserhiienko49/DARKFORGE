// 23.100–30.719: куплет — бенкет у порту: злитки, десерт із діамантом, нафтові вершки
function ship(x, y, s, t, i) { at(x, y + Math.sin(t * 2.4 + i) * 9, s, Math.sin(t * 1.7 + i) * .025, () => { for (const [fx, fh] of [[-90, 110], [0, 130], [90, 100]]) { rect(fx - 24, -40 - fh, 48, fh, GOLD, 6); rect(fx - 24, -40 - fh, 48, 30, INK, 4); smoke(fx, -56 - fh, t + i + fx, .7, CREAM, 3); } rect(-190, -52, 380, 52, CREAM, 7, 10); for (let k = 0; k < 11; k++) ell(-160 + k * 32, -26, 8, 8, NAVY, 0); path('M-260,0 L260,0 L200,90 L-220,90Z', lg(0, 0, 0, 90, '#453658', NAVY), 9); line('M-236,42 H232', 14, RED); }); }
function harbor(t, u) {
  skyBg('#14586a', '#3fa89a', '#f6cf7a', '#f39a52'); burst(540, 700, t * .06); halftone(-500, -400, 2100, 2700);
  for (let i = 0; i < 6; i++) cloud(((rand(i) * 1600 + u * (18 + i * 5)) % 1600) - 260, 130 + rand(i + 4) * 620, .6 + rand(i) * .5);
  circus(t, { seed: 6, n: 7, y0: 130, y1: 1150, s: .44, speed: 1.2 });
  plane(((u * 230) % 1800) - 300, 250, .7, .1); plane(1400 - ((u * 170) % 1900), 520, .5, -.07, JADE); zeppelin(170 + u * 24, 640, .5, t);
  skyline(1330, t, u * 16, 23, '#8a4a68', '#7a4a78', 260, 640, 108);
  // статуя зі скарбничкою
  at(150, 1330, .8, 0, () => { rect(-70, -130, 140, 130, '#9a8a78', 7); path('M-60,-130 L-36,-380 L36,-380 L60,-130Z', JADE, 8); ell(0, -420, 40, 46, JADE, 7); for (let i = -3; i <= 3; i++) line(`M${i * 12},-456 L${i * 30},-510`, 9, JADE); line('M30,-350 L96,-470', 24, JADE); wpig(104, -510, .42, t); });
  rect(-500, 1320, 2100, 900, lg(0, 1320, 0, 1920, '#2b7f8a', '#163c52'), 9);
  for (let r = 0; r < 9; r++) for (let c = -2; c < 9; c++) { const x = c * 170 + (r % 2) * 85 + Math.sin(t * 2 + r) * 22, y = 1370 + r * 74; line(`M${x},${y} q42,${-22 - r * 2} 84,0`, 6, r % 3 ? 'rgba(243,228,196,.55)' : GOLD); }
  ship(220 + u * 26, 1420, .6, t, 0); ship(980 - u * 34, 1600, .85, t, 2);
}
function banquet(t, k) {
  at(0, lerp(700, 0, k), 1, 0, () => {
    path('M-200,1440 H1280 L1380,1620 H-300Z', CREAM, 10); rect(-300, 1610, 1680, 500, lg(0, 1610, 0, 1900, RED, DRED), 10);
    for (let x = -260; x < 1360; x += 120) path(`M${x},1610 q60,90 120,0Z`, CREAM, 6);
    for (const [x, s] of [[90, 1], [970, 1], [330, .75], [760, .75]]) { ell(x, 1540, 130 * s, 40 * s, '#fff', 7); ell(x, 1540, 84 * s, 24 * s, null, 4); }
    for (const s of [-1, 1]) { line(`M${540 + s * 330},1500 v110`, 14, STEEL); line(`M${540 + s * 360},1470 v70`, 8, BRASS); path(`M${540 + s * 360},1420 q18,30 0,48 q-18,-18 0,-48Z`, '#ff9a3a', 4); }
  });
}
function s4(t, t0, t1) {
  const u = t - t0;
  const gulp = t >= word(0, 1)[0] && t < word(0, 1)[0] + .5;
  const shot = t < 26.5 ? 0 : t < 28.75 ? 1 : 2;
  const z = shot === 0 ? lerp(1.02, 1.12, eio(seg(t, t0, 26.5))) : shot === 1 ? lerp(1.1, 1.17, seg(t, 26.5, 28.75)) : lerp(1.06, 1.16, seg(t, 28.75, t1));
  const cy = shot === 0 ? 960 : shot === 1 ? 900 : 940, rot = [lerp(-.03, .02, seg(t, t0, 26.5)), .03, -.025][shot];
  const bars = word(0, 2)[0], bite = word(0, 3)[0], gem = word(1, 0)[0], oil = word(1, 2)[0], cream = word(1, 3)[0];
  const pour = eio(seg(t, oil, oil + .4));
  cam(540, cy, z * (1 + .014 * pulse(t)), rot, () => {
    cam(540, 960, 1.04, -rot * .8, () => harbor(t, u));
    const sway = Math.sin((t - DROP) / BAR * Math.PI);
    const bar = (x, y) => goldBar(x - 20, y - 70, 1.05, -.2 + .08 * Math.sin(t * 9));
    const hl = kp(t, [[22.9, { x: -330, y: 290, pose: 'point', rot: 1.3, flip: -1 }], [word(0, 1)[0], { x: -400, y: 130, pose: 'pinch', rot: .5 }], [word(0, 3)[0] - .5, { x: -450, y: 210, pose: 'open', rot: -.3 }],
      [gem, { x: -470, y: 250, pose: 'pinch', rot: .1, item: (x, y) => dessert(x, y - 160, .85, t) }]], -1);
    const hr = kp(t, [[t0, { x: 470, y: 200, pose: 'open', rot: .4 }], [bars, { x: 420, y: 100, pose: 'grip', rot: -.3, item: bar }], [bite + .45, { x: 360, y: 150, pose: 'grip', rot: -.7, item: bar }],
      [gem, { x: 480, y: 120, pose: 'point', rot: -.9 }], [oil, { x: 500, y: -60, pose: 'point', rot: -.7 }], [cream, { x: 480, y: 60, pose: 'thumb', rot: .1 }]], 1);
    pig(590 + sway * 24, 1860, 1.04, t, { walk: t * 6 });
    capital({ t, x: 540 + sway * 14, y: 880 + 10 * pulse(t), s: .84, hl, hr,
      mood: (t >= bars && t < gem) || (t >= gem && t < gem + .8) ? 'greed' : 'smug', lid: gulp ? .85 : t > cream ? .5 : .22,
      look: t < bars ? [0, 0] : t < gem ? [.9, .2] : t < oil ? [-.9, .2] : [.6, -.6], tilt: t < gem ? .07 * seg(t, bars, bars + .3) : t < oil ? -.08 : .06, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.4), spread: 20 * hit(t, gem, 3) });
    // струмінь нафтових вершків у десерт
    banquet(t, back(seg(t, word(0, 2)[0] - .45, word(0, 3)[0] + .1)));
    // крилатий глечик підлітає зліва й ллє нафтові вершки в десерт
    if (t > oil - .3) {
      const k = back(seg(t, oil - .3, oil + .1)), jx = lerp(-300, 190, k), jy = 470 + Math.sin(t * 8) * 10;
      const s2 = seg(t, oil + .15, oil + .4); if (s2 > 0) oilStream(jx + 60, jy + 76, jx - 45, lerp(jy + 80, 900, s2), t);
      for (const sd of [-1, 1]) wing(jx + sd * 30, jy - 60, .6, sd, Math.sin(t * 16) * .5);
      oilJug(jx, jy, 1.05, t, k);
    }
    // золоті злитки на тарілках і дощем
    if (t > bars) for (const [x, i] of [[90, 0], [970, 1], [330, 2], [760, 3]]) goldBar(x, lerp(-200, 1505, ein(seg(t, bars + i * .12, bars + .45 + i * .12))), .7 - (i > 1 ? .15 : 0), (i % 2 ? .1 : -.12));
    if (t > gem) for (let i = 0; i < 14; i++) sparkle(rand(i) * 1100 - 20, 200 + rand(i + 5) * 1200, 34 * (1 - seg(t, oil, oil + .5)), t, i);
    if (t > cream) boom(240, 860, t, cream, { kind: 'conf', n: 24, v: 500 });
    boom(90, 1500, t, bars + .45, { kind: 'coin', n: 14, v: 560 }); boom(990, 1500, t, bars + .8, { kind: 'coin', n: 14, v: 560 });
  });
}
