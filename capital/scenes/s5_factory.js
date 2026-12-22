// 30.719–38.338: фабрика. Капітал у центрі керує пресом; Робітник з'являється лише в одному гегу (стає купюрою в його руці)
function noteWorker(t, x, y, s, rot) {
  at(x, y, s, rot, () => {
    rect(-250, -135, 500, 270, '#9fbd7a', 10, 22); rect(-222, -110, 444, 220, null, 5, 14); ell(0, 0, 118, 105, '#e4efc4', 7);
    for (const sx of [-1, 1]) { ell(sx * 178, 0, 46, 46, '#b3cc8a', 5); text('$', sx * 178, 4, 58, '#2f4a2c'); }
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 114, 101, 0, 0, 7); ctx.clip(); worker({ t, x: 0, y: 14, s: .34, body: false, mouth: 'o', open: .4, worry: 1, look: [Math.sin(t * 8), 0] }); ctx.restore(); ell(0, 0, 118, 105, null, 7);
  });
}
function s5(t, t0, t1) {
  const fling = barT(13) + BEAT * 2, flatAt = barT(14), grab = flatAt + BEAT * 1.5, popAt = barT(15), hot = barT(15);
  const u = t - t0, q = beatPhase(t), k = eio(seg(t, t0, barT(13))), k2 = eio(seg(t, grab - BEAT, grab + BEAT)) * (1 - eio(seg(t, popAt - .2, popAt + .5)));
  const z = lerp(lerp(1.75, 1.0, k), 1.2, k2), cx = lerp(540, 600, k2), cy = lerp(lerp(800, 970, k), 850, k2);
  const slam = q < .16 ? eout(q / .16) : 1 - seg(q, .16, .8);
  cam(cx, cy + (q < .12 ? 10 * (1 - q / .12) : 0), z, lerp(.06, 0, k) - .02 * k2, () => {
    ctx.fillStyle = lg(0, 0, 0, H, '#2b1d3a', '#6d2a35', '#3a1d22'); ctx.fillRect(-400, -500, W + 800, H + 1000);
    for (let x = -360; x < 1500; x += 120) for (let y = -460; y < 2300; y += 80) { ctx.strokeStyle = 'rgba(243,228,196,.09)'; ctx.lineWidth = 4; ctx.strokeRect(x + ((y / 80) % 2 ? 60 : 0), y, 120, 80); }
    for (const [x, y, r, d, c] of [[60, 320, 170, 1, '#8a5a3a'], [330, 120, 110, -1, '#6d5573'], [1040, 520, 200, -1, '#8a5a3a'], [40, 1150, 120, 1, '#5b6870'], [900, 150, 90, 1, '#6d5573']]) gear(x, y, r, 14, d * (Math.floor(beatNo(t)) + eout(seg(q, 0, .35))) * .24 * 200 / r, c, 9);
    for (const d of ['M-200,620 H170 V760 H420', 'M1300,1060 H940 V900 H720']) { line(d, 74); line(d, 58, BRASS); line(d, 10, GOLDL); }
    gauge(170, 640, 74, .3 + .6 * slam); gauge(940, 990, 64, .5 + .4 * Math.sin(u * 5)); smoke(200, 500, t * 2, 1.3); smoke(930, 720, t * 1.7, 1.1);
    circus(t, { seed: 2, n: 5, y0: 100, y1: 1100, s: .36, speed: 1.2 });
    // герой
    const holding = t >= grab && t < popAt, lever = slam;
    capital({ t, x: 540 + 10 * Math.sin(u * 2), y: 830 + 16 * slam, s: .76,
      hl: { x: -500, y: 40 + 230 * lever, pose: 'grip', rot: -.3, s: 1.25 },
      hr: holding ? { x: 450, y: 110, pose: 'pinch', rot: -.15, s: 1.3, flip: 1, item: (x, y) => noteWorker(t, x + 30, y - 150, .62, .08 * Math.sin(t * 7)) } : { x: 500, y: 130 - 90 * pulse(t), pose: 'point', rot: .4, s: 1.3 },
      mood: holding ? 'greed' : t > hot ? 'smug' : beatNo(t) % 4 === 3 ? 'angry' : 'smug', brow: 30 * pulse(t, 5) + (holding ? 16 : 0), lid: holding && (t - grab) % .9 > .75 ? .9 : .24,
      look: holding ? [1, .2] : t < flatAt && t > fling ? [lerp(.8, 0, seg(t, fling, flatAt)), lerp(0, 1, seg(t, fling, flatAt))] : [Math.sin(u * 3), .5], tilt: holding ? .1 : .06 * Math.sin((t - DROP) / BEAT * Math.PI), nod: 20 * slam,
      vis: holding ? { o: .25 + .25 * pulse(t, 6), w: 1.25, teeth: 2 } : t > hot ? { o: .7 * pulse(t, 3), w: 1.1 } : null, pull: barPulse(t, 2), reelSpin: barPulse(t, 1.2), spread: 18 * slam });
    // конвеєр і прес унизу: корови стають пачками купюр
    const phase = (t - DROP) / BEAT, step = Math.floor(phase), move = eio(seg(q, .5, 1));
    const PX = 160, py = lerp(1420, 1640, slam), lx = 540 + 10 * Math.sin(u * 2) - .76 * 500, ly = 830 + 16 * slam + .76 * (40 + 230 * lever);
    line(`M${lx},${ly} L${PX},${py - 80}`, 44); line(`M${lx},${ly} L${PX},${py - 80}`, 28, STEEL);
    rect(-500, 1760, 2100, 110, INK, 8, 55); for (let i = -6; i < 18; i++) at(i * 140 + ((step + move) % 1) * 140, 1815, 1, (step + move) * 2.3, () => { ell(0, 0, 40, 40, STEEL, 7); line('M-36,0 H36 M0,-36 V36', 7); });
    for (let i = -2; i <= 3; i++) {
      const x = PX + (i + move) * 420;
      if (!(i > 0 || (i === 0 && q >= .16))) cow(x - 20, 1650, .7, Math.sin(t * 6 + step - i) * .03, t);
      else { for (let j = 0; j < 5; j++) bill(x + (rand(j) - .5) * 26, 1735 - j * 34, 1.0, (rand(j + step - i) - .5) * .25); coin(x + 80, 1735, 30, 0, t * 3); }
    }
    rect(PX - 140, py - 90, 280, 100, lg(PX - 140, 0, PX + 140, 0, DRED, RED, DRED), 11, 18); text('$', PX, py - 38, 90, CREAM, INK); rivets([[PX - 115, py - 66], [PX + 115, py - 66], [PX - 115, py - 14], [PX + 115, py - 14]], 9);
    if (q >= .14 && q < .5) { const s = seg(q, .14, .5); for (let i = 0; i < 10; i++) { const a = Math.PI + i * Math.PI / 9; coin(PX + Math.cos(a) * 420 * s, 1650 + Math.sin(a) * 260 * s + 320 * s * s, 28 * (1 - s * .5), 0, s * 12 + i); } }
    // гег із Робітником
    const WX = 930, WY = 1600, a = (t - DROP) / BEAT * Math.PI;
    if (t < fling) {
      at(WX, WY, 1, a * .5, () => gear(0, 0, 130, 14, 0, '#8a5a3a', 8)); line(`M${WX},${WY} l${Math.cos(a) * 80},${Math.sin(a) * 80}`, 24, STEEL);
      worker({ t, x: 870, y: 1500 + Math.sin(a * 2) * 10, s: .26, tilt: Math.sin(a) * .13, mouth: 'sad', open: pulse(t), lid: .35, worry: 1, look: [-.6, -.8], arms: [{ h: [-440, 300 + Math.sin(t * 8) * 90], pose: 'fist' }, { h: [260, 560], pose: 'grip', bend: -1 }] });
    } else at(WX, WY, 1, 3, () => gear(0, 0, 130, 14, 0, '#8a5a3a', 8));
    if (t >= fling && t < flatAt) { const p = seg(t, fling, flatAt); at(lerp(870, PX, p), lerp(1500, 1620, p) - Math.sin(p * Math.PI) * 330, 1, -p * Math.PI * 4, () => worker({ t, x: 0, y: 0, s: .24, mouth: 'o', open: 1, brow: 50, worry: 1, legs: t * 24, hat: 130 * Math.sin(p * Math.PI), arms: [{ h: [-430, -200], pose: 'open' }, { h: [430, -200], pose: 'open' }] })); }
    if (t >= flatAt + .12 && t < grab) { const p = eio(seg(t, flatAt + .12, grab)); noteWorker(t, lerp(PX, 912, p), lerp(1650, 800, p) + Math.sin(p * Math.PI) * 260, lerp(.4, .5, p), p * Math.PI * 2); }
    if (t >= popAt) { const p = seg(t, popAt, popAt + BEAT * 2.5); if (p < 1) at(lerp(920, 1400, p), lerp(800, 1500, p) - Math.sin(p * Math.PI) * 420, 1, p * Math.PI * 4, () => worker({ t, x: 0, y: 0, s: .26, mouth: 'o', open: .7, brow: 35, legs: t * 20, hat: 190 * Math.sin(p * Math.PI), arms: [{ h: [-440, -120], pose: 'open' }, { h: [440, -120], pose: 'open' }] })); }
    boom(PX, 1680, t, flatAt, { kind: 'bill', n: 26, v: 900 }); boom(920, 800, t, popAt, { kind: 'conf', n: 24, v: 560 });
    if (t > hot) for (const [x, y, d] of [[130, 1000, 0], [960, 1150, .12], [220, 1500, .3]]) { smoke(x, y, (t - hot) * 3 + d, 2, CREAM, 5); boom(x, y, t, hot + d, { kind: 'mix', n: 18, v: 900 }); }
    for (const [dx, dy, d, col] of [[-700, -500, .05, BRASS], [800, -450, .3, STEEL], [-600, 800, .55, '#8a5a3a'], [700, 800, .8, BRASS]]) { const p = seg(t, hot + d, hot + d + .8); if (p > 0 && p < 1) gear((dx < 0 ? 60 : 1020) + dx * p * .5, 1350 + dy * p * .8, 50 + 200 * p * p, 14, p * 9, col, 10); }
    for (let i = 0; i < 9; i++) { const s = (u * .35 + rand(i)) % 1; bill((i % 2 ? 880 : 0) + rand(i + 2) * 200, -200 + s * 1500, .36, s * 7 + i, s * 9); }
  });
}
