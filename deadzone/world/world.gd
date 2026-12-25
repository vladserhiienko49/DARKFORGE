class_name World extends Node3D
## Конструктор рівня: батчинг об'єктів у MultiMesh, стіни/підлоги з UV у метрах, світло, навігація.
var batch := {}            ## [prop, tint, центр клітини] -> [Transform3D]
var tiles := {}            ## [mat, cell] -> SurfaceTool
var bodies := {}           ## клітина -> StaticBody3D
var geo: Node3D            ## корінь статичної геометрії
var bounds := Rect2(-66, -76, 132, 142)   ## зона навігації (xz)
var nav_todo: Array = []; var nav_busy := 0; var nav_geo: NavigationMeshSourceGeometryData3D; var nav_done := 0
var lamps: Array = []
var env: Environment
var sun: DirectionalLight3D
var dark := false
var flick := 0.0
var power := true
const CELL := 20.0
const FAR_FIR := [42.0, 62.0, 85.0]
const NT := 44.0           ## розмір плитки навігації

func _init() -> void:
	geo = Node3D.new(); add_child(geo)
func xf(p: Vector3, ry := 0.0, s := 1.0, tilt := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(Vector3(deg_to_rad(tilt.x), deg_to_rad(ry), deg_to_rad(tilt.z))) * Basis.from_scale(Vector3.ONE * s), p)
## Статичний об'єкт. kind: box | tri | convex | none
func put(n: String, p: Vector3, ry := 0.0, kind := "box", tint := Color(0, 0, 0, 0), s := 1.0, tilt := Vector3.ZERO) -> void:
	var x := xf(p, ry, s, tilt); var cs := 40.0 if maxf(absf(p.x), absf(p.z)) > 70 and not n.begins_with("fir") else CELL; var k := [n, tint, Vector2((floorf(p.x / cs) + .5) * cs, (floorf(p.z / cs) + .5) * cs)]
	if not batch.has(k): batch[k] = []
	batch[k].append(x)
	if kind != "none": for q in Mat.shape(n, kind): _col(q[0], x * q[1])
func _col(s: Shape3D, x: Transform3D) -> void: 
	var k := Vector2i(floori(x.origin.x / 40), floori(x.origin.z / 40)); if not bodies.has(k): var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; geo.add_child(b); bodies[k] = b
	var c := CollisionShape3D.new(); c.shape = s; c.transform = x; bodies[k].add_child(c)
func blocker(c: Vector3, s: Vector3) -> void: var b := BoxShape3D.new(); b.size = s; _col(b, Transform3D(Basis(), c))
## Коробка з правильними UV; ріжеться на плитки, щоб мобільний рендер не впирався у ліміт світел на меш.
func box(c: Vector3, s: Vector3, m: String, uv := .4, solid := true, faces := 63) -> void:
	var nx := maxi(1, ceili(s.x / 12.0)); var nz := maxi(1, ceili(s.z / 12.0)); var t := Vector3(s.x / nx, s.y, s.z / nz)
	for i in nx: for j in nz: _tile(c + Vector3((i + .5) * t.x - s.x * .5, 0, (j + .5) * t.z - s.z * .5), t, m, uv, faces)
	if solid: blocker(c, s)
func _tile(c: Vector3, s: Vector3, m: String, uv: float, faces: int) -> void:
	var k := [m, Vector2i(floori(c.x / CELL), floori(c.z / CELL))]
	if not tiles.has(k): var q := SurfaceTool.new(); q.begin(Mesh.PRIMITIVE_TRIANGLES); q.set_material(Mat.mat(m)); tiles[k] = q
	var st: SurfaceTool = tiles[k]; var h := s * .5; var fi := 0
	for a in 3:
		for g in [-1.0, 1.0]:
			fi += 1; if not (faces & (1 << (fi - 1))): continue
			var n := Vector3.ZERO; n[a] = g; var u := Vector3.ZERO; var v := Vector3.ZERO
			if a == 1: u.x = 1; v.z = 1
			elif a == 0: u.z = 1; v.y = -1
			else: u.x = 1; v.y = -1
			var o := c + n * h; var hu := u * h; var hv := v * h; var pts := [o - hu - hv, o + hu - hv, o + hu + hv, o - hu + hv]; var ord := [0, 1, 2, 0, 2, 3]; if u.cross(v).dot(n) > 0: ord = [0, 2, 1, 0, 3, 2]
			st.set_normal(n); st.set_tangent(Plane(u, 1.0 if u.cross(v).dot(n) < 0 else -1.0))
			for i in ord: var p: Vector3 = pts[i]; st.set_uv(Vector2(p.dot(u), p.dot(v)) * uv); st.add_vertex(p)
