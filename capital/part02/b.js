// 83.8–95.1: куплет — їсть міста й п'є море, борода, гроза

// 5. «Я ем города, морями запиваю»
function road(d, w = 30) { line(d, w + 12); line(d, w, '#f0c060'); line(d, 4, '#fff6e0', [16, 16]); }
function tower(x, y, s, rot) { at(x, y, s, rot, () => { rect(-50, -170, 100, 260, '#5d3a50', 9, 6); path('M-50,-170 L0,-250 L50,-170Z', RED, 8); line('M0,-250 v-40', 8); ctx.fillStyle = GOLDL; for (let y = -150; y < 70; y += 42) for (const dx of [-30, 8]) ctx.fillRect(dx, y, 22, 24); }); }
// профіль кусає «місто на коржі»: щелепа відкривається, зуби змикаються на їжі, шматок зникає
const BITE0 = 84.18;
function cityBite(t, hx, hy, hs) {
  const u = (t - BITE0) / BEAT, n = Math.floor(u), q = u - n;
  const open = q < .34 ? eout(q / .34) : q < .46 ? 1 - ein((q - .34) / .12) : .14 * Math.abs(Math.sin((q - .46) * 17));
  const bites = Math.max(0, n + (q >= .46 ? 1 : 0));
  const near = q < .34 ? eio(q / .34) : q < .48 ? 1 : 1 - eio(seg(q, .48, .8));
  const x0 = lerp(232, 140, near) + bites * 40;         // край їжі біля губ
  const end = 470;
  const food = () => {
    if (end - x0 < 50) return;
    const bx = x0 - bites * 40;
    ctx.save(); ctx.beginPath(); ctx.moveTo(x0 + 34, -40);
    for (let k = 0; k <= 4; k++) ctx.lineTo(x0 + (k % 2 ? 24 : 0), -40 + k * 42);
    ctx.lineTo(700, 130); ctx.lineTo(700, -40); ctx.closePath(); ctx.clip();
    for (let k = 0; k < 7; k++) { const x = bx + 8 + k * 46, h = 40 + rand(k + 3) * 66; rect(x, 88 - h, 38, h, ['#8a5a9e', '#3f8a80', '#d9704a', '#c9485a'][k % 4], 4, 3); path(`M${x - 4},${88 - h} l23,-26 23,26Z`, k % 2 ? RED : '#453658', 4); ctx.fillStyle = GOLDL; for (let yy = 98 - h; yy < 74; yy += 22) ctx.fillRect(x + 8, yy, 9, 11), ctx.fillRect(x + 23, yy, 9, 11); }
    rect(bx, 86, end + 40 - bx, 24, lg(0, 86, 0, 110, '#f0c060', '#b98a50'), 5, 10); line(`M${bx + 10},108 h${end - bx}`, 7, '#5a2f22');
    ctx.restore();
  };
  return { a: q < .46 ? .2 * open + .03 : open * .1, food, bites, near, x0, fork: () => {
    const fx = end + 6;
    line(`M${fx},98 L${fx + 120},180`, 30); line(`M${fx},98 L${fx + 120},180`, 18, STEEL);
    for (const dy of [-18, 6, 30]) line(`M${fx - 46},${80 + dy} L${fx + 6},${96 + dy * .4}`, 11, STEEL);
    hand(fx + 124, 186, 1.05, -1.0, 'grip', 1, t, {});
  } };
}
// профіль п'є море з кубка: край торкається нижньої губи, рівень меншає, видно ковтки
function gobletAt(t, drink, th) {
  return () => at(174, 100, 1, th, () => {
    const bowl = 'M0,0 C0,110 54,168 130,168 C206,168 254,100 248,-14 Z';
    path(bowl, 'rgba(200,236,246,.55)', 0);
    ctx.save(); ctx.clip(new Path2D(bowl));
    const lv = lerp(16, 150, drink);
    ctx.save(); ctx.translate(124, lv); ctx.rotate(-th); path(`M-220,0 q55,-18 110,0 t110,0 t110,0 t110,0 V240 H-220Z`, lg(0, 0, 0, 130, '#4fb8d8', '#1b3a66'), 5);
    if (drink < .75) ship(lerp(50, -40, drink), -6, .34, t, 1); ctx.restore();
    ctx.restore();
    line(bowl.replace(' Z', ''), 10); line('M2,0 L246,-14', 16); line('M2,0 L246,-14', 8, GOLD);
    soft(206, 60, 16, 60, '255,255,255', .8, .3);
    line('M136,168 L156,250', 30); line('M136,168 L156,250', 17, GOLD); ell(160, 262, 60, 18, GOLD, 8, -.15);
    hand(150, 222, 1.0, -.5, 'grip', 1, t);
  });
}
const SPLIT = [[-60, 1010], [1140, 900]];
function p5(t) {
  const v = singAt(t), drinkT = 85.66, drinking = t >= drinkT;
  const drink = eio(seg(t, drinkT + .15, 87.0));
  // ── верх: він співає, море й кораблі, кит
  const top = () => {
    const [cx, cy, z, rot] = shots(t, [[83.8, 540, 640, 1.16, -.04], [84.75, 540, 610, .98, .04], [85.66, 540, 660, 1.1, -.05], [86.62, 540, 640, 1.28, .03]], .22);
    ctx.save(); ctx.translate(540, 500); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-540, -cy);
    {
      skyBg('#2b6a9a', '#7fc0d8', '#f6d58a', '#d9a86a'); burst(540, 520, t * .14, 'rgba(255,240,190,.22)', 26); halftone(-500, -500, 2100, 2900);
      for (let i = 0; i < 6; i++) cloud(((rand(i + 9) * 1500 + t * 70) % 1500) - 200, 110 + rand(i + 3) * 420, .5);
      skyline(880, t, t * 30, 41, '#8a6a9a', '#a07aa8', 90, 300, 90);
      seaBack(t, cx, cy);
      lifeSeaBack(t, lerp(830, 1010, drink));
      for (let i = 0; i < 5; i++) { const q = seg(t, 84.0 + i * .5, 85.6 + i * .5); if (q > 0 && q < 1) balloon(i % 2 ? 900 + i * 20 : 190 - i * 14, lerp(900, -100, q), .5, t, i + 2); }
      const lvl = lerp(830, 1010, drink);
      const sea = y => `M-500,${y} q85,-34 170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 t170,0 V1600 H-500Z`;
      ctx.save(); ctx.translate((t * 110) % 340 - 170, 0); path(sea(lvl - 30), lg(0, lvl, 0, lvl + 300, '#7fd0e6', '#2f6fb0'), 8); ctx.restore();
      ship(150 + Math.sin(t) * 30, lvl - 40, .6, t, 0); ship(940 - Math.sin(t * 1.3) * 30, lvl - 44, .72, t, 2);
      lifeSea(t, lvl);
      capital({ t, x: 540, y: 560 - 8 * pulse(t), s: .72, arms: 0, sing: v, mood: 'sing', lid: v > .6 ? .5 : .2, brow: v * 24, nod: 9 * v, look: [drinking ? -.5 : 0, .7], tilt: .03 * Math.sin(t * 3),
        hl: { x: -440, y: 120 - 40 * pulse(t), pose: 'open', rot: -.6, s: 1.3 }, hr: { x: 440, y: 120 - 40 * pulse(t), pose: drinking ? 'point' : 'open', rot: .6, s: 1.3 } });
      ctx.save(); ctx.translate(-(t * 140) % 340 + 170, 0); path(sea(lvl + 30), lg(0, lvl, 0, lvl + 260, '#4fb8d8', '#1b3a66'), 9); ctx.restore();
      lifeSeaFront(t, lvl);
      ship(330 - (t - 83.8) * 34, lvl + 170, .5, t, 3); ship(780 + (t - 83.8) * 26, lvl + 230, .62, t, 4);
      for (let i = 0; i < 4; i++) { const q = (t * .9 + i * .27) % 1; if (q < .6) koi(120 + i * 280 + q * 130, lvl + 190 - Math.sin(q / .6 * Math.PI) * 130, .32, t, i, (q - .3) * 2.4); }
      // кит тікає від кубка
      const wq = seg(t, 85.0, 85.95); if (wq > 0 && wq < 1) whale(lerp(1300, -250, wq), lvl + 90 - Math.sin(wq * Math.PI) * 170, .6, t, lerp(.4, -.4, wq));
    }
    ctx.restore();
  };
  // ── низ: крупний профіль, що їсть і п'є
  const bottom = () => {
    const slide = back(seg(t, 83.82, 84.12));
    const [cx, cy, z] = shots(t, [[83.8, 540, 1430, 1, 0, .03], [84.66, 570, 1440, 1.14, 0], [85.66, 540, 1430, 1.0, 0], [86.5, 580, 1440, 1.1, 0]], .2);
    ctx.fillStyle = lg(0, 900, 0, 1920, '#5d1a2a', '#8e1f3a', '#2b1018'); ctx.fillRect(-200, 700, 1500, 1400);
    ctx.save(); ctx.translate(0, (1 - slide) * 900); ctx.translate(540, 1440); ctx.scale(z, z); ctx.translate(-cx, -cy);
    burst(520, 1420, -t * .5, 'rgba(255,200,120,.2)', 22);
    for (let i = 0; i < 9; i++) speedStreak(i, t);
    feastBack(t); lifeFeast(t);
    const hx = 318, hy = 1310, hs = 1.12;
    if (!drinking) {
      const b = cityBite(t, hx, hy, hs);
      const chew = b.bites > 0 ? 1 : 0;
      profileHead(hx, hy, hs, t, { a: t < BITE0 ? .03 : b.a, food: t < BITE0 ? undefined : b.food, front: t < BITE0 ? undefined : b.fork, brow: 10 + 14 * pulse(t), lid: b.a < .06 ? .55 : .2, cheek: chew, rot: -.02 + .03 * b.near, look: [1, .6] });
      if (t >= BITE0) for (let n = 0; n < 4; n++) { const u = t - BITE0 - (n + .44) * BEAT; if (u < 0 || u > .4) continue; for (let i = 0; i < 12; i++) at(hx + 190 * hs + (rand(i + n) - .35) * 620 * u, hy + 104 * hs + (rand(i + 9) * 200 - 60) * u + 1300 * u * u, 1 - u * 2, u * 14 + i, () => rect(-10, -8, 20, 16, ['#f0c060', RED, '#8a5a9e', '#3f8a80'][i % 4], 4, 3)); }
    } else {
      const th = lerp(.05, -.36, eio(seg(t, drinkT, 86.3))), gulp = Math.abs(Math.sin((t - drinkT) * Math.PI / .24));
      const swallow = t > 86.5;                                  // кит не пролазить: стирчить хвіст
      const tail = () => { const w = Math.sin(t * 24) * 14; at(168, 98, 1.45, -.2 + w * .008, () => { path(`M-30,-12 C30,-14 60,-30 82,-62 C110,-92 138,-84 156,-80 C134,-62 132,-50 124,-34 C146,-22 158,-2 154,26 C132,8 108,8 90,-4 C74,12 36,22 -30,14Z`, lg(0, -80, 0, 30, '#6f9fd0', '#2b4a7a'), 8); line('M10,6 Q60,0 90,-30', 5, CREAM); }); };
      profileHead(hx, hy, hs, t, { a: swallow ? .17 + .02 * Math.sin(t * 24) : .07 + .03 * gulp, food: swallow ? tail : undefined, front: swallow ? undefined : gobletAt(t, drink, th), brow: swallow ? 40 : 8, lid: swallow ? 0 : .75, cheek: swallow ? 1 : .4 + .4 * gulp, rot: swallow ? Math.sin(t * 22) * .02 : -.05 * drink, look: swallow ? [1, 1] : [.6, 1] });
      if (!swallow) ell(hx - 40 * hs, hy + (196 + 46 * ((t - drinkT) / .48 % 1)) * hs, 17, 21, 'rgba(255,214,190,.85)', 4);   // ковток
      else for (let i = 0; i < 6; i++) { const q = (t * 2.3 + i / 6) % 1; ell(hx + 230 * hs + q * 190, hy + 60 - q * 200 + q * q * 260, 12 * (1 - q), 18 * (1 - q), '#9fdcea', 4); }
    }
    ctx.restore();
  };
  panel([[-60, -60], [1140, -60], SPLIT[1], SPLIT[0]], top);
  panel([SPLIT[0], SPLIT[1], [1140, 1980], [-60, 1980]], bottom);
  wave(t, seg(t, 87.42, 87.82));
}
function speedStreak(i, t) { const y = 1000 + i * 108, x = ((rand(i + 70) * 1700 - t * (500 + i * 40)) % 1700 + 1700) % 1700 - 300; line(`M${x},${y} h${90 + rand(i) * 160}`, 9, 'rgba(255,230,190,.28)'); }

