class_name Level extends World
## Ігровий цикл вилазки: режисер ворогів, шум, цілі, лут, події, евакуація, підсумок.
var player: Player
var hud
var stat := {kills=0, head=0, limbs=0, wounded=[], by_type={}, bonus=0, main_done=false, wave=0, time=0.0}
var idx := 0
var info: Dictionary
var steps: Array = []          ## [{text, n, need, points:[Node3D], kind, t}]
var step := 0
var bonus: Array = []
var spawns: Array = []         ## точки появи (Vector3)
var heat := 0.0                ## рівень тривоги 0..1 від шуму
var wave_t := 14.0
var calm := 0.0
var frenzy := false
var speed_k := 1.0
var dmg_k := 1.0
var hp_k := 1.0
var over := false
var ev_t := 60.0
var exit_p := Vector3.ZERO
var exit_node: Node3D
var exit_open := false
var exit_in := 0.0
var exit_kind := "heli"
var cells := {}
var boss: Zombie
var grid_t := 0.0
var start := Vector3.ZERO
var start_yaw := 0.0
var fighting := false
var pend: Array = []
var black_t := 0.0
var sm := {}                   ## довільний стан місії
var ready_ := false
var stash_done := false
var open := false              ## велика відкрита карта
var land: Outland
var poi := {}                  ## тип -> {p, r, yaw, seen}
var safe: Array = []           ## [[центр, радіус]] — безпечні табори
var poi_t := 0.0
var in_k := 0.0
var busy := false             ## катсцена або розмова
var qitems := {}
var cine_t := 3.0
var frozen: Array = []
const POI := {village="ПОКИНУТЕ СЕЛО", farm="СТАРА ФЕРМА", depot="ЗАЛІЗНИЧНИЙ СКЛАД", milbase="ВІЙСЬКОВИЙ БЛОКПОСТ", substation="ПІДСТАНЦІЯ", crash="МІСЦЕ АВАРІЇ", ruins="РУЇНИ КВАРТАЛУ", cemetery="ЦВИНТАР", gas="АЗС", bandits="ТАБІР МАРОДЕРІВ", camp="ТАБІР ВИЖИВШИХ"}

func _ready() -> void:
	idx = Game.mission; info = DB.MISSIONS[idx]; FX.setup(self); Layouts.build(self, info.id); finalize()
	for i in 2: await get_tree().physics_frame
	await bake(start)
	var k := idx; speed_k = 1.0 + k * .04; dmg_k = 1.0 + k * .10; hp_k = 1.0 + k * .12
	player = Player.new(); player.level = self; player.position = start; player.yaw = start_yaw; add_child(player); player.died.connect(_lose); player.torch.visible = dark
	hud = load("res://ui/hud.gd").new(); hud.level = self; add_child(hud)
	var i := 0; for a in Game.active_squad(): var n := Ally.new(); n.setup(self, a, i, nav_near(start + Basis(Vector3.UP, deg_to_rad(start_yaw)) * Vector3(1.6 - i * 1.6, 0, 2.0)) + Vector3.UP * .1); add_child(n); i += 1
	if Game.mode == "horde": steps = [{text="Протримайся 10 хвиль", n=0, need=10, points=[], kind="wave"}]; bonus = []; wave_t = 8
	else: _populate()
	if Game.mode != "horde": _people()
	Cfg.changed.connect(live_settings); bonus_setup(); ready_ = true; Sfx.play_music(""); hud.title(info.name, info.place); hud.refresh()
	if Game.mode == "horde": _open_exit(false)
	var bot := OS.get_cmdline_user_args().has("--bot"); Cine.on = not bot or OS.get_cmdline_user_args().has("cine")
	if info.id == "city" and Game.mode != "horde": story("intro", Scenes.intro)
	if bot: add_child(load("res://dev/bot.gd").new())

# --- люди, катсцени, відкритий світ ---
func _people() -> void:
	if open: Folk.camp(self, Transform3D(Basis(Vector3.UP, deg_to_rad(poi.camp.yaw)), poi.camp.p)); Folk.roamers(self)
	elif sm.has("camp_at"): Folk.camp(self, sm.camp_at); Folk.tunnel(self)
	Quest.place(self)