## Стіна вздовж осі з прорізами: doors = [[центр_від_a, ширина, висота], ...]
func wall(a: Vector3, b: Vector3, h: float, m: String, doors := [], th := .3, uv := .4) -> void:
	var L := a.distance_to(b); var d := (b - a) / L; var ax := absf(d.x) > .5; var at := 0.0; doors.sort_custom(func(p, q): return p[0] < q[0])
	var seg := func(s0: float, s1: float, y0: float, y1: float) -> void:
		if s1 - s0 > .02 and y1 - y0 > .02: var c := a + d * (s0 + s1) * .5 + Vector3.UP * (y0 + y1) * .5; box(c, Vector3(s1 - s0, y1 - y0, th) if ax else Vector3(th, y1 - y0, s1 - s0), m, uv)
	for q in doors: seg.call(at, q[0] - q[1] * .5, 0.0, h); seg.call(q[0] - q[1] * .5, q[0] + q[1] * .5, q[2], h); at = q[0] + q[1] * .5
	seg.call(at, L, 0.0, h)
func lamp(p: Vector3, col := Color(1, .78, .5), e := 2.0, r := 11.0, flicker := false, shadow := false, spot := Vector3.ZERO) -> Light3D:
	var l: Light3D
	if spot != Vector3.ZERO: var s := SpotLight3D.new(); s.spot_range = r; s.spot_angle = 52; s.spot_attenuation = .8; s.basis = Basis.looking_at(spot, Vector3.RIGHT if absf(spot.y) > .9 else Vector3.UP); l = s
	else: var o := OmniLight3D.new(); o.omni_range = r; o.omni_attenuation = 1.1; l = o
	l.position = p; l.light_color = col; l.light_energy = e; l.shadow_enabled = shadow and Cfg.d.quality > 0 and Cfg.d.shadows > 1; l.distance_fade_enabled = true; l.distance_fade_begin = 38 if Cfg.d.quality > 0 else 24; l.distance_fade_length = 8; l.distance_fade_shadow = 18; add_child(l); lamps.append([l, e, flicker, randf() * 9]); return l
func fire(p: Vector3, s := 1.0) -> void:
	var f := FX.particles({n=16, life=.8, v=[.6, 1.9], s=[.5 * s, 1.1 * s], g=1.6, dir=Vector3.UP, spread=14, once=false, exp=0.0, sph=.35 * s, mat=FX.pmat("flame", Color(1, .5, .18), true, 1.5), grow=[[0, .5], [.25, 1.], [1, .1]]}); f.position = p; add_child(f); f.emitting = true
	var k := FX.particles({n=12, life=4.0, v=[1., 2.2], s=[1.2 * s, 2.6 * s], g=.5, dir=Vector3.UP, spread=14, once=false, exp=0.0, mat=FX.pmat("smoke", Color(.05, .05, .05, .5)), ramp=[[0., .2, 1.], [Color(1,1,1,0), Color(1,1,1,1), Color(1,1,1,0)]], grow=[[0, .4], [1, 1.8]]}); k.position = p + Vector3.UP * .8 * s; k.visibility_aabb = AABB(Vector3(-10, -2, -10), Vector3(20, 24, 20)); add_child(k); k.emitting = true
	lamp(p + Vector3.UP * .9, Color(1, .48, .16), 3.2 * s, 13 * s, true)
func air(box_: Vector3, col: Color, n: int, s := [.02, .05], g := -.05, v := [.1, .5], tex := "glow", add := true) -> GPUParticles3D:
	var a := FX.particles({n=n, life=7.0, v=v, s=s, g=g, spread=180, once=false, exp=0.0, box=box_, mat=FX.pmat(tex, col, add, 1.2), ramp=[[0., .2, .8, 1.], [Color(1,1,1,0), Color(1,1,1,1), Color(1,1,1,1), Color(1,1,1,0)]]}); a.visibility_aabb = AABB(-box_ * 1.5, box_ * 3); add_child(a); a.preprocess = 5; a.emitting = true; return a
