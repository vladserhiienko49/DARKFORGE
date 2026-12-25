class_name Zombie extends CharacterBody3D
## Один скрипт на всі шість класів: спільний мозок + особлива поведінка за kind.
signal killed(z)
var level
var kind := "infected"
var cfg: Dictionary
var hp := 100.0
var max_hp := 100.0
var sk: Skeleton3D
var ap: AnimationPlayer
var model: Node3D
var bi := {}
var meshes: Array = []
var st := "idle"            ## idle wander search chase attack special stun dead
var tm := 0.0
var target: Node3D
var goal := Vector3.ZERO
var path: PackedVector3Array = []
var pi_ := 0
var repath := 0.0
var think := 0.0
var alert := 0.0
var spd := 0.0
var limb := {}
var crawl := false
var no_arms := 0
var did := false
var special := ""
var scd := 3.0
var svec := Vector3.ZERO
var phase := 1
var cloak := 0.0
var cloaked := false
var mats: Array = []
var aim_t := 0.0
var frame := 0
var acc := 0.0
var talk := 0.0
var stuck := 0.0
var lastp := Vector3.ZERO
var regen := 0.0
var col: CollisionShape3D
var strafe := 0.0
var atk := "attack1"
var use_far := false
const LIMBS := {arm_l=["UpperArmL", "HandL", .085], arm_r=["UpperArmR", "HandR", .085], leg_l=["UpperLegL", "FootL", .11], leg_r=["UpperLegR", "FootR", .11]}

func setup(l, k: String, pos: Vector3, hpk := 1.0) -> void:
	level = l; kind = k; cfg = DB.ENEMIES[k]; max_hp = cfg.hp * hpk; hp = max_hp; position = pos
func _ready() -> void:
	add_to_group("enemy"); collision_layer = 4; collision_mask = 1; floor_snap_length = .4; floor_max_angle = deg_to_rad(55)
	var mn: String = cfg.models[randi() % cfg.models.size()]; model = load("res://assets/characters/%s.glb" % mn).instantiate(); add_child(model); Mat.apply(model)
	if kind == "infected": model.scale = Vector3.ONE * randf_range(.94, 1.06)
	sk = model.find_children("*", "Skeleton3D", true, false)[0]; ap = model.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for i in sk.get_bone_count(): bi[sk.get_bone_name(i)] = i
	for n in ["idle", "walk", "walk2", "run", "crawl"]: if ap.has_animation(n): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	meshes = model.find_children("*", "MeshInstance3D", true, false); for m in meshes: m.visibility_range_end = Cfg.view_dist(); m.extra_cull_margin = 1.0; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if Cfg.d.quality > 0 or cfg.has("boss") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	col = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = cfg.radius; c.height = maxf(1.75 * cfg.scale, cfg.radius * 2.1); col.shape = c; col.position.y = c.height * .5; add_child(col)
	hp = max_hp; for k in LIMBS: limb[k] = max_hp * (.36 if "arm" in k else .42)
	rotation.y = randf() * TAU; talk = randf_range(1, 9); think = randf() * .3; strafe = randf() * TAU; ap.play("idle"); ap.advance(randf() * 2)
	if kind == "stalker":
		for m: MeshInstance3D in meshes: for i in m.mesh.get_surface_count(): var q: StandardMaterial3D = m.mesh.surface_get_material(i).duplicate(); m.set_surface_override_material(i, q); mats.append(q)
	if cfg.has("boss"): st = "chase"
	elif randf() < .5: st = "wander"

# --- прийом куль ---
func bpos(b: String) -> Vector3: return sk.global_transform * sk.get_bone_global_pose(bi[b]).origin
static func seg_ray(o: Vector3, d: Vector3, a: Vector3, b: Vector3, r: float) -> float:
	var u := b - a; var w := o - a; var A := 1.0; var B := d.dot(u); var C := u.dot(u); var D := d.dot(w); var E := u.dot(w); var den := A * C - B * B
	var s := (B * E - C * D) / den if den > .0001 else 0.0; var t := clampf((E + s * B) / C, 0, 1); s = maxf(0, (a + u * t - o).dot(d)); var g := (o + d * s).distance_to(a + u * t); return s - sqrt(r * r - g * g) if g < r else -1.0
