extends Node3D
## Головне меню: одна 3D-сцена з п'ятьма зонами, камера переїжджає між ними; усі екрани робочі.
const NAV := [["play", "ГРАТИ"], ["base", "БАЗА"], ["arsenal", "АРСЕНАЛ"], ["squad", "ЗАГІН"], ["trade", "ТОРГОВЕЦЬ"], ["upgrades", "НАВИЧКИ"], ["database", "БАЗА ДАНИХ"], ["settings", "НАЛАШТУВАННЯ"]]
const CAMS := {"": [Vector3(1.2, 1.65, 9.5), Vector3(-1.4, 1.55, 0)], "play": [Vector3(3.4, 2.1, 7.5), Vector3(-.4, 1.7, -4)], "trade": [Vector3(3.0, 1.9, 5.4), Vector3(-1.0, 1.5, -2)], "base": [Vector3(-7, 11.5, -92), Vector3(4.5, .5, -121)], "arsenal": [Vector3(99.75, 1.52, 1.35), Vector3(99.75, 1.32, 0)], "squad": [Vector3(59.5, 1.45, 4.9), Vector3(59.5, 1.12, 0)], "upgrades": [Vector3(2.6, 1.8, 4.2), Vector3(-1.2, 1.5, -2)], "database": [Vector3(139.2, 1.5, 4.6), Vector3(139.2, 1.15, 0)], "settings": [Vector3(-1.6, 1.7, 8.2), Vector3(2, 1.6, -4)]}
## Ракурс на обрану будівлю бази (локально до base_n).
const BCAM := {"armory": [Vector3(-1, 4.6, 3), Vector3(-7.6, .8, -6.5)], "medbay": [Vector3(0, 4.6, 1), Vector3(10.5, .8, -8.5)], "workshop": [Vector3(1, 5, 10), Vector3(-7.6, .8, 2.5)], "barracks": [Vector3(0, 4.6, 9), Vector3(12, .8, 2)], "storage": [Vector3(-1, 6, 1), Vector3(4.6, .8, -11)], "defense": [Vector3(-3, 8, 27), Vector3(2, 1, 9)]}
var W: World
var cam: Camera3D
var ui: Control
var side: VBoxContainer
var body: MarginContainer
var purse: HBoxContainer
var toast: Label
var scr := ""
var base_seen := false
var ct := Vector3.ZERO
var stand: Node3D               ## предмет на стенді
var stand_z := Vector3.ZERO
var spin := 0.0
var drag := false
var gun_i := 2
var mis := 0
var db_i := 0
var sq_i := 0
var base_i := "armory"
var base_n: Node3D
var walkers: Array = []
var t := 0.0

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; FX.setup(self); _world(); cam = Camera3D.new(); add_child(cam); cam.fov = 48; cam.near = .05; cam.far = 260; cam.position = CAMS[""][0]; ct = CAMS[""][1]; cam.look_at(ct); cam.current = true; mis = clampi(Game.s.unlocked - 1, 0, 4)
	Sfx.ambience("amb_city", -14); Sfx.play_music("music_menu", -7); _ui(); Game.progress_changed.connect(_purse)
	var a := OS.get_cmdline_user_args(); if a.has("--bot"): Cine.on = a.has("cine"); add_child(load("res://dev/bot.gd").new())
	elif not Game.last_result.is_empty() and Game.s.base_owned: go("base")

