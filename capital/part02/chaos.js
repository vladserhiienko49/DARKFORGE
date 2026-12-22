// Абсурдний задній план: багатошаровий потік дрібних подій. Завжди малюється ПОЗАДУ Капітала.

// імпульс від сильного удару (BEATS з beats.js): різкий старт, швидке згасання
function kick(t) {
  let k = 0; for (const [h, a] of BEATS) { if (h > t + .001) break; if (t - h < .45) k = a * Math.exp(-(t - h) * 11); }
  return k;
}
const wrapR = (v, a, b) => ((v - a) % (b - a) + (b - a)) % (b - a) + a;
const frac = v => v - Math.floor(v);

// --- абсурдні штуки: центр (0,0), розмір близько 220 px ---
const guy = (x, y, s, i, t, o = {}) => courtier(x, y, s, ((i % 5) + 5) % 5, t, { i: Math.abs(i), happy: i % 3 === 0, look: i % 2 ? 1 : -1, ...o });
function chute(y, col, t, i) { line(`M-90,${y} L-16,${y + 130} M90,${y} L16,${y + 130} M0,${y - 30} V${y + 120}`, 5); path(`M-120,${y} Q0,${y - 150} 120,${y} Q80,${y - 28} 40,${y} Q0,${y - 36} -40,${y} Q-80,${y - 28} -120,${y}Z`, col, 8); }

