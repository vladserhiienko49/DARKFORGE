// Пан Капітал v4. (0,0) = центр середнього обличчя. Усі сцени й частини малюють його тільки звідси.
const SKINFILL = () => rg(-50, -70, 20, 400, SKINL, SKIN, SKIN2);

// бічне обличчя (3/4, дивиться ліворуч); для правого дзеркалимо
function sideFace(o, v) {
  const t = o.t || 0, open = o.sing || 0, lid = o.lid ?? .35;
  const face = 'M40,-205 C-35,-212 -92,-188 -110,-140 C-122,-108 -128,-90 -116,-72 C-104,-56 -108,-44 -120,-20 C-142,30 -128,80 -122,118 C-132,150 -124,170 -108,182 C-96,232 -50,262 -6,248 C50,226 100,170 126,100 L130,-170Z';
  path(face, rg(-60, -60, 20, 330, SKINL, SKIN, SKIN3), 9);
  ctx.save(); ctx.clip(new Path2D(face));
  soft(150, 30, 190, 320, '80,26,14', .72);                                  // голова йде за середнє обличчя
  soft(-62, -152, 62, 40, LIGHT, .65); soft(-72, -52, 52, 34, DARK, .34);    // лоб і очна западина
  soft(-58, 26, 52, 40, LIGHT, .8, -.3); soft(-52, 40, 34, 24, '214,82,62', .26);   // вилиця
  soft(-30, 100, 40, 62, DARK, .42, .5); soft(-92, 188, 30, 24, LIGHT, .22);  // щока й підборіддя
  soft(20, 214, 110, 30, DARK, .46, -.62);                                   // низ щелепи
  ctx.restore();
  line('M-96,222 C-56,238 -8,224 36,188 C64,162 84,128 92,94', 5, 'rgba(100,40,24,.6)');   // лінія щелепи
  hatch(face, 1.05, 10, 'rgba(120,60,40,.26)', 2.5, 420, 150, 80);
  line('M-86,-168 q42,-14 86,-4 M-78,-148 q34,-8 66,0', 3, SKIN3);
  // брова, око, дальнє око
  const br = (o.brow || 0) + (v ? -6 : 10);
  at(-58, -96 - br, 1, v ? .12 : -.14, () => { path('M-58,8 C-30,-24 24,-22 60,2 L52,18 C20,-2 -26,0 -58,8Z', HAIRD, 4); for (let i = 0; i < 9; i++) line(`M${-44 + i * 11},${2 - Math.sin(i / 8 * 3.14) * 16} l-9,-13`, 3, HAIRL); });
  for (const [ex, ew] of [[-52, 40], [-113, 17]]) {
    const e = `M${ex - ew},-48 Q${ex},-78 ${ex + ew},-50 Q${ex},-24 ${ex - ew},-48Z`;
    path(e, '#fff6e4', 5); ctx.save(); ctx.clip(new Path2D(e));
    const lx = ex - ew * .28 + (o.glance ?? Math.sin(t * 1.3 + v * 2) * ew * .3);
    ell(lx, -50, ew * .36, 15, v ? '#3f6b52' : '#5a3a22', 0); ell(lx, -50, 7, 7, INK, 0); ell(lx + 5, -56, 3.5, 3.5, CREAM, 0);
    path(`M${ex - ew - 8},-90 L${ex + ew + 8},-90 L${ex + ew + 8},${-78 + lid * 36} Q${ex},${-90 + lid * 44} ${ex - ew - 8},${-76 + lid * 36}Z`, SKIN, 5); ctx.restore();
    line(`M${ex - ew},-48 Q${ex},-78 ${ex + ew},-50`, 7);
  }
  line('M-88,-14 q34,16 70,-2 M-78,-2 q26,10 50,0', 4, SKIN3);
  // волосся й скроня
  const top = 'M-100,-160 C-104,-214 -40,-250 36,-248 C100,-248 146,-206 152,-130 L128,-74 C116,-132 96,-158 62,-166 C44,-140 16,-182 -16,-158 C-40,-178 -72,-160 -100,-160Z';
  path(top, lg(0, -250, 0, -90, '#4a332c', HAIRD), 8); line('M-70,-196 q40,-30 96,-26 M-30,-176 q50,-24 104,0', 3, HAIRL);
  // ніс, що виступає за контур
  path('M-86,-52 C-96,-6 -142,26 -166,48 C-182,66 -160,88 -136,80 C-126,96 -102,96 -94,80 C-78,86 -70,70 -76,56', lg(-170, 40, -70, 70, SKIN, SKINL, SKIN2), 8);
  soft(-146, 60, 24, 20, LIGHT, .95); soft(-110, 82, 34, 18, DARK, .55); ell(-112, 74, 12, 6, '#7a3a28', 0); line('M-96,46 q-18,18 -4,38', 5, SKIN3);
  // рот
  const mo = open * 64;
  if (o.vis) lips(-84, 134 + open * 10, o.vis, .62);
  else if (open > .12) {
    path(`M-126,124 Q-84,104 -32,122 Q-46,${150 + mo} -84,${156 + mo} Q-118,${150 + mo} -126,124Z`, '#57161a', 7);
    path('M-116,123 Q-82,114 -42,123 L-48,138 Q-82,130 -112,138Z', '#fff6e0', 3); if (mo > 22) ell(-78, 142 + mo * .88, 24, 10, '#c4474a', 0);
    line(`M-130,123 Q-104,100 -84,114 Q-66,100 -28,122`, 11, '#a84f4c'); line(`M-112,${146 + mo * .9} Q-84,${170 + mo * 1.1} -52,${144 + mo * .9}`, 14, '#c0685f');
  } else {
    line(v ? 'M-128,128 Q-90,142 -40,114' : 'M-126,134 Q-92,116 -36,132', 11, '#a84f4c'); line('M-114,150 Q-86,164 -56,148', 9, '#c0685f'); line(v ? 'M-36,104 q14,10 8,30' : 'M-30,122 q14,8 12,24', 5);
  }
  // щетина
  ctx.save(); ctx.clip(new Path2D(face)); for (let i = 0; i < 90; i++) { const x = -120 + rand(i + v * 7) * 170, y = 165 + rand(i + 90) * 90; line(`M${x},${y} l${-3 + rand(i) * 2},7`, 2.5, 'rgba(50,34,30,.6)'); } ctx.restore();
  if (v === 0) { // ліве: жадібне, круглі темні окуляри на гвинтиках і вусики
    ell(-54, -52, 54, 40, 'rgba(47,138,128,.42)', 0); ell(-54, -52, 54, 40, null, 11); ctx.strokeStyle = BRASS; ctx.lineWidth = 5; ctx.stroke();
    ell(-126, -52, 20, 36, 'rgba(47,138,128,.42)', 6); line('M-108,-60 q8,-10 16,0 M0,-58 L96,-30', 7, BRASS); line('M-84,-76 l28,-8', 5, '#fff'); rivets([[-108, -52], [0, -54]], 6);
    line('M-124,112 q22,-20 44,-4 q26,-14 56,6 q16,12 26,-6', 9, HAIRD);
  } else { // праве: співак, пірсинг брови, татуювання-монета, піт
    ell(-106, -118, 8, 8, null, 4); ell(-20, -122, 8, 8, null, 4);
    at(86, 42, 1, .1, () => { ell(0, 0, 28, 28, 'rgba(47,138,128,.25)', 0); ell(0, 0, 28, 28, null, 3); if (v) ctx.scale(-1, 1); text('$', 0, 2, 34, '#2c5c55'); });
    const k = (t * .8) % 1; path(`M16,${-170 + k * 90} q18,30 0,40 q-18,-10 0,-40Z`, '#9fdcea', 4);
  }
}