# --- 3D ---
func _world() -> void:
	W = World.new(); add_child(W); var r := RandomNumberGenerator.new(); r.seed = 5
	W.atmosphere({top=Color(.035,.05,.07), horizon=Color(.26,.21,.17), ground=Color(.03,.03,.03), cloud=Color(.10,.10,.11), glow=Color(.8,.38,.14), cover=.65, amb=Color(.38,.46,.56), ambe=.42, fog=Color(.13,.13,.13), fogd=.020, sun=Color(1,.62,.36), sune=.9, sunr=Vector3(-14, 158, 0), exp=1.15, sat=.85})
	W.box(Vector3(0, -.5, -20), Vector3(70, 1, 90), "asphalt", .22, false, 8)
	for b in [["bld_brick", -17, 0, 90], ["ruin", -15, -19, 90], ["bld_panel", -18, -42, 90], ["bld_shop", 16, -6, -90], ["bld_office", 18, -26, -90], ["bld_plaster", 17, -46, -90], ["bld_panel", 0, -74, 0], ["bld_plaster", -18, 22, 90]]: W.put(b[0], Vector3(b[1], 0, b[2]), b[3], "none")
	for q in [["sedan_burnt", 4.6, -2.6, 24], ["sedan", -5.2, -9, 170], ["bus", 3.8, -17, 14], ["sedan", -2.8, -24, 40], ["barrier", 1.6, -8, 6], ["barrier", -1.6, -8.2, -4], ["streetlight", -7, -4, -90], ["streetlight", 7.4, -15, 90], ["rubble_a", -8, -3, 30], ["rubble_b", 2.2, 1.4, 90], ["trash", -3.4, 2.2, 10], ["sandbags", 2.8, 2.6, -24], ["crate", 4.4, 3.2, 20], ["trafficlight", 7, -7, 200], ["tree", -8.6, -13, 50], ["barrel", -3.6, .2, 0]]: W.put(q[0], Vector3(q[1], 0, q[2]), q[3], "none", Color(.20, .22, .22) if q[0] in ["sedan", "bus"] else Color(0,0,0,0))
	W.fire(Vector3(-3.6, .95, .2), .5); W.fire(Vector3(4.6, .8, -2.6), .7); W.lamp(Vector3(-5, 6.5, -4), Color(1, .7, .4), 4, 14, true, false, Vector3.DOWN); W.air(Vector3(12, 5, 12), Color(1, .6, .3, .5), 50, [.01, .03]); W.lamp(Vector3(1.2, 2.6, 7.2), Color(1, .78, .55), 2.6, 7); W.lamp(Vector3(-3.4, 2.4, 3.6), Color(.55, .75, 1), 3.0, 6)
	# зали: загін (60), стенд зброї (100), картотека (140)
	for x in [60, 100, 140]:
		W.box(Vector3(x, -.5, 0), Vector3(24, 1, 16), "concrete", .3, false, 8); W.box(Vector3(x, 3, -3.4), Vector3(24, 7, .3), "panel" if x != 140 else "labwall", .3, false); W.box(Vector3(x, 5.4, 2), Vector3(24, .3, 14), "concrete", .3, false, 4)
		W.lamp(Vector3(x - 1.8, 3.6, 2.6), Color(1, .84, .64), 6.0 if x != 100 else 7.0, 9, false, x != 100, Vector3(.35, -.75, -.6)); W.lamp(Vector3(x + 2.6, 2.4, -1.8), Color(.45, .65, 1), 2.2, 7); W.lamp(Vector3(x - 3.4, 1.4, 1.6), Color(1, .5, .25), .9, 6)
	for q in [["shelf", 54.5, -2.8, 0], ["locker", 64.4, -2.8, 0], ["locker", 65.4, -2.8, 0], ["crate", 56.2, -2.4, 12], ["supply", 66.6, -2, -20], ["shelf", 105, -2.8, 0], ["locker", 95.4, -2.8, 0], ["crate", 103.4, -2.4, 10], ["labtank", 135.6, -2.2, 0], ["labtank", 144, -2.2, 0], ["serverrack", 146, -2.7, 0], ["serverrack", 133.6, -2.7, 0]]: W.put(q[0], Vector3(q[1], 0, q[2]), q[3], "none")
	W.lamp(Vector3(135.6, 1.6, -1.2), Color(.2, 1, .6), 1.6, 5); W.lamp(Vector3(144, 1.6, -1.2), Color(.2, 1, .6), 1.6, 5)
	# двір бази
	W.box(Vector3(0, -.5, -120), Vector3(70, 1, 60), "dirt", .2, false, 8); W.box(Vector3(0, .01, -118), Vector3(9, .03, 40), "concrete", .3, false, 8)
	for i in 14: var a := TAU * i / 14; W.put(["bld_brick", "bld_office", "bld_panel", "ruin"][i % 4], Vector3(sin(a) * 47, -.3, -122 + cos(a) * 42), rad_to_deg(a) + 180, "none") if cos(a) < .55 else null
	W.finalize(); base_n = Node3D.new(); add_child(base_n); _base()
	for i in 5: var n := _char(["infected_a", "infected_c", "infected_b", "runner", "infected_a"][i], "walk", Vector3(-2.6 + i * 1.5, 0, -15 - r.randf() * 14)); n.set_meta("s", .55 + r.randf() * .25); walkers.append(n)
	var hero := _char("ally_assault", "idle", Vector3(-1.5, 0, 5.3)); hero.rotation.y = deg_to_rad(158); hero.name = "Hero"; _arm(hero, "ak74")
func _char(n: String, anim: String, p: Vector3, par: Node = null) -> Node3D:
	var m: Node3D = load("res://assets/characters/%s.glb" % n).instantiate(); Mat.apply(m); m.position = p; (par if par else self).add_child(m); var ap: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]; ap.get_animation(anim).loop_mode = Animation.LOOP_LINEAR; ap.play(anim); ap.seek(randf() * ap.current_animation_length, true); return m
func _arm(m: Node3D, id: String) -> void:
	var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]; Ally.attach(sk, id)

