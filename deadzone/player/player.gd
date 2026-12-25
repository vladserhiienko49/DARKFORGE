class_name Player extends CharacterBody3D
signal died
signal hurt(from: Vector3)
var level
var hp := 100.0
var max_hp := 100.0
var armor := 0.0
var max_armor := 100.0
var stamina := 1.0
var dead := false
var god := false
var head: Node3D
var cam: Camera3D
var gun: WeaponRig
var torch: SpotLight3D
var yaw := 0.0
var pitch := 0.0
var rec := Vector2.ZERO
var rec_back := Vector2.ZERO
var look_delta := Vector2.ZERO
var move := Vector2.ZERO        ## від сенсорного джойстика
var t_fire := false; var t_ads := false; var t_sprint := false; var t_crouch := false; var t_jump := false
var want_ads := false
var sprinting := false
var sprint_k := 0.0
var crouch := 0.0
var col: CollisionShape3D
var step_d := 0.0
var step_i := 0
var trauma := 0.0
var medkits := 2
var grenades := 2
var loot := {credits=0, scrap=0, intel=0, organs={}}
var since_hit := 99.0
var focus: Node3D               ## об'єкт взаємодії
var hold := 0.0
var knock := Vector3.ZERO
var fall_v := 0.0
var wall_k := 0.0
var cmd_i := 0
var step_off := 0.0             ## плавний підйом камери на сходинці
var use_touch := false
var dark := false

func _ready() -> void:
	collision_layer = 2; collision_mask = 1 | 4; add_to_group("player"); add_to_group("friend"); add_to_group("prey")
	col = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = .32; c.height = 1.78; col.shape = c; col.position.y = .89; add_child(col); floor_snap_length = .35; floor_max_angle = deg_to_rad(50)
	head = Node3D.new(); add_child(head); head.position.y = 1.66; cam = Camera3D.new(); head.add_child(cam); cam.near = .04; cam.far = 1500 if level.get("open") == true else 400; cam.fov = Cfg.d.fov; cam.current = true
	torch = SpotLight3D.new(); cam.add_child(torch); torch.position = Vector3(.12, -.12, -.1); torch.spot_range = 32; torch.spot_angle = 27; torch.spot_attenuation = .7; torch.light_energy = 7; torch.light_color = Color(.93, .96, 1); torch.shadow_enabled = Cfg.d.quality > 0; torch.visible = false; torch.light_cull_mask = 0xFFFFD
	var fill := OmniLight3D.new(); fill.position = Vector3(-.35, .45, .1); fill.omni_range = 1.8; fill.light_energy = .32; fill.light_cull_mask = 2; fill.light_color = Color(.85, .92, 1); fill.light_specular = .3; cam.add_child(fill)   # м'яке світло лише на зброю
	max_hp = Game.max_hp(); hp = max_hp; armor = Game.start_armor(); medkits = Game.medkits(); grenades = Game.grenades(); var S: Dictionary = Game.s.supply; medkits += S.med; grenades += S.gren; armor = minf(max_armor, armor + 50 * S.armor); Game.s.supply = {med=0, gren=0, armor=0}
	gun = WeaponRig.new(); cam.add_child(gun); gun.setup(self, Game.s.loadout); Cfg.changed.connect(func(): torch.shadow_enabled = Cfg.d.quality > 0)
	if not Cfg.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _unhandled_input(e: InputEvent) -> void:
	if dead: return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: look(e.relative * .11 * Cfg.d.sens)
	elif e.is_action_pressed("reload"): gun.reload()
	elif e.is_action_pressed("w1"): gun.switch_to(0)
	elif e.is_action_pressed("w2"): gun.switch_to(1)
	elif e.is_action_pressed("swap") or e.is_action_pressed("wheel_up") or e.is_action_pressed("wheel_down"): swap()
	elif e.is_action_pressed("grenade"): grenade()
	elif e.is_action_pressed("heal"): heal()
	elif e.is_action_pressed("melee"): gun.action("melee")
	elif e.is_action_pressed("light"): toggle_light()
	elif e.is_action_pressed("squad"): level.squad_command()
