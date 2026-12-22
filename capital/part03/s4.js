// Сцена 4 (152.2–156.1): «Моё лицо — Мадонна, внутри из тухлых груш».
function theatre(t) {
  skyBg('#1a0a20', '#4a1438', '#8e1f3a', '#c8602c'); burst(540, 700, t * .08, 'rgba(255,220,170,.13)', 30); halftone(-600, -600, 2300, 3100);
  for (let i = 0; i < 26; i++) sparkle(rand(i + 30) * 1100, 80 + rand(i + 2) * 1100, 20 + rand(i) * 22, t, i);
  // золота овальна рама
  ell(540, 720, 450, 590, null, 74); ctx.strokeStyle = GOLD2; ctx.lineWidth = 58; ctx.stroke(); ell(540, 720, 450, 590, null, 8); ctx.strokeStyle = GOLDL; ctx.stroke();
  for (let i = 0; i < 40; i++) { const a = i * .157; ell(540 + Math.cos(a) * 450, 720 + Math.sin(a) * 590, 17, 17, (Math.floor(t * 9) + i) % 3 ? '#fff6cc' : '#8a5a30', 5); }
  for (const sd of [-1, 1]) {   // завіси
    const x = 540 + sd * 640, w = Math.sin(t * 2 + sd) * 16;
    path(`M${x},-300 H${540 + sd * 420} C${540 + sd * (470) + w},300 ${540 + sd * 520 - w},800 ${540 + sd * 440},1150 C${540 + sd * 560},1400 ${540 + sd * 520},1700 ${540 + sd * 500},2100 H${x}Z`, lg(540 + sd * 420, 0, x, 0, '#c8362c', '#8e1f1d'), 10);
    for (let i = 0; i < 4; i++) line(`M${540 + sd * (470 + i * 46)},-200 C${540 + sd * (500 + i * 40)},500 ${540 + sd * (540 + i * 34)},900 ${540 + sd * (500 + i * 40)},1100`, 7, '#6d1626');
    at(540 + sd * 450, 1120, 1, sd * .3, () => { rect(-60, -24, 120, 48, GOLD, 8, 20); line('M0,20 q20,80 -10,150', 16, GOLD); });
  }
  path('M-300,1560 H1400 V2200 H-300Z', '#5a2f22', 10); for (let i = 0; i < 9; i++) { const x = i * 135; ell(x, 1572, 40, 22, '#fffbe6', 7); ctx.save(); ctx.globalAlpha = .16 + .1 * pulse(t); path(`M${x - 40},1560 L${x - 150},900 H${x + 150} L${x + 40},1560Z`, '#fff6cc', 0); ctx.restore(); }
}
// глядачі й капельдинери з обох боків
function audience(t, gross) {
  for (let i = 0; i < 12; i++) {
    const x = i < 6 ? -20 + i * 84 : 680 + (i - 6) * 84, y = 1870 + (i % 3) * 50, j = -24 * Math.abs(Math.sin(t * (gross ? 12 : 6) + i));
    courtier(x, y + j, .44, i % 5, t, { i: i + 1, happy: !gross, sad: gross, tongue: gross && i % 3 === 0, look: i < 6 ? 1 : -1 });
  }
}
function a4(t) {
  const d = back(seg(t, 152.2, 152.55)), open = back(seg(t, 154.62, 154.98)), press = eio(seg(t, 155.25, 155.5)), gross = t > 154.62;
  const [cx, cy, z, rot] = shots(t, [[152.2, 540, 720, 1.34, .04, .02], [153.31, 540, 800, 1.04, -.03], [154.23, 560, 690, 1.34, .05], [154.64, 540, 800, .94, -.04], [155.4, 620, 1000, 1.14, .04], [155.9, 540, 820, .98, 0]], .22);
  cam(cx, cy, z, rot, () => {
    theatre(t);
    gags(t, { seed: 23, n: 6, s: .4, kinds: ['pianoFly', 'clockHeart', 'juggler', 'chuteMan'], y0: 250, y1: 1300, top: 90 });
    audience(t, gross);
    const c = { x: 540, y: 750 - 6 * pulse(t), s: .72 };
    const spread = -246 * d * (1 - eio(seg(t, 154.98, 155.2)));
    divaBack(c, d, t);
    const mirror = (x, y) => at(x, y - 190, 1, -.3, () => { line('M0,70 V190', 30); line('M0,70 V190', 16, GOLD); ell(0, 0, 86, 100, GOLD, 9); ell(0, 0, 66, 80, lg(-60, -80, 60, 80, '#fff', '#9fdcea', '#5f9ac0'), 6); line('M-36,-30 q20,-30 48,-36', 9, '#fff'); });
    const hl = press > 0 ? { x: lerp(-460, -326, press), y: lerp(200, -96, press), pose: 'open', rot: lerp(-.5, .55, press), s: 1.35 } : { x: -440, y: 220, pose: 'grip', rot: -.3, s: 1.3, item: mirror };
    const hr = press > 0 ? { x: lerp(440, 326, press), y: lerp(230, -96, press), pose: 'open', rot: lerp(.5, -.55, press), s: 1.35 } : { x: 420 - 30 * Math.sin(t * 5), y: 230, pose: 'pinch', rot: -.6, s: 1.3 };
    const o = { t, ...c, arms: 0, hl, hr, spread, mood: gross ? 'smug' : 'smug', fear: gross, lid: gross ? 0 : .5, brow: gross ? 34 : 4, look: gross ? [Math.sin(t * 9) * .7, -.8] : [Math.sin(t * 2) * .5, 0],
      wink: eio(seg(t, 153.62, 153.76)) * (1 - seg(t, 154.0, 154.12)), winkSide: -1, build: 0 };
    const pile = tt => { for (let i = 0; i < 9; i++) pear(-150 + i * 38, -130 - 30 * ((i * 7) % 3) - 40 * Math.abs(Math.sin(tt * 9 + i)), .42, tt, i, { rot: Math.sin(tt * 7 + i) * .4, face: i % 2 === 0, worm: i % 4 === 1 }); };
    LIP = d > .4 ? '#e0245a' : null;
    if (open > 0) capitalOpen(o, open, pile, { crown: false, blond: true, rot: .55, lift: 300 }); else capital({ ...o, build: 4 * (1 - seg(t, 152.2, 152.35)) });
    LIP = null;
    divaFront(c, d, t, open > 0);
    faceCracks(c, t, seg(t, 154.21, 154.62));
    if (t > 154.21 && t < 154.62) for (const [dx, dy, i] of [[-120, -90, 1], [130, 40, 2], [10, -180, 3]]) sparkle(c.x + dx * c.s, c.y + dy * c.s, 36, t, i);
    // груші вилазять і падають
    if (gross) {
      const [hx, hy] = CP(c, 0, -150);
      for (let i = 0; i < 16; i++) {
        const t0 = 154.7 + i * .085, u = t - t0; if (u < 0 || u > 1.5) continue;
        const sd = i % 2 ? 1 : -1, vx = sd * (230 + rand(i) * 420), x = hx + vx * u, y = hy - (900 + rand(i + 4) * 300) * u + 1500 * u * u;
        pear(x, y, .34 + rand(i + 7) * .2, t, i, { rot: u * sd * 5, face: i % 3 !== 2, worm: i % 3 === 0 });
      }
      for (const sd of [-1, 1]) if (t > 155.05) for (let k = 0; k < 3; k++) pear(c.x + sd * (268 + k * 22) * c.s, c.y + (-190 + k * 46) * c.s - 14 * Math.abs(Math.sin(t * 8 + k)), .3 - k * .03, t, k + sd + 2, { rot: sd * (.5 + k * .3), worm: k === 1 });
      pulp(hx, hy, t, 154.66, 24, 900); pulp(hx - 160, hy + 60, t, 155.1, 12); pulp(hx + 170, hy + 40, t, 155.45, 12);
    }
    // одна груша випадає й співає «груш»
    const u = seg(t, 154.86, 155.34);
    if (u > 0) {
      const [hx, hy] = CP(c, 40, -150), x = lerp(hx, 790, u), y = lerp(hy, 1270, u) - 380 * Math.sin(u * Math.PI);
      const v = singAt(t);
      if (u >= 1) { ell(x, y + 170, 190, 34, 'rgba(120,120,40,.55)', 0); }
      pear(x, y - (u >= 1 ? 14 * pulse(t) : 0), lerp(.4, 1.3, eout(u)), t, 1, { rot: (1 - u) * 6 + (u >= 1 ? Math.sin(t * 7) * .08 : 0), open: u >= 1 ? v : .4 });
      if (u >= 1) for (let n = 0; n < 3; n++) { const q = frac(t * 1.6 + n / 3); at(x + 150 + q * 70, y - 60 - q * 190, 1, .2, () => { ell(0, 0, 17, 13, CREAM, 5, -.4); line('M15,-2 v-46 q18,4 22,22', 7, CREAM); }); }
    }
  });
}