func _base() -> void:
	UI.clear(base_n); base_n.position = Vector3(0, 0, -120); var own: bool = Game.s.base_owned; var put := func(n: String, x: float, z: float, ry := 0.0, tint := Color(0,0,0,0)) -> Node3D: var q := Mat.node(n, tint); base_n.add_child(q); q.position = Vector3(x, 0, z); q.rotation.y = deg_to_rad(ry); return q
	var lamp := func(p: Vector3, col: Color, e: float, rg: float): var l := OmniLight3D.new(); l.position = p; l.light_color = col; l.light_energy = e * 3.2; l.omni_range = rg * 1.35; base_n.add_child(l)
	put.call("bunker", 0, -13); if not own:
		for q in [["rubble_a", -6, 2, 0], ["rubble_a", 7, -4, 80], ["sedan_burnt", 3, 6, 40], ["rubble_b", -2, -4, 0], ["trash", 4, 1, 0], ["tree", -10, -8, 0], ["barrel", 6, 3, 0], ["ruin", 14, -6, -60]]: put.call(q[0], q[1], q[2], q[3])
		lamp.call(Vector3(0, 6, 0), Color(.4, .5, .7), 1.2, 22); return
	lamp.call(Vector3(0, 7, 2), Color(1, .78, .5), 2.6, 20); lamp.call(Vector3(0, 3, -10), Color(1, .72, .4), 2.4, 9); put.call("generator", -4.4, -11.5, 20)
	var A: int = Game.b("armory"); var M: int = Game.b("medbay"); var K: int = Game.b("workshop"); var R: int = Game.b("barracks"); var G: int = Game.b("storage"); var D: int = Game.b("defense")
	if A > 0: put.call("container", -12, -7, 90, Color(.24, .27, .17)); put.call("ammobox", -8.4, -5, 20); lamp.call(Vector3(-9, 3, -5), Color(1, .75, .45), 1.6, 7)
	if A > 1: var u: Node3D = put.call("container", -12, -7, 86, Color(.17, .2, .13)); u.position.y = 2.6; put.call("crate", -8.6, -7.4, 10); put.call("crate", -8.4, -8.8, 30)
	if A > 2: put.call("shelf", -8.2, -10, 90); put.call("supply", -7.2, -3.6, 70); put.call("bomb", -7.8, -6.2, 0)
	if M > 0: put.call("tent", 10, -7, -90); put.call("medcase", 6.8, -5.4, 30); lamp.call(Vector3(8, 2.6, -7), Color(.8, .92, 1), 2.0, 7)
	if M > 1: put.call("tent", 10, -12.4, -90); put.call("bed", 6.6, -8.4, 90)
	if M > 2: put.call("container", 15, -9.5, 0, Color(.72, .72, .70)); put.call("labtank", 6.8, -11.2, 0); lamp.call(Vector3(6.8, 1.6, -10.6), Color(.2, 1, .6), 1.2, 4)
	if K > 0: put.call("desk", -9.4, 1, 90); put.call("pipes", -12, .6, 90); put.call("barrel", -9.2, 3, 0); lamp.call(Vector3(-9, 2.6, 1.4), Color(1, .6, .3), 1.8, 7)
	if K > 1: put.call("shopbuild", -14, 3, -90); put.call("generator", -8.6, 4.6, 80)
	if K > 2: put.call("truck", -8, 9, 60, Color(.24, .27, .17)); put.call("conveyor", -10.5, -1.6, 0)
	if R > 0: put.call("container", 11, 1, 90, Color(.30, .33, .30)); put.call("bed", 7.4, .4, 90); lamp.call(Vector3(8, 2.6, 1), Color(1, .8, .55), 1.6, 7)
	if R > 1: put.call("container", 11, 4, 90, Color(.26, .29, .26))
	if R > 2: var u: Node3D = put.call("container", 11, 2.5, 90, Color(.22, .25, .22)); u.position.y = 2.6; put.call("bench", 7.2, 3.6, 90)
	if G > 0: put.call("supply", 3.6, -8.4, 10); put.call("crate", 4.8, -9.6, 0); put.call("pallet", 3.2, -10, 0)
	if G > 1: put.call("crate", 3.4, -10, 14); put.call("barrel", 5.8, -8.4, 0); put.call("barrel", 6.2, -9.2, 0); put.call("supply", 2.6, -7, 80)
	if G > 2: put.call("silo", -4.6, -17, 0); put.call("container", 4.6, -16.5, 0, Color(.35, .28, .14))
	for i in (0 if D == 0 else 9): put.call("fence" if D == 1 else "barrier", -13.5 + i * 3.4, 13.5, 0) if absi(i - 4) > 0 else null
	if D > 0: put.call("sandbags", -4.4, 11.6, 0); put.call("sandbags", 4.6, 11.6, 0)
	if D > 1: put.call("watchtower", -12.5, 10, 0); put.call("turret", -5, 9.6, 180)
	if D > 2: put.call("watchtower", 13, 10, 0); put.call("turret", 5, 9.6, 180); lamp.call(Vector3(-12, 7, 9), Color(.9, .95, 1), 2.4, 12); lamp.call(Vector3(12, 7, 9), Color(.9, .95, 1), 2.4, 12)
	var i := 0; for a in Game.s.squad: if not a.wounded and i < 5: var c := _char("ally_" + a.role, "idle", Vector3([-2.6, 3.0, -4.8, 5.6, 0.4][i], 0, [2., .4, -3.4, -3., 6.][i]), base_n); c.rotation.y = randf() * TAU; _arm(c, DB.ALLIES[a.role].weapon); i += 1

func _show(n: Node3D, at: Vector3) -> void:
	if is_instance_valid(stand): stand.queue_free()
	stand = n; if n: n.position = at; if n.get_parent() == null: add_child(n)

func _process(dt: float) -> void:
	t += dt; var tg: Array = CAMS.get(scr, CAMS[""]);
	if scr == "base" and Game.s.base_owned and base_seen: tg = [BCAM[base_i][0] + Vector3(0, 0, -120), BCAM[base_i][1] + Vector3(0, 0, -120)]
	var far := cam.position.distance_to(tg[0]) > 30; if far: cam.position = tg[0]; ct = tg[1]
	var k := 1 - exp(-3.2 * dt); var shift := Vector3(sin(t * .31) * .05, cos(t * .23) * .03, 0) * (.3 if scr in ["arsenal", "squad", "database"] else 1.0); cam.position = cam.position.lerp(tg[0] + shift, k); ct = ct.lerp(tg[1], k); cam.look_at(ct); W.update_lamps(dt)
	for w in walkers: w.position.z += dt * w.get_meta("s"); if w.position.z > -6.5: w.position.z = -30 - randf() * 6
	if is_instance_valid(stand) and not drag and scr in ["arsenal", "database"]: spin += dt * .35
	if is_instance_valid(stand) and scr in ["arsenal", "database"]: stand.rotation.y = spin
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT: drag = e.pressed
	elif e is InputEventMouseMotion and drag: spin += e.relative.x * .008
	elif e.is_action_pressed("pause") and scr != "": go("")

