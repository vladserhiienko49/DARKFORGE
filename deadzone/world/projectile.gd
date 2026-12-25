class_name Projectile extends Node3D
var level
var kind := "orb"
var vel := Vector3.ZERO
var dmg := 20.0
var tgt: Node3D
var life := 6.0
func _ready() -> void:
	if kind == "orb":
		var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * 1.1; var mt := FX.pmat("glow", Color(.25, .8, 1), true, 5); mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; q.material = mt; m.mesh = q; add_child(m); var l := OmniLight3D.new(); l.light_color = Color(.2, .7, 1); l.light_energy = 2.5; l.omni_range = 7; add_child(l); Sfx.at("charge", global_position, -6, 1.5, 40)
	else: var r := Mat.node("rubble_b"); r.scale = Vector3(.75, 2.0, .75); add_child(r)
func _physics_process(dt: float) -> void:
	life -= dt; if kind == "orb": if is_instance_valid(tgt): vel = vel.lerp((tgt.global_position + Vector3.UP * 1.2 - global_position).normalized() * vel.length(), dt * .9)
	else: vel.y -= 13 * dt; rotation += Vector3(4, 2, 1) * dt
	var a := global_position; var b := a + vel * dt; var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)); global_position = b; var hit := false
	for n in get_tree().get_nodes_in_group("friend"): if not n.dead and (n.global_position + Vector3.UP).distance_to(b) < (1.0 if kind == "orb" else 1.6): hit = true
	if hit or r or life <= 0:
		if kind == "orb": FX.burst("plasma", a, Vector3.UP, 1.6); FX.flash(a, Color(.2, .7, 1), 6, 9, .2); Sfx.at("hit_metal1", a, 0, .7)
		else: FX.burst("dust", a, Vector3.UP, 4); FX.burst("debris", a, Vector3.FORWARD); Sfx.rnd("step_heavy", 4, a, 8, 80); level.player.shake(clampf(1 - level.player.global_position.distance_to(a) / 15, 0, .8))
		for n in get_tree().get_nodes_in_group("friend"): var d: float = (n.global_position + Vector3.UP).distance_to(a); var rad := 1.8 if kind == "orb" else 3.4; if d < rad: n.damage(dmg * (1 - d / rad * .5), a, self); if kind == "rock": n.push((n.global_position - a).normalized() * 7 + Vector3.UP * 3)
		queue_free()