const THINGS = {
  pigChute(t, i) { chute(-140, [RED, JADE, GOLD][i % 3], t, i); wpig(0, 30, .85, t, i, Math.sin(t * 3 + i) * .1); rect(34, 78, 70, 50, '#8a5a30', 6, 8); line('M56,78 q13,-22 26,0', 5); },
  house(t, i) { at(0, 0, 1, Math.PI + Math.sin(t * 2 + i) * .2, () => house(0, 70, 150, 130, ['#e8a04a', '#c9485a', '#8a5a9e', '#3f8a80'][i % 4], RED)); smoke(30, 90, t * 1.4 + i, .8, CREAM, 3); guy(0, -76, .3, i, t, { happy: false, sad: true }); },
  factory(t, i) {
    const w = Math.sin(t * 10 + i);
    for (const sd of [-1, 1]) line(`M${sd * 46},36 L${sd * 46 + w * sd * 36},92 h${sd * 34}`, 22);
    rect(34, -130, 34, 170, RED, 7); rect(80, -96, 30, 136, '#5d3a50', 7); smoke(52, -150, t * 1.3 + i, .9); smoke(95, -116, t * 1.7 + i, .6);
    path('M-110,44 V-44 L-70,-78 V-44 L-30,-78 V-44 L10,-78 V-44 H34 V44Z', '#8a4a5a', 8);
    for (const x of [-72, -20]) { ell(x, -10, 17, 19, '#fff6e4', 5); ell(x + 5 * w, -8, 7, 8, INK, 0); } path('M-70,18 Q-44,44 -14,18Z', INK, 4);
  },
  airship(t, i) { zeppelin(0, -60, .75, t + i); line('M0,-8 Q14,50 0,92', 5); guy(0, 190, .38, i, t); },
  toilet(t, i) {
    path(`M-26,92 Q${Math.sin(t * 31) * 12},${200 + Math.sin(t * 23) * 26} 26,92Z`, '#ff8a2a', 7);
    rect(-92, -120, 60, 110, '#f8f1e2', 8, 10);
    guy(8, 56, .5, i, t, { happy: false, look: 1 });
    path('M-84,-10 H84 Q76,66 28,74 L36,96 H-36 L-28,74 Q-76,66 -84,-10Z', lg(-84, 0, 84, 0, '#d9d4c8', '#ffffff', '#c9c0b2'), 9); ell(0, -10, 88, 16, '#fff', 7);
    at(52, -48, 1, .12, () => { rect(-44, -34, 88, 66, CREAM, 6, 4); for (let k = 0; k < 4; k++) line(`M-34,${-20 + k * 13} h68`, 3, '#8a8078'); });
  },
  tub(t, i) {
    guy(-20, 70, .52, 2 + i * 5, t, { happy: true });
    at(36, -50, 1, Math.sin(t * 8 + i) * .5, () => { line('M0,0 L70,120', 14, STEEL); ell(78, 134, 26, 36, STEEL, 7, -.5); });
    path('M-120,-6 H120 Q112,70 66,78 H-66 Q-112,70 -120,-6Z', lg(-120, 0, 120, 0, '#d9d4c8', '#fff', '#b9b0a4'), 9); rect(-132, -20, 264, 22, '#fff', 7, 11);
    for (const x of [-70, 70]) ell(x, 90, 18, 14, GOLD, 6); for (let k = 0; k < 5; k++) ell(-90 + k * 44, -28 - 8 * Math.abs(Math.sin(t * 6 + k)), 16, 14, '#e8f6fa', 4);
  },
  brolly(t, i) { chute(-190, ['#2b2233', '#8e1f3a', '#2f5f86'][i % 3], t, i); at(0, -50, 1, Math.sin(t * 3 + i) * .14, () => { guy(0, 190, .52, i, t, { happy: false, sad: true }); rect(30, 96, 60, 46, '#5a2f22', 6, 8); }); },
  fish(t, i) {
    const w = Math.sin(t * 12 + i) * 16;
    path(`M90,0 L150,${-52 + w} Q128,0 150,${52 + w}Z`, '#e8803a', 8);
    ell(0, 0, 110, 66, lg(0, -66, 0, 66, '#f6b04a', '#e8803a', '#c9485a'), 9);
    for (let k = 0; k < 3; k++) line(`M${-6 + k * 30},-36 q18,34 0,70`, 4, '#a83a2a');
    ell(-56, -14, 22, 24, '#fff6e4', 6); ell(-60, -12, 9, 10, INK, 0); ell(-56, -14, 30, 32, null, 6); line('M-30,4 q16,40 6,70', 3, GOLD);
    line('M-104,18 q30,14 44,-4', 7); rect(-52, -130, 70, 62, INK, 6, 8); rect(-70, -72, 106, 14, INK, 4, 6); rect(-52, -92, 70, 12, RED, 0);
    line('M20,-64 V-92', 7); ell(20 + 30 * Math.cos(t * 20), -94, Math.abs(34 * Math.cos(t * 20)) + 6, 8, STEEL, 5);
  },
  rider(t, i) { at(0, 30, 1, 0, () => { rocket(0, 0, 1.05, Math.PI / 2 - .12, t + i); }); guy(-10, 70, .42, i, t, { happy: true }); line(`M28,-44 L86,-92`, 10); path(`M86,-92 l64,${8 + Math.sin(t * 14) * 8} -46,30Z`, RED, 6); },
  cowUp(t, i) { for (let k = 0; k < 3; k++) { const x = -80 + k * 80, y = -170 - (k % 2) * 36 + Math.sin(t * 3 + k) * 8; line(`M${x},${y + 46} L0,10`, 4); ell(x, y, 40, 50, [RED, GOLD, JADE][(k + i) % 3], 7); soft(x - 12, y - 18, 10, 16, '255,255,255', .7); } cow(0, 90, .62, Math.sin(t * 2.4 + i) * .22, t); },
  tv(t, i) {
    const w = Math.sin(t * 13 + i);
    for (const sd of [-1, 1]) line(`M${sd * 40},60 L${sd * 40 + w * sd * 38},120 h26`, 18);
    line('M-20,-70 L-70,-140 M20,-70 L70,-140', 7); ell(-70, -142, 12, 12, RED, 5); ell(70, -142, 12, 12, RED, 5);
    rect(-110, -76, 220, 146, '#8a5a30', 10, 28); rect(-92, -58, 140, 110, '#7fc0d8', 7, 20);
    if (i % 2) { ell(-22, -4, 52, 34, '#fff6e4', 6); ell(-22 + 18 * Math.sin(t * 4), -4, 22, 22, '#3f8a80', 4); ell(-22 + 18 * Math.sin(t * 4), -4, 10, 10, INK, 0); } else text('$', -22, 0, 90, GOLDL, INK, 12);
    for (const y of [-30, 10]) ell(78, y, 16, 16, GOLD, 5);
  },
  clock(t, i) {
    const f = Math.abs(Math.sin(t * 9 + i));
    wing(-70, -10, .6, -1, f); wing(70, -10, .6, 1, f);
    for (const sd of [-1, 1]) ell(sd * 54, -86, 30, 26, GOLD, 7); ell(0, 0, 90, 90, GOLD2, 9); ell(0, 0, 70, 70, '#fff6e4', 6);
    for (let k = 0; k < 12; k++) ell(Math.cos(k * .524) * 56, Math.sin(k * .524) * 56, 4, 4, INK, 0);
    line(`M0,0 L${Math.cos(t * 9 + i) * 48},${Math.sin(t * 9 + i) * 48}`, 7); line(`M0,0 L${Math.cos(t * 2 + i) * 32},${Math.sin(t * 2 + i) * 32}`, 10, RED);
  },
  safe(t, i) {
    line('M0,-40 L-6,-170', 8, '#c8955a'); at(-4, -150, 1, Math.sin(t * 5 + i) * .16, () => guy(0, 110, .36, i, t, { happy: false, sad: true }));
    rect(-84, -50, 168, 160, lg(-84, -50, 84, 110, '#8a9aa2', '#4a5860'), 10, 16); rect(-64, -30, 128, 120, '#5b6870', 6, 10);
    gear(-4, 30, 34, 8, t * 3, GOLD, 6); rect(40, 10, 14, 40, STEEL, 5, 5);
    for (let k = 0; k < 4; k++) bill(70 + k * 14, -40 - k * 46 - 10 * Math.sin(t * 8 + k), .38, k + t * 3, t * 9 + k);
  },
  chair(t, i) {
    for (const x of [-60, 60]) path(`M${x - 20},80 Q${x + Math.sin(t * 29 + x) * 10},${178 + Math.sin(t * 21 + x) * 24} ${x + 20},80Z`, '#ff8a2a', 7);
    rect(-80, -160, 160, 190, '#8e1f3a', 10, 46); guy(0, 80, .5, i, t, { happy: true });
    for (const sd of [-1, 1]) rect(sd * 92 - 26, -20, 52, 80, GOLD, 8, 22); rect(-100, 40, 200, 40, GOLD2, 9, 16);
    for (let k = 0; k < 3; k++) { const q = frac(t * .7 + k / 3); ctx.save(); ctx.globalAlpha = 1 - q; text('z', 60 + q * 60, -150 - q * 90, 30 + q * 30, CREAM, INK, 7); ctx.restore(); }
  },
  cannon(t, i) {
    const q = frac(t * .9 + i * .37);
    at(20 + q * 330, -60 - Math.sin(q * 2.6) * 190, 1, q * 9, () => guy(0, 60, .34, i + 1, t, { happy: false }));
    at(0, 20, 1, -.55, () => { rect(-90, -40, 170, 80, lg(0, -40, 0, 40, '#5b6870', '#2b2233'), 9, 30); rect(66, -48, 30, 96, '#2b2233', 8, 8); });
    if (q < .18) star(96, -48, 74 * (1 - q * 4), GOLDL, t * 9, 9);
    ell(-30, 76, 50, 50, '#8a5a30', 10); for (let k = 0; k < 4; k++) line(`M-30,76 l${Math.cos(k * 1.57 + t) * 44},${Math.sin(k * 1.57 + t) * 44}`, 7);
  },
  pot(t, i) {
    for (let k = 0; k < 13; k++) { const q = frac(t * 1.1 + k / 13); coin(62 + q * 70 + Math.sin(k * 7) * 16, -10 + q * q * 520, 22, k, t * 8 + k); }
    at(0, -40, 1, .9, () => { path('M-76,-50 H76 C106,10 90,86 0,90 C-90,86 -106,10 -76,-50Z', lg(-90, 0, 90, 0, GOLD2, GOLDL, GOLD2), 10); ell(0, -50, 82, 20, BRASS, 8); });
    guy(-110, 40, .36, i, t, { happy: true });
  },
  wheel(t, i) {
    gear(0, 0, 112, 16, t * 2.6, i % 2 ? BRASS : STEEL, 9); ell(0, 0, 82, 82, '#3a2438', 8);
    at(0, 4 - 6 * Math.abs(Math.sin(t * 14)), 1, Math.sin(t * 14) * .1, () => guy(0, 70, .34, i, t, { happy: false }));
  },
  bust(t, i) {
    line('M0,-96 V-134', 9); ell(0, -138, Math.abs(120 * Math.cos(t * 17 + i)) + 14, 11, STEEL, 6);
    path('M-92,110 Q-80,50 -34,46 H34 Q80,50 92,110Z', '#a97a4a', 9);
    ell(0, -16, 66, 80, lg(-66, -90, 66, 60, '#d9a86a', '#8a5a30'), 9);
    for (const sd of [-1, 1]) { ell(sd * 24, -30, 13, 9, '#5a2f22', 4); line(`M${sd * 8},-50 l${sd * 34},-6`, 7); }
    ell(0, -6, 12, 20, '#a97a4a', 5); path('M0,18 C-24,6 -54,14 -60,40 C-36,30 -14,42 0,30 C14,42 36,30 60,40 C54,14 24,6 0,18Z', '#5a2f22', 5);
  },
  broom(t, i) {
    at(0, 50, 1, -.14 + Math.sin(t * 4 + i) * .08, () => { line('M-150,0 H90', 16, '#8a5a30'); for (let k = 0; k < 6; k++) bill(-160 - (k % 2) * 22, -34 + k * 14, .5, .3 - k * .12, t * 11 + k); });
    guy(0, 76, .48, i, t, { happy: true });
  },
  uni(t, i) {
    const a = t * 7 + i;
    ell(0, 110, 52, 52, null, 12); for (let k = 0; k < 3; k++) line(`M0,110 l${Math.cos(a + k * 2.09) * 48},${Math.sin(a + k * 2.09) * 48}`, 5); line('M0,110 V60', 10);
    at(0, 60, 1, Math.sin(t * 6 + i) * .12, () => guy(0, 0, .46, i, t, { happy: true }));
    for (let k = 0; k < 4; k++) { const q = frac(t * 1.2 + k / 4); coin(-70 + q * 140, -130 - Math.sin(q * Math.PI) * 90, 20, q * 6, t * 6); }
  },
  sardines(t, i) {
    for (let k = 0; k < 3; k++) at(-70 + k * 70, -10 - 14 * Math.abs(Math.sin(t * 5 + k * 2 + i)), .36, 0, () => guy(0, 190, 1, i + k, t, { happy: k === 1 }));
    rect(-124, -8, 248, 80, lg(0, -8, 0, 72, '#d9e0e4', '#8a9aa2'), 9, 24); rect(-106, 10, 212, 40, RED, 5, 10); text('$ $ $', 0, 31, 30, CREAM);
    line('M124,-8 q40,-10 30,-50 q-16,-24 -30,0', 9, STEEL);
  },
  jaws(t, i) {
    const o = .1 + .34 * Math.abs(Math.sin(t * 12 + i));
    coin(130, 0, 34, t * 2, t * 7);
    for (const sd of [-1, 1]) at(-70, 0, 1, sd * o, () => { path(`M0,0 C20,${sd * 80} 140,${sd * 74} 150,${sd * 6}Z`, '#e8878d', 8); for (let k = 0; k < 5; k++) path(`M${34 + k * 22},${sd * 3} l8,${sd * 20} 12,${-sd * 20}Z`, '#fff6e4', 4); });
    gear(-100, 0, 26, 8, t * 9, GOLD, 5);
  },
  sofa(t, i) {
    const f = Math.abs(Math.sin(t * 8 + i)); wing(-130, -20, .7, -1, f); wing(130, -20, .7, 1, f);
    rect(-124, -76, 248, 90, '#2f8a80', 9, 34); guy(-52, 78, .44, i, t, { happy: true }); guy(52, 78, .44, i + 2, t, { happy: true });
    rect(-140, 30, 280, 46, '#3f8a80', 9, 20); for (const x of [-110, 110]) rect(x - 10, 76, 20, 30, '#5a2f22', 6, 6);
  },
  samovar(t, i) {
    path(`M-30,104 Q${Math.sin(t * 31) * 12},${210 + Math.sin(t * 23) * 26} 30,104Z`, '#ff8a2a', 7);
    path('M-70,-60 H70 C92,0 84,70 44,100 H-44 C-84,70 -92,0 -70,-60Z', lg(-90, 0, 90, 0, GOLD2, GOLDL, GOLD2), 10);
    rect(-50, -96, 100, 36, BRASS, 8, 10); smoke(0, -120, t * 1.6 + i, 1.1); for (const sd of [-1, 1]) line(`M${sd * 76},-30 q${sd * 56},30 ${sd * 2},66`, 12, GOLD);
    line('M0,30 h60 v24', 12, BRASS); ell(-18, 8, 13, 15, '#fff6e4', 5); ell(20, 8, 13, 15, '#fff6e4', 5); ell(-16, 10, 6, 7, INK, 0); ell(22, 10, 6, 7, INK, 0); line('M-20,40 q18,16 38,0', 6);
  },
  megaphone(t, i) {
    ell(0, -170, 54, 66, [RED, JADE, GOLD][i % 3], 8); line('M0,-104 L-10,-30', 5);
    guy(-40, 110, .5, i, t, { happy: false, tongue: true });
    path('M-4,-50 L150,-104 V40 L-4,-14Z', lg(0, -100, 0, 40, '#fff', STEEL), 9); ell(150, -32, 18, 72, '#8a9aa2', 8);
    for (let k = 0; k < 3; k++) { const q = frac(t * 2 + k / 3); ctx.save(); ctx.globalAlpha = 1 - q; line(`M${186 + q * 90},${-88 - q * 40} q${30 + q * 30},56 0,${112 + q * 80}`, 9, CREAM); ctx.restore(); }
  },
  shipFly(t, i) { ship(0, -10, .85, t, i); for (const [x, r] of [[-90, 46], [0, 60], [96, 44]]) ell(x, 72 + Math.sin(t * 4 + x) * 6, r, r * .66, 'rgba(243,228,196,.95)', 7); },
  whaleFly(t, i) { whale(0, 0, .46, t + i, Math.sin(t * 2 + i) * .14); guy(-10, -48, .3, i, t, { happy: true }); },
  satBox(t, i) { satellite(0, 0, .8, t, i); },
  zep(t, i) { zeppelin(0, 0, .7, t + i); },
  plane(t, i) { plane(0, 0, .9, Math.sin(t * 2 + i) * .1, [RED, JADE, GOLD][i % 3]); line('M-110,0 h-70', 4); rect(-300, -26, 124, 52, CREAM, 6, 6); text('$$$', -238, 2, 32, RED); },
};
const ALL_THINGS = Object.keys(THINGS);
function thing(name, x, y, s, t, i = 0, rot = 0) { at(x, y, s, rot, () => THINGS[name](t, i)); }