function lips(cx, cy, vis, sc = 1) {
  const o = clamp(vis.o), r = clamp(vis.r || 0), W = 72 * (vis.w || 1) * (1 - r * .42) * sc;
  if (vis.m || o < .04) {   // зімкнені губи (М, Б, П та паузи)
    const w = W * (vis.m ? .92 : 1), bul = vis.m ? 5 : 0;
    path(`M${cx - w},${cy} Q${cx - w * .45},${cy - 15 * sc - bul} ${cx},${cy - 6 * sc} Q${cx + w * .45},${cy - 15 * sc - bul} ${cx + w},${cy} Q${cx},${cy + 22 * sc + bul * 2} ${cx - w},${cy}Z`, '#b55a52', 6);
    line(`M${cx - w},${cy} Q${cx},${cy + 7} ${cx + w},${cy}`, 6); return;
  }
  const H = o * 78 * sc, ht = lerp(9 + H * .2, 14 + H * .5, r), hb = lerp(12 + H * .9, 14 + H * .66, r), kk = lerp(.16, .6, r), yc = cy + r * 4;
  const d = `M${cx - W},${yc} C${cx - W},${yc - ht * kk} ${cx - W * .55},${yc - ht} ${cx},${yc - ht * lerp(.72, 1, r)} C${cx + W * .55},${yc - ht} ${cx + W},${yc - ht * kk} ${cx + W},${yc} C${cx + W},${yc + hb * kk} ${cx + W * .55},${yc + hb} ${cx},${yc + hb} C${cx - W * .55},${yc + hb} ${cx - W},${yc + hb * kk} ${cx - W},${yc}Z`;
  path(d, '#4a1014', 0);
  ctx.save(); ctx.clip(new Path2D(d));
  if (hb > 30) { ell(cx, yc + hb, W * .72, hb * .42, '#c4474a', 0); line(`M${cx},${yc + hb * .72} v${hb * .3}`, 4, '#8e2a30'); }
  if (vis.l) ell(cx, yc - ht * .25, W * .34, 14 * sc, '#c4474a', 4);
  const teeth = r > .55 ? 0 : (vis.teeth ?? 1);
  if (teeth) { rect(cx - W, yc - ht - 6, W * 2, 6 + Math.min(24 * sc, ht + 9), '#fff6e0', 4); for (const x of [-.45, -.15, .17, .5]) line(`M${cx + x * W},${yc - ht - 6} v${Math.min(30, ht + 14)}`, 2.5, '#b9a588'); if (sc > .7) rect(cx + W * .2, yc - ht * .7 - 4, W * .27, Math.min(22, ht + 6), GOLD, 3); }
  if (teeth > 1 || vis.f) rect(cx - W, yc + hb - 16 * sc, W * 2, 30, '#fff6e0', 4);
  ctx.restore();
  ctx.lineJoin = 'round'; const p = new Path2D(d); ctx.strokeStyle = INK; ctx.lineWidth = (20 + 5 * r) * sc; ctx.stroke(p); ctx.strokeStyle = '#b55a52'; ctx.lineWidth = (11 + 5 * r) * sc; ctx.stroke(p);
}

