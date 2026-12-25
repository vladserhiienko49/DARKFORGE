extends Node
## Матеріали за іменем (спільні текстури для всіх моделей) + кеш мешів/колізій об'єктів.
const T := "res://assets/textures/"
# name: [текстура, тінт, metal, rough, uv]
const DEF := {
	concrete=["concrete", Color(.80,.79,.76), 0, 1, 1], panel=["panel", Color(.80,.80,.78), 0, 1, 1], brick=["brick", Color(.85,.82,.80), 0, 1, 1.2], plaster=["plaster", Color(.80,.78,.74), 0, 1, 1], asphalt=["asphalt", Color(.95,.95,.97), 0, 1, 1], dirt=["dirt", Color(.8,.8,.8), 0, 1, 1], rubble=["rubble", Color(.8,.79,.77), 0, 1, 1],
	rust=["rust", Color(.8,.78,.76), .8, 1, 1], paint=["paint", Color(.72,.74,.70), .1, 1, 1], paint_dark=["paint", Color(.16,.18,.18), .3, 1, 1], paint_blue=["paint", Color(.22,.32,.40), .2, 1, 1], corrug=["corrug", Color(.62,.64,.63), .4, 1, .35], metal_dark=["rust", Color(.28,.29,.30), .7, .9, 1], metal_door=["paint", Color(.30,.32,.30), .4, 1, .6],
	carpaint=["paint", Color(.45,.12,.10), .25, .62, .5], mil_paint=["paint", Color(.24,.27,.17), .1, .95, .8], gen_yellow=["paint", Color(.72,.48,.08), .1, .8, .8], white=["paint", Color(.80,.80,.77), 0, .7, .5], med_red=["paint", Color(.58,.06,.05), 0, .7, .3], train=["paint", Color(.16,.30,.42), .3, .7, .4], stripe=["paint", Color(.80,.55,.05), 0, .8, 1.5],
	tiles=["tiles", Color(.86,.88,.86), 0, 1, 1], labwall=["labwall", Color(.85,.87,.88), .1, 1, 1], labfloor=["labfloor", Color(.8,.82,.84), .1, 1, 1], wood=["wood", Color(.85,.82,.78), 0, 1, 1], frame=["wood", Color(.55,.55,.52), 0, 1, 1], bark=["wood", Color(.40,.37,.34), 0, 1, 1.5], cardboard=["fabric", Color(.62,.46,.30), 0, 1, 1], sandbag=["fabric", Color(.62,.54,.38), 0, 1, 2], canvas=["fabric", Color(.34,.37,.24), 0, 1, 1.5], flesh=["flesh", Color(1,.95,.95), 0, 1, 1],
	gravel=["gravel", Color(.85,.84,.82), 0, 1, 1], ph_boulder_01=["ph_boulder_01", Color(.62,.70,.80), 0, 1, 1], ph_rock_face_01=["ph_rock_face_01", Color(.66,.73,.80), 0, 1, 1], ph_tree_stump_01=["ph_tree_stump_01", Color(.8,.8,.8), 0, 1, 1], ph_dead_tree_trunk=["ph_dead_tree_trunk", Color(.8,.8,.8), 0, 1, 1], ph_barrel_stove=["ph_barrel_stove", Color.WHITE, 1, 1, 1], ph_outdoor_table_chair_set_01_chair=["ph_outdoor_table_chair_set_01_chair", Color(.8,.8,.8), .2, 1, 1], ph_outdoor_table_chair_set_01_table=["ph_outdoor_table_chair_set_01_table", Color(.8,.8,.8), .2, 1, 1],
	org_red=["flesh", Color(.95,.42,.38), 0, .45, 2], org_dark=["flesh", Color(.36,.13,.14), 0, .4, 2], org_pink=["flesh", Color(1.35,.95,.92), 0, .5, 2], org_white=["flesh", Color(1.9,1.75,1.55), 0, .35, 2], org_gold=["flesh", Color(1.6,1.15,.42), 0, .4, 2], org_violet=["flesh", Color(.95,.62,1.15), 0, .42, 2],
}
const FLAT := {black=[Color(.025,.026,.028), .1, .75], black_gloss=[Color(.02,.02,.022), 0, .32], rubber=[Color(.028,.028,.028), 0, .92], window=[Color(.022,.028,.032), .2, .10]}
const EMIT := {window_lit=[Color(1,.62,.28), 1.3], lamp=[Color(.95,.93,.85), .25], lamp_warm=[Color(1,.70,.35), 3.0], lamp_dim=[Color(.9,.95,1), .7], lamp_red=[Color(1,.06,.04), .18], lamp_green=[Color(.15,1,.3), 1.6], lamp_blue=[Color(.2,.5,1), 1.8], screen=[Color(.12,.65,.55), .9], screen_red=[Color(1,.1,.05), 2.5], bio_glow=[Color(.25,1,.55), 3.0], pustule=[Color(.75,.55,.08), .12], org_iris=[Color(1,.62,.05), .5], org_ember=[Color(1,.30,.05), 1.6], bio_blue=[Color(.12,.7,1), 2.4]}
const WPN := {wpn_metal=["wpn_metal", Color(.42,.43,.45), 1.0, .95, .55], wpn_steel=["wpn_metal", Color(1.5,1.5,1.5), 1.0, .75, .4], wpn_polymer=["wpn_polymer", Color(.62,.62,.64), 0.0, 1.0, .12], wpn_wood=["wpn_wood", Color(.80,.72,.66), 0.0, 1.0, .1], wpn_bakelite=["wpn_wood", Color(.62,.34,.24), 0.0, .75, .15], wpn_rubber=["wpn_polymer", Color(.25,.25,.25), 0.0, 1.2, 0.], wpn_brass=["wpn_metal", Color(3.2,2.3,1.0), 1.0, .6, .3], wpn_black=["wpn_metal", Color(.12,.12,.13), .4, 1.2, 0.], wpn_green=["wpn_polymer", Color(1.35,1.45,.95), 0.0, 1.0, .25], wpn_shell=["wpn_polymer", Color(3.0,.35,.3), 0.0, .6, .1], wpn_glass=["wpn_metal", Color(.10,.18,.28), .3, .12, 0.]}
const LEAF := {leaf_fir=Color(.98,.88,.86), leaf_grass=Color(.80,.84,.82)}
var mats := {}
var props := {}
var shapes := {}
var wsh: Shader = preload("res://shaders/weapon.gdshader")