// 6. «Моя борода небо заслоняет» — борода стає пейзажем: пасма-ріки, потяг, літак, Маркс на «ліані»
const LOCKS = [ // [кінець, вигин1, вигин2, ширина, відтінок, старт]
  [[-190, 260], [180, 760], [-60, 180], 120, 0, .1], [[1290, 300], [900, 780], [1150, 190], 126, 1, .14],
  [[-240, 1010], [300, 960], [-20, 760], 150, 1, 0], [[1330, 1050], [800, 980], [1100, 760], 150, 0, .04],
  [[-170, 1560], [430, 1260], [40, 1180], 168, 0, .06], [[1260, 1520], [650, 1240], [1020, 1140], 164, 1, .02],
  [[60, 1980], [520, 1420], [120, 1500], 150, 1, .12], [[1040, 1990], [560, 1430], [960, 1520], 156, 0, .16],
  [[530, 2060], [420, 1420], [700, 1680], 140, 0, .2],
];
const lockPts = (l, k, t, i) => { const c = [540, 990], w = Math.sin(t * 3 + i * 1.7) * 26, K = clamp((k - l[5]) / .72);
  const P = p => [lerp(c[0], p[0], K), lerp(c[1], p[1], K)]; const [ex, ey] = P(l[0]);
  return [c, P(l[1]), [P(l[2])[0] + w, P(l[2])[1] - w], [ex + w * .6, ey + w]]; };