function centerFace(o) {
  const t = o.t || 0, sing = o.sing || 0, lid = o.lid ?? .26, br = o.brow || 0, mood = o.mood || 'smug';
  const jaw = o.vis ? clamp(o.vis.o) * 24 : 0, yaw = o.yaw || 0, pitch = o.pitch || 0, wink = o.wink || 0, ws = o.winkSide || -1;
  const face = `M-182,-72 C-188,-208 -92,-236 0,-236 C92,-236 188,-208 182,-72 C190,-22 196,34 180,86 C172,124 150,146 128,${178 + jaw * .4} C104,${218 + jaw * .8} 68,${262 + jaw} 24,${264 + jaw} Q0,${256 + jaw} -24,${264 + jaw} C-68,${262 + jaw} -104,${218 + jaw * .8} -128,${178 + jaw * .4} C-150,146 -172,124 -180,86 C-196,34 -190,-22 -182,-72Z`;
  ctx.save(); ctx.shadowColor = 'rgba(40,10,5,.75)'; ctx.shadowBlur = 58; path(face, SKINFILL(), 0); ctx.restore();
  ctx.save(); ctx.clip(new Path2D(face));
  // бічні грані голови йдуть у тінь (світло зліва згори)
  ctx.fillStyle = lg(-190, 0, 190, 0, 'rgba(120,48,28,.46)', 'rgba(120,48,28,.08)', 'rgba(120,48,28,0)', 'rgba(120,48,28,0)', 'rgba(120,48,28,.2)', 'rgba(105,36,20,.66)'); ctx.fillRect(-220, -260, 440, 580);
  soft(-34, -158, 116, 62, LIGHT, .62);                                   // лоб
  for (const s of [-1, 1]) {
    soft(s * 80, -52, 82, 50, DARK, .34);                                  // очні западини
    soft(s * 142, 108, 46, 86, DARK, .5, s * .5);                          // западина під вилицею
    soft(s * 114, 34, 66, 52, LIGHT, s < 0 ? .72 : .5, s * -.3);           // вилиця
    soft(s * 108, 58, 50, 34, '214,82,62', .24);                           // рум'янець
  }
  soft(yaw * 24, 118, 34, 56, DARK, .14);
  soft(-6, 232 + jaw, 50, 28, LIGHT, .55); soft(0, 268 + jaw, 120, 34, DARK, .5);   // підборіддя
  ctx.restore();
  path(face, null, 10);
  hatch('M126,-150 C180,-90 196,20 178,96 C170,130 150,146 128,180 C104,220 68,262 24,264 C84,216 140,150 150,80 C160,10 152,-80 126,-150Z', .9, 9, 'rgba(120,55,35,.4)', 3);
  hatch('M-180,-50 C-192,20 -184,90 -150,148 C-146,90 -158,20 -144,-70Z', -.9, 10, 'rgba(120,55,35,.25)', 2.5);
  line(`M-112,194 C-90,232 -60,256 -30,${256 + jaw}`, 5, 'rgba(255,238,214,.55)');   // рефлекс по краю щелепи
  ctx.save(); ctx.translate(yaw * 34, pitch * 20);   // поворот голови: риси зміщуються
  line('M-92,-168 q46,-16 92,-2 q44,-14 90,4 M-64,-146 q64,-14 128,0', 3.5, SKIN3); line('M-16,-106 q-8,-20 0,-34 M16,-106 q10,-18 2,-32', 4, SKIN3);
  // щетина штрихами
  ctx.save(); ctx.globalAlpha = .26; path('M-138,100 C-116,186 -66,248 0,256 C66,248 116,186 138,100 C118,128 96,108 70,104 C40,88 -40,88 -70,104 C-96,108 -118,128 -138,100Z', '#3a2826', 0); ctx.restore();
  for (let i = 0; i < 170; i++) { const x = -112 + rand(i) * 224, y = 188 + rand(i + 300) * 64 - (x / 112) ** 2 * 54; line(`M${x},${y} l${x / 40},6`, 2.4, '#3a2826'); }
  for (const s of [-1, 1]) {
    const x = s * 80, y = -32, e = `M${x - 56},${y} Q${x},${y - 52} ${x + 56},${y - 4} Q${x},${y + 36} ${x - 56},${y}Z`;
    line(`M${x - 66},${y - 22} Q${x},${y - 78} ${x + 66},${y - 28}`, 5, SKIN3);
    const wk = s === ws ? wink : 0, lidK = Math.min(1, lid + wk * 1.1);
    if (wk > .72) {   // заплющене з усмішкою
      soft(x, y - 4, 62, 34, DARK, .22);
      line(`M${x - 56},${y - 2} Q${x},${y + 30} ${x + 56},${y - 8}`, 11); for (let i = 0; i < 5; i++) line(`M${x + s * (6 + i * 11)},${y + 14 - i * 3.5} l${s * 7},${15 - i}`, 3.5);
      line(`M${x - 50},${y - 28} Q${x},${y - 8} ${x + 50},${y - 32}`, 4, SKIN3);
      for (const [dy, l] of [[-16, 30], [2, 36], [20, 26]]) line(`M${x + s * 66},${y + dy} l${s * l},${dy * .7}`, 4, SKIN3);
      soft(x + s * 14, y + 58, 58, 30, LIGHT, .8); line(`M${x - 44},${y + 56} q44,-26 88,-4`, 5, SKIN3);
    } else {
    path(e, '#fff6e4', 6); ctx.save(); ctx.clip(new Path2D(e)); soft(x - s * 10, y + 8, 62, 40, '255,255,255', .6); soft(x, y - 34, 68, 30, DARK, .45); soft(x + s * 52, y - 4, 26, 30, DARK, .35);
    const [lx0, ly0] = o.look || [Math.sin(t * .9) * .7, 0], lx = x + lx0 * 15, ly = y - 3 + ly0 * 9;
    if (mood === 'greed') { ell(x, y - 4, 28, 28, GOLD, 4); ell(x, y - 4, 20, 20, null, 2); text('$', x, y - 2, 40); }
    else { ell(lx, ly, 23, 23, '#3a2312', 0); ell(lx, ly, 19, 19, '#8a5a2c', 0); for (let i = 0; i < 10; i++) line(`M${lx},${ly} l${Math.cos(i * .63) * 18},${Math.sin(i * .63) * 18}`, 2, '#5a3718'); ell(lx, ly, 10, 10, INK, 0); ell(lx + 8, ly - 8, 6, 6, '#fff', 0); ell(lx - 7, ly + 7, 3, 3, '#fff', 0); }
    path(`M${x - 62},${y - 62} L${x + 62},${y - 62} L${x + 62},${y - 40 + lidK * 54} Q${x},${y - 64 + lidK * 64} ${x - 62},${y - 36 + lidK * 54}Z`, lg(0, y - 50, 0, y, SKIN, SKIN2), 6); ctx.restore();
    line(`M${x - 56},${y} Q${x},${y - 52} ${x + 56},${y - 4}`, 9); line(`M${x - 48},${y + 8} Q${x},${y + 42} ${x + 48},${y + 2}`, 5, 'rgba(255,236,214,.75)');
    for (let i = 0; i < 4; i++) line(`M${x + s * (30 + i * 8)},${y - 24 + i * 6} l${s * 12},${-9 + i * 2}`, 3.5);
    line(`M${x - 46},${y + 36} q46,20 92,-4`, 4, SKIN3); line(`M${x - 34},${y + 50} q34,12 66,0`, 3, SKIN2);
    }
  }
  const angry = mood === 'angry' ? 1 : 0;
  for (const s of [-1, 1]) {
    const up = (wink > .3 ? s !== ws : s > 0) && mood === 'smug' ? 24 + wink * 12 : 0;
    at(s * 85, -108 - br * (s > 0 ? 1.4 : 1) - up + (s === ws ? wink * 22 : 0), 1, angry * -s * .4 - (up ? .1 : 0), () => {
      ctx.scale(-s, 1); path('M-72,16 C-46,-24 22,-28 68,2 L64,24 C24,6 -28,8 -72,16Z', HAIRD, 5);
      for (let i = 0; i < 13; i++) line(`M${-58 + i * 9.5},${8 - Math.sin(i / 12 * 3.14) * 24} l13,-14`, 3, i % 3 ? HAIRD : HAIRL);
    });
  }
  // ніс: тінь під ним і збоку, світло по спинці, кулястий кінчик
  soft(30, 106, 74, 30, DARK, .62, .25); soft(32, 24, 24, 80, DARK, .5, -.16);
  path('M-20,-50 C-18,8 -30,44 -50,66 C-70,90 -44,110 -22,100 C-12,118 12,118 22,100 C44,110 70,90 50,66 C30,44 18,8 20,-50', lg(-50, 40, 60, 90, SKINL, SKIN, SKIN3), 0);
  soft(-44, 84, 28, 24, LIGHT, .5); soft(46, 86, 28, 24, DARK, .45); soft(-4, 78, 34, 32, LIGHT, .75); soft(-7, 14, 12, 68, LIGHT, .9, .05);
  line('M22,-46 C20,8 30,44 50,66 C70,90 44,110 22,100 C12,118 -12,118 -22,100 C-44,110 -70,90 -50,66', 8); line('M-20,-40 C-20,0 -26,28 -34,46', 4, SKIN3);
  line('M-44,72 q-8,14 6,22 M44,72 q8,14 -6,22', 5, SKIN3); ell(-11, 62, 9, 13, '#ffe6cc', 0, .3); ell(-28, 97, 11, 6, '#7a3a28', 0); ell(28, 97, 11, 6, '#6a3022', 0);
  line('M-62,92 q-22,30 -30,56 M62,92 q22,28 30,46', 5, SKIN3); line('M-8,116 q-2,10 -4,16 M8,116 q2,10 4,16', 3, SKIN2);
  // рот
  const o2 = sing * 70;
  if (o.vis) lips(0, 152 + jaw * .25, o.vis);
  else if (angry || sing > .12) {
    path(`M-74,140 Q0,114 74,136 Q56,${170 + o2} 0,${176 + o2} Q-56,${170 + o2} -74,140Z`, '#4a1014', 8);
    path('M-62,140 Q0,126 62,137 L54,157 Q0,148 -52,158Z', '#fff6e0', 4); for (const x of [-32, -10, 14, 38]) line(`M${x},134 v20`, 2.5, '#b9a588'); rect(17, 134, 22, 20, GOLD, 3); line('M22,138 v8', 3, '#fff');
    if (o2 > 18) { path(`M-44,${156 + o2} Q0,${126 + o2} 44,${156 + o2} Q0,${178 + o2} -44,${156 + o2}Z`, '#c4474a', 0); line(`M0,${146 + o2} v20`, 4, '#8e2a30'); }
    path('M-78,141 Q-38,110 0,126 Q38,110 78,137 Q40,132 0,140 Q-40,132 -78,141Z', '#a84f4c', 5);
    path(`M-58,${162 + o2 * .85} Q0,${184 + o2 * 1.1} 58,${160 + o2 * .85} Q36,${198 + o2} 0,${200 + o2} Q-36,${198 + o2} -58,${162 + o2 * .85}Z`, '#c0685f', 5);
  } else {
    path('M-80,148 Q-30,170 20,154 Q58,142 88,114 Q70,174 18,186 Q-46,196 -80,148Z', '#4a1014', 7);
    path('M-66,154 Q-20,172 26,158 Q58,148 76,131 L66,154 Q32,172 -10,175 Q-46,175 -66,154Z', '#fff6e0', 3); for (const x of [-36, -14, 8, 52]) line(`M${x},162 v12`, 2.5, '#b9a588'); rect(28, 153, 22, 18, GOLD, 3);
    line('M-80,148 Q-30,130 -2,144 Q36,130 88,114', 12, '#a84f4c'); line('M-50,194 Q0,210 50,182', 10, '#c0685f'); line('M94,102 q16,14 8,34 M-92,138 q-6,14 4,26', 6);
  }
  soft(0, 212 + jaw, 48, 18, DARK, .42); line(`M-22,${226 + jaw * .6} q22,8 44,0`, 4, SKIN3); line(`M0,${238 + jaw} v16`, 4, SKIN3);
  if (wink > .5 && !o.vis) line(`M${ws * 84},134 q${ws * 20},-6 ${ws * 24},-26`, 6);
  // волосся: хвиля з пасмами
  const hair = 'M-182,-58 C-198,-214 -108,-250 0,-250 C108,-250 198,-214 182,-58 L162,-50 C166,-108 150,-142 120,-156 C84,-128 46,-186 6,-150 C-24,-184 -72,-132 -124,-156 C-152,-142 -166,-108 -162,-50Z';
  ctx.restore(); ctx.save(); ctx.translate(yaw * 14, 0);
  path(hair, lg(0, -250, 0, -100, '#4a332c', HAIRD), 8);
  ctx.save(); ctx.clip(new Path2D(hair)); for (let i = 0; i < 46; i++) { const x = -190 + i * 8.4; line(`M${x},-60 q${-x * .12},-110 ${-x * .5},-190`, 2.5, i % 4 ? '#5c4038' : '#9a7058'); } ctx.restore();
  ctx.restore(); ctx.save(); ctx.translate(yaw * 34, pitch * 20);
  // механічний монокль: зубчастий обід, гвинти, змінні лінзи, ланцюжок
  ctx.save(); ctx.globalAlpha = .16; ell(80, -32, 76, 74, '#bdf', 0); ctx.restore();
  ell(80, -32, 80, 77, null, 26); ctx.strokeStyle = BRASS; ctx.lineWidth = 16; ctx.stroke(); ell(80, -32, 80, 77, null, 3); ctx.strokeStyle = GOLDL; ctx.stroke();
  for (let i = 0; i < 8; i++) { const a = i * .785 + t * .25; ell(80 + Math.cos(a) * 80, -32 + Math.sin(a) * 77, 5, 5, GOLDL, 2.5); }
  line('M44,-70 q20,-18 44,-14 M112,12 q8,-6 12,-14', 8, '#fff');
  at(152, -76, 1, -.3 + Math.sin(t * 1.7) * .25, () => { line('M0,0 L46,-26', 10, BRASS); for (const [k, c] of [[0, 'rgba(200,54,44,.45)'], [1, 'rgba(70,180,210,.45)']]) { ell(52 + k * 24, -30 - k * 30, 24 - k * 4, 24 - k * 4, c, 6); } gear(0, 0, 14, 8, t * 2, BRASS, 3); });
  line(`M156,-14 C${204 + Math.sin(t * 4) * 18},70 188,180 150,330`, 7, GOLD, [3, 11]);
  ctx.restore();
}

