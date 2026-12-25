extends RefCounted
## Перевірка людей, торгівлі, завдань, органів і катсцен: --bot feat=<trade|bandit|cine|metro>. Лише для розробки.
var B
var L
var P
func ok(n: String, v: bool) -> void: print("FEAT ", "OK   " if v else "FAIL ", n)
func w(s: float) -> void: await B._w(s)
func find(role: String) -> Npc:
	for n in L.get_tree().get_nodes_in_group("npc"): if n.d.get("role", "") == role: return n
	return null
func tp(p: Vector3) -> void: P.global_position = L.nav_at(p, 12) + Vector3.UP * .1; P.velocity = Vector3.ZERO
func click(t: String) -> bool:
	for b in L.find_children("*", "Button", true, false): if t in b.text and b.is_visible_in_tree() and not b.disabled and not b.is_queued_for_deletion(): b.pressed.emit(); return true
	print("  немає кнопки ", t, " є: ", L.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not b.is_queued_for_deletion()).map(func(b): return b.text)); return false
func talk(n: Npc) -> void: tp(n.global_position + n.global_basis.z * 2); await w(.2); n.use(P); await w(1.0)
func run(b, l, what: String) -> void:
	B = b; L = l; P = l.player; P.god = true; Game.s = Game.fresh(); Game.s.credits = 9000; var t0 := Time.get_ticks_msec(); while not what in ["look", "cine"] and (L.nav_busy > 0 or not L.nav_todo.is_empty()): await w(.5)
	print("NAV готова: %.1f с, гра %.1f с" % [(Time.get_ticks_msec() - t0) / 1000.0, L.stat.time]); await call(what); print("FEAT END"); L.get_tree().quit()
func trade() -> void:
	var old := {version=Game.VERSION, credits=777.0, weapons={ak74={dmg=2.0, mag=0.0, stab=0.0}}, done=["city"]}; var f := Game.fresh(); Game._merge(f, old); ok("старе збереження доповнюється новими полями", f.credits == 777 and f.organs is Dictionary and f.quests is Dictionary and f.supply.med == 0 and f.story is Array)
	for r in ["trader", "doctor", "leader", "captain", "guard", "folk", "walker", "wolf"]: ok("є " + r, find(r) != null or not L.open and r == "wolf")
	var t := find("trader"); await talk(t); ok("розмова ставить гру на паузу", L.busy and P.process_mode == Node.PROCESS_MODE_DISABLED); await B.shot("talk_trader"); click("Покажи товар"); await w(.3); await B.shot("shop_buy"); P.loot.credits = 0; var c: int = Game.s.credits; var m: int = P.medkits; click("120 кр"); ok("аптечка куплена", P.medkits == m + 1 and Game.s.credits == c - 120)
	P.gun.slots[0].mag = 0; P.gun.slots[0].reserve = 0; click("90 кр"); ok("набої поповнено", P.gun.slots[0].reserve > 0); c = Game.s.credits; var n0: int = Game.s.weapons.size()
	for id in DB.WEAPON_ORDER: if not Game.s.weapons.has(id): var pr := int(DB.WEAPONS[id].price * (1.0 if Game.tier_ok(id) else 1.35)); click("%d кр" % pr); ok("купив %s і взяв у руки" % id, Game.s.weapons.size() == n0 + 1 and Game.s.credits == c - pr and P.gun.slots.any(func(s): return s.def.id == id)); break
	Game.s.organs = {heart=1}; P.loot.organs = {eye=2}; click("ОРГАНИ"); await w(.2); await B.shot("shop_organs"); var cr: int = P.loot.credits; click("+480 кр"); ok("серце продано", P.loot.credits == cr + 480 and Game.s.organs.is_empty()); click("+220 кр"); ok("око продано", P.loot.organs.eye == 1)
	P.loot.scrap = 15; click("ПРОДАТИ"); click("+30 кр"); ok("брухт продано", P.loot.scrap == 5); click("НАЗАД"); await w(.2); click("[Завдання] Загублена"); await w(.1); click("Берусь"); ok("завдання взято", Quest.st("pack") == "active" and L.qitems.has("pack")); click("Бувай"); await w(1.2); ok("гра продовжилась", not L.busy and P.process_mode == Node.PROCESS_MODE_INHERIT and P.cam.current)
	if L.qitems.has("pack"): var u: Usable = L.qitems.pack; tp(u.global_position); u.use(P); ok("посилка: готово до здачі", Quest.st("pack") == "ready"); c = Game.s.credits; await talk(t); click("[Здати]"); ok("нагороду видано", Game.s.credits == c + 450 and Quest.st("pack") == "done" and Game.s.rep > 0); click("Бувай"); await w(1)
	var d := find("doctor"); await talk(d); await B.shot("talk_doctor"); click("[Завдання] Свіжий"); await w(.1); click("Берусь"); P.loot.organs = {eye=1}; Game.s.organs = {lungs=1}; ok("органи зараховано", Quest.ready_("organs", L)); P.hp = 40; click("Бувай"); await w(1); await talk(d); click("[Здати]"); ok("органи здано", Quest.st("organs") == "done" and Quest.organs(L) == 0); click("Підлатай"); ok("вилікувала", P.hp == P.max_hp); click("Бувай"); await w(1)
	var nn := 0
	for j in 40000: nn += int(L.organ_roll_kind("infected") != "")
	ok("органи падають із шансом %.2f%%" % (nn / 400.0), absf(nn / 400.0 - 5) < .5); Game.s.perks["organs"] = 3; nn = 0
	for j in 40000: nn += int(L.organ_roll_kind("brute") != "")
	ok("навичка +3: %.2f%%" % (nn / 400.0), absf(nn / 400.0 - 8) < .6)
	P.loot.organs = {}; L.drop_organ("gland", P.global_position + Vector3(1, 0, 0)); await w(.3); await B.shot("organ_drop"); for u in L.get_tree().get_nodes_in_group("usable"): if u is Usable and "ЗАЛОЗА" in u.use_text(): u.use(P); break
	await w(.6); ok("орган підібрано", P.loot.organs.get("gland", 0) == 1); await B.shot("organ_card"); Game.finish(true, P.loot, L.stat); ok("орган на складі після евакуації", Game.s.organs.get("gland", 0) == 1)
	var g := find("guard"); var rep0: int = Game.s.rep; g.take_hit(50, g.global_position, Vector3.FORWARD, "torso", P); ok("своїх у таборі не вбити, репутація падає", g.hp == g.max_hp and Game.s.rep < rep0)