## Гру завмирає, а вогонь, світло й частинки живуть далі.
func freeze(v: bool) -> void:
	busy = v
	if v:
		player.set_meta("god0", player.god); player.god = true; player.move = Vector2.ZERO; hud._release(); hud.visible = false; player.visible = false; player.gun.visible = false; frozen = [player, hud]
		for g in ["enemy", "npc", "ally", "turret", "corpse", "shot"]: for n in get_tree().get_nodes_in_group(g): if not n in frozen: frozen.append(n)
		for n in frozen: n.process_mode = Node.PROCESS_MODE_DISABLED
	else:
		for n in frozen: if is_instance_valid(n): n.process_mode = Node.PROCESS_MODE_INHERIT
		hud.process_mode = Node.PROCESS_MODE_ALWAYS; frozen = []; player.god = player.get_meta("god0"); hud.visible = not over; player.visible = true; player.gun.visible = true; player.cam.current = true
		if not Cfg.touch and not over: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
## Катсцена, що показується один раз за проходження.
func story(id: String, fn: Callable, extra := []) -> void:
	if not Cine.on or Game.seen(id) or busy or over and not id.begins_with("fin_"): return
	Game.mark_seen(id); await Cine.run(self, func(c): await fn.callv([c, self] + extra)); if not over: Sfx.play_music("music_combat" if boss else "", -4)
func _world_tick() -> void:
	var p := player.global_position
	for k in poi:
		var q: Dictionary = poi[k]; var d: float = p.distance_to(q.p)
		if d < 92 and not q.has("live"): q.live = true; _wake(k, q)
		if d < q.r + 4 and not q.seen:
			q.seen = true; stat.places = stat.get("places", 0) + 1; hud.title(POI[k], "нове місце · +%d кр" % (40 + idx * 10)); player.loot.credits += 40 + idx * 10; Sfx.play("objective", -8); if k != "camp": Quest.event(self, "explore")
	if sm.has("lair") and not sm.lair.who.is_empty() and sm.lair.mood == "warn": _lair_tick(sm.lair, p)
	for q in safe:
		if p.distance_to(q[0]) < q[1] and sm.has("camp"): story("camp", Scenes.camp); heat = maxf(0, heat - .05)
	for z in get_tree().get_nodes_in_group("enemy"):   # далекі сплячі вороги не їдять процесор
		if z is Zombie and not z.cfg.has("boss") and open and z.global_position.distance_to(p) > 125: z.queue_free()
	for z in get_tree().get_nodes_in_group("enemy"):   # хто застряг далеко від очей — повертається в бій з іншого боку
		if not z is Zombie or z.st != "chase" or z.cfg.has("boss"): continue
		var q: Vector3 = z.get_meta("at", Vector3.INF); if q.distance_to(z.global_position) > 2.0: z.set_meta("at", z.global_position); z.set_meta("stuck", 0.0); continue
		z.set_meta("stuck", z.get_meta("stuck", 0.0) + .5)
		if z.get_meta("stuck") > 9 and z.global_position.distance_to(p) > 12 and not z.sees(player): var n := _spawn_point(18, 45); if n != Vector3.INF: z.global_position = n + Vector3.UP * .1; z.velocity = Vector3.ZERO; z.set_meta("stuck", 0.0)
	if cine_t <= 0: for z in get_tree().get_nodes_in_group("enemy"): if z is Zombie and z.kind in ["brute", "stalker"] and not Game.seen("m_" + z.kind) and z.global_position.distance_to(p) < 24 and z.st == "chase" and z.sees(player): story("m_" + z.kind, Scenes.monster, [z]); break
	if is_instance_valid(sm.get("captive")) and sm.captive.d.role == "freed" and in_safe(sm.captive.global_position, -8) and sm.captive.band.escort: var c: Npc = sm.captive; c.band.escort = false; c.d.post = c.global_position; c.d.hold = false; hud.msg("Данило вдома. Поговори з Оленою.", Color(.5, 1, .6))
