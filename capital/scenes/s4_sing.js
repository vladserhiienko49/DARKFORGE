// 23.100–30.719: куплет — Капітал співає (губи за огинаючою вокалу), порт, кораблі, літаки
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
function s4(t, t0, t1) {
  const u = t - t0, v = singAt(t), shot = t < barT(10) ? 0 : t < barT(11) ? 1 : 2;
  let z, cx, cy, rot;
  if (shot === 0) { const k = eio(seg(t, t0, barT(10))); z = lerp(.98, 1.14, k); cx = lerp(510, 570, k); cy = lerp(930, 860, k); rot = lerp(-.035, .03, k); }
  else if (shot === 1) { const k = seg(t, barT(10), barT(11)); z = lerp(2.05, 2.3, eout(k)); cx = lerp(580, 545, k); cy = lerp(720, 770, k); rot = lerp(.05, .02, k); }
  else { const k = eio(seg(t, barT(11), t1)); z = lerp(1.25, .96, k); cx = 540; cy = lerp(820, 900, k); rot = lerp(-.03, .025, k); }
  cam(cx, cy, z * (1 + .014 * pulse(t)), rot, () => {
    cam(540 + (cx - 540) * -.25, 960, 1.04, -rot * .8, () => harbor(t, u));
    const sway = Math.sin((t - DROP) / BAR * Math.PI);
    // Робітник осідлав ракету: дальня половина орбіти — за героєм, ближня — перед ним
    const fly = t0 + BAR * 1.15, ang = (t - t0) / (BAR * 2) * Math.PI * 2 - 1.9;
    const enter = eout(seg(t, t0, t0 + .9)), away = ein(seg(t, fly, fly + .7));
    const rp = tt => { const q = (tt - t0) / (BAR * 2) * Math.PI * 2 - 1.9; return [540 + Math.cos(q) * 485, 900 + Math.sin(q) * 520]; };
    const rider = () => {
      if (away >= 1) return;
      let [x, y] = rp(t); x = lerp(lerp(-300, x, enter), 1500, away); y = lerp(lerp(300, y, enter), 150, away);
      const [nx, ny] = rp(t + .05), head = Math.atan2(ny - y, nx - x) + Math.PI / 2, rot = lerp(head, .9, away), sc = .8 + .22 * Math.sin(ang);
      for (let i = 1; i < 7; i++) { const [px, py] = rp(t - i * .07); if (away <= 0 && enter >= 1) { ctx.save(); ctx.globalAlpha = .55 - i * .07; ell(px, py, 30 - i * 2, 30 - i * 2, CREAM, 0); ctx.restore(); } }
      at(x, y, sc, 0, () => {
        rocket(0, 0, 1.25, rot, t);
        worker({ t, x: 0, y: -135, s: .22, tilt: Math.sin(t * 9) * .12, mouth: 'o', open: .8, brow: 40, worry: 1, look: [Math.cos(ang), .2], hat: 110 + 30 * Math.sin(t * 12), legs: t * 16,
          arms: [{ h: [-420, -40 + 110 * Math.sin(t * 11)], pose: 'open' }, { h: [200, 620], pose: 'grip', bend: -1 }] });
      });
    };
    if (Math.sin(ang) < 0) rider();
    pig(590 + sway * 24, 1860 + 12 * pulse(t), 1.04, t, { walk: t * 6 });
    const knock = hit(t, barT(10) + BEAT * 2, 4) * Math.sin((t - barT(10)) * 20);
    capital({
      t, x: 540 + sway * 24, y: 850 + 12 * pulse(t), s: .9, sing: v,
      mood: shot === 1 && beatNo(t) % 8 > 5 ? 'greed' : 'sing', lid: v > .6 ? .5 : .2, brow: v * 22 + 6 * pulse(t),
      look: away < 1 && enter >= 1 && shot !== 1 ? [Math.cos(ang), Math.sin(ang) * .6] : shot === 1 ? [0, 0] : [sway * .8, 0], tilt: sway * .05 + .06 * knock, nod: 14 * v,
      singL: beatNo(t) % 4 < 2 ? v : v * .25, singR: beatNo(t) % 4 < 2 ? v * .25 : v, spread: 14 * v + 20 * knock, fan: .05 * v,
      pull: barPulse(t, 2), reelSpin: barPulse(t, 1.4),
    });
    if (Math.sin(ang) >= 0) rider();
    for (let i = 0; i < 8; i++) { const k = (u * .5 + i / 8) % 1; if (v > .15) { ctx.save(); ctx.globalAlpha = (1 - k) * v; const x = 540 + (i % 2 ? 1 : -1) * (190 + k * 420), y = 990 - k * 320 + Math.sin(k * 8 + i) * 60; coin(x, y, 26 + 22 * k, 0, t * 6 + i); ctx.restore(); } }
    // залпи з кораблів і феєрверк від ракети
    for (const [bt, x] of [[barT(9), 110], [barT(9) + BEAT * 2, 990], [barT(10) + BEAT * 2, 960], [barT(11), 120]]) { smoke(x, 1330, (t - bt) * 1.4, t > bt && t < bt + .8 ? 1.6 : 0, CREAM, 4); boom(x, 1210, t, bt, { kind: 'coin', n: 24, v: 760 }); }
    boom(880, 330, t, fly + .55, { kind: 'conf', n: 40, v: 800, dur: 1.5 });
  });
}
