class_name Talk extends CanvasLayer
## Розмова: камера переходить на співрозмовника, він говорить і жестикулює, гравець обирає відповідь.
var level
var npc: Npc
var cam: Camera3D
var from: Transform3D
var fov0 := 75.0
var k := 0.0
var closing := false
var cur := {}
var txt: Label
var box: VBoxContainer
var shop: Control
var shown := 0.0
var root: Control
static func open(l, n: Npc) -> Talk:
	if l.busy: return null
	var t := Talk.new(); t.level = l; t.npc = n; l.add_child(t); return t
func _ready() -> void:
	layer = 20; level.freeze(true); var pc: Camera3D = level.player.cam; from = pc.global_transform; fov0 = pc.fov; cam = Camera3D.new(); level.add_child(cam); cam.far = 1500; cam.near = .05; cam.global_transform = from; cam.fov = fov0; cam.current = true; var fl := OmniLight3D.new(); fl.light_color = Color(1, .86, .70); fl.light_energy = .75; fl.omni_range = 3.6; fl.position = Vector3(-.6, .5, .1); fl.light_specular = .2; cam.add_child(fl)
	npc.ap.process_mode = Node.PROCESS_MODE_ALWAYS; npc.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE; npc.gun.visible = npc.gun.visible and npc.band.fac != "camp"
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Sfx.play("radio", -14)
	root = Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.theme = UI.theme; root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); var g := TextureRect.new(); var gt := GradientTexture2D.new(); var gr := Gradient.new(); gr.offsets = [0., .55, 1.]; gr.colors = [Color(0, 0, 0, 0), Color(.01, .012, .013, .72), Color(.01, .012, .013, .95)]; gt.gradient = gr; gt.fill_to = Vector2(0, 1); g.texture = gt; g.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); g.offset_top = -330; g.stretch_mode = TextureRect.STRETCH_SCALE; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(g)
	var q := UI.safe(get_viewport().get_visible_rect().size); var m := MarginContainer.new(); m.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); m.grow_vertical = Control.GROW_DIRECTION_BEGIN; m.offset_top = -270; m.add_theme_constant_override("margin_left", 90 + int(q[0])); m.add_theme_constant_override("margin_right", 90 + int(q[2])); m.add_theme_constant_override("margin_bottom", 26 + int(q[3])); m.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(m); var h := UI.hbox(50); m.add_child(h)
	txt = UI.label("", 22, UI.INK, null, true); txt.add_theme_constant_override("line_spacing", 4); var v := UI.vbox(6, [UI.label(npc.d.name.to_upper(), 30, UI.AMB, UI.head), txt]); h.add_child(UI.grow(v, 1.1)); box = UI.vbox(7); box.size_flags_vertical = Control.SIZE_SHRINK_END; h.add_child(UI.grow(box, 1.0)); UI.fade_in(root, .4); show_(Story.start(level, npc))
func show_(n: Dictionary) -> void:
	if n.is_empty(): close(); return
	if n.has("shop"): _shop(n.shop); return
	cur = n; txt.text = n.t; txt.visible_characters = 0; shown = 0; UI.clear(box); npc.play({captain="talk2", wolf="talk2", boss="argue", captive="kneel"}.get(npc.d.role, "talk"), 1.0, .5); npc.ap.seek(randf_range(2.0, npc.ap.current_animation_length * .7), true); var i := 1
	for o in n.o: var cb: Callable = o[1]; var b := UI.button("%d   %s" % [i, o[0]], func(): show_(cb.call()), 0, 44); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; box.add_child(b); i += 1
func _shop(md: String) -> void: root.visible = false; shop = Shop.new(); shop.level = level; shop.mode = md; shop.seller = npc.d.name; shop.closed.connect(func(): shop.queue_free(); shop = null; root.visible = true; show_(Story._root(level, npc, "Щось іще?"))); add_child(shop)
func close() -> void: if not closing: closing = true; UI.clear(box); create_tween().tween_property(root, "modulate:a", 0.0, .25)
func _process(dt: float) -> void:
	if not is_instance_valid(npc): _end(); return
	k = move_toward(k, 0.0 if closing else 1.0, dt / (.35 if closing else .7)); shown += dt * 46; txt.visible_characters = int(shown); var e := smoothstep(0, 1, k); var p := npc.global_position; var to: Vector3 = level.player.global_position - p; to.y = 0; to = to.normalized() if to.length() > .1 else npc.global_basis.z
	if npc.d.get("anim", "") != "kneel" and npc.ap.current_animation != "sit": npc.rotation.y = lerp_angle(npc.rotation.y, atan2(to.x, to.z), 1 - exp(-6 * dt))
	var hd := npc.bpos("Head"); var pos := hd + to * 1.45 + to.cross(Vector3.UP) * .42 + Vector3(0, .02, 0); var r: Dictionary = level.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(hd, pos, 1)); if r and hd.distance_to(r.position) > .8: pos = hd.lerp(r.position, .85)
	var look := Transform3D(Basis(), pos).looking_at(hd - to.cross(Vector3.UP) * .34 + Vector3(0, -.10, 0)); cam.global_transform = from.interpolate_with(look, e); cam.fov = lerpf(fov0, 40, e); if closing and k <= 0: _end()
func _end() -> void:
	set_process(false); if is_instance_valid(npc): npc.ap.process_mode = Node.PROCESS_MODE_INHERIT; npc.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; npc.gun.visible = npc.hostile() or not npc.d.get("unarmed", false); npc.talked = true
	cam.queue_free(); level.freeze(false); queue_free()
func _input(e: InputEvent) -> void:
	if closing or shop: return
	if e.is_action_pressed("pause"): close(); get_viewport().set_input_as_handled(); return
	if e is InputEventKey and e.pressed and not e.echo: var i: int = e.physical_keycode - KEY_1; if i >= 0 and i < box.get_child_count(): (box.get_child(i) as Button).pressed.emit(); get_viewport().set_input_as_handled()
