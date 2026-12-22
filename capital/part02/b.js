// 83.8–95.1: куплет — їсть міста й п'є море, борода, гроза

// 5. «Я ем города, морями запиваю»
function road(d, w = 30) { line(d, w + 12); line(d, w, '#f0c060'); line(d, 4, '#fff6e0', [16, 16]); }
function tower(x, y, s, rot) { at(x, y, s, rot, () => { rect(-50, -170, 100, 260, '#5d3a50', 9, 6); path('M-50,-170 L0,-250 L50,-170Z', RED, 8); line('M0,-250 v-40', 8); ctx.fillStyle = GOLDL; for (let y = -150; y < 70; y += 42) for (const dx of [-30, 8]) ctx.fillRect(dx, y, 22, 24); }); }
function p5(t) {
  const c = { x: 540, y: 760 - 10 * pulse(t), s: .84 }, v = singAt(t);
  const dive = eio(seg(t, 85.55, 86.05)) * (1 - eio(seg(t, 86.7, 87.2))), open = eio(seg(t, 83.8, 84.3));
  const z = lerp(1.14, 1, open) * (1 + .1 * dive);
  cam(540 + 80 * dive, 900 + 130 * dive, z, -.03 * dive + .012 * Math.sin(t * 2), () => {
    skyBg('#2b6a9a', '#7fc0d8', '#f6d58a', '#d9a86a'); burst(540, 700, t * .1, 'rgba(255,240,190,.2)', 26); halftone(-500, -500, 2100, 2900);
    for (let i = 0; i < 5; i++) cloud(((rand(i + 9) * 1500 + t * 30) % 1500) - 200, 130 + rand(i + 3) * 360, .5);
    // море, що меншає
    const drink = eio(seg(t, 85.75, 87.5)), level = lerp(1330, 1680, drink);
    path('M-300,1500 Q540,1420 1400,1500 V2200 H-300Z', '#d9a86a', 9);   // дно
    for (let i = 0; i < 16; i++) ell(rand(i + 4) * 1100 - 10, 1580 + rand(i + 9) * 240, 22 + rand(i) * 26, 12 + rand(i + 1) * 10, '#b98a50', 4);
    if (drink > .3) at(215, 1500, .95, 0, () => {   // русалка виставляє рахунок
      path('M-20,20 Q70,60 120,0 Q130,50 180,40 Q140,100 90,70 Q20,120 -40,60Z', JADE, 8); ell(-30, -10, 40, 58, SKIN, 8); ell(-38, -90, 42, 44, SKIN, 8); path('M-84,-86 Q-90,-160 -30,-146 Q30,-150 8,-60 Q0,-116 -40,-118 Q-76,-112 -84,-86Z', '#c8672c', 7); ell(-52, -92, 6, 8, INK, 0); ell(-26, -92, 6, 8, INK, 0); line('M-56,-66 q18,-10 34,0', 6);
      at(-120, -40 - 10 * Math.sin(t * 9), 1, -.15, () => { rect(-46, -70, 92, 140, '#fff6e0', 6, 6); text('$$$', 0, -36, 34, RED); line('M-28,-4 h56 M-28,18 h56 M-28,40 h40', 5); }); hose(-50, -20, -90, 20, -100, 0, 20, SKIN);
    });
    const sea = `M-300,${level} q85,-30 170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 V2200 H-300Z`;
    ctx.save(); ctx.translate((t * 80) % 340 - 170, 0); path(sea, lg(0, level, 0, level + 500, '#4fb8d8', '#2f6fb0', '#1b3a66'), 9); for (let i = 0; i < 12; i++) line(`M${-200 + i * 140},${level + 50 + (i % 3) * 60} q30,-18 60,0`, 6, 'rgba(255,255,255,.6)'); ctx.restore();
    if (drink < .7) for (const [x, k] of [[150, 0], [1010, 1]]) at(x, level + 6 * Math.sin(t * 4 + k), .6, .1 * Math.sin(t * 3 + k), () => { path('M-90,0 H90 L56,50 H-60Z', CREAM, 8); line('M0,0 V-130', 8); path('M0,-126 L76,-20 H0Z', RED, 7); });
    // тарілка-місто й дороги до лівого рота
    const lx = c.x - 332 * c.s, ly = c.y + 146 * c.s, rx = c.x + 332 * c.s;
    const eatK = seg(t, 84.2, 85.2), chomp = t > 84.5 ? Math.abs(Math.sin((t - 84.5) * Math.PI / BEAT * 2)) : 0;
    cityPlate(170, 1260, .5, t);
    const bite = eio(seg(t, 84.5, 84.85));
    // Капітал
    const fork = (x, y) => at(x, y - 40, .8, .5, () => { rect(-18, -30, 36, 160, STEEL, 9, 16); path('M-62,-170 V-76 Q-62,-30 0,-30 Q62,-30 62,-76 V-170 H40 V-90 H20 V-170 H-4 V-90 H-22 V-170 H-42 V-90 H-62Z', STEEL, 9); });
    const goblet = (x, y) => at(x, y - 70, 1, -.12, () => { line('M0,30 V100 M-34,102 H34', 12, GOLD); path('M-52,-56 H52 Q46,34 0,34 Q-46,34 -52,-56Z', 'rgba(210,240,250,.75)', 8); path('M-42,-26 H42 Q34,24 0,24 Q-34,24 -42,-26Z', '#4fb8d8', 4); });
    const napkin = (x, y) => path(`M${x - 40},${y - 60} h90 l-12,90 q-36,28 -68,-6Z`, '#fdf6e6', 7);
    const fx = lerp(-470, -370, bite), fy = lerp(520, 330, bite);
    capital({ t, ...c, arms: 0,
      hl: { x: fx - 40, y: fy + 30, pose: 'grip', rot: .5, s: 1.3, item: fork }, hr: { x: 470, y: 440 - 30 * pulse(t), pose: 'pinch', rot: .3, s: 1.2, item: goblet },
      lr: { x: 220, y: 640, pose: 'pinch', rot: -.3, s: 1.2, item: napkin },
      visL: eatK > 0 ? null : undefined, singL: .25 + .75 * chomp, visR: t > 85.4 ? { o: .2, w: .6, r: 1 } : null, singR: 0,
      sing: v, mood: 'sing', lid: v > .6 ? .5 : .2, brow: v * 20, nod: 10 * v, look: [dive > .3 ? .8 : -eatK * .5, dive > .3 ? .8 : .2], glance: 0 });
    // дороги-спагеті намотані на виделку, хмарочос хрумає в роті
    const [hx, hy] = CP(c, fx - 40, fy + 30);
    if (eatK < 1) road(`M170,1260 C60,1100 ${hx - 190},${hy + 90} ${hx + 40},${hy - 110}`, 24);
    road(`M230,1280 C330,1150 ${lx - 90},${ly + 220} ${lx},${ly + 20}`, 22); road(`M${lx + 4},${ly + 18} C${lx - 60},${ly + 90} ${lx - 90},${ly + 40} ${lx - 40},${ly - 6}`, 18);
    for (let i = 0; i < 3; i++) road(`M${hx + 30},${hy - 130} c${-80 + i * 30},${-30 + i * 20} ${90},${-40} ${30 - i * 20},${40}`, 14);
    if (t < 85.35) { const k = seg(t, 84.95, 85.35); tower(lerp(hx + 40, lx, eio(seg(t, 84.4, 84.8))), lerp(hy - 190, ly - 10, eio(seg(t, 84.4, 84.8))) + k * 20, .55 * (1 - .6 * k), -.9); if (t > 84.8) boom(lx, ly, t, 84.8, { kind: 'conf', n: 14, v: 420, s: .8 }); }
    for (let i = 0; i < 8; i++) if (t > 84.8) { const q = (t * 1.6 + i / 8) % 1; rect(lx - 40 + rand(i) * 80 - q * 60, ly + 30 + q * q * 260, 14, 14, ['#5d3a50', RED, GOLDL][i % 3], 3); }
    // соломинка з правого рота в море
    const sk = eout(seg(t, 85.35, 85.75));
    if (sk > 0) { const ex = lerp(rx, 900, sk), ey = lerp(ly, level + 90, sk), d = `M${rx - 6},${ly + 4} C${rx + 130},${ly + 10} ${ex + 90},${ly + 190} ${ex},${ey}`; line(d, 52); line(d, 38, '#fdf6e6'); line(d, 38, RED, [30, 34]);
      if (drink > 0 && drink < 1) line(d, 12, '#4fb8d8', [50, 40]); if (drink > 0 && drink < 1) for (let i = 0; i < 6; i++) ell(ex + Math.cos(i + t * 9) * 50, level + 20 + Math.sin(i * 2 + t * 9) * 22, 12, 12, '#d9f6ff', 4); }
    // кит застрягає в роті: стирчить хвіст
    const wk = eio(seg(t, 86.45, 86.95));
    if (wk > 0) { const x = lerp(900, rx + 34, wk), y = lerp(level + 120, ly + 6, wk), wig = Math.sin(t * 22) * .2;
      if (wk < 1) at(x, y, .5, -1.2, () => ABSURD[6](t));
      else at(x, y, 1, -.35 + wig, () => { path('M-10,-34 C50,-36 80,-60 96,-90 C130,-130 170,-118 186,-110 C160,-86 162,-66 150,-46 C176,-30 192,-6 188,30 C160,6 130,6 108,-4 C90,20 40,34 -6,30Z', lg(0, -100, 0, 40, '#5a8ac0', '#2b4a7a'), 9); line('M20,10 Q80,6 110,-30', 5, CREAM); });
      if (t > 86.95) { for (let i = 0; i < 4; i++) { const q = (t * 2 + i / 4) % 1; ell(rx + 40 + q * 90, ly - 90 - q * 70, 9 * (1 - q), 13 * (1 - q), '#9fdcea', 4); } } }
  });
}
// 6. «Моя борода небо заслоняет» — росте вниз, у боки й за голову; рот вільний
function beard(x, y, k, t) {   // густа кучерява борода: росте донизу, вбоки й угору за головою
  const R = 170 + 1040 * k, n = 34;
  const P = i => { const a = i / n * Math.PI * 2 - Math.PI / 2, down = Math.sin(a) > 0 ? 1 + .18 * Math.sin(a) : 1 + .2 * Math.sin(a), r = R * down * (.94 + .06 * Math.sin(i * 2.3 + t * 3)); return [x + Math.cos(a) * r * .94, y + Math.sin(a) * r, a]; };
  let d = `M${P(0)[0]},${P(0)[1]}`;
  for (let i = 1; i <= n; i++) { const [px, py] = P(i), [ox, oy, a] = P(i - 1), am = a + Math.PI / n, bul = R * .11; d += ` C${ox + Math.cos(am) * bul},${oy + Math.sin(am) * bul + R * .03} ${px + Math.cos(am) * bul},${py + Math.sin(am) * bul + R * .03} ${px},${py}`; }
  path(d + 'Z', rg(x, y, R * .1, R * 1.2, '#6b4432', '#4a2e24', '#33201a'), 11);
  ctx.save(); ctx.clip(new Path2D(d + 'Z'));
  for (let i = 0; i < 190; i++) {   // хвилясті пасма розходяться від підборіддя
    const an = i * 2.39996, r0 = R * (.08 + rand(i) * .82), len = R * (.18 + rand(i + 3) * .16), w = R * .05 * (i % 2 ? 1 : -1) + Math.sin(t * 3 + i) * 6;
    const ux = Math.cos(an), uy = Math.sin(an), P = (d, o) => `${x + ux * d - uy * o},${y + uy * d + ux * o}`;
    const q = `M${P(r0, 0)} C${P(r0 + len * .33, w)} ${P(r0 + len * .66, -w)} ${P(r0 + len, 0)}`;
    line(q, 10, i % 3 ? '#35211a' : '#8a5e46'); if (i % 3 === 0) line(q, 3, '#c29472');
  }
  ctx.restore();
}
function p6(t) {
  const grow = eio(seg(t, 87.8, 90.9)), off = seg(t, 91.0, 91.06), v = singAt(t);
  const up = eio(seg(t, 88.3, 89.7)) * (1 - eio(seg(t, 89.9, 90.6)));
  const z = lerp(1.22, .82, eio(seg(t, 89.4, 91.0)));
  const c = { x: 540, y: 810 - 8 * pulse(t), s: .66 };
  cam(540, lerp(960, 780, up), z, .02 * Math.sin((t - 87.8) * 1.7), () => {
    skyBg('#3f7ab0', '#7fc0d8', '#f6c98a', '#f08a8a'); halftone(-600, -600, 2300, 3100);
    glow(870, 250, 280, '255,240,190', .9 * (1 - off)); ell(870, 250, 100, 100, off ? '#4a4048' : '#fff6cc', 8); rect(818, 238, 104, 24, INK, 0, 12);
    for (let i = 0; i < 6; i++) cloud(((rand(i + 1) * 1500 + t * 40) % 1500) - 200, 120 + rand(i + 5) * 700, .55);
    skyline(1620, t, t * 4, 23, '#5d3a50', '#7a4a68', 140, 380, 110);
    beard(c.x, c.y + 250 * c.s, grow, t);
    // літак губиться в бороді
    const pk = seg(t, 88.6, 90.4); if (pk > 0 && pk < 1) plane(lerp(-200, 420, eout(pk)), 330 + 40 * Math.sin(pk * 9), .9 * (1 - .5 * pk), .1 + pk * .5);
    if (t > 90.4) { const q = seg(t, 90.4, 91.4); for (let i = 0; i < 3; i++) star(230 + i * 60 + Math.sin(t * 7 + i) * 14, 420 - q * 90 + i * 20, 18 * (1 - q), CREAM, t * 6, 4); }
    // вила-гребінець у руці
    const comb = Math.sin(t * Math.PI / BEAT) * 70;
    const rake = (x, y) => at(x, y - 20, 1, .25, () => { line('M0,110 V-190', 26, '#c8955a'); line('M-90,-190 H90', 22, STEEL); for (const k of [-90, -30, 30, 90]) line(`M${k},-190 v-96`, 17, STEEL); });
    capital({ t, ...c, arms: 0, hr: { x: 450, y: 90 + comb, pose: 'grip', rot: .3, s: 1.35, item: rake }, hl: { x: -430, y: 330, pose: 'open', rot: -.7, s: 1.3 },
      sing: v, mood: 'sing', lid: v > .6 ? .55 : .35, brow: 20 + v * 14, nod: 10 * v, pitch: -.6 * up, look: [.3, -up], tilt: -.04 });
    // бахрома бороди під підборіддям (рот вільний)
    if (grow > .08) { const k = Math.min(1, grow * 2.2), top = c.y + 205 * c.s, chin = c.y + 262 * c.s, L = 90 + 250 * k, w = Math.sin(t * 4) * 14, X = c.x;
      const d = `M${X - 132 * c.s * 1.1},${top - 30} C${X - 80},${chin + 6} ${X - 40},${chin + 12} ${X},${chin + 8} C${X + 40},${chin + 12} ${X + 80},${chin + 6} ${X + 132 * c.s * 1.1},${top - 30}`
        + ` C${X + 170},${chin + L * .2} ${X + 130 + w},${chin + L * .45} ${X + 112 + w},${chin + L * .62} Q${X + 118 + w},${chin + L * .8} ${X + 66 + w},${chin + L * .76} Q${X + 54 + w},${chin + L} ${X + w},${chin + L * .94}`
        + ` Q${X - 54 + w},${chin + L} ${X - 66 + w},${chin + L * .76} Q${X - 118 + w},${chin + L * .8} ${X - 112 + w},${chin + L * .62} C${X - 130 + w},${chin + L * .45} ${X - 170},${chin + L * .2} ${X - 132 * c.s * 1.1},${top - 30}Z`;
      path(d, lg(X, top, X, chin + L, '#6b4432', '#573629', '#3a2420'), 9);
      for (let i = -4; i <= 4; i++) { const sx = X + i * 22, len = L * (.72 - Math.abs(i) * .05); line(`M${sx},${chin + 22} C${sx + i * 9 + 16},${chin + len * .33} ${sx + i * 4 - 16 + w},${chin + len * .66} ${sx + i * 11 + w},${chin + len}`, 6, i % 2 ? '#a9785c' : '#2e1c16'); } }
    // Маркс визирає з бороди, міряє лінійкою, порівнює зі своєю
    const mk = back(seg(t, 89.2, 89.6)), hide = eio(seg(t, 90.55, 90.9));
    if (mk > 0) { const mx = lerp(-260, 200, mk), my = 1340;
      marx(mx, my, .56, t, { look: hide > 0 ? [0, 1] : [1, -.5], talk: .3 * Math.abs(Math.sin(t * 8)) * (1 - hide) });
      if (t < 90.55) { arm(mx + 100, my + 100, mx + 190, my + 20, { w: 46, len: 90, sleeve: '#241c2c', fore: '#241c2c', roll: false, pose: 'grip', t }); at(mx + 222, my - 10, 1, -.55, () => { rect(-16, -230, 32, 260, '#f0c060', 6, 4); for (let i = 0; i < 12; i++) line(`M-16,${-220 + i * 21} h${i % 2 ? 12 : 18}`, 4); }); }
      else { arm(mx - 100, my + 100, mx - 20, my + lerp(0, 70, hide), { w: 46, len: 90, sleeve: '#241c2c', fore: '#241c2c', roll: false, pose: 'grip', t }); if (hide > .6) { line(`M${mx - 60},${my + 70} q60,50 120,0`, 24, '#241c2c'); } } }
    shade(off * .28);
  });
}
// 7. «Гром и молнии, туманы и дожди» — Капітал і є погода
function puff(x, y, s, col, col2) { const c = [[-130, 30, 80], [-40, -30, 118], [78, -6, 100], [160, 40, 66], [10, 40, 104]]; at(x, y, s, 0, () => { for (const [a, b, r] of c) ell(a, b, r, r, col, 10); for (const [a, b, r] of c) ell(a, b, r - 7, r - 7, col, 0); for (const [a, b, r] of c) ell(a - r * .2, b - r * .25, r * .5, r * .4, col2, 0); }); }
function bolt(x0, y0, x1, y1, seed, w = 16) { let d = `M${x0},${y0}`; for (let i = 1; i < 6; i++) d += ` L${lerp(x0, x1, i / 6) + (rand(seed + i) - .5) * 190},${lerp(y0, y1, i / 6)}`; d += ` L${x1},${y1}`; line(d, w * 2.6, 'rgba(255,240,150,.55)'); line(d, w, '#fff6c0'); }
function p7(t) {
  const v = singAt(t), snapT = 91.58, zap = [92.57, 93.05], drop = ein(seg(t, 94.75, 95.22));
  const thunder = hit(t, snapT, 6) + hit(t, zap[0], 7) + hit(t, zap[1], 7);
  const c = { x: 540 + Math.sin(t * 2.4) * 24, y: 700 - 10 * pulse(t), s: .7 };
  cam(540 + Math.sin(t * 90) * 16 * hit(t, snapT, 5), 960 + drop * 560, lerp(1.08, 1, seg(t, 91.58, 92.4)) * (1 + .5 * drop), .025 * Math.sin(t * 2.2), () => {
    skyBg('#141030', '#2b2250', '#4a3a68', '#6a5a7a'); halftone(-600, -600, 2300, 3100);
    for (let i = 0; i < 9; i++) puff(((rand(i) * 1500 + t * 26) % 1500) - 200, 80 + rand(i + 2) * 760, .7 + rand(i + 4) * .5, '#3a3054', '#4a3e6a');
    // місто внизу з парасольками догори дриґом
    skyline(1700, t, 0, 27, '#241c36', '#2e2444', 130, 330, 110);
    for (let i = 0; i < 6; i++) { const x = 90 + i * 180, y = 1400 + (i % 2) * 60, sw = Math.sin(t * 5 + i) * 30, full = seg(t, 94.28, 95.1);
      at(x + sw, y, .8, 0, () => { rect(-30, 70, 60, 100, ['#8a5a9e', '#3f8a80', '#d9704a'][i % 3], 8, 16); ell(0, 40, 36, 38, SKIN, 8); ell(-12, 34, 6, 7, INK, 0); ell(12, 34, 6, 7, INK, 0); line('M-14,56 q14,12 28,0', 5); line('M26,90 L58,-10', 12, SKIN); line('M58,-10 V-70', 8);
        path('M-40,-74 Q58,40 156,-74Z', [RED, GOLD, JADE][i % 3], 8); if (full > 0) for (let k = 0; k < 5; k++) coin(20 + k * 20, -70 - full * 16 * (k % 2), 17 * Math.min(1, full * 2), 0, 0); }); }
    // дощ із монет
    const rain = seg(t, 94.15, 94.4);
    if (rain > 0) for (let i = 0; i < 70; i++) { const q = (t * (1.3 + rand(i) * .5) + rand(i + 2)) % 1; ctx.save(); ctx.globalAlpha = rain; coin(rand(i + 4) * 1140 - 30, 700 + q * 1100, 20 + rand(i + 6) * 12, rand(i), t * 9 + i); ctx.restore(); }
    // Капітал диригує двома парами рук
    const beatK = Math.sin(t * Math.PI / BEAT), snapping = t < 92.3;
    const smokeK = seg(t, 93.25, 93.5);
    capital({ t, ...c, arms: 0,
      hl: { x: -450, y: 40 + beatK * 90, pose: 'open', rot: -.5 - beatK * .2, s: 1.35 },
      hr: snapping ? { x: 440, y: -80, pose: t < snapT ? 'pinch' : 'point', rot: .2, s: 1.45 } : { x: 450, y: 40 - beatK * 90, pose: 'point', rot: .5, s: 1.35 },
      ll: { x: -420, y: 640 - beatK * 60, pose: 'open', rot: -1.1, s: 1.2 }, lr: { x: 420, y: 640 + beatK * 60, pose: 'open', rot: 1.1, s: 1.2 },
      visR: smokeK > 0 && t < 94.4 ? { o: .25, w: .55, r: 1 } : undefined,
      sing: v, mood: thunder > .2 ? 'angry' : 'sing', brow: 30 * thunder + v * 16, lid: .12, nod: 12 * v, look: [0, .7], tilt: beatK * .05 });
    // хмари під ним замість тіла
    for (const [x, y, s] of [[220, 1100, .95], [860, 1110, 1], [540, 1170, 1.15]]) puff(x, y + Math.sin(t * 3 + x) * 14, s, '#5a4e80', '#7a6c9c');
    if (t >= snapT && t < snapT + .3) { const [x, y] = CP(c, 440, -110); star(x, y, 150 * eout(seg(t, snapT, snapT + .12)), GOLDL, t * 6, 10); }
    for (const [i, z] of zap.entries()) if (t >= z && t < z + .22) { const [x, y] = CP(c, 80, -32); bolt(x, y, i ? 130 : 930, 1420, i * 13 + Math.floor(t * 30)); bolt(x, y, i ? 320 : 760, 1620, i * 29 + Math.floor(t * 30), 9); glow(x, y, 260, '255,245,180', .8); }
    // сигара в правому роті й туман
    if (smokeK > 0 && t < 94.6) { const [rx, ry] = CP(c, 332, 146); at(rx, ry, 1, .12, () => { rect(0, -16, 130, 32, '#8a5a30', 7, 12); rect(34, -16, 24, 32, GOLD, 4); ell(132, 0, 15, 16, '#ff8a2a', 5); }); }
    const fog = seg(t, 93.3, 94.1) * (1 - .55 * seg(t, 94.3, 94.9));
    if (fog > 0) for (let i = 0; i < 16; i++) { const [rx, ry] = CP(c, 470, 146); const q = eout(seg(t, 93.3 + i * .03, 94.4 + i * .03)); ctx.save(); ctx.globalAlpha = .5 * fog * q; ell(lerp(rx, rand(i) * 1100 - 10, q), lerp(ry, 940 + rand(i + 3) * 760, q), 40 + q * 190, 34 + q * 130, '#cfc6d8', 0); ctx.restore(); }
    // крапля, за якою падає камера
    if (t > 94.7) { const y = lerp(880, 1560, drop); path(`M540,${y - 90} C580,${y - 20} 600,${y + 10} 600,${y + 34} C600,${y + 70} 574,${y + 90} 540,${y + 90} C506,${y + 90} 480,${y + 70} 480,${y + 34} C480,${y + 10} 500,${y - 20} 540,${y - 90}Z`, '#9fdcea', 9); ell(516, y + 24, 13, 22, '#fff', 0, .4); }
  });
  if (thunder > .05) { ctx.fillStyle = `rgba(255,250,225,${Math.min(.3, thunder * .28)})`; ctx.fillRect(0, 0, W, H); }
  speedLines(drop * .6);
}
