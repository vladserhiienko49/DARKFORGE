class_name Shop extends Control
## Крамниця: купівля й продаж. Працює і в таборі під час вилазки (level), і в меню бази (level == null).
signal closed
var level = null
var mode := "trade"            ## trade | med
var seller := "Степан"
var tab := "buy"
var inline := false            ## усередині меню: без тла й кнопки «назад»
var note := ""
func _ready() -> void:
	theme = UI.theme; set_anchors_and_offsets_preset(PRESET_FULL_RECT); build()
func disc() -> float: return clampf(1.0 - .02 * Game.s.rep, .8, 1.1)
func build() -> void:
	UI.clear(self); var m := MarginContainer.new(); m.set_anchors_preset(PRESET_FULL_RECT); var q := UI.safe(get_viewport_rect().size); var i := 0
	if not inline: var bg := ColorRect.new(); bg.color = Color(.02, .024, .025, .80); bg.set_anchors_preset(PRESET_FULL_RECT); add_child(bg)
	for s in ["left", "top", "right", "bottom"]: m.add_theme_constant_override("margin_" + s, 0 if inline else int([90, 36, 90, 28][i] + q[i])); i += 1
	add_child(m); var v := UI.vbox(10); m.add_child(v); var h := UI.hbox(18); v.add_child(h); h.add_child(UI.label(seller.to_upper(), 32, UI.INK, UI.head)); h.add_child(UI.spacer()); h.add_child(UI.label("%d кр" % Game.wallet(level), 26, UI.AMB, UI.head)); h.add_child(UI.label("%d брухту" % scrap(), 20, UI.DIM, UI.headm))
	var t := UI.hbox(8); v.add_child(t); for a in [["buy", "КУПИТИ"], ["sell", "ПРОДАТИ"], ["organs", "ОРГАНИ"]]: t.add_child(UI.tog(UI.button(a[1], func(): tab = a[0]; note = ""; build(), 170, 44), tab == a[0]))
	t.add_child(UI.spacer()); t.add_child(UI.label("Репутація %+d" % Game.s.rep, 16, UI.GRN if Game.s.rep > 0 else UI.DIM)); var l := UI.vbox(6); v.add_child(UI.panel(UI.scroll(l))); v.get_child(-1).size_flags_vertical = SIZE_EXPAND_FILL
	match tab:
		"buy": _buy(l)
		"sell": _sell(l)
		"organs": _organs(l)
	var f := UI.hbox(12); v.add_child(f); f.add_child(UI.grow(UI.label(note, 18, UI.AMB))); if not inline: f.add_child(UI.button("НАЗАД ДО РОЗМОВИ", func(): closed.emit(), 260, 48))
func scrap() -> int: return Game.s.scrap + (level.player.loot.scrap if level else 0)
func row(l: Control, icon: Texture2D, n: String, sub: String, btn: String, cb: Callable, off := false) -> void:
	var h := UI.hbox(14); if icon: var r := TextureRect.new(); r.texture = icon; r.custom_minimum_size = Vector2(64, 64); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.add_child(r)
	var t := UI.vbox(0, [UI.label(n, 19, UI.INK, UI.headm), UI.label(sub, 15, UI.DIM, null, true)]); t.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(UI.grow(t)); var b := UI.button(btn, cb, 190, 46); b.disabled = off; b.size_flags_vertical = SIZE_SHRINK_CENTER; h.add_child(b); l.add_child(h)
func deal(c: int, fn: Callable, txt: String) -> void:
	if not Game.spend(c, level): note = "Не вистачає кредитів: треба %d" % c; Sfx.play("ui_deny", -6)
	else: fn.call(); note = txt; Sfx.play("ui_buy", -6); Game.save_game()
	build()
func earn(c: int, fn: Callable, txt: String) -> void:
	fn.call(); Sfx.play("coins", -4); note = "%s  +%d кр" % [txt, c]
	if level: level.player.loot.credits += c
	else: Game.s.credits += c; Game.save_game()
	build()
func _give(k: String) -> void:
	if level == null: Game.s.supply[k] += 1; return
	var p: Player = level.player
	match k:
		"ammo": level.ammo_refill(20.0)
		"med": p.medkits += 1
		"gren": p.grenades += 1
		"armor": p.armor = minf(p.max_armor, p.armor + 50)
