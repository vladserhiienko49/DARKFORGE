extends GPUParticles3D
var offset := Vector3.ZERO
func _process(_d: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c: global_position = c.global_position + offset - c.global_basis.z * 5
