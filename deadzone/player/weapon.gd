class_name WeaponRig extends Node3D
## Зброя гравця: постріли, віддача, розкид, ADS, перезаряджання з рухом рук/магазина/затвора.
signal fired
signal ammo_changed
var pl: Player
var arms: ViewArms
var slots: Array = []          ## [{def, mag, reserve, node, parts}]
var cur := 0
var state := "ready"           ## ready | reload | switch | throw | heal | melee
var t := 0.0
var cd := 0.0
var bloom := 0.0
var ads := 0.0
var shots := 0
var kick := 0.0
var kick_r := Vector2.ZERO
var sway := Vector2.ZERO
var bob := 0.0
var bolt := 0.0
var next_slot := -1
var need_pump := false
var flash: MeshInstance3D
var flash_t := 0.0
var held_item: Array = []       ## граната та ін'єктор у лівій руці
var dot: MeshInstance3D          ## точка коліматора
var held := false
var played := {}

func w() -> Dictionary: return slots[cur]
## Готує слот зброї; give() міняє зброю просто у вилазці (купівля в торговця).
func _slot(id: String) -> Dictionary:
	var d: Dictionary = Game.weapon(id); var n: Node3D = load("res://assets/weapons/%s.glb" % id).instantiate(); Mat.apply(n, 58.0); add_child(n); n.visible = false; var P := {}
	for c in n.find_children("*", "Node3D", true, false): P[String(c.name)] = c
	for mi in n.find_children("*", "MeshInstance3D", true, false): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3.ONE * -2, Vector3.ONE * 4); mi.layers = 2
	var rest := {}; for k in P: rest[k] = P[k].position
	return {def=d, mag=d.mag, reserve=d.reserve, node=n, parts=P, rest=rest}
func give(id: String) -> void:
	var i := 1 if DB.WEAPONS[id].slot == "secondary" else 0; var o: Dictionary = slots[i]; if o.def.id == id: return
	o.node.queue_free(); slots[i] = _slot(id); state = "ready"; next_slot = -1; cur = i; w().node.visible = true; ammo_changed.emit()
func setup(p: Player, ids: Array) -> void:
	pl = p; arms = ViewArms.new(); add_child(arms)
	for id in ids: slots.append(_slot(id))
	flash = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(.25, .25); var m := FX.pmat("muzzle", Color(1, .85, .6), true, 3.0); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; m.use_z_clip_scale = true; m.z_clip_scale = .25; m.use_fov_override = true; m.fov_override = 58; q.material = m; flash.mesh = q; flash.visible = false; flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(flash)
	dot = flash.duplicate(); q = QuadMesh.new(); q.size = Vector2(.0042, .0042); m = m.duplicate(); m.albedo_texture = FX.pt("glow"); m.albedo_color = Color(4, .35, .2); q.material = m; dot.mesh = q; add_child(dot)
	for i in 2:
		var h: Node3D = load("res://assets/weapons/%s.glb" % ["grenade", "syringe"][i]).instantiate(); Mat.apply(h, 58.0); h.visible = false; add_child(h); held_item.append(h)
	slots[cur].node.visible = true; state = "switch"; t = 0.5

func spread() -> float:
	var d: Dictionary = w().def; var b: float = lerpf(d.spread, d.ads_spread, ads); var v := Vector2(pl.velocity.x, pl.velocity.z).length()
	return b + bloom + (v * .28 * (1 - ads * .75)) + (0.0 if pl.is_on_floor() else 2.5) - (.35 * b if pl.crouch > .5 else 0.0)
func can_ads() -> bool: return state in ["ready", "melee"] and not pl.sprinting
func switch_to(i: int) -> void:
	if i == cur or i < 0 or i >= slots.size() or state == "switch": return
	next_slot = i; state = "switch"; t = 0.0; ads = 0; Sfx.play("equip", -4)
func reload() -> void:
	if state != "ready" or w().mag >= w().def.mag or w().reserve <= 0: return
	state = "reload"; t = 0.0; played = {}
func cancel() -> void: if state == "reload" and w().def.has("shells"): state = "ready"
func action(n: String) -> bool:
	if state != "ready": return false
	state = n; t = 0.0; played = {}; return true
func ev(k: String, at: float, u: float) -> bool:
	if u >= at and not played.has(k): played[k] = 1; return true
	return false

