class_name Ally extends CharacterBody3D
## Напарник: слідує, шукає цілі, стріляє чергами, перезаряджається, лікує/ставить турель, падає пораненим.
var level
var data: Dictionary
var cfg: Dictionary
var role := "assault"
var hp := 100.0
var max_hp := 100.0
var armor := 0.0
var dead := false              ## лежить поранений (вороги його не чіпають)
var lost := false
var bleed := 0.0
var mag := 30
var cd := 0.0
var burst := 0
var reload_t := 0.0
var skill_cd := 6.0
var order := "follow"          ## follow | hold | attack
var post := Vector3.ZERO
var target: Node3D
var think := 0.0
var path: PackedVector3Array = []
var pi_ := 0
var repath := 0.0
var slot := 0
var sk: Skeleton3D
var ap: AnimationPlayer
var bi := {}
var gun: Node3D
var muzzle: Node3D
var use_h := .4; var use_r := 2.6; var use_time := 2.5
var hit_t := 0.0
var knock := Vector3.ZERO
var step := 0.0
var dodge := 0.0
var col: CollisionShape3D
const WD := {assault=[1.0, 0], sniper=[1.0, 0]}
func setup(l, a: Dictionary, i: int, pos: Vector3) -> void:
	level = l; data = a; role = a.role; cfg = DB.ALLIES[role]; slot = i; position = pos; max_hp = cfg.hp * (1 + .10 * (a.lvl - 1)); hp = max_hp; armor = 40.0 * a.armor; mag = cfg.mag
func _ready() -> void:
	add_to_group("friend"); add_to_group("prey"); add_to_group("ally"); add_to_group("usable"); collision_layer = 8; collision_mask = 1; floor_snap_length = .4
	var m: Node3D = load("res://assets/characters/ally_%s.glb" % role).instantiate(); add_child(m); Mat.apply(m); sk = m.find_children("*", "Skeleton3D", true, false)[0]; ap = m.find_children("*", "AnimationPlayer", true, false)[0]; for i in sk.get_bone_count(): bi[sk.get_bone_name(i)] = i
	for n in ["idle", "aim", "walk", "run", "walk_aim"]: ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	for q in m.find_children("*", "MeshInstance3D", true, false): q.extra_cull_margin = 1
	col = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = .3; c.height = 1.75; col.shape = c; col.position.y = .88; add_child(col); ap.play("idle")
	gun = Ally.attach(sk, cfg.weapon); muzzle = gun.find_child("Muzzle", true, false)
static func attach(s: Skeleton3D, wid: String) -> Node3D:
	var at := BoneAttachment3D.new(); s.add_child(at); at.bone_name = "HandR"; var g: Node3D = load("res://assets/weapons/%s.glb" % wid).instantiate(); Mat.apply(g); at.add_child(g)
	var jf := s.get_bone_global_rest(s.find_bone("FingersR")).origin; var jh := s.get_bone_global_rest(s.find_bone("HandR")).origin; var hb := Basis(Quaternion((jf - jh).normalized(), Vector3(-.1, -.12, 1).normalized())); var B := hb.inverse() * Basis(Vector3.UP, PI)
	g.basis = B; g.position = (jf - jh) * .75 - B * (g.find_child("GripR", true, false) as Node3D).position; return g
func say(t: String) -> void: level.hud.msg("%s: %s" % [data.name, t], Color(.6, .85, 1)); Sfx.play("radio", -10)
func damage(a: float, _from: Vector3, _src = null) -> void:
	if dead: return
	var ab := minf(armor, a * .6); armor -= ab; hp -= (a - ab) * .75; hit_t = .4; if hp <= 0: hp = 0; dead = true; bleed = 45.0; ap.play("death", .1); col.disabled = true; say("Я поранений! Допоможіть!"); Sfx.at("player_die", global_position)
func push(v: Vector3) -> void: knock += Vector3(v.x, 0, v.z)
func can_use(_p) -> bool: return dead and not lost
func use_text() -> String: return "ПІДНЯТИ: %s" % data.name.to_upper()
func use(_p) -> void: revive(.5)
func revive(k: float) -> void: dead = false; hp = max_hp * k; col.disabled = false; ap.play("idle", .4); say("Дякую. Я в строю.")
func heal(a: float) -> void: hp = minf(max_hp, hp + a)

