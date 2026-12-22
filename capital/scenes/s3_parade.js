// 15.481–23.100: парад — Капітал на механічній свині диригує; навколо цирк
function s3(t, t0, t1) {
  const u = t - t0, beat = Math.floor((t - DROP) / BEAT), q = beatPhase(t), bob = Math.abs(Math.sin(t * Math.PI / BEAT)) * 24;
  const near = eio(seg(t, barT(5) + BEAT * 2, barT(5) + BEAT * 3.2)) * (1 - eio(seg(t, barT(6), barT(6) + BEAT))), wide = eio(seg(t, barT(6) + BEAT, barT(7)));
  const orb = Math.sin(seg(t, barT(6), t1) * Math.PI * 2), scroll = u * 240;
  const z = lerp(lerp(lerp(1.14, .98, eio(seg(t, t0, barT(5)))), 1.75, near), lerp(.98, 1.16, eio(seg(t, barT(7), t1))), wide);
  const cy = lerp(lerp(990, 800, near), 990, wide), cx = 540 + orb * 40;
  // чотири пози на чотири такти — кожна дві долі
  const phase = Math.floor(beat / 2) % 4, pose = back(clamp(((beat % 2) * BEAT + q * BEAT) / (BEAT * .9)));
  const P = [
    { hl: { x: -500, y: 40, pose: 'open', rot: -.55 }, hr: null },
    { hl: { x: -330, y: 300, pose: 'point', rot: -.5, s: 1.35 }, hr: { x: 500, y: 40, pose: 'thumb', rot: .35, flip: 1 } },
    { hl: null, hr: { x: 470, y: -40, pose: 'open', rot: .5 } },
    { hl: { x: -470, y: 120, pose: 'thumb', rot: -.25, flip: -1 }, hr: { x: 470, y: 120, pose: 'point', rot: .3 } },
  ][((phase % 4) + 4) % 4];
  const g = (h, sx) => h && { ...h, x: lerp(sx * 330, h.x, pose), y: lerp(260, h.y, pose) };
  cam(cx, cy, z * (1 + .018 * pulse(t)), .025 * Math.sin((t - DROP) / BAR * Math.PI), () => {
    ctx.save(); ctx.translate(-orb * 90, 0);
    skyBg('#3a2a68', '#c24f6e', '#f39a52', '#f6cf7a'); burst(540, 640, t * .11, 'rgba(255,225,150,.2)');
    ell(540, 660, 360 + 18 * pulse(t), 360 + 18 * pulse(t), rg(540, 660, 30, 380, '#fff2c0', GOLD), 8); halftone(-500, -400, 2100, 2700);
    for (let i = 0; i < 5; i++) cloud(((rand(i) * 1900 - scroll * .12) % 1900 + 1900) % 1900 - 450, 120 + rand(i + 4) * 420, .6 + rand(i) * .5);
    circus(t, { seed: 4, n: 7, y0: 120, y1: 1000, s: .46, speed: 1.3, tumble: true });
    for (let i = 0; i < 4; i++) skyRocket(t, barT(4 + i) + BEAT * (i % 2 ? 1 : 3), 100 + i * 260, 1200, 100 + ((i * 337) % 880), 240 + (i % 2) * 180, i);
    zeppelin(((900 - scroll * .25) % 2000 + 2000) % 2000 - 400, 260, .7, t); plane(((u * 330) % 2200) - 500, 130, .5, .05);
    ctx.save(); ctx.translate(0, 1440); ctx.scale(1, 1 + .07 * pulse(t)); ctx.translate(0, -1440); skyline(1330, t, scroll * .25, 11, '#8a4a78', '#9b5a80', 200, 480, 130); ctx.restore();
    ctx.save(); ctx.translate(0, 1440); ctx.scale(1, 1 + .11 * pulse(t + BEAT / 2)); ctx.translate(0, -1440); skyline(1450, t, scroll * .55, 17, '#5d3a50', '#6d4560', 100, 340, 170); ctx.restore();
    ctx.restore();
    // вулиця
    rect(-500, 1420, 2200, 1100, lg(0, 1420, 0, 1900, '#7a5a58', '#3a2a35'), 10); line('M-500,1475 H1700', 8, CREAM);
    for (let i = -6; i < 20; i++) { const x = i * 150 - (scroll % 150); line(`M${x},1500 L${(x - 540) * 1.6 + 540},2400`, 4, 'rgba(20,10,10,.35)'); rect((x - 540) * 1.3 + 540, 1720, 90, 22, GOLD, 5, 6); }
    // свита по боках і позаду
    const march = x => ((x % 2100) + 2100) % 2100 - 500;
    octopus(march(900 - u * 60), 640, .44, t);
    elephant(march(330 + u * 50), 1340 - Math.abs(Math.sin(t * Math.PI / BEAT)) * 14, .52, t);
    giraffe(march(1400 + u * 50), 1370, .6, t);
    // головний герой
    pig(545, 1470 - bob, .74, t);
    capital({ t, x: 540 + 14 * Math.sin(u * 2.4), y: 880 - bob * 1.4, s: .7, hl: g(P.hl, -1), hr: g(P.hr, 1),
      mood: phase === 1 ? 'greed' : near > .5 && q < .5 ? 'angry' : 'smug', brow: 34 * pulse(t, 4) * (beat % 2 ? 1 : -.4), lid: near > .5 ? .45 : beat % 8 === 6 ? .9 : .24,
      look: phase % 2 ? [Math.sin(t * 5), -.3] : [0, 0], tilt: .09 * Math.sin((t - DROP) / BEAT * Math.PI), nod: 22 * pulse(t), spread: 26 * barPulse(t, 3), fan: .1 * Math.sin((t - DROP) / BEAT * Math.PI),
      spin: 0, sy: 1 + .04 * pulse(t), pull: barPulse(t, 2), reelSpin: barPulse(t, 1.2), vis: phase === 2 ? { o: .5 * pose, w: 1.2 } : null });
    // Робітник — одне коротке камео: злітає з каси слона
    const w0 = barT(4) + BEAT * 2, k = seg(t, w0, w0 + BEAT * 4);
    if (k > 0 && k < 1) { const x = lerp(-150, 1250, k), y = 780 - Math.sin(k * Math.PI) * 560; at(x, y, 1, k * Math.PI * 4, () => worker({ t, x: 0, y: 0, s: .22, mouth: 'o', open: .8, brow: 35, legs: t * 18, hat: 200 * Math.sin(k * Math.PI), arms: [{ h: [-430, -120], pose: 'open' }, { h: [430, -120], pose: 'open' }] })); }
    boom(100, 1100, t, w0, { kind: 'coin', n: 22, v: 700 });
    boom(540, 320, t, barT(5), { kind: 'coin', n: 34, v: 950, s: 1.2 });
    boom(150, 560, t, barT(6) + BEAT * 2, { kind: 'conf', n: 26, v: 700 }); boom(940, 560, t, barT(7), { kind: 'bill', n: 18, v: 700 });
    flyBy(t, barT(5) + BEAT * 3, 'sausage', 1640, -1, 1.0, 1.5); flyBy(t, barT(7) + BEAT, 6, 150, 1, 1.4, 1.1);
    // передній план: грошові квіти
    for (let i = 0; i < 14; i++) { const x = ((i * 205 - scroll * 1.7) % 2870 + 2870) % 2870 - 900; moneyFlower(x, 1800 + rand(i) * 150 - 40 * pulse(t + i * .1), 70 + rand(i + 3) * 46, [RED, GOLD, PINK, '#8a4a9e', '#e85a34'][i % 5], t, i, 320); }
  });
}