func bandit() -> void:
	var q: Dictionary = L.poi.bandits; P.loot.credits = 0; tp(q.p + Vector3(0, 0, 60)); await w(1.2); ok("лігво заселене", L.sm.has("lair") and L.sm.lair.who.size() == 5 and is_instance_valid(L.sm.captive)); var b: Dictionary = L.sm.lair; b.t = 999.0; await w(.5); ok("спершу не стріляють", b.mood == "warn"); var z: Npc = b.who[0]; await talk(z); await B.shot("talk_boss"); P.loot.credits = 0; var c: int = Game.s.credits
	click("Заплатити"); ok("заплатив — мир", b.mood == "calm" and Game.s.credits == c - 250); click("Гаразд"); await w(1); await talk(z); click("полоненого"); ok("викуп", L.sm.has("paid")); click("Домовились"); await w(1); var k := find("captive"); await talk(k); click("Розрізати"); click("поруч"); await w(1); ok("полонений звільнений, миру не порушено", Quest.st("captive") == "ready" and b.mood == "calm" and k.band.escort)
	var a := k.global_position; tp(k.global_position + Vector3(22, 0, 0)); for i in 6: await w(1.0); print("   D ", k.global_position, " v=", k.velocity, " wall=", k.is_on_wall(), " fl=", k.is_on_floor(), " esc=", k.band, " pm=", k.process_mode, " lag=", k.lag, " fr=", k.frame, " n=", range(k.get_slide_collision_count()).map(func(q): return [k.get_slide_collision(q).get_normal(), k.get_slide_collision(q).get_position()]))
	print("  ", a, k.global_position, P.global_position, " ", k.st, " t=", k.target, " path ", k.path.size(), " ", k.pi_, " ", k.path); ok("Данило йде слідом", k.global_position.distance_to(a) > 5); tp(L.poi.camp.p + Vector3(4, 0, 4)); await w(5); ok("Данило вдома", not k.band.escort)
	tp(q.p + Vector3(4, 0, 14)); await w(.4); P.god = false; P.hp = 125; z.take_hit(10, z.global_position, Vector3.FORWARD, "torso", P); ok("постріл — бій", b.mood == "hostile" and z.is_in_group("enemy")); var h := 0.0; var t0: float = P.hp + P.armor; 
	for i in 20: await w(.5); h = maxf(h, t0 - P.hp - P.armor); if P.hp < 30: P.god = true
	ok("мародери влучають: -%d за 10 с" % h, h > 5); P.god = true; await B.shot("fight_bandits"); c = P.loot.credits
	for n in b.who.duplicate(): n.take_hit(999, n.global_position + Vector3.UP, Vector3.FORWARD, "torso", P)
	await w(1); ok("мародери переможені, кредити +%d" % (P.loot.credits - c), b.who.is_empty() and P.loot.credits > c)
	var f := find("wolf"); await talk(f); await B.shot("talk_wolf"); click("Найняти"); click("Рушаймо"); await w(1); ok("Вовки найняті", f.band.escort); a = f.global_position; tp(f.global_position + Vector3(20, 0, 0)); await w(5); ok("Вовки супроводжують", f.global_position.distance_to(P.global_position) < 14); var e = L.spawn("infected", P.global_position + Vector3(0, 0, -14), true); await w(6); ok("Вовки стріляють у мутантів", not is_instance_valid(e) or e.st == "dead" or e.hp < e.max_hp)
	await talk(f); click("не подобається"); click("Зброю"); await w(1); ok("погроза — Вовки вороги", f.band.mood == "hostile" and not f.band.escort)
	var pt: Array = L.get_tree().get_nodes_in_group("npc").filter(func(n): return n.band.id == "patrol"); ok("патруль рухається", pt.size() > 0); if pt: a = pt[0].global_position; tp(a + Vector3(60, 0, 0)); await w(5); print("  П ", pt.map(func(n): return [n.global_position, n.velocity, n.st] if is_instance_valid(n) else 0), " i=", pt[0].band.i, " ", pt[0].band.path[pt[0].band.i]); ok("патруль іде дорогою", not is_instance_valid(pt[0]) or pt[0].global_position.distance_to(a) > 1.5)
	var s: Npc = find("walker"); var z2 = L.spawn("infected", s.global_position + Vector3(3, 0, 0)); z2.alert = 60; z2.st = "chase"; tp(s.global_position + Vector3(0, 0, 25)); await w(5); ok("виживші б'ються з мутантами", not is_instance_valid(z2) or z2.st == "dead" or z2.hp < z2.max_hp or s.hp < s.max_hp)