function halo(t, k) {
  if (k > 0) at(0, -200, k, t * .12, () => { for (let i = 0; i < 24; i++) at(0, 0, 1, i * Math.PI / 12, () => { path(`M-13,-250 L13,-250 L0,${-340 - (i % 2) * 70}Z`, i % 2 ? GOLD : CREAM, 5); if (i % 2) coin(0, -440, 20, 0); }); });
}

function crown(t, build = 4) {
  const tier = i => back(clamp(build - i));
  // крила з купюр
  if (tier(1) > 0) for (const s of [-1, 1]) for (let i = 0; i < 7; i++) at(s * 150, -215, tier(1), s * (.5 + i * .19 + .05 * Math.sin(t * 3 + i * .7)), () => {
    path('M-30,0 L-40,-240 Q0,-270 40,-240 L30,0Z', i % 2 ? '#93b56f' : '#b3cc8a', 6); ell(0, -215, 20, 22, '#d8e8b4', 3); text('$', 0, -213, 28, '#2f4a2c'); line('M-18,-180 V-70 M18,-180 V-70 M0,-175 V-90', 3, '#4e6b42'); ell(0, -55, 12, 12, null, 3);
  });
  // верхівка: антени, ракети, вишки, атом, купол
  if (tier(3) > 0) at(0, -560, tier(3), 0, () => {
    line('M0,0 V-230', 9); for (const [y, w] of [[-90, 46], [-135, 34], [-178, 22]]) line(`M${-w},${y} H${w}`, 7); ell(0, -238, 14, 14, RED, 5);
    for (let i = 0; i < 3; i++) { const k = (t * 1.1 + i / 3) % 1; ctx.save(); ctx.globalAlpha = 1 - k; line(`M${-30 - k * 60},${-270 + k * 20} Q0,${-300 - k * 60} ${30 + k * 60},${-270 + k * 20}`, 6, GOLDL); ctx.restore(); }
    for (const s of [-1, 1]) {
      at(s * 215, 40, 1, s * .2, () => { // ракета
        const up = 18 * Math.max(0, Math.sin(t * Math.PI / BEAT / 4 + s)) ;
        path('M-18,26 Q0,60 18,26 Q6,40 0,30 Q-8,42 -18,26Z', '#ff8a2a', 5); at(0, -up, 1, 0, () => { path('M-30,20 L-52,48 L-24,40Z M30,20 L52,48 L24,40Z', RED, 5); path('M-28,30 L-28,-80 Q0,-160 28,-80 L28,30Z', CREAM, 7); path('M-27,-86 Q0,-160 27,-86Z', RED, 6); ell(0, -50, 14, 14, JADE, 5); line('M-28,0 H28 M-28,12 H28', 4); });
      });
      at(s * 118, 30, 1, s * .06, () => { // нафтова вишка
        line('M-34,0 L-6,-190 M34,0 L6,-190 M-28,-40 L22,-90 M28,-40 L-22,-90 M-20,-100 L14,-140 M20,-100 L-14,-140', 6); const fl = Math.sin(t * 19 + s) * 6; path(`M0,-192 C-40,-228 ${-8 + fl},-250 ${fl},-286 C14,-250 46,-226 0,-192Z`, '#48bddb', 5); path(`M0,-198 C-16,-214 0,-232 ${fl * .6},-248 C6,-228 20,-214 0,-198Z`, '#d9f6ff', 0);
      });
    }
    at(0, -40, 1, 0, () => { for (let i = 0; i < 3; i++) { ell(0, 0, 100, 34, null, 5, i * 1.047 + t * .4); const a = t * 3 + i * 2.1, r = i * 1.047 + t * .4; ell(Math.cos(a) * 100 * Math.cos(r) - Math.sin(a) * 34 * Math.sin(r), Math.cos(a) * 100 * Math.sin(r) + Math.sin(a) * 34 * Math.cos(r), 12, 12, [RED, JADE, GOLD][i], 4); } ell(0, 0, 26, 26, GOLD, 6); });
  });
  // місто: вежі та купол
  if (tier(2) > 0) at(0, -340, tier(2), 0, () => {
    for (const [x, w, h, c] of [[-196, 62, 190, '#5d3a50'], [-132, 58, 252, '#7a4a68'], [134, 62, 236, '#5d3a50'], [198, 56, 176, '#8d5a70']]) {
      rect(x - w / 2, -h, w, h, c, 7); path(`M${x - w / 2 + 8},${-h} L${x},${-h - 46} L${x + w / 2 - 8},${-h}Z`, GOLD, 5); line(`M${x},${-h - 46} v-30`, 5);
      ctx.fillStyle = GOLD; for (let y = -h + 16; y < -24; y += 34) for (const d of [-w * .28, w * .08]) if (rand(x + y + d + Math.floor(t * 2)) > .2) ctx.fillRect(x + d, y, 10, 18);
    }
    rect(-86, -150, 172, 130, CREAM, 8); for (const x of [-66, -40, -14, 14, 40, 66]) { line(`M${x},-138 v106`, 9, '#d9b98c'); line(`M${x},-138 v106`, 3); } path('M-104,-150 L0,-192 L104,-150Z', '#e3c795', 7); ell(0, -166, 11, 11, RED, 4);
    path('M-74,-190 C-74,-300 74,-300 74,-190Z', lg(-70, -280, 70, -190, GOLDL, GOLD, GOLD2), 8); for (const x of [-44, -16, 16, 44]) line(`M${x},-192 Q${x * .8},-258 0,-264`, 3); rect(-20, -288, 40, 26, CREAM, 6); line('M0,-288 v-34', 6); path(`M0,-322 q28,${-6 + Math.sin(t * 8) * 8} 56,6 q-28,6 -56,16Z`, RED, 5);
  });
  // завод: труби з димом, зубчасті дахи, трубопровід, поршні
  if (tier(1) > 0) at(0, -248, tier(1), 0, () => {
    for (const [x, h, i] of [[-238, 150, 0], [-168, 196, 1], [172, 184, 2], [240, 134, 3]]) { path(`M${x - 24},0 L${x - 17},${-h} L${x + 17},${-h} L${x + 24},0Z`, lg(x - 24, 0, x + 24, 0, RED, DRED), 6); rect(x - 25, -h - 16, 50, 20, CREAM, 5); line(`M${x - 20},${-h * .66} H${x + 20} M${x - 21},${-h * .4} H${x + 21}`, 5, CREAM); smoke(x, -h - 34, t + i * .37, .8); }
    path('M-150,0 V-70 L-100,-108 V-70 L-50,-108 V-70 L0,-108 V-70 L50,-108 V-70 L100,-108 V-70 L150,-108 V0Z', '#4d2f45', 7);
    for (let i = 0; i < 6; i++) rect(-136 + i * 48, -52, 22, 30, (i + beatNo(t)) % 3 ? GOLD : GOLDL, 4);
    line('M-262,-30 H-160 V-92 H-120 M262,-30 H168 V-96 H122', 17); line('M-262,-30 H-160 V-92 H-120 M262,-30 H168 V-96 H122', 9, BRASS);
    for (const s of [-1, 1]) { const p = 24 * Math.max(0, Math.sin(t * Math.PI * 2 / BEAT + (s > 0 ? Math.PI : 0))); rect(s * 205 - 9, -60 - p, 18, 44, STEEL, 4); rect(s * 205 - 20, -74 - p, 40, 18, STEELD, 4); }
  });
  // обруч: гравійована золота смуга з філігранню, віконцями, самоцвітами
  if (tier(0) > 0) at(0, -190, 1, 0, () => {
    ctx.scale(tier(0), 1);
    const band = 'M-222,0 Q0,-108 222,0 L212,-78 Q0,-190 -212,-78Z', low = 'M-206,6 Q0,-92 206,6 L200,-28 Q0,-130 -200,-28Z';
    path(band, lg(-220, -150, 220, 0, GOLDL, GOLD, GOLD2, GOLD, GOLDL), 10); hatch(band, .5, 9, 'rgba(120,70,10,.3)', 2);
    path(low, GOLD2, 6);
    for (let i = -5; i <= 5; i++) { const x = i * 36, y = -46 - 48 + i * i * 3.5; line(`M${x - 14},${y + 14} q-4,-26 14,-22 q16,6 0,18`, 4); }
    for (let i = -4; i <= 4; i++) if (i) { const x = i * 46, y = -46 - 8 + i * i * 4.4; ell(x, y, 17, 19, [RED, JADE, PINK, '#5b6fc0'][Math.abs(i) - 1], 5); ell(x - 5, y - 6, 5, 5, '#fff', 0); }
    for (let i = -11; i <= 11; i++) ell(i * 19, -2 - 46 + i * i * .78 + 34, 5, 5, CREAM, 2.5);
    for (const s of [-1, 1]) gear(s * 222, -36, 36, 12, s * t * 1.4);
    gear(0, -108, 56, 16, t * .8, GOLD, 6); ell(0, -108, 40, 40, RED, 6); ell(0, -108, 30, 30, GOLDL, 4); text('$', 0, -105, 46);
  });
}

