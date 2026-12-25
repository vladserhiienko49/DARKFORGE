class_name SettingsPanel extends VBoxContainer
## Спільна панель налаштувань для меню та паузи.
var tabs := ["ГРАФІКА", "КЕРУВАННЯ", "ЗВУК ТА ІНТЕРФЕЙС"]
var tab := 0
var armed := false
func _ready() -> void: add_theme_constant_override("separation", 8); size_flags_horizontal = SIZE_EXPAND_FILL; size_flags_vertical = SIZE_EXPAND_FILL; build()
func build() -> void:
	UI.clear(self); var h := UI.hbox(6); add_child(h)
	for i in 3: h.add_child(UI.grow(UI.tog(UI.button(tabs[i], func(): tab = i; build(), 0, 42), i == tab)))
	var v := UI.vbox(4); add_child(UI.scroll(v)); var o := Cfg.d
	match tab:
		0:
			_opt(v, "Якість графіки", "quality", ["Низька", "Середня", "Висока"], [0, 1, 2]); _opt(v, "Тіні", "shadows", ["Вимкнено", "Близькі", "Повні"], [0, 1, 2]); _sl(v, "Дальність промальовування", "view", .5, 1.5, "%d%%", 100)
			_opt(v, "Активних мутантів", "enemies", ["Менше", "Норма", "Більше"], [0, 1, 2]); _opt(v, "Обмеження FPS", "fps", ["30", "60", "120", "Без ліміту"], [30, 60, 120, 0]); _sl(v, "Поле зору", "fov", 60, 100, "%d°", 1); _opt(v, "Кров", "blood", ["Вимк.", "Увімк."], [false, true])
			if not Cfg.mobile: _opt(v, "Вікно", "full", ["У вікні", "На весь екран"], [false, true])
		1:
			_opt(v, "Сенсорне керування", "touch", ["Авто", "Вимк.", "Увімк."], [-1, 0, 1]); _sl(v, "Чутливість миші", "sens", .2, 3, "%.2f", 1); _sl(v, "Чутливість дотику", "touch_sens", .3, 3, "%.2f", 1); _sl(v, "Чутливість у прицілі", "ads_sens", .2, 1.5, "%.2f", 1); _opt(v, "Інверсія по вертикалі", "invert", ["Ні", "Так"], [false, true]); _opt(v, "Допомога прицілу (дотик)", "aim_assist", ["Вимк.", "Увімк."], [false, true])
			if Cfg.mobile: _opt(v, "Вібрація", "vibration", ["Вимк.", "Увімк."], [false, true])
			if not Cfg.touch: v.add_child(UI.label("WASD рух · Shift біг · Ctrl присісти · Space стрибок · ЛКМ вогонь · ПКМ приціл · R перезарядка · 1/2/Q зброя · E дія · G граната · H аптечка · F ліхтар · V приклад · T команда загону · Esc пауза", 15, UI.DIM, null, true))
		2:
			_sl(v, "Загальна гучність", "master", 0, 1, "%d%%", 100); _sl(v, "Музика", "music", 0, 1, "%d%%", 100); _sl(v, "Ефекти", "sfx", 0, 1, "%d%%", 100); _sl(v, "Розмір інтерфейсу", "hud", .75, 1.4, "%d%%", 100)
			var b := UI.button("ВИДАЛИТИ ПРОГРЕС" if not armed else "НАТИСНИ ЩЕ РАЗ ДЛЯ ПІДТВЕРДЖЕННЯ", _wipe, 340); b.size_flags_horizontal = SIZE_SHRINK_BEGIN; if get_tree().current_scene is Level: b.disabled = true
			v.add_child(UI.gap(10)); v.add_child(b)
func _row(v: Control, t: String) -> HBoxContainer: var h := UI.hbox(10); h.custom_minimum_size.y = 46; var l := UI.label(t, 18); l.custom_minimum_size.x = 250; l.size_flags_vertical = SIZE_FILL; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; h.add_child(l); v.add_child(h); return h
func _opt(v: Control, t: String, k: String, names: Array, vals: Array) -> void:
	var h := _row(v, t); for i in vals.size(): h.add_child(UI.grow(UI.tog(UI.button(names[i], func(): Cfg.set_v(k, vals[i]); build(), 0, 40), Cfg.d[k] == vals[i])))
func _sl(v: Control, t: String, k: String, a: float, b: float, f: String, m: float) -> void:
	var h := _row(v, t); var s := HSlider.new(); s.min_value = a; s.max_value = b; s.step = (b - a) / 40.0; s.value = Cfg.d[k]; s.size_flags_horizontal = SIZE_EXPAND_FILL; s.size_flags_vertical = SIZE_FILL; s.custom_minimum_size.y = 40; var l := UI.label(f % (Cfg.d[k] * m), 18, UI.AMB, UI.bold); l.custom_minimum_size.x = 60; l.size_flags_vertical = SIZE_FILL; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	s.value_changed.connect(func(x): Cfg.d[k] = x; l.text = f % (x * m); if k in ["master", "music", "sfx"]: Cfg.volumes()); s.drag_ended.connect(func(_c): Cfg.set_v(k, s.value)); h.add_child(s); h.add_child(l)
func _wipe() -> void:
	if armed: Game.reset(); Sfx.play("ui_deny")
	armed = not armed; build()