func _physics_process(dt: float) -> void:
	hit_t -= dt
	if dead:
		bleed -= dt; if bleed <= 0 and not lost: lost = true; level.stat.wounded.append(data.name); level.hud.msg("%s евакуйовано важкопораненим" % data.name, Color(1, .4, .3)); remove_from_group("friend"); remove_from_group("prey"); visible = false
		return
	think -= dt; cd -= dt; repath -= dt; skill_cd -= dt; dodge -= dt; var p: Player = level.player
	if think <= 0: think = randf_range(.2, .35); _pick()
	var mv := Vector3.ZERO; var dest := global_position; var pd := global_position.distance_to(p.global_position); var tight := 1.2 if order == "follow" else .8
	match order:
		"follow": var bk := Basis(Vector3.UP, deg_to_rad(p.yaw)); dest = p.global_position + bk * [Vector3(1.8, 0, 1.6), Vector3(-1.8, 0, 1.6), Vector3(0, 0, 3.2)][slot % 3]; if pd > 40: global_position = level.nav_near(p.global_position + bk * Vector3(0, 0, 4)) + Vector3.UP * .1; path = []
		"hold": dest = post
		"attack": dest = target.global_position if is_instance_valid(target) and global_position.distance_to(target.global_position) > cfg.range * .5 else (post if not is_instance_valid(target) else global_position); tight = 2.5
	if role == "medic": var w := _wounded(); if w: dest = w.global_position; tight = 1.6; if global_position.distance_to(dest) < 2.2: _treat(w, dt)
	if is_instance_valid(target) and target.st != "dead":   # відступати від близьких
		var q: Vector3 = global_position - target.global_position; if q.length() < 3.4: dest = level.nav_near(global_position + q.normalized() * 4); tight = .3
	var dd := Vector2(dest.x - global_position.x, dest.z - global_position.z).length(); var run := dd > 6 or (is_instance_valid(target) and tight < .5)
	if dd > tight: mv = _follow(dest, cfg.speed if run else 2.6)
	var fd := mv; var shooting := false
	if is_instance_valid(target) and target.st != "dead": fd = target.global_position - global_position; shooting = true
	if fd.length() > .1: rotation.y = lerp_angle(rotation.y, atan2(fd.x, fd.z), 1 - exp(-9 * dt))
	for o in get_tree().get_nodes_in_group("friend"): if o != self and o.global_position.distance_to(global_position) < .9: mv += (global_position - o.global_position) * Vector3(1, 0, 1) * 3
	velocity.x = lerpf(velocity.x, mv.x, 1 - exp(-9 * dt)) + knock.x; velocity.z = lerpf(velocity.z, mv.z, 1 - exp(-9 * dt)) + knock.z; knock = Vector3.ZERO; velocity.y = 0.0 if is_on_floor() else velocity.y - 16 * dt
	if is_on_wall(): World.step_up(self, dt)
	move_and_slide()
	var v := Vector2(velocity.x, velocity.z).length(); step += v * dt; if step > 2.1: step = 0; Sfx.rnd("step", 4, global_position, -14, 14)
	if reload_t > 0:
		reload_t -= dt; if reload_t <= 0: mag = cfg.mag; Sfx.at("mag_in", global_position, -6)
	elif mag <= 0:
		reload_t = 2.2; Sfx.at("mag_out", global_position, -6); if randf() < .3: say("Перезаряджаю!")
	elif shooting: _shoot(fd)
	if hit_t > 0: _a("hit")
	elif reload_t > 0 and v < 1: _a("reload")
	elif shooting: _a("walk_aim" if v > .4 else "aim", clampf(v / 1.5, .6, 2) if v > .4 else 1.0)
	else: _a("run" if v > 3.4 else "walk" if v > .3 else "idle", clampf(v / (4.6 if v > 3.4 else 1.5), .6, 1.6) if v > .3 else 1.0)
	_skill()
func _a(n: String, s := 1.0) -> void:
	if ap.current_animation != n: ap.play(n, .2)
	ap.speed_scale = s
func _follow(d: Vector3, s: float) -> Vector3:
	if repath <= 0 or path.is_empty(): repath = randf_range(.3, .5); path = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, d, true); pi_ = 1
	while pi_ < path.size() and Vector2(path[pi_].x - global_position.x, path[pi_].z - global_position.z).length() < .4: pi_ += 1
	return ((path[pi_] - global_position) * Vector3(1, 0, 1)).normalized() * s if pi_ < path.size() else Vector3.ZERO
