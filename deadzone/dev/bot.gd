extends Node
## Автотест: --bot shots=<тека> [god] [dur=с] [mission=N] [mode=horde] [tour] [ui]. Лише для розробки.
var L
var P
var t := 0.0
var o := {}
var n := 0
var next := 0.0
var path := PackedVector3Array()
var pi_ := 0
var rp := 0.0
var last := Vector3.ZERO
var stuck := 0.0
var feat
func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args(): var q: PackedStringArray = a.split("="); o[q[0]] = q[1] if q.size() > 1 else "1"
	L = get_parent()
	if L is Level:
		P = L.player; if o.has("feat"): feat = load("res://dev/feat.gd").new(); feat.run(self, L, o.feat); set_process(false); return
		if o.has("touch"): o.tour = "1"; P.god = true; _touch(); return
		P.god = o.has("god"); P.use_touch = true; if o.has("tour"): _tour()
	else: _menu()
func shot(nm := "") -> void:
	if not o.has("shots") or DisplayServer.get_name() == "headless": return
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [o.shots, nm if nm != "" else "%s_%02d" % [L.info.id, n]], .88); n += 1
func _menu() -> void:
	var only: Array = o.get('only', 'main,play,arsenal,database,settings,base').split(',')
	if o.has("mission"): Game.mission = int(o.mission); Game.mode = o.get("mode", "raid"); await get_tree().create_timer(.3).timeout; get_tree().change_scene_to_file("res://world/level.tscn"); return
	if o.has("rich"): Game.s = Game.fresh(); Game.s.merge({credits=60000, scrap=5000, intel=9, unlocked=5}, true)
	for s in only: s = "" if s == "main" else s; L.go(s); await _w(2.2); await shot("menu_" + (s if s != "" else "main"))
	if o.has("rich"):
		L.go("base"); await _w(1.5); _press("ВИКУПИТИ БАЗУ")
		if o.has("cine"): for i in 11: await _w(1.7); await shot("base_%02d" % i)
		if o.has("cine"): print("BASE CINE ui=", L.ui.visible, " seen=", Game.seen("base")); get_tree().quit(); return
		assert(Game.s.base_owned); await _w(.6); await shot("menu_base1")
		for id in DB.BUILDING_ORDER:
			L.base_i = id; L.base_seen = true; L.open()
			for k in 3: _press("ЗБУДУВАТИ" if k == 0 else "ПОКРАЩИТИ ДО РІВНЯ %d" % (k + 1))
			print("BUILD ", id, " ", Game.b(id))
		await _w(1); await shot("menu_base3")
		if o.has("bases"):
			for id in DB.BUILDING_ORDER: L.base_i = id; L.open(); await _w(2.6); await shot("menu_b_" + id)
			L.base_seen = false; await _w(3); await shot("menu_b_all"); get_tree().quit(); return
		L.go("squad"); await _w(2); await shot("menu_hire")
		for r in 4: L.sq_i = 99; L.open(); var bs: Array = L.body.find_children("*", "Button", true, false).filter(func(b): return " кр" in b.text); bs[r].pressed.emit()
		print("SQUAD ", Game.s.squad.map(func(a): return [a.name, a.role, a.active])); L.sq_i = 1; L.open(); for b in L.body.find_children("*", "Button", true, false).filter(func(b): return " кр" in b.text): b.pressed.emit(); break
		await _w(1.5); await shot("menu_squad"); print("LVL ", Game.s.squad[1])
		L.go("arsenal"); L.gun_i = 3; L.open(); _press("КУПИТИ"); _press("ВЗЯТИ НА ВИЛАЗКУ"); await _w(1.5); await shot("menu_arsenal2"); print("GUN ", Game.s.weapons.keys(), Game.s.loadout)
		L.go("upgrades"); await _w(1.5); await shot("menu_perks"); L.body.find_children("*", "Button", true, false)[0].pressed.emit(); print("PERK ", Game.s.perks); var c: int = Game.s.credits; Game.load_game(); print("SAVE ", c == Game.s.credits, " ", Game.s.buildings)
	print("MENU OK"); get_tree().quit()
func _press(t: String) -> void:
	for b in L.ui.find_children("*", "Button", true, false): if b.text.begins_with(t) and not b.disabled and not b.is_queued_for_deletion(): b.pressed.emit(); return
	print("!! немає кнопки ", t)
