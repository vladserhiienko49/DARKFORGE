class_name Turret extends Node3D
var level
var life := 40.0
var dmg := 16.0
var cd := 0.0
var target: Node3D
var hd: Node3D
var scan := 0.0
var permanent := false
func _ready() -> void:
	add_to_group("turret"); var m := Mat.node("turret"); m.rotation.y = PI; add_child(m); hd = m.get_node("Head"); Sfx.at("equip", global_position)
func _process(dt: float) -> void:
	if not permanent: life -= dt; if life <= 0: FX.burst("sparks", global_position + Vector3.UP, Vector3.UP); queue_free(); return
	cd -= dt; scan -= dt
	if scan <= 0:
		scan = .3; target = null; var b := 24.0; var sp := get_world_3d().direct_space_state
		for z in get_tree().get_nodes_in_group("enemy"): var d: float = z.global_position.distance_to(global_position); if d < b and not z.cloaked and sp.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.1, z.global_position + Vector3.UP, 1)).is_empty(): b = d; target = z
	if is_instance_valid(target) and target.st != "dead":
		var v := target.global_position + Vector3.UP * .1 - global_position; hd.rotation.y = lerp_angle(hd.rotation.y, atan2(v.x, v.z), 1 - exp(-10 * dt))
		if cd <= 0: cd = .13; var o := global_position + Vector3.UP * 1.02; var dir: Vector3 = (target.bpos("Chest") - o).normalized(); level.shoot(o, (dir + Vector3(randfn(0, .02), randfn(0, .02), randfn(0, .02))).normalized(), {id="turret", dmg=dmg, range=30.0, pellets=1, ally=true}, self, o + dir * .8); Sfx.at("shot_turret", o, -9, randf_range(.95, 1.05), 60); FX.flash(o + dir, Color(1, .75, .4), 1.6, 5)
