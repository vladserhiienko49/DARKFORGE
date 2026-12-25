class_name Grenade extends RigidBody3D
var level
var t := 2.6
func launch(v: Vector3, l) -> void:
	level = l; linear_velocity = v; angular_velocity = Vector3(8, 3, 5)
func _init() -> void:
	collision_layer = 0; collision_mask = 1; mass = .5; var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = .07; c.shape = s; add_child(c); physics_material_override = PhysicsMaterial.new(); physics_material_override.bounce = .35; linear_damp = .3; angular_damp = 1.5; continuous_cd = true
	var g: Node3D = load("res://assets/weapons/grenade.glb").instantiate(); Mat.apply(g); add_child(g)
func _physics_process(dt: float) -> void:
	t -= dt
	if t <= 0: level.explode(global_position, 6.5, 230, level.player); queue_free()
