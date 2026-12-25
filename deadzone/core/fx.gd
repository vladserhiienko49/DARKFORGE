extends Node
## Ефекти з пулами: частинки, декалі, трасери, вибухи, відірвані кінцівки.
var root: Node3D
var pools := {}
var decals: Array[Decal] = []
var di := 0
var tracers: Array = []
var gibs: Array = []
var lights: Array[OmniLight3D] = []
var li := 0
var _tm := {}

func pt(n: String) -> Texture2D: return load("res://assets/fx/%s.png" % n)
func pmat(t: String, col: Color, add := false, energy := 1.0, lit := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_texture = pt(t); m.albedo_color = col; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL if lit else BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.vertex_color_use_as_albedo = true; m.billboard_keep_scale = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if add: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.albedo_color = col * energy; m.albedo_color.a = 1
	return m
func ramp(a: Array) -> GradientTexture1D: var g := Gradient.new(); g.offsets = a[0]; g.colors = a[1]; var t := GradientTexture1D.new(); t.gradient = g; return t
func curve(a: Array) -> CurveTexture:
	var c := Curve.new(); c.max_value = 2.0
	for p in a: c.add_point(Vector2(p[0], p[1]))
	var t := CurveTexture.new(); t.curve = c; return t

func particles(o: Dictionary) -> GPUParticles3D:
	var p := GPUParticles3D.new(); p.amount = maxi(1, int(o.n * Cfg.fx_scale()) if o.n > 3 else o.n); p.lifetime = o.life; p.one_shot = o.get("once", true); p.explosiveness = o.get("exp", 1.0); p.emitting = false; p.local_coords = false
	var m := ParticleProcessMaterial.new(); m.direction = o.get("dir", Vector3(0, 0, -1)); m.spread = o.get("spread", 30); m.initial_velocity_min = o.v[0]; m.initial_velocity_max = o.v[1]; m.gravity = Vector3(0, o.get("g", -9.8), 0); m.scale_min = o.s[0]; m.scale_max = o.s[1]; m.damping_min = o.get("damp", 0.0); m.damping_max = o.get("damp", 0.0); m.angle_min = -180; m.angle_max = 180; m.lifetime_randomness = 0.4
	if o.has("ramp"): m.color_ramp = ramp(o.ramp)
	if o.has("grow"): m.scale_curve = curve(o.grow)
	if o.has("box"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = o.box
	if o.has("sph"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = o.sph
	if o.get("stretch", false): m.particle_flag_align_y = true
	p.process_material = m; var q := QuadMesh.new(); q.material = o.mat; q.size = o.get("size", Vector2.ONE)
	if o.get("stretch", false): o.mat.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; q.size = o.get("size", Vector2(.02, .2))
	p.draw_pass_1 = q; p.visibility_aabb = AABB(Vector3.ONE * -8, Vector3.ONE * 16); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return p

func setup(r: Node3D) -> void:
	root = r; pools.clear(); decals.clear(); tracers.clear(); gibs.clear(); lights.clear(); di = 0; li = 0
	var B := Color(.32, .015, .012); var fade := [[0., .15, 1.], [Color(1,1,1,0), Color(1,1,1,1), Color(1,1,1,0)]]
	_pool("blood", 8, func(): return particles({n=16, life=.55, v=[1.5, 5.], s=[.05, .16], spread=38, mat=pmat("blob", B, false, 1, true), grow=[[0, .5], [1, 1.]]}))
	_pool("mist", 6, func(): return particles({n=5, life=.5, v=[.4, 1.6], s=[.25, .6], g=-1., spread=50, damp=2., mat=pmat("smoke", Color(.32,.02,.015,.7), false, 1, true), ramp=fade, grow=[[0, .4], [1, 1.4]]}))
	_pool("dust", 7, func(): return particles({n=7, life=.9, v=[.5, 2.4], s=[.15, .5], g=.3, spread=32, damp=3., mat=pmat("smoke", Color(.55,.52,.47,.45), false, 1, true), ramp=fade, grow=[[0, .3], [1, 1.5]]}))
	_pool("chips", 6, func(): return particles({n=9, life=.7, v=[2., 6.], s=[.015, .05], spread=42, mat=pmat("blob", Color(.35,.33,.3), false, 1, true)}))
	_pool("sparks", 6, func(): return particles({n=14, life=.35, v=[3., 9.], s=[.7, 1.3], spread=45, stretch=true, size=Vector2(.012, .12), mat=pmat("spark", Color(1,.72,.3), true, 4.)}))
	_pool("boom", 3, func(): return particles({n=22, life=.55, v=[2., 9.], s=[1.2, 3.], g=1.5, spread=180, damp=7., mat=pmat("flame", Color(1,.62,.25), true, 2.6), grow=[[0, .4], [.3, 1.], [1, .2]]}))
	_pool("boomsmoke", 3, func(): return particles({n=18, life=2.8, v=[1., 5.], s=[1.6, 3.6], g=.9, spread=180, damp=2.5, mat=pmat("smoke", Color(.10,.095,.09,.85), false, 1, true), ramp=fade, grow=[[0, .4], [1, 1.6]]}))
	_pool("debris", 3, func(): return particles({n=26, life=1.3, v=[5., 14.], s=[.04, .14], dir=Vector3.UP, spread=70, mat=pmat("blob", Color(.12,.11,.10), false, 1, true)}))
	_pool("plasma", 5, func(): return particles({n=18, life=.5, v=[2., 6.], s=[.2, .6], g=0., spread=180, damp=5., mat=pmat("glow", Color(.2,.75,1), true, 2.5), grow=[[0, 1.], [1, 0.]]}))
	_pool("ring", 3, func(): var p := particles({n=1, life=.6, v=[0, 0], s=[1, 1], g=0., mat=pmat("ring", Color(.8,.7,.55,.8)), size=Vector2(11, 11), ramp=[[0., 1.], [Color(1,1,1,.9), Color(1,1,1,0)]], grow=[[0, .08], [1, 1.]]}); p.draw_pass_1.material.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; p.draw_pass_1.orientation = PlaneMesh.FACE_Y; p.process_material.angle_min = 0; p.process_material.angle_max = 0; return p)
	for i in Cfg.max_decals(): var d := Decal.new(); d.visible = false; d.cull_mask = 1; d.distance_fade_enabled = true; d.distance_fade_begin = 25; d.distance_fade_length = 8; root.add_child(d); decals.append(d)
	for i in 14: var mi := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = Vector3(.018, .018, 1); mi.mesh = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(3, 2.1, .9); m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visible = false; root.add_child(mi); tracers.append([mi, 0.0, Vector3.ZERO, Vector3.ZERO])
	for i in 4: var l := OmniLight3D.new(); l.visible = false; l.shadow_enabled = false; root.add_child(l); lights.append(l)

func _pool(n: String, c: int, f: Callable) -> void:
	var a := []; for i in c: var p: GPUParticles3D = f.call(); root.add_child(p); a.append(p)
	pools[n] = [a, 0]
func burst(n: String, pos: Vector3, dir := Vector3.UP, scale := 1.0) -> void:
	if not pools.has(n) or not is_instance_valid(root): return
	var q: Array = pools[n]; var p: GPUParticles3D = q[0][q[1]]; q[1] = (q[1] + 1) % q[0].size()
	p.global_position = pos; p.basis = _look(dir) * Basis.from_scale(Vector3.ONE * scale); p.restart(); p.emitting = true
func _look(d: Vector3) -> Basis: return Basis.looking_at(d, Vector3.RIGHT if absf(d.normalized().y) > .95 else Vector3.UP) if d.length() > .01 else Basis()

func decal(t: String, pos: Vector3, n: Vector3, size: float, depth := .5) -> void:
	if decals.is_empty(): return
	var d := decals[di]; di = (di + 1) % decals.size(); d.texture_albedo = pt(t); d.size = Vector3(size, depth, size); d.global_position = pos
	var up := n.normalized(); var x := up.cross(Vector3.FORWARD if absf(up.z) < .9 else Vector3.RIGHT).normalized(); d.basis = Basis(x, up, x.cross(up)).rotated(up, randf() * TAU); d.visible = true
func tracer(a: Vector3, b: Vector3) -> void:
	for t in tracers: if t[1] <= 0: t[1] = 1.0; t[2] = a; t[3] = b; return
func flash(pos: Vector3, col: Color, e: float, r: float, dur := .06) -> void:
	if lights.is_empty(): return
	var l := lights[li]; li = (li + 1) % lights.size(); l.global_position = pos; l.light_color = col; l.light_energy = e; l.omni_range = r; l.visible = true; l.set_meta("t", dur); l.set_meta("d", dur); l.set_meta("e", e)

func _process(dt: float) -> void:
	if not is_instance_valid(root): return
	for t in tracers:
		if t[1] <= 0: continue
		var L: float = t[2].distance_to(t[3]); t[1] -= dt * maxf(260.0 / maxf(L, 6), 2.5); var mi: MeshInstance3D = t[0]; mi.visible = t[1] > 0
		if mi.visible and L > .5: var d: Vector3 = (t[3] - t[2]) / L; var seg := minf(5.0, L * .4); var k: float = clampf((1 - t[1]) * L, seg * .5, L - seg * .5); mi.global_transform = Transform3D(_look(d) * Basis.from_scale(Vector3(1, 1, seg)), t[2] + d * k)
	for l in lights:
		if l.visible: var q: float = l.get_meta("t") - dt; l.set_meta("t", q); l.light_energy = l.get_meta("e") * maxf(q / l.get_meta("d"), 0); if q <= 0: l.visible = false

func impact(pos: Vector3, n: Vector3, kind := "stone") -> void:
	if kind == "metal": burst("sparks", pos, n); Sfx.rnd("hit_metal", 3, pos, -6)
	else: burst("dust", pos, n); burst("chips", pos, n); Sfx.rnd("hit_stone", 3, pos, -7)
	decal("hole", pos, n, randf_range(.13, .2), .2)
func blood(pos: Vector3, dir: Vector3, big := false) -> void:
	if not Cfg.d.blood: burst("dust", pos, -dir); return
	burst("blood", pos, (dir + Vector3.UP * .4).normalized(), 1.7 if big else 1.0); burst("mist", pos, -dir, 1.6 if big else 1.0)
	var w := root.get_world_3d().direct_space_state; var q := PhysicsRayQueryParameters3D.create(pos, pos + (dir + Vector3(0, -.6, 0)).normalized() * 3.2, 1); var r := w.intersect_ray(q)
	if r and (big or randf() < .55): decal("blood%d" % (randi() % 3), r.position, r.normal, randf_range(.5, 1.0) * (1.8 if big else 1.0), .6)
func explosion(pos: Vector3, r := 6.0) -> void:
	burst("boom", pos + Vector3.UP * .4, Vector3.UP, r / 6); burst("boomsmoke", pos + Vector3.UP * .5, Vector3.UP, r / 6); burst("debris", pos, Vector3.FORWARD); burst("ring", pos + Vector3.UP * .15, Vector3.FORWARD, r / 6); flash(pos + Vector3.UP, Color(1, .6, .25), 14, r * 3, .35); decal("scorch", pos, Vector3.UP, r * .8, 1.5); Sfx.at("explosion", pos, 5, randf_range(.9, 1.05), 160)

## Справжня кінцівка: копія скінованого меша, де всі чужі кістки стягнуті в суглоб.
func gib(src: Skeleton3D, bone: String, xf: Transform3D, vel: Vector3) -> void:
	if not Cfg.d.blood: return
	while gibs.size() > [2, 5, 8][Cfg.d.quality]: var o = gibs.pop_front(); if is_instance_valid(o): o.queue_free()
	var bi := src.find_bone(bone); var sk := Skeleton3D.new(); var keep := {}; var j := src.get_bone_global_rest(bi).origin
	for i in src.get_bone_count(): sk.add_bone(src.get_bone_name(i))
	for i in src.get_bone_count(): sk.set_bone_parent(i, src.get_bone_parent(i)); sk.set_bone_rest(i, src.get_bone_rest(i)); keep[i] = i == bi or keep.get(src.get_bone_parent(i), false)
	var tip := j
	for i in src.get_bone_count(): if keep[i]: tip = src.get_bone_global_rest(i).origin
	var mid := (j + tip) * .5; var L := maxf(j.distance_to(tip), .2)
	for i in src.get_bone_count():
		var g := src.get_bone_global_rest(i); g.origin -= mid
		if not keep[i]: g = Transform3D(Basis.from_scale(Vector3.ONE * .001), j - mid)
		sk.set_bone_global_pose(i, g)
	var rb := RigidBody3D.new(); rb.collision_layer = 0; rb.collision_mask = 1; rb.mass = 4; var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = L * .16; cap.height = L * 1.1; cs.shape = cap; cs.basis = _look(tip - j) * Basis(Vector3.RIGHT, PI / 2); rb.add_child(cs); rb.add_child(sk)
	for mi: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
		var c := MeshInstance3D.new(); c.mesh = mi.mesh; c.skin = mi.skin; sk.add_child(c); c.skeleton = NodePath(".."); c.custom_aabb = AABB(Vector3.ONE * -1.5, Vector3.ONE * 3)
	root.add_child(rb); rb.global_transform = Transform3D(xf.basis.orthonormalized(), xf.origin); rb.linear_velocity = vel; rb.angular_velocity = Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9)); gibs.append(rb)
	rb.create_tween().tween_callback(rb.queue_free).set_delay(14.0)
