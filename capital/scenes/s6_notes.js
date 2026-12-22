// 38.338–53.575: два портрети на гігантських банкнотах (постаті, що з'являються в оригіналі в ці секунди). Без підписів.
function rosette(x, y, r, col, rot) { at(x, y, 1, rot, () => { ctx.strokeStyle = col; ctx.lineWidth = 2.5; for (let i = 0; i < 18; i++) { ctx.beginPath(); ctx.ellipse(0, 0, r, r * .36, i * Math.PI / 18, 0, 7); ctx.stroke(); } ell(0, 0, r * .46, r * .46, col, 4); text('$', 0, 4, r * .6, CREAM); }); }
function noteFrame(t, col, dark, drawPortrait) {
  rect(-452, -672, 904, 1344, INK, 0, 34); rect(-470, -690, 904, 1344, col, 11, 34);
  at(-18, -18, 1, 0, () => {
    ctx.strokeStyle = dark; ctx.lineWidth = 3;
    for (let j = 0; j < 34; j++) { ctx.beginPath(); for (let x = -420; x <= 420; x += 14) ctx.lineTo(x, -620 + j * 37 + Math.sin(x * .025 + j * .8 + t * 2) * 13); ctx.stroke(); }
    ctx.lineWidth = 12; ctx.strokeRect(-412, -632, 824, 1264); ctx.lineWidth = 4; ctx.strokeRect(-386, -606, 772, 1212);
    for (let i = 0; i < 27; i++) for (const y of [-619, 619]) ell(-390 + i * 30, y, 8, 8, CREAM, 3);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) rosette(sx * 318, sy * 540, 92, dark, t * .5 * sx * sy);
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, -30, 340, 440, 0, 0, 7); ctx.clip(); ctx.fillStyle = rg(0, -100, 40, 520, '#fdf0c8', col); ctx.fillRect(-360, -490, 720, 920); burst(0, -90, t * .12, 'rgba(255,255,255,.3)', 28); drawPortrait(); ctx.restore();
    ell(0, -30, 340, 440, null, 30); ctx.strokeStyle = BRASS; ctx.lineWidth = 17; ctx.stroke(); for (let i = 0; i < 40; i++) ell(Math.cos(i * .157) * 340, -30 + Math.sin(i * .157) * 440, 7, 7, GOLDL, 2.5);
    path('M-250,475 Q0,440 250,475 L232,570 Q0,540 -232,570Z', CREAM, 8); for (let i = 0; i < 7; i++) star(-150 + i * 50, 514 - 22 * Math.sin(i / 6 * Math.PI) + 14, 18, i % 2 ? RED : GOLD, t + i);
  });
}
const irisEye = (x, y, lid, lx) => { const e = `M${x - 38},${y} Q${x},${y - 30} ${x + 38},${y} Q${x},${y + 22} ${x - 38},${y}Z`; path(e, '#fff6e4', 5); ctx.save(); ctx.clip(new Path2D(e)); ell(x + lx, y - 2, 14, 14, '#4a2c18', 0); ell(x + lx, y - 2, 6, 6, INK, 0); ell(x + lx + 5, y - 7, 3, 3, '#fff', 0); rect(x - 44, y - 46, 88, 16 + lid * 36, SKIN2, 4); ctx.restore(); line(`M${x - 38},${y} Q${x},${y - 30} ${x + 38},${y}`, 7); };
function portraitA(t) {      // кепі, сива борода, сигара, піднятий палець
  const nod = Math.sin((t - DROP) / BEAT * Math.PI) * 9, blink = t % 2.7 > 2.55 ? 1 : .25;
  path('M-340,460 L-320,250 C-250,150 -130,130 0,130 C130,130 250,150 320,250 L340,460Z', lg(-300, 130, 300, 460, '#7d8a4a', '#566232'), 10); hatch('M-320,250 C-250,150 250,150 320,250 L340,460 L-340,460Z', 1.2, 17, 'rgba(20,30,10,.3)', 3);
  path('M-110,135 L0,250 L110,135 L70,120 L-70,120Z', '#6a7a40', 8); line('M0,250 V460', 8); for (const y of [300, 370]) ell(0, y, 13, 13, BRASS, 4); for (const s of [-1, 1]) { rect(s * 170 - 60, 260, 120, 26, '#66733a', 6); star(s * 205, 165, 17, RED); }
  at(0, nod, 1, Math.sin(t * 2) * .03, () => {
    ell(-150, -90, 30, 50, SKIN, 8); ell(150, -90, 30, 50, SKIN, 8);
    path('M-150,-170 C-160,30 -110,130 0,130 C110,130 160,30 150,-170Z', rg(-40, -120, 20, 280, SKINL, SKIN, SKIN2), 9);
    irisEye(-62, -102, blink, 8); irisEye(62, -102, blink, 8);
    for (const s of [-1, 1]) path(`M${s * 112},-132 Q${s * 66},-172 ${s * 14},-132 Q${s * 66},-146 ${s * 112},-132Z`, '#7a6a5c', 5);
    const beard = 'M-152,-80 C-176,40 -170,140 -100,200 C-70,250 -30,238 0,272 C30,238 70,250 100,200 C170,140 176,40 152,-80 L128,-44 C112,4 66,-8 0,-6 C-66,-8 -112,4 -128,-44Z';
    path(beard, lg(0, -60, 0, 270, '#6d5b4c', '#a99a88'), 9); ctx.save(); ctx.clip(new Path2D(beard)); for (let i = 0; i < 150; i++) { const x = -170 + rand(i) * 340, y = -40 + rand(i + 9) * 300; line(`M${x},${y} q${x * .06},22 ${x * .02},42`, 3, i % 3 ? '#4a3c32' : '#d9cfc0'); } ctx.restore();
    path('M-26,-96 C-24,-40 -52,-22 -46,6 C-38,30 -12,18 0,30 C12,18 38,30 46,6 C52,-22 24,-40 26,-96', SKIN, 8);
    path('M0,28 C-40,12 -92,28 -100,66 C-60,44 -26,56 0,46 C26,56 60,44 100,66 C92,28 40,12 0,28Z', '#8a7a6a', 7); ell(0, 74, 34, 12 + 10 * pulse(t), '#57161a', 6);
    at(38, 70, 1, .16 + Math.sin(t * 5) * .06, () => { rect(0, -18, 176, 36, '#7a4022', 7, 12); rect(34, -18, 30, 36, GOLD, 5); rect(168, -15, 24, 30, '#ff8a2a', 5, 10); smoke(196, -20, t, 1.2, '#f3e4c4', 5); });
    path('M-165,-168 C-190,-300 -90,-340 10,-332 C130,-326 196,-270 162,-166 Q0,-196 -165,-168Z', lg(0, -330, 0, -170, '#8a9a54', '#566232'), 10); path('M-172,-172 Q0,-204 170,-170 Q196,-130 150,-132 Q0,-170 -152,-132 Q-200,-136 -172,-172Z', '#4a542a', 9); line('M-160,-214 Q0,-248 160,-212', 7, '#566232'); star(0, -270, 30, RED);
  });
  at(-250 + Math.sin(t * 3) * 10, 110 - 30 * barPulse(t, 2), 1, 0, () => { arm(-30, 300, 6, 96, { sleeve: '#66733a', fore: '#66733a', w: 82, len: 150, bend: -1, pose: 'point', skin: SKIN, rot: -.05 + Math.sin(t * Math.PI / BEAT) * .1, hs: 1.05 }); });
}
function portraitB(t) {      // широке обличчя з важкою щелепою, родимка, синій костюм, червона краватка, високо махає
  const nod = Math.sin((t - DROP) / BEAT * Math.PI) * 9, blink = t % 3.1 > 2.95 ? 1 : .38;
  path('M-340,460 L-330,240 C-270,140 -150,115 0,115 C150,115 270,140 330,240 L340,460Z', lg(-300, 115, 300, 460, '#2f3a6a', '#1b2246'), 10); hatch('M-330,240 C-270,140 270,140 330,240 L340,460 L-340,460Z', 1.5708, 22, 'rgba(243,228,196,.2)', 2.5);
  path('M-124,120 L0,340 L124,120Z', CREAM, 8); path('M-26,166 L26,166 L42,340 L0,400 L-42,340Z', '#c8323a', 8); for (let i = 0; i < 5; i++) line(`M-30,${200 + i * 36} l58,-24`, 5, '#f2a9a0'); for (const s of [-1, 1]) path(`M${s * 124},122 L${s * 196},196 L${s * 140},232 L${s * 172},272 L0,440 L${s * 42},310Z`, '#3d4a80', 8); ell(180, 330, 20, 14, RED, 4);
  at(0, nod, 1, Math.sin(t * 1.8 + 1) * .03, () => {
    rect(-112, 40, 224, 100, SKIN3, 8, 30);
    ell(-188, -66, 32, 48, SKIN2, 8); ell(188, -66, 32, 48, SKIN2, 8);
    const face = 'M-182,-150 C-190,-268 190,-268 182,-150 C196,-60 190,30 150,86 C112,134 60,150 0,150 C-60,150 -112,134 -150,86 C-190,30 -196,-60 -182,-150Z';
    path(face, rg(-40, -100, 20, 320, SKIN, SKIN2, SKIN3), 9);
    const hair = 'M-186,-106 C-214,-286 -96,-304 0,-298 C96,-304 214,-286 186,-106 L164,-112 C158,-190 120,-222 78,-212 C44,-206 22,-196 0,-182 C-22,-196 -44,-206 -78,-212 C-120,-222 -158,-190 -164,-112Z'; path(hair, HAIRD, 9); hatch(hair, -.5, 9, '#5c4038', 2.5, 400, 0, -200);
    ell(62, -168, 11, 10, '#6a3a26', 3);
    irisEye(-68, -82, blink, 4); irisEye(68, -82, blink, 4);
    for (const s of [-1, 1]) { line(`M${s * 118},-116 Q${s * 72},${-134 - 6 * pulse(t)} ${s * 24},-114`, 17, HAIRD); line(`M${s * 106},-52 q${-s * 34},14 ${-s * 70},2`, 4, SKIN3); }
    path('M-24,-80 C-22,-34 -76,-10 -62,22 C-52,44 -20,28 0,42 C20,28 52,44 62,22 C76,-10 22,-34 24,-80', SKIN2, 8); ell(-30, 24, 12, 7, '#7a3f2c', 0); ell(30, 24, 12, 7, '#7a3f2c', 0);
    path('M-84,72 Q-36,62 0,72 Q36,62 84,72 Q40,104 0,104 Q-40,104 -84,72Z', '#a8544a', 6); line('M-84,72 Q0,88 84,72', 6); line('M-108,26 q-10,34 16,62 M108,26 q10,34 -16,62 M-34,130 q34,8 68,0', 5, '#7a3f2c');
  });
  const wave = Math.sin(t * Math.PI / BEAT) * .28;
  arm(292, 430, 262, -70, { sleeve: '#2f3a6a', fore: '#2f3a6a', w: 92, len: 265, bend: 1, pose: 'open', flip: -1, skin: SKIN, rot: wave * .8, hs: 1.05 });
}
function cigarBundle(x, y, s, rot) { at(x, y, s, rot, () => { for (let i = -2; i <= 2; i++) { rect(i * 36 - 16, -110 + Math.abs(i) * 14, 32, 220, '#8a4b2a', 6, 16); rect(i * 36 - 16, -20 + Math.abs(i) * 6, 32, 34, GOLD, 4); } rect(-96, 40, 192, 30, RED, 6, 8); }); }
function bottle(x, y, s, rot) { at(x, y, s, rot, () => { path('M-22,-190 H22 V-110 C22,-80 62,-70 62,-30 V150 Q62,170 42,170 H-42 Q-62,170 -62,150 V-30 C-62,-70 -22,-80 -22,-110Z', lg(-60, 0, 60, 0, '#7a3a14', '#c8762c', '#5a2408'), 8); rect(-26, -208, 52, 26, RED, 5, 6); rect(-62, 0, 124, 94, CREAM, 6); star(0, 46, 30, RED); line('M-40,-30 V-6 M-40,108 V140', 10, 'rgba(255,255,255,.6)'); }); }
function derrick(x, y, s, t) { at(x, y, s, 0, () => { line('M-80,0 L-16,-380 M80,0 L16,-380 M-66,-80 L52,-190 M66,-80 L-52,-190 M-46,-200 L32,-300 M46,-200 L-32,-300', 11); rect(-30, -404, 60, 30, RED, 6); for (let i = 0; i < 22; i++) { const k = (t * 1.3 + i / 22) % 1; ell((rand(i) - .5) * 260 * k, -410 - 280 * k + 330 * k * k, 18 * (1 - k * .5), 24 * (1 - k * .5), '#17131c', 3); } }); }
function macaw(x, y, s, t, flip, i) { at(x, y + Math.sin(t * 4 + i) * 22, s, Math.sin(t * 2 + i) * .1, () => { ctx.scale(flip, 1); const f = Math.sin(t * 13 + i); path('M-50,20 L-200,110 L-120,30 L-210,40Z', '#2f5fc0', 7); ell(0, 0, 86, 58, RED, 8, -.15); at(-6, -20, 1, -.4 + f * .7, () => { path('M0,0 C-30,-90 -110,-130 -170,-120 C-140,-90 -140,-60 -110,-50 C-90,-20 -50,10 0,20Z', '#2f8a80', 7); line('M-20,-10 L-120,-90 M-10,8 L-90,-40', 5, GOLD); }); ell(78, -34, 46, 44, RED, 8); ell(90, -42, 17, 19, CREAM, 4); ell(94, -42, 8, 8, INK, 0); path('M112,-52 Q170,-46 148,8 Q138,-18 112,-16Z', GOLD, 7); }); }
function paperPlane(x, y, s, rot) { at(x, y, s, rot, () => { path('M-230,-10 L260,30 L-190,70Z', '#9fbd7a', 9); path('M-230,-10 L-120,-96 L260,30Z', '#c2d89b', 9); path('M-190,70 L-90,30 L260,30Z', '#7fa362', 8); text('$', -90, -26, 66, '#2f4a2c'); line('M-260,40 h-90 M-250,75 h-120', 8, CREAM, [34, 22]); }); }
const flyer = (t, o = {}) => worker({ t, x: 0, y: 0, s: o.s || .24, mouth: 'o', open: .7, brow: 35, worry: o.worry || 0, noHat: o.noHat, legs: t * 16, hat: 20 * pulse(t),
  arms: o.arms || [{ h: [-430, -80 + 130 * Math.sin(t * 9)], pose: 'open' }, { h: [430, -80 - 130 * Math.sin(t * 9)], pose: 'open' }] });
