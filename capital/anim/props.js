// Співані предмети й жести Капітала
// позиція руки за ключами [[час, поза|null]] з пружним переходом
function kp(t, keys, home = 1) {
  let i = -1; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  if (i < 0) return null;
  const cur = keys[i][1]; if (!cur) return null;
  const prev = (i > 0 && keys[i - 1][1]) || { x: home * 420, y: 260, rot: 0 };
  const k = back(seg(t, keys[i][0], keys[i][0] + .26));
  return { s: 1.35, ...cur, x: lerp(prev.x, cur.x, k), y: lerp(prev.y, cur.y, k), rot: lerp(prev.rot || 0, cur.rot || 0, k) };
}
function sparkle(x, y, r, t, i = 0) { const k = Math.abs(Math.sin(t * 6 + i * 2.1)); star(x, y, r * (.4 + .6 * k), '#fff', t * 2 + i, 4); }
function goldBar(x, y, s, rot) { at(x, y, s, rot, () => { path('M-120,40 L-84,-40 H84 L120,40Z', lg(0, -40, 0, 40, GOLDL, GOLD, GOLD2), 9); path('M-84,-40 H84 L68,-18 H-68Z', GOLDL, 4); rect(-46, -6, 92, 30, null, 4, 6); text('999', 0, 11, 28, '#7a4d10'); }); }
function dessert(x, y, s, t) {
  at(x, y, s, Math.sin(t * 3) * .04, () => {
    path('M-110,-30 H110 Q96,70 20,84 V130 H70 V152 H-70 V130 H-20 V84 Q-96,70 -110,-30Z', 'rgba(190,235,245,.75)', 8);
    for (const [bx, by, r, c] of [[-58, -48, 52, PINK], [56, -48, 52, '#fff2d0'], [0, -78, 62, '#f6c4d8']]) ell(bx, by, r, r, c, 7);
    path('M-78,-150 L-40,-206 H40 L78,-150 L0,-70Z', lg(-70, -200, 70, -80, '#fff', '#9fe6f5', '#4fb8d8'), 8);
    line('M-78,-150 H78 M-40,-206 L-24,-150 L0,-70 L24,-150 L40,-206 M-24,-150 L0,-206 L24,-150', 4, '#2b7f9a');
    sparkle(-92, -190, 30, t, 1); sparkle(96, -130, 26, t, 2); sparkle(20, -232, 22, t, 3);
  });
}
function oilJug(x, y, s, t, pour) {
  at(x, y, s, lerp(0, -1.05, pour), () => {
    path('M-84,-70 H70 L104,-96 L112,-62 L80,-40 Q112,70 50,92 H-50 Q-108,70 -84,-70Z', lg(-90, 0, 100, 0, '#453658', '#17131c', '#453658'), 9);
    line('M-84,-46 q-70,10 -54,70 q12,40 62,34', 22); line('M-84,-46 q-70,10 -54,70 q12,40 62,34', 10, BRASS);
    rect(-58, -14, 100, 52, CREAM, 6, 10); ell(-8, 12, 12, 17, INK, 0); line('M-52,-52 q30,-8 60,-4', 8, 'rgba(255,255,255,.55)');
  });
}
function oilStream(x0, y0, x1, y1, t) { const d = `M${x0},${y0} Q${(x0 + x1) / 2 - 20},${y0 - 10} ${x1},${y1}`; line(d, 40); line(d, 26, '#17131c'); line(d, 5, '#6a5a8a', [26, 30]); for (let i = 0; i < 6; i++) { const k = (t * 2 + i / 6) % 1; ell(x1 + (i % 2 ? 1 : -1) * k * 110, y1 - Math.sin(k * Math.PI) * 60 + k * 30, 16 * (1 - k), 20 * (1 - k), '#17131c', 3); } }
// батончики з пісні: прості обгортки з назвою, без копіювання фірмового дизайну
function chocoBar(x, y, s, rot, name) {
  const brown = name === 'SNICKERS';
  at(x, y, s, rot, () => {
    rect(-60, -250, 120, 116, '#7a4020', 8, 30); line('M-30,-222 q30,20 60,0 M-34,-186 q34,22 68,0', 7, '#a86432'); if (brown) for (let i = 0; i < 6; i++) ell(-30 + (i % 3) * 30, -240 + Math.floor(i / 3) * 40, 11, 9, '#e3b56a', 3);
    path('M-74,-146 l16,-18 16,18 16,-18 16,18 16,-18 16,18 16,-18 16,18 16,-18 V190 l-16,18 -16,-18 -16,18 -16,-18 -16,18 -16,-18 -16,18 -16,-18 -16,18Z', brown ? '#5a2f22' : '#1f1a22', 9);
    rect(-58, -122, 116, 290, brown ? '#2f4a8a' : '#c8323a', 6, 16);
    at(0, 22, 1, -Math.PI / 2, () => text(name, 0, 0, brown ? 52 : 84, brown ? CREAM : GOLDL, INK, 10));
  });
}
function horns(k, t) {
  if (k <= 0) return;
  for (const s of [-1, 1]) at(s * 170, -150, k, s * (.1 + .05 * Math.sin(t * 9)), () => {
    ctx.scale(s, 1); const d = 'M-30,10 C60,0 150,-60 140,-250 C190,-150 200,10 40,60Z';
    path(d, lg(0, -250, 60, 60, '#ff6a3a', RED, DRED), 10); for (const [a, b] of [[60, -18], [98, -58], [122, -112]]) line(`M${a},${b} q26,18 42,44`, 6, DRED);
  });
}
function shades(k, t) {
  if (k <= 0) return;
  const y = lerp(-520, -32, k);
  at(0, y, 1, (1 - k) * .5, () => {
    for (const s of [-1, 1]) { path(`M${s * 12},-48 Q${s * 90},-66 ${s * 168},-44 Q${s * 172},46 ${s * 98},56 Q${s * 26},56 ${s * 12},-48Z`, lg(0, -50, 0, 56, '#17131c', '#2b3a5a'), 14); line(`M${s * 50},-30 l${44},-6 M${s * 46},-8 l24,-3`, 9, 'rgba(255,255,255,.75)'); }
    line('M-18,-42 Q0,-58 18,-42 M-166,-42 L-236,-60 M166,-42 L236,-60', 16);
  });
  if (k > .95) sparkle(128, y - 40, 60, t);
}
// Карл Маркс — піар-менеджер: грива, борода, чорний сюртук, рупор
function marx(x, y, s, t, o = {}) {
  at(x, y, s, Math.sin(t * 5) * .03, () => {
    path('M-230,420 L-210,190 Q-130,90 0,96 Q130,90 210,190 L230,420Z', '#241c2c', 10); path('M-70,110 L0,330 L70,110Z', CREAM, 7); path('M-52,226 L-6,250 L-52,276Z M52,226 L6,250 L52,276Z', INK, 6);
    const hair = 'M-188,40 C-270,-20 -230,-130 -196,-150 C-196,-260 -70,-290 0,-270 C70,-290 196,-260 196,-150 C230,-130 270,-20 188,40 C150,70 110,30 110,0 L-110,0 C-110,30 -150,70 -188,40Z';
    path(hair, '#cfc8bd', 9); hatch(hair, 1.1, 14, '#8a8078', 4);
    const skull = 'M-110,-150 C-120,-240 120,-240 110,-150 C124,-40 80,20 0,24 C-80,20 -124,-40 -110,-150Z';
    const [lx, ly] = o.look || [0, 0], joy = o.joy || 0;
    path(skull, rg(-30, -150, 20, 200, SKINL, SKIN, SKIN3), 9);
    ctx.save(); ctx.clip(new Path2D(skull)); soft(130, -90, 90, 160, DARK, .5); soft(-30, -182, 66, 36, LIGHT, .6);
    for (const s of [-1, 1]) { soft(s * 46, -100, 40, 26, DARK, .26); soft(s * 70, -58, 34, 28, LIGHT, .6); soft(s * 66, -54, 28, 18, '214,70,56', .25 + .5 * joy); }
    ctx.restore();
    for (const sx of [-1, 1]) if (joy > .6) line(`M${sx * 46 - 20},-92 q20,-24 40,0`, 7); else { ell(sx * 46, -96, 20, 15, '#fff6e4', 5); ell(sx * 46 + lx * 9, -96 + ly * 6, 8, 8, INK, 0); ell(sx * 46 + lx * 9 + 3, -99 + ly * 6, 2.5, 2.5, '#fff', 0); } for (const sx of [-1, 1]) at(0, -16 * joy, 1, 0, () => path(`M${sx * 8},-124 Q${sx * 56},-158 ${sx * 96},-126 Q${sx * 54},-134 ${sx * 8},-124Z`, '#6d645c', 6));
    soft(20, -28, 40, 18, DARK, .5); path('M-12,-92 C-12,-60 -36,-50 -26,-34 C-12,-24 12,-24 26,-34 C36,-50 12,-60 12,-92', lg(-34, -60, 34, -30, SKINL, SKIN, SKIN3), 7); soft(-7, -44, 16, 16, LIGHT, .9);
    const talk = o.talk || 0;
    const beard = `M-120,-60 C-170,40 -160,150 -90,186 C-60,236 -20,220 0,${250 + talk * 20} C20,220 60,236 90,186 C160,150 170,40 120,-60 C90,-10 50,-24 0,-22 C-50,-24 -90,-10 -120,-60Z`;
    path(beard, lg(0, -40, 0, 250, '#8a8078', '#e8e2d6'), 9); ctx.save(); ctx.clip(new Path2D(beard)); for (let i = 0; i < 90; i++) { const bx = -160 + rand(i) * 320, by = -20 + rand(i + 4) * 260; line(`M${bx},${by} q${bx * .1},22 ${bx * .04},40`, 3.5, i % 2 ? '#f6f2ea' : '#8a8078'); } ctx.restore();
    ell(0, 34, 34, 8 + talk * 20, '#57161a', 6); path('M0,0 C-30,-18 -76,-4 -86,30 C-50,12 -20,22 0,14 C20,22 50,12 86,30 C76,-4 30,-18 0,0Z', '#a8a096', 7);
  });
  if (o.horn) at(x + o.horn * 190 * s, y + 40 * s, s, -.25 * o.horn, () => { ctx.scale(o.horn, 1); path('M-70,-26 L90,-96 V96 L-70,26Z', RED, 9); rect(-116, -26, 50, 52, CREAM, 7, 10); ell(90, 0, 24, 96, CREAM, 8); rect(-60, 26, 30, 60, INK, 0, 8); for (let i = 0; i < 3; i++) { const k = (t * 2.4 + i / 3) % 1; ctx.save(); ctx.globalAlpha = 1 - k; line(`M${130 + k * 110},${-60 - k * 30} q${34 + k * 20},${60 + k * 30} 0,${120 + k * 60}`, 10, CREAM); ctx.restore(); } });
}
// вигуки «Капитал!»: тривалість кожного
const SHOUTS = [[52.82, 53.72], [57.34, 58.5], [60.47, 61.4], [64.96, 66.15]];
const shoutAt = t => { for (const [a, b] of SHOUTS) if (t >= a - .1 && t < b + .25) return eout(seg(t, a - .1, a + .12)) * (1 - seg(t, b, b + .25)); return 0; };
function shoutStamp(t) {
  for (const [a, b] of SHOUTS) if (t >= a && t < b + .2) {
    const k = back(seg(t, a, a + .16)), out = seg(t, b, b + .2);
    ctx.save(); ctx.globalAlpha = 1 - out;
    at(540 + Math.sin(t * 60) * 5, 1700, lerp(2.2, 1, k), -.04, () => { rect(-430, -92, 860, 184, RED, 12, 28); rect(-406, -70, 812, 140, null, 5, 18); text('КАПИТАЛ!', 0, 6, 138, CREAM, INK, 16); });
    ctx.restore();
  }
}
