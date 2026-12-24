// Концепт-аркуші: персонаж з різних ракурсів і загальний вид бункера.
function label(g, str, x, y, size = 30, color = '#c9d6e2', align = 'center') {
  g.font = `${size}px Russo`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = color; g.fillText(str, x, y);
}

function drawSheet() {
  const [c, g] = layer(1920, 1500);
  g.fillStyle = '#1a2330'; g.fillRect(0, 0, 1920, 1500);
  label(g, 'ЛАЗАРЬ — ЛИСТ ПЕРСОНАЖА', 60, 62, 48, '#e8eef5', 'left');
  label(g, 'одна модель, змінюється лише кут', 1860, 66, 28, '#8c9cae', 'right');
  const views = [['АНФАС', 0, 0], ['3/4', -0.55, -0.4], ['ПРОФІЛЬ', -1.25, -0.9], ['3/4 ПРАВОРУЧ', 0.6, 0.45], ['ЗІ СПИНИ', 2.6, 2.75], ['НАХМУРЕНИЙ', -0.35, -0.3]];
  views.forEach(([name, yaw, body], i) => {
    const [p, pg] = layer(620, 640);
    pg.fillStyle = i === 5 ? '#201820' : '#2a3544'; pg.fillRect(0, 0, 620, 640);
    lazar(pg, 310, 215, 250, { yaw, body, frown: i === 5 ? 1 : 0.3, tilt: i === 5 ? 0.06 : 0 });
    const x = 20 + (i % 3) * 635, y = 120 + Math.floor(i / 3) * 660;
    g.drawImage(p, x, y); g.strokeStyle = '#07090d'; g.lineWidth = 6; g.strokeRect(x, y, 620, 640);
    g.fillStyle = 'rgba(7,9,13,.8)'; g.fillRect(x, y + 590, 620, 50); label(g, name, x + 310, y + 616);
  });
  label(g, 'Темне волосся з пасмами на лоб · шрам на лівій брові · щетина · сіро-блакитні очі', 960, 1446, 24, '#a9b8c8');
  label(g, 'Куртка з коміром-стійкою · ремінь навскіс · рація з червоним діодом · рукавички без пальців', 960, 1480, 24, '#a9b8c8');
  return c.toDataURL('image/png');
}

// загальний план приміщення без героя
function drawBunker() {
  const [c, g] = layer();
  const keep = { ...CAM };
  Object.assign(CAM, { x: 0.05, y: -0.1, z: -0.1, f: 1250, px: 540, py: 880 });
  room(g, 2.2, 0.55, { door: 0, sil: 0, alert: false });
  const fp = P(0.5, 1.55, 4.2); glow(g, fp[0], fp[1], 420, PAL.red, 0.35, 'screen', 0.3);
  const fc = P(-0.5, 1.55, 3); glow(g, fc[0], fc[1], 480, PAL.cyan, 0.22, 'screen', 0.35);
  dust(g, 2.2);
  post(g, 2.2, 0.8);
  Object.assign(CAM, keep);
  return c.toDataURL('image/png');
}
