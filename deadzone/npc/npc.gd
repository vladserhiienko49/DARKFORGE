class_name Npc extends CharacterBody3D
## Жива людина: виживший, вартовий, торговець, вільний стрілець або мародер. Власний розпорядок, розмова, бій.
## Має той самий інтерфейс, що й Zombie (cfg, st, ray_test, take_hit, hear...), тож мародер — повноцінна ціль.
var level
var d := {}                    ## {name, model, role, weapon, unarmed, post, yaw, anim, routine, keep}
var band := {}                 ## спільний стан групи {id, fac, mood, who, path, i, escort, name}
var kind := "human"
var cfg := {name="МАРОДЕР", reward=45, radius=.3, scale=1.0, hear=1.0, sight=46.0, hp=120.0, reach=1.8}
var hp := 120.0
var max_hp := 120.0
var st := "idle"               ## idle | talk | fight | dead
var dead := false
var cloaked := false
var alert := 0.0
var target: Node3D
var sk: Skeleton3D
var ap: AnimationPlayer
var gun: Node3D
var muzzle: Node3D
var bi := {}
var col: CollisionShape3D
var use_h := 1.3; var use_r := 3.0; var use_time := .15
var think := 0.0
var cd := 0.0
var burst := 0
var mag := 30
var rel := 0.0
var hit_t := 0.0
var knock := Vector3.ZERO
var path: PackedVector3Array = []
var pi_ := 0
var repath := 0.0
var ri := 0
var rt := 0.0
var goal := Vector3.ZERO
var gt := 0.0
var bark_t := 0.0
var frame := 0
var acc := 0.0
var step := 0.0
var lag := 0.0
var talked := false
const LIMBS := {arm_l=["UpperArmL", "HandL", .085], arm_r=["UpperArmR", "HandR", .085], leg_l=["UpperLegL", "FootL", .11], leg_r=["UpperLegR", "FootR", .11]}
const LOOPS := ["idle", "aim", "walk", "run", "walk_aim", "stand", "talk", "talk2", "argue", "stroll", "jog", "sit", "kneel"]
const BARK := {contact=["Контакт!", "Вогонь!", "Бачу ворога!"], bandit=["Здобич сама прийшла!", "Валіть його!", "Обходь зліва!", "Не дай йому піти!"], hurt=["Мене зачепило!", "Прикрийте!"]}

func setup(l, o: Dictionary, b: Dictionary, p: Vector3) -> Npc:
	level = l; d = o; band = b; position = p; if not b.has("who"): b.who = []
	b.who.append(self); cfg = cfg.duplicate(); cfg.name = o.get("name", "МАРОДЕР").to_upper(); max_hp = o.get("hp", 130.0) * (1 + .1 * level.idx); hp = max_hp; cfg.hp = max_hp; return self
func _ready() -> void:
	add_to_group("npc"); add_to_group("prey"); add_to_group("usable"); collision_layer = 8; collision_mask = 1; floor_snap_length = .4; floor_max_angle = deg_to_rad(55)
	var m: Node3D = load("res://assets/characters/%s.glb" % d.model).instantiate(); add_child(m); Mat.apply(m); sk = m.find_children("*", "Skeleton3D", true, false)[0]; ap = m.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for i in sk.get_bone_count(): bi[sk.get_bone_name(i)] = i
	for n in LOOPS: if ap.has_animation(n): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	for q in m.find_children("*", "MeshInstance3D", true, false): q.extra_cull_margin = 1; q.visibility_range_end = maxf(Cfg.view_dist(), 90)
	col = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = .3; c.height = 1.75; col.shape = c; col.position.y = .88; add_child(col)
	gun = Ally.attach(sk, d.get("weapon", "ak74")); muzzle = gun.find_child("Muzzle", true, false); gun.visible = not d.get("unarmed", false); rotation.y = d.get("yaw", 0.0); think = randf(); rt = randf_range(3, 9); mag = DB.WEAPONS[d.get("weapon", "ak74")].mag; ap.play(_calm()); ap.advance(randf() * 4)
	if band.fac == "bandit" and band.mood == "hostile": provoke()

