// PART 03: форму губ задають фонеми, гучність вокалу регулює розкриття.
(() => {
  const base = visAt;
  const env = t => { const i = Math.round((t - 131) * 100); let m = 0; for (let k = -2; k <= 2; k++) m = Math.max(m, ENV3[i + k] || 0); return m; };
  visAt = function (t) {
    const v = base(t); if (!v) return null;
    const e = env(t + .03);
    if (v.o > .05) v.o = Math.min(1, v.o * clamp((e - .035) / .12) * (.86 + .28 * Math.sqrt(e)));
    return v;
  };
})();
