// Сцена 7: кабінет Пана Капітала, наїзд і punch-in на монокль
function s07(t, t0, t1) {
  const p = pulse(t), k = seg(t, t0, t1), punch = barT(15);          // 2-й такт сцени
  const inP = t >= punch, z = inP ? lerp(1.55, 1.72, seg(t, punch, t1)) + .05 * p : lerp(1.0, 1.14, eio(seg(t, t0, punch))) + .018 * p;
  const sh = hit(t, punch, 7) * 26;
  ctx.save();
  ctx.translate(W / 2 + rand(Math.floor(t * 30)) * sh - sh / 2, H / 2 + rand(Math.floor(t * 30) + 7) * sh - sh / 2);
  ctx.scale(z, z); ctx.rotate(inP ? -.035 : .008 * Math.sin(t * 2));
  ctx.translate(-W / 2 - (inP ? 40 : 0), -H / 2 - (inP ? -55 : 0));
  rays(540, 700, RED, DRED, t * .12);
  // вікно з містом (паралакс)
  rect(90, 160, 900, 1100, '#e98f3f', 12, 450);
  ctx.save(); ctx.beginPath(); ctx.roundRect(90, 160, 900, 1100, 450); ctx.clip();
  ell(540, 640, 330, 330, YEL, 0); halftone(90, 160, 900, 1100);
  for (const [layer, col, speed, base] of [[0, '#8a4a52', 14, 960], [1, '#4d2f45', 34, 1060]]) {
    for (let i = -1; i < 9; i++) {
      const x = i * 145 - ((t - t0) * speed) % 145, hh = 200 + rand(i + 3 * layer + Math.floor((t - t0) * speed / 145)) * 330;
      rect(x, base - hh, 118, 700, col, 6);
      for (let y = base - hh + 30; y < base + 120; y += 52) for (let c = 0; c < 3; c++)
        if (rand(i * 9 + y + c + beatNo(t) * (c === 1)) > .55) { ctx.fillStyle = YEL; ctx.fillRect(x + 18 + c * 32, y, 17, 25); }
    }
  }
  ctx.restore();
  ctx.beginPath(); ctx.roundRect(90, 160, 900, 1100, 450); ctx.lineWidth = 34; ctx.strokeStyle = '#5a2f22'; ctx.stroke(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
  line('M540,160 V1260', 14, '#5a2f22');
  // монети, що падають за спиною
  for (let i = 0; i < 16; i++) {
    const y = ((t - t0) * (260 + rand(i) * 260) + rand(i + 1) * 2100) % 2100 - 100;
    coin(40 + rand(i + 2) * 1000, y, 30 + rand(i + 4) * 26, rand(i) - .5, t * 6 + i);
  }
  const beat = beatNo(t);
  const laugh = inP ? Math.abs(Math.sin(beatPhase(t) * Math.PI)) : .12 + .2 * p;
  const blink = hit(t, t0 + .9, 0) && t < t0 + 1.02 ? 1 : 0;
  // подих + кивок у долю
  tycoon({
    t, x: 540, y: 900 + 22 * p - 6, s: 1.04, tilt: (beat % 2 ? 1 : -1) * .045 * eout(seg(beatPhase(t), 0, .5)),
    squash: .045 * p, brow: inP ? 28 * p + 10 : 12 * p, lid: inP && beatPhase(t) > .55 && beat % 4 === 3 ? 1 : blink,
    open: laugh, look: inP ? [0, 0] : [Math.sin(t * 2.2), .4], stache: 30 * p, hat: inP ? 90 * hit(t, punch, 5) + 16 * p : 10 * p,
    hatRot: inP ? -.12 * hit(t, punch, 4) : 0, dollar: inP, bow: .12 * p,
  });
  // стіл і гроші
  rect(-100, 1470, 1280, 600, '#5a2f22', 10);
  rect(-100, 1470, 1280, 60, '#7a4630', 8);
  for (const [sx, n, ph] of [[110, 7, 0], [285, 4, 1], [850, 6, 2], [990, 9, 3]]) {
    for (let i = 0; i < n; i++) rect(sx - 75 + rand(i + sx) * 14, 1510 - i * 36 - 14 * pulse(t - ph * .05) * (i / n), 150, 34, i % 2 ? '#8fae6b' : '#7a9c5a', 5, 8);
  }
  // руки: потирає долоні / барабанить
  for (const s of [-1, 1]) {
    const rub = Math.sin(t * Math.PI * 2 / BEAT) * 34;
    const hx = 540 + s * (150 + (inP ? 0 : 40)) + (inP ? rub : 0), hy = inP ? 1400 + s * rub * .4 : 1500 - 46 * Math.max(0, Math.sin(t * Math.PI * 2 / BEAT + s));
    hose(540 + s * 360, 1360, 540 + s * 470, 1640, hx + s * 40, hy - 40, 120, NAVY);
    glove(hx, hy, 1.15, s * (inP ? .9 : .25), -s);
  }
  ctx.restore();
  plaque('ПРИБЫЛЬ!', 540, 175, t, punch + BEAT, YEL, 130);
}
