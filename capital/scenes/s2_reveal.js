// 7.862–15.481: явлення Капітала — один довгий кінематографічний відліт від ока до повної фігури
function world2(t) {
  skyBg('#10474f', '#2b938a', '#f3b765', '#e8678a'); burst(540, 760, t * .09); halftone(-600, -600, W + 1200, H + 1200);
}
function s2(t, t0, t1) {
  const b = (t - t0) / BEAT;
  const k1 = eio(seg(t, t0 + .2, barT(1) + .5)), k2 = eio(seg(t, barT(1) + BEAT * 2, barT(3)));
  const z = lerp(lerp(3.3, 1.65, k1), .94, k2) * (1 + .025 * barPulse(t));
  const cy = lerp(lerp(826, 700, k1), 930, k2), cx = lerp(600, 540, k1);
  const drift = eio(seg(t, barT(3), t1));
  cam(cx + drift * 30, cy - drift * 30, z * (1 + drift * .05), lerp(-.07, 0, k1) + .02 * drift, () => {
    world2(t);
    for (let i = 0; i < 6; i++) cloud(((rand(i) * 1500 + t * (14 + i * 4)) % 1500) - 200, 300 + rand(i + 8) * 900, .55 + rand(i + 2) * .5);
    plane(((t - t0) * 210) % 1500 - 200, 330, .7, .08); plane(1300 - ((t - t0) * 160) % 1500, 210, .45, -.1);
    skyline(1650, t, (t - t0) * 12, 3, '#7a4a68', '#8d5a70', 200, 520);
    const rise = eout(seg(t, barT(2) - BEAT, barT(2) + BEAT));
    if (rise > 0) pig(590, lerp(2500, 1665, rise), .86, t, { walk: t * 4 });
    const open = seg(t, t0 + BEAT * .6, t0 + BEAT * 1.4);
    capital({
      t, x: 540, y: 850, s: .74,
      lid: lerp(1, .24, eout(open)), mood: b > 2 && b < 4 ? 'greed' : 'smug', brow: 20 * hit(t, t0 + BEAT, 3) + 6 * pulse(t),
      spread: -176 * (1 - back(seg(t, t0 + BEAT * 3, t0 + BEAT * 4.4))),
      build: clamp((b - 3.2) / 1.0, 0, 4),
      arms: clamp((t - barT(2)) / BEAT * .9, 0, 4),
      spin: t < t0 + BEAT * .6 ? 0 : 0, tilt: Math.sin((t - DROP) / BAR * Math.PI) * .035 * k2,
      nod: 10 * pulse(t), sing: 0, look: b < 3 ? [Math.sin(b * 2.4), 0] : [0, 0], reelSpin: t > barT(3) && t < barT(3) + 1.3 ? clamp(1.1 - (t - barT(3)) * .75) : 0, pull: hit(t, barT(3), 3.5),
    });
    for (let i = 0; i < 14; i++) { const k = ((t * .22 + rand(i)) % 1); bill(rand(i + 3) * 1200 - 60 + Math.sin(t + i) * 60, -200 + k * 2300, .45 + rand(i + 6) * .25, t + i, t * 4 + i); }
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