# --- каркас інтерфейсу ---
func _ui() -> void:
	var cl := CanvasLayer.new(); add_child(cl); ui = Control.new(); ui.set_anchors_preset(Control.PRESET_FULL_RECT); ui.theme = UI.theme; ui.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(ui)
	var sh := TextureRect.new(); var g := GradientTexture2D.new(); var gr := Gradient.new(); gr.offsets = [0., .22, .46]; gr.colors = [Color(.015, .018, .02, .92), Color(.015, .018, .02, .62), Color(.015, .018, .02, .0)]; g.gradient = gr; sh.texture = g; sh.set_anchors_preset(Control.PRESET_FULL_RECT); sh.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child(sh)
	var m := MarginContainer.new(); m.set_anchors_preset(Control.PRESET_FULL_RECT); m.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child(m); var q := UI.safe(get_viewport().get_visible_rect().size); var i := 0; for s in ["left", "top", "right", "bottom"]: m.add_theme_constant_override("margin_" + s, int([44, 28, 36, 24][i] + q[i])); i += 1
	var h := UI.hbox(36); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; m.add_child(h); side = UI.vbox(2); side.custom_minimum_size.x = 236; h.add_child(side)
	var r := UI.vbox(14); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(UI.grow(r)); purse = UI.hbox(26); purse.alignment = BoxContainer.ALIGNMENT_END; purse.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(purse); body = MarginContainer.new(); body.size_flags_vertical = Control.SIZE_EXPAND_FILL; body.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(body)
	toast = UI.label("", 20, UI.AMB, UI.bold); toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); toast.grow_horizontal = Control.GROW_DIRECTION_BOTH; toast.offset_top = -64; toast.offset_bottom = -30; toast.modulate.a = 0; toast.add_theme_constant_override("outline_size", 8); toast.add_theme_color_override("font_outline_color", Color.BLACK); ui.add_child(toast); _purse(); go("")
func _purse() -> void:
	UI.clear(purse); for a in [["КРЕДИТИ", Game.s.credits], ["БРУХТ", Game.s.scrap], ["РОЗВІДДАНІ", Game.s.intel]]: purse.add_child(UI.hbox(8, [UI.shade(UI.label(a[0], 15, UI.INK)), UI.shade(UI.label(str(a[1]), 22, UI.AMB, UI.headm))]))
func say(s: String, ok := true) -> void:
	toast.text = s; toast.add_theme_color_override("font_color", UI.AMB if ok else UI.RED.lightened(.25)); Sfx.play("ui_buy" if ok else "ui_deny", -6); var tw := toast.create_tween(); tw.tween_property(toast, "modulate:a", 1.0, .12); tw.tween_interval(1.8); tw.tween_property(toast, "modulate:a", 0.0, .5)
func buy(c: int, sc: int, fn: Callable, txt: String) -> void:
	if not Game.can(c, sc): say("Не вистачає ресурсів: треба " + UI.money(c, sc), false); return
	s_apply(fn); Game.pay(c, sc); say(txt); open()
func s_apply(fn: Callable) -> void: fn.call()
func go(n: String) -> void:
	if n != scr: Sfx.play("ui_back" if n == "" else "ui_click", -8)
	scr = n; UI.clear(side); side.add_child(UI.label("DEAD ZONE", 50 if n == "" else 34, UI.INK, UI.head)); side.add_child(UI.label("LAST SURVIVORS", 17, UI.AMB, UI.headm)); side.add_child(UI.gap(26 if n == "" else 14))
	for a in NAV:
		var b := UI.button(a[1], func(): go(a[0] if scr != a[0] else ""), 236, 54 if a[0] == "play" and n == "" else 48); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", UI.headm); b.add_theme_font_size_override("font_size", 24 if a[0] == "play" else 21); var cur: bool = a[0] == n
		var line := UI.box(Color(UI.AMB, .16) if cur else Color(0, 0, 0, 0), UI.AMB, 14, 4); line.border_width_top = 0; line.border_width_bottom = 0; line.border_width_right = 0; line.border_width_left = 3 if cur else 0; b.add_theme_stylebox_override("normal", line); var hv: StyleBoxFlat = line.duplicate(); hv.border_width_left = 3; hv.bg_color = Color(UI.AMB, .12); b.add_theme_stylebox_override("hover", hv); if cur or (a[0] == "play" and n == ""): b.add_theme_color_override("font_color", UI.AMB)
		side.add_child(b)
	side.add_child(UI.spacer()); if n != "": side.add_child(UI.button("НАЗАД", func(): go(""), 236, 44))
	elif not Cfg.mobile: side.add_child(UI.button("ВИЙТИ З ГРИ", func(): Game.save_game(); get_tree().quit(), 236, 44))
	var hero := get_node_or_null("Hero"); if hero: hero.visible = n in ["", "settings", "play", "upgrades"]
	open(); UI.fade_in(body)
func open() -> void:
	UI.clear(body); if not scr in ["arsenal", "database", "squad"] and is_instance_valid(stand): stand.queue_free(); stand = null
	match scr:
		"": _home()
		"play": _play()
		"base": _base_scr()
		"arsenal": _arsenal()
		"squad": _squad()
		"upgrades": _perks()
		"trade": var sh := Shop.new(); sh.inline = true; sh.seller = "Степан"; var pn := UI.panel(sh); pn.custom_minimum_size = Vector2(760, 420); pn.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; body.add_child(pn)
		"database": _database()
		"settings": var p := UI.panel(SettingsPanel.new()); p.custom_minimum_size.x = 640; p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; body.add_child(p)
