// Капітал гладить Маркса, і той поступово стає котом. Маркс — той самий marx(), котячі риси накладено зверху.
const CAT_ON = 108.72, CAT_OFF = 112.1;          // від повороту Капітала до моменту, коли рука забирає свинку
function catState(t) {
  return {
    on: eio(seg(t, CAT_ON, 109.0)) * (1 - eio(seg(t, CAT_OFF, 112.45))),     // жест і нове місце Маркса
    push: eio(seg(t, 109.15, 109.45)) * (1 - eio(seg(t, 111.1, 111.45))),    // наїзд камери
    surprise: seg(t, 108.9, 109.02) * (1 - seg(t, 109.55, 109.8)),
    ears: back(seg(t, 109.25, 109.55)), nose: back(seg(t, 109.5, 109.75)), wh: eout(seg(t, 109.68, 110.0)), eyes: eio(seg(t, 109.82, 110.12)),
    happy: seg(t, 110.3, 110.42), purr: eio(seg(t, 110.35, 110.7)), ph: (t - 108.98) * Math.PI * 2 / .72,
  };
}
const FUR = '#cfc8bd', FUR2 = '#8a8078', PNOSE = '#f48ea2';
// (0,0) — як у marx()
function catFace(k, t) {
  if (k.ears > 0) for (const sd of [-1, 1]) at(sd * 124, -214, k.ears, sd * (.22 + .12 * Math.max(0, Math.sin(t * 6 + sd)) * k.purr), () => {
    path('M-66,26 Q-44,-70 8,-142 Q52,-66 64,30 Q0,0 -66,26Z', FUR, 9); path('M-34,6 Q-22,-50 6,-100 Q28,-48 34,8 Q0,-10 -34,6Z', '#f6a8b4', 5);
    line('M-10,4 l-8,-30 M8,2 l2,-34 M22,6 l8,-24', 4, '#fff6e4'); });
  if (k.nose > 0) {   // смугастий лоб і хутро на щоках
    ctx.save(); ctx.globalAlpha = Math.min(1, k.nose);
    for (const x of [-42, 0, 42]) line(`M${x},-222 q${x * .08 + 7},22 ${x * .04},48`, 12, FUR2);
    for (const sd of [-1, 1]) path(`M${sd * 108},-104 L${sd * 166},-88 L${sd * 126},-68 L${sd * 176},-44 L${sd * 124},-34 L${sd * 156},-6 L${sd * 100},-14Z`, FUR, 7);
    ctx.restore();
  }
  // очі: здивовані людські -> жовто-зелені котячі -> замружені від задоволення
  for (const sd of [-1, 1]) {
    const x = sd * 48, y = -96;
    if (k.happy > .5) { ell(x, y, 34, 28, SKIN, 0); line(`M${x - 28},${y + 8} Q${x},${y - 32} ${x + 28},${y + 8}`, 11); line(`M${x + sd * 28},${y + 8} l${sd * 12},-6`, 6); continue; }
    if (k.eyes > 0) { const rx = lerp(20, 34, k.eyes), ry = lerp(15, 30, k.eyes); ell(x, y, rx, ry, '#c9e04a', 7); ell(x, y, lerp(9, 6, k.eyes), lerp(9, 25, k.eyes), INK, 0); ell(x + 10, y - 10, 7, 7, '#fff', 0); ell(x - 8, y + 10, 3.5, 3.5, '#fff', 0); }
    else if (k.surprise > 0) { ell(x, y, 20 + 9 * k.surprise, 15 + 15 * k.surprise, '#fff6e4', 6); ell(x, y - 3 * k.surprise, 7, 7, INK, 0); ell(x + 3, y - 6, 2.5, 2.5, '#fff', 0); }
  }
  if (k.surprise > 0 && k.nose <= 0) ell(0, 36, 22 * k.surprise, 30 * k.surprise, '#57161a', 7);
  if (k.nose > 0) {
    for (const sd of [-1, 1]) at(sd * 30, -2, k.nose, 0, () => { ell(0, 0, 36, 27, '#f6f2ea', 6); for (let i = 0; i < 4; i++) ell(sd * (-8 + (i % 2) * 18) , -7 + Math.floor(i / 2) * 14, 3.5, 3.5, FUR2, 0); });
    line('M0,-18 V4 M0,4 Q-12,26 -34,12 M0,4 Q12,26 34,12', 6);
    at(0, -34, k.nose, 0, () => { path('M-27,-12 Q0,-25 27,-12 Q18,12 0,21 Q-18,12 -27,-12Z', PNOSE, 7); ell(-9, -9, 7, 4, '#ffd0d8', 0); });
  }
  if (k.wh > 0) for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) {
    const w = Math.sin(t * 9 + i + sd) * 8 * (.4 + k.purr), d = `M${sd * 46},${-8 + i * 13} Q${sd * (46 + 80 * k.wh)},${-30 + i * 22} ${sd * (46 + 180 * k.wh)},${-38 + i * 42 + w}`;
    line(d, 11); line(d, 5, '#fff');
  }
}
function catPaw(x, y, s, rot) { at(x, y, s, rot, () => { ell(0, 0, 52, 46, FUR, 9); for (const [a, b] of [[-28, -22], [0, -32], [28, -22]]) ell(a, b, 11, 12, PNOSE, 4); ell(0, 10, 23, 19, PNOSE, 4); }); }
// пухнастий хвіст за спиною
function catTail(x, y, s, t, k) {
  if (k <= 0) return;
  const w = Math.sin(t * 5.2) * 40, d = `M${x - 120 * s},${y + 250 * s} C${x - 330 * s},${y + 230 * s} ${x - (300 + w) * s},${y - 20 * s} ${x - (220 - w) * s},${y + (80 - 220 * k) * s}`;
  line(d, 74 * s * Math.min(1, k)); line(d, 56 * s * Math.min(1, k), FUR); line(d, 56 * s * Math.min(1, k), FUR2, [16, 46]);
}
// Маркс із нахилом голови (треться об долоню); лапи малюються окремо
function catMarx(x, y, s, t, mo, k, lean) {
  catTail(x, y, s, t, k.ears);
  at(x, y + 60 * s, 1, lean, () => {
    marx(0, -60 * s, s, t, mo);
    at(0, -60 * s, s, Math.sin(t * 5) * .03, () => catFace(k, t));
  });
}
function catPaws(x, y, s, t, k) {
  for (const sd of [-1, 1]) {
    const knead = Math.max(0, Math.sin(t * 9 + (sd > 0 ? Math.PI : 0))) * 34 * k.purr, px = x + sd * 150 * s, py = y + (205 - 40 * k.surprise - knead) * s;
    line(`M${x + sd * 165 * s},${y + 190 * s} Q${x + sd * 225 * s},${y + 290 * s} ${px},${py}`, 96 * s); line(`M${x + sd * 165 * s},${y + 190 * s} Q${x + sd * 225 * s},${y + 290 * s} ${px},${py}`, 76 * s, '#241c2c');
    catPaw(px, py, s * 1.05, sd * -.2);
  }
}
// муркотіння: хвильки, сердечка й іскри довкола голови
function purrFx(x, y, s, t, k) {
  if (k.surprise > 0) for (let i = 0; i < 5; i++) { const a = -2.6 + i * .5; line(`M${x + Math.cos(a) * 250 * s},${y - 110 * s + Math.sin(a) * 230 * s} l${Math.cos(a) * 60 * s * k.surprise},${Math.sin(a) * 60 * s * k.surprise}`, 10, CREAM); }
  if (k.purr <= 0) return;
  ctx.save(); ctx.globalAlpha = k.purr;
  for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { const q = (t * 2.4 + i / 3) % 1; ctx.globalAlpha = k.purr * (1 - q); const bx = x + sd * (215 + q * 90) * s, by = y - (60 - i * 8) * s; line(`M${bx},${by - 55} q${sd * 22},18 0,36 t0,36`, 8, CREAM); }
  ctx.restore();
  hearts(x - 185 * s, y - 210 * s, t, s * 1.1); hearts(x + 40 * s, y - 330 * s, t + .4, s * .8);
}