func _w(s: float) -> void: await get_tree().create_timer(s).timeout
func _tour() -> void:
	P.god = true; var cams := Camera3D.new(); L.add_child(cams); cams.fov = 70; cams.far = 1500; await _w(1.0); await shot(L.info.id + "_start"); L.hud.visible = o.has("hud"); P.visible = false; cams.current = true; var i := 0
	for v in o.get("cams", "0,30,0,0,-20,0").split(";"):
		var c := Array(v.split(",")).map(func(x): return float(x)); var po: Vector3 = L.poi[o.poi].p if o.has("poi") else Vector3.ZERO; cams.position = po + Vector3(c[0], c[1], c[2]); cams.look_at(po + Vector3(c[3], c[4], c[5])); await _w(.8); await shot("%s_t%d" % [L.info.id, i]); i += 1
	if o.has("spawn"):   # стрій ворогів на огляд: spawn=x,z,yaw(куди дивиться камера)
		cams.current = false; P.cam.current = true; P.visible = true; L.hud.visible = true; var c := Array(o.spawn.split(",")).map(func(x): return float(x)); P.global_position = Vector3(c[0], .1, c[1]); P.yaw = c[2]; P.pitch = 0; var f := Basis(Vector3.UP, deg_to_rad(c[2])); var k := 0
		for q in [["runner", -1.6, 7], ["infected", .6, 6], ["brute", 3.4, 9], ["stalker", -3.6, 8], ["infected", 1.9, 5.5], ["subject_x", -5.4, 11], ["titan", 1.0, 16]]: L.spawn(q[0], P.global_position + f * Vector3(q[1], 0, -q[2]), true)
		for j in 7: P.t_fire = j in [1, 2, 3]; P.t_ads = j > 3; await _w(.5); await shot("fight_%d" % j)
	print("TOUR OK draw=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); get_tree().quit()
func _process(dt: float) -> void:
	if not L is Level or o.has("tour") or P == null or not is_instance_valid(P): return
	t += dt; next -= dt; if next <= 0: next = float(o.get("every", "6")); shot(); print("t=%d step=%d n=%s hp=%d en=%d kills=%d pos=%s fps=%d heat=%.2f mag=%d" % [t, L.step, L.steps[L.step].n if L.step < L.steps.size() else -1, P.hp, get_tree().get_nodes_in_group("enemy").size(), L.stat.kills, str(P.global_position.round()), Engine.get_frames_per_second(), L.heat, P.gun.w().mag])
	if o.has("who") and next == float(o.get("every", "6")): for z in get_tree().get_nodes_in_group("enemy"): print("    ", z.name, " ", z.kind, " ", z.st, " ", z.global_position.round(), " ", z.get_meta("stuck", -1), " hp=", int(z.hp))
	if t > float(o.get("dur", "60")) or L.over:
		print("BOT END over=", L.over, " result=", Game.last_result, " steps=", L.step, " by=", L.stat.by_type); set_process(false); if L.over: get_tree().create_timer(4.5).timeout.connect(get_tree().quit)
		else: get_tree().quit()
		return
	# ціль стрільби
	var best = null; var bd := 32.0; var e: Vector3 = P.cam.global_position; for z in get_tree().get_nodes_in_group("enemy"):
		var d: float = z.global_position.distance_to(P.global_position); if d < bd and L.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(e, z.bpos("Chest"), 1)).is_empty(): bd = d; best = z
	var g = P.gun.w(); P.t_fire = false; if g.mag == 0: P.gun.reload(); if g.reserve == 0: g.reserve = g.def.reserve
	var dest := Vector3.INF
	if L.step < L.steps.size() and not L.steps[L.step].points.is_empty(): dest = L.steps[L.step].points[0].global_position
	elif L.exit_open: dest = L.exit_p
	if Game.mode == "horde": dest = Vector3(0, 0, 20)
	P.move = Vector2.ZERO; var look := Vector3.INF
	if best: look = best.bpos("Head" if bd < 14 else "Chest"); P.t_ads = bd > 9
	else: P.t_ads = false
	if best == null or L.exit_open and bd > 1.5 or bd > 7 and L.step < L.steps.size() and L.steps[L.step].kind != "boss":
		if dest != Vector3.INF and P.global_position.distance_to(dest) > (1.7 if L.step < L.steps.size() and L.steps[L.step].kind == "use" else 3.0):
			rp -= dt; if rp <= 0 or pi_ >= path.size(): rp = 1.5; path = NavigationServer3D.map_get_path(L.get_world_3d().navigation_map, P.global_position, dest, true); pi_ = 1
			while pi_ < path.size() and Vector2(path[pi_].x - P.global_position.x, path[pi_].z - P.global_position.z).length() < .6: pi_ += 1
			var w: Vector3 = path[pi_] if pi_ < path.size() else dest; var d = (w - P.global_position); d.y = 0; d = Basis(Vector3.UP, deg_to_rad(-P.yaw)) * d.normalized(); P.move = Vector2(d.x, d.z); P.t_sprint = best == null; if best == null: look = w + Vector3.UP * 1.5
			stuck += dt; if stuck > 3:
				if P.global_position.distance_to(last) < .8: P.t_jump = true; var sq := PhysicsShapeQueryParameters3D.new(); var sh := SphereShape3D.new(); sh.radius = .6; sq.shape = sh; sq.collision_mask = 1; sq.transform.origin = P.global_position + Vector3.UP * .8; print("  біля: ", L.get_world_3d().direct_space_state.intersect_shape(sq, 6).map(func(q): return [q.collider.name, q.collider.global_position if q.collider is Node3D else null, q.shape, q.collider.shape_owner_get_shape(q.collider.shape_find_owner(q.shape), 0).get_class(), q.collider.shape_owner_get_transform(q.collider.shape_find_owner(q.shape)).origin])); print("STUCK ", P.global_position, " -> ", w, " dest ", dest, " path ", path.size())
				stuck = 0; last = P.global_position
		elif best == null and L.step < L.steps.size() and L.steps[L.step].kind == "use": look = dest + Vector3.UP * .8
	elif bd < 6: P.move = Vector2(0, .7)
	if look != Vector3.INF:
		var v := look - e; var ty := rad_to_deg(atan2(-v.x, -v.z)); var tp := rad_to_deg(atan2(v.y, Vector2(v.x, v.z).length())); P.yaw += wrapf(ty - P.yaw, -180, 180) * minf(1, dt * 12); P.pitch = lerpf(P.pitch, tp, minf(1, dt * 12)); if best and absf(wrapf(ty - P.yaw, -180, 180)) < 3: P.t_fire = P.gun.w().def.auto or fmod(t, .25) < .12
	P.set_meta("t_use", P.focus != null and not P.focus is Npc and (best == null or bd > 8)); if P.hp < P.max_hp * .5: P.heal()

