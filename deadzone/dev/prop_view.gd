extends SceneTree
# -s dev/prop_view.gd -- <тека> <розмір> [icon] <об'єкти...>  огляд моделей; icon — прозорі іконки
func _initialize():
	await process_frame
	var a = OS.get_cmdline_user_args(); var sz := int(a[1]); var ic = a[2] == "icon"; var M = root.get_node("Mat"); var sv = SubViewport.new(); sv.size = Vector2i(sz, sz); sv.transparent_bg = ic; sv.own_world_3d = true; sv.msaa_3d = Viewport.MSAA_4X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(sv)
	var e = WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_CLEAR_COLOR if ic else Environment.BG_COLOR; e.environment.background_color = Color(.42,.46,.50); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(.7,.78,.9); e.environment.ambient_light_energy = .6; e.environment.tonemap_mode = Environment.TONE_MAPPER_ACES; sv.add_child(e)
	for q in [[Vector3(-38, 35, 0), 2.0, Color(1,.93,.84)], [Vector3(-15, -140, 0), .9, Color(.6,.75,1)]]: var l = DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_energy = q[1]; l.light_color = q[2]; l.shadow_enabled = not ic; sv.add_child(l)
	var c = Camera3D.new(); c.fov = 30; c.far = 500; sv.add_child(c); c.current = true
	for n in a.slice(3 if ic else 2):
		var o = M.node(n); sv.add_child(o); var bb = AABB(); var f = true
		for m in o.get_children(): var x = m.transform * m.mesh.get_aabb(); bb = x if f else bb.merge(x); f = false
		var r = bb.size.length() * .5; c.position = bb.get_center() + Vector3(.75, .45, -1).normalized() * r / sin(deg_to_rad(15)) * (.92 if not ic else .95); c.look_at(bb.get_center()); c.near = r * .05
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw; sv.get_texture().get_image().save_png("%s/%s.png" % [a[0], n]); o.free()
	quit()