func _los(z: Node3D) -> bool: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.45, z.global_position + Vector3.UP * 1.1 * z.cfg.scale, 1)).is_empty()
func _pick() -> void:
	var best: Node3D = null; var bs := 1e9
	for z in get_tree().get_nodes_in_group("enemy"):
		var d: float = global_position.distance_to(z.global_position); if d > cfg.range or (z.cloaked and d > 7) or (z.st in ["idle", "wander"] and d > 14 and order != "attack"): continue
		var s: float = d - (z.max_hp * .02 if role == "sniper" else 0.0) - (6 if z == target else 0) - (8 if z.target == level.player else 0); if s < bs and _los(z): bs = s; best = z
	if best and target == null and randf() < .15: say(["Контакт!", "Бачу ціль.", "Вогонь!", "Вони йдуть!"][randi() % 4])
	target = best
func _shoot(fd: Vector3) -> void:
	if cd > 0 or global_basis.z.dot(fd.normalized()) < .9: return
	if burst <= 0: burst = cfg.burst; cd = randf_range(.25, .6) if cfg.burst > 1 else 0.0; if cd > 0: return
	var wd: Dictionary = DB.WEAPONS[cfg.weapon].duplicate(); wd.id = cfg.weapon; wd.dmg *= cfg.dmg * (.55 + .13 * data.lvl) * (1 + .18 * data.gun); wd.ally = true; if role == "sniper" and target.cfg.hp > 500: wd.dmg *= 1 + .2 * data.skill
	burst -= 1; mag -= 1; cd = cfg.fire
	var part := "Head" if role == "sniper" or randf() < .12 + .05 * data.lvl else "Chest"; var o := muzzle.global_position; if o.distance_to(global_position) > 3: o = global_position + Vector3.UP * 1.4
	var e := global_position + Vector3.UP * 1.45; var a: float = deg_to_rad(cfg.acc) * (1 - .1 * data.lvl); var dir: Vector3 = (target.bpos(part) + Vector3.UP * (.08 if part == "Head" else 0.0) - e).normalized()
	for i in wd.pellets: level.shoot(e, (dir + Vector3(randfn(0, a), randfn(0, a), randfn(0, a)) * (.6 if wd.pellets == 1 else 1.3)).normalized(), wd, self, o)
	FX.flash(o, Color(1, .75, .42), 2.2, 7); Sfx.at("shot_" + cfg.weapon, o, -5, randf_range(.95, 1.05), 120); level.noise(global_position, 22)
func _wounded() -> Node3D:
	var b: Node3D = null; var bk := .55
	for n in get_tree().get_nodes_in_group("friend"): if n != self and global_position.distance_to(n.global_position) < 22: var k: float = -1.0 if n is Ally and n.dead and not n.lost else n.hp / n.max_hp; if k < bk and (k < 0 or skill_cd <= 0): bk = k; b = n
	return b
func _treat(w: Node3D, _dt: float) -> void:
	if skill_cd > 3: return
	if w is Ally and w.dead: w.revive(.6); skill_cd = 8
	elif skill_cd <= 0: var a = 35.0 + 10 * data.skill; (w.heal(a) if w is Ally else w.set("hp", minf(w.max_hp, w.hp + a))); Sfx.at("heal", w.global_position); say("Тримайся, підлатав."); skill_cd = 14.0 - 2 * data.skill
func _skill() -> void:
	if skill_cd > 0 or not is_instance_valid(target): return
	if role == "engineer" and get_tree().get_nodes_in_group("turret").size() < 1 + int(data.skill >= 3): var t := Turret.new(); t.level = level; t.life = 35.0 + 10 * data.skill; level.add_child(t); t.global_position = global_position + global_basis.z * .9; say("Турель на позиції!"); skill_cd = 32.0 - 3 * data.skill
	elif role == "assault":
		var n := 0; for z in get_tree().get_nodes_in_group("enemy"): if z.global_position.distance_to(target.global_position) < 5: n += 1
		var d := global_position.distance_to(target.global_position); if n >= 3 and d > 8 and d < 26 and level.player.global_position.distance_to(target.global_position) > 8: var g := Grenade.new(); level.add_child(g); g.global_position = global_position + Vector3.UP * 1.6 + global_basis.z * .5; var v := target.global_position - global_position; g.launch(v.normalized() * v.length() * .85 + Vector3.UP * 5.5, level); g.t = 1.9; say("Граната!"); skill_cd = 18.0 - 2 * data.skill