func ray_test(o: Vector3, d: Vector3, maxd: float) -> Array:
	var c = global_position + Vector3.UP * .9 * cfg.scale; var q = (c - o).dot(d); if q < -1.5 or q > maxd + 2 or (o + d * q).distance_to(c) > 1.7 * cfg.scale: return []
	var s: float = cfg.scale; var best := maxd; var part := ""; var h := bpos("Head"); var n := bpos("Neck")
	var tests := [["head", h + (h - n).normalized() * .02 * s, h + (h - n).normalized() * .13 * s, .125 * s], ["torso", bpos("Hips"), bpos("Neck"), .20 * s * (1.35 if kind in ["brute", "titan"] else 1.0)]]
	for k in LIMBS: if limb[k] > 0: var e: Array = LIMBS[k]; tests.append([k, bpos(e[0]), bpos(e[1]), e[2] * s * (1.4 if kind in ["brute", "titan"] else 1.1)])
	if kind == "titan": var ch := bpos("Chest") + global_basis.z * .42 * s * .5; tests.append(["core", ch, ch + Vector3.UP * .1, .17 * s])
	if kind == "subject_x": var bk := bpos("Chest") - global_basis.z * .16 * s; tests.append(["core", bk, bk + Vector3.UP * .2, .13 * s])
	for t in tests:
		var r := seg_ray(o, d, t[1], t[2], t[3]); if r >= 0 and (r < best or (t[0] in ["head", "core"] and r < best + .15)): best = r; part = t[0]
	return [best, part, o + d * best] if part != "" else []

func take_hit(dmg: float, pos: Vector3, dir: Vector3, part: String, src, melee := false) -> Dictionary:
	if st == "dead": return {}
	var mul := 1.0
	match part:
		"head": mul = 4.0 if not cfg.has("boss") else 1.6
		"core": mul = 3.0; regen = -6.0
		"torso": mul = .45 if kind == "titan" else 1.0
		_: mul = .6 if kind != "titan" else .4
	var a := dmg * mul; hp -= a; alert = 30; cloaked = false; regen = minf(regen, -2.5); FX.blood(pos, dir, a > max_hp * .4); Sfx.rnd("hit_flesh", 3, pos, -4)
	if src is Node3D and (target == null or randf() < .3) and is_instance_valid(src): target = src; if st in ["idle", "wander", "search"]: st = "chase"
	var lost := false
	if limb.has(part) and limb[part] > 0:
		limb[part] -= dmg
		if limb[part] <= 0 and kind != "titan": lost = true; _dismember(part, dir)
	if hp <= 0:
		var hs := part == "head"; if hs and kind in ["infected", "runner"] and dmg * mul > max_hp * .9 and Cfg.d.blood: _hide_bone("Head"); FX.blood(pos, Vector3.UP, true); Sfx.at("headshot", pos)
		die(dir, src, hs); return {kill=true, head=hs, limb=lost}
	if cfg.has("boss"): _phase()
	elif st != "special" or kind != "brute":
		var th := max_hp * (.10 if kind != "brute" else .22)
		if a > th and st not in ["stun"] and (kind != "brute" or randf() < .5): _anim("hit", .05); st = "stun"; tm = .38; Sfx.at(cfg.voice + "_pain", pos, -4, randf_range(.92, 1.08))
	return {kill=false, head=part == "head", core=part == "core", limb=lost}