func _right(w := 400) -> VBoxContainer:
	var v := UI.vbox(9); var p := UI.panel(v); p.custom_minimum_size.x = w; p.size_flags_horizontal = Control.SIZE_SHRINK_END; body.add_child(p); return v
func _stat(v: Control, n: String, k: float, val: String) -> void: var h := UI.hbox(10); var l := UI.label(n, 16, UI.DIM); l.custom_minimum_size.x = 112; h.add_child(l); h.add_child(UI.bar(k, UI.INK, 4)); var r := UI.label(val, 17, UI.INK, UI.bold); r.custom_minimum_size.x = 58; r.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; h.add_child(r); v.add_child(h)

func _home() -> void:
	var v := UI.vbox(4); v.size_flags_vertical = Control.SIZE_SHRINK_END; v.size_flags_horizontal = Control.SIZE_SHRINK_END; body.add_child(v); var m: Dictionary = DB.MISSIONS[mini(Game.s.unlocked - 1, 4)]
	for a in [[m.place, 15, UI.AMB, null], [m.name, 30, UI.INK, UI.head]]: var l := UI.label(a[0], a[1], a[2], a[3]); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; v.add_child(l)
	var l2 := UI.label("Вилазок %d · повернень %d · знищено %d" % [Game.s.stats.raids, Game.s.stats.extracted, Game.s.stats.kills], 16, UI.DIM); l2.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; v.add_child(l2)

# --- ГРАТИ ---
func _play() -> void:
	var v := UI.vbox(12); body.add_child(v); var row := UI.hbox(10); row.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child(row)
	for i in 5:
		var m: Dictionary = DB.MISSIONS[i]; var open_: bool = i < Game.s.unlocked; var b := UI.button("", func(): mis = i; open(), 0, 200); UI.tog(b, i == mis); b.disabled = not open_; b.size_flags_vertical = Control.SIZE_EXPAND_FILL; b.clip_contents = true; row.add_child(UI.grow(b, 1.9 if i == mis else 1.0))
		var im := TextureRect.new(); var f := "res://assets/ui/map_%s.jpg" % m.id; if ResourceLoader.exists(f): im.texture = load(f)
		im.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; im.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; im.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 2); im.mouse_filter = Control.MOUSE_FILTER_IGNORE; im.modulate = Color(1, 1, 1) if i == mis else Color(.5, .52, .54) if open_ else Color(.13, .14, .15); b.add_child(im)
		var sh := TextureRect.new(); var g := GradientTexture2D.new(); var gr := Gradient.new(); gr.offsets = [.35, 1.]; gr.colors = [Color(0, 0, 0, 0), Color(.01, .012, .013, .95)]; g.gradient = gr; g.fill_to = Vector2(0, 1); sh.texture = g; sh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 2); sh.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(sh)
		var tx := UI.vbox(0); tx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12); tx.alignment = BoxContainer.ALIGNMENT_END; tx.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(tx); var done: bool = m.id in Game.s.done; tx.add_child(UI.label("ЗАЧИЩЕНО" if done else "ЗАКРИТО" if not open_ else "НЕБЕЗПЕКА %d" % m.danger, 14, UI.GRN if done else UI.DIM if not open_ else UI.AMB)); tx.add_child(UI.label(m.name, 21 if i == mis else 17, UI.INK if open_ else UI.DIM, UI.headm, true))
	var m: Dictionary = DB.MISSIONS[mis]; var d := UI.hbox(26); v.add_child(UI.panel(d)); var a := UI.vbox(5); d.add_child(UI.grow(a, 1.6)); a.add_child(UI.label(m.place, 15, UI.AMB)); a.add_child(UI.label(m.desc, 19, UI.INK, null, true)); a.add_child(UI.label("Додатково: %s; %s." % [m.bonus[0].to_lower() if false else m.bonus[0], m.bonus[1]], 16, UI.DIM, null, true)); var en := []; for e in m.enemies + [m.special]: if not DB.ENEMIES[e].name in en: en.append(DB.ENEMIES[e].name)
	if m.id == "lab": en.append("SUBJECT X")
	if m.id == "epicenter": en.append("TITAN")
	a.add_child(UI.label("Загрози: " + ", ".join(en), 16, UI.RED.lightened(.25), null, true)); var c := UI.vbox(8); c.custom_minimum_size.x = 270; d.add_child(c); c.add_child(UI.label("Нагорода  " + UI.money(m.reward.credits, m.reward.scrap), 17, UI.AMB, UI.bold)); var sq := Game.active_squad().map(func(x): return x.name); c.add_child(UI.label("Загін: " + (", ".join(sq) if sq.size() > 0 else "сам"), 16, UI.DIM))
	c.add_child(UI.button("НА ВИЛАЗКУ", func(): _start("raid"), 270, 54, true)); c.add_child(UI.button("ОРДА · 10 ХВИЛЬ", func(): _start("horde"), 270, 44))
func _start(md: String) -> void: Game.mission = mis; Game.mode = md; Game.goto("res://world/level.tscn", DB.MISSIONS[mis].name)

func _bought() -> void:
	if not Game.s.base_owned: return
	if Game.seen("base") or not Cine.on: _base(); return
	Game.mark_seen("base"); ui.visible = false; await Cine.run(self, func(c): await Scenes.base(c, self)); ui.visible = true; _base(); Sfx.play_music("music_menu", -7)

