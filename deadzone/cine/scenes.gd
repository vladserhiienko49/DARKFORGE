class_name Scenes
## Катсцени кампанії. c — рушій (Cine), L — рівень.
static func v(L, x: float, z: float, up := 0.0) -> Vector3: return Vector3(x, L.ground(Vector3(x, 0, z)) + up, z)

## 1. Початок гри: долина на світанку, розбита колона, сталкер-одинак.
static func intro(c: Cine, L) -> void:
	c.black.modulate.a = 1; c.music("music_cine", -7); c.bars = 1; var s: Vector3 = L.start; var hero := c.actor("ally_assault", v(L, -3, 214), 180, "walk", "ak74"); hero.visible = false; c.fade(0, 2.2)
	await c.shot(v(L, 150, 175, 62), v(L, 0, 0, 14), v(L, 70, 208, 40), v(L, -10, 20, 10), 8.5, 48, "Чотири місяці тому це місто ще ввечері світилося. Тепер світиться лише небо над руїнами.", "Радіо")
	var sp := []; for z in [150, 140, 130, 160, 120, 170, 110]: for x in [-3, 0, 3, -7, 7, 12, -12]: sp.append(Vector3(x, 0, z))
	var o := c.open_spot(sp, func(q): return [v(L, q.x - 2, q.z, .8), v(L, q.x - 4, q.z - 7, 1.2), v(L, q.x, q.z - 7, 1.2), v(L, q.x + 3, q.z - 8, 1.2), v(L, q.x - 5, q.z - 18, 1.2), v(L, q.x + 4, q.z - 18, 1.2)])
	var zs := [["infected_a", -4.0, -18], ["infected_b", 3.0, -20], ["infected_c", 0.0, -15], ["runner", -6.0, -24], ["infected_a", 5.0, -25]]
	for q in zs: var z := c.actor(q[0], v(L, o.x + q[1], o.z + q[2]), 0, "walk"); c.walk(z, v(L, o.x + q[1] * .7, o.z + q[2] + 9), 9, "walk")
	c.sfx("infected_idle1", -8); await c.shot(v(L, o.x - 2, o.z, .55), v(L, o.x, o.z - 14, 1.2), v(L, o.x + .6, o.z + .8, 1.0), v(L, o.x, o.z - 9, 1.25), 6.0, 40, "Карантин упав за одну ніч. Ті, кого не встигли вивезти, досі тут. Просто вони вже не люди.", "Радіо")
	hero.visible = true; c.walk(hero, v(L, -3, 200), 11, "walk"); await c.shot(v(L, -.8, 207, .35), v(L, -3, 211, 1.0), v(L, .6, 205, .7), v(L, -3, 206, 1.2), 4.6, 42, "Оператор, ти останній, хто відповів на частоту.", "Радіо")
	c.halt(hero); c.act(hero, "idle", .4); var h := c.head(hero); c.light(h + Vector3(1.2, .4, -1.2), Color(1, .72, .45), 1.6, 4); await c.shot(h + Vector3(-.7, .05, -1.5), h, h + Vector3(-1.0, .0, -2.4), h + Vector3(0, -.05, -1.0), 4.6, 32, "Знайди медвантаж. Запусти радіовежу. І, заради бога, не шуми.", "Радіо")
	c.act(hero, "idle"); c.title("DEAD ZONE", "LAST SURVIVORS", 3.4); c.sfx("sting", -6); await c.shot(s + Vector3(3.2, 1.5, 9), s + Vector3(0, 2.4, -30), s + Vector3(1.4, 2.2, 5.5), s + Vector3(0, 3.4, -30), 5.2, 55)
	hero.visible = false