func _hide_bone(b: String) -> void: sk.set_bone_pose_scale(bi[b], Vector3.ONE * .001)
func _dismember(k: String, dir: Vector3) -> void:
	var b: String = LIMBS[k][0].replace("Upper", "Lower") if randf() < .6 else LIMBS[k][0]; var xf := sk.global_transform * sk.get_bone_global_pose(bi[b])
	FX.gib(sk, b, xf, dir * 4 + Vector3(randf_range(-1, 1), 3, randf_range(-1, 1))); _hide_bone(b); FX.blood(xf.origin, dir, true); Sfx.at("dismember", xf.origin, 0, randf_range(.9, 1.1)); hp -= max_hp * .15
	if "leg" in k and not crawl: crawl = true; (col.shape as CapsuleShape3D).height = cfg.radius * 2.1; col.position.y = cfg.radius * 1.05; if st in ["attack", "special"]: st = "chase"
	if "arm" in k: no_arms += 1

func die(dir: Vector3, _src, hs := false) -> void:
	st = "dead"; remove_from_group("enemy"); add_to_group("corpse"); collision_layer = 0; collision_mask = 1; col.set_deferred("disabled", true); cloaked = false; _cloak(1.0); special = ""
	var fwd := global_basis.z.dot(dir) < 0; if not crawl: _anim("death1" if fwd else "death2", .08)
	Sfx.at(cfg.voice + "_die", global_position, 0 if cfg.has("boss") else -3, randf_range(.9, 1.1), 90 if cfg.has("boss") else 40); velocity = dir * 1.5; tm = 0; level.on_kill(self, hs, _src); killed.emit(self)
	var tw := create_tween(); tw.tween_interval(.9); tw.tween_callback(func(): FX.decal("blood%d" % (randi() % 3), global_position + Vector3.UP * .1, Vector3.UP, randf_range(1.1, 1.8) * cfg.scale, .5))
func hear(p: Vector3, loud: bool) -> void:
	if st in ["idle", "wander", "search"]: goal = p + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)); st = "search"; alert = 14 if loud else 7; path = []; repath = 0; if randf() < .25: say("alert")
func say(w: String) -> void: Sfx.at("%s_%s" % [cfg.voice if not (kind == "infected" and model.scene_file_path.ends_with("_b.glb")) else "infectedf", w], global_position + Vector3.UP * 1.6, 2 if cfg.has("boss") else -3, randf_range(.9, 1.1), 100 if cfg.has("boss") else 38)

# --- мозок ---
func sees(n: Node3D) -> bool:
	if n == null or not is_instance_valid(n) or n.dead: return false
	var d := global_position.distance_to(n.global_position); var s: float = cfg.sight * (.75 if level.dark else 1.0); if n is Player: s *= (1.0 - .45 * n.crouch) * (1.35 if n.torch.visible and level.dark else 1.0) * (1 - .1 * Game.perk("silent"))
	if d > s: return false
	if st in ["idle", "wander", "search"] and d > 4 and global_basis.z.dot((n.global_position - global_position).normalized()) < .05: return false
	var a := global_position + Vector3.UP * 1.5 * minf(cfg.scale, 1.5); return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, n.global_position + Vector3.UP * 1.2, 1)).is_empty()
func _think() -> void:
	var best: Node3D = null; var bd := 1e9
	for n in get_tree().get_nodes_in_group("prey"):
		if n.dead or n is Npc and n != target and (global_position.distance_to(n.global_position) > cfg.sight or cfg.has("boss")): continue
		var d := global_position.distance_to(n.global_position) * (1.0 if n is Player else 1.25) * (.7 if n == target else 1.0); if d < bd and (sees(n) or (alert > 0 and n == target) or cfg.has("boss") or level.frenzy and not n is Npc): bd = d; best = n
	if best:
		if st in ["idle", "wander", "search"]: st = "chase"; say("alert"); if kind != "stalker": level.noise(global_position, 11, true); if kind in ["runner", "brute"] and bd > 8 and not crawl and randf() < .6: _anim("roar", .15); st = "stun"; tm = 1.2
		target = best; if sees(best): alert = 9
	elif alert <= 0: target = null; if st == "chase": st = "search"; alert = 8; goal = goal if goal != Vector3.ZERO else global_position
	if st in ["idle", "wander"] and randf() < .06: st = "wander" if st == "idle" else "idle"; goal = level.nav_near(global_position + Vector3(randf_range(-9, 9), 0, randf_range(-9, 9))); path = []