# --- БАЗА ---
func _base_scr() -> void:
	if not Game.s.base_owned:
		var v := _right(400); v.add_child(UI.label("ЗАНЕДБАНИЙ БУНКЕР", 30, UI.INK, UI.head)); v.add_child(UI.label("Старий укриття-склад цивільної оборони. Розчистити завали, запустити генератор — і це буде твій дім. Тут будуються арсенал, медпункт, казарми та оборона.", 18, UI.DIM, null, true)); v.add_child(UI.spacer()); var P := DB.BASE_PRICE
		v.add_child(UI.label("Ціна: " + UI.money(P.credits, P.scrap), 20, UI.AMB, UI.bold)); v.add_child(UI.button("ВИКУПИТИ БАЗУ", func(): buy(P.credits, P.scrap, func(): Game.s.base_owned = true, "База твоя. Час відбудовувати."); _bought(), 0, 56, true)); return
	var r := _right(430); r.add_child(UI.label("БАЗА", 30, UI.INK, UI.head)); var gr := GridContainer.new(); gr.columns = 2; gr.add_theme_constant_override("h_separation", 6); gr.add_theme_constant_override("v_separation", 6); r.add_child(gr)
	for id in DB.BUILDING_ORDER: var l: int = Game.s.buildings[id]; gr.add_child(UI.grow(UI.tog(UI.button("%s  %d/3" % [DB.BUILDINGS[id].name, l], func(): base_i = id; base_seen = true; open(), 0, 44), id == base_i)))
	var B: Dictionary = DB.BUILDINGS[base_i]; var lv: int = Game.s.buildings[base_i]; r.add_child(UI.gap(4)); r.add_child(UI.label(B.name, 24, UI.INK, UI.head)); r.add_child(UI.label(B.desc, 17, UI.DIM, null, true))
	for i in 3: var q := UI.hbox(10, [UI.label("РІВЕНЬ %d" % (i + 1), 15, UI.AMB if i < lv else UI.DIM, UI.bold), UI.label(B.perk[i], 16, UI.INK if i < lv else UI.DIM, null, true)]); r.add_child(q)
	r.add_child(UI.spacer()); if lv >= 3: r.add_child(UI.label("Максимальний рівень", 18, UI.GRN)); return
	var c: Dictionary = B.levels[lv]; r.add_child(UI.label("Ціна: " + UI.money(c.c, c.s), 19, UI.AMB, UI.bold)); r.add_child(UI.button("ЗБУДУВАТИ" if lv == 0 else "ПОКРАЩИТИ ДО РІВНЯ %d" % (lv + 1), func(): buy(c.c, c.s, func(): Game.s.buildings[base_i] += 1, "%s: рівень %d" % [B.name, lv + 1]); _base(), 0, 54, true))

func _grid(cols: int) -> GridContainer: var g := GridContainer.new(); g.columns = cols; g.size_flags_vertical = Control.SIZE_SHRINK_END; g.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; g.add_theme_constant_override("h_separation", 6); g.add_theme_constant_override("v_separation", 6); body.add_child(g); return g

# --- АРСЕНАЛ ---
func _arsenal() -> void:
	var id: String = DB.WEAPON_ORDER[gun_i]; var D: Dictionary = DB.WEAPONS[id]; var own: bool = Game.s.weapons.has(id)
	if not is_instance_valid(stand) or stand.name != id:
		var p := Node3D.new(); var n: Node3D = load("res://assets/weapons/%s.glb" % id).instantiate(); Mat.apply(n); var bb := AABB(); var f := true; for mi in n.find_children("*", "MeshInstance3D", true, false): var a: AABB = mi.transform * mi.get_aabb(); bb = a if f else bb.merge(a); f = false
		n.position = -bb.get_center(); p.add_child(n); p.scale = Vector3.ONE * minf(.82 / bb.size.z, 1.9); add_child(p); _show(p, Vector3(99.72, 1.36, 0)); spin = PI * .5; p.name = id
	var fl := _grid(4)
	for i in DB.WEAPON_ORDER.size():
		var w: String = DB.WEAPON_ORDER[i]; var b := UI.tog(UI.button(DB.WEAPONS[w].name, func(): gun_i = i; open(), 122, 42), i == gun_i); if not Game.s.weapons.has(w): b.modulate.a = .6
		fl.add_child(b)
	var v := _right(400); v.add_child(UI.label(D.type, 15, UI.AMB)); v.add_child(UI.label(D.name, 32, UI.INK, UI.head)); v.add_child(UI.label(D.desc, 16, UI.DIM, null, true)); var w := Game.weapon(id)
	_stat(v, "Шкода", minf(1, w.dmg * w.pellets / 200), "%d" % (w.dmg * w.pellets)); _stat(v, "Темп", w.rpm / 850.0, "%d" % w.rpm); _stat(v, "Магазин", minf(1, w.mag / 100.0), str(w.mag)); _stat(v, "Точність", 1 - w.spread / 6.0, "%d" % (100 - w.spread * 14)); _stat(v, "Віддача", minf(1, w.recoil[0] / 5.5), "%.1f" % w.recoil[0]); _stat(v, "Гучність", w.noise / 62, "%d м" % w.noise); v.add_child(UI.spacer())
	if not own:
		if not Game.tier_ok(id): v.add_child(UI.label("Потрібен АРСЕНАЛ рівня %d на базі" % D.tier, 18, UI.RED.lightened(.25))); v.add_child(UI.button("ДО БАЗИ", func(): base_i = "armory"; go("base"), 0, 48))
		else: v.add_child(UI.button("КУПИТИ · " + UI.money(D.price), func(): buy(D.price, 0, func(): Game.s.weapons[id] = {dmg=0, mag=0, stab=0}, D.name + " у твоєму арсеналі"), 0, 54, true))
		return
	var cap := Game.b("armory"); for k in [["dmg", "Боєприпас", "+14% шкоди"], ["mag", "Магазин", "+20% набоїв"], ["stab", "Стабільність", "−13% віддачі"]]:
		var l: int = Game.s.weapons[id][k[0]]; var h := UI.hbox(8); var n := UI.vbox(3, [UI.label("%s  %s" % [k[1], k[2]], 15, UI.INK), UI.pips(l, 3)]); h.add_child(UI.grow(n)); var pr := Game.upgrade_price(id, k[0]); var b := UI.button("МАКС" if l >= 3 else "АРСЕНАЛ %d" % (l + 1) if l >= cap else UI.money(pr.c, pr.s), func(): buy(pr.c, pr.s, func(): Game.s.weapons[id][k[0]] += 1, "%s: %s %d/3" % [D.name, k[1].to_lower(), l + 1]), 168, 40); b.disabled = l >= 3 or l >= cap; b.add_theme_font_size_override("font_size", 14); h.add_child(b); v.add_child(h)
	var eq: bool = id in Game.s.loadout; var b := UI.button("ВЗЯТО НА ВИЛАЗКУ" if eq else "ВЗЯТИ НА ВИЛАЗКУ", func(): Game.s.loadout[1 if D.slot == "secondary" else 0] = id; Game.save_game(); Sfx.play("equip", -4); open(), 0, 52, not eq); b.disabled = eq; v.add_child(b)