func _lair_tick(l: Dictionary, p: Vector3) -> void:
	var d: float = p.distance_to(l.at)
	if d < 34 and not Game.seen("bandits"): story("bandits", Scenes.bandits)
	if d > 30: return
	l.t -= .5
	if not l.has("hail"): l.hail = true; hud.msg("БУГАЙ: Стояти! Підійди й говори, або забирайся.", Color(1, .6, .4)); hud.mark(l.who[0], "Бугай", 25)
	if l.t <= 0 or d < 5 and l.t < 14: l.who[0].provoke(); hud.msg("МАРОДЕРИ ВІДКРИЛИ ВОГОНЬ", Color(1, .35, .25))
func _wake(k: String, q: Dictionary) -> void:
	if k == "camp": return
	if k == "bandits": Folk.lair(self, q); return
	for i in randi_range(3, 5) + idx / 2: var a := randf() * TAU; var p := nav_at(q.p + Vector3(cos(a), 0, sin(a)) * randf_range(4, q.r)); if p.distance_to(q.p) < q.r + 6 and get_tree().get_nodes_in_group("enemy").size() < Cfg.max_enemies() + 6: spawn(_pick_kind(), p)
	if k in ["milbase", "crash", "ruins"] and randf() < .5 + idx * .1: spawn("brute", nav_at(q.p + Vector3(6, 0, 4)))
func _indoor(dt: float) -> void:
	if not sm.has("indoor"): return
	var k: float = move_toward(in_k, sm.indoor.call(get_viewport().get_camera_3d().global_position), dt * 1.4); if k == in_k: return
	if (k > .5) != (in_k > .5): Sfx.ambience("amb_lab" if k > .5 else "amb_forest", -3)
	in_k = k; var a: Array = sm.out; var b: Array = sm["in"]; env.ambient_light_color = a[0].lerp(b[0], k); env.ambient_light_energy = lerpf(a[1], b[1], k); env.fog_light_color = a[2].lerp(b[2], k); env.fog_density = lerpf(a[3], b[3], k); env.tonemap_exposure = lerpf(a[4], b[4], k); sun.light_energy = lerpf(a[5], b[5], k); sun.visible = k < .95
func on_human_kill(n: Npc, src) -> void:
	if src is Npc or src == null or src is Zombie: return
	stat.humans = stat.get("humans", 0) + 1; if n.band.fac == "bandit": player.loot.credits += n.cfg.reward + idx * 10; hud.kill(n); Quest.event(self, "bandit"); Game.s.rep += int(stat.humans % 4 == 0)
	else: Game.s.rep -= 1
	drop(n.global_position, "ammo" if randf() < .7 else "med")
## Рідкісний орган: рівно 5% (плюс навичка) з кожного вбитого гравцем чи загоном мутанта.
func organ_roll(z: Zombie) -> String: return organ_roll_kind(z.kind)
func organ_roll_kind(kind: String) -> String:
	if randf() >= Shop.chance(): return ""
	var T: Array = DB.ORGAN_DROP[kind]; var sum := 0; for t in T: sum += t[1]
	var r := randi() % sum; for t in T: r -= t[1]; if r < 0: return t[0]
	return T[0][0]
func drop_organ(k: String, p: Vector3) -> void:
	var o: Dictionary = DB.ORGANS[k]; var u := usable(o.prop, nav_near(p) + Vector3.UP * .04, randf() * 360, "ЗАБРАТИ: " + o.name, func(_p, me): me.visible = false; player.loot.organs[k] = player.loot.organs.get(k, 0) + 1; Sfx.play("organ"); hud.organ(k); me.queue_free(), .5, .15, false)
	var l := OmniLight3D.new(); l.light_color = Color(1, .35, .25); l.light_energy = 1.4; l.omni_range = 2.6; l.position.y = .5; u.add_child(l); hud.mark(u, o.name, 90); Sfx.play("organ", -8, .8)

func bonus_setup() -> void:
	if Game.mode == "horde": return
	bonus = [{text=info.bonus[0], n=0, need=[35, 2, 15, 1, 60][idx], key=["kill", "brute", "head", "subject_x", "kill"][idx]}, {text=info.bonus[1], n=0, need=1, key="stash"}]
