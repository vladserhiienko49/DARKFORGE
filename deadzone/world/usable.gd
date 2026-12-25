class_name Usable extends Node3D
## Будь-який об'єкт взаємодії (E / кнопка на екрані).
var use_h := .5; var use_r := 2.4; var use_time := .35
var text := "ВЗЯТИ"
var cb: Callable
var once := true
var off := false
var gate: Callable
func _init(t := "", c := Callable(), time := .35, h := .5) -> void: text = t; cb = c; use_time = time; use_h = h; add_to_group("usable")
func can_use(p) -> bool: return not off and (not gate.is_valid() or gate.call(p))
func use_text() -> String: return text
func use(p) -> void:
	if once: off = true
	cb.call(p, self)
func open_lid() -> void: var l := find_child("Lid", true, false); if l: create_tween().tween_property(l, "position", l.position + Vector3(.12, -.02, .42), .3); create_tween().tween_property(l, "rotation_degrees:x", 38, .3)
