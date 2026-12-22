// PART 02: форму губ задають фонеми (lyrics_data.js), а гучність вокалу лише
// регулює розкриття і закриває рот там, де голос насправді мовчить.
(() => {
  const base = visAt;
  const env = t => { const i = Math.round((t - 68.8) * 100); let m = 0; for (let k = -2; k <= 2; k++) m = Math.max(m, ENV2[i + k] || 0); return m; };
  visAt = function (t) {
    const v = base(t); if (!v) return null;
    const e = env(t + .03);
    if (v.o > .05) v.o = Math.min(1, v.o * clamp((e - .035) / .12) * (.86 + .28 * Math.sqrt(e)));
    return v;
  };
})();