// бічні деталі голови: латунні навушники з шестернями та сережки-монети (ховають шви між обличчями)
function earpieces(t) {
  for (const s of [-1, 1]) at(s * 178, 16, 1, 0, () => {
    path(`M0,-118 C${s * 34},-100 ${s * 30},-40 ${s * 8},-30 L${-s * 8},-30 C${-s * 26},-60 ${-s * 18},-104 0,-118Z`, HAIRD, 6);
    path('M-30,-30 Q0,-52 30,-30 L30,58 Q0,82 -30,58Z', lg(-30, 0, 30, 0, GOLD2, GOLDL, BRASS), 7); rivets([[-18, -22], [18, -22], [-18, 48], [18, 48]], 5);
    gear(0, 14, 22, 10, s * t * 2, STEEL, 4);
    at(0, 68, 1, Math.sin(t * 5 + s) * .25, () => { line('M0,0 V26', 6, GOLD); coin(0, 52, 26, 0, t * 3); line('M0,78 v14', 4, GOLD); ell(0, 100, 9, 11, RED, 4); });
  });
}

function head(o) {
  const t = o.t || 0, spread = 246 + (o.spread || 0), sp = o.spin || 0;
  halo(t, back(clamp(o.build ?? 4)));
  // спільна грива позаду трьох облич
  const mane = `M-232,-30 C-290,-190 -150,-262 0,-262 C150,-262 290,-190 232,-30 C262,40 222,70 250,${130 + Math.sin(t * 3) * 8} C190,128 176,70 160,40 L-160,40 C-176,70 -190,128 -250,${130 + Math.sin(t * 3 + 1) * 8} C-222,70 -262,40 -232,-30Z`;
  path(mane, HAIRD, 9); hatch(mane, 1.4, 12, '#5c4038', 3);
  const neck = 'M-122,150 C-116,230 -122,290 -152,340 L152,340 C122,290 116,230 122,150Z', yaw = o.yaw || 0;
  path(neck, lg(-150, 0, 150, 0, SKIN3, SKIN2, SKIN, SKIN2, '#8a4a34'), 9);
  ctx.save(); ctx.clip(new Path2D(neck)); soft(yaw * 40, 236, 190, 88, '70,22,12', .78); soft(-30, 312, 30, 46, LIGHT, .18); ctx.restore();
  line(`M${-84 + yaw * 20},236 Q-52,300 -16,338 M${84 + yaw * 20},236 Q52,300 16,338`, 5, 'rgba(110,46,28,.55)');
  for (const [s, v] of [[-1, 0], [1, 1]]) at(s * spread, 6 + (o.nod || 0) * .5, 1 - .5 * Math.abs(Math.sin(sp)) , s * (.04 + (o.fan || 0)), () => {
    if (s > 0) ctx.scale(-1, 1);
    sideFace({ t, vis: o.vis, sing: (v ? o.singR : o.singL) ?? o.sing, brow: o.brow, lid: v ? (o.sing > .4 ? .9 : .3) : .28, glance: o.glance }, v);
  });
  at((o.yaw || 0) * 30, (o.nod || 0) + (o.pitch || 0) * 16, 1, (o.tilt || 0), () => {
    ctx.save(); ctx.scale(Math.cos(sp), 1); centerFace(o); ctx.restore();
    earpieces(t); crown(t, o.build ?? 4);
    horns(o.horns || 0, t); shades(o.shades || 0, t);
  });
}