func _physics_process(dt: float) -> void:
	frame += 1; var cam := get_viewport().get_camera_3d(); var cd: float = cam.global_position.distance_to(global_position) if cam else 0.0; var stride := 1 if cd < 22 else (2 if cd < 45 else 4); acc += dt
	if frame % stride == 0: ap.advance(acc); acc = 0.0
	if st == "dead":
		tm += dt; velocity.x *= .9; velocity.z *= .9; if tm < 1.2: velocity.y -= 14 * dt; global_position += velocity * dt * Vector3(1, 0, 1) * (1 if not test_move(global_transform, velocity * dt * Vector3(1, 0, 1)) else 0)
		return
	tm -= dt; scd -= dt; alert -= dt; think -= dt; talk -= dt; repath -= dt
	if think <= 0: think = randf_range(.22, .4); _think()
	if talk <= 0: talk = randf_range(4, 12); if not cloaked: say("idle%d" % randi_range(1, 2))
	var mv := Vector3.ZERO; var face := Vector3.ZERO; var tp := target.global_position if is_instance_valid(target) else goal; var d := global_position.distance_to(tp); var to := (tp - global_position) * Vector3(1, 0, 1); var ws: float = cfg.speed[0]; var rs: float = cfg.speed[1] * level.speed_k
	match st:
		"idle": _anim("idle")
		"wander": mv = _follow(goal, ws * .75); if mv == Vector3.ZERO: st = "idle"
		"search": mv = _follow(goal, lerpf(ws, rs, .45)); if mv == Vector3.ZERO or alert <= 0: st = "wander"
		"chase":
			if target == null or not is_instance_valid(target) or target.dead: target = null; st = "search"
			else:
				var reach: float = cfg.reach + (target.get("radius_k") if target.get("radius_k") else 0.0); face = to
				if d < reach * .92 and absf(tp.y - global_position.y) < 2.4 * cfg.scale: _start_attack()
				elif not _try_special(d, to): mv = _follow(tp, _run_speed(d, rs, to))
				if kind == "runner" and d < 18 and d > 5 and not crawl: mv = mv.rotated(Vector3.UP, sin(Time.get_ticks_msec() * .003 + strafe) * .55)
				if kind == "stalker": mv = _stalk(d, to, mv, rs)
		"attack": _attack(to, d)
		"special": mv = _special(dt, d, to)
		"stun": if tm <= 0: st = "chase" if target else "search"
	_move(dt, mv, face)
	if kind == "stalker": _cloak(lerpf(mats[0].albedo_color.a if mats[0].transparency != 0 else 1.0, .10 if cloaked else 1.0, 1 - exp(-5 * dt)))
	if kind == "subject_x": regen += dt; if regen > 0 and hp < max_hp * .9: hp += dt * max_hp * .008
	if global_position.y < -25: die(Vector3.UP, null)