# --- ЗАГІН ---
func _squad() -> void:
	var S: Array = Game.s.squad; sq_i = clampi(sq_i, 0, S.size()); var hire := sq_i == S.size(); if is_instance_valid(stand): stand.queue_free()
	stand = Node3D.new(); add_child(stand); var show_ := DB.ALLIES.keys() if hire else [S[sq_i].role]
	for i in show_.size(): var c := _char("ally_" + show_[i], "aim" if not hire else "idle", Vector3((57.75 + i * .86) if hire else 59.3, 0, 0), stand); c.rotation.y = .18; _arm(c, DB.ALLIES[show_[i]].weapon)
	var row := _grid(4); for i in S.size(): row.add_child(UI.tog(UI.button(S[i].name, func(): sq_i = i; open(), 122, 42), i == sq_i))
	if S.size() < 6: row.add_child(UI.tog(UI.button("НАЙНЯТИ", func(): sq_i = S.size(); open(), 122, 42), hire))
	var v := _right(400); if hire: v.add_child(UI.label("НАЙМ БІЙЦІВ", 30, UI.INK, UI.head)); v.add_child(UI.label("Місць у вилазці: %d. Більше місць дають КАЗАРМИ." % Game.squad_slots(), 16, UI.DIM, null, true))
	if hire:
		for r in DB.ALLIES:
			var A: Dictionary = DB.ALLIES[r]; var h := UI.hbox(8); h.add_child(UI.grow(UI.vbox(0, [UI.label(A.name, 19, UI.INK, UI.headm), UI.label(A.desc, 15, UI.DIM, null, true)]))); var b := UI.button(UI.money(A.price), func(): buy(A.price, 0, func(): _hire(r), "%s приєднався до загону" % A.name.capitalize()), 112, 46); b.disabled = Game.b("barracks") < 1; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b); v.add_child(h); v.add_child(UI.gap(2))
		if Game.b("barracks") < 1: v.add_child(UI.button("СПОЧАТКУ ПОБУДУЙ КАЗАРМИ", func(): base_i = "barracks"; go("base"), 0, 48))
		return
	var a: Dictionary = S[sq_i]; var A: Dictionary = DB.ALLIES[a.role]; v.add_child(UI.label(A.name, 15, UI.AMB)); v.add_child(UI.label("%s · рівень %d" % [a.name, a.lvl], 30, UI.INK, UI.head)); v.add_child(UI.label(A.desc, 16, UI.DIM, null, true)); if a.wounded: v.add_child(UI.label("Важко поранений. " + ("Одужає після наступної вилазки." if Game.b("medbay") > 0 else "Потрібен МЕДПУНКТ."), 16, UI.RED.lightened(.25), null, true))
	_stat(v, "Здоров'я", A.hp * (1 + .1 * (a.lvl - 1)) / 240, "%d" % (A.hp * (1 + .1 * (a.lvl - 1)))); _stat(v, "Броня", a.armor / 3.0, "%d" % (40 * a.armor)); _stat(v, "Дальність", A.range / 85, "%d м" % A.range); _stat(v, "Досвід", minf(1, a.get("xp", 0) / (60.0 * a.lvl)), str(a.get("xp", 0))); v.add_child(UI.spacer())
	for k in [["lvl", "Рівень", "здоров'я, шкода, точність", 5, 600], ["gun", "Зброя", "+18% шкоди", 3, 700], ["armor", "Броня", "+40 захисту", 3, 550], ["skill", "Уміння", {assault="частіші гранати", sniper="точніше по босах", medic="сильніше лікування", engineer="краща турель"}[a.role], 3, 800]]:
		var l: int = a[k[0]]; var pr: int = k[4] * (l if k[0] == "lvl" else l + 1); var free_: bool = k[0] == "lvl" and a.get("xp", 0) >= 60 * l; if free_: pr = 0
		var h := UI.hbox(8); h.add_child(UI.grow(UI.vbox(3, [UI.label("%s  %s" % [k[1], k[2]], 15), UI.pips(l, k[3])]))); var b := UI.button("МАКС" if l >= k[3] else "ЗА ДОСВІД" if free_ else UI.money(pr), func(): buy(pr, 0, _train.bind(a, k[0], 60 * l if free_ else 0), "%s: %s %d" % [a.name, k[1].to_lower(), l + 1]), 116, 40); b.disabled = l >= k[3]; b.add_theme_font_size_override("font_size", 15); h.add_child(b); v.add_child(h)
	v.add_child(UI.button("ЛИШИТИ НА БАЗІ" if a.active else "ВЗЯТИ НА ВИЛАЗКУ", func(): _toggle(a), 0, 50, not a.active))