func tex(n: String) -> Texture2D: return load(T + n)
func mat(n: String, tint := Color(0, 0, 0, 0)) -> Material:
	var key := n if tint.a == 0 else n + tint.to_html()
	if mats.has(key): return mats[key]
	var m: Material
	if DEF.has(n):
		var q: Array = DEF[n]; var s := StandardMaterial3D.new(); s.albedo_texture = tex(q[0] + "_a.jpg"); s.albedo_color = q[1] if tint.a == 0 else tint; s.normal_enabled = true; s.normal_texture = tex(q[0] + "_n.png"); var o := tex(q[0] + "_o.jpg")
		s.ao_enabled = true; s.ao_texture = o; s.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED; s.roughness_texture = o; s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN; s.roughness = q[3]; s.metallic = q[2]
		if q[2] > 0: s.metallic_texture = o; s.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE; if q[0] == "paint": s.metallic_texture = null
		s.uv1_scale = Vector3.ONE * q[4]; s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; m = s
		if n == "canvas": s.cull_mode = BaseMaterial3D.CULL_DISABLED
	elif FLAT.has(n): var q: Array = FLAT[n]; var s := StandardMaterial3D.new(); s.albedo_color = q[0]; s.metallic = q[1]; s.roughness = q[2]; m = s
	elif EMIT.has(n): var q: Array = EMIT[n]; var s := StandardMaterial3D.new(); s.albedo_color = q[0] * .5; s.emission_enabled = true; s.emission = q[0]; s.emission_energy_multiplier = q[1]; s.roughness = .3; m = s
	elif WPN.has(n): m = weapon_mat(n, 0.0)
	elif n.begins_with("leaf_"): m = ShaderMaterial.new(); m.shader = load("res://shaders/leaf.gdshader"); m.set_shader_parameter("tex", tex(n + ".png")); m.set_shader_parameter("sway", 0.0 if n.ends_with("_far") else .10 if n == "leaf_grass" else .06); m.set_shader_parameter("tint", LEAF.get(n, Color.WHITE))
	elif n == "chainlink": var s := StandardMaterial3D.new(); s.albedo_texture = tex("chainlink_a.png"); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; s.alpha_scissor_threshold = .4; s.uv1_scale = Vector3(6, 6, 6); s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.metallic = .6; s.roughness = .5; m = s
	elif n in ["glass", "tank_glass"]:
		var s := StandardMaterial3D.new(); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_color = Color(.5,.6,.62,.16) if n == "glass" else Color(.15,.9,.55,.28); s.roughness = .06; s.metallic = .1; s.cull_mode = BaseMaterial3D.CULL_DISABLED; if n == "tank_glass": s.emission_enabled = true; s.emission = Color(.05,.55,.3); s.emission_energy_multiplier = .8
		m = s
	else: m = StandardMaterial3D.new(); m.albedo_color = Color(.4,.4,.4); push_warning("матеріал? " + n)
	m.resource_name = n; mats[key] = m; return m

