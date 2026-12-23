// PART 02 v6: під уривок TikTok «Капитал» 1:00 (пісня 78.2–138.2 с).
const S0 = 78.2;
// 1) «небо заслоняет»: дві половини бороди насуваються й закривають небо разом із сонцем (89.7–90.9).
function beardSky(t) {
  const k = eio(seg(t, 89.68, 90.95)); if (k <= 0) return;
  for (const sd of [-1, 1]) {
    const edge = 540 - sd * lerp(1500, -60, k), far = 540 - sd * 2000;
    ctx.beginPath(); ctx.moveTo(far, -1000); ctx.lineTo(edge, -1000);
    for (let i = 0; i <= 12; i++) { const y = -500 + i * 135, w = Math.sin(t * 5 + i * 1.7 + sd) * 24; ctx.quadraticCurveTo(edge + sd * (110 + w), y - 68, edge - sd * (i % 2 ? 30 : -10) + w, y); }
    ctx.quadraticCurveTo(edge - sd * 300, 1500, far, 1350); ctx.closePath();
    ctx.fillStyle = lg(0, -600, 0, 1300, '#3a2420', '#5d3a2a', '#714632'); ctx.fill(); ctx.lineWidth = 16; ctx.strokeStyle = INK; ctx.stroke();
    ctx.save(); ctx.clip();
    for (let i = 0; i < 44; i++) { const x = edge - sd * (40 + rand(i + sd * 7) * 1100), y = -700 + rand(i + 3) * 1900, w = Math.sin(t * 4 + i) * 20;
      line(`M${x},${y} c${-sd * 40 + w},90 ${sd * 60},180 ${-sd * 20 + w},300`, 10 + rand(i) * 14, i % 3 ? '#2e1c16' : '#a9785c'); }
    ctx.restore();
  }
}
// 2) вступ (інструментал 78.2–83.8): політ у свинку і падіння лягають на такти цього уривка.
function renderIntro(s) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  const B2 = barT(38), B3 = barT(39);                       // 80.24 і 82.14
  ctx.save();
  if (s < B2) p1(68.8 + (s - S0) * (1.92 / (B2 - S0)));     // свинка -> отвір -> тунель
  else if (s < B3) p2(70.72 + (s - B2) * 2);                // усе падіння за один такт
  else p4(s);                                               // стіл із містом: як у пісні, до «Я»
  ctx.restore();
  jolt(s); flash(s, B2, '#f7c0c4', 9); coinWipe(s, B3, .24); post(s);
}