# --- стосунки ---
func hostile() -> bool: return band.mood == "hostile"
## Уся група бере зброю: тепер це вороги гравця й загону.
func provoke() -> void:
	band.mood = "hostile"; band.escort = false
	for n in band.who: if is_instance_valid(n) and not n.dead and not n.d.get("keep", false): n.st = "fight"; n.alert = 20; n.gun.visible = true; n.add_to_group("enemy")
func say(t: String) -> void:
	if bark_t > 0 or global_position.distance_to(level.player.global_position) > 45: return
	bark_t = 4; level.hud.msg("%s: %s" % [d.name, t], Color(1, .6, .45) if hostile() else Color(.7, .9, .75))
func can_use(_p) -> bool: return not dead and not hostile() and st != "fight" and d.has("talk")
func use_text() -> String: return "ГОВОРИТИ: %s" % d.name.to_upper()
func use(_p) -> void: Talk.open(level, self)

# --- влучання ---
func bpos(b: String) -> Vector3: return sk.global_transform * sk.get_bone_global_pose(bi[b]).origin
func ray_test(o: Vector3, dir: Vector3, maxd: float) -> Array:
	var c := global_position + Vector3.UP * .9; var q := (c - o).dot(dir); if q < -1.5 or q > maxd + 2 or (o + dir * q).distance_to(c) > 1.6: return []
	var best := maxd; var part := ""; var h := bpos("Head"); var n := bpos("Neck"); var tests := [["head", h + (h - n).normalized() * .02, h + (h - n).normalized() * .13, .13], ["torso", bpos("Hips"), bpos("Neck"), .22]]
	for k in LIMBS: tests.append([k, bpos(LIMBS[k][0]), bpos(LIMBS[k][1]), LIMBS[k][2]])
	for t in tests: var r := Zombie.seg_ray(o, dir, t[1], t[2], t[3]); if r >= 0 and (r < best or t[0] == "head" and r < best + .15): best = r; part = t[0]
	return [best, part, o + dir * best] if part != "" else []
func take_hit(dmg: float, pos: Vector3, dir: Vector3, part: String, src, _melee := false) -> Dictionary:
	if dead: return {}
	if not hostile():
		if src != level.player: return {}
		if d.get("keep", false): level.hud.msg("%s: Ей! Опусти зброю, свої!" % d.name, Color(1, .6, .4)); Game.s.rep = maxi(-5, Game.s.rep - int(not level.sm.has("ff"))); level.sm.ff = true; return {}
		provoke(); say("Він стріляє по нас!")
	FX.blood(pos, dir, dmg > 60); Sfx.rnd("hit_flesh", 3, pos, -4); var a: float = dmg * ({head=3.6, torso=1.0}.get(part, .6)); hp -= a; hit_t = .3; alert = 20; if src is Node3D: target = src
	if hp <= 0: die(src); return {kill=true, head=part == "head", limb=false}
	if randf() < .25: say(BARK.hurt[randi() % 2])
	return {kill=false, head=part == "head", limb=false}
func damage(a: float, from: Vector3, src = null) -> void:
	if dead: return
	hp -= a * .7; hit_t = .3; FX.blood(global_position + Vector3.UP * 1.2, (global_position - from).normalized()); if src is Node3D and target == null: target = src
	if hp <= 0:
		if d.get("keep", false) or band.get("escort", false): hp = 20.0
		else: die(src)
func push(v: Vector3) -> void: knock += Vector3(v.x, 0, v.z)
func hear(p: Vector3, loud: bool) -> void: if st != "fight": alert = 12 if loud else 5; goal = p
func die(src) -> void:
	dead = true; st = "dead"; for g in ["enemy", "prey", "usable", "friend"]: if is_in_group(g): remove_from_group(g)
	add_to_group("corpse"); col.set_deferred("disabled", true); collision_layer = 0; ap.play("death", .1); ap.speed_scale = 1; Sfx.at("player_die", global_position, -6, randf_range(.9, 1.1)); band.who.erase(self); level.on_human_kill(self, src)