func _buy(l: Control) -> void:
	for k in DB.GOODS:
		var g: Dictionary = DB.GOODS[k]; if g.get("raid", false) and level == null or mode == "med" and k in ["ammo", "gren"]: continue
		var c := int(g.c * disc()); var have: int = 0 if k == "ammo" else Game.s.supply[k] if level == null else {med=level.player.medkits, gren=level.player.grenades, armor=int(level.player.armor)}[k]
		row(l, null, g.name, "До повного запасу" if k == "ammo" else "+50 до захисту · зараз %d" % have if k == "armor" and level else ("У тебе: %d" % have if level else "На наступну вилазку: %d" % have), "%d кр" % c, func(): deal(c, func(): _give(k), g.name + " — твоє"), level != null and k == "armor" and level.player.armor >= level.player.max_armor)
	if mode == "med": return
	for id in DB.WEAPON_ORDER:
		var D: Dictionary = DB.WEAPONS[id]; var own: bool = Game.s.weapons.has(id); var c := int(D.price * (1.0 if Game.tier_ok(id) else 1.35) * disc())
		if own and (level == null or level.player.gun.slots.any(func(s): return s.def.id == id)): continue
		row(l, null, D.name, "%s · шкода %d · магазин %d%s" % [D.type, D.dmg * D.pellets, D.mag, "" if Game.tier_ok(id) else " · без твого арсеналу дорожче"], "ВЗЯТИ В РУКИ" if own else "%d кр" % c, _equip.bind(id) if own else func(): deal(c, func(): _weapon(id), D.name + " тепер у твоєму арсеналі"))
	row(l, null, "10 брухту", "Для будівництва бази", "%d кр" % int(60 * disc()), func(): deal(int(60 * disc()), func(): Game.s.scrap += 10, "Брухт відправлено на базу"))
func _weapon(id: String) -> void: Game.s.weapons[id] = {dmg=0, mag=0, stab=0}; Game.s.loadout[1 if DB.WEAPONS[id].slot == "secondary" else 0] = id; if level: level.player.gun.give(id)
func _equip(id: String) -> void: level.player.gun.give(id); Game.s.loadout[1 if DB.WEAPONS[id].slot == "secondary" else 0] = id; note = DB.WEAPONS[id].name + " у руках"; Sfx.play("equip", -4); build()
func _take(k: String, n: int) -> void:   # спершу з рюкзака, потім зі складу
	if level: var a: int = mini(level.player.loot[k], n); level.player.loot[k] -= a; n -= a
	Game.s[k] -= n
func _sell(l: Control) -> void:
	if mode == "trade":
		for n in [10, 50]: row(l, null, "%d брухту" % n, "Є %d" % scrap(), "+%d кр" % (n * 3), func(): earn(n * 3, func(): _take("scrap", n), "Продано брухт"), scrap() < n)
		var it: int = Game.s.intel + (level.player.loot.intel if level else 0); row(l, null, "Розвіддані", "Є %d · потрібні для навичок від 3 рівня" % it, "+220 кр", func(): earn(220, func(): _take("intel", 1), "Продано розвіддані"), it < 1)
	for a in [["med", "Аптечка", 55], ["gren", "Граната", 45]]:
		var have: int = Game.s.supply[a[0]] if level == null else level.player.medkits if a[0] == "med" else level.player.grenades
		row(l, null, a[1], "Є %d" % have, "+%d кр" % a[2], func(): earn(a[2], func(): _less(a[0]), "Продано"), have < 1)
func _less(k: String) -> void:
	if level == null: Game.s.supply[k] -= 1
	elif k == "med": level.player.medkits -= 1
	else: level.player.grenades -= 1
static func organ_price(k: String) -> int: return int(DB.ORGANS[k].price * (1.0 + .03 * clampi(Game.s.rep, -5, 12)))
func _organs(l: Control) -> void:
	var any := false; for k in DB.ORGANS:
		var a: int = Game.s.organs.get(k, 0); var b: int = level.player.loot.organs.get(k, 0) if level else 0; if a + b < 1: continue
		any = true; var c := organ_price(k); row(l, load("res://assets/ui/%s.png" % DB.ORGANS[k].prop), "%s  ×%d" % [DB.ORGANS[k].name, a + b], DB.ORGANS[k].desc, "+%d кр" % c, func(): earn(c, func(): _take_organ(k), "Продано: " + DB.ORGANS[k].name.to_lower()))
	if not any: l.add_child(UI.label("Органів немає. Шанс знайти орган у вбитому мутанті — %d%%. З різних мутантів падають різні органи." % roundi(100 * chance()), 18, UI.DIM, null, true))
static func chance() -> float: return DB.ORGAN_CHANCE + .01 * Game.perk("organs")
func _take_organ(k: String) -> void:
	var d: Dictionary = level.player.loot.organs if level and level.player.loot.organs.get(k, 0) > 0 else Game.s.organs; d[k] -= 1; if d[k] < 1: d.erase(k)
func _input(e: InputEvent) -> void: if not inline and e.is_action_pressed("pause"): get_viewport().set_input_as_handled(); closed.emit()
