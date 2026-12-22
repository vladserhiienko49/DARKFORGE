// 30.719–38.338: усередині корони — фабрика: корови під пресом стають купюрами, Робітник крутить колесо
function s5(t, t0, t1) {
  const spin0 = barT(13) + BEAT * 2, fling = barT(14) - BEAT * .9, flatAt = barT(14) + .09, popAt = barT(14) + BEAT * 3, backW = barT(15);
  const u = t - t0, q = beatPhase(t), k = eio(seg(t, t0, barT(13))), k2 = eio(seg(t, barT(13) + BEAT * 2, barT(14) + BEAT)), k3 = eio(seg(t, barT(15), t1));
  const z = lerp(lerp(lerp(1.7, 1.0, k), 1.42, k2), .92, k3), cx = lerp(lerp(540, 480, k2), 540, k3), cy = lerp(lerp(lerp(520, 960, k), 1130, k2), 960, k3);
  const slam = q < .16 ? eout(q / .16) : 1 - seg(q, .16, .8);       // прес б'є в долю
  cam(cx + (q < .12 ? (rand(beatNo(t)) - .5) * 14 : 0), cy + (q < .12 ? 10 * (1 - q / .12) : 0), z, lerp(.06, 0, k) - .02 * k2 + .02 * k3, () => {
    ctx.fillStyle = lg(0, 0, 0, H, '#2b1d3a', '#6d2a35', '#3a1d22'); ctx.fillRect(-400, -500, W + 800, H + 1000);
    for (let x = -360; x < 1500; x += 120) for (let y = -460; y < 2300; y += 80) { ctx.strokeStyle = 'rgba(243,228,196,.09)'; ctx.lineWidth = 4; ctx.strokeRect(x + ((y / 80) % 2 ? 60 : 0), y, 120, 80); }
    for (const [x, y, r, d, c] of [[60, 320, 170, 1, '#8a5a3a'], [330, 140, 110, -1, '#6d5573'], [1040, 760, 200, -1, '#8a5a3a'], [40, 1150, 120, 1, '#5b6870'], [900, 150, 90, 1, '#6d5573']]) gear(x, y, r, 14, d * (Math.floor(beatNo(t)) + eout(seg(q, 0, .35))) * .24 * 200 / r, c, 9);
    // велике вікно з оком Капітала
    at(770, 380, 1, 0, () => {
      ell(0, 0, 230, 230, BRASS, 12); rivets(Array.from({ length: 16 }, (_, i) => [Math.cos(i * .393) * 210, Math.sin(i * .393) * 210]), 11); ell(0, 0, 188, 188, SKIN, 8);
      ctx.save(); ctx.beginPath(); ctx.arc(0, 0, 184, 0, 7); ctx.clip();
      const blink = (u % 2.9) > 2.75 ? 1 : 0, lx = Math.sin(u * 1.7) * 50;
      path('M-150,0 Q0,-120 150,0 Q0,100 -150,0Z', '#fff6e4', 9); ctx.save(); ctx.clip(new Path2D('M-150,0 Q0,-120 150,0 Q0,100 -150,0Z')); ell(lx, 0, 66, 66, '#8a5a2c', 6); for (let i = 0; i < 18; i++) line(`M${lx},0 l${Math.cos(i * .35) * 60},${Math.sin(i * .35) * 60}`, 3, '#5a3718'); ell(lx, 0, 34, 34, INK, 0); text('$', lx, 4, 50, GOLD); ell(lx + 24, -24, 14, 14, '#fff', 0); if (blink) rect(-160, -130, 320, 250, SKIN, 0); ctx.restore();
      path('M-170,-104 Q-10,-200 170,-100 L160,-70 Q0,-150 -160,-72Z', HAIRD, 6); ctx.restore(); line('M-150,-100 q40,-60 110,-70', 12, 'rgba(255,255,255,.6)');
    });
    // труби з тиском
    for (const d of ['M-200,620 H170 V760 H420', 'M1300,1060 H940 V900 H720', 'M250,-300 V520 H470']) { line(d, 74); line(d, 58, BRASS); line(d, 10, GOLDL); }
    gauge(170, 640, 74, .3 + .6 * slam); gauge(940, 990, 64, .5 + .4 * Math.sin(u * 5)); smoke(420, 740, t * 2, 1.3); smoke(720, 880, t * 1.7, 1.1);
    // прес
    const py = lerp(500, 1105, slam);
    rect(470, 40, 140, py - 40 - 60, lg(470, 0, 610, 0, STEELD, STEEL, '#c8d2d6', STEELD), 9);
    for (let y = 120; y < py - 100; y += 90) line(`M470,${y} H610`, 6);
    // конвеєр: корови підходять, після удару виходять пачками купюр
    const phase = ((t - DROP) / BEAT), step = Math.floor(phase), move = eio(seg(q, .5, 1));
    rect(-500, 1280, 2100, 120, INK, 8, 60); for (let i = -6; i < 18; i++) at(i * 140 + ((step + move) % 1) * 140, 1340, 1, (step + move) * 2.3, () => { ell(0, 0, 44, 44, STEEL, 7); line('M-40,0 H40 M0,-40 V40', 7); });
    for (let i = -2; i <= 2; i++) {
      const x = 540 + (i + move - (q < .5 ? 0 : 0)) * 420;
      const pressed = i > 0 || (i === 0 && q >= .16);
      if (!pressed) cow(x - 20, 1140, .9, Math.sin(t * 6 + step - i) * .03, t);
      else if (!(x > 330 && x < 930 && t >= flatAt && t < popAt + .2)) { for (let j = 0; j < 7; j++) bill(x + (rand(j) - .5) * 26, 1248 - j * 40, 1.15, (rand(j + step - i) - .5) * .25); coin(x + 90, 1255, 34, 0, t * 3); }
    }
    rect(330, py - 110, 420, 130, lg(330, 0, 750, 0, DRED, RED, DRED), 11, 20); hatch('M330,' + (py - 110) + ' h420 v130 h-420Z', .8, 24, 'rgba(0,0,0,.25)', 5, 900, 540, py); text('$', 540, py - 44, 120, CREAM, INK); rivets([[360, py - 80], [720, py - 80], [360, py - 10], [720, py - 10]], 11);
    if (q >= .14 && q < .5) { const s = seg(q, .14, .5); for (let i = 0; i < 12; i++) { const a = Math.PI + i * Math.PI / 11; coin(540 + Math.cos(a) * 560 * s, 1180 + Math.sin(a) * 420 * s + 500 * s * s, 30 * (1 - s * .5), 0, s * 12 + i); } star(540, 1250, 260 * (1 - s), GOLDL, t, 10); }
    // колесо
    const a = (t - DROP) / BEAT * Math.PI * (1 + 1.4 * seg(t, spin0, fling)) , WX = 840, WY = 1690;
    at(WX, WY, 1, a * .5, () => { gear(0, 0, 215, 18, 0, '#8a5a3a', 10); });
    const hx = WX + Math.cos(a) * 125, hy = WY + Math.sin(a) * 125;
    line(`M${WX},${WY} L${hx},${hy}`, 46); line(`M${WX},${WY} L${hx},${hy}`, 28, STEEL); ell(hx, hy, 30, 30, BRASS, 8);
    if (t < spin0 || t >= backW) {
      const bx = 420, by = 1560 + Math.sin(a * 2) * 14, ws = .62, land = back(seg(t, backW, backW + .25));
      const wrist = [(hx - bx) / ws - 30, (hy - by) / ws];
      worker({ t, x: bx, y: t >= backW ? lerp(1400, by, land) : by, s: ws, tilt: Math.sin(a) * .13, squash: Math.max(0, Math.sin(a)) * .05, mouth: 'sad', open: pulse(t), lid: .35, worry: 1, look: [.8, -.2],
        arms: [{ h: [-440, 250 + Math.sin(t * 8) * 90], pose: 'fist' }, { h: wrist, pose: 'grip', len: 250, bend: -1 }] });
      for (let i = 0; i < 3; i++) { const s = (u * 1.3 + i / 3) % 1; path(`M${560 + i * 26},${1420 + s * 190} q22,36 0,48 q-22,-12 0,-48Z`, '#8fd0e8', 5); }
    } else if (t < fling) {                              // закрутило
      const q = seg(t, spin0, fling), an = 2.6 + q * q * Math.PI * 4, x = WX - 60 + Math.cos(an) * 340, y = WY - 320 + Math.sin(an) * 340;
      line(`M${WX},${WY} L${x},${y}`, 8, CREAM, [30, 24]);
      at(x, y, 1, an + Math.PI / 2, () => worker({ t, x: 0, y: 0, s: .34, mouth: 'o', open: .9, brow: 45, worry: 1, legs: t * 24, hat: 100, arms: [{ h: [-200, 650], pose: 'grip' }, { h: [200, 650], pose: 'grip' }] }));
    } else if (t < flatAt) {                             // політ під прес
      const q = seg(t, fling, flatAt), x = lerp(520, 540, q), y = lerp(1250, 1150, q) - Math.sin(q * Math.PI) * 420;
      at(x, y, 1, q * Math.PI * 4, () => worker({ t, x: 0, y: 0, s: .34, mouth: 'o', open: 1, brow: 50, worry: 1, legs: t * 24, arms: [{ h: [-430, -200], pose: 'open' }, { h: [430, -200], pose: 'open' }] }));
    } else if (t < popAt) {                              // став купюрою
      const q = eio(seg(t, flatAt + .2, popAt - .15)), x = lerp(540, 800, q), y = 1215 - Math.abs(Math.sin(q * Math.PI * 2)) * 120;
      at(x, y, back(seg(t, flatAt, flatAt + .2)), Math.sin(t * 14) * .07, () => {
        ctx.save(); ctx.scale(1, 1 + .06 * Math.sin(t * 18));
        rect(-250, -135, 500, 270, '#9fbd7a', 10, 22); rect(-222, -110, 444, 220, null, 5, 14); ell(0, 0, 118, 105, '#e4efc4', 7);
        for (const sx of [-1, 1]) { ell(sx * 178, 0, 46, 46, '#b3cc8a', 5); text('$', sx * 178, 4, 58, '#2f4a2c'); }
        ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 114, 101, 0, 0, 7); ctx.clip(); worker({ t, x: 0, y: 14, s: .34, body: false, mouth: 'o', open: .4, worry: 1, look: [Math.sin(t * 8), 0] }); ctx.restore(); ell(0, 0, 118, 105, null, 7);
        ctx.restore();
      });
    } else {                                             // пуф — і назад
      const q = seg(t, popAt, backW), x = lerp(800, 420, eio(q)), y = lerp(1180, 1400, q) - Math.sin(q * Math.PI) * 500;
      at(x, y, 1, -q * Math.PI * 2, () => worker({ t, x: 0, y: 0, s: .34 * back(seg(t, popAt, popAt + .2)), mouth: 'o', open: .7, brow: 35, legs: t * 20, arms: [{ h: [-440, -120], pose: 'open' }, { h: [440, -120], pose: 'open' }] }));
    }
    boom(540, 1210, t, flatAt, { kind: 'bill', n: 26, v: 900 });
    boom(800, 1180, t, popAt, { kind: 'conf', n: 30, v: 620 });
    // перегрів: пара, шестерні летять у камеру, купюри фонтаном
    const hot = barT(15);
    if (t > hot) for (const [x, y, d] of [[170, 700, 0], [930, 940, .12], [470, 520, .25], [240, 1500, .4]]) { smoke(x, y, (t - hot) * 3 + d, 2.2, CREAM, 6); boom(x, y, t, hot + d, { kind: 'mix', n: 20, v: 1000 }); }
    for (const [dx, dy, d, col] of [[-700, -500, .05, BRASS], [800, -250, .3, STEEL], [-500, 700, .55, '#8a5a3a'], [650, 800, .8, BRASS]]) { const q = seg(t, hot + d, hot + d + .8); if (q > 0 && q < 1) gear(540 + dx * q * 1.3, 960 + dy * q * 1.3, 50 + 330 * q * q, 14, q * 9, col, 10); }
    for (let i = 0; i < 9; i++) { const s = (u * .35 + rand(i)) % 1; bill(rand(i + 2) * 1100, -200 + s * 1500, .4, s * 7 + i, s * 9); }
  });
}