func bonus_add(key: String, n := 1) -> void:
	for b in bonus: if b.key == key and b.n < b.need: b.n += n; if b.n >= b.need: stat.bonus += 1; hud.msg("ДОДАТКОВЕ ЗАВДАННЯ ВИКОНАНО", Color(1, .8, .3)); Sfx.play("objective", -4)
	hud.refresh()

# --- цілі місії ---
func add_step(text: String, points: Array, kind := "use", t := 0.0) -> void: steps.append({text=text, n=0, need=maxi(1, points.size()), points=points, kind=kind, t=t})
func progress(p: Node3D = null) -> void:
	if step >= steps.size(): return
	var s: Dictionary = steps[step]; s.n += 1; if p: s.points.erase(p)
	if s.n >= s.need:
		step += 1; Sfx.play("objective"); hud.msg("ЦІЛЬ ВИКОНАНО", Color(.5, 1, .6)); if step >= steps.size(): _main_done()
	else: Sfx.play("loot")
	hud.refresh()
	if step < steps.size() and sm.has("on%d" % step): var c: Callable = sm["on%d" % step]; sm.erase("on%d" % step); c.call()
	if step == 1 and Game.mode != "horde" and info.id in ["industrial", "metro"]: story("ev_" + info.id, {industrial=Scenes.event_industrial, metro=Scenes.event_metro}[info.id])
	if step == 2 and Game.mode != "horde" and info.id in ["city", "lab"]: story("ev_" + info.id, {city=Scenes.event_city, lab=Scenes.event_lab}[info.id])
func step_active(i: int) -> bool: return step == i
func _main_done() -> void: stat.main_done = true; hud.msg("ГОЛОВНЕ ЗАВДАННЯ ВИКОНАНО — ЕВАКУАЦІЯ ВІДКРИТА", Color(.5, 1, .6)); _open_exit(true); heat = 1.0; wave_t = 6
func _open_exit(called: bool) -> void:
	exit_open = true
	if exit_kind == "heli" and exit_node == null:
		exit_node = Mat.node("heli", Color(0, 0, 0, 0)); add_child(exit_node); exit_node.position = exit_p + Vector3(60, 75, 60); var t := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); t.tween_property(exit_node, "position", exit_p, 14.0 if called else 9.0); exit_node.rotation.y = .7; var a := AudioStreamPlayer3D.new(); a.stream = Sfx.looped("heli"); a.unit_size = 14; a.max_distance = 220; a.bus = "SFX"; exit_node.add_child(a); a.play()
		var l := SpotLight3D.new(); l.position = Vector3(0, .6, 0); l.rotation_degrees.x = -90; l.spot_range = 45; l.spot_angle = 22; l.light_energy = 9; exit_node.add_child(l)
	if called: Sfx.play("radio")

# --- режисер ---
func _populate() -> void:
	var n := int(8 + idx * 2 + Cfg.d.quality * 2); for i in n: var p := _spawn_point(18, 90); if p != Vector3.INF: spawn(_pick_kind(), p)
	for i in ([1, 1, 2, 1, 1][idx]): var p := _spawn_point(30, 90); if p != Vector3.INF and info.special != "": spawn(info.special, p)
func _pick_kind() -> String:
	var r := randf(); if stat.time > 100 and r < .05 + idx * .012 and _count("brute") < 1 + int(idx > 2): return "brute"
	if idx >= 2 and r > .94 and _count("stalker") < 2: return "stalker"
	var k: String = info.enemies[randi() % info.enemies.size()]; return "runner" if k == "stalker" and _count(k) >= 2 else k
func _count(k: String) -> int:
	var n := 0; for z in get_tree().get_nodes_in_group("enemy"): n += int(z.kind == k)
	return n
func spawn(k: String, p: Vector3, hunt := false) -> Zombie:
	var z := Zombie.new(); z.setup(self, k, p + Vector3.UP * .1, hp_k); add_child(z)
	if hunt: z.alert = 60; z.target = player; z.st = "chase"
	if DB.ENEMIES[k].has("boss"): boss = z; z.target = player; hud.boss(z); Sfx.play_music("music_combat", -4)
	return z