func atmosphere(o: Dictionary) -> void:
	env = Environment.new(); var we := WorldEnvironment.new(); we.environment = env; add_child(we); var fp := not Cfg.mobile_renderer(); var q: int = Cfg.d.quality
	if o.has("top"):
		var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/sky.gdshader"); var nt := NoiseTexture2D.new(); nt.width = 256; nt.height = 256; nt.seamless = true; var fn := FastNoiseLite.new(); fn.frequency = .012; fn.fractal_octaves = 5; nt.noise = fn; sm.set_shader_parameter("noise", nt)
		for k in ["top", "horizon", "ground", "cloud", "glow", "cover"]: if o.has(k): sm.set_shader_parameter(k, Vector3(o[k].r, o[k].g, o[k].b) if o[k] is Color else o[k])
		var sk := Sky.new(); sk.sky_material = sm; sk.radiance_size = Sky.RADIANCE_SIZE_128; sk.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = sk; env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	else: env.background_mode = Environment.BG_COLOR; env.background_color = o.fog; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = o.amb; env.ambient_light_energy = o.get("ambe", 1.0) * (1.0 if fp else 1.6); env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_exposure = o.get("exp", 1.1); env.tonemap_white = 6
	env.fog_enabled = true; env.fog_light_color = o.fog; env.fog_density = o.get("fogd", .012); env.fog_sky_affect = o.get("fogsky", .35); env.fog_aerial_perspective = .3 if o.has("top") else 0.0; if o.has("fogh"): env.fog_height = o.fogh; env.fog_height_density = .12
	env.glow_enabled = q > 0; env.glow_intensity = .55; env.glow_bloom = .04; env.glow_hdr_threshold = 1.05; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT if false else Environment.GLOW_BLEND_MODE_ADDITIVE
	env.ssao_enabled = fp and q > 0; env.ssao_radius = .9; env.ssao_intensity = 2.2; env.adjustment_enabled = true; env.adjustment_contrast = 1.08; env.adjustment_saturation = o.get("sat", .88)
	if fp and q == 2: env.volumetric_fog_enabled = true; env.volumetric_fog_density = o.get("vol", .018); env.volumetric_fog_albedo = o.fog.lightened(.4); env.volumetric_fog_length = 55; env.fog_density *= .6
	if get("open") == true: env.fog_density *= o.get("open", 1.0); env.fog_sky_affect = .12; env.fog_aerial_perspective = .55
	if o.has("sun"): sun = DirectionalLight3D.new(); sun.light_color = o.sun; sun.light_energy = o.get("sune", 1.0); sun.rotation_degrees = o.get("sunr", Vector3(-28, 40, 0)); sun.shadow_enabled = Cfg.d.shadows > 0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q > 0 else DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = maxf(Cfg.shadow_dist(), 10); sun.shadow_blur = 1.4; sun.shadow_normal_bias = 3.0; sun.shadow_bias = .06; sun.light_angular_distance = .5 if q == 2 else 0.0; add_child(sun)
## Фінал: батчі -> MultiMesh, плитки -> меші, навігація -> bake.
func finalize() -> void:
	var vd := Cfg.view_dist(); var fr: float = FAR_FIR[Cfg.d.quality] * Cfg.d.view
	for k in batch:
		var n: String = k[0]; var o := Vector3(k[2].x, batch[k][0].origin.y, k[2].y)
		for p in Mat.prop("fir_far" if n == "fir_farx" else n, k[1]):
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = p[0]; mm.instance_count = batch[k].size()
			for i in mm.instance_count: var t: Transform3D = batch[k][i] * p[1]; t.origin -= o; mm.set_instance_transform(i, t)
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = o; var big: float = p[0].get_aabb().size.length(); mi.visibility_range_end = (vd * (1.0 if big > 6 else .7 if big > 2 else .42)) if big < 12 else 0.0
			if n == "fir_far" or n == "fir_farx": mi.visibility_range_begin = fr if n == "fir_far" else 0.0; mi.visibility_range_end = 0.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif n.begins_with("fir"): mi.visibility_range_end = fr
			elif n == "grass": mi.visibility_range_end = [24.0, 40.0, 58.0][Cfg.d.quality]; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif n in ["house", "cabin", "gasstation", "stall", "tent"]: mi.visibility_range_end = maxf(vd * 2.2, 150)
			if big < 1.0 or (big > 25 and Cfg.d.quality == 0): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
	for k in tiles: var mi := MeshInstance3D.new(); mi.mesh = tiles[k].commit(); add_child(mi)
	batch.clear(); tiles.clear()
