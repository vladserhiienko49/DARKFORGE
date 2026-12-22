// 38.338–53.575: приспів (двічі) — батончики в руках і піар-менеджер із рупором
// «Ліва» рука — ліва рука самого Капітала, тобто праворуч на екрані.
function rosette(x, y, r, col, rot) { at(x, y, 1, rot, () => { ctx.strokeStyle = col; ctx.lineWidth = 2.5; for (let i = 0; i < 18; i++) { ctx.beginPath(); ctx.ellipse(0, 0, r, r * .36, i * Math.PI / 18, 0, 7); ctx.stroke(); } ell(0, 0, r * .46, r * .46, col, 4); text('$', 0, 4, r * .6, CREAM); }); }
function noteFrame(t, col, dark, drawPortrait) {
  rect(-452, -672, 904, 1344, INK, 0, 34); rect(-470, -690, 904, 1344, col, 11, 34);
  at(-18, -18, 1, 0, () => {
    ctx.strokeStyle = dark; ctx.lineWidth = 3;
    for (let j = 0; j < 34; j++) { ctx.beginPath(); for (let x = -420; x <= 420; x += 14) ctx.lineTo(x, -620 + j * 37 + Math.sin(x * .025 + j * .8 + t * 2) * 13); ctx.stroke(); }
    ctx.lineWidth = 12; ctx.strokeRect(-412, -632, 824, 1264); ctx.lineWidth = 4; ctx.strokeRect(-386, -606, 772, 1212);
    for (let i = 0; i < 27; i++) for (const y of [-619, 619]) ell(-390 + i * 30, y, 8, 8, CREAM, 3);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) rosette(sx * 318, sy * 540, 92, dark, t * .5 * sx * sy);
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, -30, 340, 440, 0, 0, 7); ctx.clip(); ctx.fillStyle = rg(0, -100, 40, 520, '#fdf0c8', col); ctx.fillRect(-360, -490, 720, 920); burst(0, -90, t * .12, 'rgba(255,255,255,.3)', 28); drawPortrait(); ctx.restore();
    ell(0, -30, 340, 440, null, 30); ctx.strokeStyle = BRASS; ctx.lineWidth = 17; ctx.stroke(); for (let i = 0; i < 40; i++) ell(Math.cos(i * .157) * 340, -30 + Math.sin(i * .157) * 440, 7, 7, GOLDL, 2.5);
    path('M-250,475 Q0,440 250,475 L232,570 Q0,540 -232,570Z', CREAM, 8); for (let i = 0; i < 7; i++) star(-150 + i * 50, 514 - 22 * Math.sin(i / 6 * Math.PI) + 14, 18, i % 2 ? RED : GOLD, t + i);
  });
}
function poster(x, y, s, rot, t, i) { at(x, y, s, rot, () => { rect(-260, -330, 520, 660, CREAM, 14, 18); rect(-232, -302, 464, 604, [RED, JADE, '#453658', GOLD][i % 4], 7); ctx.save(); ctx.beginPath(); ctx.rect(-232, -302, 464, 604); ctx.clip(); burst(0, 0, t * .6 + i, 'rgba(255,255,255,.25)', 14); at(0, 0, 1, 0, () => centerFace({ t: t + i, mood: i % 2 ? 'greed' : 'smug', lid: .2 })); ctx.restore(); }); }
function camFlash(x, y, t, t0) { const k = seg(t, t0, t0 + .22); if (k > 0 && k < 1) { ctx.save(); ctx.globalAlpha = 1 - k; star(x, y, 60 + 200 * k, '#fff', t0, 8); ctx.restore(); } }
// політ «підморгування» від ока до Маркса
function winkFly(t, t0, x0, y0, x1, y1) {
  for (let i = 0; i < 5; i++) { const k = seg(t, t0 + i * .07, t0 + .42 + i * .07); if (k <= 0 || k >= 1) continue;
    const x = lerp(x0, x1, k), y = lerp(y0, y1, k) - Math.sin(k * Math.PI) * 110; star(x, y, (i ? 30 : 52) * (.6 + .4 * Math.sin(k * Math.PI)), i % 2 ? '#fff' : GOLDL, t * 9 + i, 4); }
}
function chorus(t, t0, t1, li, which) {
  const left = word(li, 1)[0], snick = word(li, 3)[0], right = word(li, 5)[0], mars = word(li, 7)[0];
  const my = word(li + 1, 0)[0], pr = word(li + 1, 1)[0], man = word(li + 1, 2)[0], karl = word(li + 1, 3)[0], mx = word(li + 1, 4)[0];
  const z = t < snick ? lerp(1.0, 1.08, seg(t, t0, snick)) : t < right ? 1.14 : t < mars ? 1.08 : t < my ? 1.12 : lerp(1.04, .96, eio(seg(t, my, t1)));
  // Маркс: ліворуч у першому приспіві, праворуч у другому
  const side = which ? 1 : -1;
  const turn = which ? man + .02 : man + .2, w0 = which ? karl + .05 : mx - .08, w1 = which ? mx + .36 : mx + .78, back0 = which ? w1 : w1 + .12;
  const see = eio(seg(t, turn, turn + .34)) * (1 - eio(seg(t, back0, back0 + .24)));
  const wink = eio(seg(t, w0, w0 + .14)) * (1 - eio(seg(t, w1 - .12, w1)));
  const mX = which ? 865 : 215, mY = which ? 1425 : 1395, joy = seg(t, w0 + .4, w0 + .5) * (1 - seg(t, w1 + .3, w1 + .45));
  const cx = (t >= snick && t < right ? 600 : t >= mars && t < my ? 480 : 540) + side * 30 * see;
  cam(cx, 920 + 26 * see, z * (1 + .05 * see) * (1 + .02 * pulse(t)), (t >= snick && t < right ? .035 : t >= mars && t < my ? -.035 : .02 * Math.sin(t * 2)), () => {
    if (which === 0) { skyBg('#7a1f2a', '#c8423a', '#f39a52', '#f6cf5a'); burst(540, 860, t * .14, 'rgba(255,240,180,.3)', 26); }
    else { skyBg('#0f4a45', '#2b8a8a', '#e8578a', '#f6b25a'); burst(540, 860, -t * .16, 'rgba(255,230,200,.28)', 30); }
    halftone(-500, -500, 2100, 2900);
    circus(t, { seed: which ? 3 : 7, n: 6, y0: 80, y1: 1150, s: .42, speed: 1.4, tumble: which > 0 });
    // гігантські батончики пролітають далеко позаду
    for (let i = 0; i < 6; i++) { const k = (t * .22 + i / 6) % 1; ctx.save(); ctx.globalAlpha = .9; chocoBar(i % 2 ? 90 + 40 * Math.sin(t + i) : 990 - 40 * Math.sin(t + i), 2100 - k * 2500, .5, t * (i % 2 ? 1.4 : -1.2) + i, (i + which) % 2 ? 'MARS' : 'SNICKERS'); ctx.restore(); }
    // піар-кампанія: афіші з Капіталом і спалахи камер
    if (t > pr) [[150, 300, -.14], [930, 330, .12], [110, 930, .1], [975, 950, -.1]].forEach(([x, y, r], i) => poster(x, y, .46 * back(seg(t, pr + i * .11, pr + .3 + i * .11)), r + .04 * Math.sin(t * 5 + i), t, i + which * 2));
    const barS = name => (x, y) => chocoBar(x, y - 225, 1.05 * (1 + .12 * pulse(t)), name === 'MARS' ? -.14 : .14, name);
    const hr = kp(t, [[t0 - .2, { x: 440, y: 300, pose: 'fist', rot: .1 }], [left, { x: 450, y: 170, pose: 'open', rot: .2 }], [snick, { x: 470, y: 130, pose: 'grip', rot: .25, item: barS('SNICKERS') }],
      [mars + .7, { x: 440, y: 90, pose: 'grip', rot: .1, item: barS('SNICKERS') }], [pr, { x: 520, y: -10, pose: 'grip', rot: .4, item: barS('SNICKERS') }]], 1);
    const hl = kp(t, [[t0 - .2, { x: -440, y: 300, pose: 'fist', rot: -.1 }], [right, { x: -450, y: 170, pose: 'open', rot: -.2 }], [mars, { x: -470, y: 130, pose: 'grip', rot: -.25, item: barS('MARS') }],
      [mars + .7, { x: -440, y: 90, pose: 'grip', rot: -.1, item: barS('MARS') }], [pr, { x: -520, y: -10, pose: 'grip', rot: -.4, item: barS('MARS') }]], -1);
    pig(580, 2000, .8, t, { walk: t * 6 });
    const bob = Math.abs(Math.sin((t - DROP) / BEAT * Math.PI));
    const bodyX = 540 + 22 * Math.sin((t - DROP) / BAR * Math.PI * 2) * (1 - see) + side * 26 * see, bodyY = 920 - 22 * bob * (1 - .7 * see);
    // нижня рука з боку Маркса показує на нього «пальцем-пістолетом»
    const recoil = 40 * hit(t, w0 + .08, 7);
    const aim = see > .05 ? { x: side * lerp(330, 455, see), y: lerp(700, 290, see) - recoil, pose: 'point', rot: side < 0 ? 3.5 : 2.78, flip: side, s: 1.4, wx: side * lerp(300, 430, see), wy: lerp(740, 222, see) - recoil, cx: side * 600, cy: 520 } : null;
    capital({ t, x: bodyX, y: bodyY, s: .8, hl, hr, ll: side < 0 ? aim : null, lr: side > 0 ? aim : null,
      yaw: side * see, pitch: see, wink, winkSide: -1,
      mood: 'smug', brow: 16 * hit(t, snick, 3) + 16 * hit(t, mars, 3) + 10 * pulse(t),
      lid: .2, look: see > .1 ? [side, .95] : t >= left && t < right ? [.9, .1] : t >= right && t < my ? [-.9, .1] : [0, 0],
      tilt: side * .13 * see + (1 - see) * (t >= left && t < right ? .09 : t >= right && t < my ? -.09 : .07 * Math.sin((t - DROP) / BEAT * Math.PI)), spread: 18 * barPulse(t, 3) * (1 - see), pull: barPulse(t, 2), reelSpin: barPulse(t, 1.4) });
    boom(975, 800, t, snick, { kind: 'conf', n: 22, v: 620 }); boom(105, 800, t, mars, { kind: 'conf', n: 22, v: 620 });
    camFlash(120, 560, t, pr + .1); camFlash(970, 640, t, pr + .32); camFlash(180, 1300, t, man + .1); camFlash(940, 1260, t, mx);
    // Карл Маркс з рупором
    if (t > man - .25) {
      const k = back(seg(t, man - .25, man + .15)), grow = back(seg(t, karl, karl + .3));
      if (which === 0) marx(215, lerp(2500, 1520, k) - 40 * grow, .66 + .16 * grow, t, { horn: 1, talk: t > karl && t < w0 ? pulse(t * 2) : 0, look: see > .3 ? [1, -1] : [0, 0], joy });
      else {   // другий раз — на банкноті, що виїжджає знизу, і сам маркс з іншого боку
        marx(865, lerp(2500, 1540, k), .7, t, { horn: -1, talk: t < w0 ? pulse(t * 2) : 0, look: see > .3 ? [-1, -1] : [0, 0], joy });
        if (t > karl - .2) at(230, lerp(2500, 1570, back(seg(t, karl - .2, karl + .2))), .46, -.12 + .04 * Math.sin(t * 6), () => noteFrame(t, '#9fbd7a', '#4e7a48', () => marx(0, -90, 1.3, t)));
      }
    }
    winkFly(t, w0 + .24, bodyX + side * 190, bodyY + 40, mX, mY);
    if (joy > 0) for (let i = 0; i < 3; i++) { const k = (t * 1.6 + i / 3) % 1; ctx.save(); ctx.globalAlpha = joy * (1 - k); star(mX + (i - 1) * 110, mY - 120 - k * 130, 30, '#e8577a', t * 3 + i, 5); ctx.restore(); }
    for (let i = 0; i < 10; i++) { const q = (t * .3 + rand(i + 2)) % 1; coin((i % 2 ? 930 : 0) + rand(i + 9) * 150, -250 + q * 2400, 24 + rand(i) * 22, 0, q * 16 + i); }
  });
}
function s6(t, t0, t1) { chorus(t, t0, t1, 4, 0); }
function s7(t, t0, t1) { chorus(t, t0, t1, 6, 1); }
