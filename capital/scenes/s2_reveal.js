// 7.862–15.481: явлення Капітала — один довгий кінематографічний відліт від ока до повної фігури
function world2(t) {
  skyBg('#10474f', '#2b938a', '#f3b765', '#e8678a'); burst(540, 760, t * .09); halftone(-600, -600, W + 1200, H + 1200);
}
function s2(t, t0, t1) {
  const b = (t - t0) / BEAT;
  const k1 = eio(seg(t, t0 + .5, barT(1) + .5)), k2 = eio(seg(t, barT(1) + BEAT * 2, barT(3)));
  const z = lerp(lerp(3.3, 1.65, k1), .94, k2) * (1 + .025 * barPulse(t));
  const cy = lerp(lerp(826, 700, k1), 930, k2), cx = lerp(600, 540, k1);
  const drift = eio(seg(t, barT(3), t1)), orb = Math.sin(seg(t, barT(2), t1) * Math.PI * 2);   // обліт: фон і герой рухаються назустріч
  const splat = t0 + .48, blow = barT(1), lever = barT(3), launch = lever + BEAT;
  const w = keys(t, [
    [t0, 1250, 300, 0], [splat, 592, 822, Math.PI * 4, 260], [splat + .75, 600, 965, Math.PI * 4 + .15], [blow, 600, 975, Math.PI * 4], [blow + BEAT * 1.5, -340, 300, -3, 220],
    [lever - BEAT * 1.5, 1300, 700, 0], [lever, 705, 1130, Math.PI * 2, 260], [lever + .3, 720, 1300, Math.PI * 2 + .3], [launch, 725, 1310, Math.PI * 2 + .3], [launch + BEAT * 1.6, 1420, 300, Math.PI * 6, 300]]);
  const flat = t > splat && t < splat + .18 ? 1 - (t - splat) / .18 : 0;
  const blowing = hit(t, blow, 5);
  cam(cx + drift * 30, cy - drift * 30, z * (1 + drift * .05), lerp(-.07, 0, k1) + .02 * drift + .025 * orb, () => {
    ctx.save(); ctx.translate(-orb * 110, 0); world2(t);
    for (let i = 0; i < 6; i++) cloud(((rand(i) * 1500 + t * (30 + i * 9)) % 1500) - 200, 300 + rand(i + 8) * 900, .55 + rand(i + 2) * .5);
    circus(t, { seed: 0, n: 7, y0: 140, y1: 1250, s: .46, speed: 1.6 });
    skyline(1650, t, (t - t0) * 40, 3, '#7a4a68', '#8d5a70', 200, 520);
    ctx.restore();
    const pa = (t - t0) * 2.6;
    const orbiters = front => { for (let i = 0; i < 3; i++) { const a = pa + i * 2.09; if ((Math.sin(a) > 0) !== front) continue; plane(540 + Math.cos(a) * 480, 560 + Math.sin(a) * 180, .42 + .16 * Math.sin(a), Math.cos(a) * .2, i % 2 ? JADE : RED); } };
    if (t > barT(1)) orbiters(false);
    const rise = eout(seg(t, barT(2) - BEAT, barT(2) + BEAT));
    if (rise > 0) pig(590, lerp(2500, 1665, rise), .86, t, { walk: t * 6, rot: .05 * Math.sin((t - lever) * 18) * hit(t, lever + .3, 3) });
    const open = seg(t, t0 + BEAT * .4, t0 + BEAT);
    // жести: тицяє пальцем у глядача, потім великий палець догори
    const point = t > barT(2) + BEAT * 2 && t < barT(3), thumb = t > barT(3) + BEAT * 1.5;
    capital({
      t, x: 540 + orb * 36, hl: point ? { x: -440 - 30 * pulse(t), y: 210, pose: 'point', rot: -.35, s: 1.35 } : thumb ? { x: -440, y: 230 - 50 * pulse(t), pose: 'thumb', rot: -.2, s: 1.35, flip: -1 } : null, y: 850 + 26 * hit(t, splat, 6) * Math.sin((t - splat) * 30), s: .74,
      lid: t > barT(2) + BEAT * 3 && t < barT(2) + BEAT * 3.6 ? .9 : lerp(1, .24, eout(open)) * (1 - hit(t, splat, 2)), vis: blowing > .25 ? { o: blowing * .7, w: .7, r: 1 } : t > lever + .3 && t < launch + .9 ? { o: .75, w: 1.15 } : null, mood: t > splat && t < blow ? 'angry' : b > 6 && b < 7 ? 'greed' : 'smug', brow: 26 * hit(t, splat, 2) + 6 * pulse(t),
      spread: -176 * (1 - back(seg(t, t0 + BEAT * 3, t0 + BEAT * 4.4))) + 30 * hit(t, lever + .3, 3) * Math.sin((t - lever) * 16),
      build: clamp((b - 3.2) / 1.0, 0, 4),
      arms: clamp((t - barT(2)) / BEAT * 1.5, 0, 4),
      tilt: Math.sin((t - DROP) / BAR * Math.PI) * .035 * k2 - .12 * blowing,
      nod: 10 * pulse(t), sing: .55 * blowing, look: [clamp((w.x - 540) / 260, -1, 1), clamp((w.y - 830) / 300, -1, 1)],
      reelSpin: t > lever + .2 && t < lever + 1.5 ? clamp(1.2 - (t - lever) * .75) : 0, pull: eio(seg(t, lever, lever + .3)) * (1 - seg(t, launch, launch + .2)),
    });
    if (t > barT(1)) orbiters(true);
    // Робітник: влітає в монокль, здувається, стрибає по короні й важелю
    if (t < blow + BEAT * 1.4 || (t > lever - BEAT * 1.4 && t < launch + BEAT * 1.5)) {
      const sq = flat * .5, air = w.i !== 3 && w.i !== 8;
      at(w.x, w.y, 1, w.rot, () => worker({ t, x: 0, y: 0, s: .2, squash: sq, mouth: 'o', open: .7, brow: 40, worry: 1, hat: 190 * w.air + 20 * pulse(t), legs: air ? t * 20 : 0,
        look: [Math.sin(t * 7), 0], arms: t > splat && t < blow ? [{ h: [-440, 150], pose: 'open' }, { h: [440, 150], pose: 'open' }]
          : t > lever && t < launch ? [{ h: [-330, 620], pose: 'grip' }, { h: [330, 620], pose: 'grip' }]
          : [{ h: [-400 - 40 * Math.sin(t * 17), -60 + 120 * Math.sin(t * 13)], pose: 'open' }, { h: [400 + 40 * Math.sin(t * 15), -60 - 120 * Math.sin(t * 13)], pose: 'open' }] }));
      if (t > splat + .05 && t < blow) dizzy(w.x, w.y - 75, t, 62);
    }
    boom(590, 830, t, splat, { kind: 'conf', n: 16, v: 420, s: .5 });
    boom(540, 1265, t, lever + .3, { kind: 'coin', n: 44, v: 1100, s: 1.1, dur: 1.5 });
    skyRocket(t, barT(2) + BEAT, 450, 520, 170, 180, 1);
    flyBy(t, barT(1) + BEAT * 2, 'boot', 1620, 1, 1.1, 1.7); flyBy(t, barT(2) + BEAT * 2.5, 'fork', 170, -1, 1.0, 1.5); skyRocket(t, lever + BEAT, 640, 520, 920, 190, 4);
    for (let i = 0; i < 14; i++) { const k = ((t * .3 + rand(i)) % 1); bill(rand(i + 3) * 1200 - 60 + Math.sin(t + i) * 60, -200 + k * 2300, .45 + rand(i + 6) * .25, t + i, t * 4 + i); }
  });
  // назва на стрічці
  const ta = barT(2) + BEAT * 2;
  if (t > ta) {
    const k = back(seg(t, ta, ta + .4));
    at(540, 1745, k * (1 + .025 * pulse(t)), -.035, () => {
      for (const s of [-1, 1]) path(`M${s * 400},-60 L${s * 530},-40 L${s * 480},20 L${s * 530},96 L${s * 380},90Z`, DRED, 9);
      path('M-440,-105 Q0,-150 440,-105 L425,75 Q0,40 -425,75Z', lg(0, -130, 0, 80, '#fff1d0', CREAM, '#e3c795'), 11);
      line('M-405,-80 Q0,-120 405,-80 M-398,48 Q0,14 398,48', 5, RED);
      text('КАПИТАЛ', 6, -20, 150, GOLD2); text('КАПИТАЛ', 0, -26, 150, INK);
      for (const s of [-1, 1]) gear(s * 462, -20, 44, 12, s * t * 2);
    });
  }
}
