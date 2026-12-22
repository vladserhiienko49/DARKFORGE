// 0.000–7.862 тихий вступ: Робітник кидає монету в телевізор-скарбничку; камера влітає в екран
const TVX = 620, TVY = 800;                      // центр екрана
function tvScreen(t, on) {
  if (on <= 0) { ctx.fillStyle = '#1d2b2e'; ctx.fillRect(-260, -240, 520, 480); line('M-200,-170 q60,-40 140,-40', 14, '#3d5a5e'); return; }
  ctx.fillStyle = lg(0, -240, 0, 240, '#10474f', '#2b938a', '#f3b765'); ctx.fillRect(-260, -240, 520, 480);
  burst(0, 20, t * .25); ell(0, 40, 150, 150, 'rgba(255,214,110,.75)', 0);
  for (let i = 0; i < 9; i++) { const h = (90 + rand(i + 5) * 130) * eout(seg(t, 3.2 + i * .12, 4.4 + i * .12)); rect(-270 + i * 62, 240 - h, 54, h + 10, i % 2 ? '#7a4a68' : '#8d5a70', 4); ctx.fillStyle = GOLD; for (let y = 254 - h; y < 230; y += 30) ctx.fillRect(-254 + i * 62, y, 10, 14); }
  absurdAt(0, -360 + ((t * 120) % 760), -150, .34, t); absurdAt(2, 330 - ((t * 90) % 700), -90, .3, t, 0, -1);
  const pop = back(seg(t, 3.35, 3.9)), bn = Math.abs(Math.sin(t * Math.PI / BEAT));
  if (pop > 0) capital({ t, x: 0, y: 95 - bn * 14, s: .4 * pop, body: false, mood: (t % 1.9) > 1.5 ? 'greed' : 'smug', brow: 30 * bn, lid: t > 4.5 && t < 4.75 ? .9 : .22, tilt: .14 * Math.sin(t * 4), nod: 16 * bn, look: [Math.sin(t * 2.5), 0], vis: { o: .42 * seg(t, 4.3, 4.6), w: 1.15 } });
  for (let i = 0; i < 10; i++) coin(Math.cos(t * 1.3 + i * .628) * 190, -20 + Math.sin(t * 1.3 + i * .628) * 130, 24, 0, t * 4 + i);
  const noise = 1 - seg(t, 3.0, 3.5);
  if (noise > 0) for (let i = 0; i < 260; i++) { const f = Math.floor(t * 30); ctx.fillStyle = `rgba(${rand(i + f) > .5 ? '240,240,230' : '20,20,20'},${noise})`; ctx.fillRect(-260 + rand(i * 3 + f) * 520, -240 + rand(i * 7 + f) * 480, 90 * rand(i), 14); }
  for (let y = -240; y < 240; y += 12) { ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(-260, y + (t * 40) % 12, 520, 4); }
}
function tvArm(sx, sy, wx, wy, w0, w1, side, bend) {
  const dx = wx - sx, dy = wy - sy, d = Math.hypot(dx, dy) || 1;
  const ex = sx + dx * .5 + side * Math.abs(dy) / d * bend, ey = sy + dy * .5 + Math.abs(dx) / d * bend * .7, we = (w0 + w1) / 2;
  const quad = (x0, y0, x1, y1, a, b) => {
    const l = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / l, ny = (x1 - x0) / l;
    return new Path2D(`M${x0 + nx * a / 2},${y0 + ny * a / 2} L${x1 + nx * b / 2},${y1 + ny * b / 2} L${x1 - nx * b / 2},${y1 - ny * b / 2} L${x0 - nx * a / 2},${y0 - ny * a / 2}Z`);
  };
  const joint = (x, y, r) => { const c = new Path2D(); c.arc(x, y, r, 0, 7); return c; };
  const parts = [joint(sx, sy, w0 / 2), quad(sx, sy, ex, ey, w0, we), joint(ex, ey, we / 2), quad(ex, ey, wx, wy, we, w1 * .86)];
  // спершу всі контури, потім заливка: рука суцільна, без "шарніра" на лікті
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineWidth = 16; ctx.strokeStyle = INK; parts.forEach(q => ctx.stroke(q)); ctx.fillStyle = NAVY; parts.forEach(q => ctx.fill(q)); ctx.restore();
  for (const off of [-.2, .2]) line(`M${sx + off * w0},${sy} L${ex + off * we},${ey} L${wx + off * w1 * .86},${wy}`, 3, 'rgba(243,228,196,.22)');
  line(`M${ex - we * .26},${ey - we * .1} q${we * .26},${we * .22} ${we * .52},0`, 4, 'rgba(243,228,196,.3)');
  for (const k of [.66, .76, .86]) ell(lerp(ex, wx, k) + side * w1 * .2, lerp(ey, wy, k), 8, 8, GOLD, 3);
}
function s1(t, t0, t1) {
  const toss = 2.35, bonk = 2.8, land = 3.2, on = seg(t, land, land + .1), yank = 5.45;
  const push = eio(seg(t, 0, 5.4)), dive = ein(seg(t, 5.6, t1));
  const z = lerp(.96, 1.16, push) * lerp(1, 2.55, dive);
  const cx = lerp(540, TVX, Math.max(push * .35, eio(seg(t, 5.6, 7.3)))), cy = lerp(1000, TVY, Math.max(push * .25, eio(seg(t, 5.6, 7.3))));
  cam(cx, cy, z, .012 * Math.sin(t * .7) * (1 - dive) + .05 * Math.sin(dive * 3), () => {
    // шпалери, вікно, годинник
    ctx.fillStyle = lg(0, 0, 0, 1500, '#1f3b45', '#3a5560'); ctx.fillRect(-300, -300, 1700, 2500);
    for (let x = -260; x < 1360; x += 90) { line(`M${x},-300 V1500`, 26, 'rgba(20,35,42,.55)'); line(`M${x + 45},-300 V1500`, 4, 'rgba(240,178,58,.25)'); for (let y = -200 + (x % 180 ? 90 : 0); y < 1450; y += 180) { ell(x + 45, y, 15, 15, 'rgba(240,178,58,.28)', 0); text('$', x + 45, y + 2, 20, '#1f3b45'); } }
    rect(60, 170, 330, 460, '#8a4b2a', 12, 165); ctx.save(); ctx.beginPath(); ctx.roundRect(78, 188, 294, 424, 147); ctx.clip(); ctx.fillStyle = lg(0, 188, 0, 612, '#141a3a', '#4a3a68'); ctx.fillRect(78, 188, 294, 424);
    ell(270, 280, 54, 54, CREAM, 5); ell(292, 264, 46, 46, '#1f2448', 0); for (let i = 0; i < 26; i++) ell(90 + rand(i) * 270, 200 + rand(i + 30) * 230, 2 + 2 * Math.abs(Math.sin(t * 2 + i)), 2.5, CREAM, 0);
    skyline(600, t, t * 8, 9, '#2b2233', '#372a48', 80, 230, 66); plane(lerp(30, 460, seg(t, .4, 3)), 370, .26, -.08); wpig(lerp(440, 40, seg(t, 3.4, 5.4)), 300, .3, t); ctx.restore(); line('M225,190 V612 M80,420 H370', 14, '#8a4b2a');
    for (const s of [0, 1]) at(s ? 372 : 78, 150, 1, Math.sin(t * 2 + s * 3) * .03 + (s ? -1 : 1) * .12 * hit(t, land, 3), () => path(`M0,0 q${s ? 90 : -90},260 ${s ? 20 : -20},520 q${s ? 60 : -60},-20 ${s ? 80 : -80},-10 L${s ? 68 : -68},0Z`, DRED, 7));
    at(880, 260, 1, .15 * hit(t, land, 2) * Math.sin(t * 18), () => { gear(0, 0, 100, 16, t * .2 + (t > land ? eout(seg(t, land, land + 1.2)) * 9 : 0), BRASS, 7); ell(0, 0, 84, 84, '#fdf0d0', 6); for (let i = 0; i < 12; i++) line(`M${Math.cos(i * .524) * 62},${Math.sin(i * .524) * 62} L${Math.cos(i * .524) * 74},${Math.sin(i * .524) * 74}`, 6); const h = t * Math.PI * 2 / BEAT / 4 + (t > land ? eout(seg(t, land, land + 1.5)) * 40 : 0); line('M0,0 L0,-50', 10); line(`M0,0 L${Math.cos(h) * 60},${Math.sin(h) * 60}`, 6, RED); at(0, 110, 1, .3 * Math.sin(t * Math.PI), () => { line('M0,0 V110', 7, GOLD); coin(0, 140, 34, 0); }); });
    rect(470, 190, 190, 230, GOLD2, 8, 8); rect(488, 208, 154, 194, CREAM, 5); ell(565, 300, 52, 62, PINK, 6); ell(565, 310, 24, 20, '#f2a9a0', 5); ell(546, 280, 7, 7, INK, 0); ell(584, 280, 7, 7, INK, 0); line('M525,240 l14,30 M605,240 l-14,30', 10);
    // зозуля-порося з годинника
    const cu = back(seg(t, 1.3, 1.55)) * (1 - seg(t, 2.1, 2.35));
    if (cu > 0) { claw(860, 250, 860 - 190 * cu, 250, 0, t); at(860 - 215 * cu, 250, .55 * cu, Math.sin(t * 20) * .2, () => { ell(0, 0, 80, 74, PINK, 8); ell(0, 16, 36, 28, '#f2a9a0', 6); ell(-12, 16, 7, 9, INK, 0); ell(12, 16, 7, 9, INK, 0); ell(-28, -20, 10, 12, INK, 0); ell(28, -20, 10, 12, INK, 0); path('M-70,-40 L-60,-100 L-20,-66Z M20,-66 L60,-100 L70,-40Z', PINKD, 7); }); }
    // підлога і килим
    rect(-300, 1420, 1700, 900, '#6b4a33', 10); for (let x = -300; x < 1400; x += 150) line(`M${x},1430 L${x * 1.5 - 270},2300`, 5, '#4d3424');
    ell(560, 1640, 520, 150, DRED, 9); ell(560, 1640, 440, 118, null, 6); ell(560, 1640, 360, 88, '#2f6b66', 6);
    // телевізор-скарбничка (підстрибує від монети)
    const hop = Math.sin(seg(t, land, land + .35) * Math.PI), sq = .09 * hit(t, land, 5) * Math.cos((t - land) * 25);
    at(TVX, TVY - hop * 60, 1 + sq, .03 * Math.sin((t - land) * 20) * hit(t, land, 3), () => {
      for (const s of [-1, 1]) path(`M${s * 250},420 L${s * 320},${660 + hop * 60} L${s * 250},${660 + hop * 60} L${s * 170},420Z`, '#5a2f22', 9);
      for (const s of [-1, 1]) at(s * 270, -300, 1, s * .25 * Math.sin(t * 9) * hit(t, land, 1.5), () => path(`M${-s * 60},10 L${s * 60},-140 L${s * 80},30Z`, PINKD, 10));
      path('M-340,-300 Q0,-360 340,-300 Q372,70 340,420 Q0,460 -340,420 Q-372,70 -340,-300Z', lg(-340, -300, 340, 420, '#c8763c', '#9a5328', '#6d3418'), 12);
      hatch('M-340,-300 Q0,-360 340,-300 Q372,70 340,420 Q0,460 -340,420 Q-372,70 -340,-300Z', .05, 17, 'rgba(60,25,10,.35)', 3);
      rect(-90, -346, 180, 24, BRASS, 7, 12); rect(-64, -340, 128, 10, INK, 0, 5);
      rect(-290, -270, 580, 520, BRASS, 10, 90); rivets([[-270, -250], [270, -250], [-270, 230], [270, 230], [0, -260], [0, 240]], 10);
      ctx.save(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.clip(); tvScreen(t, on); ctx.restore(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.stroke();
      line('M-220,-160 q30,-50 110,-56', 16, 'rgba(255,255,255,.55)');
      ell(0, 340, 108, 66 + 8 * pulse(t) * on, '#f2a9a0', 10); ell(-36, 340, 17, 30, '#6a2233', 6); ell(36, 340, 17, 30, '#6a2233', 6);
      if (on > 0) for (const s of [-1, 1]) smoke(s * 40, 360, t * 3 + s, .5, CREAM, 3);
      for (const s of [-1, 1]) { gauge(s * 220, 335, 56, on * (.5 + .5 * Math.sin(t * 14 + s))); for (let i = 0; i < 3; i++) line(`M${s * 130},${310 + i * 28} h${s * 40}`, 9); }
      at(-200, -330, 1, Math.sin(t * 2) * .04 - .5 * hit(t, land, 2) * Math.sin(t * 22), () => { line('M0,0 L-70,-170', 9); ell(-74, -180, 20, 20, RED, 6); }); at(200, -330, 1, Math.sin(t * 2 + 1) * .04 + .5 * hit(t, land, 2) * Math.sin(t * 22), () => { line('M0,0 L70,-170', 9); ell(74, -180, 20, 20, RED, 6); });
    });
    if (on > 0) { ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = rg(TVX, TVY, 100, 900, `rgba(255,200,110,${.33 * on * (.9 + .1 * Math.sin(t * 23))})`, 'rgba(255,200,110,0)'); ctx.fillRect(-300, -300, 1700, 2500); ctx.restore(); }
    // кіт: монета б'є по голові, він злітає
    const jump = Math.sin(seg(t, bonk, bonk + .7) * Math.PI), scared = t > bonk && t < bonk + 1.6;
    at(960, 1430 - jump * 330, 1, jump * .4 * Math.sin(t * 6), () => {
      line(`M70,20 q110,${Math.sin(t * (scared ? 16 : 2.4)) * 70} 70,-130`, scared ? 56 : 34);
      if (scared) for (let i = 0; i < 16; i++) { const a = i * .39; path(`M${Math.cos(a - .14) * 96},${Math.sin(a - .14) * 106} L${Math.cos(a) * 142},${Math.sin(a) * 156} L${Math.cos(a + .14) * 96},${Math.sin(a + .14) * 106}Z`, '#2b2233', 6); }
      ell(0, 0, 100, 110, '#2b2233', 9);
      for (const s of [-1, 1]) { hose(s * 50, 60, s * (80 + jump * 70), 100, s * (50 + jump * 90), 110 - jump * 20, 34, '#2b2233'); }
      ell(-10, -130, 78, 68, '#2b2233', 9); path('M-78,-160 L-72,-240 L-24,-186Z M20,-192 L66,-244 L68,-158Z', '#2b2233', 8);
      for (const ex of [-40, 20]) { if (scared) { ell(ex, -140, 26, 30, CREAM, 5); ell(ex, -140, 7, 8, INK, 0); } else if (on > 0) coin(ex, -140, 24, 0, t * 3); else if (Math.sin(t * 1.7) > .93) line(`M${ex - 16},-140 h32`, 6, GOLD); else { ell(ex, -140, 17, 20, GOLD, 4); ell(ex, -140, 4, 16, INK, 0); } }
      line('M-16,-104 h-70 M-16,-92 l-64,18 M4,-104 h70 M4,-92 l64,18', 3, CREAM);
      if (t > bonk + .5 && t < bonk + 1.8) dizzy(-10, -250, t, 80);
    });
    // крісло
    const shake = 14 * hit(t, yank, 4) * Math.sin(t * 60);
    rect(-40 + shake, 1130, 500, 700, '#7a2f35', 11, 160); hatch(`M${-40 + shake},1290 h500 v400 h-500Z`, .8, 30, 'rgba(240,178,58,.22)', 5);
    // клешні з боків телевізора
    const reach = eio(seg(t, 4.5, yank)), pull = eio(seg(t, yank + .12, 7.15));
    const who = { x: lerp(200, TVX, pull), y: lerp(1340, TVY, pull) - Math.sin(pull * Math.PI) * 260, s: lerp(.7, .1, ein(pull)), rot: pull * Math.PI * 4 };
    const gone = seg(t, 7.1, 7.2);
    // Робітник
    const react = seg(t, bonk, bonk + .2), caught = t > yank, inAir = caught ? 1 : 0;
    if (gone < 1) {
      const wig = Math.sin(t * 24);
      const throwK = eio(seg(t, toss - .5, toss)), thrown = seg(t, toss, toss + .25);
      const right = caught ? { h: [430 + 60 * wig, -120 - 90 * wig], pose: 'open' }
        : t < toss ? { h: [lerp(380, 430, throwK), lerp(90, 160, throwK) - 190 * eio(seg(t, 1, 1.6)) * (1 - throwK)], pose: 'pinch', flip: -1 }
        : t < bonk + .2 ? { h: [lerp(430, 400, thrown), lerp(160, -150, eout(thrown))], pose: 'open' }
        : { h: [360, 460], pose: t > land ? 'point' : 'open', bend: -1 };
      if (!caught && t > land + .1) { right.h = [455, 30 + 14 * Math.sin(t * 12)]; right.pose = 'point'; right.bend = 1; right.rot = -.25; }
      const left = caught ? { h: [-430 - 60 * wig, -120 + 90 * wig], pose: 'open' } : { h: [-390, 560 - 130 * hit(t, land, 2)], pose: 'fist' };
      at(who.x + (caught ? 0 : 0), who.y, 1, who.rot, () => worker({ t, x: 0, y: caught ? 0 : Math.sin(t * 2.1) * 6, s: who.s, tilt: caught ? wig * .12 : t < toss ? -.05 : .05,
        look: caught ? [wig, -.3] : t < toss ? [.3, .2] : t < bonk ? [.9, -.3] : [.8, -.7], mouth: caught || t > bonk ? 'o' : 'grin', open: caught ? .9 : t > bonk ? .45 * react : .05,
        brow: caught ? 45 : 24 * react, worry: inAir, lid: !caught && t < toss ? (Math.sin(t * 2.3) > .9 ? 1 : .35) : 0, hat: 40 * hit(t, land, 4) + (caught ? 90 * seg(t, yank, yank + .4) : 0),
        legs: caught ? t * 22 : undefined, arms: [left, right] }));
      // монета в пальцях
      if (t < toss) { const hx = 200 + right.h[0] * .7, hy = 1340 + right.h[1] * .7; coin(hx + 80, hy - 100, 44, 0, t * 2); }
    }
    if (!caught) for (const x of [-90, 460]) rect(x, 1500, 130, 380, '#5f2229', 10, 60);
    else for (const x of [-90, 460]) rect(x + shake, 1500, 130, 380, '#5f2229', 10, 60);
    // клешні тримають
    if (reach > 0 && gone < 1) {
      const gx = who.x, gy = who.y, k = caught ? 1 : reach;
      for (const sd of [-1, 1]) {   // руки Капітала тягнуться з екрана
        const x0 = TVX + sd * 210, y0 = TVY + 60, x1 = lerp(x0, gx + sd * 250 * who.s, k), y1 = lerp(y0, gy + 330 * who.s, k), w = lerp(78, 60 + 130 * who.s, k);
        tvArm(x0, y0, x1, y1, 78, w, sd, 150 * k);
        hand(x1, y1 - 20, w / 100, -sd * (1.25 - .2 * Math.sin(t * 14) * (caught ? 0 : 1)), caught ? 'grip' : 'open', -sd, t);
      }
    }
    // монета: підкидання -> по коту -> у щілину
    const coinAt = q => q < bonk ? { x: lerp(560, 955, seg(q, toss, bonk)), y: lerp(1210, 1190, seg(q, toss, bonk)) - 520 * Math.sin(seg(q, toss, bonk) * Math.PI) }
      : { x: lerp(955, TVX, seg(q, bonk, land)), y: lerp(1190, TVY - 342, seg(q, bonk, land)) - 300 * Math.sin(seg(q, bonk, land) * Math.PI) };
    if (t >= toss && t < land) { for (let i = 3; i >= 0; i--) { const q = t - i * .035; if (q >= toss) { ctx.save(); ctx.globalAlpha = i ? .28 / i : 1; const p = coinAt(q); coin(p.x, p.y, 44, 0, q * 17); ctx.restore(); } } }
    if (t >= bonk && t < bonk + .25) star(955, 1180, 110 * (1 - seg(t, bonk, bonk + .25)), GOLDL, t * 8, 8);
    boom(TVX, TVY - 350, t, land, { kind: 'coin', n: 26, v: 760, dur: 1.5 });
    boom(TVX - 230, TVY + 60, t, 4.5, { kind: 'coin', n: 10, v: 420 }); boom(TVX + 230, TVY + 60, t, 4.55, { kind: 'coin', n: 10, v: 420 });
    for (let i = 0; i < 2; i++) { const q = seg(t, 3.6 + i * .7, 6 + i * .7); if (q > 0 && q < 1) absurdAt(i ? 1 : 5, i ? 1300 - q * 1600 : -250 + q * 1600, 300 + i * 850, .5, t, q * 3 * (i ? 1 : 0), i ? -1 : 1); }
  });
  if (t < .5) { ctx.globalAlpha = .8 * (1 - t / .5); ctx.fillStyle = '#0a0605'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
}