func one(id: String, fn: Callable, ex := []) -> void:
	if B.o.has("cut") and not id in B.o.cut.split(","): return
	Cine.on = true; Game.s.story.erase(id); var t0 := Time.get_ticks_msec(); var st := [false]; var go := func(): await L.story(id, fn, ex); st[0] = true
	go.call(); var i := 0
	while not st[0] and i < 110: await w(.9); i += 1; if i % 2 == 0: await B.shot("c_%s_%02d" % [id, i])
	ok("%s дограна (%.0f с), гра відновлена" % [id, i * .9], st[0] and not L.busy); Game.s.story.erase(id); st[0] = false; go.call(); await w(1.2); var e := InputEventKey.new(); e.physical_keycode = KEY_SPACE; e.pressed = true; L.get_viewport().push_input(e); i = 0
	while not st[0] and i < 5: await w(.8); i += 1
	ok(id + " пропускається", st[0] and not L.busy and (L.over or P.cam.current)); Cine.on = false
func cine() -> void:
	Cine.on = false; var id: String = L.info.id
	match id:
		"city":
			await one("intro", Scenes.intro); tp(L.poi.camp.p + Vector3(0, 0, 24)); await w(.4); await one("camp", Scenes.camp); tp(L.poi.gas.p + Vector3(0, 0, 14)); await w(.3); var z = L.spawn("brute", P.global_position + Vector3(0, 0, -14)); await w(.5); await one("m_brute", Scenes.monster, [z]); z.queue_free(); tp(Vector3(0, 0, -36)); await one("ev_city", Scenes.event_city)
			tp(L.poi.bandits.p + Vector3(0, 0, 30)); await w(1.2); if L.sm.has("lair"): L.sm.lair.t = 999; await one("bandits", Scenes.bandits)
		"industrial": await one("ev_industrial", Scenes.event_industrial)
		"metro": tp(Vector3(0, 0, 20)); L.power = true; await one("ev_metro", Scenes.event_metro); var z = L.spawn("stalker", L.nav_near(Vector3(0, 0, 6))); await one("m_stalker", Scenes.monster, [z])
		"lab": tp(Vector3(0, 0, -22)); await one("ev_lab", Scenes.event_lab); L.sm.gate.position.y = 3.0; await one("subject_x", Scenes.subject)
		"epicenter": tp(Vector3(0, 0, 14)); await one("titan", Scenes.titan)
	if L.exit_kind == "heli" and (not B.o.has("cut") or "fin" in B.o.cut): L._open_exit(false); await w(9.3)
	if L.exit_node: L.exit_node.position = L.exit_p
	L.stat.main_done = true; tp(L.exit_p + Vector3(2, 0, 3)); await one("fin_" + id, Scenes.finale)