# --- мозок ---
func _sees(n: Node3D, r: float) -> bool:
	var a := global_position.distance_to(n.global_position); return a < r and (a < 3 or get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.5, n.global_position + Vector3.UP * 1.2, 1)).is_empty())
func _pick() -> void:
	var best: Node3D = null; var bs := 1e9; var h := hostile(); var r: float = cfg.sight * (.7 if level.dark else 1.0)
	for z in get_tree().get_nodes_in_group("enemy"):
		if z == self or (h and z is Npc) or z.cloaked: continue
		var q: float = global_position.distance_to(z.global_position); if q > (r if h else 30.0) or z.st in ["idle", "wander"] and q > 16: continue
		if q < bs and _sees(z, r): bs = q; best = z
	if h: for n in get_tree().get_nodes_in_group("prey"):
		if n.dead or n is Npc and (n.band == band or n.hostile() or n.band.fac == "bandit"): continue
		var q: float = global_position.distance_to(n.global_position) * (.8 if n is Player else 1.0); if n is Player: q *= 1 + .4 * n.crouch
		if q < bs and q < r * (1.0 if alert > 0 else .75) and _sees(n, r * 1.3): bs = q; best = n
	if best and target == null: say((BARK.bandit if h and best is Player else BARK.contact).pick_random())
	if best: alert = 14; st = "fight"; gun.visible = true
	elif alert <= 0 and st == "fight" : st = "idle"; gun.visible = not d.get("unarmed", false)
	target = best

func _physics_process(dt: float) -> void:
	frame += 1; acc += dt; var cam := get_viewport().get_camera_3d(); var cd_ := cam.global_position.distance_to(global_position) if cam else 0.0; var stride := 1 if cd_ < 25 else 2 if cd_ < 50 else 5; if cd_ < 130 and frame % stride == 0: ap.advance(acc); acc = 0
	if dead: return
	if cd_ > 150 and frame % 6 != 0: return
	if cd_ > 150: dt *= 6
	think -= dt; cd -= dt; repath -= dt; hit_t -= dt; alert -= dt; bark_t -= dt; gt -= dt
	if think <= 0: think = randf_range(.25, .45) * (1.0 if cd_ < 80 else 3.0); _pick()
	var mv := Vector3.ZERO; var face := Vector3.ZERO; var shoot := false; var anim := ""
	var away: bool = band.get("escort", false) and global_position.distance_to(level.player.global_position) > 18   # супровід не відстає заради перестрілки
	if not away and is_instance_valid(target) and not target.get("dead") and target.get("st") != "dead":
		face = target.global_position - global_position; var q := face.length(); shoot = true; if not d.get("hold", false): mv = _combat(q, face)
	elif band.get("escort", false): mv = _escort(dt)
	elif hostile() and alert > 0 and goal != Vector3.ZERO: mv = _follow(goal, 3.4)
	elif band.has("path"): mv = _roam()
	else: var r := _routine(dt); mv = r[0]; face = r[1]; anim = r[2]
	_move(dt, mv, face); _animate(mv, shoot, anim); if shoot: _shoot(face)
func _escort(dt: float) -> Vector3:
	var p: Player = level.player; var to: Vector3 = p.global_position + Basis(Vector3.UP, deg_to_rad(p.yaw)) * Vector3(2.6 - 1.8 * band.who.find(self), 0, 3.4); var q := global_position.distance_to(to)
	lag = lag + dt if q > 14 else 0.0
	if q > 55 or lag > 9: lag = 0; global_position = level.nav_near(to) + Vector3.UP * .1; path = []; return Vector3.ZERO
	if q < 1.6: return Vector3.ZERO
	var v := _follow(to, 5.6 if q > 7 else 2.6); return v if v != Vector3.ZERO or q < 4 else ((to - global_position) * Vector3(1, 0, 1)).normalized() * 2.6
