// Артикуляція за таймінгами складів (дані — lyrics_data.js)
const SHAPES = {   // o — відкриття, w — ширина, r — округлення
  A: { o: .95, w: 1.02 }, O: { o: .72, w: .9, r: .9 }, U: { o: .34, w: .8, r: 1 }, E: { o: .56, w: 1.14 }, I: { o: .3, w: 1.26, teeth: 2 },
  M: { o: 0, w: 1, m: 1 }, F: { o: .13, w: 1, f: 1 }, L: { o: .44, w: 1, l: 1 }, T: { o: .26, w: 1.05 }, S: { o: .17, w: 1.22, teeth: 2 }, H: { o: .28, w: .82, r: .65 }, K: { o: .38, w: 1 },
};
const REST = { o: 0, w: 1, r: 0 };
const mix = (a, b, k) => ({ o: lerp(a.o, b.o, k), w: lerp(a.w, b.w, k), r: lerp(a.r || 0, b.r || 0, k), m: k > .5 ? b.m : a.m, f: k > .5 ? b.f : a.f, l: k > .5 ? b.l : a.l, teeth: k > .5 ? b.teeth : a.teeth });
const shapeOf = s => { const v = SHAPES[s[2]]; return { ...v, o: Math.min(1, v.o * s[3]) }; };
function visAt(t) {
  t += .03;   // губи трохи випереджають звук
  let i = -1; for (let lo = 0, hi = SYL.length - 1; lo <= hi;) { const m = (lo + hi) >> 1; if (SYL[m][0] <= t) { i = m; lo = m + 1; } else hi = m - 1; }
  if (i < 0) return null;
  const cur = SYL[i], prev = SYL[i - 1], next = SYL[i + 1];
  if (t > cur[1]) {   // пауза: рот закривається; у довгій паузі повертається усмішка
    if (next && next[0] - cur[1] < .3) return mix(shapeOf(cur), shapeOf(next), seg(t, cur[1], next[0]));
    return t < cur[1] + .25 ? mix(shapeOf(cur), REST, seg(t, cur[1], cur[1] + .1)) : null;
  }
  const from = prev && cur[0] - prev[1] < .12 ? shapeOf(prev) : REST;
  return mix(from, shapeOf(cur), eout(seg(t, cur[0], cur[0] + Math.min(.07, (cur[1] - cur[0]) * .6))));
}
const singAt = t => visAt(t)?.o || 0;
// слово k у рядку li: [початок, кінець]
const word = (li, k = 0) => WORDS.find(w => w[2] === li && w[3] === k);