func fire() -> void:
	var s: Dictionary = w(); var d: Dictionary = s.def
	if s.mag <= 0:
		if not held: Sfx.play("dry", -6)
		if s.reserve > 0: reload()
		return
	s.mag -= 1; shots += 1; cd = 60.0 / d.rpm; bloom = minf(bloom + d.spread * .28, d.spread * 1.8); bolt = 1.0; flash_t = .045; ammo_changed.emit(); fired.emit()
	kick = minf(kick + d.kick * lerpf(1, .55, ads), .16); var rc: Array = d.recoil; var am := lerpf(1.0, .62, ads) * (0.8 if pl.crouch > .5 else 1.0); var pat := sin(shots * .9) * .6 + randf_range(-.6, .6)
	pl.recoil(Vector2(rc[0] * am * (1.0 + minf(shots * .03, .5)), rc[1] * pat * am)); kick_r += Vector2(rc[0] * .8, pat * rc[1] * 1.4)
	Sfx.play("shot_" + d.id, -3, randf_range(.96, 1.04)); if d.id == "shotgun": need_pump = true; played.erase("pump")
	var cam := pl.cam; var o := cam.global_position; var mz: Vector3 = s.parts.Muzzle.global_position; var sp := deg_to_rad(maxf(spread(), 0.02)); var fwd := -cam.global_basis.z
	for i in d.pellets:
		var a := randf() * TAU; var r := sqrt(randf()) * sp * (1.0 if d.pellets == 1 else randf_range(.3, 1)); var dir := (fwd + (cam.global_basis.x * cos(a) + cam.global_basis.y * sin(a)) * tan(r)).normalized()
		pl.level.shoot(o, dir, d, pl, mz if i % 3 == 0 else Vector3.INF)
	if ads < .5 or not d.has("scope"): FX.flash(mz + fwd * .2, Color(1, .75, .42), 3.2, 9)
	pl.level.noise(pl.global_position, d.noise); Cfg.buzz(18)
	if s.reserve >= 0 and d.id != "shotgun" and d.id != "sniper": get_tree().create_timer(.35).timeout.connect(func(): Sfx.play("casing%d" % (randi() % 3), -16))
	pl.shake(d.kick * 2.4)

func tick(dt: float, trig: bool) -> void:
	var s: Dictionary = w(); var d: Dictionary = s.def; cd -= dt; bloom = move_toward(bloom, 0, dt * (d.spread * 2.2)); flash_t -= dt
	var want: float = 1.0 if pl.want_ads and can_ads() else 0.0; ads = move_toward(ads, want, dt * (4.2 / d.weight + 1.2)); kick = lerpf(kick, 0, 1 - exp(-13 * dt)); kick_r = kick_r.lerp(Vector2.ZERO, 1 - exp(-11 * dt)); bolt = move_toward(bolt, 0, dt * (14 if d.auto or d.id == "glock17" else 1.6))
	if s.mag == 0 and d.id == "glock17" and state != "reload": bolt = 1
	t += dt
	match state:
		"ready":
			if trig and cd <= 0 and (d.auto or not held) and not pl.sprinting: fire()
			if need_pump and cd < 60.0 / d.rpm - .22 and ev("pump", 0, 1): Sfx.play("pump", -4); need_pump = false; bolt = 1.0
			if d.id == "sniper" and cd > 0 and cd < 1.05 and cd + dt >= 1.05: Sfx.play("bolt", -4); bolt = 1.2
		"reload":
			var u: float = t / d.reload
			if d.has("shells"):
				if ev("in", .55, u): Sfx.play("shell_in", -3)
				if u >= 1: s.mag += 1; s.reserve -= 1; ammo_changed.emit(); t = 0; played = {}
				if s.mag >= d.mag or s.reserve <= 0 or trig: state = "ready"; need_pump = true
			else:
				if ev("out", .18, u): Sfx.play("mag_out", -3)
				if ev("in", .62, u): Sfx.play("mag_in", -2); var n: int = mini(d.mag - s.mag, s.reserve); s.mag += n; s.reserve -= n; ammo_changed.emit()
				if ev("bolt", .82, u): Sfx.play("bolt", -3); bolt = 1.0
				if u >= 1: state = "ready"
		"switch":
			if next_slot >= 0 and t > .22: s.node.visible = false; cur = next_slot; next_slot = -1; s = w(); s.node.visible = true; t = .23; bolt = 0; need_pump = false; bloom = 0; ammo_changed.emit()
			elif next_slot < 0 and t > .55: state = "ready"
		"throw":
			if ev("go", .4, t): pl.throw_grenade()
			if t > .75: state = "ready"
		"heal":
			if ev("snd", .05, t): Sfx.play("heal", -2)
			if ev("go", 1.2, t): pl.finish_heal()
			if t > 1.6: state = "ready"
		"melee":
			if ev("go", .16, t): pl.do_melee()
			if t > .55: state = "ready"
	held = trig; if not trig: shots = 0
	_pose(dt, w())