func _run_speed(d: float, rs: float, _to) -> float: return rs * (.55 if no_arms > 0 and kind == "infected" else 1.0) * (1.0 if kind != "infected" or alert > 3 or d < 14 else .5)
func _move(dt: float, mv: Vector3, face: Vector3) -> void:
	if crawl and st in ["chase", "search", "wander"]: mv = mv.limit_length(1.05)
	if mv.length() > .1 and st != "special":   # м'яке розштовхування орди
		for o in level.near(self): var q: Vector3 = (global_position - o.global_position) * Vector3(1, 0, 1); var l := q.length(); var r: float = cfg.radius + o.cfg.radius + .25; if l < r and l > .01: mv += q / l * (r - l) * 5
	var h := Vector3(velocity.x, 0, velocity.z).lerp(mv, 1 - exp(-7 * dt)); velocity.x = h.x; velocity.z = h.z; velocity.y = 0.0 if is_on_floor() and velocity.y <= 0 else velocity.y - 18 * dt
	var f := mv if mv.length() > .3 else face; if f.length() > .05 and st != "stun": rotation.y = lerp_angle(rotation.y, atan2(f.x, f.z), 1 - exp(-(7.0 if kind != "titan" else 3.2) * dt))
	if is_on_wall(): World.step_up(self, dt)
	move_and_slide(); spd = Vector2(velocity.x, velocity.z).length()
	if st in ["chase", "search", "wander"]:
		if crawl: _anim("crawl", .25, clampf(spd * 1.1, .5, 1.6) if spd > .15 else .2)
		elif spd < .2: _anim("idle", .25)
		elif spd < (cfg.speed[0] + cfg.speed[1]) * .42 or kind == "brute" and spd < 3: _anim("walk" if hash(name) % 2 == 0 or not ap.has_animation("walk2") else "walk2", .25, clampf(spd / cfg.anim[0], .5, 1.8))
		else: _anim("run", .2, clampf(spd / cfg.anim[1], .6, 1.7))
		if kind in ["brute", "titan"] and spd > .5: strafe += spd * dt; if strafe > (3.2 if kind == "titan" else 1.7): strafe = 0; Sfx.rnd("step_heavy", 4, global_position, 4 if kind == "titan" else -3, 60); if kind == "titan" and level.player.global_position.distance_to(global_position) < 20: level.player.shake(.22)
		if global_position.distance_to(lastp) < .3 * dt * 60 * .02 and mv.length() > .5: stuck += dt
		else: stuck = maxf(0, stuck - dt * 2); 
		if stuck > 1.2: stuck = 0; path = []; repath = 0; velocity.y = 3.2; velocity += global_basis.x * randf_range(-3, 3)
		lastp = global_position
func _anim(n: String, blend := .15, speed := 1.0) -> void:
	if ap.current_animation != n or (not ap.is_playing() and st != "dead"): ap.play(n, blend)
	ap.speed_scale = speed
func _follow(p: Vector3, s: float) -> Vector3:
	if repath <= 0 or path.is_empty(): repath = randf_range(.35, .7) * (1.0 if global_position.distance_to(p) < 25 else 2.0); path = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, p, true); pi_ = 1
	while pi_ < path.size() and Vector2(path[pi_].x - global_position.x, path[pi_].z - global_position.z).length() < .45: pi_ += 1
	if pi_ >= path.size(): var q := (p - global_position) * Vector3(1, 0, 1); return q.normalized() * s if q.length() > .8 and q.length() < 5 else Vector3.ZERO
	return ((path[pi_] - global_position) * Vector3(1, 0, 1)).normalized() * s

# --- атаки ---
func _start_attack() -> void:
	st = "attack"; did = false; atk = "attack1" if randf() < .55 else "attack2"; if kind in ["runner", "stalker"]: atk = "attack1"
	var L := ap.get_animation(atk).length; if crawl: _anim("crawl", .1, 1.6); L = .9; atk = ""
	else: _anim(atk, .1, 1.25 if phase == 3 else 1.0); L /= ap.speed_scale
	tm = L; set_meta("L", L); say("attack")
func _attack(to: Vector3, d: float) -> void:
	var L: float = get_meta("L"); var u := 1 - tm / L; if u < cfg.hit: rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), .12)
	if not did and u >= cfg.hit:
		did = true
		if kind in ["brute", "titan"] and atk == "attack1": _slam(cfg.reach * 1.25, cfg.dmg)
		elif is_instance_valid(target) and not target.dead and d < cfg.reach * 1.25 and global_basis.z.dot(to.normalized()) > .3: target.damage(cfg.dmg * level.dmg_k * maxf(.35, 1 - .4 * no_arms), global_position, self); if kind in ["brute", "titan", "subject_x"]: target.push(to.normalized() * 9 + Vector3.UP * 3)
	if tm <= 0:
		st = "chase"; if kind == "stalker": cloaked = true; special = "flee"; st = "special"; tm = 2.6; svec = level.nav_near(global_position - to.normalized().rotated(Vector3.UP, randf_range(-.9, .9)) * 14)
		else: st = "stun"; tm = cfg.cd * (.5 if phase == 3 else 1.0); _anim("idle" if not crawl else "crawl", .2, 1.0 if not crawl else .1)