func _spawn_point(mn := 22.0, mx := 60.0) -> Vector3:
	var pp := player.global_position if player else start; var sp := get_world_3d().direct_space_state; var best := Vector3.INF; var pool := spawns.filter(func(q): return q.distance_to(pp) < mx + 8) if open else spawns
	for i in 14:
		var c: Vector3 = pool[randi() % pool.size()] if not pool.is_empty() else pp + Vector3(randf_range(-mx, mx), 0, randf_range(-mx, mx)) * (.7 if open else 0.0); var p := nav_near(c + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5))); var d := p.distance_to(pp)
		if d < mn or d > mx or p.y - ground(p) > 1.6 or in_safe(p, 10): continue
		if sp.intersect_ray(PhysicsRayQueryParameters3D.create(pp + Vector3.UP * 1.6, p + Vector3.UP * 1.4, 1)).is_empty() and (d < 55 and not dark or d < 30): continue
		if best == Vector3.INF or d < best.distance_to(pp): best = p
	return best
func ground(p: Vector3) -> float: return land.h(p.x, p.z) if land else 0.0
func in_safe(p: Vector3, m := 0.0) -> bool: return safe.any(func(q): return q[0].distance_to(p) < q[1] + m)
func summon(_p: Vector3, n: int, kinds: Array) -> void: for i in n: pend.append(kinds[randi() % kinds.size()])
func horde(n: int, txt := "") -> void:
	if txt != "": hud.msg(txt, Color(1, .35, .25))
	for i in n: pend.append(_pick_kind())
	frenzy = true; calm = 25; Sfx.play_music("music_combat", -7)
func _director(dt: float) -> void:
	var alive := get_tree().get_nodes_in_group("enemy").size(); heat = maxf(0, heat - dt * .018); wave_t -= dt; calm -= dt; if calm < 0 and frenzy: frenzy = false; if boss == null: Sfx.play_music("")
	if Game.mode == "horde": _horde_mode(alive)
	elif wave_t <= 0:
		wave_t = lerpf(26, 11, heat) * (1.7 if open and heat < .3 else 1.0) * (1.0 - idx * .06); if alive < Cfg.max_enemies() * lerpf(.45, 1, heat): for i in int(lerpf(1, 5, heat)) + int(idx * .5): pend.append(_pick_kind())
	grid_t -= dt; if in_safe(player.global_position): pend = []; return
	if not pend.is_empty() and grid_t <= 0 and alive < Cfg.max_enemies(): 
		grid_t = .35; var p := _spawn_point()
		if p == Vector3.INF: p = _spawn_point(14, 200)
		if p != Vector3.INF: spawn(pend.pop_front(), p, frenzy or heat > .6 or Game.mode == "horde")
func _horde_mode(alive: int) -> void:
	if fighting:
		if alive + pend.size() > 0: return
		fighting = false; wave_t = 12; steps[0].n = stat.wave; Sfx.play("objective"); player.loot.credits += 60 + 25 * stat.wave
		for s in player.gun.slots: s.reserve = mini(s.reserve + s.def.mag * 2, s.def.reserve)
		player.gun.ammo_changed.emit(); hud.refresh()
		if stat.wave >= 10: stat.main_done = true; _finish(true); return
		hud.msg("ХВИЛЮ %d ВІДБИТО · перепочинок 12 с" % stat.wave, Color(.5, 1, .6)); return
	if wave_t > 0: return
	fighting = true; stat.wave += 1; hud.title("ХВИЛЯ %d" % stat.wave, "вони вже близько"); Sfx.play("siren", -12); frenzy = true; calm = 999; Sfx.play_music("music_combat", -7); hp_k = 1.0 + stat.wave * .05
	for i in 5 + stat.wave * 3: pend.append("infected" if randf() < maxf(.3, .9 - stat.wave * .08) else ("runner" if randf() < .85 or stat.wave < 6 else "stalker"))
	if stat.wave % 3 == 0:
		for i in stat.wave / 3: pend.append("brute")
	if stat.wave == 10: pend.append("titan")
func noise(p: Vector3, r: float, soft := false) -> void:
	for z in get_tree().get_nodes_in_group("enemy"): if z.global_position.distance_to(p) < r * z.cfg.hear * (.75 if absf(z.global_position.y - p.y) > 3 else 1.0): z.hear(p, not soft)
	if not soft: heat = minf(1, heat + r * .00007)
