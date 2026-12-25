class_name Quest
## Стан завдань вижилих. Зберігається в Game.s.quests: id -> {st: active|ready|done, n}.
static func st(id: String) -> String: return Game.s.quests.get(id, {}).get("st", "")
static func n(id: String) -> int: return Game.s.quests.get(id, {}).get("n", 0)
static func open_for(role: String, L) -> Array:
	return DB.QUESTS.keys().filter(func(k): return DB.QUESTS[k].from == role and st(k) == "" and can(k, L))
static func mine(role: String) -> Array: return DB.QUESTS.keys().filter(func(k): return DB.QUESTS[k].from == role and st(k) in ["active", "ready"])
static func can(k: String, L) -> bool:
	var q: Dictionary = DB.QUESTS[k]; if L == null or L.open: return not q.has("at") or L == null or q.at.any(func(a): return L.poi.has(a))
	return q.kind in ["kill", "organ", "brute"] or q.kind == "item"
static func take(k: String, L) -> void: Game.s.quests[k] = {st="active", n=0}; Game.save_game(); Sfx.play("objective", -4); L.hud.msg("НОВЕ ЗАВДАННЯ: " + DB.QUESTS[k].name.to_upper(), Color(1, .8, .4)); place(L)
static func event(L, kind: String, c := 1) -> void:
	for k in DB.QUESTS:
		var q: Dictionary = DB.QUESTS[k]; if (q.kind != kind and "item_" + k != kind) or st(k) != "active": continue
		var s: Dictionary = Game.s.quests[k]; s.n = mini(q.need, s.n + c); if s.n >= q.need: s.st = "ready"; L.hud.msg("%s: повернись до замовника" % q.name, Color(.5, 1, .6)); Sfx.play("objective", -4); Game.save_game()
static func organs(L) -> int:
	var a := 0
	for d in [Game.s.organs, L.player.loot.organs]: for k in d: a += int(d[k])
	return a
static func ready_(k: String, L) -> bool: return st(k) == "ready" or st(k) == "active" and DB.QUESTS[k].kind == "organ" and organs(L) >= DB.QUESTS[k].need
static func finish(k: String, L) -> void:
	var q: Dictionary = DB.QUESTS[k]; if q.kind == "organ":   # забираємо найдешевші
		for i in q.need: _cheapest(L)
	Game.s.quests[k] = {st="done", n=q.need}; Game.s.credits += q.c; Game.s.scrap += q.s; Game.s.rep += q.rep; Game.save_game(); Sfx.play("ui_buy"); L.hud.pick("кредитів", q.c); L.hud.pick("брухту", q.s); L.hud.msg("ЗАВДАННЯ ВИКОНАНО: " + q.name.to_upper(), Color(.5, 1, .6))
static func _cheapest(L) -> void:
	var best: Dictionary = {}; var bk := ""; for d in [L.player.loot.organs, Game.s.organs]: for o in d: if d[o] > 0 and (bk == "" or DB.ORGANS[o].price < DB.ORGANS[bk].price): bk = o; best = d
	if bk != "": best[bk] -= 1; if best[bk] <= 0: best.erase(bk)
## Предмети активних завдань з'являються на поточній карті.
static func place(L) -> void:
	for k in DB.QUESTS:
		var q: Dictionary = DB.QUESTS[k]; if q.kind != "item" or st(k) != "active" or L.qitems.has(k): continue
		var p := Vector3.INF
		var at: Array = q.at.filter(func(a): return L.poi.has(a))
		if not at.is_empty(): p = L.nav_at(L.poi[at[0]].p + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6)))
		elif not L.open:
			var far: Vector3 = L.spawns[0]
			for s in L.spawns: if s.distance_to(L.start) > far.distance_to(L.start): far = s
			p = L.nav_near(far)
		if p == Vector3.INF: continue
		var u: Usable = L.usable(q.prop, p + Vector3.UP * .02, randf() * 360, "ЗАБРАТИ: " + q.name.to_upper(), func(_p, me): me.visible = false; Sfx.play("loot"); Quest.event(L, "item_" + k), .8, .25, false); L.qitems[k] = u; L.lamp(p + Vector3.UP * .8, Color(.4, .9, 1), -1.4, 5, true)
static func lines(L) -> Array:
	var o := []; for k in DB.QUESTS:
		if not st(k) in ["active", "ready"]: continue
		var q: Dictionary = DB.QUESTS[k]; o.append(["%s: %s" % [q.name, "повернись у табір" if ready_(k, L) else q.hint + ("  %d/%d" % [n(k) if q.kind != "organ" else organs(L), q.need] if q.need > 1 else "")], ready_(k, L)])
	return o
static func marks(L) -> Array:
	var o := []; for k in DB.QUESTS:
		if ready_(k, L):
			for a in L.get_tree().get_nodes_in_group("npc"): if a.d.get("role", "") == DB.QUESTS[k].from: o.append([a.global_position + Vector3.UP * 2.2, a.d.name])
		elif st(k) == "active" and L.qitems.has(k) and is_instance_valid(L.qitems[k]) and L.qitems[k].visible: o.append([L.qitems[k].global_position + Vector3.UP * .6, DB.QUESTS[k].name])
		elif st(k) == "active" and DB.QUESTS[k].kind in ["rescue", "bandit"] and L.poi.has("bandits"): o.append([L.poi.bandits.p + Vector3.UP * 2, DB.QUESTS[k].name])
	return o
