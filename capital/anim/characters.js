// Єдині ріги персонажів: усі сцени й частини малюють їх тільки звідси.
// (0,0) = центр голови. o: {x,y,s,rot, body, tilt, squash, look:[x,y], lid, brow, mouth, open, hat, t}

function eyes(xs, y, rx, ry, o) {
  const lid = clamp(o.lid || 0), [lx, ly] = o.look || [0, 0];
  for (const x of xs) {
    if (lid > .85) { line(`M${x - rx},${y} q${rx},${ry * .7} ${rx * 2},0`, 7); continue; }
    ctx.save();
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry * (1 - lid * .8), 0, 0, 7); ctx.fillStyle = '#fff6e4'; ctx.fill(); ctx.clip();
    ell(x + lx * rx * .5, y + ly * ry * .5, o.pupil || 15, o.pupil || 15, INK, 0);
    ell(x + lx * rx * .5 + 5, y + ly * ry * .5 - 5, 4, 4, CREAM, 0);
    ctx.restore();
    ell(x, y, rx, ry * (1 - lid * .8), null, 6);
  }
}
function mouth(cx, cy, w, o) {
  const open = o.open || 0, kind = o.mouth || 'grin';
  if (kind === 'o') { ell(cx, cy + 14, 30 + open * 26, 24 + open * 48, '#57161a', 7); return; }
  if (kind === 'chew') { const c = open * 20; path(`M${cx - w * .6},${cy + 8} Q${cx},${cy + 30 - c} ${cx + w * .6},${cy + 2}`, null, 8); ell(cx + w * .55, cy + 4 + c * .5, 26, 20, SKIN, 5); return; }
  if (kind === 'sad') { line(`M${cx - w * .6},${cy + 34} Q${cx},${cy - 8 - open * 14} ${cx + w * .6},${cy + 34}`, 9); return; }
  const h = 30 + open * 95;
  path(`M${cx - w},${cy} Q${cx},${cy + 38} ${cx + w},${cy - 14} Q${cx + w * .75},${cy + h} ${cx},${cy + h + 4} Q${cx - w * .8},${cy + h} ${cx - w},${cy}Z`, '#57161a');
  path(`M${cx - w * .86},${cy + 9} Q${cx},${cy + 42} ${cx + w * .88},${cy - 2} L${cx + w * .78},${cy + 22} Q${cx},${cy + 62} ${cx - w * .76},${cy + 30}Z`, CREAM, 4);
  if (open > .35) ell(cx + 10, cy + h - 16, w * .36, 17, '#c4474a', 0);
  if (o.gold) path(`M${cx + 40},${cy + 38} l26,-7 -3,19 -23,5Z`, YEL, 3);
}
function cap(t, open = 0) {
  if (open > .04) { ell(4, -12, 226, 20 + 44 * open, '#173f3c', 9); ell(4, -12, 178, 12 + 30 * open, '#0f2c2a', 0); }
  path(`M-228,0 C-252,-156 -112,-222 14,-222 C166,-222 268,-138 236,-10 Q0,${-55 - 12 * open} -228,0Z`, TEAL, 9);
  line('M10,-220 Q-8,-130 -4,-44 M-130,-186 Q-168,-116 -166,-24 M136,-188 Q178,-118 172,-30', 4, '#1d5b55');
  ell(12, -222, 22, 12, '#24635f', 6);
  path('M-228,0 Q0,-55 236,-10 Q338,8 348,52 Q340,72 300,62 Q180,26 60,10 Q-90,-4 -228,0Z', '#24635f', 9);
  at(-20, -105, 1, t * .8, () => { for (let i = 0; i < 8; i++) at(0, 0, 1, i * Math.PI / 4, () => rect(-10, -52, 20, 24, YEL, 5)); ell(0, 0, 36, 36, YEL, 6); ell(0, 0, 13, 13, INK, 0); });
}
// Робітник (Сєма): бірюзова кепка з шестернею, руді вихори, ластовиння, червона хустка, латка.
function worker(o) {
  const t = o.t || 0, sq = o.squash || 0;
  at(o.x, o.y, o.s || 1, o.rot, () => {
    const bb = o.legs === undefined ? 900 : 690;
    if (o.legs !== undefined) for (const side of [-1, 1]) {
      const ph = o.legs + side * 1.6, fx = side * 150 + Math.sin(ph) * 130, fy = bb + 280 - Math.max(0, Math.cos(ph)) * 110;
      hose(side * 100, bb - 30, fx + side * 90, bb + 110, fx, fy, 104, BLUE); ell(fx + side * 28, fy + 14, 92, 52, '#5a2f22', 9, side * .12); line(`M${fx - 40},${fy + 34} h${80 + side * 40}`, 7);
    }
    if (o.body !== false) {
      path(`M-330,${bb} L-330,520 C-320,350 -210,280 -90,265 L90,265 C210,280 320,350 330,520 L330,${bb}Z`, '#d9c9a6', 9);
      path(`M-190,${bb} L-190,430 L190,430 L190,${bb}Z`, BLUE, 9);
      line('M-190,440 L-150,285 M190,440 L150,285', 40, BLUE); line('M-190,440 L-150,285 M190,440 L150,285', 6);
      for (const x of [-160, 160]) ell(x, 460, 20, 20, YEL, 6);
      rect(-80, 540, 160, 120, '#4f72a5', 6, 12);
      at(95, bb - 180, 1, .12, () => { rect(-55, -45, 110, 90, YEL, 5); line('M-55,-45 l110,90 M55,-45 l-110,90', 3, INK, [8, 10]); });
    }
    ctx.save();
    ctx.translate(0, 250); ctx.rotate(o.tilt || 0); ctx.scale(1 + sq * .6, 1 - sq); ctx.translate(0, -250);
    rect(-70, 150, 140, 130, SHADE, 8);
    ell(-222, 20, 52, 68, SKIN); ell(222, 20, 52, 68, SKIN);
    line('M-232,0 q28,18 8,50 M232,0 q-28,18 -8,50', 5);
    path('M-205,-120 C-235,30 -210,150 -120,220 C-60,265 60,265 120,220 C210,150 235,30 205,-120 C198,-214 118,-264 0,-264 C-118,-264 -198,-214 -205,-120Z', SKIN, 9);
    ctx.save(); ctx.clip(new Path2D('M-205,-120 C-235,30 -210,150 -120,220 C-60,265 60,265 120,220 C210,150 235,30 205,-120 C198,-214 118,-264 0,-264 C-118,-264 -198,-214 -205,-120Z'));
    soft(230, 30, 150, 280, DARK, .6); soft(-236, 60, 90, 220, DARK, .34); soft(-60, -130, 100, 56, LIGHT, .55);
    for (const s of [-1, 1]) { soft(s * 88, -12, 84, 56, DARK, .2); soft(s * 128, 76, 70, 54, LIGHT, s < 0 ? .75 : .45); soft(s * 126, 92, 52, 34, '214,82,62', .26); soft(s * 150, 150, 46, 66, DARK, .34, s * .6); }
    soft(0, 196, 66, 30, LIGHT, .45); soft(0, 254, 130, 34, DARK, .42); ctx.restore();
    // чуб: голова повна й без кепки
    path('M-210,-108 C-236,-232 -110,-296 12,-284 C40,-318 80,-300 70,-280 C160,-280 232,-214 208,-108 C192,-150 160,-176 122,-154 C104,-190 46,-196 18,-164 C-8,-204 -74,-196 -94,-158 C-124,-184 -184,-164 -210,-108Z', '#c8672c', 8);
    for (const d of ['M-150,-190 q30,-42 80,-52', 'M-30,-214 q36,-34 92,-30', 'M70,-198 q44,-18 82,14']) line(d, 5, '#8f4318');
    for (let i = 0; i < 46; i++) ell(-130 + rand(i) * 260, 150 + rand(i + 50) * 75, 3, 3, '#8a6a55', 0);
    for (const s of [-1, 1]) for (let i = 0; i < 5; i++) ell(s * (112 + rand(i + s) * 58), 62 + rand(i * 3 + s) * 36, 5, 5, '#b5653c', 0);
    path('M-212,-110 L-250,-20 L-205,-40 L-228,45 L-178,-20 L-170,-110Z', '#c8672c', 6);
    path('M212,-110 L250,-20 L205,-40 L228,45 L178,-20 L170,-110Z', '#c8672c', 6);
    eyes([-88, 88], -12, 56, 48, o);
    const b = o.brow || 0, w = o.worry || 0;
    at(-90, -82 - b, 1, -w * .4, () => path('M-62,8 Q0,-28 62,0 Q0,-6 -62,26Z', '#c8672c', 5));
    at(90, -82 - b, 1, w * .4, () => path('M62,8 Q0,-28 -62,0 Q0,-6 62,26Z', '#c8672c', 5));
    mouth(0, 118, 80, o);
    soft(30, 118, 66, 28, DARK, .5, .25);
    path('M-28,-5 C-30,40 -68,60 -52,95 C-35,122 35,122 52,95 C68,60 30,40 28,-5', lg(-60, 40, 60, 110, SKINL, SKIN, SKIN3), 7);
    soft(-10, 72, 30, 34, LIGHT, .85); soft(-4, 26, 10, 40, LIGHT, .7);
    if (!o.noHat) {   // кепка: злітає, крутиться за інерцією (видно внутрішній бік) і сідає назад
      const h = o.hat || 0, k = clamp(h / 150);
      at(Math.sin(t * 5.3) * h * .45, -120 - h, 1, (o.hatRot || 0) - .05 + k * Math.sin(t * 8.5) * .75 + k * .25, () => cap(t, k));
    }
    ctx.restore();
    if (o.body !== false) {
      path('M-135,250 Q0,300 135,250 L20,385 Q0,400 -20,385Z', RED, 8);
      at(0, 290, 1, Math.sin(t * 5) * .08, () => { path('M-8,0 L-70,90 L-12,74Z', RED, 7); ell(0, 0, 30, 26, DRED, 7); });
    }
    // руки: [ліва, права] = {h:[x,y] зап'ястя, pose, bend, flip, rot}; лікті назовні, обличчя не перекривають
    if (o.body !== false && o.arms !== false) for (const [i, side] of [-1, 1].entries()) {
      const a = (o.arms && o.arms[i]) || { h: [side * 385, 700], pose: 'fist' };
      arm(side * 232, 390, a.h[0], a.h[1], { bend: a.bend ?? -side, pose: a.pose, flip: a.flip ?? -side, rot: a.rot, t, w: 92, len: a.len || 215 });
    }
  });
}
