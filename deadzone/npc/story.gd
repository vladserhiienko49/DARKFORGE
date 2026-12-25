class_name Story
## Розмови. Вузол: {t: текст, o: [[варіант, Callable -> наступний вузол або {} щоб завершити], ...]}.
static func node(t: String, o := []) -> Dictionary: return {t=t, o=o}
static func bye(t := "Бувай.") -> Array: return [t, func(): return {}]
static func start(L, n: Npc) -> Dictionary: return _root(L, n, _hello(n))
static func _hello(n: Npc) -> String:
	var rep: int = Game.s.rep
	match n.d.role:
		"trader": return "Кредити є — ти друг. Кредитів нема — ти гість. Показуй, що приніс." if rep < 4 else "О, мій улюблений постачальник. Для тебе — особлива ціна."
		"doctor": return "Я Марта. Лікую тих, кого ще можна. Органи мутантів купую для сироваток — це не цікавість, це ліки."
		"leader": return "Я Олена. Табір тримається на трьох речах: паркан, вода й люди, які не втекли першої ночі." if rep < 3 else "Добре, що ти зайшов. Люди питали про тебе."
		"captain": return "Гончар. Відповідаю за периметр. Кажи коротко."
		"guard": return ["За парканом тихо не буває. Буває — рано радіти.", "Бачив рух на трасі. Може, Вовки. Може, ні.", "Мародери сидять за містом, біля старого автобуса. Краще обходь."].pick_random()
		"folk": return ["Раніше я викладав географію. Тепер знаю, куди веде кожна дорога. Нікуди.", "Чув, у лабораторії щось тримали під замком. І воно не спить.", "Кажуть, якщо забрати в мутанта серце, воно ще годину б'ється в руках.", "Дякую, що чистиш дороги. Ми це чуємо щоночі."].pick_random()
		"walker": return "Ідемо від табору до табору. Новини носимо, листи. Поки щастить."
		"wolf": return "Я Вовк. Ми нікому не служимо. Але за гроші можемо деякий час дивитися в один бік із тобою."
		"wolf2": return ["З Вовком говори. Я тільки стріляю.", "Не махай руками біля мене."].pick_random()
		"boss": return "Це наша земля. Хочеш ходити — плати. Хочеш геройствувати — у нас п'ять стволів і яма за хатою."
		"captive": return "Ти... не з них? Прошу, розріж мотузку. Мене звати Данило."
	return "Бережи себе."
static func _root(L, n: Npc, t: String) -> Dictionary:
	var o := []; var r: String = n.d.role
	for k in Quest.mine(r): if Quest.ready_(k, L): var kk: String = k; o.append(["[Здати] " + DB.QUESTS[k].name, func(): Quest.finish(kk, L); return _root(L, n, DB.QUESTS[kk].done)])
	for k in Quest.open_for(r, L).slice(0, 2): var kk: String = k; o.append(["[Завдання] " + DB.QUESTS[k].name, func(): return _offer(L, n, kk)])
	match r:
		"trader": o.push_front(["Покажи товар", func(): return {shop="trade"}])
		"doctor":
			o.push_front(["Купити ліки · продати органи", func(): return {shop="med"}])
			if L.player.hp < L.player.max_hp - 1: o.append(["Підлатай мене (60 кр)", func(): return _heal(L, n)])
		"leader": o.append(["Що сталося з цим містом?", func(): return _root(L, n, "Спершу був гарнізон, потім карантин, потім тиша. Військові підірвали тунелі й пішли. Нас рахувати не стали.")]); o.append(["Що далі на північ?", func(): return _root(L, n, DB.MISSIONS[L.idx].desc + " Туди ходять озброєні, а повертаються не всі.")])
		"captain":
			if not L.sm.has("ration"): o.append(["Дай набоїв (раз на вилазку)", func(): return _ration(L, n)])
		"walker":
			o.append(["Що чути на дорозі?", func(): return _rumor(L, n)])
			if not L.sm.has("walk_gift"): o.append(["Поділитися аптечкою", func(): return _gift(L, n)])
		"wolf":
			if not n.band.get("escort", false): o.append(["Найняти до кінця вилазки (400 кр)", func(): return _hire(L, n)])
			else: o.append(["Далі я сам", func(): n.band.escort = false; return node("Як знаєш. Не вмри дурнем.", [bye()])])
			o.append(["Що маєте на обмін?", func(): return {shop="trade"}]); o.append(["Мені не подобається твій тон", func(): return _threat_wolf(L, n)])
		"boss": return _boss(L, n, t)
		"captive": return node(t, [["Розрізати мотузку", func(): return _free(L, n)], ["Сиди тихо, я повернусь", func(): return {}]])
	o.append(bye()); return node(t, o)
static func _offer(L, n: Npc, k: String) -> Dictionary:
	var q: Dictionary = DB.QUESTS[k]; return node(q.ask + "\nНагорода: %s." % UI.money(q.c, q.s), [["Берусь", func(): Quest.take(k, L); return _root(L, n, "Домовились. Повертайся живим.")], ["Не зараз", func(): return _root(L, n, "Подумай. Я нікуди не дінусь.")]])