## 2. Знайомство з табором.
static func camp(c: Cine, L) -> void:
	var g: Npc = L.sm.camp.who.filter(func(n): return n.d.role == "captain")[0]; var o: Npc = L.sm.camp.who.filter(func(n): return n.d.role == "leader")[0]
	c.use(g); c.use(o); var O: Vector3 = L.safe[0][0]; var p: Vector3 = L.player.global_position; var f := (p - O) * Vector3(1, 0, 1); f = f.normalized(); var side := f.cross(Vector3.UP); c.music("music_hope", -9)
	var gp: Vector3 = L.nav_near(p - f * 6); g.global_position = gp; g.rotation.y = atan2(f.x, f.z); g.gun.visible = true; c.act(g, "aim"); o.global_position = L.nav_near(p - f * 11 + side * 1.2); o.gun.visible = false; var hero := c.actor("ally_assault", p, rad_to_deg(atan2(-f.x, -f.z)), "idle", L.player.gun.w().def.id); var fire: Vector3 = O + Vector3(0, .6, 0)
	c.light(gp + f * 1.6 + side * 1.4 + Vector3.UP * 2.1, Color(1, .84, .66), 1.5, 4.5); c.light(p - f * 1.4 + side * 1.4 + Vector3.UP * 2.1, Color(1, .84, .66), 1.5, 4.5)
	c.sfx("equip"); await c.shot(p + f * 2.6 + side * 1.1 + Vector3.UP * 1.9, gp + Vector3.UP * 1.3, p + f * 1.9 + side * .9 + Vector3.UP * 1.75, gp + Vector3.UP * 1.4, 3.6, 46, "Стій! Руки так, щоб я їх бачив.", "Гончар")
	var h := c.head(g); await c.shot(h + f * 1.7 - side * .5, h, h + f * 1.35 - side * .4, h, 3.4, 34, "Укуси, лихоманка, голоси в голові? Кажи одразу.", "Гончар")
	c.walk(o, gp + side * 1.3 - f * .3, 3.2, "stroll"); h = c.head(hero); await c.shot(h - f * 1.6 + side * .7, h, h - f * 1.9 + side * .5, h, 3.2, 36, "Чистий. Я на вашій частоті. Це ви тримали маяк?", "Оператор")
	c.act(o, "talk"); o.rotation.y = atan2(f.x, f.z); c.act(g, "idle", .6); h = c.head(o); c.light(h + f * 1.2 + side * 1.0 + Vector3.UP * .5, Color(1, .74, .48), 1.3, 3.5); await c.shot(h + f * 1.6 + side * .45, h, h + f * 1.25 + side * .3, h, 4.8, 34, "Опусти ствол, Гончаре. Він прийшов із боку траси — живим. Таких за місяць двоє.", "Олена")
	await c.shot(fire + f * 7 + side * 5 + Vector3.UP * 3.2, fire + Vector3.UP * .6, fire + f * 5.6 + side * 7 + Vector3.UP * 2.4, fire + Vector3.UP * .8, 5.4, 48, "У нас є вогонь, лікарка й торговець, який і чорта обдере. Приходь торгувати. А може, й допоможеш.", "Олена")
	c.title("ТАБІР ВИЖИВШИХ", "безпечна зона", 2.2); await c.shot(fire - f * 9 + Vector3.UP * 5.5, fire + Vector3.UP, fire - f * 7 + side * 3 + Vector3.UP * 4.6, fire + Vector3.UP, 3.6, 52)
	for n in [g, o]: n.path = []

## 3. Перша зустріч із небезпечним мутантом (справжнім, той самий далі й нападе).
static func monster(c: Cine, L, z: Zombie) -> void:
	c.use(z); var big: bool = z.kind == "brute"; var p := z.global_position; var f: Vector3 = (L.player.global_position - p) * Vector3(1, 0, 1); f = f.normalized(); var side := f.cross(Vector3.UP); var H: float = 1.75 * z.cfg.scale; z.rotation.y = atan2(f.x, f.z); if not big: z._cloak(.25)
	c.music("music_cine", -8); c.act(z, "idle"); c.sfx("riser", -4); var mid := p + Vector3.UP * H * .6
	await c.shot(c.from.origin, mid, c.from.origin.lerp(mid, .22), mid, 1.9, 50, "", "", .5)
	c.act(z, "walk", .3, .8); c.light(p + f * 2.4 + side * 1.6 + Vector3.UP * 2, Color(1, .55, .3) if big else Color(.55, .75, 1), 3.4, 8); await c.shot(c.clear(mid, p + f * H * 1.35 + side * .9 + Vector3.UP * .35), p + Vector3.UP * .4, c.clear(mid, p + f * H * 1.9 + side * 1.2 + Vector3.UP * .6), p + Vector3.UP * H * .55, 2.6, 40, "Оператор, тепловізор показує щось велике. Дуже велике." if big else "Не рухайся. Воно вже дивиться на тебе.", "Радіо")
	if not big: z._cloak(1.0)
	c.act(z, "roar", .15, 1, false); c.sfx(z.cfg.voice + "_alert", 3); c.sfx("sting", -3); c.shake(.9); var h := c.head(z); c.title(z.cfg.name, z.cfg.weak, 2.0); c.track = z; await c.shot(c.clear(mid, h + f * 2.7 - side * .8 + Vector3.UP * .1), h, c.clear(mid, h + f * 2.2 - side * .5), h, 2.9, 36); z.st = "chase"; z.target = L.player; z.alert = 30