func _combat(q: float, f: Vector3) -> Vector3:
	var near: bool = target is Zombie; var lo := 7.0 if near else 9.0; var hi := 16.0 if near else 24.0
	if q > hi: return _follow(target.global_position, 4.6)
	if q < lo: goal = level.nav_near(global_position - f.normalized().rotated(Vector3.UP, randf_range(-.5, .5)) * 6); return _follow(goal, 4.4)
	if gt <= 0: gt = randf_range(1.6, 3.6); goal = level.nav_near(global_position + f.normalized().rotated(Vector3.UP, PI * .5 * (1 if randf() < .5 else -1)) * randf_range(2, 6)) if randf() < .7 else global_position
	return _follow(goal, 2.4) if global_position.distance_to(goal) > .7 else Vector3.ZERO
func _roam() -> Vector3:
	var P: Array = band.path; var i: int = band.who.find(self); if i == 0:
		if global_position.distance_to(P[band.i]) < 4: band.i = (band.i + 1) % P.size()
		var far := 0.0; for n in band.who: far = maxf(far, n.global_position.distance_to(global_position))
		return _follow(P[band.i], 1.5) if far < 11 else Vector3.ZERO
	var l: Npc = band.who[0]; var to: Vector3 = l.global_position - l.global_basis.z * (1.6 + 1.1 * i) + l.global_basis.x * (1.2 if i % 2 else -1.2); var q := global_position.distance_to(to); return _follow(to, 1.5 if q < 4 else 3.2) if q > .8 else Vector3.ZERO
## Мирний розпорядок: по колу місць [позиція, кут, анімація, секунди].
func _routine(dt: float) -> Array:
	var R: Array = d.get("routine", []); var s: Array = R[ri] if not R.is_empty() else [d.get("post", global_position), d.get("yaw", 0.0), d.get("anim", ""), 1e9]; var p: Player = level.player; var pd := p.global_position.distance_to(global_position)
	if global_position.distance_to(s[0]) > (.9 if path.is_empty() or pi_ < path.size() else .35): var v := _follow(s[0], 1.35); if v != Vector3.ZERO: return [v, Vector3.ZERO, ""]
	rt -= dt; if rt <= 0: rt = randf_range(.8, 1.3) * float(s[3]); if not R.is_empty(): ri = (ri + 1) % R.size(); path = []; repath = 0
	var f := Vector3(sin(s[1]), 0, cos(s[1])); if pd < 3.4 and not s[2] in ["sit", "kneel"]:
		f = p.global_position - global_position; if d.has("talk") and not talked and bark_t <= 0: talked = true; bark_t = 8; level.hud.msg("%s: %s" % [d.name, d.get("hi", "Привіт.")], Color(.7, .9, .75))
	return [Vector3.ZERO, f, s[2]]
func _follow(p: Vector3, s: float) -> Vector3:
	if repath <= 0 or path.is_empty(): repath = randf_range(.6, 1.1); path = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, p, true); pi_ = 1
	while pi_ < path.size() and Vector2(path[pi_].x - global_position.x, path[pi_].z - global_position.z).length() < .45: pi_ += 1
	return ((path[pi_] - global_position) * Vector3(1, 0, 1)).normalized() * s if pi_ < path.size() else Vector3.ZERO
func _move(dt: float, mv: Vector3, face: Vector3) -> void:
	for o in band.who: if o != self and is_instance_valid(o): var q: Vector3 = (global_position - o.global_position) * Vector3(1, 0, 1); if q.length() < .8 and mv.length() > .1: mv += q * 2
	var h := Vector3(velocity.x, 0, velocity.z).lerp(mv, 1 - exp(-8 * dt)) + knock; knock = Vector3.ZERO; velocity.x = h.x; velocity.z = h.z; velocity.y = 0.0 if is_on_floor() else velocity.y - 16 * dt
	var f := face if face.length() > .1 else mv; if f.length() > .1: rotation.y = lerp_angle(rotation.y, atan2(f.x, f.z), 1 - exp(-(9.0 if st == "fight" else 5.0) * dt))
	if h.length() < .05 and is_on_floor(): return
	if is_on_wall(): World.step_up(self, dt)
	move_and_slide(); step += h.length() * dt; if step > 2.0: step = 0; Sfx.rnd("step", 4, global_position, -15, 14)
	if global_position.y < -25: die(null)