function lock(p, w, tone, k, t, i) {   // кучеряве пасмо: хвилясті краї й окремі волосини
  const N = 30, pts = [];
  for (let n = 0; n <= N; n++) { const u = n / N, [x, y] = bez(p, u), [x2, y2] = bez(p, Math.min(1, u + .01)), [x0, y0] = bez(p, Math.max(0, u - .01)); const L = Math.hypot(x2 - x0, y2 - y0) || 1; pts.push([x, y, -(y2 - y0) / L, (x2 - x0) / L, u]); }
  const half = u => w * k * (.62 - .2 * u);
  const Q = (q, o) => `${q[0] + q[2] * o},${q[1] + q[3] * o}`;
  const edge = sd => pts.map(q => Q(q, sd * (half(q[4]) + 16 * k * Math.abs(Math.sin(q[4] * 21 + i + sd)))));
  const d = `M${edge(1).join(' L')} L${edge(-1).reverse().join(' L')}Z`;
  path(d, tone ? '#5d3a2a' : '#714632', 12);
  for (const [n, f] of [-.72, -.36, 0, .34, .7].entries()) {
    const s = 'M' + pts.map(q => Q(q, f * half(q[4]) + w * k * .13 * Math.sin(q[4] * 19 + f * 5 + i + t * 2.4))).join(' L');
    line(s, n % 2 ? 9 : 6, ['#3a2218', '#a9785c', '#3a2218', '#8a5a40', '#c29472'][n], n === 4 ? [60, 40] : undefined);
  }
  const [x, y] = p[3], sd = i % 2 ? 1 : -1;
  for (const [dx, dy, r] of [[0, 0, .46], [sd * w * .45, -w * .2, .28], [-sd * w * .3, w * .36, .24]]) {
    const R = w * r * k; ell(x + dx, y + dy, R, R, tone ? '#5d3a2a' : '#714632', 9);
    let c = `M${x + dx},${y + dy}`; for (let a = 0; a < 10; a += .5) c += ` L${x + dx + Math.cos(a * sd) * R * a / 11},${y + dy + Math.sin(a * sd) * R * a / 11}`; line(c, 7, '#a9785c');
  }
}
function p6(t) {
  const grow = eout(seg(t, 87.8, 89.4)) * .85 + .15 * seg(t, 89.4, 91.3), v = singAt(t);
  const off = seg(t, 91.0, 91.06);
  const c = { x: 540, y: 810 - 8 * pulse(t), s: .66 };
  const [cx, cy, z, rot] = shots(t, [[87.8, 540, 900, 1.3, 0], [88.78, 410, 1080, 1.2, -.08], [89.74, 680, 700, 1.18, .09], [90.6, 540, 990, .84, -.02]], .3);
  cam(cx, cy, z, rot + .015 * Math.sin((t - 87.8) * 2.4), () => {
    skyBg('#3f7ab0', '#7fc0d8', '#f6c98a', '#f08a8a'); halftone(-700, -700, 2500, 3300);
    glow(900, 230, 280, '255,240,190', .9 * (1 - off)); ell(900, 230, 100, 100, off ? '#4a4048' : '#fff6cc', 8); rect(848, 218, 104, 24, INK, 0, 12);
    for (let i = 0; i < 7; i++) cloud(((rand(i + 1) * 1600 + t * 60) % 1600) - 260, 90 + rand(i + 5) * 760, .55);
    skyline(1900, t, t * 24, 23, '#5d3a50', '#7a4a68', 140, 420, 110);
    const P = LOCKS.map((l, i) => lockPts(l, grow, t, i));
    for (const i of [0, 1, 2, 3, 4, 5]) lock(P[i], LOCKS[i][3], LOCKS[i][4], Math.min(1, grow * 1.5), t, i);
    // пасовище й хатки просто на пасмах
    for (const [i, u] of [[2, .78], [3, .72], [1, .6], [0, .66]]) if (grow > .75) { const [hx, hy] = bez(P[i], u); const k = back(seg(t, 88.9 + i * .12, 89.25 + i * .12)); if (k > 0) at(hx, hy - LOCKS[i][3] * .42, k, Math.sin(t * 3 + i) * .06, () => { house(0, 0, 86, 92, ['#e8a04a', '#3f8a80', '#c9485a', '#8a5a9e'][i], RED); smoke(30, -140, t + i, .6, CREAM, 3); }); }
    // потяг їде пасмом
    train(P[4].slice().reverse(), lerp(.05, .9, seg(t, 88.4, 91.55)), t, .95);
    for (const i of [6, 7, 8]) lock(P[i], LOCKS[i][3], LOCKS[i][4], Math.min(1, grow * 1.5), t, i);
    lifeBeard(t, P, grow);
    // літак заплутується в пасмі
    const pk = eout(seg(t, 88.9, 90.0)); if (pk > 0) { const [ex, ey] = bez(P[1], .5); const wig = t > 90 ? Math.sin(t * 26) * .12 : 0;
      plane(lerp(-200, ex, pk), lerp(150, ey - 40, pk), .85, lerp(0, -.5, pk) + wig);
      if (t > 90) { for (const o of [-40, 30]) line(`M${ex - 130},${ey + o - 60} q130,${90} 260,${-10}`, 22, '#714632'); for (let i = 0; i < 4; i++) star(ex - 90 + i * 60, ey - 170 - 20 * Math.sin(t * 9 + i), 18, CREAM, t * 6 + i, 4); } }
    // вила-гребінець у руці
    const comb = Math.sin(t * Math.PI / BEAT) * 70;
    const rake = (x, y) => at(x, y - 20, 1, .25, () => { line('M0,110 V-190', 26, '#c8955a'); line('M-90,-190 H90', 22, STEEL); for (const k of [-90, -30, 30, 90]) line(`M${k},-190 v-96`, 17, STEEL); });
    capital({ t, ...c, arms: 0, hr: { x: 450, y: 90 + comb, pose: 'grip', rot: .3, s: 1.35, item: rake }, hl: { x: -430, y: 300 - comb * .5, pose: 'open', rot: -.7, s: 1.3 },
      sing: v, mood: 'sing', lid: v > .6 ? .55 : .3, brow: 18 + v * 16, nod: 10 * v, look: [Math.sin(t * 2.2) * .6, .2], tilt: -.04 + .03 * Math.sin(t * 2) });
    // бородка під підборіддям (рот вільний)
    if (grow > .08) { const k = Math.min(1, grow * 2.2), top = c.y + 205 * c.s, chin = c.y + 278 * c.s, L = 90 + 190 * k, w = Math.sin(t * 4) * 14, X = c.x;
      const d = `M${X - 132 * c.s * 1.1},${top - 30} C${X - 80},${chin + 6} ${X - 40},${chin + 12} ${X},${chin + 8} C${X + 40},${chin + 12} ${X + 80},${chin + 6} ${X + 132 * c.s * 1.1},${top - 30}`
        + ` C${X + 170},${chin + L * .2} ${X + 130 + w},${chin + L * .45} ${X + 112 + w},${chin + L * .62} Q${X + 118 + w},${chin + L * .8} ${X + 66 + w},${chin + L * .76} Q${X + 54 + w},${chin + L} ${X + w},${chin + L * .94}`
        + ` Q${X - 54 + w},${chin + L} ${X - 66 + w},${chin + L * .76} Q${X - 118 + w},${chin + L * .8} ${X - 112 + w},${chin + L * .62} C${X - 130 + w},${chin + L * .45} ${X - 170},${chin + L * .2} ${X - 132 * c.s * 1.1},${top - 30}Z`;
      path(d, lg(X, top, X, chin + L, '#714632', '#5d3a2a', '#3a2420'), 9);
      for (let i = -4; i <= 4; i++) { const sx = X + i * 22, len = L * (.72 - Math.abs(i) * .05); line(`M${sx},${chin + 22} C${sx + i * 9 + 16},${chin + len * .33} ${sx + i * 4 - 16 + w},${chin + len * .66} ${sx + i * 11 + w},${chin + len}`, 6, i % 2 ? '#a9785c' : '#2e1c16'); } }
    // Маркс гойдається на пасмі, як на ліані
    const mk = seg(t, 88.95, 89.3); if (mk > 0) { const sw = Math.sin((t - 88.95) * 3.4) * .18, ax = 232, ay = 640, L = 560 * back(mk);
      at(ax, ay, 1, sw, () => { line(`M0,0 C40,${L * .35} -30,${L * .65} 0,${L}`, 46); line(`M0,0 C40,${L * .35} -30,${L * .65} 0,${L}`, 28, '#714632');
        marx(0, L + 70, .42, t, { look: [1, -.5], talk: .3 * Math.abs(Math.sin(t * 9)), joy: .6 });
        arm(-60, L + 130, -6, L - 30, { w: 36, len: 70, sleeve: '#241c2c', fore: '#241c2c', roll: false, pose: 'grip', t }); arm(62, L + 130, 6, L - 70, { w: 36, len: 90, sleeve: '#241c2c', fore: '#241c2c', roll: false, pose: 'grip', bend: -1, t }); }); }
    shade(off * .24);
  });
  // бура хвиля з попередньої сцени відступає вниз бородою
  const back0 = 1 - seg(t, 87.8, 88.12); if (back0 > 0) { const y = lerp(2250, -200, eio(back0)); let d = `M-200,2200 V${y}`; for (let i = 0; i < 7; i++) { const x = -200 + i * 220; d += ` C${x + 20},${y - 150} ${x + 200},${y - 150} ${x + 220},${y}`; } path(d + ' V2200Z', '#714632', 12); for (let i = 0; i < 26; i++) line(`M${i * 46 - 60},${y} q${40 * Math.sin(i)},400 0,900`, 6, i % 2 ? '#3a2218' : '#a9785c'); }
}
// 7. «Гром и молнии, туманы и дожди» — Капітал і є погода
function puff(x, y, s, col, col2) { const c = [[-130, 30, 80], [-40, -30, 118], [78, -6, 100], [160, 40, 66], [10, 40, 104]]; at(x, y, s, 0, () => { for (const [a, b, r] of c) ell(a, b, r, r, col, 10); for (const [a, b, r] of c) ell(a, b, r - 7, r - 7, col, 0); for (const [a, b, r] of c) ell(a - r * .2, b - r * .25, r * .5, r * .4, col2, 0); }); }
function bolt(x0, y0, x1, y1, seed, w = 16) { let d = `M${x0},${y0}`; for (let i = 1; i < 6; i++) d += ` L${lerp(x0, x1, i / 6) + (rand(seed + i) - .5) * 190},${lerp(y0, y1, i / 6)}`; d += ` L${x1},${y1}`; line(d, w * 2.6, 'rgba(255,240,150,.55)'); line(d, w, '#fff6c0'); }
function p7(t) {
  const v = singAt(t), snapT = 91.58, zap = [92.57, 93.05], drop = ein(seg(t, 94.75, 95.22));
  const thunder = hit(t, snapT, 6) + hit(t, zap[0], 7) + hit(t, zap[1], 7);
  const c = { x: 540 + Math.sin(t * 2.4) * 24, y: 700 - 10 * pulse(t), s: .7 };
  const [sx, sy, sz, sr] = shots(t, [[91.55, 540, 760, 1.32, -.05], [92.1, 540, 960, 1, .02], [92.55, 420, 1130, 1.24, -.09], [93.05, 660, 1130, 1.25, .09], [93.5, 540, 760, 1.14, -.03], [94.2, 540, 980, .9, .02]], .18);
  cam(sx + Math.sin(t * 90) * 16 * hit(t, snapT, 5), sy + drop * 560, sz * (1 + .5 * drop), sr + .025 * Math.sin(t * 2.2), () => {
    skyBg('#141030', '#2b2250', '#4a3a68', '#6a5a7a'); halftone(-600, -600, 2300, 3100);
    for (let i = 0; i < 9; i++) puff(((rand(i) * 1500 + t * 26) % 1500) - 200, 80 + rand(i + 2) * 760, .7 + rand(i + 4) * .5, '#3a3054', '#4a3e6a');
    lifeStorm(t);
    // місто внизу з парасольками догори дриґом
    skyline(1700, t, 0, 27, '#241c36', '#2e2444', 130, 330, 110);
    for (let i = 0; i < 6; i++) { const x = 90 + i * 180, y = 1400 + (i % 2) * 60, sw = Math.sin(t * 5 + i) * 30, full = seg(t, 94.28, 95.1);
      at(x + sw, y, .8, 0, () => { rect(-30, 70, 60, 100, ['#8a5a9e', '#3f8a80', '#d9704a'][i % 3], 8, 16); ell(0, 40, 36, 38, SKIN, 8); ell(-12, 34, 6, 7, INK, 0); ell(12, 34, 6, 7, INK, 0); line('M-14,56 q14,12 28,0', 5); line('M26,90 L58,-10', 12, SKIN); line('M58,-10 V-70', 8);
        path('M-40,-74 Q58,40 156,-74Z', [RED, GOLD, JADE][i % 3], 8); if (full > 0) for (let k = 0; k < 5; k++) coin(20 + k * 20, -70 - full * 16 * (k % 2), 17 * Math.min(1, full * 2), 0, 0); }); }
    // дощ із монет
    const rain = seg(t, 94.15, 94.4);
    if (rain > 0) for (let i = 0; i < 70; i++) { const q = (t * (1.3 + rand(i) * .5) + rand(i + 2)) % 1; ctx.save(); ctx.globalAlpha = rain; coin(rand(i + 4) * 1140 - 30, 700 + q * 1100, 20 + rand(i + 6) * 12, rand(i), t * 9 + i); ctx.restore(); }
    // Капітал диригує двома парами рук
    const beatK = Math.sin(t * Math.PI / BEAT), snapping = t < 92.3;
    // свині з парасольками злітають вихором — позаду нього, щоб не затуляти обличчя
    for (let i = 0; i < 4; i++) { const a = t * (1.6 + i * .2) + i * 1.57; wpig(540 + Math.cos(a) * (430 + i * 25), 1080 + Math.sin(a) * 240 - i * 40, .34, t, i, Math.sin(a) * .5); }
    const smokeK = seg(t, 93.25, 93.5);
    capital({ t, ...c, arms: 0,
      hl: { x: -450, y: 40 + beatK * 90, pose: 'open', rot: -.5 - beatK * .2, s: 1.35 },
      hr: snapping ? { x: 440, y: -80, pose: t < snapT ? 'pinch' : 'point', rot: .2, s: 1.45 } : { x: 450, y: 40 - beatK * 90, pose: 'point', rot: .5, s: 1.35 },
      ll: { x: -420, y: 640 - beatK * 60, pose: 'open', rot: -1.1, s: 1.2 }, lr: { x: 420, y: 640 + beatK * 60, pose: 'open', rot: 1.1, s: 1.2 },
      sing: v, mood: thunder > .2 ? 'angry' : 'sing', brow: 30 * thunder + v * 16, lid: .12, nod: 12 * v, look: [0, .7], tilt: beatK * .05 });
    // удари по дахах: іскри, злітають дахи й монети
    for (const [i, h] of [91.62, 92.57, 93.05, 93.55, 94.02].entries()) { const u = t - h; if (u < 0 || u > .9) continue; const x = [200, 300, 800, 130, 920][i], y = 1420;
      if (u < .2) { bolt(x < 540 ? x - 110 : x + 110, 620, x, y, i * 17 + Math.floor(t * 30), 12); glow(x, y, 300, '255,245,180', .85); }
      boom(x, y, t, h, { kind: 'mix', n: 16, v: 760, s: .8, dur: .8 });
      at(x + u * (i % 2 ? 220 : -220), y - 560 * u + 800 * u * u, 1 - u * .3, u * 8, () => path('M-80,20 L0,-50 L80,20Z', RED, 8)); }
    // хмари під ним замість тіла
    for (const [x, y, s] of [[220, 1100, .95], [860, 1110, 1], [540, 1170, 1.15]]) puff(x, y + Math.sin(t * 3 + x) * 14, s, '#5a4e80', '#7a6c9c');
    if (t >= snapT && t < snapT + .3) { const [x, y] = CP(c, 440, -110); star(x, y, 150 * eout(seg(t, snapT, snapT + .12)), GOLDL, t * 6, 10); }
    for (const [i, z] of zap.entries()) if (t >= z && t < z + .22) { const [x, y] = CP(c, i ? -450 : 450, i ? 40 : -40); bolt(x, y, i ? 90 : 990, 1420, i * 13 + Math.floor(t * 30), 13); bolt(x, y, i ? 250 : 840, 1620, i * 29 + Math.floor(t * 30), 8); glow(x, y, 260, '255,245,180', .8); }
    // туман
    const fog = seg(t, 93.3, 94.1) * (1 - .55 * seg(t, 94.3, 94.9));
    if (fog > 0) for (let i = 0; i < 16; i++) { const q = eout(seg(t, 93.3 + i * .03, 94.4 + i * .03)); soft(lerp(i % 2 ? 1150 : -70, rand(i) * 1100 - 10, q), lerp(1200, 940 + rand(i + 3) * 760, q), 60 + q * 260, 44 + q * 170, '214,206,228', .55 * fog * q); }
    // крапля, за якою падає камера
    if (t > 94.9) { const y = lerp(1330, 1660, drop); path(`M540,${y - 90} C580,${y - 20} 600,${y + 10} 600,${y + 34} C600,${y + 70} 574,${y + 90} 540,${y + 90} C506,${y + 90} 480,${y + 70} 480,${y + 34} C480,${y + 10} 500,${y - 20} 540,${y - 90}Z`, '#9fdcea', 9); ell(516, y + 24, 13, 22, '#fff', 0, .4); }
  });
  if (thunder > .05) { ctx.fillStyle = `rgba(255,250,225,${Math.min(.3, thunder * .28)})`; ctx.fillRect(0, 0, W, H); }
  lensCoins(t, 94.05, 26, 540, 700, .7);
  speedLines(drop * .6);
}