func hump(u: float, a: float, b: float, c: float, d: float) -> float: return smoothstep(a, b, u) - smoothstep(c, d, u)
func _pose(dt: float, s: Dictionary) -> void:
	var d: Dictionary = s.def; var P: Dictionary = s.parts; var R: Dictionary = s.rest; var pistol: bool = d.id == "glock17"; var v := Vector2(pl.velocity.x, pl.velocity.z).length() if pl.is_on_floor() else 0.0; bob += dt * (3.2 + v * 1.55)
	sway = sway.lerp((pl.look_delta * .0011).limit_length(.05), 1 - exp(-9 * dt)); pl.look_delta = Vector2.ZERO
	var k := 1 - ads; var amp := (.004 + v * .0028) * (k * .9 + .08); var pos: Vector3 = Vector3(.085, -.140, -.36) if not pistol else Vector3(.075, -.115, -.42); if d.id in ["lmg", "sniper"]: pos += Vector3(.015, -.03, -.03)
	var aim: Vector3 = -R.Sight + Vector3(0, 0, -.30 if not pistol else -.38); if d.has("scope"): aim.z = -.02
	pos = pos.lerp(aim, smoothstep(0, 1, ads)); pos += Vector3(cos(bob) * amp * 1.2, -absf(sin(bob)) * amp * 1.5, 0) + Vector3(-sway.x * .5, sway.y * .5, 0) * (k * .85 + .15) + Vector3(0, kick * .10 * k, kick)
	var rt := Vector3(deg_to_rad(kick_r.x * (.9 * k + .12)) - sway.y * 1.1 * k, deg_to_rad(kick_r.y * .5 * k) - sway.x * 1.3 * k, deg_to_rad(-3 * k) + sway.x * 1.4 * k + cos(bob) * amp * 1.5)
	var sp := pl.sprint_k; pos += Vector3(-.03, -.03, .06) * sp; rt += Vector3(deg_to_rad(-14), deg_to_rad(34 if not pistol else 8), deg_to_rad(12)) * sp
	var mag: Node3D = P.get("Mag"); var bl: Node3D = P.get("Bolt", P.get("Slide")); var pump: Node3D = P.get("Pump")
	for n in ["Mag", "Bolt", "Slide", "Pump"]: if P.has(n): P[n].position = R[n]
	if mag: mag.visible = d.id != "shotgun"
	var travel := .034 if pistol else (.075 if d.id == "sniper" else .05); if bl: bl.position.z += sin(clampf(bolt, 0, 1) * PI * .5) * travel if d.id != "sniper" else sin(clampf(bolt, 0, 1) * PI) * travel
	if pump: pump.position.z += sin(clampf(bolt, 0, 1) * PI) * .085 if not (state == "ready" and cd > 60.0 / d.rpm - .22) else 0.0
	var lh: Vector3 = R.GripL; if pump: lh.z += pump.position.z - R.Pump.z
	var ldir := Vector3(.55, .28, -.8); var ln := Vector3(-.15, 1, .1); var curl := .85; var lpole := Vector3(-.8, -1, .2)
	if pistol: ldir = Vector3(.45, .1, -1); ln = Vector3(.95, .1, .2); curl = 1.05
	if d.id == "m4a1": ldir = Vector3(.25, .5, -.9); ln = Vector3(1, .05, .1); curl = 1.1
	if state == "reload":
		var u: float = t / d.reload
		if d.has("shells"):
			var a := hump(u, .0, .35, .6, 1.); rt += Vector3(.16, .12, -.32); pos += Vector3(-.02, .02, 0); lh = R.GripL.lerp(R.MagPos + Vector3(-.02, -.02, 0), a) + Vector3(-.03, -.14, .05) * hump(u, 0, .2, .3, .5); ln = Vector3(.2, 1, 0); if mag: mag.visible = u > .25 and u < .62; mag.position = R.Mag + (lh - R.MagPos) + Vector3(0, .03, 0)
		else:
			var tl := hump(u, 0, .14, .86, 1.); rt += Vector3(.20, .16, -.30) * tl if not pistol else Vector3(.30, .10, -.18) * tl; pos += (Vector3(-.03, .015, .02) if not pistol else Vector3(-.03, .03, .03)) * tl
			var mp: Vector3 = R.MagPos; var drop := Vector3(-.10, -.34, .12); var off := drop * hump(u, .18, .36, .42, .61); off.z += -.03 * hump(u, .16, .2, .55, .62); if mag: mag.position = R.Mag + off
			if mag and u > .36 and u < .42: mag.visible = false
			var to_mag := hump(u, .04, .17, .64, .76); var to_bolt := hump(u, .72, .80, .90, .98); lh = lh.lerp(mp + off, to_mag); ldir = ldir.lerp(Vector3(.35, .45, -.8), to_mag); ln = ln.lerp(Vector3(.9, .35, 0), to_mag)
			if not pistol: lh = lh.lerp(R.Handle + Vector3(-.0, .02, sin(clampf(bolt, 0, 1) * PI) * .05), to_bolt); ln = ln.lerp(Vector3(.5, -.8, 0), to_bolt); ldir = ldir.lerp(Vector3(.9, .1, -.4), to_bolt)
			else: lh = lh.lerp(R.Handle + Vector3(-.01, .02, sin(clampf(bolt, 0, 1) * PI) * .03), to_bolt); ln = ln.lerp(Vector3(.3, -1, 0), to_bolt)
	elif state == "switch": var q := smoothstep(.22, 0., t) if false else (smoothstep(0., .22, t) if next_slot >= 0 else smoothstep(.55, .22, t)); pos += Vector3(.02, -.30, .08) * q; rt += Vector3(-.9, .2, .1) * q
	elif state == "throw": var q := hump(t, 0, .14, .5, .75); pos += Vector3(.05, -.06, .04) * q; rt += Vector3(-.2, -.35, .1) * q; lh = lh.lerp(Vector3(-.22, -.02, -.05).lerp(Vector3(-.10, .20, -.45), smoothstep(.28, .45, t)), q); ldir = Vector3(.1, .9, -.3); ln = Vector3(0, .2, -1); curl = lerpf(1.1, .2, smoothstep(.36, .44, t))
	elif state == "heal": var q := hump(t, 0, .25, 1.35, 1.6); pos += Vector3(.09, -.13, .05) * q; rt += Vector3(-.45, -.2, .2) * q; lh = lh.lerp(Vector3(-.02, .17 - .03 * sin(t * 8), .05), q); ldir = Vector3(.8, .2, -.3); ln = Vector3(.2, -.6, .6); curl = 1.2
	elif state == "melee": var q := hump(t, 0, .14, .22, .55); pos += Vector3(-.10, .05, -.16) * q; rt += Vector3(.1, .85, .45) * q
	# зброя впирається в стіну
	var wl: float = pl.wall_k * (1 - ads * .7); pos += Vector3(0, -.04, .16) * wl; rt += Vector3(.5, 0, 0) * wl
	s.node.position = pos; s.node.rotation = rt; var X: Transform3D = s.node.transform
	s.node.visible = not (d.has("scope") and ads > .85); arms.visible = s.node.visible
	var g: Vector3 = X * (R.GripR as Vector3); arms.pose("R", Vector3(.21, -.27, .12), g, X.basis * Vector3(-.18, .10, -1), X.basis * Vector3(-1, -.12, -.12), .95, Vector3(.9, -1, .3), .5)
	arms.pose("L", Vector3(-.19, -.29, .02), X * lh, X.basis * ldir, X.basis * ln, curl, lpole, .3)
	held_item[0].visible = state == "throw" and t > .12 and t < .42; held_item[1].visible = state == "heal" and t > .2 and t < 1.45
	for h in held_item: h.position = X * lh + X.basis * ln.normalized() * (.035 if h == held_item[0] else .012); h.basis = Basis(Vector3(.3, .2, 1).normalized(), -.9) * Basis(Vector3.RIGHT, .5)
	dot.visible = d.id in ["m4a1", "lmg", "mp5"] and ads > .6 and s.node.visible; dot.position = X * ((R.Sight as Vector3) + Vector3(0, 0, -.05)); dot.rotation = s.node.rotation
	flash.visible = flash_t > 0 and s.node.visible
	if flash.visible: flash.position = X * ((R.Muzzle as Vector3) + Vector3(0, 0, -.05)); flash.rotation.z = randf() * TAU; flash.scale = Vector3.ONE * randf_range(.7, 1.25) * (1.6 if d.id in ["shotgun", "sniper", "lmg"] else .75 if pistol else 1.0)
