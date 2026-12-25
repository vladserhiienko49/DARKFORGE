extends Control
func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); theme = UI.theme; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Sfx.ambience(""); Sfx.play_music("music_menu", -8); var r: Dictionary = Game.last_result
	if r.is_empty(): r = {success=false, credits=0, scrap=0, intel=0, stat={}, unlocked=false, mission="", mode="raid", reward_c=0, reward_s=0, news=[]}
	var bg := TextureRect.new(); bg.set_anchors_preset(PRESET_FULL_RECT); bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; var f := "res://assets/ui/map_%s.jpg" % DB.MISSIONS[Game.mission].id
	if ResourceLoader.exists(f): bg.texture = load(f)
	bg.modulate = Color(.32, .34, .34) if r.success else Color(.36, .16, .13); add_child(bg)
	var m := MarginContainer.new(); m.set_anchors_preset(PRESET_FULL_RECT); var q := UI.safe(get_viewport_rect().size); var i := 0; for s in ["left", "top", "right", "bottom"]: m.add_theme_constant_override("margin_" + s, int([64, 40, 64, 36][i] + q[i])); i += 1
	add_child(m); var h := UI.hbox(60); m.add_child(h); var v := UI.vbox(6); h.add_child(UI.grow(v, 1.1)); var st: Dictionary = r.stat
	v.add_child(UI.label(r.mission, 18, UI.AMB)); v.add_child(UI.label(("ОРДУ ЗУПИНЕНО" if r.mode == "horde" and r.stat.get("main_done", false) else "ЕВАКУЙОВАНО") if r.success else "ВИЛАЗКУ ПРОВАЛЕНО", 60, UI.INK if r.success else UI.RED.lightened(.15), UI.head)); v.add_child(UI.label("Уся здобич у тебе." if r.success else "Вдалося зберегти лише 30% здобичі.", 19, UI.DIM)); v.add_child(UI.gap(14))
	for k in [["Час", "%d:%02d" % [int(st.get("time", 0)) / 60, int(st.get("time", 0)) % 60]], ["Знищено мутантів", str(st.get("kills", 0))], ["У голову", str(st.get("head", 0))], ["Відірвано кінцівок", str(st.get("limbs", 0))], ["Відкрито місць", str(st.get("places", 0))]] + ([["Хвиля", str(st.get("wave", 0))]] if r.mode == "horde" else [["Додаткові завдання", "%d/2" % st.get("bonus", 0)]]): _row(v, k[0], k[1])
	if r.unlocked: v.add_child(UI.gap(10)); v.add_child(UI.label("ВІДКРИТО: " + DB.MISSIONS[Game.s.unlocked - 1].name, 24, UI.GRN, UI.head))
	var p := UI.vbox(8); h.add_child(UI.grow(UI.panel(p))); p.add_child(UI.label("ОТРИМАНО", 22, UI.DIM, UI.headm)); _row(p, "Здобич", UI.money(r.credits, r.scrap, r.intel) if r.credits + r.scrap + r.intel > 0 else "нічого"); if r.reward_c + r.reward_s > 0: _row(p, "Нагорода", UI.money(r.reward_c, r.reward_s))
	for k in r.get("organs", {}): _row(p, DB.ORGANS[k].name.capitalize(), "×%d" % r.organs[k])
	_row(p, "Усього кредитів", str(Game.s.credits)); _row(p, "Усього брухту", str(Game.s.scrap)); if r.news.size() > 0: p.add_child(UI.gap(6)); p.add_child(UI.label("ЗВЕДЕННЯ", 20, UI.DIM, UI.headm)); for n in r.news: p.add_child(UI.label(n, 17, UI.INK, null, true))
	p.add_child(UI.spacer()); p.add_child(UI.button("НА БАЗУ" if Game.s.base_owned else "ДО МЕНЮ", func(): Game.goto("res://ui/menu.tscn"), 0, 56, true)); p.add_child(UI.button("ПОВТОРИТИ ВИЛАЗКУ", func(): Game.goto("res://world/level.tscn", DB.MISSIONS[Game.mission].name), 0, 48)); UI.fade_in(m, .6)
func _row(v: Control, a: String, b: String) -> void: var h := UI.hbox(); h.add_child(UI.grow(UI.label(a, 18, UI.DIM))); h.add_child(UI.label(b, 20, UI.INK, UI.bold)); v.add_child(h)