func _calm() -> String: return "stand" if not gun.visible else "idle"
func _animate(mv: Vector3, shoot: bool, anim: String) -> void:
	var v := Vector2(velocity.x, velocity.z).length(); var n := _calm(); var s := 1.0
	if hit_t > 0: n = "hit"
	elif rel > 0 and v < 1: n = "reload"
	elif shoot: n = "walk_aim" if v > .4 else "aim"; s = clampf(v / 1.5, .6, 2) if v > .4 else 1.0
	elif v > .3: n = ("jog" if not gun.visible else "run") if v > 3 else ("stroll" if not gun.visible else "walk"); s = clampf(v / (4.4 if v > 3 else 1.35), .6, 1.6)
	elif anim != "" and mv == Vector3.ZERO: n = anim; if anim in ["sit", "talk", "talk2", "argue", "wave", "kneel"]: gun.visible = false
	play(n, s)
func play(n: String, s := 1.0, blend := .3) -> void:
	if n == "talk": n = "talk2"
	if ap.current_animation != n or not ap.is_playing(): ap.play(n if ap.has_animation(n) else "idle", blend)
	ap.speed_scale = s
func _shoot(f: Vector3) -> void:
	if rel > 0: rel -= get_physics_process_delta_time(); if rel <= 0: mag = DB.WEAPONS[d.get("weapon", "ak74")].mag
	if rel > 0 or cd > 0 or global_basis.z.dot(f.normalized()) < .9: return
	var W: Dictionary = DB.WEAPONS[d.get("weapon", "ak74")]; if mag <= 0: rel = 2.4; Sfx.at("mag_out", global_position, -6); return
	if burst <= 0: burst = 1 if W.pellets > 1 or W.has("scope") else randi_range(3, 5); cd = randf_range(.7, 1.5) * (1.6 if W.pellets > 1 else 2.0 if W.has("scope") else 1.0); return
	burst -= 1; mag -= 1; cd = maxf(60.0 / W.rpm, .1); var e := global_position + Vector3.UP * 1.45; var o := muzzle.global_position; if o.distance_to(global_position) > 3: o = e
	Sfx.at("shot_" + d.get("weapon", "ak74"), o, -4, randf_range(.95, 1.05), 130); FX.flash(o, Color(1, .75, .42), 2.2, 7)
	if target.is_in_group("enemy") and not (hostile() and target is Npc):
		var a := .028; var dir: Vector3 = (target.bpos("Head" if randf() < .25 else "Chest") - e).normalized(); var w: Dictionary = W.duplicate(); w.id = d.get("weapon", "ak74"); w.ally = true; w.dmg *= .8
		for i in W.pellets: level.shoot(e, (dir + Vector3(randfn(0, a), randfn(0, a), randfn(0, a))).normalized(), w, self, o)
	else:   # по людях: чесний шанс влучити, що падає з відстанню, рухом і присіданням
		var c := target.global_position + Vector3.UP * 1.25; var q := e.distance_to(c); var hitp := clampf(.60 - q * .011 - target.velocity.length() * .035 - (.12 * target.crouch if target is Player else 0.0), .06, .7); var ok := randf() < hitp and _sees(target, 90)
		var to := c if ok else c + Vector3(randfn(0, .7), randf_range(-.4, .9), randfn(0, .7)); var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(e, e + (to - e).normalized() * (q + 14), 1)); FX.tracer(o, r.position if r else to); if r: FX.impact(r.position, r.normal)
		if ok: target.damage(minf(W.dmg * W.pellets * .22, 22) * level.dmg_k, global_position, self)
	level.noise(global_position, 26, true)
