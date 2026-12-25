class_name Cine extends CanvasLayer
## Рушій катсцен: власна камера з рухом, актори з анімаціями, субтитри, світло, музика, пропуск.
## Сцена — звичайна корутина: await c.shot(...). Після пропуску всі await повертаються миттєво.
signal finished
static var on := true
var host                       ## Level або меню
var cam: Camera3D
var from: Transform3D
var fov0 := 75.0
var back := true               ## плавно повернутись до камери гравця
var skip := false
var tr_p := Vector3.INF
var t := 0.0
var shake_k := 0.0
var bars := 0.0
var tops: Array = []
var sub: Label
var who: Label
var card: Label
var card2: Label
var black: ColorRect
var btn: Button
var junk: Array = []
var track: Node3D              ## кого тримати в центрі кадру (поверх заданої точки)
var used: Array = []           ## [npc/zombie, початкова трансформація]
var base := Transform3D()
var prev: Camera3D
static func run(h, fn: Callable) -> void:
	var c := Cine.new(); c.host = h; h.add_child(c); await c._begin(); await fn.call(c); await c._end()
func _ready() -> void:
	layer = 30; process_mode = Node.PROCESS_MODE_ALWAYS; var root := Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.theme = UI.theme; root.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(root)
	black = ColorRect.new(); black.color = Color.BLACK; black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; black.modulate.a = 0; root.add_child(black)
	for i in 2: var b := ColorRect.new(); b.color = Color.BLACK; b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE); b.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(b); tops.append(b)
	var v := UI.vbox(2); v.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); v.offset_top = -168; v.offset_bottom = -92; v.offset_left = 120; v.offset_right = -120; v.alignment = BoxContainer.ALIGNMENT_END; v.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(v)
	who = UI.shade(UI.label("", 17, UI.AMB, UI.headm)); who.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; sub = UI.shade(UI.label("", 24, UI.INK, null, true)); sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(who); v.add_child(sub)
	card = UI.shade(UI.label("", 76, UI.INK, UI.head)); card2 = UI.shade(UI.label("", 21, UI.AMB, UI.headm)); for a in [[card, -60], [card2, 32]]: a[0].set_anchors_preset(Control.PRESET_HCENTER_WIDE); a[0].horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; a[0].offset_top = a[1]; a[0].modulate.a = 0; a[0].mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(a[0])
	var q := UI.safe(get_viewport().get_visible_rect().size); btn = UI.button("ПРОПУСТИТИ" if Cfg.touch else "ПРОПУСТИТИ  [ПРОБІЛ]", do_skip, 0, 44); btn.focus_mode = Control.FOCUS_NONE; btn.set_anchors_preset(Control.PRESET_TOP_RIGHT); btn.grow_horizontal = Control.GROW_DIRECTION_BEGIN; btn.offset_right = -24 - q[2]; btn.offset_top = 16 + q[1]; btn.modulate.a = .8; root.add_child(btn)
func _begin() -> void:
	if host.has_method("freeze"): host.freeze(true)
	prev = get_viewport().get_camera_3d(); from = prev.global_transform; fov0 = prev.fov; cam = Camera3D.new(); host.add_child(cam); cam.far = 1500; cam.near = .06; cam.global_transform = from; base = from; cam.fov = fov0; cam.current = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	await get_tree().process_frame
func _end() -> void:
	sub.text = ""; who.text = ""; btn.visible = false
	if skip: await fade(1, .18, true)
	if is_instance_valid(prev):
		from = prev.global_transform
		if back and not skip: var a := base; var f := cam.fov; await _run(.9, func(k): base = a.interpolate_with(from, k); cam.fov = lerpf(f, fov0, k); bars = 1 - k)
		prev.current = true
	for a in used: if is_instance_valid(a[0]): _release(a)
	for n in junk: if is_instance_valid(n): n.queue_free()
	cam.queue_free(); if host.has_method("freeze"): host.freeze(false)
	bars = 0; card.visible = false; card2.visible = false; finished.emit(); if black.modulate.a > .01: await fade(0, .4, true)
	queue_free()
func do_skip() -> void: skip = true
func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pause") or e is InputEventKey and e.pressed and e.physical_keycode in [KEY_SPACE, KEY_ENTER, KEY_E, KEY_ESCAPE]: do_skip(); get_viewport().set_input_as_handled()
func _process(dt: float) -> void:
	t += dt; shake_k = maxf(0, shake_k - dt * .8); if bars < 1 and btn.visible: bars = move_toward(bars, 1, dt * 1.6)
	var h := get_viewport().get_visible_rect().size.y * .105 * smoothstep(0, 1, bars); tops[0].offset_bottom = h; tops[1].offset_top = -h
	if is_instance_valid(cam): var s := shake_k * shake_k; cam.global_transform = base * Transform3D(Basis.from_euler(Vector3(sin(t * 1.1) * .0032 + sin(t * 29) * s * .03, cos(t * .83) * .0036 + sin(t * 25 + 1) * s * .03, sin(t * .6) * .002 + sin(t * 21) * s * .03)), Vector3(sin(t * .7), cos(t * .9), 0) * .008)
func _run(d: float, fn: Callable) -> void:
	var q := 0.0
	while q < d and not skip and is_inside_tree(): fn.call(smoothstep(0, 1, q / d)); await get_tree().process_frame; q += get_process_delta_time()
	if is_inside_tree(): fn.call(1.0)