func near(z) -> Array:
	var c := Vector2i(floori(z.global_position.x / 3), floori(z.global_position.z / 3)); var out := []
	for i in range(-1, 2): for j in range(-1, 2): for o in cells.get(c + Vector2i(i, j), []): if o != z and is_instance_valid(o): out.append(o)
	return out

# --- бій ---
func shoot(o: Vector3, dir: Vector3, wd: Dictionary, src, muzzle: Vector3) -> void:
	var mx := 200.0; var sp := get_world_3d().direct_space_state; var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + dir * mx, 1)); var end: Vector3 = r.position if r else o + dir * mx; var L := o.distance_to(end); var hits := []
	for z in get_tree().get_nodes_in_group("enemy"): var h = z.ray_test(o, dir, L); if not h.is_empty(): hits.append([h[0], h[1], h[2], z])
	hits.sort_custom(func(a, b): return a[0] < b[0]); var n: int = wd.get("pierce", 1); var dm := 1.0; var stop := end
	for h in hits:
		if n <= 0: break
		n -= 1; var f := clampf(1.25 - h[0] / (wd.range * 1.6), .3, 1.0); var res: Dictionary = h[3].take_hit(wd.dmg * dm * f, h[2], dir, h[1], src); dm *= .7; stop = h[2]
		if src == player and not res.is_empty(): hud.hit(res); stat.head += int(res.head and res.kill); stat.limbs += int(res.get("limb", false)); if res.head and res.kill: bonus_add("head")
	if n > 0 and r: var sm_ := str(r.normal); FX.impact(r.position, r.normal, "metal" if sm_.hash() % 4 == 0 else "stone")
	else: end = stop
	if muzzle != Vector3.INF: FX.tracer(muzzle, end)
func explode(p: Vector3, r: float, dmg: float, src) -> void:
	FX.explosion(p, r); noise(p, 75); heat = minf(1, heat + .08); player.shake(clampf(1.4 - player.global_position.distance_to(p) / 22, 0, 1))
	for z in get_tree().get_nodes_in_group("enemy"):
		var c = z.global_position + Vector3.UP * z.cfg.scale; var d = c.distance_to(p); if d > r + z.cfg.radius: continue
		var dir = (c - p).normalized(); var k := 1 - clampf(d / r, 0, 1) * .75; if d < r * .5 and z.kind != "titan": z.take_hit(dmg * k * .5, c, dir, ["leg_l", "leg_r", "arm_l", "arm_r"][randi() % 4], src)
		if z.st != "dead": var res = z.take_hit(dmg * k, c, dir, "torso", src); if src == player: hud.hit(res)
	for n in get_tree().get_nodes_in_group("friend"): var d: float = n.global_position.distance_to(p); if d < r * .7 and not n.dead: n.damage(70 * (1 - d / r), p)
func projectile(k: String, p: Vector3, t: Node3D, dmg: float, off := 0.0) -> void:
	var q := Projectile.new(); q.kind = k; q.level = self; q.dmg = dmg; q.tgt = t; q.position = p; var to := t.global_position + Vector3.UP * 1.1 - p
	if k == "orb": q.vel = to.normalized().rotated(Vector3.UP, off) * 11
	else: var T := clampf(to.length() / 19, .5, 2.2); q.vel = to / T + Vector3.UP * 6.5 * T
	add_child(q)
func on_kill(z: Zombie, _hs: bool, src = null) -> void:
	if src is Npc and not src.band.get("escort", false): return
	var og := organ_roll(z); if og != "": drop_organ(og, z.global_position)
	Quest.event(self, "kill"); if z.kind == "brute": Quest.event(self, "brute")
	stat.kills += 1; stat.by_type[z.kind] = stat.by_type.get(z.kind, 0) + 1; player.loot.credits += z.cfg.reward; bonus_add("kill"); if z.kind in ["brute", "subject_x"]: bonus_add(z.kind)
	hud.kill(z); if z == boss: boss = null; hud.boss(null); Sfx.play_music(""); player.loot.scrap += 80; if sm.has("boss"): sm.boss.call()
	if randf() < .13 or z.kind == "brute": drop(z.global_position, "ammo" if randf() < .75 else "med")
	var c := get_tree().get_nodes_in_group("corpse"); if c.size() > Cfg.max_corpses(): var o: Node3D = c[0]; o.remove_from_group("corpse"); var t := o.create_tween(); t.tween_property(o, "position:y", o.position.y - 1.2 * z.cfg.scale, 1.5); t.tween_callback(o.queue_free)
