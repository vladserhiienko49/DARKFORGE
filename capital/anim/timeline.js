// PART 01: 0.000–68.800 с аудіо. Межі сцен — по тактах (126 BPM).
const PART_END = 2064 / FPS;
const SCENES = [
  { id: 1, t0: 0, name: 'Монета → сонце, титул' },
  { id: 2, t0: barT(0), name: 'Місто прокидається' },
  { id: 3, t0: barT(2), name: 'Будильник' },
  { id: 4, t0: barT(4), name: 'Марш на завод' },
  { id: 5, t0: barT(8), name: 'Конвеєр' },
  { id: 6, t0: barT(12), name: 'Монети летять угору' },
  { id: 7, t0: barT(14), name: 'Пан Капітал', draw: s07 },
  { id: 8, t0: barT(16), name: 'Бенкет / порожня тарілка', draw: s08 },
  { id: 9, t0: barT(20), name: 'Зарплата' },
  { id: 10, t0: barT(24), name: 'Ляльковод, фінал' },
];
SCENES.forEach((s, i) => s.t1 = i + 1 < SCENES.length ? SCENES[i + 1].t0 : PART_END);

function renderFrame(t) {
  const sc = SCENES.find(s => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  if (!sc.draw) throw new Error(`сцена ${sc.id} ще не реалізована`);
  sc.draw(t, sc.t0, sc.t1);
  coinWipe(t, barT(16));
  flash(t, barT(15), CREAM, 14);
  post(t);
}