func weapon_mat(n: String, fov: float) -> ShaderMaterial:
	var key := "%s@%d" % [n, int(fov)]; if mats.has(key): return mats[key]
	var q: Array = WPN[n]; var m := ShaderMaterial.new(); m.shader = wsh; m.resource_name = n
	if n == "wpn_glass": m.shader = load("res://shaders/lens.gdshader"); m.set_shader_parameter("view_fov", fov); mats[key] = m; return m
	m.set_shader_parameter("tex", tex(q[0] + "_a.jpg")); m.set_shader_parameter("nrm", tex(q[0] + "_n.png")); m.set_shader_parameter("orm", tex(q[0] + "_o.jpg")); m.set_shader_parameter("tint", q[1]); m.set_shader_parameter("metal", q[2]); m.set_shader_parameter("rough", q[3]); m.set_shader_parameter("wear", q[4]); m.set_shader_parameter("uv_scale", 1.2); m.set_shader_parameter("view_fov", fov); mats[key] = m; return m

## Замінює імпортовані матеріали-заглушки на матеріали бібліотеки.
func apply(n: Node, view_fov := 0.0) -> Node:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var sm := mi.mesh.surface_get_material(i); var nm := sm.resource_name if sm else ""
			if WPN.has(nm): mi.set_surface_override_material(i, weapon_mat(nm, view_fov))
			elif nm in ["skin", "cloth", "bone", "gear", "glow"]:
				if nm in ["bone", "gear"]: sm.vertex_color_use_as_albedo = true; sm.vertex_color_is_srgb = true; sm.albedo_color = Color.WHITE
				if nm == "glow": sm.emission_enabled = true; sm.emission = Color(.1, .75, 1); sm.emission_energy_multiplier = 4
				if nm == "skin" and sm.emission_enabled: sm.emission_energy_multiplier = 3.0
			elif nm != "": mi.set_surface_override_material(i, mat(nm))
	return n

## Меші об'єкта: [[Mesh, Transform3D], ...] з уже призначеними матеріалами.
func prop(n: String, tint := Color(0, 0, 0, 0)) -> Array:
	var key := n + (tint.to_html() if tint.a > 0 else ""); if props.has(key): return props[key]
	var sc: Node = load("res://assets/props/%s.glb" % n).instantiate(); var out := []
	for mi: MeshInstance3D in sc.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh if tint.a == 0 else mi.mesh.duplicate()
		for i in m.get_surface_count(): var nm := m.surface_get_material(i).resource_name; m.surface_set_material(i, mat(nm, tint if nm == "carpaint" else Color(0, 0, 0, 0)))
		out.append([m, mi.transform, mi.name])
	sc.free(); props[key] = out; return out
func shape(n: String, kind: String) -> Array:
	var key := n + kind; if shapes.has(key): return shapes[key]
	var out := []
	if kind == "box":
		var bb := AABB(); var first := true
		for p in prop(n): var a: AABB = p[1] * p[0].get_aabb(); bb = a if first else bb.merge(a); first = false
		var s := BoxShape3D.new(); s.size = bb.size; out.append([s, Transform3D(Basis(), bb.get_center())])
	else: for p in prop(n): out.append([p[0].create_convex_shape(true, true) if kind == "convex" else p[0].create_trimesh_shape(), p[1]])
	shapes[key] = out; return out
func node(n: String, tint := Color(0, 0, 0, 0)) -> Node3D:
	var r := Node3D.new()
	for p in prop(n, tint): var mi := MeshInstance3D.new(); mi.mesh = p[0]; mi.transform = p[1]; mi.name = p[2]; r.add_child(mi)
	return r