func _slam(r: float, dmg: float) -> void:
	var p = global_position + global_basis.z * cfg.reach * .6; FX.burst("ring", p + Vector3.UP * .15, Vector3.FORWARD, r / 7); FX.burst("debris", p, Vector3.FORWARD, .7); FX.burst("dust", p, Vector3.UP, 2.5); Sfx.rnd("step_heavy", 4, p, 8, 80); Sfx.at("hit_stone0", p, 4)
	for n in get_tree().get_nodes_in_group("prey"): var q: Vector3 = n.global_position - p; if q.length() < r and absf(q.y) < 1.4: n.damage(dmg * level.dmg_k * (1 - q.length() / r * .5), global_position, self); n.push(q.normalized() * 8 + Vector3.UP * 4)
	level.player.shake(clampf(1.3 - level.player.global_position.distance_to(p) / 18, 0, .9))
func _set_special(n: String, t: float, cdn: float, anim := "", sp := 1.0) -> bool:
	special = n; st = "special"; tm = t; scd = cdn; did = false; if anim != "": _anim(anim, .12, sp)
	return true
func _try_special(d: float, to: Vector3) -> bool:
	if scd > 0 or crawl: return false
	var clear := sees(target)
	match kind:
		"runner": if d > 4 and d < 7.5 and clear: svec = to.normalized() * 8.5 + Vector3.UP * 3.6; say("attack"); return _set_special("leap", .95, randf_range(3, 6), "attack2")
		"brute": if d > 6 and d < 22 and clear: svec = to.normalized(); say("alert"); return _set_special("charge", 2.9, randf_range(6, 9), "roar", 2.2)
		"titan":
			if d > 12 and clear and phase >= 2 and randf() < .6: return _set_special("rock", 1.9, 5.0, "attack1")
			if phase >= 2 and randf() < .35: say("alert"); return _set_special("summon", 1.9, 11.0, "roar")
			if d > 7 and d < 26 and clear and (phase == 3 or randf() < .5): svec = to.normalized(); say("alert"); return _set_special("charge", 3.2, 6.0, "roar", 1.8)
			scd = 1.5
		"subject_x":
			if d > 5 and clear and randf() < .55: return _set_special("orb", 1.0, 2.6 - phase * .4, "attack2")
			if randf() < .5 and d > 4: return _set_special("blink", .35, 2.4)
			if randf() < .4: say("alert"); return _set_special("scream", 1.9, 9.0, "roar")
			scd = .8
	return false