func swap() -> void: gun.switch_to((gun.cur + 1) % gun.slots.size())
func toggle_light() -> void: torch.visible = not torch.visible; Sfx.play("ui_click", -10)
func grenade() -> void: if grenades > 0: gun.action("throw")
func heal() -> void: if medkits > 0 and hp < max_hp: gun.action("heal")
func finish_heal() -> void: medkits -= 1; hp = minf(max_hp, hp + 60)

func look(d: Vector2) -> void:
	var k: float = lerpf(1.0, Cfg.d.ads_sens * (cam.fov / Cfg.d.fov if gun.w().def.has("scope") else 1.0), gun.ads); d *= k; yaw -= d.x; pitch = clampf(pitch - d.y * (-1 if Cfg.d.invert else 1), -86, 86); look_delta += d * 10
func recoil(v: Vector2) -> void: rec += v
func shake(a: float) -> void: trauma = minf(trauma + a, 1.0)

func _physics_process(dt: float) -> void:
	if dead: velocity.y -= 18 * dt; velocity.x *= .9; velocity.z *= .9; move_and_slide(); return
	var i := Input.get_vector("left", "right", "fwd", "back") if not use_touch else move; if use_touch and move == Vector2.ZERO: i = Input.get_vector("left", "right", "fwd", "back")
	var cr := Input.is_action_pressed("crouch") or t_crouch; if not cr and crouch > .1: var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.0, global_position + Vector3.UP * 1.85, 1); cr = not get_world_3d().direct_space_state.intersect_ray(q).is_empty()
	crouch = move_toward(crouch, 1.0 if cr else 0.0, dt * 6); (col.shape as CapsuleShape3D).height = lerpf(1.78, 1.15, crouch); col.position.y = col.shape.height * .5
	want_ads = (Input.is_action_pressed("ads") and not use_touch) or t_ads
	sprinting = (Input.is_action_pressed("sprint") or t_sprint) and i.y < -.5 and crouch < .3 and stamina > .02 and is_on_floor() and gun.state in ["ready", "switch"] and not want_ads; if sprinting and (Input.is_action_pressed("fire") or t_fire) and gun.cd > -.1: sprinting = false
	sprint_k = move_toward(sprint_k, 1.0 if sprinting else 0.0, dt * 6); var st := 1.0 + .2 * Game.perk("stamina"); stamina = clampf(stamina + dt * (-.17 / st if sprinting else .20 * st), 0, 1)
	var wt: float = gun.w().def.weight; var sp := (6.6 if sprinting else 4.3) * (1.12 - wt * .12); sp *= lerpf(1.0, .52, crouch) * lerpf(1.0, .62, gun.ads)
	var dir := (Basis(Vector3.UP, deg_to_rad(yaw)) * Vector3(i.x, 0, i.y)).limit_length(1); var tv := dir * sp; var ac := 11.0 if is_on_floor() else 3.0
	var h := Vector3(velocity.x, 0, velocity.z).lerp(tv, 1 - exp(-ac * dt)) + knock; knock = Vector3.ZERO; velocity.x = h.x; velocity.z = h.z
	if is_on_floor():
		if fall_v < -4: Sfx.play("land", -6); shake(.12); if fall_v < -13: damage((-fall_v - 13) * 9, global_position)
		fall_v = 0; if (Input.is_action_just_pressed("jump") or t_jump) and crouch < .5 and stamina > .08: velocity.y = 5.3; stamina -= .08
	else: velocity.y -= 15.5 * dt; fall_v = velocity.y
	t_jump = false; var up := World.step_up(self, dt) if velocity.y <= 0 else 0.0; step_off -= up; move_and_slide()
	var v := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and v > .8: step_d += v * dt; if step_d > (2.5 if sprinting else 1.9): step_d = 0; Sfx.play("step%d" % (randi() % 4), -21 if crouch > .5 else -14, randf_range(.9, 1.1)); level.noise(global_position, (3.0 if crouch > .5 else 13.0 if sprinting else 7.0) * (1 - .1 * Game.perk("silent")), true)
	if global_position.y < -30: damage(999, global_position)

