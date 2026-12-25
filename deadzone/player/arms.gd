class_name ViewArms extends Node3D
## Скіновані руки від першої особи; кисті тягнуться до реальних точок хвата зброї через двокісткову IK.
var sk: Skeleton3D
var b := {}
var J := {}
const NAMES := ["UpperArm", "LowerArm", "Hand", "Fingers", "FingerTips", "Thumb"]
func _ready() -> void:
	var m: Node3D = load("res://assets/characters/arms.glb").instantiate(); add_child(m); m.rotation.y = PI
	sk = m.find_children("*", "Skeleton3D", true, false)[0]
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3.ONE * -3, Vector3.ONE * 6); mi.layers = 2
		for i in mi.mesh.get_surface_count(): var mt: StandardMaterial3D = mi.mesh.surface_get_material(i).duplicate(); mt.use_z_clip_scale = true; mt.z_clip_scale = .25; mt.use_fov_override = true; mt.fov_override = 58; mi.set_surface_override_material(i, mt)
	for i in sk.get_bone_count(): b[sk.get_bone_name(i)] = i; J[sk.get_bone_name(i)] = sk.get_bone_global_rest(i).origin
	sk.set_bone_global_pose(b.Chest, Transform3D(Basis.from_scale(Vector3.ONE * .001), Vector3(0, -.6, .1)))
static func rot(a: Vector3, c: Vector3) -> Basis: return Basis(Quaternion(a.normalized(), c.normalized()))
static func frame(d: Vector3, n: Vector3) -> Basis: d = d.normalized(); n = (n - d * n.dot(d)).normalized(); return Basis(d, n, d.cross(n))
## palm — точка хвата, dir — напрям кисті, nrm — куди дивиться долоня (усе у просторі цього вузла, -Z вперед)
func pose(s: String, shoulder: Vector3, palm: Vector3, dir: Vector3, nrm: Vector3, curl: float, pole: Vector3, thumb := .4) -> void:
	var F := Basis(Vector3.UP, PI); shoulder = F * shoulder; palm = F * palm; dir = F * dir; nrm = F * nrm; pole = F * pole
	var sg := 1.0 if s == "L" else -1.0; var d0: Vector3 = (J["Fingers" + s] - J["Hand" + s]).normalized(); var n0 := Vector3(d0.y * sg, -d0.x * sg, 0).normalized(); var H := frame(dir, nrm) * frame(d0, n0).inverse()
	var hl: float = J["Fingers" + s].distance_to(J["Hand" + s]); var wrist := palm - H * d0 * hl * .85 - H * n0 * .035
	var a: float = J["LowerArm" + s].distance_to(J["UpperArm" + s]); var l: float = J["Hand" + s].distance_to(J["LowerArm" + s]); var v := wrist - shoulder; var D := clampf(v.length(), .1, (a + l) * .997); 
	if v.length() > D: shoulder = wrist - v.normalized() * D; v = wrist - shoulder
	var n := v.normalized(); var q := (pole - n * pole.dot(n)).normalized(); var ca := clampf((a * a + D * D - l * l) / (2 * a * D), -1, 1); var el := shoulder + n * a * ca + q * a * sqrt(1 - ca * ca)
	var up := rot(J["LowerArm" + s] - J["UpperArm" + s], el - shoulder); var lo := rot(J["Hand" + s] - J["LowerArm" + s], wrist - el)
	el.z = maxf(el.z, .10); lo = rot(J["Hand" + s] - J["LowerArm" + s], wrist - el)   # лікоть завжди перед камерою, плече згорнуте в нього
	var nul := Basis.from_scale(Vector3.ONE * .001); sk.set_bone_global_pose(b["Shoulder" + s], Transform3D(nul, el)); sk.set_bone_global_pose(b["UpperArm" + s], Transform3D(nul, el)); sk.set_bone_global_pose(b["LowerArm" + s], Transform3D(lo, el)); sk.set_bone_global_pose(b["Hand" + s], Transform3D(H, wrist))
	sk.set_bone_pose_rotation(b["Fingers" + s], Quaternion(Vector3(0, 0, -sg), curl * 1.25)); sk.set_bone_pose_rotation(b["FingerTips" + s], Quaternion(Vector3(0, 0, -sg), curl * 1.45)); sk.set_bone_pose_rotation(b["Thumb" + s], Quaternion(n0, -sg * thumb) * Quaternion(d0, sg * thumb))