## 4. Секретний зразок.
static func subject(c: Cine, L) -> void:
	c.music("music_cine", -5); var gate: Node3D = L.sm.gate; c.sfx("alarm", -8); var a := c.light(Vector3(0, 3.4, -29), Color(1, .12, .06), 5, 12); c.shake(.3)
	await c.shot(Vector3(1.9, 1.0, -25.5), Vector3(0, 1.5, -30), Vector3(1.2, 1.5, -26.6), Vector3(0, 1.8, -30), 3.0, 44, "Камеру відкрито. Хто... хто дав дозвіл?!", "Система об'єкта 12"); a.light_energy = 2
	var x := c.actor("subject_x", Vector3(0, 0, -50), 0, "idle", "", 1.28); c.light(Vector3(0, 3.6, -53), Color(.2, .75, 1), 7, 12); c.sfx("power_off", -2)
	await c.shot(Vector3(0, .5, -33), Vector3(0, 1.8, -50), Vector3(0, 1.0, -40), Vector3(0, 2.0, -50), 4.4, 42, "Зразок X. Двадцять сім днів без їжі. Пульс — двісті десять.", "Аудіозапис")
	c.walk(x, Vector3(0, 0, -46.5), 3.2, "walk"); c.sfx("step_heavy1", -2); await c.shot(Vector3(1.5, .25, -43.4), Vector3(0, .4, -47), Vector3(1.6, .5, -43.0), Vector3(0, 1.4, -46), 3.0, 40)
	c.act(x, "roar", .15, 1, false); c.sfx("subject_x_alert", 4); c.sfx("sting", -2); c.shake(1.1); FX.burst("plasma", Vector3(0, 1.6, -46.4), Vector3.UP, 2); c.title("SUBJECT X", "зразок вирвався", 2.0); c.track = x; var h := c.head(x); await c.shot(h + Vector3(.5, -.1, 2.4), h, h + Vector3(.25, 0, 1.6), h, 2.9, 36); x.visible = false
## 5. TITAN.
static func titan(c: Cine, L) -> void:
	c.music("music_cine", -4); c.sfx("titan_alert", -6, .7); c.shake(.8); var p := Vector3(0, 0, -10)
	await c.shot(Vector3(8, 1.0, 3), p + Vector3.UP * .5, Vector3(6, .8, 1), p + Vector3.UP * .5, 3.0, 50, "Сейсміка збожеволіла. Оператор, відійди від кратера. ВІДІЙДИ!", "Радіо")
	var m := c.actor("titan", p - Vector3.UP * 4.4, 0, "idle", "", 2.15); c.light(p + Vector3(0, 1.2, 1.6), Color(1, .32, .06), 9, 13); var tw := m.create_tween(); tw.set_trans(Tween.TRANS_CUBIC).tween_property(m, "position:y", 0.0, 3.0); for i in 5: FX.burst("dust", p + Vector3(randf_range(-2, 2), .3, randf_range(-1, 2)), Vector3.UP, 3); FX.burst("debris", p + Vector3(randf_range(-2, 2), .4, 1), Vector3.UP, 1.4)
	c.shake(1.2); c.sfx("explosion", -4, .7); await c.shot(Vector3(4, .5, -2.4), p + Vector3.UP * 1.5, Vector3(2.8, .6, -1.6), p + Vector3.UP * 3.0, 3.4, 52)
	c.act(m, "roar", .2, .9, false); c.sfx("titan_alert", 5); c.sfx("sting", 0, .8); c.shake(1.2); var h := c.head(m); c.title("TITAN", "ядро епідемії", 2.4); c.track = m; await c.shot(h + Vector3(1.6, -.8, 5.4), h, h + Vector3(.7, -.5, 3.4), h, 3.4, 40); m.visible = false

