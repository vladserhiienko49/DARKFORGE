extends Node
## Прогрес, економіка, збереження та перехід між сценами.
signal progress_changed
const SAVE := "user://save.json"
const VERSION := 1
var s := {}
var mission := 0          ## індекс поточної місії
var mode := "raid"        ## raid | horde
var last_result := {}
var _fade: ColorRect
var _label: Label

func fresh() -> Dictionary:
	return {version=VERSION, credits=600, scrap=20, intel=0, unlocked=1, done=[], weapons={glock17={dmg=0, mag=0, stab=0}, ak74={dmg=0, mag=0, stab=0}}, loadout=["ak74", "glock17"], base_owned=false, buildings={armory=0, medbay=0, workshop=0, barracks=0, storage=0, defense=0}, perks={}, squad=[], kills={}, stats={raids=0, extracted=0, deaths=0, kills=0, best_wave=0}, news=[], organs={}, quests={}, story=[], rep=0, supply={med=0, gren=0, armor=0}}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	load_game()
	var cl := CanvasLayer.new(); cl.layer = 100; add_child(cl)
	_fade = ColorRect.new(); _fade.color = Color.BLACK; _fade.set_anchors_preset(Control.PRESET_FULL_RECT); _fade.mouse_filter = Control.MOUSE_FILTER_IGNORE; _fade.modulate.a = 0; cl.add_child(_fade)
	_label = Label.new(); _label.set_anchors_preset(Control.PRESET_FULL_RECT); _label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; _fade.add_child(_label)

func load_game() -> void:
	s = fresh()
	for path in [SAVE, SAVE + ".bak"]:
		if not FileAccess.file_exists(path): continue
		var j = JSON.parse_string(FileAccess.get_file_as_string(path))
		if j is Dictionary and j.get("version", 0) == VERSION: _merge(s, j); return

func _merge(a: Dictionary, b: Dictionary) -> void:
	for k in b:
		var v = b[k]
		if a.has(k) and a[k] is Dictionary and v is Dictionary: _merge(a[k], v)
		else: a[k] = int(v) if v is float and v == floorf(v) else v

func save_game() -> void:
	if FileAccess.file_exists(SAVE): DirAccess.copy_absolute(ProjectSettings.globalize_path(SAVE), ProjectSettings.globalize_path(SAVE + ".bak"))
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(s))
	progress_changed.emit()

func reset() -> void: s = fresh(); save_game()
func _notification(w: int) -> void:
	if w in [NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED] and not s.is_empty(): save_game()

# --- економіка ---
func can(c: int, sc := 0) -> bool: return s.credits >= c and s.scrap >= sc
func pay(c: int, sc := 0) -> bool:
	if not can(c, sc): return false
	s.credits -= c; s.scrap -= sc; save_game(); return true
func b(id: String) -> int: return s.buildings.get(id, 0) if s.base_owned else 0
func perk(id: String) -> int: return s.perks.get(id, 0)

func weapon(id: String) -> Dictionary:
	var w: Dictionary = DB.WEAPONS[id].duplicate(); var u: Dictionary = s.weapons.get(id, {dmg=0, mag=0, stab=0})
	w.id = id; w.dmg *= 1.0 + 0.14 * u.dmg; w.mag = int(ceil(w.mag * (1.0 + 0.2 * u.mag))); var r: float = (1.0 - 0.13 * u.stab) * (1.0 - 0.08 * perk("recoil"))
	w.recoil = [w.recoil[0] * r, w.recoil[1] * r]; w.spread *= 1.0 - 0.1 * u.stab; w.reload *= 1.0 - 0.08 * perk("reload"); w.reserve = int(w.reserve * (1.0 + 0.2 * b("storage"))); return w
func upgrade_price(id: String, k: String) -> Dictionary: var l: int = s.weapons[id][k]; var p: int = maxi(DB.WEAPONS[id].price, 900); return {c=int(p * (0.25 + 0.3 * l)), s=20 + 30 * l}
func tier_ok(id: String) -> bool: return DB.WEAPONS[id].tier <= b("armory")

