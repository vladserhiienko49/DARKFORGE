// 0.000–7.862 тихий вступ: Робітник кидає монету в телевізор-скарбничку; камера влітає в екран
const TVX = 620, TVY = 800;                      // центр екрана
function tvScreen(t, on) {
  if (on <= 0) { ctx.fillStyle = '#1d2b2e'; ctx.fillRect(-260, -240, 520, 480); line('M-200,-170 q60,-40 140,-40', 14, '#3d5a5e'); return; }
  ctx.fillStyle = lg(0, -240, 0, 240, '#10474f', '#2b938a', '#f3b765'); ctx.fillRect(-260, -240, 520, 480);
  burst(0, 20, t * .25); ell(0, 40, 150, 150, 'rgba(255,214,110,.75)', 0);
  for (let i = 0; i < 9; i++) { const h = (90 + rand(i + 5) * 130) * eout(seg(t, 3.2 + i * .12, 4.4 + i * .12)); rect(-270 + i * 62, 240 - h, 54, h + 10, i % 2 ? '#7a4a68' : '#8d5a70', 4); ctx.fillStyle = GOLD; for (let y = 254 - h; y < 230; y += 30) ctx.fillRect(-254 + i * 62, y, 10, 14); }
  wpig(0, -20 + Math.sin(t * 3) * 14, .9 * back(seg(t, 3.4, 4.0)), t);
  for (let i = 0; i < 10; i++) coin(Math.cos(t * 1.3 + i * .628) * 190, -20 + Math.sin(t * 1.3 + i * .628) * 130, 24, 0, t * 4 + i);
  const noise = 1 - seg(t, 3.0, 3.5);
  if (noise > 0) for (let i = 0; i < 260; i++) { const f = Math.floor(t * 30); ctx.fillStyle = `rgba(${rand(i + f) > .5 ? '240,240,230' : '20,20,20'},${noise})`; ctx.fillRect(-260 + rand(i * 3 + f) * 520, -240 + rand(i * 7 + f) * 480, 90 * rand(i), 14); }
  for (let y = -240; y < 240; y += 12) { ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(-260, y + (t * 40) % 12, 520, 4); }
}
function s1(t, t0, t1) {
  const toss = 2.35, land = 2.9, on = seg(t, land, land + .1);
  const push = eio(seg(t, 0, 5.4)), dive = ein(seg(t, 5.4, t1));
  const z = lerp(.96, 1.16, push) * lerp(1, 2.55, dive);
  const cx = lerp(540, TVX, Math.max(push * .35, eio(seg(t, 5.2, 7.0)))), cy = lerp(1000, TVY, Math.max(push * .25, eio(seg(t, 5.2, 7.0))));
  cam(cx, cy, z, .012 * Math.sin(t * .7) * (1 - dive), () => {
    // шпалери, вікно, годинник
    ctx.fillStyle = lg(0, 0, 0, 1500, '#1f3b45', '#3a5560'); ctx.fillRect(-300, -300, 1700, 2500);
    for (let x = -260; x < 1360; x += 90) { line(`M${x},-300 V1500`, 26, 'rgba(20,35,42,.55)'); line(`M${x + 45},-300 V1500`, 4, 'rgba(240,178,58,.25)'); for (let y = -200 + (x % 180 ? 90 : 0); y < 1450; y += 180) { ell(x + 45, y, 15, 15, 'rgba(240,178,58,.28)', 0); text('$', x + 45, y + 2, 20, '#1f3b45'); } }
    rect(60, 170, 330, 460, '#8a4b2a', 12, 165); ctx.save(); ctx.beginPath(); ctx.roundRect(78, 188, 294, 424, 147); ctx.clip(); ctx.fillStyle = lg(0, 188, 0, 612, '#141a3a', '#4a3a68'); ctx.fillRect(78, 188, 294, 424);
    ell(270, 280, 54, 54, CREAM, 5); ell(292, 264, 46, 46, '#1f2448', 0); for (let i = 0; i < 26; i++) ell(90 + rand(i) * 270, 200 + rand(i + 30) * 230, 2 + 2 * Math.abs(Math.sin(t * 2 + i)), 2.5, CREAM, 0);
    skyline(600, t, t * 8, 9, '#2b2233', '#372a48', 80, 230, 66); plane(lerp(30, 460, seg(t, .4, 5.5)), 370, .26, -.08); ctx.restore(); line('M225,190 V612 M80,420 H370', 14, '#8a4b2a');
    for (const s of [0, 1]) path(`M${s ? 372 : 78},150 q${s ? 90 : -90},260 ${s ? 20 : -20},520 q${s ? 60 : -60},-20 ${s ? 80 : -80},-10 L${s ? 440 : 10},150Z`, DRED, 7);
    at(880, 260, 1, 0, () => { gear(0, 0, 100, 16, t * .2, BRASS, 7); ell(0, 0, 84, 84, '#fdf0d0', 6); for (let i = 0; i < 12; i++) line(`M${Math.cos(i * .524) * 62},${Math.sin(i * .524) * 62} L${Math.cos(i * .524) * 74},${Math.sin(i * .524) * 74}`, 6); line('M0,0 L0,-50', 10); line(`M0,0 L${Math.cos(t * Math.PI * 2 / BEAT / 4) * 60},${Math.sin(t * Math.PI * 2 / BEAT / 4) * 60}`, 6, RED); at(0, 110, 1, .3 * Math.sin(t * Math.PI), () => { line('M0,0 V110', 7, GOLD); coin(0, 140, 34, 0); }); });
    rect(470, 190, 190, 230, GOLD2, 8, 8); rect(488, 208, 154, 194, CREAM, 5); ell(565, 300, 52, 62, PINK, 6); ell(565, 310, 24, 20, '#f2a9a0', 5); ell(546, 280, 7, 7, INK, 0); ell(584, 280, 7, 7, INK, 0); line('M525,240 l14,30 M605,240 l-14,30', 10);
    // підлога і килим
    rect(-300, 1420, 1700, 900, '#6b4a33', 10); for (let x = -300; x < 1400; x += 150) line(`M${x},1430 L${x * 1.5 - 270},2300`, 5, '#4d3424');
    ell(560, 1640, 520, 150, DRED, 9); ell(560, 1640, 440, 118, null, 6); ell(560, 1640, 360, 88, '#2f6b66', 6);
    // телевізор-скарбничка
    at(TVX, TVY, 1, 0, () => {
      for (const s of [-1, 1]) path(`M${s * 250},420 L${s * 320},660 L${s * 250},660 L${s * 170},420Z`, '#5a2f22', 9);
      for (const s of [-1, 1]) path(`M${s * 210},-290 L${s * 330},-440 L${s * 350},-270Z`, PINKD, 10);
      path('M-340,-300 Q0,-360 340,-300 Q372,70 340,420 Q0,460 -340,420 Q-372,70 -340,-300Z', lg(-340, -300, 340, 420, '#c8763c', '#9a5328', '#6d3418'), 12);
      hatch('M-340,-300 Q0,-360 340,-300 Q372,70 340,420 Q0,460 -340,420 Q-372,70 -340,-300Z', .05, 17, 'rgba(60,25,10,.35)', 3);
      rect(-90, -346, 180, 24, BRASS, 7, 12); rect(-64, -340, 128, 10, INK, 0, 5); if (t > land) { ctx.save(); ctx.globalAlpha = hit(t, land, 3); star(0, -350, 90, '#fff2b0', t * 3, 8); ctx.restore(); }
      rect(-290, -270, 580, 520, BRASS, 10, 90); rivets([[-270, -250], [270, -250], [-270, 230], [270, 230], [0, -260], [0, 240]], 10);
      ctx.save(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.clip(); tvScreen(t, on); ctx.restore(); ctx.beginPath(); ctx.roundRect(-260, -240, 520, 460, 70); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.stroke();
      line('M-220,-160 q30,-50 110,-56', 16, 'rgba(255,255,255,.55)');
      ell(0, 340, 108, 66, '#f2a9a0', 10); ell(-36, 340, 17, 30, '#6a2233', 6); ell(36, 340, 17, 30, '#6a2233', 6);
      for (const s of [-1, 1]) { gauge(s * 220, 335, 56, on * (.4 + .3 * Math.sin(t * 4 + s))); for (let i = 0; i < 3; i++) line(`M${s * 130},${310 + i * 28} h${s * 40}`, 9); }
      at(-200, -330, 1, Math.sin(t * 2) * .04, () => { line('M0,0 L-70,-170', 9); ell(-74, -180, 20, 20, RED, 6); }); at(200, -330, 1, Math.sin(t * 2 + 1) * .04, () => { line('M0,0 L70,-170', 9); ell(74, -180, 20, 20, RED, 6); });
    });
    // світло від екрана
    if (on > 0) { ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = rg(TVX, TVY, 100, 900, `rgba(255,200,110,${.33 * on * (.9 + .1 * Math.sin(t * 23))})`, 'rgba(255,200,110,0)'); ctx.fillRect(-300, -300, 1700, 2500); ctx.restore(); }
    // кіт із монетами замість очей
    at(960, 1430, 1, 0, () => { line(`M70,20 q110,${Math.sin(t * 2.4) * 70} 70,-130`, 34); ell(0, 0, 100, 110, '#2b2233', 9); ell(-10, -130, 78, 68, '#2b2233', 9); path('M-78,-160 L-72,-240 L-24,-186Z M20,-192 L66,-244 L68,-158Z', '#2b2233', 8); const e = on > 0 ? 1 : (Math.sin(t * 1.7) > .93 ? 0 : 1); for (const ex of [-40, 20]) if (e) { if (on > 0) coin(ex, -140, 24, 0, t * 3); else { ell(ex, -140, 17, 20, GOLD, 4); ell(ex, -140, 4, 16, INK, 0); } } else line(`M${ex - 16},-140 h32`, 6, GOLD); line('M-16,-104 h-70 M-16,-92 l-64,18 M4,-104 h70 M4,-92 l64,18', 3, CREAM); });
    // крісло і Робітник
    rect(-40, 1130, 500, 700, '#7a2f35', 11, 160); hatch('M-40,1290 h500 v400 h-500Z', .8, 30, 'rgba(240,178,58,.22)', 5);
    const react = seg(t, land, land + .3);
    worker({ t, x: 200, y: 1340 + Math.sin(t * 2.1) * 6, s: .7, tilt: t < toss ? -.05 : .05, look: t < toss ? [.3, .2] : [.9, -.8 + react * .4], mouth: t > land ? 'o' : 'grin', open: t > land ? .5 * react : .05, brow: 24 * react, lid: t < toss ? (Math.sin(t * 2.3) > .9 ? 1 : .35) : 0, hat: 40 * hit(t, land, 4) });
    for (const x of [-90, 460]) rect(x, 1500, 130, 380, '#5f2229', 10, 60);
    // кидок монети
    const k = seg(t, toss, land);
    const hx = 480, hy = 1290 - (t < toss ? 50 * eio(seg(t, 1.2, toss)) : 90 * (1 - seg(t, toss, toss + .5)));
    hose(340, 1530, 580, 1520, hx - 6, hy + 30, 78, '#d9c9a6'); line(`M${hx - 40},${hy + 42} l62,18`, 14, '#b9a588');
    ell(hx, hy, 40, 44, SKIN, 8);
    if (t < toss) { finger(hx + 6, hy - 24, .7, 70, 26, .5, SKIN); finger(hx - 22, hy - 24, .1, 76, 26, 1.1, SKIN); }
    else for (let i = 0; i < 4; i++) finger(hx - 26 + i * 18, hy - 24, -.3 + i * .22, 68, 23, 0, SKIN);
    finger(hx - 34, hy + 12, -1.0, 46, 26, .3, SKIN);
    if (k <= 0) coin(hx + 46, hy - 68, 44, 0, t * 2);
    else if (k < 1) { const x = lerp(hx + 46, TVX, k), y = lerp(hy - 68, TVY - 342, k) - 420 * Math.sin(k * Math.PI); coin(x, y, 44, 0, t * 17); for (let i = 1; i < 4; i++) { const q = k - i * .06; if (q > 0) { ctx.save(); ctx.globalAlpha = .3 / i; coin(lerp(hx + 46, TVX, q), lerp(hy - 68, TVY - 342, q) - 420 * Math.sin(q * Math.PI), 44, 0, t * 17); ctx.restore(); } } }
  });
  if (t < .5) { ctx.fillStyle = `rgba(10,6,5,${1 - eout(t / .5) * .99})`; ctx.globalAlpha = .8 * (1 - t / .5); ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
}