func boss_phase(z: Zombie) -> void: hud.msg("%s · ФАЗА %d" % [z.cfg.name, z.phase], Color(1, .4, .2)); player.shake(.8)
func squad_command() -> void:
	var a := get_tree().get_nodes_in_group("ally").filter(func(x): return not x.dead); if a.is_empty(): hud.msg("Загону немає — найми бійців на базі", Color(.8, .8, .8)); return
	player.cmd_i = (player.cmd_i + 1) % 3; var o: String = ["follow", "hold", "attack"][player.cmd_i]; var c := player.cam; var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c.global_position, c.global_position - c.global_basis.z * 60, 1)); var p: Vector3 = nav_near(r.position) if r else player.global_position
	for i in a.size(): a[i].order = o; a[i].post = p + Vector3((i - 1) * 1.6, 0, 0); a[i].path = []
	hud.msg("ЗАГІН: %s" % ["ЗА МНОЮ", "ТРИМАТИ ТОЧКУ", "ШТУРМ ТОЧКИ"][player.cmd_i], Color(.6, .85, 1)); a[0].say(["Йдемо за тобою.", "Тримаємо позицію.", "Штурмуємо!"][player.cmd_i])

# --- лут ---
func usable(n: String, p: Vector3, ry: float, text: String, cb: Callable, time := .35, h := .5, solid := true) -> Usable:
	var u := Usable.new(text, cb, time, h); u.position = p; u.rotation.y = deg_to_rad(ry); if n != "": u.add_child(Mat.node(n)); if solid: for q in Mat.shape(n, "box"): _col(q[0], xf(p, ry) * q[1])
	add_child(u); return u
func loot_mul() -> float: return 1.0 + .15 * Game.perk("scavenger")
func gain(k: String, n: int) -> void: n = int(n * loot_mul()); player.loot[k] += n; hud.pick({credits="кредитів", scrap="брухту", intel="розвіддані"}[k], n)
func ammo_refill(f: float) -> void:
	for s in player.gun.slots: s.reserve = mini(s.reserve + int(s.def.mag * f) + 1, s.def.reserve)
	hud.pick("набої", 0)
func crate(kind: String, p: Vector3, ry := 0.0) -> Usable:
	match kind:
		"ammo": return usable("ammobox", p, ry, "НАБОЇ", func(_p, u): u.open_lid(); Sfx.play("loot"); ammo_refill(2.5), .4, .2, false)
		"med": return usable("medcase", p, ry, "АПТЕЧКА", func(_p, u): u.open_lid(); Sfx.play("loot"); player.medkits += 1; hud.pick("аптечка", 1), .4, .2, false)
		"stash": return usable("supply", p, ry, "СХОВАНКА МАРОДЕРІВ", func(_p, u): u.open_lid(); Sfx.play("ui_buy"); gain("credits", 350 + idx * 150); gain("scrap", 40 + 15 * idx); gain("intel", 1); ammo_refill(4); player.armor = player.max_armor; stash_done = true; bonus_add("stash"), 1.4)
	return usable("supply", p, ry, "ОБШУКАТИ", func(_p, u): u.open_lid(); Sfx.play("loot"); _roll(), .9)
func _roll() -> void:
	gain("scrap", randi_range(6, 16) + idx * 3); if randf() < .7: gain("credits", randi_range(30, 90) + idx * 25)
	if randf() < .55: ammo_refill(1.5)
	if randf() < .3: player.armor = minf(player.max_armor, player.armor + 40); hud.pick("бронепластина", 1)
	if randf() < .25: player.grenades += 1; hud.pick("граната", 1)
	if randf() < .2: player.medkits += 1; hud.pick("аптечка", 1)
