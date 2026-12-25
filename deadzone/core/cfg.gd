extends Node
## Налаштування: графіка, звук, керування. Зберігаються окремо від прогресу.
signal changed
const PATH := "user://settings.json"
var d := {quality=1, sens=1.0, touch_sens=1.0, ads_sens=0.65, invert=false, fov=78.0, master=0.9, music=0.55, sfx=1.0, hud=1.0, view=1.0, shadows=2, enemies=1, full=false, fps=0, touch=-1, aim_assist=true, vibration=true, blood=true}
var mobile := false
var touch := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mobile = OS.has_feature("mobile") or OS.has_feature("ios")
	if mobile: d.hud = 1.15
	if FileAccess.file_exists(PATH):
		var j = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if j is Dictionary:
			for k in j: if d.has(k) and typeof(d[k]) != TYPE_NIL: d[k] = type_convert(j[k], typeof(d[k]))
	touch = d.touch == 1 or (d.touch == -1 and mobile) or "--touch" in OS.get_cmdline_user_args()
	_actions(); AudioServer.add_bus(1); AudioServer.set_bus_name(1, "Music"); AudioServer.add_bus(2); AudioServer.set_bus_name(2, "SFX")
	apply()

func _actions() -> void:
	var m := {fwd=[KEY_W, KEY_UP], back=[KEY_S, KEY_DOWN], left=[KEY_A, KEY_LEFT], right=[KEY_D, KEY_RIGHT], jump=[KEY_SPACE], crouch=[KEY_CTRL, KEY_C], sprint=[KEY_SHIFT], reload=[KEY_R], use=[KEY_E], w1=[KEY_1], w2=[KEY_2], swap=[KEY_Q], grenade=[KEY_G], heal=[KEY_H, KEY_4], light=[KEY_F], melee=[KEY_V], squad=[KEY_T, KEY_Z], pause=[KEY_ESCAPE, KEY_P]}
	for a in m:
		if InputMap.has_action(a): continue
		InputMap.add_action(a)
		for k in m[a]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
	for p in [["fire", MOUSE_BUTTON_LEFT], ["ads", MOUSE_BUTTON_RIGHT], ["wheel_up", MOUSE_BUTTON_WHEEL_UP], ["wheel_down", MOUSE_BUTTON_WHEEL_DOWN]]:
		InputMap.add_action(p[0]); var e := InputEventMouseButton.new(); e.button_index = p[1]; InputMap.action_add_event(p[0], e)

func save() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(d))

func set_v(k: String, v) -> void: d[k] = v; apply(); save()

func mobile_renderer() -> bool: return RenderingServer.get_current_rendering_method() != "forward_plus"
func max_enemies() -> int: return int(([9, 13, 18] if mobile else [14, 22, 32])[d.quality] * [.6, 1.0, 1.5][d.enemies])
func shadow_dist() -> float: return [0.0, 22.0, [30.0, 55.0, 85.0][d.quality]][d.shadows]
func max_corpses() -> int: return [4, 8, 14][d.quality]
func max_decals() -> int: return [14, 32, 64][d.quality]
func view_dist() -> float: return [70.0, 110.0, 170.0][d.quality] * d.view
func fx_scale() -> float: return [0.4, 0.7, 1.0][d.quality]

func apply() -> void:
	var vp := get_viewport(); var q: int = d.quality
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q < 2 and not mobile_renderer() else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = ([0.55, 0.7, 0.85] if mobile else [0.7, 0.9, 1.0])[q]
	vp.msaa_3d = Viewport.MSAA_2X if q == 2 or (mobile and q == 1) else Viewport.MSAA_DISABLED
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if q == 1 and not mobile else Viewport.SCREEN_SPACE_AA_DISABLED
	vp.mesh_lod_threshold = [4.0, 2.0, 1.0][q]
	vp.positional_shadow_atlas_size = [1024, 2048, 4096][q]
	RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 4096][q], true)
	RenderingServer.directional_soft_shadow_filter_set_quality([0, 1, 2][q]); RenderingServer.positional_soft_shadow_filter_set_quality([0, 1, 2][q])
	Engine.max_fps = d.fps if d.fps > 0 else (60 if mobile else 0)
	if not mobile and DisplayServer.get_name() != "headless":
		var fs := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		if fs != d.full: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if d.full else DisplayServer.WINDOW_MODE_WINDOWED)
	touch = d.touch == 1 or (d.touch == -1 and mobile) or "--touch" in OS.get_cmdline_user_args()
	volumes()
	changed.emit()

func volumes() -> void: for p in [[0, d.master], [1, d.music], [2, d.sfx]]: AudioServer.set_bus_volume_db(p[0], linear_to_db(maxf(p[1], 0.0001)))
func buzz(ms: int) -> void:
	if mobile and d.vibration: Input.vibrate_handheld(ms)