# --- мова сцени ---
func at(p: Vector3, look: Vector3) -> Transform3D: return Transform3D(Basis(), p).looking_at(look, Vector3.UP if absf((look - p).normalized().y) < .98 else Vector3.RIGHT)
## Кадр: камера їде з p0 (дивиться на l0) у p1 (на l1) за d секунд. blend — плавний вхід із попереднього кадру.
func shot(p0: Vector3, l0: Vector3, p1: Vector3, l1: Vector3, d: float, fov := 45.0, line := "", name_ := "", blend := 0.0) -> void:
	if skip: return
	if line != "": say(line, name_)
	var a := base; var f0 := cam.fov
	await _run(d, func(k):
		var l := l0.lerp(l1, k)
		if is_instance_valid(track): tr_p = head(track) if tr_p == Vector3.INF else tr_p.lerp(head(track), 1 - exp(-7 * get_process_delta_time())); l = tr_p
		var z := at(p0.lerp(p1, k), l); var b: float = clampf(k / blend, 0, 1) if blend > 0 else 1.0; base = a.interpolate_with(z, smoothstep(0, 1, b)); cam.fov = lerpf(f0, fov, b))
	track = null; tr_p = Vector3.INF
	if line != "": say("")
func hold(d: float, line := "", name_ := "") -> void:
	if line != "": say(line, name_)
	await _run(d, func(_k): pass)
	if line != "": say("")
func say(line: String, name_ := "") -> void: sub.text = line; who.text = name_.to_upper()
func title(a: String, b := "", d := 2.6) -> void:
	if skip: return
	card.text = a; card2.text = b; var tw := create_tween(); tw.tween_method(func(k): card.modulate.a = k; card2.modulate.a = k, 0.0, 1.0, .5); tw.tween_interval(d); tw.tween_method(func(k): card.modulate.a = k; card2.modulate.a = k, 1.0, 0.0, .5)
func fade(a: float, d := .5, force := false) -> void:
	if skip and not force: black.modulate.a = black.modulate.a if not skip else 0.0; return
	var s := black.modulate.a; var q := 0.0; while q < d and is_inside_tree(): black.modulate.a = lerpf(s, a, q / d); await get_tree().process_frame; q += get_process_delta_time()
	black.modulate.a = a
func shake(k: float) -> void: shake_k = minf(1.2, shake_k + k)
func sfx(n: String, v := 0.0, p := 1.0) -> void: if not skip: Sfx.play(n, v, p)
func music(n: String, v := -8.0) -> void: if not skip: Sfx.play_music(n, v)
func light(p: Vector3, col: Color, e := 3.0, r := 8.0, shadow := false) -> OmniLight3D: var l := OmniLight3D.new(); l.light_color = col; l.light_energy = e; l.omni_range = r; l.shadow_enabled = shadow and Cfg.d.quality > 0; host.add_child(l); l.global_position = p; junk.append(l); return l
## Тимчасовий актор.
func actor(model: String, p: Vector3, yaw: float, anim := "idle", weapon := "", scale := 1.0) -> Node3D:
	var m: Node3D = load("res://assets/characters/%s.glb" % model).instantiate(); Mat.apply(m); host.add_child(m); m.global_position = p; m.rotation.y = deg_to_rad(yaw); m.scale = Vector3.ONE * scale; for q in m.find_children("*", "MeshInstance3D", true, false): q.extra_cull_margin = 2
	if weapon != "": Ally.attach(m.find_children("*", "Skeleton3D", true, false)[0], weapon)
	junk.append(m); act(m, anim, 0); return m
static func player_of(n: Node3D) -> AnimationPlayer: return n.ap if n.get("ap") else n.find_children("*", "AnimationPlayer", true, false)[0]
func act(n: Node3D, anim: String, blend := .3, sp := 1.0, loop := true) -> void:
	if anim == "talk": anim = "talk2"
	var ap := player_of(n); if not ap.has_animation(anim): anim = "idle"
	if loop: ap.get_animation(anim).loop_mode = Animation.LOOP_LINEAR
	ap.play(anim, blend, sp)
func walk(n: Node3D, to: Vector3, d: float, anim := "walk") -> void:
	if skip: return
	act(n, anim); var a := n.global_position; n.rotation.y = atan2(to.x - a.x, to.z - a.z); halt(n); var tw := n.create_tween(); n.set_meta("tw", tw); tw.tween_method(func(k): if is_instance_valid(n): n.global_position = (a.lerp(to, k) if not host is Level or host.land == null else _onland(a.lerp(to, k))), 0.0, 1.0, d)
## Спинити рух актора (для крупного плану).
func halt(n: Node3D) -> void: if n.has_meta("tw") and n.get_meta("tw") and n.get_meta("tw").is_valid(): n.get_meta("tw").kill()
## Перше з місць, звідки видно всі точки: [камера, цілі...] для кожного варіанта.
func open_spot(list: Array, fn: Callable) -> Vector3:
	var sp: PhysicsDirectSpaceState3D = host.get_world_3d().direct_space_state
	for p in list:
		var q: Array = fn.call(p); if q.slice(1).all(func(t): return sp.intersect_ray(PhysicsRayQueryParameters3D.create(q[0], t, 1)).is_empty()): return p
	return list[0]
func _onland(p: Vector3) -> Vector3: var g: float = host.ground(p); return Vector3(p.x, g if absf(p.y - g) < 1.5 else p.y, p.z)
## Узяти справжнього персонажа світу в кадр (його фізика заморожена, анімація — ні).
func use(n: Node3D) -> Node3D:
	used.append([n, n.global_transform]); n.visible = true; n.ap.process_mode = Node.PROCESS_MODE_ALWAYS; n.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE; return n
func _release(a: Array) -> void: var n = a[0]; n.ap.process_mode = Node.PROCESS_MODE_INHERIT; n.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func head(n: Node3D) -> Vector3: var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]; return sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Head")).origin
## Точка камери навколо цілі без заходу в стіни.
func clear(c: Vector3, p: Vector3) -> Vector3: var r: Dictionary = host.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c, p, 1)); return p if r.is_empty() else c.lerp(r.position, .82)
