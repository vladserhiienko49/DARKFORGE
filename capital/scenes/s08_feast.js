// Сцена 8: split — бенкет угорі / порожня тарілка внизу; крихта летить донизу
function candle(x, y, t) {
  rect(x - 16, y - 120, 32, 120, CREAM, 5);
  at(x, y - 128, 1 + .15 * Math.sin(t * 23 + x), Math.sin(t * 17 + x) * .12, () => path('M0,0 C-30,-20 -6,-55 0,-76 C14,-50 32,-18 0,0Z', YEL, 5));
}
function feastTop(t, t0) {
  const p = pulse(t), bite = Math.abs(Math.sin((t - DROP) / BEAT * Math.PI));
  const z = 1.04 + .08 * seg(t, t0, t0 + 2 * BAR) + .015 * p;
  at(540, 520, z, 0, () => {
    ctx.translate(-540, -520);
    rays(540, 430, '#7a1f2a', '#5f1620', -t * .15, 22);
    for (let i = 0; i < 11; i++) { const x = i * 110 - 10; line(`M${x},40 Q${x + 55},110 ${x + 110},40`, 5); ell(x + 55, 92, 17, 21, (i + beatNo(t)) % 2 ? YEL : CREAM, 5); }
    const b = beatNo(t) % 2;
    tycoon({ t, x: 540, y: 420 + 16 * p, s: .8, tilt: (b ? .06 : -.04), squash: .05 * p, mouth: 'chew', open: bite, lid: b ? 1 : .35, brow: 14 * p, stache: 26 * bite, hat: 12 * p, cigar: false, bow: .1 * p });
    rect(-100, 800, 1280, 400, CREAM, 9); for (let x = -60; x < 1140; x += 90) { ctx.fillStyle = '#d9574a'; ctx.fillRect(x, 806, 42, 390); }
    const j = -18 * p;
    // індичка
    at(250, 800 + j, 1, -.03, () => { ell(0, 0, 170, 36, '#d8d0c0', 7); path('M-130,-10 C-140,-150 120,-170 135,-30 C110,10 -90,20 -130,-10Z', '#b5651f', 8); ell(-105, -105, 26, 26, CREAM, 6); line('M-90,-95 L-50,-60', 26, '#b5651f'); line('M-30,-110 q60,-15 100,35', 8, '#e39a4a'); });
    at(850, 800 + j * .6, 1, .02, () => { ell(0, 0, 130, 28, '#d8d0c0', 7); rect(-95, -90, 190, 90, '#f2a9a0', 7, 14); rect(-70, -165, 140, 80, CREAM, 7, 14); ell(0, -180, 22, 22, RED, 6); });
    candle(90, 790, t); candle(1000, 790, t);
    // келих і ніжка в руках
    const gx = 800, gy = 620 - 110 * Math.max(0, Math.sin((t - DROP) / BAR * Math.PI * 2));
    hose(820, 640, 1040, 800, gx + 20, gy + 70, 90, NAVY);
    at(gx, gy, 1, -.2 + .1 * Math.sin(t * 6), () => {
      line('M0,30 V125 M-34,128 H34', 11);
      path('M-36,-125 L36,-125 Q44,20 0,34 Q-44,20 -36,-125Z', '#fff6e0', 7);
      path('M-33,-80 L33,-80 Q36,14 0,25 Q-36,14 -33,-80Z', '#f7c948', 0);
      for (let i = 0; i < 5; i++) ell(-16 + i * 8, 10 - ((t * 90 + i * 19) % 82), 3.5, 3.5, '#fff6e0', 0);
      line('M-22,-112 q-4,50 4,90', 6, '#ffffff');
    });
    glove(gx - 5, gy + 75, .8, 1.5);
    const lx = 355 + 40 * bite, ly = 690 - 130 * bite;
    hose(260, 640, 60, 820, lx - 40, ly + 40, 90, NAVY);
    at(lx, ly, 1, -.6 + .25 * bite, () => { line('M-40,0 H-110', 30, CREAM); line('M-40,0 H-110', 4); ell(20, 0, 85, 62, '#b5651f', 8); line('M10,-30 q40,0 50,28', 7, '#e39a4a'); });
    glove(lx - 70, ly + 6, .7, -1.3);
    for (let i = 0; i < 14; i++) { const k = ((t - DROP) / BEAT + i / 14) % 1; ell(480 + (rand(i) - .5) * 380 * k, 520 + 260 * k * k - 90 * k, 9 * (1 - k), 9 * (1 - k), '#d9a066', 3); }
  });
}
function feastBottom(t, t0, land) {
  const p = pulse(t), k = seg(t, t0, land);
  const got = t >= land;
  const z = got ? 1.2 + .25 * eout(seg(t, land, land + .35)) + .02 * p : 1.0 + .12 * k;
  const sh = hit(t, land, 6) * 22;
  at(540 + Math.sin(t * 90) * sh, 1500, z, 0, () => {
    ctx.translate(-540, got ? -1470 : -1500);
    ctx.fillStyle = '#33505c'; ctx.fillRect(-300, 700, 1700, 1500); halftone(-300, 700, 1700, 1500);
    for (let y = 900; y < 1700; y += 130) line(`M-100,${y} H1200`, 4, '#274049');
    // лампочка, що гойдається
    const a = .28 * Math.sin((t - DROP) / BAR * Math.PI * 2);
    at(210, 850, 1, a, () => { line('M0,-100 V210', 7); ctx.save(); ctx.globalAlpha = .17 + .05 * p; ctx.fillStyle = YEL; ctx.beginPath(); ctx.moveTo(0, 240); ctx.lineTo(-330, 900); ctx.lineTo(330, 900); ctx.fill(); ctx.restore(); ell(0, 250, 42, 52, YEL, 7); rect(-24, 182, 48, 30, '#777', 6); });
    const growl = Math.max(0, Math.sin((t - DROP) / BAR * Math.PI * 4)) * (got ? 0 : 1);
    const lookUp = seg(t, land - BEAT * 2, land - BEAT);
    worker({
      t, x: 590 + Math.sin(t * 40) * 5 * growl, y: 1340 + 8 * p, s: .82,
      tilt: got ? 0 : .07 * Math.sin((t - DROP) / BAR * Math.PI) - .05,
      squash: .03 * p + .08 * hit(t, land, 8), mouth: got ? 'o' : 'sad', open: got ? eout(seg(t, land, land + .2)) : growl,
      lid: got ? 0 : .32 * (1 - lookUp), look: got ? [-.1, .9] : [-.2, lerp(.8, -1, lookUp)], worry: got ? 0 : 1, brow: got ? 34 : lookUp * 14,
      hat: 110 * hit(t, land, 4.5), hatRot: .22 * hit(t, land, 4), pupil: got ? 9 : 15,
    });
    rect(-200, 1620, 1500, 600, '#6b4a33', 9); line('M-100,1700 H500 M600,1760 H1200', 5, '#4d3424');
    const jump = -34 * hit(t, land, 8) * Math.abs(Math.cos((t - land) * 24));
    ell(520, 1668 + jump, 235, 52, CREAM, 8); ell(520, 1664 + jump, 150, 30, null, 4);
    // руки з виделкою й ножем стукають по столу в долю
    for (const s of [-1, 1]) {
      const up = Math.max(0, Math.sin(beatPhase(t) * Math.PI)) * ((beatNo(t) % 2 === (s > 0 ? 0 : 1)) && !got ? 90 : 0);
      const hx = 540 + s * 320, hy = 1610 - up;
      hose(590 + s * 250, 1640, 590 + s * 430, 1760, hx, hy + 25, 76, '#d9c9a6');
      at(hx, hy, 1, s * .18 - s * up * .003, () => { line('M0,-160 V30', 16, '#b8b8c0'); if (s < 0) for (const x of [-20, 0, 20]) line(`M${x},-205 V-150`, 10, '#b8b8c0'); else path('M-6,-215 Q34,-180 14,-130 L-8,-130Z', '#b8b8c0', 5); ell(0, 20, 48, 44, SKIN, 7); line('M-30,8 h55 M-30,28 h55', 4); });
    }
  });
}
function s08(t, t0, t1) {
  const land = t0 + 2 * BAR - BEAT;                                 // крихта падає на долю
  const slide = back(seg(t, t0, t0 + .34));
  const edge = lerp(1900, 930, slide);
  ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, edge - 70); ctx.lineTo(0, edge + 60); ctx.clip(); feastTop(t, t0); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.moveTo(0, edge + 60); ctx.lineTo(W, edge - 70); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.clip(); feastBottom(t, t0, land); ctx.restore();
  line(`M-20,${edge + 61} L1100,${edge - 72}`, 40); line(`M-20,${edge + 61} L1100,${edge - 72}`, 20, CREAM);
  const fall = seg(t, land - 2 * BEAT, land);
  if (fall > 0) {
    const x = lerp(640, 520, fall), y = t < land ? lerp(720, 1630, ein(fall)) : 1630 - 60 * Math.abs(Math.sin(seg(t, land, land + .4) * Math.PI)) * (1 - seg(t, land, land + .4));
    at(x, y, 1, t < land ? t * 8 : .3, () => path('M-24,-8 L4,-26 L28,-6 L18,22 L-18,18Z', '#d9a066', 6));
    if (t < land) line(`M${x},${y - 60} v-90 M${x - 30},${y - 40} v-50 M${x + 30},${y - 40} v-50`, 6, CREAM);
  }
  plaque('ОБЕД', 250, 190, t, t0 + BEAT * 2, CREAM, 104, -.09);
  plaque('…ОБЕД?', 540, 1815, t, land + BEAT, RED, 92, .08);
}