function suitArm(x0, y0, cx, cy, x1, y1, w = 100) {
  hose(x0, y0, cx, cy, x1, y1, w, NAVY);
  ctx.save(); ctx.lineCap = 'butt'; ctx.setLineDash([3, 0]); ctx.strokeStyle = 'rgba(243,228,196,.22)'; ctx.lineWidth = 3;
  for (const off of [-w * .22, w * .2]) { ctx.beginPath(); ctx.moveTo(x0 + off, y0); ctx.quadraticCurveTo(cx + off, cy, x1 + off * .6, y1); ctx.stroke(); }
  ctx.restore();
  for (const k of [.7, .78, .86]) { const u = 1 - k; ell(u * u * x0 + 2 * u * k * cx + k * k * x1 + w * .26, u * u * y0 + 2 * u * k * cy + k * k * y1, 8, 8, GOLD, 3); }
}

function torso(o) {
  const t = o.t || 0, b = pulse(t);
  const coat = 'M-330,900 C-345,560 -285,340 -128,296 L128,296 C285,340 345,560 330,900Z';
  path(coat, lg(-330, 300, 330, 900, '#453658', NAVY, '#1d1726'), 11);
  hatch(coat, 1.5708, 26, 'rgba(243,228,196,.2)', 2.5); hatch('M150,320 C285,360 345,560 330,900 L190,900 C230,640 220,460 150,320Z', .8, 10, 'rgba(0,0,0,.35)', 3);
  path('M-112,298 L0,720 L112,298Z', CREAM, 8); for (const x of [-52, -26, 26, 52]) line(`M${x},320 L${x * .3},600`, 3, '#d9b98c');
  for (const s of [-1, 1]) {
    path(`M${s * 112},298 L${s * 200},362 L${s * 138},424 L${s * 190},462 L0,740 L${s * 48},490Z`, lg(0, 300, s * 200, 500, '#5b4872', NAVY2), 8);
    line(`M${s * 118},318 L${s * 180},366 L${s * 122},424 L${s * 168},466 L${s * 14},698`, 3, GOLD, [10, 9]);
    // еполети: шестерня з бахромою
    at(s * 232, 366, 1, s * .42, () => { for (let i = 0; i < 8; i++) { const x = -56 + i * 16; line(`M${x},18 q${Math.sin(t * 7 + i) * 6},30 0,52`, 9); line(`M${x},18 q${Math.sin(t * 7 + i) * 6},30 0,52`, 5, GOLD); } ell(0, 0, 76, 36, GOLD, 8); gear(0, -4, 28, 10, s * t, BRASS, 4); rivets([[-50, 4], [50, 4]], 6); });
  }
  // ордени
  for (const [x, y, r, c] of [[-238, 510, 34, GOLD], [-176, 540, 28, '#d9d4c8'], [-214, 592, 24, BRASS]]) { path(`M${x - 16},${y - r - 36} h32 l-4,44 -12,-10 -12,10Z`, r > 30 ? RED : JADE, 5); at(x, y, 1, Math.sin(t * 5 + x) * .12, () => { star(0, 0, r, c, 0, 8); ell(0, 0, r * .42, r * .42, RED, 3); }); }
  bill(214, 520, .6, -.5); path('M168,540 L268,520 L262,566 L178,580Z', NAVY2, 6);
  // годинник на ланцюжку
  const sw = Math.sin(t * Math.PI / BEAT) * .3; line('M70,720 Q180,800 236,690', 8, GOLD, [8, 7]); at(236, 690, 1, sw, () => { line('M0,0 V50', 7, GOLD, [6, 6]); gauge(0, 92, 46, (t / 2) % 1); });
  // каса-барабан у грудях
  at(0, 560, 1, 0, () => {
    for (let i = 0; i < 18; i++) at(0, 0, 1, i * Math.PI / 9 + t * .45, () => path(`M-17,-140 L17,-140 L0,${-196 - (i % 2) * 34 - 16 * b}Z`, i % 2 ? GOLD : CREAM, 5));
    gear(-132, 92, 46, 12, -t * 1.6, STEEL); gear(128, -104, 36, 10, t * 2.1, BRASS);
    ell(0, 0, 156, 156, lg(-150, -150, 150, 150, GOLDL, BRASS, GOLD2), 10); ell(0, 0, 130, 130, rg(-30, -40, 10, 170, '#e2554a', DRED), 6); hatch('M-130,0 A130,130 0 1 0 130,0 A130,130 0 1 0 -130,0Z', .7, 13, 'rgba(0,0,0,.2)', 2, 160);
    rivets(Array.from({ length: 16 }, (_, i) => [Math.cos(i * .393) * 143, Math.sin(i * .393) * 143]), 6);
    rect(-114, -50, 228, 100, '#fdf3d8', 9, 16);
    const sym = ['$', '€', '£', '¥', '₽'];
    for (let i = 0; i < 3; i++) {
      const x = -72 + i * 72, spinning = o.reelSpin > i * .25, roll = spinning ? (t * 900 + i * 40) % 90 : 0, k = spinning ? Math.floor(t * 10 + i) : (o.reel || 0);
      ctx.save(); ctx.beginPath(); ctx.rect(x - 34, -44, 68, 88); ctx.clip();
      for (const d of [-1, 0, 1]) text(sym[((k + d) % 5 + 5) % 5], x, d * 90 + roll + 4, 64, i === 1 ? RED : INK);
      ctx.restore(); if (i < 2) line(`M${x + 36},-48 v96`, 6);
    }
    rect(-90, 66, 180, 26, BRASS, 6, 13); rect(-52, 73, 104, 12, INK, 0, 6);
    gauge(-62, -96, 30, .3 + .65 * b); gauge(30, -106, 26, .5 + .4 * Math.sin(t * 3));
    const pull = o.pull || 0; line(`M150,10 L${214 + pull * 10},${-60 + pull * 150}`, 20); line(`M150,10 L${214 + pull * 10},${-60 + pull * 150}`, 11, STEEL); ell(214 + pull * 10, -60 + pull * 150, 30, 30, RED, 7); ell(206 + pull * 10, -70 + pull * 150, 8, 8, '#fff', 0);
  });
  // намисто з монет у два ряди
  for (const [n, dip, r, off] of [[12, 56, 22, 0], [15, 96, 15, 12]]) for (let i = 0; i <= n; i++) { const k = i / n; coin(lerp(-150 - off, 150 + off, k), 296 + Math.sin(k * Math.PI) * dip + Math.sin(t * 6 + i) * 4, r, 0); }
  // комір
  path('M-124,268 L-12,318 L-86,372Z', '#fdf6e6', 7); path('M124,268 L12,318 L86,372Z', '#fdf6e6', 7);
  ell(0, 322, 26, 26, GOLD, 6); star(0, 322, 18, RED, t, 6);
}