func _train(a: Dictionary, k: String, xp: int) -> void: a[k] += 1; a.xp -= xp
func _toggle(a: Dictionary) -> void:
	if not a.active and Game.s.squad.filter(func(x): return x.active).size() >= Game.squad_slots(): say("Немає місця: покращ КАЗАРМИ", false); return
	a.active = not a.active; Game.save_game(); open()
func _hire(r: String) -> void:
	var used: Array = Game.s.squad.map(func(x): return x.name); var nm := ""; for n in DB.ALLIES[r].callsign: if not n in used: nm = n; break
	if nm == "": nm = DB.ALLIES[r].callsign[0] + " %d" % (used.size() + 1)
	Game.s.squad.append({name=nm, role=r, lvl=1, gun=0, armor=0, skill=0, active=Game.s.squad.filter(func(x): return x.active).size() < Game.squad_slots(), wounded=false, xp=0}); sq_i = Game.s.squad.size() - 1

# --- НАВИЧКИ ---
func _perks() -> void:
	var v := UI.vbox(8); var p := UI.panel(v); p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; p.custom_minimum_size.x = 660; body.add_child(p); v.add_child(UI.label("НАВИЧКИ ОПЕРАТОРА", 30, UI.INK, UI.head)); v.add_child(UI.label("Діють у кожній вилазці. З третього рівня потрібні розвіддані — їх шукай у схованках і лабораторії.", 16, UI.DIM, null, true)); var q := UI.vbox(12); v.add_child(UI.scroll(q))
	for k in DB.PERKS:
		var P: Dictionary = DB.PERKS[k]; var l := Game.perk(k); var c: int = P.base * (l + 1); var it := 1 if l >= 2 else 0; var h := UI.hbox(14); h.add_child(UI.grow(UI.vbox(3, [UI.label(P.name, 20, UI.INK, UI.headm), UI.label(P.desc, 16, UI.DIM), UI.pips(l, P.max)])))
		var b := UI.button("МАКС" if l >= P.max else UI.money(c, 0, it), func(): _learn(k, c, it), 200, 46); b.disabled = l >= P.max; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b); q.add_child(h)

func _learn(k: String, c: int, it: int) -> void:
	if Game.s.intel < it: say("Потрібні розвіддані", false); return
	var l := Game.perk(k) + 1; buy(c, 0, func(): Game.s.intel -= it; Game.s.perks[k] = l, "%s: рівень %d" % [DB.PERKS[k].name, l])

# --- БАЗА ДАНИХ ---
func _database() -> void:
	var ks := DB.ENEMIES.keys(); var id: String = ks[db_i]; var E: Dictionary = DB.ENEMIES[id]; var n: int = Game.s.kills.get(id, 0); var known := n > 0 or id in ["infected", "runner"]
	if not is_instance_valid(stand) or stand.name != id:
		var p := Node3D.new(); add_child(p); var c := _char(E.models[0], "idle", Vector3.ZERO, p); c.scale = Vector3.ONE * minf(E.scale, 1.32) * (.95 if E.scale > 1.2 else 1.0); _show(p, Vector3(139.0, 0, 0)); p.name = id; spin = .25
		if not known: for mi in c.find_children("*", "MeshInstance3D", true, false): var bl := StandardMaterial3D.new(); bl.albedo_color = Color(.012, .013, .014); bl.roughness = .7; mi.material_override = bl
	var row := _grid(3); for i in ks.size(): row.add_child(UI.tog(UI.button(DB.ENEMIES[ks[i]].name, func(): db_i = i; open(), 150, 42), i == db_i))
	var v := _right(390); v.add_child(UI.label("Знищено: %d" % n, 15, UI.AMB)); v.add_child(UI.label(E.name, 34, UI.INK, UI.head)); if not known: v.add_child(UI.label("Немає даних. Знищ принаймні одного, щоб скласти досьє.", 18, UI.DIM, null, true)); return
	v.add_child(UI.label(E.desc, 18, UI.INK, null, true)); v.add_child(UI.gap(6)); v.add_child(UI.label("СЛАБКЕ МІСЦЕ", 15, UI.RED.lightened(.25), UI.bold)); v.add_child(UI.label(E.weak, 17, UI.INK, null, true)); v.add_child(UI.gap(6)); _stat(v, "Здоров'я", minf(1, E.hp / 7500 + .05), "%d" % E.hp); _stat(v, "Швидкість", E.speed[1] / 7.0, "%.1f м/с" % E.speed[1]); _stat(v, "Шкода", E.dmg / 55, "%d" % E.dmg); _stat(v, "Слух", E.hear / 3, "×%.1f" % E.hear); _stat(v, "Нагорода", E.reward / 1200.0, "%d" % E.reward)
