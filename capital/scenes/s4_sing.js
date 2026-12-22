// 23.100–30.719: куплет — Капітал співає (губи за огинаючою вокалу), порт, кораблі, літаки
function ship(x, y, s, t, i) { at(x, y + Math.sin(t * 2.4 + i) * 9, s, Math.sin(t * 1.7 + i) * .025, () => { for (const [fx, fh] of [[-90, 110], [0, 130], [90, 100]]) { rect(fx - 24, -40 - fh, 48, fh, GOLD, 6); rect(fx - 24, -40 - fh, 48, 30, INK, 4); smoke(fx, -56 - fh, t + i + fx, .7, CREAM, 3); } rect(-190, -52, 380, 52, CREAM, 7, 10); for (let k = 0; k < 11; k++) ell(-160 + k * 32, -26, 8, 8, NAVY, 0); path('M-260,0 L260,0 L200,90 L-220,90Z', lg(0, 0, 0, 90, '#453658', NAVY), 9); line('M-236,42 H232', 14, RED); }); }
function harbor(t, u) {
  skyBg('#14586a', '#3fa89a', '#f6cf7a', '#f39a52'); burst(540, 700, t * .06); halftone(-500, -400, 2100, 2700);
  for (let i = 0; i < 6; i++) cloud(((rand(i) * 1600 + u * (18 + i * 5)) % 1600) - 260, 130 + rand(i + 4) * 620, .6 + rand(i) * .5);
  plane(((u * 230) % 1800) - 300, 250, .7, .1); plane(1400 - ((u * 170) % 1900), 520, .5, -.07, JADE); zeppelin(170 + u * 24, 640, .5, t);
  skyline(1330, t, u * 16, 23, '#8a4a68', '#7a4a78', 260, 640, 108);
  // статуя зі скарбничкою
  at(150, 1330, .8, 0, () => { rect(-70, -130, 140, 130, '#9a8a78', 7); path('M-60,-130 L-36,-380 L36,-380 L60,-130Z', JADE, 8); ell(0, -420, 40, 46, JADE, 7); for (let i = -3; i <= 3; i++) line(`M${i * 12},-456 L${i * 30},-510`, 9, JADE); line('M30,-350 L96,-470', 24, JADE); wpig(104, -510, .42, t); });
  rect(-500, 1320, 2100, 900, lg(0, 1320, 0, 1920, '#2b7f8a', '#163c52'), 9);
  for (let r = 0; r < 9; r++) for (let c = -2; c < 9; c++) { const x = c * 170 + (r % 2) * 85 + Math.sin(t * 2 + r) * 22, y = 1370 + r * 74; line(`M${x},${y} q42,${-22 - r * 2} 84,0`, 6, r % 3 ? 'rgba(243,228,196,.55)' : GOLD); }
  ship(220 + u * 26, 1420, .6, t, 0); ship(980 - u * 34, 1600, .85, t, 2);
}
function s4(t, t0, t1) {
  const u = t - t0, v = singAt(t), shot = t < barT(10) ? 0 : t < barT(11) ? 1 : 2;
  let z, cx, cy, rot;
  if (shot === 0) { const k = eio(seg(t, t0, barT(10))); z = lerp(.98, 1.14, k); cx = lerp(510, 570, k); cy = lerp(930, 860, k); rot = lerp(-.035, .03, k); }
  else if (shot === 1) { const k = seg(t, barT(10), barT(11)); z = lerp(2.05, 2.3, eout(k)); cx = lerp(580, 545, k); cy = lerp(720, 770, k); rot = lerp(.05, .02, k); }
  else { const k = eio(seg(t, barT(11), t1)); z = lerp(1.25, .96, k); cx = 540; cy = lerp(820, 900, k); rot = lerp(-.03, .025, k); }
  cam(cx, cy, z * (1 + .014 * pulse(t)), rot, () => {
    cam(540 + (cx - 540) * -.25, 960, 1.04, -rot * .8, () => harbor(t, u));
    const sway = Math.sin((t - DROP) / BAR * Math.PI);
    pig(590 + sway * 24, 1860 + 12 * pulse(t), 1.04, t);
    capital({
      t, x: 540 + sway * 24, y: 850 + 12 * pulse(t), s: .9, sing: v,
      mood: shot === 1 && beatNo(t) % 8 > 5 ? 'greed' : 'sing', lid: v > .6 ? .5 : .2, brow: v * 22 + 6 * pulse(t),
      look: shot === 1 ? [Math.sin(t * 2), .1] : [sway * .8, 0], tilt: sway * .05, nod: 14 * v,
      singL: beatNo(t) % 4 < 2 ? v : v * .25, singR: beatNo(t) % 4 < 2 ? v * .25 : v, spread: 14 * v, fan: .05 * v,
      pull: barPulse(t, 2), reelSpin: barPulse(t, 1.4),
    });
    for (let i = 0; i < 8; i++) { const k = (u * .5 + i / 8) % 1; if (v > .15) { ctx.save(); ctx.globalAlpha = (1 - k) * v; const x = 540 + (i % 2 ? 1 : -1) * (190 + k * 420), y = 990 - k * 320 + Math.sin(k * 8 + i) * 60; coin(x, y, 26 + 22 * k, 0, t * 6 + i); ctx.restore(); } }
  });
}