// Багатошаровий потік. layers: [глибина 0..1, кількість, масштаб, лише з боків]
const CHAOS_LAYERS = [[.35, 11, .34, false], [.58, 8, .52, false], [.82, 5, .72, true]];
function chaos(t, o = {}) {
  const kinds = o.kinds || ALL_THINGS, seed = o.seed || 0, K = kick(t), y0 = o.y0 ?? -200, y1 = o.y1 ?? 2150;
  const cx = o.cx ?? 540, cy = o.cy ?? 960;
  let n0 = seed * 7;
  (o.layers || CHAOS_LAYERS).forEach(([d, n, s, sides], L) => {
    ctx.save(); ctx.translate((cx - 540) * (1 - d), (cy - 960) * (1 - d));
    for (let j = 0; j < n; j++, n0++) {
      const i = n0, r = rand(i + 11), sp = (90 + rand(i + 3) * 170) * d * (o.speed || 1), mode = sides ? 2 + j % 2 : [2, 3, 0, 2, 3, 1][j % 6];
      let x = (j + L) % 2 ? -90 + r * 360 : 1170 - r * 360, y = y0 + frac((j + rand(i + 5) * .7) / n + L * .21) * (y1 - y0);   // здебільшого по боках, де їх видно
      if (sides) x = j % 2 ? 20 + r * 150 : 1060 - r * 150;
      if (mode < 2) { x = -300 + frac(j * .618 + rand(seed + L) + r * .12) * 1680; y = y0 + 80 + rand(i + 7) * Math.min(560, (y1 - y0) * .35); x = wrapR(x + (mode ? -sp : sp) * t, -320, 1400); }
      else if (mode === 2) y = wrapR(y + sp * t, y0, y1); else y = wrapR(y - sp * t, y0, y1);
      x += Math.sin(t * 1.7 + i) * 34; y += Math.sin(t * 2.3 + i * 2) * 26 - 46 * K * d;
      const rot = Math.sin(t * 1.9 + i) * .2 + (mode === 2 && i % 3 === 0 ? t * 1.4 : 0) + (i % 2 ? 1 : -1) * .14 * K;
      thing(kinds[(i * 3 + seed) % kinds.length], x, y, s * 1.3 * (1 + .09 * K), t, i, rot);
    }
    ctx.restore();
    if (o.haze && L < 2) { ctx.save(); ctx.globalAlpha = L ? .5 : 1; ctx.fillStyle = o.haze; ctx.fillRect(-900, -900, W + 1800, H + 1800); ctx.restore(); }
  });
}
// вир: усе по спіралі затягує до (cx,cy)
function vortex(t, o = {}) {
  const kinds = o.kinds || ALL_THINGS, n = o.n || 26, cx = o.cx ?? 540, cy = o.cy ?? 1000, K = kick(t), R = o.R || 1150;
  for (let i = 0; i < n; i++) {
    const q = frac(t * (o.speed || .2) * (.75 + rand(i + 2) * .5) + i / n + rand(i) * .04), r = lerp(R, o.r1 || 230, Math.pow(q, 1.25)) * (1 + .05 * K);
    const a = i * 2.399 + q * 4.2 + t * .25, a2 = Math.min(1, q * 7, (1 - q) * 4) * (o.alpha ?? 1);
    ctx.save(); ctx.globalAlpha = a2;
    thing(kinds[i % kinds.length], cx + Math.cos(a) * r, cy + Math.sin(a) * r * 1.3, (o.s || .62) * 1.5 * (1 - .45 * q) * (1 + .1 * K), t, i, a * .6 + q * 5 * (i % 2 ? 1 : -1));
    ctx.restore();
  }
}
// салюти по боках на кожен сильний удар
function beatFireworks(t, from, to, y0 = 240, y1 = 900) {
  BEATS.forEach(([h, a], i) => { if (h < from || h > to || t < h || t > h + .8) return; boom(i % 2 ? 930 - rand(i) * 110 : 150 + rand(i) * 110, lerp(y0, y1, rand(i + 4)), t, h, { kind: 'conf', n: 18, v: 560, s: .55, dur: .8, seed: i }); });
}
// монетний водоспад
function coinfall(x, y0, y1, t, seed = 0, w = 90, n = 34) {
  for (let i = 0; i < n; i++) { const q = frac(t * (.75 + rand(i + seed) * .3) + i / n); coin(x + (rand(i + seed + 9) - .5) * w * (1 + q), lerp(y0, y1, q * q * .6 + q * .4), 17 + rand(i + 3) * 15, i, t * 7 + i); }
}