func _special(dt: float, d: float, to: Vector3) -> Vector3:
	match special:
		"leap":
			if not did: did = true; velocity = svec; set_meta("hit", false)
			if tm < .85 and tm > .2 and not get_meta("hit") and d < 1.7 and is_instance_valid(target): set_meta("hit", true); target.damage(cfg.dmg * 1.5 * level.dmg_k, global_position, self); target.push(to.normalized() * 4)
			if tm <= 0: st = "chase"
			return Vector3(velocity.x, 0, velocity.z) if tm > .35 else Vector3.ZERO
		"charge":
			if tm > (2.1 if kind == "brute" else 2.3): svec = to.normalized(); rotation.y = lerp_angle(rotation.y, atan2(svec.x, svec.z), .15); return Vector3.ZERO
			_anim("run", .1, 1.7); var s := 10.5 if kind == "brute" else 11.5; strafe += dt * s; if strafe > 2.4: strafe = 0; Sfx.rnd("step_heavy", 4, global_position, 5, 70); level.player.shake(.15)
			for n in get_tree().get_nodes_in_group("prey"): if not did and not n.dead and n.global_position.distance_to(global_position) < cfg.radius + 1.3: did = true; n.damage(cfg.dmg * 1.1 * level.dmg_k, global_position, self); n.push(svec * 13 + Vector3.UP * 4.5)
			if is_on_wall() and tm < (1.8 if kind == "brute" else 2.0): st = "stun"; tm = 2.2; _anim("stagger", .1, .55); FX.burst("dust", global_position + svec + Vector3.UP * 1.5, -svec, 3); Sfx.rnd("step_heavy", 4, global_position, 8, 80); level.player.shake(.35); return Vector3.ZERO
			if tm <= 0 or did and tm < 1.2: st = "chase"
			return svec * s
		"rock":
			rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), .1)
			if not did and tm < .9: did = true; level.projectile("rock", bpos("HandR"), target, 34 * level.dmg_k)
			if tm <= 0: st = "chase"
		"summon", "scream":
			if not did and tm < 1.1:
				did = true; level.player.shake(.7); level.summon(global_position, 4 if kind == "titan" else 3, ["infected", "runner"]); if kind == "subject_x": level.blackout(7.0)
			if tm <= 0: st = "chase"
		"orb":
			rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), .25); if not did and tm < .5: did = true; for i in ([1, 1, 3, 5][phase]): level.projectile("orb", bpos("HandR"), target, 20 * level.dmg_k, (i - ([1, 1, 3, 5][phase] - 1) * .5) * .16)
			if tm <= 0: st = "chase"
		"blink":
			if not did: did = true; FX.burst("plasma", global_position + Vector3.UP * 1.2, Vector3.UP, 2); FX.flash(global_position + Vector3.UP, Color(.2, .7, 1), 6, 10, .3); Sfx.at("power_on", global_position, 0, 2.2); global_position = level.nav_near(target.global_position + to.normalized().rotated(Vector3.UP, randf_range(.7, 2.2) * (1 if randf() < .5 else -1)) * randf_range(3.5, 7)) + Vector3.UP * .1; FX.burst("plasma", global_position + Vector3.UP * 1.2, Vector3.UP, 2)
			if tm <= 0: st = "chase"
		"flee":
			cloaked = true; if tm <= 0 or global_position.distance_to(svec) < 1.5: st = "chase"; scd = randf_range(1, 3)
			_anim("run", .15, 1.2); return _follow(svec, cfg.speed[1])
	return Vector3.ZERO
## Сталкер: невидимий підхід зі спини; у полі зору гравця — кружляє, а не лізе в лоб.
func _stalk(d: float, to: Vector3, mv: Vector3, rs: float) -> Vector3:
	var lit := false; if target is Player: var f: Vector3 = -target.cam.global_basis.z; var dot := f.dot((global_position + Vector3.UP - target.cam.global_position).normalized()); lit = dot > .55; if dot > .93 and d < 18 and target.torch.visible: cloaked = false; return mv
	cloaked = d > 3.6
	if lit and d > 6 and d < 24 and scd > -7: var side := to.normalized().rotated(Vector3.UP, PI * .5 * (1 if strafe > PI else -1)); return _follow(level.nav_near(global_position + side * 6 - to.normalized() * 1.5), rs * .8)
	return mv
func _cloak(a: float) -> void:
	for m: StandardMaterial3D in mats: m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if a < .97 else BaseMaterial3D.TRANSPARENCY_DISABLED; m.albedo_color.a = a; if m.emission_enabled: m.emission_energy_multiplier = 3.0 * a
func _phase() -> void:
	var p := 1 if hp > max_hp * .66 else (2 if hp > max_hp * .33 else 3)
	if p > phase: phase = p; st = "special"; special = "summon" if kind == "titan" else "scream"; did = false; tm = 1.9; scd = 2; _anim("roar", .1); say("alert"); level.boss_phase(self)
