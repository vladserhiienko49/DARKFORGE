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
    path('M-205,-120 C-235,30 -210,150 -120,220 C-60,265 60,265 120,220 C210,150 235,30 205,-120Z', SKIN, 9);
    for (let i = 0; i < 46; i++) ell(-130 + rand(i) * 260, 150 + rand(i + 50) * 75, 3, 3, '#8a6a55', 0);
    for (const s of [-1, 1]) for (let i = 0; i < 5; i++) ell(s * (112 + rand(i + s) * 58), 62 + rand(i * 3 + s) * 36, 5, 5, '#b5653c', 0);
    path('M-212,-110 L-250,-20 L-205,-40 L-228,45 L-178,-20 L-170,-110Z', '#c8672c', 6);
    path('M212,-110 L250,-20 L205,-40 L228,45 L178,-20 L170,-110Z', '#c8672c', 6);
    eyes([-88, 88], -12, 56, 48, o);
    const b = o.brow || 0, w = o.worry || 0;
    at(-90, -82 - b, 1, -w * .4, () => path('M-62,8 Q0,-28 62,0 Q0,-6 -62,26Z', '#c8672c', 5));
    at(90, -82 - b, 1, w * .4, () => path('M62,8 Q0,-28 -62,0 Q0,-6 62,26Z', '#c8672c', 5));
    mouth(0, 118, 80, o);
    path('M-28,-5 C-30,40 -68,60 -52,95 C-35,122 35,122 52,95 C68,60 30,40 28,-5', SKIN, 7);
    ell(-12, 62, 12, 20, '#f6cdaa', 0);
    if (!o.noHat) at(0, -120 - (o.hat || 0), 1, (o.hatRot || 0) - .05, () => {
      path('M-228,0 C-250,-150 -110,-215 20,-210 C170,-205 262,-130 236,-10 Q0,-55 -228,0Z', TEAL, 9);
      path('M-228,0 Q0,-55 236,-10 Q330,10 345,55 Q220,25 60,8 Q-90,-5 -228,0Z', '#24635f', 9);
      at(-20, -105, 1, t * .8, () => {
        for (let i = 0; i < 8; i++) at(0, 0, 1, i * Math.PI / 4, () => rect(-10, -52, 20, 24, YEL, 5));
        ell(0, 0, 36, 36, YEL, 6); ell(0, 0, 13, 13, INK, 0);
      });
    });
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