func look() -> void:
	for r in ["trader", "captain", "leader"]:
		await talk(find(r)); await w(.6); await B.shot("talk_" + r)
		if r == "trader": Game.s.organs = {heart=2, core=1, gland=1, brain=1}; click("Покажи товар"); await w(.3); await B.shot("shop_buy"); click("ОРГАНИ"); await w(.3); await B.shot("shop_organs"); click("НАЗАД"); await w(.2)
		click("Бувай"); await w(.9)
	var C: Vector3 = L.safe[0][0]; tp(C + Vector3(0, 0, 14)); P.yaw = 0; await w(.5); await B.shot("camp"); L.drop_organ("gland", P.global_position + Vector3(.4, 0, -2.4)); P.pitch = -30; await w(.4); await B.shot("organ_drop"); L.hud.organ("gland"); P.pitch = 0; await w(.4); await B.shot("organ_card")
	if L.poi.has("bandits"): var q: Dictionary = L.poi.bandits; tp(q.p + Vector3(0, 0, 22)); P.yaw = 0; await w(1.2); L.sm.lair.t = 999.0; await B.shot("lair"); await talk(L.sm.lair.who[0]); await w(.5); await B.shot("talk_boss"); click("Досить"); await w(1.6); await B.shot("fight")
func probe() -> void:
	var sp = L.get_world_3d().direct_space_state; var bad := 0; var tot := 0; var ex := []
	for i in range(-60, 61, 3): for j in range(-60, 61, 3):
		var r = sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(i, 30, j), Vector3(i, -20, j), 1)); if r.is_empty(): continue
		for y in [-1.0, -3.0]:
			var n: Vector3 = L.nav_near(Vector3(i, y, j)); if Vector2(n.x - i, n.z - j).length() > .3: continue
			tot += 1; var up = sp.intersect_ray(PhysicsRayQueryParameters3D.create(n + Vector3.UP * .4, n + Vector3.UP * 2.0, 1))
			var dn = sp.intersect_ray(PhysicsRayQueryParameters3D.create(n + Vector3.UP * .4, n - Vector3.UP * 1.0, 1))
			if not up.is_empty() or dn.is_empty() or n.y < -.35: bad += 1; ex.append([n, L.land.h(i, j) if L.land else 0, up.position.y if up else null, r.position.y])
	print("PROBE bad=%d/%d" % [bad, tot]); for e in ex.slice(0, 12): print("   ", e)
func gate() -> void:
	var sp = L.get_world_3d().direct_space_state
	for z in range(56, 30, -1):
		var p := Vector3(0, 0, z); var n: Vector3 = L.nav_near(p); var pa: PackedVector3Array = NavigationServer3D.map_get_path(L.get_world_3d().navigation_map, Vector3(0, 0, 60), p, true); var q := PhysicsShapeQueryParameters3D.new(); var sh := SphereShape3D.new(); sh.radius = .4; q.shape = sh; q.collision_mask = 1; q.transform.origin = p + Vector3.UP * .9
		print(z, " nav ", n.snapped(Vector3.ONE * .1), " end ", (pa[-1] if pa else Vector3.INF).snapped(Vector3.ONE * .1), " hit ", sp.intersect_shape(q, 2).size())
