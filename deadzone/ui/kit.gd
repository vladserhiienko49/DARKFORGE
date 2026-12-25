extends Node
## Єдиний стиль інтерфейсу: шрифти, тема, кольори та цеглинки, з яких зібрані всі екрани.
const BG := Color(.035, .04, .042)
const INK := Color(.90, .90, .86)
const DIM := Color(.58, .60, .57)
const LINE := Color(.90, .90, .86, .14)
const AMB := Color(.93, .66, .24)
const RED := Color(.86, .22, .16)
const GRN := Color(.50, .78, .46)
const BLU := Color(.55, .76, .92)
var body: FontFile
var bold: FontFile
var head: FontFile
var headm: FontFile
var theme: Theme

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	body = _font("roboto-condensed", 400); bold = _font("roboto-condensed", 700); head = _font("oswald", 700); headm = _font("oswald", 500)
	theme = Theme.new(); theme.default_font = body; theme.default_font_size = 18
	theme.set_color("font_color", "Label", INK)
	for st in ["normal", "hover", "pressed", "disabled", "focus"]: theme.set_stylebox(st, "Button", box({normal=Color(.10, .11, .11, .82), hover=Color(.17, .17, .15, .92), pressed=AMB, disabled=Color(.07, .075, .075, .7), focus=Color(0, 0, 0, 0)}[st], {hover=AMB, focus=AMB}.get(st, LINE) if st != "disabled" else Color(1, 1, 1, .05), 12, 8))
	theme.set_color("font_color", "Button", INK); theme.set_color("font_hover_color", "Button", Color.WHITE); theme.set_color("font_focus_color", "Button", INK); theme.set_color("font_pressed_color", "Button", BG); theme.set_color("font_hover_pressed_color", "Button", BG); theme.set_color("font_disabled_color", "Button", Color(.45, .46, .44)); theme.set_font("font", "Button", bold); theme.set_font_size("font_size", "Button", 17)
	theme.set_stylebox("panel", "PanelContainer", box(Color(.035, .04, .042, .86), LINE, 18, 14))
	theme.set_stylebox("background", "ProgressBar", box(Color(1, 1, 1, .10), Color(0, 0, 0, 0), 0, 0)); theme.set_stylebox("fill", "ProgressBar", box(AMB, Color(0, 0, 0, 0), 0, 0))
	var g := box(Color(1, 1, 1, .14), Color(0, 0, 0, 0), 0, 3); theme.set_stylebox("slider", "HSlider", g); theme.set_stylebox("grabber_area", "HSlider", box(AMB, Color(0, 0, 0, 0), 0, 3)); theme.set_stylebox("grabber_area_highlight", "HSlider", box(AMB.lightened(.2), Color(0, 0, 0, 0), 0, 3))
	var im := Image.create(14, 30, false, Image.FORMAT_RGBA8); im.fill(INK); var it := ImageTexture.create_from_image(im); for k in ["grabber", "grabber_highlight", "grabber_disabled"]: theme.set_icon(k, "HSlider", it)
	var sb := box(Color(1, 1, 1, .05), Color(0, 0, 0, 0), 2, 0); theme.set_stylebox("scroll", "VScrollBar", sb); for k in ["grabber", "grabber_highlight", "grabber_pressed"]: theme.set_stylebox(k, "VScrollBar", box(Color(1, 1, 1, .25), Color(0, 0, 0, 0), 2, 0))
	get_tree().root.theme = theme

func _font(n: String, w: int) -> FontFile:
	var a: FontFile = load("res://assets/fonts/%s-cyrillic-%d-normal.woff2" % [n, w]).duplicate(); a.fallbacks = [load("res://assets/fonts/%s-latin-%d-normal.woff2" % [n, w])]; return a
func box(bg: Color, line: Color, mx := 12, my := 8) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = bg; s.border_color = line; s.set_border_width_all(1 if line.a > 0 else 0); s.content_margin_left = mx; s.content_margin_right = mx; s.content_margin_top = my; s.content_margin_bottom = my; return s

