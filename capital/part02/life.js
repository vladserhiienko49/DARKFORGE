// Дрібне паралельне життя: у кожної локації свої мешканці. Усе малюється ПОЗАДУ Капітала, переважно по краях кадру.

// звір, що поводиться як людина: (0,0) — ступні, ~230 px заввишки
const HIDE = { rat: '#9a94a0', frog: '#6cae4f', penguin: '#2b2f45', dog: '#c98a52', rabbit: '#f2ede4', goose: '#f8f5ee', fox: '#e07a32', bear: '#8a5a40', beaver: '#a0673e', cat: '#4a4450', mole: '#5a4652' };
function beast(kind, x, y, s, t, o = {}) {
  const dir = o.dir || 1, walk = o.walk ? Math.sin(t * (o.rate || 12) + (o.i || 0)) : 0, hide = HIDE[kind], coat = o.coat || '#2f5f86';
  at(x, y - Math.abs(walk) * 8 * s, s, o.rot || 0, () => {
    ctx.scale(dir, 1);
    if (kind === 'rat' || kind === 'cat' || kind === 'fox') { const d = `M-30,-55 C-110,-40 -90,-130 -140,${-110 + walk * 20}`; line(d, kind === 'fox' ? 40 : 18); line(d, kind === 'fox' ? 28 : 8, kind === 'rat' ? '#e8a0a8' : hide); }
    if (kind === 'beaver') at(-62, -28, 1, -.3 + walk * .3, () => { ell(0, 0, 56, 24, '#5d3a2a', 7); line('M-34,0 H34 M-18,-14 l36,28', 3, '#a9785c'); });
    for (const sd of [-1, 1]) { const fx = sd * 22 + walk * sd * 30; line(`M${sd * 20},-60 L${fx},-8`, 24); line(`M${sd * 20},-60 L${fx},-8`, 13, kind === 'penguin' || kind === 'goose' ? '#f08a2a' : hide); ell(fx + 12, -4, 24, 11, kind === 'penguin' || kind === 'goose' ? '#f08a2a' : INK, 4); }
    path('M-46,-52 C-58,-120 -36,-146 0,-148 C36,-146 58,-120 46,-52Z', kind === 'penguin' || kind === 'goose' ? hide : coat, 8);
    if (kind === 'penguin') ell(10, -92, 28, 46, '#f8f5ee', 0); else if (kind !== 'goose') path('M-8,-142 L10,-92 L26,-142Z', CREAM, 4);
    at(4, -178 + Math.abs(walk) * 3, 1, Math.sin(t * 6 + (o.i || 0)) * .07, () => {
      const eye = (ex, ey, r = 11) => { ell(ex, ey, r, r + 1, '#fff', 4); ell(ex + 3, ey + 1, r * .45, r * .5, INK, 0); };
      if (kind === 'goose') { line('M-8,44 Q-24,-6 4,-34', 44); line('M-8,44 Q-24,-6 4,-34', 30, hide); }
      const hy = kind === 'goose' ? -44 : 0;
      if (kind === 'rat') for (const sd of [-1, 1]) { ell(sd * 34 - 8, -40, 25, 27, hide, 6); ell(sd * 34 - 8, -40, 13, 15, '#f0a8b0', 0); }
      if (kind === 'bear' || kind === 'beaver' || kind === 'mole') for (const sd of [-1, 1]) ell(sd * 32, -34, 16, 16, hide, 6);
      if (kind === 'rabbit') for (const sd of [-1, 1]) { ell(sd * 18, -74, 14, 46, hide, 6, sd * .18); ell(sd * 18, -74, 5, 30, '#f6a8b4', 0, sd * .18); }
      if (kind === 'fox' || kind === 'cat') for (const sd of [-1, 1]) path(`M${sd * 14},-32 L${sd * 46},-72 L${sd * 46},-12Z`, hide, 6);
      if (kind === 'frog') { ell(0, hy, 56, 36, hide, 7); for (const sd of [-1, 1]) { ell(sd * 26, -34, 20, 20, hide, 6); eye(sd * 26, -36, 12); } line('M-36,6 Q0,28 38,4', 6); }
      else {
        ell(0, hy, kind === 'goose' ? 34 : 48, kind === 'goose' ? 28 : 44, hide, 7);
        if (kind === 'dog') for (const sd of [-1, 1]) ell(sd * 44, -4, 18, 38, '#7a4a2a', 6, -sd * .25);
        if (kind === 'penguin') ell(12, 4, 30, 30, '#f8f5ee', 0);
        eye(4, hy - 12); eye(32, hy - 12);
        if (kind === 'goose' || kind === 'penguin') path(`M30,${hy - 2} L${78},${hy + 8 + Math.abs(walk) * 6} L30,${hy + 18}Z`, '#f08a2a', 5);
        else if (kind === 'mole') { ell(36, 10, 30, 18, '#f0c8b8', 5); ell(62, 8, 12, 12, '#f06a7a', 4); }
        else { ell(34, 16, 26, 18, kind === 'rat' || kind === 'bear' || kind === 'beaver' ? '#e8d0c0' : '#f6efe2', 5); ell(52, 8, 9, 8, INK, 0); line('M24,24 q12,8 24,0', 4); if (kind === 'beaver') rect(30, 26, 18, 18, '#fff', 4, 2); }
      }
      const hat = o.hat, top = kind === 'goose' ? -66 : -38;
      if (hat === 'top') { rect(-28, top - 46, 56, 48, INK, 0, 6); rect(-44, top, 88, 12, INK, 0, 6); rect(-28, top - 12, 56, 10, RED, 0, 0); }
      else if (hat === 'hard') { path(`M-42,${top + 8} A42,40 0 0 1 42,${top + 8}Z`, GOLD, 6); rect(-52, top + 6, 104, 12, GOLD, 5, 6); }
      else if (hat === 'cap') { path(`M-36,${top + 8} Q0,${top - 34} 36,${top + 8}Z`, RED, 6); rect(20, top + 2, 44, 10, RED, 4, 4); }
      else if (hat === 'chef') { rect(-28, top - 32, 56, 40, '#fff', 6, 8); for (const k of [-26, 0, 26]) ell(k, top - 34, 20, 18, '#fff', 5); }
      else if (hat === 'helmet') ell(4, hy - 4, 68, 64, 'rgba(180,225,240,.28)', 8);
    });
    const hand = o.hand || [62 + walk * 14, -86];
    line(`M20,-122 Q62,-118 ${hand[0]},${hand[1]}`, 28); line(`M20,-122 Q62,-118 ${hand[0]},${hand[1]}`, 16, kind === 'penguin' || kind === 'goose' ? hide : coat); ell(hand[0], hand[1], 13, 13, kind === 'penguin' || kind === 'goose' ? hide : '#f6efe2', 5);
    if (o.item) at(hand[0], hand[1], 1, 0, () => o.item(walk));
  });
}
// речі в лапах
const sack = w => at(16, -14, 1, -.2 + w * .12, () => { path('M-16,-26 C-66,0 -52,62 2,62 C56,62 62,2 18,-26Z', '#c8a06a', 7); line('M-18,-26 H20', 8, '#5a3a22'); text('$', 2, 22, 46, INK); });
const net = w => at(0, 0, 1, .7 + w * .5, () => { line('M0,20 V-96', 10, '#8a5a30'); ell(0, -130, 38, 38, 'rgba(255,255,255,.3)', 7); line('M-26,-130 H26 M0,-156 V-104 M-18,-150 L18,-110 M18,-150 L-18,-110', 3); });
const toolHammer = t => () => at(0, 0, 1, .9 - 1.6 * Math.abs(Math.sin(t * Math.PI / BEAT)), () => { line('M0,10 V-70', 12, '#8a5a30'); rect(-32, -100, 64, 34, STEEL, 6, 6); });
const tray = w => { ell(18, -10 + w * 6, 52, 12, '#d9e0e4', 5); path(`M-6,${-14 + w * 6} l24,-40 30,40Z`, '#f2c94c', 5); };
// хто з'являється на мить і зникає: k 0..1
const peekK = (t, period, phase, hold = .45) => { const u = ((t + phase) % period + period) % period; return u > hold + .3 ? 0 : Math.min(1, u / .14, (hold + .3 - u) / .14); };
function peekEyes(x, y, s, k, t) { if (k <= 0) return; at(x, y, s, 0, () => { ell(0, 0, 76, 52 * k, '#1a0f20', 8); for (const sd of [-1, 1]) { ell(sd * 28, -4, 22, 24 * k, GOLDL, 5); ell(sd * 28 + 8 * Math.sin(t * 9), -4, 6, 16 * k, INK, 0); } }); }
function bubbles(x, y, t, n = 5, col = '#eafaff') { for (let i = 0; i < n; i++) { const q = frac(t * .9 + i / n); ctx.save(); ctx.globalAlpha = 1 - q; ell(x + Math.sin(q * 9 + i) * 18, y - q * 130, 8 + q * 10, 8 + q * 10, col, 4); ctx.restore(); } }
const loopX = (t, speed, phase = 0, a = -240, b = 1320) => wrapR(t * speed + phase, a, b);

