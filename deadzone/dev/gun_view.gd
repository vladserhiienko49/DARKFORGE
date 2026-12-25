extends SceneTree
# -s dev/gun_view.gd -- <тека> <зброя:стан:час[:ads]> ...   стенд рук і зброї
class Stub extends Node3D:
	func noise(_a, _b, _c := false): pass
	func shoot(_a, _b, _c, _d, _e): pass
	func squad_command(): pass
func _initialize():
	await process_frame
	var a = OS.get_cmdline_user_args(); var w = Stub.new(); root.add_child(w); root.get_node("FX").setup(w)
	var e = WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(.32,.34,.36); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(.6,.65,.75); e.environment.ambient_light_energy = .5; e.environment.tonemap_mode = Environment.TONE_MAPPER_ACES; w.add_child(e)
	var l = DirectionalLight3D.new(); l.rotation_degrees = Vector3(-38, 35, 0); l.light_energy = 1.6; w.add_child(l)
	var ids = []; for s in a.slice(1): if not s.split(":")[0] in ids: ids.append(s.split(":")[0])
	var sb = StaticBody3D.new(); var cs = CollisionShape3D.new(); cs.shape = BoxShape3D.new(); cs.shape.size = Vector3(50, 1, 50); sb.position.y = -.5; sb.add_child(cs); w.add_child(sb)
	root.get_node("Game").s.loadout = ids; for i in ids: root.get_node("Game").s.weapons[i] = {dmg=0, mag=0, stab=0}
	var p = load("res://player/player.gd").new(); p.level = w; w.add_child(p); p.use_touch = true; await process_frame; await process_frame; p.set_process(false); p.set_physics_process(false); var n = 0
	for s in a.slice(1):
		var q = s.split(":"); var g = p.gun; for x in g.slots: x.node.visible = false
		g.cur = ids.find(q[0]); g.w().node.visible = true; g.ads = 1.0 if q.size() > 3 else 0.0; p.sprint_k = 0.0; g.state = q[1]; g.t = float(q[2]); g.kick = 0; g.next_slot = -1; g.bolt = 0
		p.cam.fov = p.gun.w().def.fov if q.size() > 3 else 78.0
		if q[1] == "sprint": g.state = "ready"; p.sprint_k = 1.0
		g._pose(.0, g.w()); for i in 3: await process_frame
		root.get_texture().get_image().save_jpg("%s/%02d_%s_%s%s.jpg" % [a[0], n, q[0], q[1], "_ads" if q.size() > 3 else ""], .9); n += 1
	quit()
