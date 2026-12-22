// 15.481–23.100: парад — Капітал на механічній свині, за ним слон-каса, жираф-кран, восьминіг; Робітник на монеті
function s3(t, t0, t1) {
  const u = t - t0, k = eio(seg(t, barT(5) + BEAT * 2, barT(6) + BEAT * 2)), back2 = eio(seg(t, barT(7) + BEAT * 2, t1));
  const jump = barT(4) + BEAT * 2, kaching = barT(5), grab = barT(5) + BEAT * 2, toss = barT(6), pigHit = barT(6) + BEAT * 2, neck = barT(7), slide = barT(7) + BEAT * 2;
  const elX = tt => -60 + (tt - t0) * 14, ox = tt => 210 + 90 * Math.sin((tt - t0) * .5), gx = tt => -200 + (tt - t0) * 20;
  const bob = Math.abs(Math.sin(t * Math.PI / BEAT)) * 22;
  const w = keys(t, [
    [t0, 330, 1250], [jump - .35, 330, 1250], [jump, elX(jump), 1010, -.2, 260], [kaching, elX(kaching), 1030], [kaching + BEAT * 1.4, 500, 380, Math.PI * 4, 200],
    [grab, ox(grab) + 60, 760, Math.PI * 4 + .4], [toss, ox(toss) + 60, 740, Math.PI * 4 - .5], [toss + BEAT, 668, 610, Math.PI * 6, 220], [toss + BEAT * 1.6, 668, 615, Math.PI * 6],
    [pigHit, 900, 1130, Math.PI * 6 + .3, 120], [neck, gx(neck) + 110, 870, Math.PI * 8, 480], [slide, gx(slide) + 110, 880, Math.PI * 8], [slide + BEAT * 1.6, gx(slide) + 60, 1230, Math.PI * 8 - .5], [t1 - .3, 330, 1250, Math.PI * 10, 260]]);
  const follow = seg(t, jump - .3, jump + .3) * (1 - back2);
  const z = lerp(lerp(1.22, .9, k), 1.12, back2) + follow * .14, cx = lerp(lerp(lerp(560, 400, k), 600, back2), w.x, follow * .24), cy = lerp(lerp(lerp(1000, 1040, k), 950, back2), w.y, follow * .28);
  const scroll = u * 240;
  cam(cx, cy, z * (1 + .016 * pulse(t)), .022 * Math.sin((t - DROP) / BAR * Math.PI), () => {
    skyBg('#3a2a68', '#c24f6e', '#f39a52', '#f6cf7a'); burst(820, 620, t * .09, 'rgba(255,225,150,.18)');
    ell(820, 620, 230 + 14 * pulse(t), 230 + 14 * pulse(t), rg(820, 620, 20, 240, '#fff2c0', GOLD), 8); halftone(-500, -400, 2100, 2700);
    for (let i = 0; i < 5; i++) cloud(((rand(i) * 1900 - scroll * .12) % 1900 + 1900) % 1900 - 450, 120 + rand(i + 4) * 420, .6 + rand(i) * .5);
    for (let i = 0; i < 4; i++) skyRocket(t, barT(4 + i) + BEAT * (i % 2 ? 1 : 3), 100 + i * 260, 1200, 120 + ((i * 337) % 850), 260 + (i % 2) * 200, i);
    zeppelin(((900 - scroll * .25) % 2000 + 2000) % 2000 - 400, 300, .8, t); plane(((u * 330) % 2200) - 500, 160, .55, .05); plane(1500 - ((u * 250) % 2200), 420, .38, -.08, JADE);
    // будинки пританцьовують
    ctx.save(); ctx.translate(-400, 1440); ctx.scale(1, 1 + .06 * pulse(t)); ctx.translate(0, -1440); skyline(1300, t, scroll * .25, 11, '#8a4a78', '#9b5a80', 200, 520, 130); skyline(1300, t, scroll * .25 + 800, 12, '#8a4a78', '#9b5a80', 0, 10, 130); ctx.restore();
    ctx.save(); ctx.translate(-400, 1440); ctx.scale(1, 1 + .1 * pulse(t + BEAT / 2)); ctx.translate(0, -1440); skyline(1440, t, scroll * .55, 17, '#5d3a50', '#6d4560', 120, 380, 170); skyline(1440, t, scroll * .55 + 1000, 19, '#5d3a50', '#6d4560', 100, 300, 170); ctx.restore();
    // вулиця
    rect(-500, 1420, 2200, 1100, lg(0, 1420, 0, 1900, '#7a5a58', '#3a2a35'), 10); line('M-500,1475 H1700', 8, CREAM);
    for (let i = -6; i < 20; i++) { const x = i * 150 - (scroll % 150); line(`M${x},1500 L${(x - 540) * 1.6 + 540},2400`, 4, 'rgba(20,10,10,.35)'); rect((x - 540) * 1.3 + 540, 1720, 90, 22, GOLD, 5, 6); }
    // учасники параду
    octopus(ox(t), 560, .58, t);
    giraffe(gx(t), 1350 + 26 * hit(t, neck, 5) * Math.sin((t - neck) * 24), .76, t);
    const kick = Math.sin(seg(t, kaching, kaching + .4) * Math.PI);
    elephant(elX(t), 1330 - Math.abs(Math.sin(t * Math.PI / BEAT)) * 14 - kick * 70, .66, t);
    if (kick > 0) rect(elX(t) - 70, 1130 - kick * 190, 140, 50, BRASS, 8, 8);
    pig(690 + 20 * Math.sin(u * 2), 1335 - bob - 30 * hit(t, pigHit, 4), .52, t, { rot: -.12 * hit(t, pigHit, 3) * Math.sin((t - pigHit) * 16) });
    capital({ t, x: 665 + 20 * Math.sin(u * 2), y: 855 - bob * 1.3, s: .43, sing: 0, brow: 8 * pulse(t), tilt: .05 * Math.sin((t - DROP) / BEAT * Math.PI) + .14 * hit(t, toss + BEAT, 3) * Math.sin((t - toss) * 18), nod: 14 * pulse(t), pull: barPulse(t, 2), reelSpin: barPulse(t, 1.2),
      look: [clamp((w.x - 665) / 250, -1, 1), clamp((w.y - 700) / 300, -1, 1)], spread: 24 * hit(t, toss + BEAT, 3) });
    // колесо-монета (порожнє, поки Робітник літає)
    const wx = 330 + Math.sin(u * 1.1) * 40;
    at(wx, 1700, 1, u * 9, () => { ell(0, 0, 135, 135, GOLD, 10); ell(0, 0, 100, 100, null, 5); text('$', 0, 6, 150); });
    const onWheel = t < jump - .35 || t > t1 - .3, wig = Math.sin(t * 17);
    at(onWheel ? wx : w.x, onWheel ? 1270 + Math.sin(t * 9) * 8 : w.y, 1, onWheel ? Math.sin(t * Math.PI / BEAT) * .1 : w.rot, () => worker({ t, x: 0, y: 0, s: .34, mouth: 'o', open: .35 + .4 * pulse(t), worry: 1, look: [Math.sin(t * 5), -.4],
      brow: 25, hat: !onWheel ? 60 + 30 * wig : 0, legs: onWheel ? Math.sin(t * 9) * .5 : t * 19,
      arms: t > grab && t < toss ? [{ h: [-150, -330], pose: 'grip' }, { h: [430, 120 + 90 * wig], pose: 'open' }]
        : [{ h: [-430, (onWheel ? 300 : 0) + 110 * wig], pose: 'open' }, { h: [430, (onWheel ? 300 : 0) - 110 * wig], pose: 'open' }] }));
    if (t > grab && t < toss) { hose(ox(t), 640, ox(t) + 150, 620, w.x - 20, w.y - 110, 34, '#a5466a'); hose(ox(t) + 40, 650, ox(t) + 180, 760, w.x + 30, w.y + 60, 28, '#a5466a'); }
    boom(elX(kaching), 1110, t, kaching, { kind: 'coin', n: 30, v: 850 });
    boom(elX(toss) + 270, 1470, t, toss, { kind: 'mix', n: 26, v: 900 });
    boom(668, 640, t, toss + BEAT, { kind: 'bill', n: 16, v: 600 });
    boom(900, 1210, t, pigHit, { kind: 'coin', n: 16, v: 560 });
    boom(gx(neck) + 110, 930, t, neck, { kind: 'bill', n: 14, v: 520 });
    // передній план: грошові квіти
    for (let i = 0; i < 14; i++) { const x = ((i * 205 - scroll * 1.7) % 2870 + 2870) % 2870 - 900; moneyFlower(x, 1790 + rand(i) * 150 - 40 * pulse(t + i * .1), 70 + rand(i + 3) * 46, [RED, GOLD, PINK, '#8a4a9e', '#e85a34'][i % 5], t, i, 320); }
    for (let i = 0; i < 16; i++) coin(((rand(i + 7) * 1500 - scroll * .9) % 1500 + 1500) % 1500 - 200, 300 + rand(i) * 1000 + Math.sin(t * 3 + i) * 30, 16 + rand(i + 1) * 14, 0, t * 5 + i);
  });
}