## 6. Сюжетні події вилазок.
static func event_city(c: Cine, L) -> void:
	c.music("music_cine", -6); c.sfx("radio"); var hs := c.actor("ally_assault", Vector3(4.6, 0, -46.4), 180, "talk", ""); await c.shot(Vector3(7.4, 1.5, -44), Vector3(4.4, 1.5, -47.4), Vector3(6.6, 1.6, -44.6), Vector3(4.2, 1.6, -47.4), 3.8, 42, "Усім, хто чує. Говорить місто. Повторюю: місто ще говорить.", "Оператор")
	await c.shot(Vector3(8, 2, -38), Vector3(2, 10, -51), Vector3(12, 16, -32), Vector3(2, 16, -51), 3.6, 50, "Чуємо тебе, місто. Борт вилетів. Протримайся.", "Радіо")
	for i in 9: var z := c.actor(["infected_a", "infected_b", "infected_c", "runner"][i % 4], Vector3(-7 + i * 1.8, 0, 32 + (i * 7) % 9), 180, "run"); c.walk(z, z.global_position + Vector3(0, 0, -15), 4.6, "run")
	c.sfx("infected_alert", 2); c.sfx("sting", -4); c.shake(.5); await c.shot(Vector3(-1.5, .5, 14), Vector3(0, 1.4, 30), Vector3(1.5, .7, 12), Vector3(0, 1.2, 26), 4.0, 44, "...Вони теж нас чують.", "Оператор")
static func event_industrial(c: Cine, L) -> void:
	c.music("music_cine", -6); c.sfx("power_on"); for i in 4: c.light(Vector3(0, 5.2, -22 - i * 5), Color(1, .72, .4), 4, 10)
	await c.shot(Vector3(6.5, 1.0, -20), Vector3(-3, 1.2, -28), Vector3(6, 2.4, -24), Vector3(-4, 1.0, -32), 4.0, 48, "Тиск росте. Шістдесят секунд — і баки повні.", "Оператор"); c.sfx("generator", -8)
	for i in 7: var z := c.actor(["runner", "infected_a", "infected_c"][i % 3], Vector3(-5 + i * 1.7, 0, 58 + i % 3 * 2.4), 180, "run"); c.walk(z, z.global_position + Vector3(0, 0, -16), 4.6, "run")
	c.light(Vector3(0, 3, 50), Color(1, .3, .12), 6, 16); c.sfx("infected_alert", 2); c.shake(.4); await c.shot(Vector3(3, .6, 38), Vector3(0, 1.2, 54), Vector3(1, .9, 37), Vector3(0, 1.2, 50), 4.0, 42, "Насоси ревуть на всю долину. Гості вже біля воріт.", "Радіо")
static func event_metro(c: Cine, L) -> void:
	c.music("music_cine", -6); c.sfx("power_on", -2); for i in 5: var l := c.light(Vector3(0, 4.6, 30 - i * 16), Color(.75, .92, 1), 0, 16); var tw := l.create_tween(); tw.tween_interval(.35 * i); tw.tween_property(l, "light_energy", 5.0, .08)
	await c.shot(Vector3(2.4, 1.6, 40), Vector3(0, 1.8, 10), Vector3(1.2, 2.2, 34), Vector3(0, 1.4, -10), 4.4, 50, "Живлення є. Станція «Глибока» знову на мапі.", "Оператор")
	var s := c.actor("stalker", Vector3(0, 0, -40), 180, "idle", "", 1.06); c.light(Vector3(1, 2.4, -42), Color(.95, .5, .1), 3, 9); c.sfx("stalker_idle1", 2); await c.shot(Vector3(-1.4, .4, -34), Vector3(0, 1.2, -40), Vector3(-1.0, .7, -35.4), Vector3(0, 1.5, -40), 2.8, 40)
	s.rotation.y = 0; c.act(s, "roar", .1, 1.1, false); c.sfx("stalker_alert", 3); c.sfx("sting", -3); c.shake(.6); c.track = s; await c.shot(Vector3(.5, 1.5, -37.2), Vector3(0, 1.6, -40), Vector3(.3, 1.6, -38), Vector3(0, 1.65, -40), 2.4, 38, "...І ми розбудили гніздо.", "Оператор")