func max_hp() -> float: return 100.0 + 15 * perk("vitality") + [0, 0, 10, 25][b("medbay")]
func start_armor() -> float: return 25.0 * b("workshop")
func medkits() -> int: return 2 + b("medbay")
func grenades() -> int: return 2 + b("workshop")
func squad_slots() -> int: return b("barracks")
func active_squad() -> Array: return s.squad.filter(func(a): return a.active and not a.wounded).slice(0, squad_slots())

## Гроші у вилазці: спершу знайдене, потім рахунок.
func wallet(L = null) -> int: return s.credits + (L.player.loot.credits if L else 0)
func spend(c: int, L = null) -> bool:
	if wallet(L) < c: return false
	if L: var a: int = mini(L.player.loot.credits, c); L.player.loot.credits -= a; c -= a
	s.credits -= c; save_game(); return true
func seen(id: String) -> bool: return id in s.story
func mark_seen(id: String) -> void: if not id in s.story: s.story.append(id); save_game()

# --- результат вилазки ---
func finish(success: bool, loot: Dictionary, stat: Dictionary) -> void:
	var m: Dictionary = DB.MISSIONS[mission]; var keep := 1.0 if success else 0.3; var news := []
	var r := {success=success, credits=int(loot.get("credits", 0) * keep), scrap=int(loot.get("scrap", 0) * keep), intel=loot.get("intel", 0) if success else 0, stat=stat, unlocked=false, mission=m.name, mode=mode, reward_c=0, reward_s=0}
	s.stats.raids += 1; s.stats.kills += stat.get("kills", 0)
	for k in stat.get("by_type", {}): s.kills[k] = s.kills.get(k, 0) + stat.by_type[k]
	if mode == "horde": s.stats.best_wave = maxi(s.stats.best_wave, stat.get("wave", 0))
	if success:
		s.stats.extracted += 1
		if stat.get("main_done", false):
			r.reward_c = m.reward.credits; r.reward_s = m.reward.scrap
			if not m.id in s.done: s.done.append(m.id)
			if s.unlocked == mission + 1 and s.unlocked < DB.MISSIONS.size(): s.unlocked += 1; r.unlocked = true
		r.reward_c += int(m.reward.credits * 0.3) * stat.get("bonus", 0)
	else: s.stats.deaths += 1
	s.credits += r.credits + r.reward_c; s.scrap += r.scrap + r.reward_s + [0, 10, 25, 45][b("storage")]; s.intel += r.intel; r.organs = loot.get("organs", {}) if success else {}
	for k in r.organs: s.organs[k] = s.organs.get(k, 0) + r.organs[k]
	for a in s.squad:
		if a.wounded and b("medbay") > 0: a.wounded = false; news.append("%s одужав у медпункті." % a.name)
	for n in stat.get("wounded", []):
		for a in s.squad: if a.name == n: a.wounded = true; news.append("%s важко поранений.%s" % [n, "" if b("medbay") > 0 else " Потрібен медпункт."])
	for a in s.squad: if a.active and not a.wounded and success: a.xp = a.get("xp", 0) + stat.get("kills", 0)
	if s.base_owned and randf() < 0.35:
		var lv := b("defense")
		if randf() < [0.0, 0.4, 0.7, 0.95][lv]:
			news.append("Напад на базу відбито."); if lv == 3: s.scrap += 30; news.append("Зібрано 30 брухту з нападників.")
		else: var lose := int(s.scrap * 0.2); s.scrap -= lose; news.append("Орда прорвалася на базу: втрачено %d брухту. Зміцни оборону." % lose)
	r.news = news; last_result = r; save_game()

func goto(path: String, txt := "") -> void:
	_label.text = txt; _label.add_theme_font_size_override("font_size", 30); if get_tree().root.has_node("UI"): pass
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP
	var t := create_tween(); t.tween_property(_fade, "modulate:a", 1.0, 0.35); await t.finished
	await get_tree().process_frame; await get_tree().process_frame
	get_tree().paused = false; get_tree().change_scene_to_file(path)
	for i in 4: await get_tree().process_frame
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE; create_tween().tween_property(_fade, "modulate:a", 0.0, 0.7)