func _nm() -> NavigationMesh: var nm := NavigationMesh.new(); nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS; nm.geometry_collision_mask = 1; nm.cell_size = .25; nm.cell_height = .1; nm.agent_radius = .5; nm.agent_height = 1.8; nm.agent_max_climb = .5; nm.agent_max_slope = 42; nm.region_min_size = 6; return nm
## Навігація плитками: спершу все поблизу старту, решта світу допікається у фоні під час гри.
func bake(at := Vector3.ZERO, first := 75.0) -> void:
	nav_geo = NavigationMeshSourceGeometryData3D.new(); NavigationServer3D.parse_source_geometry_data(_nm(), nav_geo, geo); var nx := ceili(bounds.size.x / NT); var nz := ceili(bounds.size.y / NT)
	for i in nx: for j in nz: nav_todo.append(Vector2(bounds.position.x + i * NT, bounds.position.y + j * NT))
	nav_todo.sort_custom(func(a, b): return (a + Vector2.ONE * NT * .5).distance_to(Vector2(at.x, at.z)) < (b + Vector2.ONE * NT * .5).distance_to(Vector2(at.x, at.z))); var need := nav_todo.filter(func(a): return (a + Vector2.ONE * NT * .5).distance_to(Vector2(at.x, at.z)) < first + NT * .5).size()
	while nav_done < need: _nav_step(4); await get_tree().process_frame
	for i in 90:
		await get_tree().physics_frame
		if NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, at).distance_to(at) < 3: break
func _nav_step(par: int) -> void:
	while nav_busy < par and not nav_todo.is_empty():
		var q: Vector2 = nav_todo.pop_front(); var nm := _nm(); nm.border_size = 1.25; nm.filter_baking_aabb = AABB(Vector3(q.x - 1.25, -12, q.y - 1.25), Vector3(NT + 2.5, 70, NT + 2.5)); nav_busy += 1
		NavigationServer3D.bake_from_source_geometry_data_async(nm, nav_geo, _nav_ok.bind(nm))
func _nav_ok(nm: NavigationMesh) -> void:
	nav_busy -= 1; nav_done += 1
	if nm.get_polygon_count() > 0 and is_inside_tree(): var r := NavigationRegion3D.new(); r.navigation_mesh = nm; add_child(r)
func nav_step() -> void: if nav_geo and (nav_busy > 0 or not nav_todo.is_empty()): _nav_step(1)
## Те саме, але якщо плитка навігації ще не готова — лишає точку на місці.
func nav_at(p: Vector3, m := 5.0) -> Vector3: var q := nav_near(p); return q if q.distance_to(p) < m else p
func nav_near(p: Vector3) -> Vector3: return NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, p)
func update_lamps(dt: float) -> void:
	flick += dt
	for l in lamps:
		if not is_instance_valid(l[0]): continue
		var k: float = 1.0 if power or l[1] < 0 else 0.0; if l[2]: k *= .72 + .28 * sin(flick * 11 + l[3]) * sin(flick * 7.3 + l[3] * 2) - (0.6 if fmod(flick + l[3], 5.3) < .12 else 0.0)
		l[0].light_energy = absf(l[1]) * maxf(k, 0)
func live_settings() -> void:
	if sun: sun.shadow_enabled = Cfg.d.shadows > 0; sun.directional_shadow_max_distance = maxf(Cfg.shadow_dist(), 10)
	if env: env.glow_enabled = Cfg.d.quality > 0; env.ssao_enabled = Cfg.d.quality > 0 and not Cfg.mobile_renderer()
## Крок на бордюр/сходинку для капсульних персонажів. Повертає висоту підйому.
static func step_up(b: CharacterBody3D, dt: float, h := .42) -> float:
	var v := Vector3(b.velocity.x, 0, b.velocity.z); if not b.is_on_floor() or v.length() < .3: return 0.0
	var x := b.global_transform; var m := v * dt; if not b.test_move(x, m) or b.test_move(x, Vector3.UP * h): return 0.0
	x.origin.y += h; var f := v.normalized() * maxf(m.length(), .14); if b.test_move(x, f): return 0.0
	x.origin += f; var c := KinematicCollision3D.new(); if not b.test_move(x, Vector3.DOWN * h, c) or c.get_normal().y < .7: return 0.0
	var r := h - c.get_travel().length(); if r < .02: return 0.0
	b.global_position += Vector3.UP * (r + .01) + f * .5; return r