func label(t: String, size := 18, col := INK, f: Font = null, wrap := false) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); if f: l.add_theme_font_override("font", f)
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l
func button(t: String, cb: Callable, minw := 0, h := 46, primary := false) -> Button:
	var b := Button.new(); b.text = t; b.custom_minimum_size = Vector2(minw, h); b.pressed.connect(func(): Sfx.play("ui_click", -8); cb.call()); b.mouse_entered.connect(func(): if not b.disabled: Sfx.play("ui_hover", -20))
	if primary:
		b.add_theme_stylebox_override("normal", box(AMB, AMB)); b.add_theme_stylebox_override("hover", box(AMB.lightened(.22), Color.WHITE)); b.add_theme_stylebox_override("pressed", box(INK, INK)); b.add_theme_font_override("font", head); b.add_theme_font_size_override("font_size", 20)
		for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(k, BG)
	return b
func tog(b: Button, on: bool) -> Button:
	if on:
		b.add_theme_stylebox_override("normal", box(Color(AMB, .20), AMB)); b.add_theme_stylebox_override("hover", box(Color(AMB, .28), AMB)); b.add_theme_color_override("font_color", AMB)
	return b
func vbox(sep := 8, kids := []) -> VBoxContainer:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", sep); for k in kids: v.add_child(k)
	return v
func hbox(sep := 8, kids := []) -> HBoxContainer:
	var v := HBoxContainer.new(); v.add_theme_constant_override("separation", sep); for k in kids: v.add_child(k)
	return v
func grow(c: Control, r := 1.0) -> Control: c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.size_flags_stretch_ratio = r; return c
func panel(c: Control, sty: StyleBox = null) -> PanelContainer:
	var p := PanelContainer.new(); p.add_child(c); if sty: p.add_theme_stylebox_override("panel", sty)
	return p
func scroll(c: Control) -> ScrollContainer:
	var s := ScrollContainer.new(); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = Control.SIZE_EXPAND_FILL; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.add_child(c); return s
func bar(v: float, col := AMB, h := 6) -> ProgressBar:
	var p := ProgressBar.new(); p.max_value = 1; p.value = v; p.step = .001; p.show_percentage = false; p.custom_minimum_size = Vector2(0, h); p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.size_flags_horizontal = Control.SIZE_EXPAND_FILL; p.add_theme_stylebox_override("fill", box(col, Color(0, 0, 0, 0), 0, 0)); return p
## Рівень покращення: заповнені поділки.
func pips(n: int, m: int, col := AMB) -> HBoxContainer:
	var h := hbox(4); for i in m: var r := ColorRect.new(); r.custom_minimum_size = Vector2(22, 5); r.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.color = col if i < n else Color(1, 1, 1, .14); h.add_child(r)
	return h
func gap(h := 8) -> Control: var c := Control.new(); c.custom_minimum_size = Vector2(h, h); return c
func spacer() -> Control: var c := Control.new(); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.size_flags_vertical = Control.SIZE_EXPAND_FILL; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
func money(c: int, sc := 0, it := 0) -> String:
	var a := []; if c > 0: a.append("%d кр" % c)
	if sc > 0: a.append("%d брухту" % sc)
	if it > 0: a.append("%d розвідданих" % it)
	return " · ".join(a) if a.size() > 0 else "безкоштовно"
## Вирізи екрана iPhone у координатах полотна: [ліво, верх, право, низ]
func safe(vs: Vector2) -> Array:
	if not Cfg.mobile: return [0.0, 0.0, 0.0, 0.0]
	var w := Vector2(DisplayServer.window_get_size()); var r := DisplayServer.get_display_safe_area(); var k := vs.x / maxf(w.x, 1)
	return [maxf(0, r.position.x) * k, maxf(0, r.position.y) * k, maxf(0, w.x - r.end.x) * k, maxf(0, w.y - r.end.y) * k * .6]
func clear(n: Node) -> void: for c in n.get_children(): n.remove_child(c); c.queue_free()
func fade_in(c: CanvasItem, t := .25) -> void: c.modulate.a = 0; c.create_tween().tween_property(c, "modulate:a", 1.0, t)
func shade(l: Label) -> Label: l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .75)); return l
