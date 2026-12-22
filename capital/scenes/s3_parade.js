// 15.481–23.100: парад — Капітал на механічній свині, за ним слон-каса, жираф-кран, восьминіг; Робітник на монеті
function s3(t, t0, t1) {
  const u = t - t0, k = eio(seg(t, barT(5) + BEAT * 2, barT(6) + BEAT * 2)), back2 = eio(seg(t, barT(7), t1));
  const z = lerp(lerp(1.22, .86, k), 1.12, back2), cx = lerp(lerp(560, 300, k), 600, back2), cy = lerp(lerp(1000, 1060, k), 950, back2);
  const scroll = u * 190;
  cam(cx, cy, z * (1 + .012 * pulse(t)), .014 * Math.sin((t - DROP) / BAR * Math.PI), () => {
    skyBg('#3a2a68', '#c24f6e', '#f39a52', '#f6cf7a'); burst(820, 620, t * .05, 'rgba(255,225,150,.18)');
    ell(820, 620, 230, 230, rg(820, 620, 20, 240, '#fff2c0', GOLD), 8); halftone(-500, -400, 2100, 2700);
    for (let i = 0; i < 5; i++) cloud(((rand(i) * 1900 - scroll * .12) % 1900 + 1900) % 1900 - 450, 120 + rand(i + 4) * 420, .6 + rand(i) * .5);
    zeppelin(((900 - scroll * .25) % 2000 + 2000) % 2000 - 400, 300, .8, t); plane(((u * 260) % 2200) - 500, 160, .55, .05);
    ctx.save(); ctx.translate(-400, 0); ctx.scale(1.0, 1); skyline(1300, t, scroll * .25, 11, '#8a4a78', '#9b5a80', 200, 520, 130); skyline(1300, t, scroll * .25 + 800, 12, '#8a4a78', '#9b5a80', 0, 10, 130); skyline(1440, t, scroll * .55, 17, '#5d3a50', '#6d4560', 120, 380, 170); skyline(1440, t, scroll * .55 + 1000, 19, '#5d3a50', '#6d4560', 100, 300, 170); ctx.restore();
    // вулиця
    rect(-500, 1420, 2200, 1100, lg(0, 1420, 0, 1900, '#7a5a58', '#3a2a35'), 10); line('M-500,1475 H1700', 8, CREAM);
    for (let i = -6; i < 20; i++) { const x = i * 150 - (scroll % 150); line(`M${x},1500 L${(x - 540) * 1.6 + 540},2400`, 4, 'rgba(20,10,10,.35)'); rect((x - 540) * 1.3 + 540, 1720, 90, 22, GOLD, 5, 6); }
    // учасники параду
    octopus(210 + 90 * Math.sin(u * .5), 560, .58, t);
    giraffe(-200 + u * 20, 1350, .76, t);
    elephant(-60 + u * 14, 1330 - Math.abs(Math.sin(t * Math.PI / BEAT)) * 14, .66, t);
    const bob = Math.abs(Math.sin(t * Math.PI / BEAT)) * 22;
    pig(690, 1335 - bob, .52, t);
    capital({ t, x: 665, y: 855 - bob * 1.3, s: .43, sing: 0, brow: 8 * pulse(t), tilt: .05 * Math.sin((t - DROP) / BEAT * Math.PI), nod: 14 * pulse(t), pull: barPulse(t, 2), reelSpin: barPulse(t, 1.2) });
    // Робітник їде на монеті-колесі
    at(330 + Math.sin(u * 1.1) * 90, 1610, 1, 0, () => {
      at(0, 90, 1, u * 7, () => { ell(0, 0, 135, 135, GOLD, 10); ell(0, 0, 100, 100, null, 5); text('$', 0, 6, 150); });
      line('M0,90 V-90', 22); worker({ t, x: Math.sin(t * 7) * 10, y: -372, s: .37, tilt: Math.sin(t * Math.PI / BEAT) * .1, mouth: 'o', open: .25 + .2 * pulse(t), worry: 1, look: [.9, -.6] });
    });
    // передній план: грошові квіти
    for (let i = 0; i < 14; i++) { const x = ((i * 205 - scroll * 1.7) % 2870 + 2870) % 2870 - 900; moneyFlower(x, 1790 + rand(i) * 150, 70 + rand(i + 3) * 46, [RED, GOLD, PINK, '#8a4a9e', '#e85a34'][i % 5], t, i, 320); }
    for (let i = 0; i < 16; i++) coin(((rand(i + 7) * 1500 - scroll * .9) % 1500 + 1500) % 1500 - 200, 300 + rand(i) * 1000 + Math.sin(t * 3 + i) * 30, 16 + rand(i + 1) * 14, 0, t * 5 + i);
  });
}