static func event_lab(c: Cine, L) -> void:
	c.music("music_cine", -7); c.sfx("ui_click"); await c.shot(Vector3(1.2, 1.7, -26.4), Vector3(2.3, 1.1, -28.6), Vector3(1.6, 1.5, -27.2), Vector3(2.3, 1.2, -28.6), 3.6, 40, "Зразки з першого по дев'ятий утилізовано. Десятий... десятий відкрив двері сам.", "Щоденник доктора Рея")
	c.light(Vector3(-12, 1.8, -.4), Color(.2, 1, .6), 3, 7); await c.shot(Vector3(-15.5, .7, .3), Vector3(-11, 1.3, -3), Vector3(-12.5, 1.5, .6), Vector3(-9.5, 1.3, -3), 4.6, 44, "Ми не шукали ліків. Ми шукали солдата, який не вмирає.", "Щоденник доктора Рея")
	c.sfx("alarm", -8); c.shake(.4); c.light(Vector3(0, 3, -27), Color(1, .12, .06), 5, 10); await c.shot(Vector3(0, 1.4, -20), Vector3(0, 1.5, -30), Vector3(0, 1.6, -24), Vector3(0, 1.7, -30), 3.6, 42, "За цими гермодверима він і досі. Вирішувати тобі.", "Радіо")
static func bandits(c: Cine, L) -> void:
	var b: Dictionary = L.sm.lair; var z: Npc = b.who[0]; c.use(z); c.music("music_cine", -9); var f: Vector3 = (L.player.global_position - z.global_position) * Vector3(1, 0, 1); f = f.normalized(); var s := f.cross(Vector3.UP); z.rotation.y = atan2(f.x, f.z); c.act(z, "aim"); var h := z.global_position + Vector3.UP * 1.55; var fire: Vector3 = b.at + Vector3.UP
	await c.shot(c.clear(fire, fire + f * 11 + s * 6 + Vector3.UP * 3), fire, c.clear(fire, fire + f * 9 + s * 7 + Vector3.UP * 2.4), fire, 3.8, 46, "Дим, старий автобус, п'ятеро зі зброєю. Це не наші.", "Оператор")
	await c.shot(c.clear(h, h + f * 2.4 + s * .6), h, c.clear(h, h + f * 1.8 + s * .4), h, 4.0, 36, "Далі — платно. Підходь повільно й говори зі мною. Або не підходь узагалі.", "Бугай")

## 7. Фінали локацій.
const END := {city=["Борт, забираю оператора. Чорт, ти живий.", "Місто не порожнє. Там люди. Ми повернемось по них."], industrial=["Баки повні. З таким запасом гелікоптер дістане куди завгодно.", "Тоді вези мене під землю. Там щось керує цією зграєю."], metro=["Гнізда вибухнули. Тиша в тунелях — уперше за чотири місяці.", "Вони всі йшли від одного місця. Від об'єкта 12."], lab=["Сироватка в тебе? Тоді ще є шанс.", "Є координати. Нульова точка. Там усе почалося — там і скінчиться."], epicenter=["Сейсміка мовчить. Оператор... ти це зробив?", "Ядро холоне. Дивись на обрій — світає."]}
static func finale(c: Cine, L) -> void:
	var id: String = L.info.id; var last := id == "epicenter"; c.back = false; c.music("music_hope", -5); var e: Vector3 = L.exit_p; var H: Node3D = L.exit_node; var T: Array = END[id]
	if H:
		var hero := c.actor("ally_assault", e + Vector3(4.6, 0, 3.4), 0, "jog", L.player.gun.w().def.id); c.walk(hero, e + Vector3(1.4, 0, .6), 1.9, "run"); await c.shot(e + Vector3(8, .7, 7), e + Vector3(1, 1.6, 0), e + Vector3(6.6, 1.0, 7.4), e + Vector3(0, 2, 0), 2.4, 50); hero.visible = false
		var tw := H.create_tween(); tw.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN); tw.tween_property(H, "position", e + Vector3(0, 26, 0), 4.6); tw.parallel().tween_property(H, "rotation:x", .1, 3); tw.tween_property(H, "position", e + Vector3(-70, 58, 90), 14.0)
		var rot := H.get_node("Rotor").create_tween().set_loops(); rot.tween_property(H.get_node("Rotor"), "rotation:y", TAU, .28).from(0.0); FX.burst("dust", e, Vector3.UP, 5)
		await c.shot(e + Vector3(7, 1.2, 9), e + Vector3(0, 3, 0), e + Vector3(9, 2.0, 11), e + Vector3(0, 20, 0), 4.6, 52, T[0], "Пілот"); var q := e + Vector3(0, 30, 0)
		await c.shot(q + Vector3(26, 16, 26), q, q + Vector3(6, 26, 60), q + Vector3(-34, 14, 30), 6.6, 46, T[1], "Оператор")
	else:
		var hero := c.actor("ally_assault", Vector3(0, 0, -56), 180, "walk", L.player.gun.w().def.id); c.walk(hero, Vector3(0, 0, -65.5), 7.5, "walk"); var l := c.light(Vector3(0, 2.4, -69.4), Color(1, .9, .7), 0, 20); l.create_tween().tween_property(l, "light_energy", 9.0, 5.0); await c.shot(Vector3(2.4, 1.2, -52), Vector3(0, 1.4, -60), Vector3(1.4, 1.7, -55), Vector3(0, 1.6, -66), 5.0, 46, T[0], "Радіо"); await c.shot(Vector3(-1.4, 1.5, -66.5), Vector3(0, 1.6, -62), Vector3(-1.0, 1.6, -67.2), Vector3(0, 1.6, -64), 4.4, 38, T[1], "Оператор")
	if last and L.land:
		var e0: Environment = L.env; var tw: Tween = L.create_tween().set_parallel(); tw.tween_property(e0, "fog_light_color", Color(.78, .66, .55), 5.0); tw.tween_property(e0, "fog_density", e0.fog_density * .45, 5.0); tw.tween_property(e0, "background_energy_multiplier", 1.9, 5.0); tw.tween_property(e0, "ambient_light_color", Color(.75, .72, .70), 5.0); if L.sun: tw.tween_property(L.sun, "light_color", Color(1, .86, .66), 4.0); tw.tween_property(L.sun, "light_energy", 2.6, 5.0)
		await c.shot(v(L, 120, 150, 60), Vector3(0, 10, 0), v(L, 40, 190, 85), Vector3(0, 24, -200), 7.5, 50, "Кажуть, після кожної ночі настає ранок. Ми вже й забули, який він.", "Олена"); await c.fade(1, 1.6); c.title("DEAD ZONE", "вижившим — по обидва боки екрана · долина відкрита для вільних вилазок", 4.2); await c.hold(5.2)
	else: c.title(L.info.name, "завершено", 2.0); await c.shot(c.base.origin, c.base.origin - c.base.basis.z * 10, c.base.origin + Vector3.UP * 3, c.base.origin - c.base.basis.z * 10 + Vector3.UP * 5, 2.8, c.cam.fov); await c.fade(1, .8)