// ── 3. конвеєрний цех: пацюк-злодій, гусак-охоронець, жаба-бригадир, пінгвін у ліфті, равлик-вантажівка, чобіт-машина
function lifeMint(t) {
  const u = t - 74.5;
  const rx = loopX(u, 330, 60);
  beast('rat', rx, 292 + rx * .02, .52, t, { walk: true, rate: 22, coat: '#3a2f45', hat: 'cap', item: sack });
  beast('goose', rx - 250, 292 + rx * .02, .52, t, { walk: true, rate: 20, hat: 'cap', item: net, i: 2 });
  for (let i = 0; i < 3; i++) { const q = frac(u * .55 + i * .33); coin(rx - 40 - q * 190, 290 + q * q * 130, 15, q, t * 9 + i); }
  // жаба кує шестерню на площадці
  rect(40, 776, 250, 26, STEELD, 7, 8); line('M60,802 L120,880 M270,802 L180,880', 12, STEELD);
  gear(232, 742, 36, 10, t * 2, BRASS, 6); beast('frog', 140, 776, .66, t, { coat: '#d9704a', hat: 'hard', hand: [72, -100], item: toolHammer(t) });
  for (let k = 0; k < 3; k++) if (frac(t / BEAT + k * .1) < .22) star(232 + k * 26 - 26, 704 - k * 14, 20, GOLDL, t * 9, 6);
  // пінгвін катається ліфтом
  const ey = 760 + Math.sin(u * 2.3) * 260; line(`M905,-200 V${ey - 180}`, 6); beast('penguin', 905, ey, .55, t, { hat: 'top', item: tray }); rect(838, ey, 134, 22, BRASS, 7, 6); rect(838, ey - 186, 134, 14, BRASS, 6, 5);
  // труба, з якої на мить визирають очі
  peekEyes(84, 560, .75, peekK(u, 1.9, .3), t);
  // равлик-вантажівка
  const sx = loopX(u, -130, 1000); at(sx, 1668, .8, 0, () => { ell(0, 0, 96, 24, '#c9a06a', 7); ell(-84, -26, 26, 26, '#c9a06a', 7); for (const sd of [0, 1]) { line(`M${-90 + sd * 14},-44 l${-12 + sd * 6},-34`, 7); ell(-102 + sd * 20, -82, 9, 9, '#fff', 4); }
    for (let k = 0; k < 3; k++) rect(-36 + k * 30, -74 - (k % 2) * 30 - 6 * Math.abs(Math.sin(t * 9 + k)), 52, 50, ['#8a5a30', '#c8955a', '#a86432'][k], 6, 6); });
  // чобіт на маятнику дає копняка клерку
  const sw = Math.sin(t * Math.PI / BEAT); line('M930,1140 V1180', 14, STEELD); at(930, 1180, 1, sw * .7 - .1, () => { line('M0,0 V170', 11); path('M-26,170 H24 V228 H66 V262 H-26Z', '#2b2233', 8); rect(-30, 190, 58, 14, GOLD, 4, 3); });
  const kk = Math.max(0, sw); beast('dog', 830 - kk * 70, 1440 - kk * 90, .5, t, { coat: '#3f6b4a', rot: -kk * .9, dir: -1 });
  // миші котять монету по стрічці
  for (let i = 0; i < 3; i++) { const mx = loopX(u, 210 + i * 30, i * 470); at(mx, 1450, .42, 0, () => { ell(0, -26, 34, 24, '#b8b2bc', 7); ell(26, -52, 16, 16, '#b8b2bc', 6); ell(34, -30, 5, 5, INK, 0); line(`M-32,-22 q-30,${10 * Math.sin(t * 20 + i)} -56,0`, 6); }); coin(mx + 34, 1426, 20, 0, t * 12 + i); }
}
// ── 5. море: восьминіг-рибалка з яткою, пінгвіни в ванні-субмарині, морський змій, маяк на ногах, жаба на хмарі
function lifeSeaBack(t, lvl) {
  const u = t - 83.8;
  // маяк, що йде обрієм
  const lx = 1010 - u * 46, st = Math.sin(t * 6); at(lx, 790, .62, st * .03, () => { for (const sd of [-1, 1]) { line(`M${sd * 24},-20 L${sd * 40 + st * sd * 26},80`, 18); ell(sd * 46 + st * sd * 26, 84, 24, 11, RED, 5); }
    path('M-52,-10 L-32,-250 H32 L52,-10Z', CREAM, 9); for (const yy of [-80, -170]) path(`M${-46 + (yy < -100 ? 9 : 2)},${yy} h${yy < -100 ? 74 : 90} l-3,36 h-${yy < -100 ? 74 : 86}Z`, RED, 0);
    rect(-40, -300, 80, 52, GOLDL, 8, 6); path('M-50,-300 L0,-356 L50,-300Z', RED, 8); ctx.save(); ctx.globalAlpha = .28; path(`M0,-274 L${-430},${-330 + st * 90} V${-190 + st * 90}Z`, '#fff6cc', 0); ctx.restore(); });
  // жаба вудить із хмари і витягає чобіт
  const q = frac(u * .42), lift = q < .5 ? 0 : eout((q - .5) * 2); cloud(150 + Math.sin(t) * 16, 250, .42); beast('frog', 150 + Math.sin(t) * 16, 232, .5, t, { coat: RED, hat: 'cap', hand: [80, -96], item: () => line('M-6,8 L70,-60', 9, '#8a5a30') });
  const bx = 224 + Math.sin(t) * 16, by = lerp(720, 250, lift); line(`M${bx},150 V${by}`, 4); at(bx, by, .5, Math.sin(t * 7) * .2, () => path('M-20,0 H20 V50 H56 V82 H-20Z', '#2b2233', 9));
}
function lifeSea(t, lvl) {
  const u = t - 83.8;
  // петлі морського змія
  const sx = loopX(u, 150, 700, -500, 1600); for (let k = 0; k < 3; k++) { const h = 50 + 70 * Math.max(0, Math.sin(t * 4 - k * 1.3)), x = sx - k * 110; line(`M${x - 46},${lvl - 10} Q${x},${lvl - 10 - h * 2} ${x + 46},${lvl - 10}`, 44); line(`M${x - 46},${lvl - 10} Q${x},${lvl - 10 - h * 2} ${x + 46},${lvl - 10}`, 28, '#5da06a'); }
  at(sx + 90, lvl - 120 - 30 * Math.sin(t * 4), .7, -.15, () => { line('M-10,120 Q-30,50 0,10', 44); line('M-10,120 Q-30,50 0,10', 28, '#5da06a'); ell(12, -8, 56, 40, '#5da06a', 8); ell(22, -24, 14, 15, '#fff', 4); ell(27, -23, 6, 7, INK, 0); line('M30,10 q24,12 40,-4', 6); line('M58,8 q30,4 34,30', 8, RED); });
}
function lifeSeaFront(t, lvl) {
  const u = t - 83.8;
  // восьминіг торгує рибою з човна
  at(150 + Math.sin(t * 1.4) * 24, lvl + 50 + Math.sin(t * 3) * 10, .72, Math.sin(t * 3) * .05, () => {
    for (let k = 0; k < 5; k++) { const a = -2.5 + k * .46, w = Math.sin(t * 5 + k) * 30, d = `M0,-70 Q${Math.cos(a) * 110},${-60 + Math.sin(a) * 60 + w} ${Math.cos(a) * 170},${-90 + Math.sin(a) * 110 - w}`; line(d, 28); line(d, 16, '#e06a8a'); if (k % 2) koi(Math.cos(a) * 170, -110 + Math.sin(a) * 110 - w, .2, t, k, a); }
    ell(0, -100, 66, 70, '#e06a8a', 8); for (const sd of [-1, 1]) { ell(sd * 24, -108, 17, 19, '#fff', 5); ell(sd * 24 + 5, -106, 7, 8, INK, 0); } line('M-24,-72 q24,20 48,0', 6);
    line('M96,0 V-230', 10, '#8a5a30'); for (let k = 0; k < 4; k++) path(`M96,-262 L${-2 + k * 49},-214 H${47 + k * 49}Z`, k % 2 ? CREAM : RED, 5);
    path('M-150,-30 H170 L120,56 H-100Z', '#a86432', 9); line('M-140,-4 H158', 6, '#5a3a22'); text('$', 10, 20, 40, GOLDL, INK, 6); });
  // пінгвіни у ванні з перископом
  const px = 930 - Math.sin(t * 1.1) * 30, py = lvl + 70 + Math.sin(t * 3.4) * 9; at(px, py, .68, Math.sin(t * 2.7) * .06, () => {
    beast('penguin', -50, 10, .7, t, { hat: 'chef' }); beast('penguin', 62, 6, .6, t, { dir: -1, hat: 'cap', i: 3 });
    line(`M10,-40 V-190 h${44 * Math.sign(Math.sin(t * 2.2) || 1)}`, 18, STEEL); path('M-130,-40 H130 Q128,62 70,70 H-70 Q-128,62 -130,-40Z', '#f8f5ee', 9); rect(-144, -54, 288, 26, '#fff', 7, 13); });
  bubbles(px + 130, py + 30, t);
  // акулячий плавець у краватці
  const fx = loopX(u, -260, 500, -300, 1380); at(fx, lvl + 215, .75, 0, () => { path('M-70,20 Q-20,-20 10,-110 Q40,-30 80,20Z', '#6a7a8a', 9); path('M8,-42 l22,8 -8,42 -16,10 -10,-16Z', RED, 5); line('M-110,30 q50,-16 100,0 t100,0', 8, CREAM); });
  // пляшка з чоловічком
  const bx = loopX(u, 70, 300); at(bx, lvl + 130 + Math.sin(t * 4) * 12, .55, Math.sin(t * 2.5) * .35, () => { rect(-110, -52, 200, 104, 'rgba(190,235,220,.55)', 8, 50); rect(86, -24, 54, 48, 'rgba(190,235,220,.55)', 7, 8); rect(136, -20, 26, 40, '#8a5a30', 5, 6); guy(-30, 40, .26, 2, t, { happy: true }); });
}
// бенкет під профілем: пацюк краде сир, пес-скрипаль, офіціант-жаба
function lifeFeast(t) {
  beast('dog', 950, 1560, .9, t, { coat: '#5d3a50', hat: 'top', dir: -1, hand: [50, -126], item: () => { ell(8, 8, 30, 20, '#a86432', 6); ell(-24, -2, 20, 15, '#a86432', 6); line(`M${-20 + 30 * Math.sin(t * 12)},-32 l60,52`, 7, CREAM); } });
  for (let i = 0; i < 3; i++) { const q = frac(t * .8 + i / 3); ctx.save(); ctx.globalAlpha = 1 - q; text('♪', 860 - q * 90 + Math.sin(q * 9) * 20, 1370 - q * 150, 56, GOLDL, INK, 8); ctx.restore(); }
  const rx = loopX(t - 83.8, -230, 1100, 500, 1300); beast('rat', rx, 1800, .72, t, { dir: -1, walk: true, rate: 20, coat: '#2f5f86', item: w => path(`M-10,${-20 + w * 6} l60,-22 v46 l-60,10Z`, '#f2c94c', 6) });
}
// ── 6. борода-краєвид: бобри пиляють пасмо, гніздо, перукар-лис, білки-кур'єри, гамак, дверцята в бороді
function lifeBeard(t, P, grow) {
  if (grow < .7) return;
  const k = back(seg(t, 88.35, 88.75)), sw = i => Math.sin(t * 3 + i * 1.7) * 8;   // місця — на видимих ділянках пасм
  if (k <= 0) return;
  { const x = 885, y = 1150 + sw(5), saw = Math.sin(t * 14) * 36;          // два бобри і дворучна пилка
    at(x, y - 20, k, 0, () => { line(`M${-84 + saw},-52 H${84 + saw}`, 20, STEEL); line(`M${-84 + saw},-40 H${84 + saw}`, 6, INK, [10, 10]); beast('beaver', -130 + saw * .3, 20, .82, t, { coat: RED, hat: 'hard', hand: [72 + saw, -84] }); beast('beaver', 130 + saw * .3, 20, .82, t, { dir: -1, coat: '#3f6b4a', hand: [72 - saw, -84] }); });
    for (let i = 0; i < 6; i++) { const q = frac(t * 2.2 + i / 6); line(`M${x + (rand(i) - .5) * 170 * q},${y - 30 + q * q * 200} l8,14`, 6, '#c29472'); } }
  { const x = 190, y = 850 + sw(2);                                  // гніздо з пташенятами
    at(x, y, k * 1.3, 0, () => { for (let i = 0; i < 3; i++) { const o = Math.abs(Math.sin(t * 9 + i * 2)); at((i - 1) * 44, -34 - o * 10, 1, 0, () => { ell(0, 0, 24, 24, GOLDL, 6); ell(-7, -6, 4, 4, INK, 0); ell(9, -6, 4, 4, INK, 0); path(`M-9,2 L0,${-10 - o * 10} L9,2 L0,${8 + o * 10}Z`, '#f08a2a', 4); }); }
      path('M-86,-30 Q0,30 86,-30 Q70,34 0,40 Q-70,34 -86,-30Z', '#c8955a', 8); for (let i = 0; i < 7; i++) line(`M${-70 + i * 22},-8 l34,${18 - (i % 2) * 30}`, 4, '#7a4a2a'); });
    beast('goose', x + 90 - frac(t * .5) * 30, y - 170 - Math.sin(t * 8) * 16, .5, t, { hat: 'cap', dir: -1, item: () => line('M0,0 q10,24 -6,40', 9, '#e8578a') }); }
  { const x = 868, y = 590 + sw(1);                                  // лис-перукар із гігантськими ножицями
    at(x, y, k, 0, () => { const c = .25 + .25 * Math.abs(Math.sin(t * 11)); beast('fox', 0, 0, .86, t, { coat: '#f3e4c4', hand: [66, -96], item: () => { for (const sd of [-1, 1]) at(10, -4, 1, sd * c - .5, () => { line('M0,0 L96,0', 16, STEEL); ell(-20, sd * 14, 17, 17, null, 8); }); } });
      for (let i = 0; i < 5; i++) { const q = frac(t * 1.7 + i / 5); line(`M${70 + q * 80},${-60 + q * q * 190 + i * 6} q14,8 4,24`, 6, '#a9785c'); } }); }
  for (const [i, li] of [[0, 0], [1, 5]]) { const u = .32 + frac(t * .22 + i * .5) * .36, [x, y] = bez(P[li], u); beast('fox', x, y - 70, .56, t, { walk: true, rate: 24, coat: i ? GOLD2 : JADE, dir: x > 540 ? 1 : -1, item: sack }); }
  { const ax = 748, ay = 1360, bx = 1090, by = 1330, mx = (ax + bx) / 2, sag = 90 + Math.sin(t * 2.6) * 24, my = (ay + by) / 2 + sag;   // гамак
    line(`M${ax},${ay} Q${mx},${my + sag} ${bx},${by}`, 12, '#c9485a'); beast('rabbit', mx + 50, (ay + by) / 2 + sag * .95, .56, t, { rot: -1.45, coat: '#8a5a9e' });
    for (let i = 0; i < 3; i++) { const q = frac(t * .7 + i / 3); ctx.save(); ctx.globalAlpha = 1 - q; text('z', mx - 20 + q * 50, my - 110 - q * 100, 30 + q * 34, CREAM, INK, 7); ctx.restore(); } }
  { const x = 800, y = 1520, o = peekK(t, 1.4, .2, .7);   // дверцята в бороді
    at(x, y, 1.1, 0, () => { rect(-50, -110, 100, 130, '#2b1810', 8, 40); if (o > 0) peekEyes(0, -48, .55, o, t); rect(-50, -110, 100 * (1 - o * .9), 130, '#c8955a', 7, 30); ell(-50 + 80 * (1 - o * .9), -40, 7, 7, GOLDL, 3); }); }
}
// ── 7. погода: водопровід на хмарі, ловець блискавок, хмарки-вівці, пацюк з парасольками, злодій на дахах, чайник
function lifeStorm(t) {
  const u = t - 91.55;
  for (let i = 0; i < 3; i++) { const x = loopX(u, 90 + i * 40, i * 430), y = 190 + i * 250 + Math.sin(t * 3 + i) * 20, dir = 1;   // хмарки-вівці
    at(x, y, .55, 0, () => { for (const lx of [-60, -20, 30, 70]) line(`M${lx},30 l${Math.sin(t * 10 + lx) * 16},62`, 14); puff(0, 0, .62, '#b8b0d0', '#d8d2ec'); ell(104 * dir, -20, 36, 34, '#2b2233', 7); ell(94, -30, 8, 9, '#fff', 3); ell(118, -30, 8, 9, '#fff', 3); }); }
  // пацюк відкручує на хмарі кран, з якого ллється
  puff(130, 640, .62, '#4a4070', '#6a5c90'); line('M150,600 h96 v40', 30, STEEL); ell(150, 570, 34, 14, RED, 7); beast('rat', 90, 610, .6, t, { coat: '#3f8a80', hat: 'hard', hand: [80, -84] });
  for (let i = 0; i < 6; i++) { const q = frac(t * 2.1 + i / 6); ell(246 + Math.sin(i) * 5, 650 + q * 320, 7, 13, '#9fdcea', 4); }
  // жаба ловить блискавку в банку
  const zap = peekK(t, .95, .1, .35); puff(940, 540, .6, '#4a4070', '#6a5c90'); beast('frog', 950, 515, .62, t, { dir: -1, coat: GOLD2, hat: 'top', hand: [66, -128], item: () => { rect(-26, -66, 52, 68, 'rgba(210,240,250,.5)', 7, 12); rect(-30, -78, 60, 16, STEELD, 5, 5); if (zap > 0) { bolt(-6, -60, 8, -12, 3 + Math.floor(t * 20), 6); glow(0, -34, 80, '255,240,150', zap); } } });
  // дахами тікає кіт із телевізором, за ним пес
  const rx = loopX(u, 300, 120); beast('cat', rx, 1330 - Math.abs(Math.sin(t * 7)) * 70, .55, t, { walk: true, rate: 22, coat: '#8e1f3a', item: () => { rect(-6, -70, 92, 68, '#8a5a30', 7, 10); rect(6, -58, 56, 44, '#7fc0d8', 4, 8); line('M30,-70 l-20,-30 M40,-70 l24,-28', 5); } });
  beast('dog', rx - 280, 1330 - Math.abs(Math.sin(t * 7 + 1.6)) * 70, .55, t, { walk: true, rate: 20, coat: '#2f5f86', hat: 'cap', item: net, i: 4 });
  // продавець парасольок
  beast('rabbit', 990, 1330 + Math.sin(t * 5) * 8, .62, t, { dir: -1, coat: '#3f6b4a', hat: 'top', item: () => { line('M0,20 V-90', 8); path('M-70,-90 Q0,-170 70,-90 Q35,-112 0,-90 Q-35,-112 -70,-90Z', RED, 7); } });
  // летючий чайник наливає дощ
  const tx = 800 + Math.sin(u * 1.7) * 190; at(tx, 210 + Math.cos(u * 2.3) * 40, .62, -.35 + Math.sin(t * 2) * .15, () => { ell(0, 0, 86, 66, '#e8a04a', 9); line('M70,-10 q60,-10 74,-56', 24, '#e8a04a'); line('M-76,-24 q-60,10 -20,62', 18, BRASS); ell(0, -66, 40, 14, BRASS, 7); ell(0, -86, 13, 13, RED, 5); for (const sd of [-1, 1]) { ell(sd * 26, -6, 12, 13, '#fff', 4); ell(sd * 26 + 3, -4, 5, 6, INK, 0); } });
  peekEyes(880, 860, .8, peekK(u, 1.5, .7, .5), t);
}
// ── переліт: космічний ринок, пес на астероїді, евакуатор комет, тарілка краде корову
function lifeFlight(t) {
  const u = t - 110.69;
  { const x = 150 + Math.sin(u * 1.3) * 30, y = 830 + Math.sin(u * 2) * 20; at(x, y, .66, .06, () => { path('M-190,0 Q-150,110 0,96 Q160,110 190,0Z', '#8a7a9a', 9); for (const [a, b] of [[-90, 40], [30, 60], [110, 30]]) ell(a, b, 22, 14, '#5d4a70', 4);
      line('M-120,0 V-230 M120,0 V-230', 12, '#8a5a30'); for (let k = 0; k < 6; k++) path(`M${-150 + k * 50},-240 h50 l-25,56Z`, k % 2 ? CREAM : RED, 5); beast('frog', 0, 0, .8, t, { coat: '#8a5a9e', hat: 'top', hand: [70, -130], item: () => star(0, -20, 34, GOLDL, t * 3) });
      rect(-150, -52, 300, 56, '#a86432', 8, 8); for (let k = 0; k < 4; k++) star(-100 + k * 66, -68, 22, [GOLDL, '#9fdcea', PINK, GOLD][k], t * 2 + k); }); }
  { const x = loopX(u, 200, 500), y = 330 + Math.sin(t * 2) * 30; at(x, y, .6, Math.sin(t * 3) * .1, () => { ell(0, 70, 150, 64, '#8a7a9a', 9); ell(-50, 60, 24, 15, '#5d4a70', 4); beast('dog', 0, 16, .95, t, { walk: true, coat: '#e8e2d6', hat: 'helmet' }); line('M60,-60 Q130,-90 170,-20', 5); ell(180, -6, 30, 24, JADE, 7); ell(190, -12, 8, 8, '#fff', 3); }); }
  { const x = loopX(-u, 240, 900), y = 1560; at(x, y, .66, -.06, () => { rect(-110, -60, 170, 90, RED, 9, 16); rect(-170, -20, 76, 50, RED, 8, 12); beast('beaver', -60, -36, .5, t, { dir: -1, hat: 'cap' }); for (const wx of [-120, 30]) gear(wx, 34, 34, 9, -t * 8, STEELD, 6);
      line('M60,-50 L170,-110 V-30', 9); const d = 'M170,-30 q120,-10 230,40'; line(d, 40, 'rgba(255,230,160,.5)'); ell(180, -12, 46, 42, GOLDL, 8); star(180, -12, 26, '#fff', t * 4); }); }
  { const x = 930 + Math.sin(u * 2.2) * 40, y = 420 + Math.cos(u * 3) * 16, q = frac(u * .6); at(x, y, .6, Math.sin(t * 4) * .1, () => { ctx.save(); ctx.globalAlpha = .35; path('M-40,20 L-130,360 H130 L40,20Z', '#d8ffd0', 0); ctx.restore(); ell(0, -30, 62, 52, 'rgba(190,230,245,.6)', 7); ell(0, -26, 24, 30, '#8fd06a', 5); ell(-9, -32, 7, 10, INK, 0); ell(9, -32, 7, 10, INK, 0); ell(0, 8, 160, 42, STEEL, 9); for (let k = 0; k < 5; k++) ell(-100 + k * 50, 14, 11, 9, (Math.floor(t * 9) + k) % 2 ? GOLDL : RED, 3); });
    wpig(x + Math.sin(t * 7) * 12, y + lerp(230, 40, q), .2 * (1 - q * .5) + .08, t, 2, q * 6); }
}
// ── 10. орбіта: восьминіг-жонглер, білизна між супутниками, пінгвін-серфер, пацюк краде зірку, равлик-шатл
function lifeOrbit(t) {
  const u = t - 113.74;
  { const x = 90, y = 470 + Math.sin(t * 2.2) * 40; at(x, y, .9, Math.sin(t * 1.7) * .1, () => { for (let k = 0; k < 6; k++) { const a = k * 1.047 + Math.sin(t * 3 + k) * .25, d = `M0,0 Q${Math.cos(a) * 90},${Math.sin(a) * 90 + 30} ${Math.cos(a) * 140},${Math.sin(a) * 120}`; line(d, 26); line(d, 14, '#e06a8a'); }
      ell(0, -10, 58, 56, '#e06a8a', 8); for (const sd of [-1, 1]) { ell(sd * 20, -18, 14, 16, '#fff', 4); ell(sd * 20 + 4, -16, 6, 7, INK, 0); } ell(0, -14, 76, 74, 'rgba(180,225,240,.25)', 7);
      for (let k = 0; k < 3; k++) { const a = t * 4 + k * 2.09, px = Math.cos(a) * 140, py = -130 + Math.sin(a) * 60; ell(px, py, 26, 26, [RED, JADE, GOLD][k], 6); ell(px, py, 40, 10, null, 5, -.3); } }); }
  { const ax = 690, ay = 250, bx = 1120, by = 420 + Math.sin(t * 2) * 30; line(`M${ax},${ay} Q${(ax + bx) / 2},${ay + 190} ${bx},${by}`, 4, CREAM); for (let i = 1; i < 5; i++) { const q = i / 5, x = lerp(ax, bx, q), y = (1 - q) * (1 - q) * ay + 2 * q * (1 - q) * (ay + 190) + q * q * by; at(x, y, .6, Math.sin(t * 6 + i) * .25, () => i % 2 ? path('M-34,0 H34 L48,30 H26 V90 H-26 V30 H-48Z', [RED, CREAM][i > 2 ? 1 : 0], 6) : path('M-18,0 H18 V60 Q40,70 34,88 H-6 L-18,60Z', JADE, 6)); } satellite(ax, ay, .5, t, 1); }
  { const x = loopX(u, 290, 100), y = 1500 + Math.sin(t * 3) * 40; at(x, y, .9, -.12, () => { const d = 'M-60,0 q-130,-20 -300,30'; line(d, 70, 'rgba(255,200,120,.45)'); line(d, 34, 'rgba(255,240,190,.7)'); ell(0, 6, 86, 40, GOLDL, 8); beast('penguin', 0, -16, .8, t, { hat: 'helmet', hand: [70, -120] }); }); }
  { const x = 1010, y = 1260 + Math.sin(t * 2.7) * 30; star(x - 30, y - 250, 46 * (1 - .5 * peekK(u, 1.6, .2, .6)), GOLDL, t * 2); beast('rat', x, y, .82, t, { dir: -1, coat: '#2b2233', hat: 'cap', hand: [58, -170], item: () => { line('M0,10 L20,-50', 8, '#8a5a30'); ell(28, -74, 30, 30, 'rgba(255,255,255,.3)', 6); } }); at(x + 70, y - 10, .5, .2, () => sack(Math.sin(t * 8))); }
  { const x = loopX(-u, 170, 420), y = 230; at(x, y, .8, 0, () => { ell(0, 0, 110, 30, '#c9a06a', 8); ell(40, -56, 66, 62, '#b96a5a', 8); line('M40,-56 q-34,4 -26,34 q30,30 62,0 q18,-40 -16,-66', 8, '#7a3a3a'); for (const sd of [0, 1]) { line(`M${-84 + sd * 20},-16 l${-10 + sd * 8},-46`, 8); ell(-94 + sd * 28, -66, 11, 11, '#fff', 4); } for (let i = 0; i < 4; i++) { const q = frac(t * 3 + i / 4); ell(130 + q * 90, 4 + Math.sin(i) * 12, 26 * (1 - q), 18 * (1 - q), i % 2 ? GOLDL : '#ff8a2a', 4); } }); }
}
// ── розвал світу: кожен поводиться так, ніби все гаразд
function lifeRuin(t, a = 1) {
  if (a <= 0) return;
  const u = t - 118.26; ctx.save(); ctx.globalAlpha = a;
  const slab = (x, y, w, rot, fn) => at(x, y, .72, rot, () => { path(`M${-w},0 H${w} L${w * .6},56 L${w * .1},30 L${-w * .5},64Z`, '#8a4a5a', 9); line(`M${-w * .6},14 l30,26 l26,-18`, 5); fn(); });
  // пара пацюків танцює на шматку даху
  slab(130, 620 + Math.sin(t * 2) * 50, 160, Math.sin(t * 1.6) * .16, () => { const s = Math.sin(t * Math.PI / BEAT); beast('rat', -52 + s * 30, 0, .72, t, { coat: '#8e1f3a', hat: 'top', rot: s * .18 }); beast('rat', 56 + s * 30, 0, .72, t, { dir: -1, coat: '#e8578a', rot: s * .18, i: 1 }); });
  // клерк-бобер далі друкує за столом
  slab(950, 820 + Math.cos(t * 2.3) * 60, 150, Math.sin(t * 1.3 + 2) * .2, () => { beast('beaver', -50, 0, .7, t, { coat: '#2f5f86', hand: [76, -86 + 10 * Math.sin(t * 30)] }); rect(-4, -66, 130, 66, '#8a5a30', 7, 6); rect(30, -102, 70, 38, '#2b2233', 6, 6); for (let i = 0; i < 4; i++) { const q = frac(t * 1.4 + i / 4); at(60 + q * 90, -110 - q * 200 + Math.sin(q * 9) * 30, 1, q * 6, () => rect(-18, -24, 36, 48, '#fdf6e6', 4, 3)); } });
  // пес тікає з телевізором по уламку
  slab(wrapR(u * 190 + 200, -260, 1340), 1500 + Math.sin(t * 3) * 40, 130, -.1, () => beast('dog', 0, 0, .75, t, { walk: true, rate: 22, coat: '#3f6b4a', item: () => { rect(-4, -76, 100, 74, '#8a5a30', 7, 10); rect(8, -64, 62, 48, '#7fc0d8', 4, 8); } }));
  // гусак досі продає кульки
  { const x = wrapR(980 - u * 60, -150, 1230), y = 1330 + Math.sin(t * 2) * 40; for (let i = 0; i < 3; i++) { const bx = x - 70 + i * 60 + Math.sin(t * 3 + i) * 12, by = y - 250 - (i % 2) * 50; line(`M${x - 20},${y - 50} L${bx},${by}`, 4, CREAM); ell(bx, by, 36, 44, [RED, GOLD, JADE][i], 6); } beast('goose', x, y, .6, t, { dir: -1, hat: 'top' }); }
  // равлик евакуює будинок
  { const x = wrapR(-u * 120 + 700, -200, 1280), y = 300 + Math.sin(t * 1.5) * 30; at(x, y, .62, Math.sin(t) * .15, () => { ell(0, 0, 100, 28, '#c9a06a', 8); ell(-86, -28, 26, 26, '#c9a06a', 7); for (const sd of [0, 1]) { line(`M${-92 + sd * 16},-48 l${-10 + sd * 6},-34`, 7); ell(-102 + sd * 22, -86, 10, 10, '#fff', 4); } house(20, -14, 110, 100, '#e8a04a', RED); }); }
  peekEyes(150, 1180, .9, peekK(u, 1.7, .5, .55), t); peekEyes(930, 260, .7, peekK(u, 2.1, 1.4, .5), t);
  ctx.restore();
}