## Перевірка сенсорного керування справжніми подіями дотику.
func _ev(i: int, p: Vector2, on: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = p * L.hud.S; e.pressed = on; L.get_viewport().push_input(e, true)
func _drag(i: int, p: Vector2, r: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = i; e.position = p * L.hud.S; e.relative = r * L.hud.S; L.get_viewport().push_input(e, true)
func _ok(n: String, v: bool) -> void: print("TOUCH ", "OK   " if v else "FAIL ", n)
func _touch() -> void:
	await _w(1.0); var h = L.hud; var b: Dictionary = h.btn; var a: Vector3 = P.global_position; var yaw: float = P.yaw; var g = P.gun.w(); var mag: int = g.mag
	_ev(0, Vector2(180, h.H - 150), true); _drag(0, Vector2(180, h.H - 230), Vector2(0, -80)); await _w(1.0); _ok("джойстик веде вперед", P.global_position.distance_to(a) > 1)
	_ev(1, b.fire[0], true); _drag(1, b.fire[0] + Vector2(40, 0), Vector2(40, 0)); a = P.global_position; await _w(.6)
	_ok("вогонь одночасно з рухом", g.mag < mag and P.global_position.distance_to(a) > .3); _ok("огляд пальцем на кнопці вогню", absf(P.yaw - yaw) > 1); _ev(1, b.fire[0], false); await _w(.2); mag = g.mag; await _w(.4); _ok("відпустив - не стріляє", g.mag == mag); _ev(0, Vector2(180, h.H - 230), false)
	_ev(2, b.ads[0], true); _ev(2, b.ads[0], false); await _w(.6); _ok("приціл", P.gun.ads > .8); _ev(2, b.ads[0], true); _ev(2, b.ads[0], false); await _w(.5); _ok("приціл вимкнено", P.gun.ads < .2)
	_ev(2, b.reload[0], true); _ev(2, b.reload[0], false); await _w(.3); _ok("перезарядка почалась", P.gun.state == "reload"); await _w(4.0); _ok("магазин повний", g.mag >= g.def.mag)
	_ev(2, b.crouch[0], true); _ev(2, b.crouch[0], false); await _w(.5); _ok("присів", P.t_crouch); _ev(2, b.jump[0], true); _ev(2, b.jump[0], false); await _w(.8); _ev(2, b.jump[0], true); var top := 0.0; var y0: float = P.global_position.y
	for i in 20: await get_tree().physics_frame; top = maxf(top, P.global_position.y - y0)
	_ev(2, b.jump[0], false); _ok("стрибок", top > .2); var n0: int = P.grenades; _ev(2, b.grenade[0], true); _ev(2, b.grenade[0], false); await _w(1.5); _ok("граната", P.grenades == n0 - 1)
	var cur: int = P.gun.cur; _ev(2, b.swap[0], true); _ev(2, b.swap[0], false); await _w(1.2); _ok("зміна зброї", P.gun.cur != cur)
	_ev(2, b.light[0], true); _ev(2, b.light[0], false); await _w(.2); _ok("ліхтар", P.torch.visible != L.dark); _ev(2, b.pause[0], true); await _w(.3); _ok("пауза", h.paused and get_tree().paused); h.toggle_pause(); await _w(.3); _ok("продовжити", not get_tree().paused); print("TOUCH END"); get_tree().quit()