function noteActors(t, t0, t1, which) {
  const u = t - t0;
  if (which === 0) {
    // Робітник на паперовому літачку пікірує повз банкноту
    for (const [s0, dur, dir, y0, y1] of [[BEAT * 2, BAR * 1.5, 1, 1500, 1650], [BAR * 2.3, BAR * 1.4, -1, 420, 250]]) {
      const q = seg(u, s0, s0 + dur); if (q <= 0 || q >= 1) continue;
      const x = dir > 0 ? lerp(-300, 1400, q) : lerp(1400, -300, q), y = lerp(y0, y1, q) + Math.sin(q * Math.PI * 3) * 130, tilt = Math.cos(q * Math.PI * 3) * .25 * dir;
      at(x, y, 1, tilt, () => { at(0, -130, 1, 0, () => flyer(t)); at(0, 0, 1, 0, () => { ctx.scale(dir, 1); paperPlane(0, 40, 1, 0); }); });
    }
    for (const [bt, x, y, sd] of [[barT(17), 1010, 1390, -1], [barT(18), 60, 220, 1], [barT(19), 1010, 1390, -1]]) {
      const q = seg(t, bt, bt + .6);
      if (q > 0 && q < 1) at(x + sd * q * 700, y - Math.sin(q * 2.4) * 420, 1.3, q * 16, () => rect(-22, -30, 44, 60, '#c9955a', 6, 10));
      for (let i = 0; i < 16; i++) { const k = seg(t, bt + i * .02, bt + .7 + i * .02); if (k > 0 && k < 1) ell(x + sd * k * (200 + rand(i) * 260), y - k * 520 + k * k * 620 + rand(i + 3) * 60, 18 * (1 - k), 18 * (1 - k), CREAM, 4); }
    }
    boom(540, 1700, t, barT(18) + BEAT * 2, { kind: 'petal', n: 60, v: 1300, s: 1.4, dur: 1.6 });
    boom(540, 260, t, barT(19) + BEAT * 2, { kind: 'coin', n: 30, v: 900 });
  } else {
    // гейзер нафти підкидає Робітника; папуга краде кепку
    const g0 = barT(21), g1 = barT(23), up = back(seg(t, g0, g0 + .5)) * (1 - ein(seg(t, g1, g1 + .3))), top = lerp(1600, 520, up) + Math.sin(t * 9) * 26;
    const steal = barT(22), stolen = t > steal;
    if (t > g0 && t < g1 + .3) {
      for (let i = 0; i < 46; i++) { const k = (i / 46 + t * 1.9) % 1, y = lerp(1800, top + 90, k); const x = 185 + Math.sin(k * 14 + t * 6 + i) * (14 + 20 * k); ell(x, y, 32 - 10 * k, 52, '#17131c', 0); if (i % 3 === 0) line(`M${x - 14},${y - 26} q-8,22 0,44`, 6, '#6a5a8a'); }
      for (let i = 0; i < 16; i++) { const k = (i / 16 + t * 1.3) % 1; ell(185 + (i % 2 ? 1 : -1) * k * 220, top + 90 - Math.sin(k * Math.PI) * 130 + k * k * 260, 20 * (1 - k), 28 * (1 - k), '#17131c', 3); }
    }
    if (t > g0 - BEAT && t < g1 + BEAT * 2) {
      const w = keys(t, [[g0 - BEAT, -200, 1500, 0], [g0, 185, 1560, -6.28, 240], [g0 + .5, 185, 520, -6.28], [g1, 185, 520, -6.28], [g1 + BEAT * 2, 900, 1620, -12.56, 520]]);
      at(w.x, t > g0 + .5 && t < g1 ? top - 40 : w.y, 1, w.rot + Math.sin(t * 9) * .1, () => flyer(t, { s: .26, noHat: stolen, worry: stolen ? 1 : 0 }));
    }
    const q = seg(t, steal - .45, steal + 1.4);
    if (q > 0 && q < 1) {
      const x = lerp(-250, 1400, q), y = 700 - Math.sin(q * Math.PI) * 260;
      macaw(x, y, 1.5, t, 1, 4);
      if (stolen) at(x + 40, y + 110, .5, Math.sin(t * 8) * .3, () => { path('M-228,0 C-250,-150 -110,-215 20,-210 C170,-205 262,-130 236,-10 Q0,-55 -228,0Z', TEAL, 9); path('M-228,0 Q0,-55 236,-10 Q330,10 345,55 Q220,25 60,8 Q-90,-5 -228,0Z', '#24635f', 9); gear(-20, -105, 46, 8, t, YEL, 6); });
    }
    boom(185, 1700, t, g0, { kind: 'coin', n: 30, v: 1100 });
    boom(150, 1500, t, barT(20) + BEAT * 2, { kind: 'petal', n: 40, v: 1000, s: 1.3 });
    boom(540, 260, t, barT(23) + BEAT * 2, { kind: 'bill', n: 24, v: 900 });
  }
}
function noteShot(t, t0, t1, which) {
  const u = t - t0, k = eio(seg(t, t0, t1)), mid = t >= t0 + BAR * 2;
  const enter = back(seg(t, t0, t0 + .45)), leave = which === 0 ? ein(seg(t, t1 - .28, t1)) : 0, arrive = which === 1 ? seg(t, t0, t0 + .28) : 1;
  if (which === 0) { skyBg('#0f4a45', '#1f8a6a', '#8fb86a', '#f3b765'); burst(540, 900, t * .09); }
  else { skyBg('#3a1d5a', '#7a2a6a', '#d9584a', '#f6cf5a'); burst(540, 900, -t * .09); }
  halftone(-200, -200, W + 400, H + 400);
  const zz = mid ? lerp(1.3, 1.42, seg(t, t0 + BAR * 2, t1)) : lerp(.9, 1.04, k);
  cam(540 + (mid ? 0 : Math.sin(u * .8) * 30), mid ? 820 : 960, zz * (1 + .012 * pulse(t)), mid ? .03 - .04 * seg(t, t0 + BAR * 2, t1) : .025 * Math.sin(u * .9), () => {
    for (let i = 0; i < 16; i++) { const a = u * .25 + i * .393, r = 640 + (i % 2) * 130, x = 540 + Math.cos(a) * r * .86, y = 940 + Math.sin(a) * r * 1.25; if (Math.sin(a) < .1) which === 0 ? moneyFlower(x, y, 62, i % 2 ? RED : PINK, t, i, 0) : moneyFlower(x, y, 58, i % 2 ? GOLD : '#e85a34', t, i, 0); }
    if (which === 1) { derrick(70, 1760, 1.3, t); derrick(1020, 1820, 1.5, t + .4); }
    at(540, 930 - 30 * barPulse(t, 2), .96 * (which === 0 ? enter : 1) * (1 + .03 * barPulse(t)), Math.sin(u * 1.3) * .03 + .1 * hit(t, barT(which ? 22 : 18), 4) * Math.sin((t - barT(which ? 22 : 18)) * 16), () => {
      ctx.scale(which === 0 ? 1 - leave : eout(arrive), 1);
      which === 0 ? noteFrame(t, '#9fbd7a', '#4e7a48', () => portraitA(t)) : noteFrame(t, '#e3a3a8', '#a4525c', () => portraitB(t));
    });
    if (which === 0) { cigarBundle(110, 1560, 1.15, -.5 + Math.sin(t * 2) * .06); cigarBundle(1000, 330, .8, .6); bottle(990, 1610, 1.05, .3 + Math.sin(t * 2.3) * .05); bottle(90, 380, .8, -.35); for (const [x, y, i] of [[220, 1760, 1], [860, 1780, 2], [540, 1850, 3]]) moneyFlower(x, y, 96, i % 2 ? RED : PINK, t, i, 200); }
    else { macaw(150, 340, 1.15, t, 1, 0); macaw(950, 480, .95, t, -1, 2); plane(((u * 420) % 1700) - 300, 150, .7, .1, '#2f5fc0'); plane(1400 - ((u * 360) % 1700), 1500, .55, -.12, '#2f5fc0'); for (const [x, y, i] of [[180, 1720, 1], [890, 1700, 2], [540, 1840, 3], [360, 1810, 4], [730, 1830, 5]]) moneyFlower(x, y, 92, i % 2 ? '#f08a45' : GOLD, t, i, 220); }
    noteActors(t, t0, t1, which);
  });
}
function s6(t, t0, t1) { noteShot(t, t0, t1, 0); }
function s7(t, t0, t1) { noteShot(t, t0, t1, 1); }