// Капітал цілком. o.arms = скільки рук уже з'явилось (0..4)
const ARM_MAX = 440;
function capital(o) {
  const t = o.t || 0, sung = visAt(t);   // коли є вокал, рот веде саме склад
  o = { ...o, vis: sung || o.vis };
  const sh = shoutAt(t);
  if (sh > 0 && o.body !== false) {
    const up = (g, s) => ({ pose: 'fist', s: 1.45, rot: s * .25, x: lerp(g?.x ?? s * 440, s * 505, sh), y: lerp(g?.y ?? 220, -40, sh), behind: sh > .5 });
    o.hl = up(o.hl, -1); o.hr = up(o.hr, 1); o.mood = 'sing'; o.spread = (o.spread || 0) + 34 * sh; o.sy = (o.sy || 1) * (1 + .05 * sh); o.shout = sh;
  }
  if (sung) { o.nod = (o.nod || 0) + sung.o * 10; o.brow = (o.brow || 0) + sung.o * 8; }
  at(o.x, o.y, o.s || 1, o.rot, () => {
    const body = o.body !== false, arms = o.arms ?? 4, k = i => back(clamp(arms - i));
    const bt = beatPhase(t);
    // верхні руки: ліва підкидає монету, права тримає жезл-вишку
    let flipY = 0;
    const front = [];
    const gest = (g0, sx, sy) => {
      let g = g0; const wx = g.wx ?? g.x, wy = g.wy ?? g.y + 70, d = Math.hypot(wx - sx, wy - sy);
      if (d > ARM_MAX) { const q = 1 - ARM_MAX / d, mx = (sx - wx) * q, my = (sy - wy) * q; g = { ...g, x: g.x + mx, y: g.y + my, wx: wx + mx, wy: wy + my }; }
      suitArm(sx, sy, g.cx ?? (sx + g.x) / 2 + Math.sign(sx) * 210, g.cy ?? (sy + g.y) / 2 + 190, g.wx ?? g.x, g.wy ?? g.y + 70); (g.behind ? f => f() : f => front.push(f))(() => { if (g.item && !g.front) g.item(g.x, g.y); hand(g.x, g.y, g.s || 1.15, g.rot || 0, g.pose || 'open', g.flip || Math.sign(sx) || 1, t); if (g.item && g.front) g.item(g.x, g.y); }); };
    if (body && o.hl) gest(o.hl, -220, 390);
    if (body && !o.hl && k(0) > 0) {
      const toss = Math.sin(clamp((((t - DROP) / (BEAT * 2)) % 1 + 1) % 1) * Math.PI); flipY = toss;
      const hx = lerp(-200, -470, k(0)), hy = lerp(420, 140, k(0)) - toss * 40;
      suitArm(-220, 390, -560, 470, hx, hy + 90); hand(hx, hy, 1.1, -.25 - toss * .15, 'open', 1, t);
    }
    if (body && o.hr) gest(o.hr, 220, 390);
    if (body && !o.hr && k(1) > 0) {
      const lift = -46 * barPulse(t, 2), hx = lerp(200, 468, k(1)), hy = lerp(420, 170, k(1)) + lift;
      suitArm(220, 390, 560, 480, hx, hy + 80);
      at(hx + 6, hy, 1, .06 + .05 * Math.sin(t * 2), () => {
        line('M0,-330 V330', 34); line('M0,-330 V330', 20, lg(-10, 0, 10, 0, GOLD2, GOLDL));
        for (let y = -240; y < 300; y += 66) line(`M-12,${y} L12,${y + 26}`, 5);
        gear(0, -330, 56, 14, t * 2, BRASS); gauge(0, -330, 40, .2 + .7 * pulse(t)); path(`M-30,-388 C-44,-440 0,-440 ${Math.sin(t * 15) * 8},-500 C10,-440 48,-440 30,-388Z`, '#48bddb', 6); ell(0, 340, 24, 24, RED, 6);
      });
      hand(hx - 8, hy, 1.05, 1.5, 'grip', -1, t);
    }
    if (body) torso(o);
    head(o);
    if (body && !o.hl && flipY > 0 && k(0) > .5) coin(-470, 20 - flipY * 260, 44, 0, t * 11);
    if (body) {
      // нижні руки: ліва перебирає купюри, права смикає важіль каси
      if (o.ll) gest(o.ll, -270, 520);
      if (!o.ll && k(2) > 0) {
        const hx = lerp(-150, -330, k(2)), hy = lerp(700, 790, k(2));
        suitArm(-270, 520, -530, 800, hx - 40, hy + 40);
        for (let i = 0; i < 6; i++) at(hx + 34, hy - 40, k(2), -.9 + i * .32 + .06 * Math.sin(t * 8 + i), () => { rect(-34, -210, 68, 180, i % 2 ? '#93b56f' : '#b3cc8a', 6, 8); ell(0, -170, 18, 20, '#d8e8b4', 3); text('$', 0, -168, 26, '#2f4a2c'); line('M-18,-130 V-70 M18,-130 V-70', 3, '#4e6b42'); });
        hand(hx, hy, 1.05, .9, 'pinch', 1, t);
        const q = (((t - DROP) / BEAT) % 1 + 1) % 1; bill(hx + 80 + q * 160, hy - 240 - q * 170, .55 * (1 - q * .4), q * 3, q * 9);
      }
      if (o.lr) gest(o.lr, 270, 520);
      if (!o.lr && k(3) > 0) {
        const pull = o.pull || 0, hx = lerp(150, 250 + pull * 10, k(3)), hy = lerp(700, 500 + pull * 150, k(3));
        suitArm(270, 520, 590, 760, hx + 80, hy + 50);
        hand(hx + 44, hy + 16, .95, -1.35, 'grip', 1, t);
      }
    }
    front.forEach(f => f());
  }, (o.s || 1) * (o.sy || 1));
}