## 8. Перша база (сцена в меню). M — головне меню.
static func base(c: Cine, M) -> void:
	var o := Vector3(0, 0, -120); c.back = false; c.music("music_hope", -6); var a := c.actor("ally_assault", o + Vector3(-.6, 0, 14), 180, "walk", "ak74"); c.walk(a, o + Vector3(-.6, 0, 3), 9, "walk")
	await c.shot(o + Vector3(1.6, .6, 18), o + Vector3(-.4, 1.4, 6), o + Vector3(1.0, 1.0, 14), o + Vector3(-.4, 1.6, -6), 4.6, 46, "Двері заіржавіли, проводка мертва, дах тече. Ідеально.", "Оператор")
	c.act(a, "stand"); c.sfx("door"); var ls := []; for q in [[0, 5, 3], [-7, 3.4, -5], [7, 3.4, -5], [0, 3, -10]]: ls.append(c.light(o + Vector3(q[0], q[1], q[2]), Color(1, .76, .46), 0, 14))
	c.light(o + Vector3(1.6, 2.4, 9), Color(.62, .72, .9), 1.0, 6); c.sfx("power_on", 0); c.sfx("generator", -10)
	for i in 4: var tw: Tween = ls[i].create_tween(); tw.tween_interval(.8 + .45 * i); tw.tween_property(ls[i], "light_energy", 6.0, .07); tw.tween_property(ls[i], "light_energy", 2.0, .09); tw.tween_property(ls[i], "light_energy", 5.0, .1)
	await c.shot(o + Vector3(.9, 1.75, 8.6), o + Vector3(-.3, 1.7, -6), o + Vector3(.5, 1.75, 7.2), o + Vector3(-.3, 1.8, -8), 3.4, 44)
	await c.shot(o + Vector3(-9, 5, 10), o + Vector3(0, 1.5, -6), o + Vector3(-4, 7.5, 14), o + Vector3(0, 1.0, -7), 4.8, 50, "Є світло. Отже, є дім.", "Оператор")
	c.title("ТВОЯ БАЗА", "тепер є куди повертатись", 2.4); await c.shot(o + Vector3(-7, 10, 24), o + Vector3(2, .5, -2), o + Vector3(-7, 11.5, 28), o + Vector3(4.5, .5, -1), 3.6, 48)