func drop(p: Vector3, k: String) -> void: var u := crate(k, nav_near(p) + Vector3.UP * .02, randf() * 360); var t := u.create_tween(); t.tween_interval(60); t.tween_callback(u.queue_free)

# --- події ---
func blackout(t: float) -> void:
	if power: Sfx.play("power_off", -2); hud.msg("ЖИВЛЕННЯ ВТРАЧЕНО", Color(1, .6, .3))
	power = false; black_t = t
func _events(dt: float) -> void:
	if black_t > 0: black_t -= dt; if black_t <= 0 and not sm.get("no_power", false): power = true; Sfx.play("power_on", -4)
	if Game.mode == "horde" or boss or in_safe(player.global_position, 15): return
	ev_t -= dt; if ev_t > 0: return
	ev_t = randf_range(70, 120) - idx * 6
	match randi() % 4:
		0: horde(6 + idx * 2, "ОРДА НАБЛИЖАЄТЬСЯ"); Sfx.at("infected_alert", player.global_position + Vector3(20, 0, 20), 6, .7, 120)
		1: Sfx.play("siren", -8); hud.msg("СИРЕНА! Шум збирає мутантів звідусіль", Color(1, .5, .3)); heat = 1; noise(player.global_position, 90); horde(4 + idx)
		2: blackout(randf_range(18, 30)) if lamps.size() > 3 else horde(5 + idx, "ОРДА НАБЛИЖАЄТЬСЯ")
		3: var p := _spawn_point(10, 45); if p != Vector3.INF: var u := crate("supply", p, randf() * 360); lamp(p + Vector3.UP * 1.2, Color(.3, 1, .5), -1.6, 6, true); u.text = "СКИНУТИЙ ВАНТАЖ"; hud.mark(u, "ВАНТАЖ", 60); hud.msg("Поруч виявлено скинутий вантаж", Color(.5, 1, .6)); horde(3 + idx)

func _process(dt: float) -> void:
	if not ready_ or over: return
	_indoor(dt); nav_step(); if busy: update_lamps(dt); cells.clear(); _rotor(dt); return
	cine_t -= dt; poi_t -= dt; if poi_t <= 0: poi_t = .5; _world_tick()
	stat.time += dt; update_lamps(dt); _director(dt); _events(dt); cells.clear()
	for z in get_tree().get_nodes_in_group("enemy"):
		var c := Vector2i(floori(z.global_position.x / 3), floori(z.global_position.z / 3)); if not cells.has(c): cells[c] = []
		cells[c].append(z)
	_rotor(dt)
	if step < steps.size():
		var s: Dictionary = steps[step]
		if s.kind == "hold" and not s.points.is_empty():
			if player.global_position.distance_to(s.points[0].global_position) < 13: s.t -= dt; hud.obj_t = s.t; if s.t <= 0: hud.obj_t = -1; progress(s.points[0])
	if exit_open:
		var near_ := player.global_position.distance_to(exit_p) < 5.5 and (exit_node == null or exit_node.position.distance_to(exit_p) < 1.0); exit_in = exit_in + dt if near_ else maxf(0, exit_in - dt * 2); hud.exit_k = exit_in / 5.0; if exit_in >= 5.0: _finish(true)
func _rotor(dt: float) -> void: if exit_node and exit_kind == "heli": exit_node.get_node("Rotor").rotation.y += dt * 22
## Гравець сам вирішує, коли виходити: дострокова евакуація без головної нагороди.
func early_exit() -> void: if not exit_open: hud.msg("Евакуацію викликано достроково. Нагороди за місію не буде.", Color(1, .8, .4)); _open_exit(true); heat = minf(1, heat + .4)
func _lose() -> void:
	if over: return
	over = true; Sfx.play_music(""); var t := get_tree().create_timer(2.8); await t.timeout; _done(false)
func _finish(ok: bool) -> void:
	if over: return
	over = true; player.god = true; hud.visible = false
	if ok and stat.main_done and Game.mode != "horde": await story("fin_" + info.id, Scenes.finale); player.god = true
	_done(ok)
func _done(ok: bool) -> void: Game.finish(ok, player.loot, stat); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Game.goto("res://ui/result.tscn")
func abandon() -> void: if not over: over = true; _done(false)