// Механічна свиня-скарбничка. (0,0) = центр тулуба
function pig(x, y, s, t, o = {}) {
  at(x, y, s, o.rot || 0, () => {
    const walk = (o.walk ?? t * Math.PI / BEAT);
    for (const [lx, ph] of [[-300, 0], [-130, Math.PI], [140, Math.PI / 2], [300, Math.PI * 1.5]]) {
      const swg = Math.sin(walk + ph) * .24, up = Math.max(0, Math.cos(walk + ph)) * 34;
      at(lx, 140, 1, swg, () => { rect(-44, 0, 88, 130 - up, lg(-44, 0, 44, 0, BRASS, GOLDL, GOLD2), 8, 26); gear(0, 20, 38, 10, walk, STEEL); rect(-16, 100 - up, 32, 66, STEEL, 6); rect(-52, 160 - up, 104, 52, PINKD, 8, 16); rivets([[-30, 186 - up], [0, 186 - up], [30, 186 - up]], 7); });
    }
    // вихлопна труба і хвіст-пружина
    line('M380,-90 h70 v-90', 44); line('M380,-90 h70 v-90', 28, BRASS); rect(424, -200, 52, 24, STEELD, 6); smoke(450, -220, t * 1.6, 1.2, '#f3e4c4', 5);
    line('M440,20 c90,-10 90,-120 24,-96 c-44,30 26,86 76,26 c40,-52 66,-10 70,20', 22); line('M440,20 c90,-10 90,-120 24,-96 c-44,30 26,86 76,26 c40,-52 66,-10 70,20', 10, BRASS);
    const body = 'M-450,0 C-450,-176 -260,-250 0,-250 C260,-250 450,-176 450,0 C450,176 260,252 0,252 C-260,252 -450,176 -450,0Z';
    path(body, rg(-150, -130, 40, 640, '#ffc2c0', PINK, '#8f3b50'), 12);
    hatch('M-430,60 C-300,230 250,240 440,40 C420,190 230,252 0,252 C-230,252 -390,190 -430,60Z', .9, 11, 'rgba(70,15,25,.4)', 3);
    for (const d of ['M-250,-224 C-300,-80 -300,80 -250,222', 'M255,-222 C310,-80 310,80 255,222', 'M-446,24 Q0,150 446,24']) { line(d, 26); line(d, 16, BRASS); }
    for (let i = 0; i < 9; i++) { const k = i / 8; rivets([[-262 - 30 * Math.sin(k * 3.14), -200 + 400 * k], [267 + 33 * Math.sin(k * 3.14), -200 + 400 * k]], 7); }
    // ілюмінатори з чоловічками, що крутять механізм
    for (const [px, i] of [[-165, 0], [180, 1]]) { ell(px, 140, 66, 66, BRASS, 8); ell(px, 140, 48, 48, '#3a2230', 5); ctx.save(); ctx.beginPath(); ctx.arc(px, 140, 46, 0, 7); ctx.clip(); gear(px + 18, 152, 22, 8, t * 4 * (i ? -1 : 1), GOLD, 3); const a = t * 8 + i * 2; ell(px - 14, 128 + Math.sin(a) * 4, 13, 13, SKIN, 3); path(`M${px - 28},${124 + Math.sin(a) * 4} q14,-18 28,0Z`, TEAL, 3); rect(px - 28, 142, 28, 40, BLUE, 3, 8); line(`M${px - 6},150 L${px + 18 + Math.cos(a) * 14},${152 + Math.sin(a) * 14}`, 8, SKIN); ctx.restore(); line(`M${px - 30},112 q16,-18 36,-16`, 6, '#fff'); rivets([[px - 56, 140], [px + 56, 140], [px, 84], [px, 196]], 6); }
    rect(-120, -262, 240, 44, BRASS, 8, 20); rect(-90, -250, 180, 18, INK, 0, 9); coin(10, -268 - 12 * pulse(t), 40, 0, t * 4);
    // попона
    const cloth = 'M-200,-236 Q0,-276 200,-236 L236,-20 Q0,52 -236,-20Z';
    path(cloth, lg(0, -260, 0, 30, '#d7463a', DRED), 10); hatch(cloth, .78, 34, 'rgba(240,178,58,.45)', 4); hatch(cloth, -.78, 34, 'rgba(240,178,58,.45)', 4);
    line('M-214,-70 Q0,-16 214,-70', 24, GOLD); for (let i = -5; i <= 5; i++) { star(i * 38, -48 - i * i * 1.9, 11, CREAM); const tx = i * 43, ty = -12 - i * i * 2.1 + 24; line(`M${tx},${ty - 14} q${Math.sin(t * 8 + i) * 8},20 0,38`, 12); line(`M${tx},${ty - 14} q${Math.sin(t * 8 + i) * 8},20 0,38`, 6, GOLD); ell(tx + Math.sin(t * 8 + i) * 4, ty + 30, 10, 12, RED, 4); }
    // голова
    at(-390, -40 + 8 * pulse(t), 1, .05 * Math.sin(t * 3), () => {
      path('M-50,-120 L-120,-270 Q-10,-240 40,-140Z', PINKD, 9); path('M60,-130 L90,-260 Q150,-200 120,-100Z', PINKD, 9);
      ell(0, 0, 170, 156, rg(-50, -60, 20, 260, '#ffc2c0', PINK, '#a44a5e'), 12);
      ell(-112, 40, 100, 80, rg(-140, 10, 10, 130, '#ffd0c8', '#e58d8e'), 10); ell(-112, 40, 100, 80, null, 3); rivets([[-112, -26], [-112, 108], [-198, 40], [-28, 40]], 7); ell(-142, 36, 17, 28, '#6a2233', 5); ell(-82, 36, 17, 28, '#6a2233', 5);
      smoke(-160, 10, t * 2.2, .5, '#f3e4c4', 3);
      ell(-20, -54, 44, 46, BRASS, 8); ell(-20, -54, 30, 32, '#fff6e4', 5); ell(-30, -52, 14, 14, INK, 0); ell(-24, -59, 5, 5, '#fff', 0); line('M-66,-108 q44,-30 90,-4', 12);
      path('M-90,116 q70,44 140,4', null, 9); gear(84, 6, 40, 12, t * 1.5);
      at(20, 150, 1, Math.sin(t * Math.PI / BEAT) * .35, () => { line('M0,0 v20', 8, GOLD); path('M-32,70 Q-30,20 0,20 Q30,20 32,70Z', GOLD, 7); ell(0, 78, 10, 10, GOLD2, 4); });
    });
  });
}
