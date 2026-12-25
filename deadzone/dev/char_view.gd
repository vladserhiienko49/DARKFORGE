extends SceneTree
# godot --path . -s dev/char_view.gd -- <out.png> name:anim:time ...
func _initialize():
	await process_frame
	var a = OS.get_cmdline_user_args(); var w = Node3D.new(); root.add_child(w)
	var env = WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(.25,.27,.3); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color(.6,.65,.75); var gm = StandardMaterial3D.new(); gm.albedo_color = Color(.3,.3,.3); env.environment.ambient_light_energy=.6; env.environment.tonemap_mode = Environment.TONE_MAPPER_ACES; w.add_child(env)
	var l = DirectionalLight3D.new(); l.rotation_degrees = Vector3(-40,30,0); l.light_energy=1.8; l.shadow_enabled = true; w.add_child(l)
	var fl = MeshInstance3D.new(); fl.mesh = PlaneMesh.new(); fl.mesh.size = Vector2(40,40); fl.material_override = gm; w.add_child(fl)
	var x = 0.0; var maxh = 1.0; var it = a.slice(1); var face = "face" in it; it.erase("face")
	for s in it:
		var p = s.split(":"); var n = load("res://assets/characters/%s.glb" % p[0]).instantiate(); w.add_child(n); var sk = n.find_children("*","Skeleton3D")[0]
		var h = sk.get_bone_global_rest(sk.find_bone("Head")).origin.y * 1.15; maxh = max(maxh, h); x += h*.5; n.position.x = x; x += h*.5; n.rotation_degrees.y = float(p[3]) if p.size()>3 else 15.0
		for m in n.find_children('*','MeshInstance3D'):
			for i in m.mesh.get_surface_count():
				var mt = m.mesh.surface_get_material(i); if mt.resource_name in ['bone','gear']: mt.vertex_color_use_as_albedo = true; mt.vertex_color_is_srgb = true; mt.albedo_color = Color.WHITE
		var ap = n.find_children("*","AnimationPlayer")[0]
		if p[1] != "rest": ap.play(p[1]); ap.seek(float(p[2]), true); ap.speed_scale = 0
	var c = Camera3D.new(); w.add_child(c); c.fov = 30; var d = max(maxh/ .5, x / 1.0) * 1.05; c.position = Vector3(x/2, maxh*.62, d); c.look_at(Vector3(x/2, maxh*.47, 0))
	if face: c.fov = 20; c.position = Vector3(x/2, maxh*.9, 7.0); c.look_at(Vector3(x/2, maxh*.83,0))
	for i in 6: await process_frame
	root.get_texture().get_image().save_png(a[0]); quit()