// --- фони конкретних сцен ---
// паперова буря: двоє клерків з теками врізаються один в одного
function collide(x, y, s, t, phase = 0) {
  const q = frac(t * .72 + phase), near = q < .5 ? ein(q * 2) : 1 - eout((q - .5) * 2);
  for (const sd of [-1, 1]) at(x + sd * (190 - 150 * near) * s, y, s, sd * (q > .5 ? (1 - near) * .9 : -.12), () => courtier(0, 0, 1, sd > 0 ? 3 : 0, t, { i: sd > 0 ? 2 : 1, look: -sd, happy: false, tongue: q > .5 }));
  if (q > .5) { const u = q - .5; for (let i = 0; i < 16; i++) at(x + (rand(i) - .5) * 900 * u * s, y - 270 * s - rand(i + 4) * 560 * u * s + 900 * u * u * s, s, u * 12 + i, () => rect(-26, -34, 52, 68, i % 4 ? '#fdf6e6' : GOLDL, 5, 4)); if (u < .12) star(x, y - 240 * s, 130 * s, GOLDL, t * 8, 10); }
}
// труба з димом і заклепками
function stack(x, y, h, t, i) { rect(x - 38, y - h, 76, h, i % 2 ? '#8a4a5a' : '#5d3a50', 8, 6); for (let k = 1; k < 4; k++) rect(x - 44, y - h * k / 4, 88, 16, GOLD2, 5, 4); rect(x - 48, y - h - 24, 96, 30, '#2b2233', 7, 6); smoke(x, y - h - 50 - 14 * kick(t), t * 1.2 + i, 1.2, '#d9c9b4', 5); }
function mintBack(t, cx, cy) {
  for (const [x, h, i] of [[170, 420, 0], [300, 300, 1], [790, 340, 2], [920, 470, 3]]) stack(x, 1420, h, t, i);
  chaos(t, { seed: 3, cx, cy, y0: -220, y1: 1300, haze: 'rgba(70,40,44,.26)', kinds: ['wheel', 'factory', 'safe', 'sardines', 'clock', 'jaws', 'airship', 'brolly', 'pot', 'megaphone'], layers: [[.4, 10, .34, false], [.66, 7, .46, false], [.86, 4, .6, true]] });
  collide(150, 1360, .4, t, 0); collide(930, 1370, .42, t, .5);
  // цехова біганина внизу: клерки повзуть, падають, тягають мішки
  for (let k = 0; k < 4; k++) { const q = frac((t - 74) * .17 + k / 4), dir = k % 2 ? 1 : -1, x = dir > 0 ? lerp(-240, 1320, q) : lerp(1320, -240, q); crawler(x, 1700 + (k % 2) * 110, .6 + (k % 2) * .1, (k + 1) % 5, t + k, { i: k + 2, dir, happy: k % 3 === 0, sad: k % 3 === 1, tongue: k === 2 }); }
  slipper(780, 1900, .5, t, 1); tug(250, 1960, .66, t); collide(640, 1760, .44, t, .27);
  for (let k = 0; k < 3; k++) thing(['safe', 'jaws', 'wheel'][k], wrapR(k * 520 + t * (150 + k * 40), -250, 1330), 1620 + (k % 2) * 200 - 60 * Math.abs(Math.sin(t * 6 + k)), .7, t, k + 1, Math.sin(t * 5 + k) * .2);
  coinfall(40, -100, 1450, t, 3, 80, 26); coinfall(1045, -100, 1450, t, 11, 80, 26);
  beatFireworks(t, 74.5, 78.3, 200, 760);
}
function seaBack(t, cx, cy) {
  chaos(t, { seed: 5, cx, cy: cy + 320, y0: -80, y1: 860, haze: 'rgba(127,192,216,.26)', kinds: ['shipFly', 'fish', 'whaleFly', 'airship', 'brolly', 'tub', 'samovar', 'pigChute', 'plane'], layers: [[.45, 8, .3, false], [.72, 6, .44, true]] });
}
// бенкетна зала за профілем: офіціанти з тацями, люстри, літаючий посуд
function feastBack(t) {
  for (const [x, i] of [[180, 0], [560, 1], [930, 2]]) at(x, 900, 1, Math.sin(t * 2.4 + i * 2) * .24, () => { line('M0,0 V170', 9, GOLD2); ell(0, 178, 90, 22, GOLD, 7); for (let k = -2; k <= 2; k++) { line(`M${k * 40},178 v-28`, 7, CREAM); star(k * 40, 138, 13 + 5 * Math.sin(t * 19 + k + i), '#ff8a2a', t * 4, 5); } });
  chaos(t, { seed: 9, y0: 980, y1: 2080, haze: 'rgba(120,30,52,.3)', kinds: ['sardines', 'jaws', 'samovar', 'cowUp', 'chair', 'sofa', 'tv', 'clock', 'fish', 'pot'], layers: [[.45, 9, .32, false], [.75, 6, .44, true]] });
  for (let k = 0; k < 4; k++) { const dir = k % 2 ? 1 : -1, x = wrapR(rand(k + 61) * 1500 + dir * t * (170 + k * 30), -220, 1300), y = 1760 + (k % 3) * 90, hop = 18 * Math.abs(Math.sin(t * 9 + k));
    courtier(x, y - hop, .46, k % 5, t, { i: k + 1, look: dir, happy: true }); at(x + dir * 58, y - 215 - hop, 1, Math.sin(t * 9 + k) * .2, () => { ell(0, 0, 74, 16, '#d9e0e4', 6); house(0, -6, 52, 50, ['#e8a04a', '#8a5a9e'][k % 2], RED); }); }
}
// чотири рекламні декорації
function adBack(t, cx, cy) {
  if (t < 103.07) {
    chaos(t, { seed: 12, cx, cy, y0: -160, y1: 1650, kinds: ['megaphone', 'tv', 'clock', 'uni', 'cannon', 'brolly', 'sofa', 'pigChute', 'jaws'], layers: [[.5, 8, .34, false], [.82, 6, .52, true]] });
    collide(940, 1690, .46, t, .2);
  } else if (t < 106.76) {
    for (const [x, i] of [[30, 0], [1050, 1]]) { const y = 620 + i * 260 + Math.sin(t * 2 + i) * 90; line(`M${x},180 V${y}`, 6); at(x, y + 190, 1, Math.sin(t * 3 + i) * .16, () => { courtier(0, 0, .5, i ? 4 : 2, t, { i: i + 1, happy: true }); line(`M30,-120 L${(i ? -1 : 1) * (90 + Math.sin(t * 12) * 30)},-170`, 9); rect((i ? -1 : 1) * (90 + Math.sin(t * 12) * 30) - 34, -190, 68, 26, '#8a5a30', 6, 6); }); }
    chaos(t, { seed: 17, cx, cy, y0: -200, y1: 2150, kinds: ['pigChute', 'plane', 'airship', 'brolly', 'toilet', 'broom', 'rider', 'sofa', 'megaphone'], layers: [[.45, 9, .32, false], [.8, 6, .5, true]] });
    beatFireworks(t, 103.1, 106.7, 120, 500);
  } else if (t < 110.69) {
    coinfall(20, -100, 1420, t, 5, 70, 24); coinfall(1060, -100, 1420, t, 9, 70, 24);
    chaos(t, { seed: 21, cx, cy, y0: -160, y1: 1560, haze: 'rgba(80,16,44,.24)', kinds: ['fish', 'jaws', 'tv', 'chair', 'bust', 'sardines', 'uni', 'clock', 'cowUp', 'wheel'], layers: [[.46, 9, .34, false], [.78, 6, .5, true]] });
    beatFireworks(t, 106.8, 110.6, 200, 800);
  } else {
    chaos(t, { seed: 27, cx, cy, y0: -200, y1: 2150, kinds: ['satBox', 'rider', 'toilet', 'tub', 'chair', 'samovar', 'safe', 'cowUp', 'whaleFly', 'pigChute'], layers: [[.45, 9, .3, false], [.8, 6, .48, true]] });
    beatFireworks(t, 110.7, 113.3, 200, 800);
  }
}
const SPACE_KINDS = ['satBox', 'rider', 'toilet', 'safe', 'pot', 'bust', 'cowUp', 'tub', 'sofa', 'samovar', 'whaleFly', 'clock'];
const RUIN_KINDS = ['house', 'factory', 'safe', 'clock', 'tv', 'wheel', 'house', 'brolly', 'bust', 'pot', 'factory', 'cowUp', 'chair', 'toilet', 'pigChute'];
// розвал світу: уламки, шестерні й цеглини крутяться разом з усім іншим
function rubble(t, cx, cy, n, a = 1) {
  for (let i = 0; i < n; i++) { const q = frac(t * (.16 + rand(i) * .2) + rand(i + 6)), r = lerp(1200, 260, q), an = rand(i + 2) * 6.283 + q * 3.6 + t * .3;
    ctx.save(); ctx.globalAlpha = a * Math.min(1, q * 6, (1 - q) * 4);
    at(cx + Math.cos(an) * r, cy + Math.sin(an) * r * 1.3, (1.9 - q * 1.1), an * 2 + i, () => { if (i % 4 === 0) gear(0, 0, 40, 10, 0, BRASS, 6); else if (i % 4 === 1) path('M-44,-20 L20,-40 L48,14 L-6,38Z', '#c9485a', 7); else if (i % 4 === 2) { rect(-40, -22, 80, 44, '#d9704a', 6, 4); line('M0,-22 V0 M-40,0 H40', 5); } else bill(0, 0, .5, 0, t * 9 + i); });
    ctx.restore(); }
}