func _process(dt: float) -> void:
	since_hit += dt; trauma = move_toward(trauma, 0, dt * 1.7); var sh := trauma * trauma; var tm := Time.get_ticks_msec() * .001
	rec_back = rec_back.lerp(rec, 1 - exp(-26 * dt)); var used := rec * (1 - exp(-5.5 * dt)); rec -= used; pitch = clampf(pitch + used.x * .28, -86, 86); yaw -= used.y * .28
	rotation.y = deg_to_rad(yaw); head.rotation.x = deg_to_rad(clampf(pitch + rec_back.x, -88, 88)); var v := Vector2(velocity.x, velocity.z).length() * (1.0 if is_on_floor() else 0.0)
	cam.rotation = Vector3(sin(tm * 31) * sh * .05, deg_to_rad(-rec_back.y * .8) + sin(tm * 27 + 1) * sh * .05, sin(tm * 23 + 2) * sh * .07 + cos(gun.bob) * v * .0009)
	step_off = lerpf(step_off, 0, 1 - exp(-14 * dt)); head.position.y = step_off + lerpf(1.66, 1.02, crouch) + sin(gun.bob * 2) * v * .0035 if not dead else lerpf(head.position.y, .3, 1 - exp(-3 * dt))
	if dead: cam.rotation.z = lerpf(cam.rotation.z, .9, .5); return
	var f: float = lerpf(Cfg.d.fov, minf(gun.w().def.fov, Cfg.d.fov), smoothstep(0, 1, gun.ads)); cam.fov = lerpf(cam.fov, f + sprint_k * 5, 1 - exp(-16 * dt))
	var q := PhysicsRayQueryParameters3D.create(cam.global_position, cam.global_position - cam.global_basis.z * .75, 1); var r := get_world_3d().direct_space_state.intersect_ray(q); wall_k = lerpf(wall_k, 1 - (cam.global_position.distance_to(r.position) / .75) if r else 0.0, 1 - exp(-10 * dt))
	gun.tick(dt, (Input.is_action_pressed("fire") and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) or t_fire); _use(dt)
	if hp < max_hp * .3 and fmod(tm, 1.0) < dt: Sfx.play("heartbeat", -6)
	if since_hit > 9 and hp < max_hp * .35: hp = minf(max_hp * .35, hp + dt * 4)

func _use(dt: float) -> void:
	focus = null; var best := .55
	for n in get_tree().get_nodes_in_group("usable"):
		var p: Vector3 = n.global_position + Vector3.UP * n.get("use_h"); var d := cam.global_position.distance_to(p); if d > n.get("use_r") or not n.can_use(self): continue
		var a := (-cam.global_basis.z).dot((p - cam.global_position).normalized()); if d < 1.2: a = maxf(a, .6)
		if a > best: best = a; focus = n
	if focus and (Input.is_action_pressed("use") or get_meta("t_use", false)):
		hold += dt; if hold >= focus.use_time: hold = 0; set_meta("t_use", false); focus.use(self)
	else: hold = 0.0

func damage(a: float, from: Vector3, _src = null) -> void:
	if dead or god: return
	since_hit = 0; var ab := minf(armor, a * .65); armor -= ab; hp -= a - ab; hurt.emit(from); shake(.25 + a * .008); Sfx.play("hurt%d" % (randi() % 3), -5); Cfg.buzz(45); rec += Vector2(randf_range(-1, 2), randf_range(-2, 2))
	if hp <= 0: hp = 0; dead = true; Sfx.play("player_die"); gun.visible = false; died.emit()
func push(v: Vector3) -> void: knock += Vector3(v.x, 0, v.z); velocity.y += v.y
func throw_grenade() -> void:
	grenades -= 1; var g := Grenade.new(); level.add_child(g); g.global_position = cam.global_position - cam.global_basis.z * .5; g.launch(-cam.global_basis.z * 15 + Vector3.UP * 3.5 + velocity * .5, level)
func do_melee() -> void:
	Sfx.play("melee", -4); var f := -cam.global_basis.z; var hit := false
	for z in get_tree().get_nodes_in_group("enemy"):
		var d: Vector3 = z.global_position + Vector3.UP - cam.global_position; if d.length() < 2.4 + z.cfg.radius and d.normalized().dot(f) > .5: z.take_hit(55, z.global_position + Vector3.UP * 1.3, f, "torso", self, true); hit = true
	if hit: Sfx.play("hit_flesh1"); shake(.2)