static func _heal(L, n: Npc) -> Dictionary:
	if not Game.spend(60, L): return _root(L, n, "Шістдесят кредитів. Бинти самі не ростуть.")
	L.player.hp = L.player.max_hp; Sfx.play("heal"); return _root(L, n, "Готово. Не мочи й не лізь під брутів хоча б годину.")
static func _ration(L, n: Npc) -> Dictionary: L.sm.ration = true; L.ammo_refill(2.0); Sfx.play("loot"); return _root(L, n, "Два ріжки. Рахуй кожен.")
static func _rumor(L, n: Npc) -> Dictionary:
	for k in L.poi: if not L.poi[k].seen and k != "camp": L.hud.mark(_pin(L, L.poi[k].p), L.POI[k], 240); return _root(L, n, "Проходили повз одне місце: %s. Позначу тобі на карті. Ми всередину не лізли." % L.POI[k].to_lower())
	return _root(L, n, "Ти бачив більше за нас. Це ми в тебе маємо питати.")
static func _pin(L, p: Vector3) -> Node3D: var m := Marker3D.new(); m.position = p + Vector3.UP * 2; L.add_child(m); return m
static func _gift(L, n: Npc) -> Dictionary:
	if L.player.medkits < 1: return _root(L, n, "У тебе й самого порожньо. Але дякую за думку.")
	L.player.medkits -= 1; L.sm.walk_gift = true; Game.s.rep += 1; L.gain("intel", 1); L.gain("scrap", 20); return _root(L, n, "Таке нечасто почуєш. Тримай ось це, знайшли в штабній машині. Тобі потрібніше.")
static func _hire(L, n: Npc) -> Dictionary:
	if not Game.spend(400, L): return _root(L, n, "Чотириста. У борг стріляють тільки собі в ногу.")
	n.band.escort = true; n.band.fac = "camp"; Sfx.play("radio"); return node("Гроші вперед — це по-нашому. Веди, ми прикриємо.", [bye("Рушаймо")])
static func _threat_wolf(L, n: Npc) -> Dictionary:
	return node("Обережно зі словами. Нас троє, і ми не спали дві доби.", [["Забудь. Вибачай", func(): return _root(L, n, "Проїхали.")], ["Зброю на землю!", func(): Game.s.rep -= 2; n.provoke(); L.hud.msg("ВОВКИ ТЕПЕР ВОРОГИ", Color(1, .4, .3)); return {}]])
static func _boss(L, n: Npc, t: String) -> Dictionary:
	if n.band.mood == "calm": return node("Ти заплатив — ти ходиш. Поки що.", [["Я заберу полоненого (500 кр)", func(): return _ransom(L, n)], bye()] if is_instance_valid(L.sm.get("captive")) and L.sm.captive.d.role == "captive" else [bye()])
	var c: float = .25 + .08 * Game.s.rep + .04 * L.stat.kills / 5.0
	return node(t, [["Заплатити 250 кр", func(): return _toll(L, n)], ["Я зачистив пів долини. Хочеш бути наступним?", func(): return _bluff(L, n, clampf(c, .1, .85))], ["Викупити полоненого і прохід (650 кр)", func(): return _ransom(L, n, 650)], ["Досить розмов", func(): n.provoke(); return {}]])
static func _calm(n: Npc) -> void: n.band.mood = "calm"
static func _toll(L, n: Npc) -> Dictionary:
	if not Game.spend(250, L): return _boss(L, n, "Кишені порожні? Тоді розвертайся, поки я добрий.")
	_calm(n); Sfx.play("coins"); return node("Розумний. Ходи, дивись, руками не чіпай.", [bye("Гаразд")])
static func _bluff(L, n: Npc, k: float) -> Dictionary:
	if randf() < k: _calm(n); Game.s.rep += 1; return node("...Хлопці, опустіть стволи. Цей справді ненормальний. Проходь.", [bye("Так краще")])
	n.provoke(); return node("Наступним? Ха! Валіть його!", [["До бою!", func(): return {}]])
static func _ransom(L, n: Npc, c := 500) -> Dictionary:
	if not Game.spend(c, L): return _boss(L, n, "За людину — %d. Менше не розмовляємо." % c)
	_calm(n); Sfx.play("coins"); L.sm.paid = true; return node("Забирай свого картографа. Їв за трьох, толку нуль.", [bye("Домовились")])
static func _free(L, n: Npc) -> Dictionary:
	var g: Dictionary = L.sm.get("lair", {}); if not L.sm.has("paid") and not g.is_empty() and g.mood in ["warn", "calm"] and not g.who.is_empty(): g.who[0].provoke(); L.hud.msg("МАРОДЕРИ ПОБАЧИЛИ, ЩО ТИ ЗВІЛЬНЯЄШ ПОЛОНЕНОГО", Color(1, .4, .3))
	n.d.role = "freed"; n.d.erase("talk"); n.d.anim = ""; n.d.hold = false; n.band.escort = true; n.gun.visible = true; n.d.unarmed = false; Game.s.quests["captive"] = {st="ready", n=1}; Game.save_game(); L.hud.msg("ДАНИЛО ЙДЕ З ТОБОЮ — ПОВЕРТАЙСЯ ДО ОЛЕНИ", Color(.5, 1, .6)); Sfx.play("objective", -4); return node("Олена послала? Знав, що вона не здасться. Дай ствол, я прикрию.", [bye("Тримайся поруч")])
