class_name HUD extends CanvasLayer
## Бойовий інтерфейс: усе малюється одним проходом; тут же сенсорне керування й пауза.
var level
var pl: Player
var c: Control                 ## полотно
var W := 1280.0; var H := 720.0
var S := 1.0
var sf := [0.0, 0.0, 0.0, 0.0]
var obj_t := -1.0
var exit_k := 0.0
var msgs: Array = []           ## [текст, колір, час]
var picks: Array = []
var kills: Array = []
var marks: Array = []          ## [вузол, підпис, час]
var arcs: Array = []           ## [точка, час]
var hm := 0.0; var hm_kill := false; var hm_head := false
var tt := 0.0; var ta := ""; var tb := ""
var bz: Zombie; var bz_k := 1.0
var red := 0.0
var vig: TextureRect
var scope: ColorRect
var pause: Control
var paused := false
# дотик
var fing := {}                 ## index -> {role, a, p}
var joy_a := Vector2.ZERO; var joy := Vector2.ZERO
var btn := {}
var clock := 0.0

func _ready() -> void:
	layer = 10; process_mode = Node.PROCESS_MODE_ALWAYS; pl = level.player; pl.use_touch = Cfg.touch; pl.hurt.connect(func(p): arcs.append([p, 1.6]); red = 1.0)
	vig = TextureRect.new(); var g := GradientTexture2D.new(); var gr := Gradient.new(); gr.offsets = [.45, 1.]; gr.colors = [Color(1, 1, 1, 0), Color(1, 1, 1, 1)]; g.gradient = gr; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(1.08, .5); vig.texture = g; vig.stretch_mode = TextureRect.STRETCH_SCALE; vig.set_anchors_preset(Control.PRESET_FULL_RECT); vig.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(vig)
	scope = ColorRect.new(); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/scope.gdshader"); scope.material = sm; scope.set_anchors_preset(Control.PRESET_FULL_RECT); scope.mouse_filter = Control.MOUSE_FILTER_IGNORE; scope.visible = false; add_child(scope)
	c = Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.draw.connect(_draw_hud); add_child(c); Cfg.changed.connect(_layout); get_viewport().size_changed.connect(_layout); _layout()

func _layout() -> void:
	S = Cfg.d.hud; var v := get_viewport().get_visible_rect().size; W = v.x / S; H = v.y / S; c.scale = Vector2.ONE * S; c.size = Vector2(W, H); sf = UI.safe(v).map(func(x): return x / S); (scope.material as ShaderMaterial).set_shader_parameter("aspect", v.x / v.y)
	if pl: pl.use_touch = Cfg.touch
	if not Cfg.touch: _release()
	var r: float = W - sf[2]; var b: float = H - sf[3]; btn = {
		fire=[Vector2(r - 118, b - 176), 54.0], fire2=[Vector2(sf[0] + 62, b - 330), 34.0], ads=[Vector2(r - 238, b - 112), 38.0], jump=[Vector2(r - 58, b - 62), 34.0], crouch=[Vector2(r - 146, b - 54), 32.0], reload=[Vector2(r - 228, b - 214), 34.0],
		grenade=[Vector2(r - 50, b - 280), 30.0], heal=[Vector2(r - 134, b - 294), 30.0], melee=[Vector2(r - 312, b - 50), 27.0], light=[Vector2(r - 46, sf[1] + 128), 25.0], squad=[Vector2(r - 106, sf[1] + 128), 25.0], pause=[Vector2(r - 36, sf[1] + 34), 24.0], swap=[Vector2(W * .5 + 118, b - 40), 46.0], use=[Vector2(W * .64, H * .60), 44.0]}

# --- API рівня ---
func title(a: String, b: String) -> void: ta = a; tb = b; tt = 4.5
func msg(t: String, col := UI.INK) -> void:
	if not msgs.is_empty() and msgs[-1][0] == t: msgs[-1][2] = 3.5; return
	msgs.append([t, col, 3.5]); if msgs.size() > 3: msgs.pop_front()
func refresh() -> void: pass
func hit(r: Dictionary) -> void:
	hm = .22; hm_kill = r.kill; hm_head = r.head or r.get("core", false); Sfx.play("killmark" if r.kill else "hitmark", -9, 1.25 if hm_head else 1.0)
func kill(z) -> void: kills.append([z.cfg.name, z.cfg.reward, 2.6]); if kills.size() > 4: kills.pop_front()
func boss(z) -> void: bz = z; bz_k = 1.0
func pick(n: String, k: int) -> void: picks.append(["+%d %s" % [k, n] if k > 0 else "+ " + n, 2.4]); if picks.size() > 5: picks.pop_front()
func mark(n: Node3D, l: String, t: float) -> void: marks.append([n, l, t])

func _process(dt: float) -> void:
	if get_tree().paused: return
	clock += dt; tt -= dt; hm -= dt; red = maxf(0, red - dt * 1.6)
	for a in [msgs, kills, marks]: for i in range(a.size() - 1, -1, -1): a[i][2] -= dt; if a[i][2] <= 0: a.remove_at(i)
	for a in [picks, arcs]: for i in range(a.size() - 1, -1, -1): a[i][1] -= dt; if a[i][1] <= 0: a.remove_at(i)
	var hk := pl.hp / pl.max_hp; var low := clampf((.4 - hk) / .4, 0, 1); vig.modulate = Color(.42, .01, .0, clampf(red * .65 + low * (.55 + .12 * sin(clock * 6)), 0, .9)) if red + low > .01 else Color(0, 0, 0, .38)
	var sc: bool = pl.gun.w().def.has("scope") and pl.gun.ads > .85 and not pl.dead; scope.visible = sc; pl.gun.visible = not sc and not pl.dead; if sc: (scope.material as ShaderMaterial).set_shader_parameter("sway", Vector2(sin(clock * .9), cos(clock * 1.3)) * .004 + Vector2(-pl.rec_back.y, pl.rec_back.x) * .01)
	if is_instance_valid(bz): bz_k = lerpf(bz_k, bz.hp / bz.max_hp, 1 - exp(-6 * dt))
	if Cfg.touch: _touch(dt)
	c.queue_redraw()
## Показує знайдений орган: іконка, назва, ціна.
func organ(k: String) -> void:
	var o: Dictionary = DB.ORGANS[k]; var h := UI.hbox(14); var r := TextureRect.new(); r.texture = load("res://assets/ui/%s.png" % o.prop); r.custom_minimum_size = Vector2(76, 76); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.add_child(r)
	var d := UI.label(o.desc, 15, UI.DIM, null, true); d.custom_minimum_size.x = 300; h.add_child(UI.vbox(1, [UI.label("РІДКІСНИЙ ОРГАН", 13, UI.AMB, UI.bold), UI.label(o.name, 22, UI.INK, UI.head), d, UI.label("Торговці дають близько %d кр" % Shop.organ_price(k), 14, UI.GRN)])); var p := UI.panel(h); p.theme = UI.theme; p.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(p); p.position = Vector2(26 + sf[0], get_viewport().get_visible_rect().size.y * .5); var t := p.create_tween(); t.tween_interval(5); t.tween_property(p, "modulate:a", 0.0, .5); t.tween_callback(p.queue_free)

# --- малювання ---
func T(p: Vector2, t: String, s := 16, col := UI.INK, al := 0, f: Font = null) -> void:
	var fo: Font = f if f else UI.bold; var w := fo.get_string_size(t, 0, -1, s).x; var q := p - Vector2(w * .5 * al, 0); c.draw_string_outline(fo, q, t, 0, -1, s, 4, Color(0, 0, 0, .55 * col.a)); c.draw_string(fo, q, t, 0, -1, s, col)
func B(p: Vector2, sz: Vector2, k: float, col: Color) -> void: c.draw_rect(Rect2(p, sz), Color(0, 0, 0, .5)); c.draw_rect(Rect2(p, Vector2(sz.x * clampf(k, 0, 1), sz.y)), col)
func _draw_hud() -> void:
	if pl.dead: _dead(); return
	var ctr := Vector2(W, H) * .5; _markers(ctr); _cross(ctr); _compass(); _left(); _bottom(); _center(ctr); if Cfg.touch: _pads()
	elif Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not paused: T(ctr + Vector2(0, 90), "НАТИСНИ, ЩОБ ПРОДОВЖИТИ", 18, UI.AMB, 1)
func _dead() -> void: c.draw_rect(Rect2(0, 0, W, H), Color(.12, 0, 0, .45)); T(Vector2(W * .5, H * .48), "ТИ ЗАГИНУВ", 64, Color(.85, .16, .1), 1, UI.head); T(Vector2(W * .5, H * .48 + 40), "Врятовано 30% здобичі", 20, UI.INK, 1)

func _cross(m: Vector2) -> void:
	var g := pl.gun; var a := 1.0 - smoothstep(.3, .75, g.ads); if pl.sprinting: a *= .35
	if a > .02:
		var r: float = maxf(4.0, tan(deg_to_rad(g.spread())) / tan(deg_to_rad(pl.cam.fov * .5)) * H * .5); var col := Color(.95, .95, .9, .85 * a); if aim_red: col = Color(1, .3, .22, .95 * a)
		for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: c.draw_line(m + d * r, m + d * (r + 8), Color(0, 0, 0, .5 * a), 4); c.draw_line(m + d * r, m + d * (r + 8), col, 1.8)
		c.draw_circle(m, 1.4, col)
	if hm > 0:
		var k := hm / .22; var col := Color(1, .22, .14, k) if hm_kill else (Color(1, .75, .25, k) if hm_head else Color(1, 1, 1, k)); var r2 := 8.0 + (1 - k) * 4; for d in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: c.draw_line(m + d * r2, m + d * (r2 + (9 if hm_kill else 6)), col, 2.4)
	for q in arcs:
		var to: Vector3 = q[0] - pl.global_position; if Vector2(to.x, to.z).length() < .1: continue
		_arc(m, to, 118, Color(.95, .16, .08, clampf(q[1], 0, 1) * .9), .30, 7)
	var i := 0; for z in get_tree().get_nodes_in_group("enemy"):
		var to: Vector3 = z.global_position - pl.global_position; if to.length() > 9 or z.st in ["idle", "wander"] or i > 5 or z.cloaked: continue
		if absf(wrapf(_rel(to), -PI, PI)) > .75: _arc(m, to, 150, Color(1, .55, .15, .55 * (1 - to.length() / 11)), .10, 5); i += 1
var aim_red := false
func _rel(to: Vector3) -> float: return wrapf(atan2(to.x, -to.z) + deg_to_rad(pl.yaw), -PI, PI)
func _arc(m: Vector2, to: Vector3, r: float, col: Color, w: float, th: float) -> void: var a := _rel(to) - PI * .5; c.draw_arc(m, r, a - w, a + w, 16, col, th, true)

func _compass() -> void:
	var x := W * .5; var y: float = sf[1] + 26; var w := 210.0 if W > 1000 else 160.0; var hd := wrapf(-pl.yaw, 0, 360)
	for d in range(0, 360, 15):
		var o := wrapf(d - hd, -180, 180); if absf(o) > 62: continue
		var px := x + o / 62 * w; var a := 1.0 - pow(absf(o) / 62, 3); var nm: String = {0: "ПН", 45: "ПН-СХ", 90: "СХ", 135: "ПД-СХ", 180: "ПД", 225: "ПД-ЗХ", 270: "ЗХ", 315: "ПН-ЗХ"}.get(d, "")
		if nm != "": T(Vector2(px, y), nm, 17 if nm.length() == 2 else 12, Color(UI.INK, a), 1)
		else: c.draw_line(Vector2(px, y - 9), Vector2(px, y - 3), Color(UI.INK, a * .5), 1.5)
	c.draw_line(Vector2(x - w, y + 8), Vector2(x + w, y + 8), UI.LINE, 1); c.draw_colored_polygon([Vector2(x - 5, y + 14), Vector2(x + 5, y + 14), Vector2(x, y + 7)], UI.AMB)
	for t in _targets(): var o := rad_to_deg(_rel(t[0] - pl.global_position)); c.draw_circle(Vector2(x + clampf(o / 62, -1, 1) * w, y + 8), 4, t[2])
	# рівень тривоги
	var n := 10; var hot: float = 1.0 if level.frenzy else level.heat; for i in n: c.draw_rect(Rect2(x - 60 + i * 12, y + 20, 10, 4), (Color(.95, .25 + .4 * (1 - hot), .12) if i < ceili(hot * n) else Color(1, 1, 1, .15)))
	T(Vector2(x, y + 39), "ОРДА" if level.frenzy else "ТРИВОГА", 12, UI.RED.lightened(.25) if level.frenzy and fmod(clock, .8) < .5 else UI.DIM, 1)
	if is_instance_valid(bz) and bz.st != "dead": var bw := minf(520, W * .42); T(Vector2(x, y + 66), "%s · ФАЗА %d" % [bz.cfg.name, bz.phase], 20, UI.INK, 1, UI.head); c.draw_rect(Rect2(x - bw * .5 - 2, y + 73, bw + 4, 12), Color(0, 0, 0, .6)); B(Vector2(x - bw * .5, y + 75), Vector2(bw, 8), bz_k, UI.RED)

func _targets() -> Array:
	var o := []; if level.step < level.steps.size() and Game.mode != "horde": for p in level.steps[level.step].points: if is_instance_valid(p): o.append([p.global_position + Vector3.UP * 1.2, "", UI.AMB])
	if level.exit_open: o.append([level.exit_p + Vector3.UP * 1.6, "ЕВАКУАЦІЯ", UI.GRN])
	for m in marks: if is_instance_valid(m[0]): o.append([m[0].global_position + Vector3.UP, m[1], UI.BLU])
	for m in Quest.marks(level): o.append([m[0], m[1], Color(.45, .85, 1)])
	for a in get_tree().get_nodes_in_group("ally"): if a.dead and not a.lost: o.append([a.global_position + Vector3.UP * .8, "%s · %d с" % [a.data.name, int(a.bleed)], UI.RED.lightened(.2)])
	return o
func _markers(m: Vector2) -> void:
	for t in _targets():
		var p: Vector3 = t[0]; var back := pl.cam.is_position_behind(p); var s := pl.cam.unproject_position(p) / S; var e := Vector2(W, H) * .5 - Vector2(70, 96)
		if back: s = m - (s - m).normalized() * 4000
		var o := s - m; var k := maxf(absf(o.x) / e.x, absf(o.y) / e.y); if k > 1: s = m + o / k
		var d := pl.global_position.distance_to(p); var a := .95 if s.distance_to(m) > 60 else .4; var q := 6.0; c.draw_colored_polygon([s + Vector2(0, -q - 2), s + Vector2(q + 2, 0), s + Vector2(0, q + 2), s + Vector2(-q - 2, 0)], Color(0, 0, 0, .5 * a)); c.draw_colored_polygon([s + Vector2(0, -q), s + Vector2(q, 0), s + Vector2(0, q), s + Vector2(-q, 0)], Color(t[2], a)); T(s + Vector2(0, 24), (t[1] + "  " if t[1] != "" else "") + "%d м" % int(d), 14, Color(UI.INK, a), 1)
	for al in get_tree().get_nodes_in_group("ally"):
		if al.dead: continue
		var p2: Vector3 = al.global_position + Vector3.UP * 2.05; if pl.cam.is_position_behind(p2) or p2.distance_to(pl.global_position) > 40: continue
		var s2 := pl.cam.unproject_position(p2) / S; T(s2, al.data.name, 13, Color(UI.BLU, .85), 1); B(s2 + Vector2(-18, 5), Vector2(36, 3), al.hp / al.max_hp, UI.BLU)

	for n in get_tree().get_nodes_in_group("npc"):
		if n.dead: continue
		var p3: Vector3 = n.global_position + Vector3.UP * 2.0; var q3 := p3.distance_to(pl.global_position); if q3 > (16.0 if not n.hostile() else 0.0) or pl.cam.is_position_behind(p3): continue
		T(pl.cam.unproject_position(p3) / S, n.d.name, 13, Color(.7, .9, .75, clampf((16 - q3) / 5, 0, .9)), 1)

func _left() -> void:
	var x: float = sf[0] + 26; var y: float = sf[1] + 32
	if level.step < level.steps.size():
		var s: Dictionary = level.steps[level.step]; c.draw_rect(Rect2(x - 10, y - 15, 3, 18), UI.AMB); T(Vector2(x, y), s.text + ("  %d/%d" % [s.n, s.need] if s.need > 1 else ""), 18, UI.INK)
		if s.kind == "hold": y += 22; T(Vector2(x, y), "Залишилось %d с — будь у зоні" % int(ceil(s.t)), 15, UI.AMB)
	elif level.exit_open: c.draw_rect(Rect2(x - 10, y - 15, 3, 18), UI.GRN); T(Vector2(x, y), "Дістанься точки евакуації", 18, UI.GRN)
	for b in level.bonus: y += 22; T(Vector2(x, y), "%s  %s" % [b.text, "виконано" if b.n >= b.need else "%d/%d" % [b.n, b.need]], 15, UI.GRN if b.n >= b.need else UI.DIM)
	for q in Quest.lines(level): y += 22; T(Vector2(x, y), q[0], 15, UI.GRN if q[1] else Color(.55, .82, .95))
	y += 26; T(Vector2(x, y), "%d кр   %d брухту" % [pl.loot.credits, pl.loot.scrap], 15, UI.AMB); y += 30
	for a in get_tree().get_nodes_in_group("ally"):
		T(Vector2(x, y), a.data.name, 16, UI.RED.lightened(.2) if a.dead else UI.INK); T(Vector2(x + 82, y), ("ВТРАЧЕНО" if a.lost else "ПОРАНЕНИЙ" if a.dead else "ПЕРЕЗАРЯДКА" if a.reload_t > 0 else {follow="за мною", hold="тримає", attack="штурм"}[a.order]), 12, UI.DIM); B(Vector2(x, y + 6), Vector2(150, 4), a.hp / a.max_hp, UI.BLU if a.hp > a.max_hp * .35 else UI.RED); if a.armor > 0: B(Vector2(x, y + 11), Vector2(150, 2), a.armor / 120.0, UI.INK)
		y += 34
	y = sf[1] + 70 if not Cfg.touch else sf[1] + 180; var rx: float = W - sf[2] - 26
	for k in kills: _tr(Vector2(rx, y), "%s  +%d" % [k[0], k[1]], 15, Color(UI.INK, clampf(k[2], 0, 1))); y += 20
func _tr(p: Vector2, t: String, s: int, col: Color, f: Font = null) -> void: T(p - Vector2((f if f else UI.bold).get_string_size(t, 0, -1, s).x, 0), t, s, col, 0, f)

func _bottom() -> void:
	var g: Dictionary = pl.gun.w(); var y: float = H - sf[3] - 30; var tc: bool = Cfg.touch; var x: float = (W * .5 - 190) if tc else sf[0] + 26.0; var w := 200.0 if not tc else 176.0; var hk := pl.hp / pl.max_hp
	T(Vector2(x, y), "%d" % ceili(pl.hp), 34, UI.INK if hk > .3 else UI.RED.lightened(.2), 0, UI.head); B(Vector2(x + 62, y - 14), Vector2(w - 62, 8), hk, Color(.82, .84, .78) if hk > .3 else UI.RED); B(Vector2(x + 62, y - 3), Vector2(w - 62, 4), pl.armor / pl.max_armor, UI.BLU); if pl.stamina < .99: B(Vector2(x + 62, y + 4), Vector2(w - 62, 2), pl.stamina, UI.AMB)
	if not tc:
		T(Vector2(x + w + 22, y - 3), "H  %d" % pl.medkits, 17, UI.INK if pl.medkits > 0 else UI.DIM); T(Vector2(x + w + 22, y - 25), "G  %d" % pl.grenades, 17, UI.INK if pl.grenades > 0 else UI.DIM)
		var r: float = W - sf[2] - 26; _tr(Vector2(r, y), "/ %d" % g.reserve, 22, UI.DIM, UI.headm); var rw := UI.headm.get_string_size("/ %d" % g.reserve, 0, -1, 22).x; _tr(Vector2(r - rw - 10, y), "%d" % g.mag, 46, UI.RED.lightened(.2) if g.mag <= g.def.mag * .2 else UI.INK, UI.head); _tr(Vector2(r, y - 46), g.def.name, 17, UI.INK); if pl.gun.slots.size() > 1: _tr(Vector2(r, y - 68), "Q  " + pl.gun.slots[1 - pl.gun.cur].def.name, 13, UI.DIM)
	else:
		var q := W * .5 + 20; T(Vector2(q, y), "%d" % g.mag, 34, UI.RED.lightened(.2) if g.mag <= g.def.mag * .2 else UI.INK, 0, UI.head); T(Vector2(q + UI.head.get_string_size("%d" % g.mag, 0, -1, 34).x + 8, y), "/ %d" % g.reserve, 18, UI.DIM); T(Vector2(q + 104, y - 14), g.def.name, 13, UI.INK); T(Vector2(q + 104, y + 2), "змінити", 12, UI.DIM)
	if pl.gun.state == "reload": T(Vector2(W * .5, H * .5 + 64), "ПЕРЕЗАРЯДКА", 14, UI.DIM, 1)
	elif g.mag == 0: T(Vector2(W * .5, H * .5 + 64), "НЕМАЄ НАБОЇВ" if g.reserve == 0 else ("R — ПЕРЕЗАРЯДИТИ" if not tc else "ПЕРЕЗАРЯДИ"), 15, UI.RED.lightened(.25), 1)

func _center(m: Vector2) -> void:
	if tt > 0: var a := clampf(minf(tt, (4.5 - tt) * 2), 0, 1); T(Vector2(m.x, H * .30), ta, 54, Color(UI.INK, a), 1, UI.head); T(Vector2(m.x, H * .30 + 30), tb, 18, Color(UI.AMB, a), 1)
	var y := H * .30 + 62; for q in msgs: T(Vector2(m.x, y), q[0], 19, Color(q[1], clampf(q[2] * 1.5, 0, 1)), 1); y += 26
	y = H * .62; for q in picks: T(Vector2(m.x + 190, y), q[0], 16, Color(UI.AMB, clampf(q[1], 0, 1))); y += 21
	if pl.focus:
		var k: float = pl.hold / maxf(pl.focus.use_time, .01); var p := Vector2(m.x, H * .60); if not Cfg.touch: T(p + Vector2(0, 5), "E", 18, UI.INK, 1)
		c.draw_arc(p, 18, 0, TAU, 32, Color(1, 1, 1, .3), 2, true); if k > 0: c.draw_arc(p, 18, -PI / 2, -PI / 2 + TAU * k, 32, UI.AMB, 4, true)
		T(p + Vector2(0, 42), pl.focus.use_text(), 17, UI.INK, 1)
	if exit_k > 0: T(Vector2(m.x, H * .70), "ЕВАКУАЦІЯ", 20, UI.GRN, 1, UI.head); B(Vector2(m.x - 120, H * .70 + 10), Vector2(240, 6), exit_k, UI.GRN)

# --- сенсор ---
func _pads() -> void:
	if joy_a != Vector2.ZERO: c.draw_circle(joy_a, 66, Color(0, 0, 0, .22)); c.draw_arc(joy_a, 66, 0, TAU, 48, Color(1, 1, 1, .35), 2, true); c.draw_circle(joy_a + joy * 66, 27, Color(UI.AMB if pl.t_sprint else UI.INK, .6))
	else: var p := Vector2(sf[0] + 140, H - sf[3] - 140); c.draw_arc(p, 66, 0, TAU, 48, Color(1, 1, 1, .16), 2, true); c.draw_circle(p, 27, Color(1, 1, 1, .12))
	var held := {}; for f in fing.values(): held[f.role] = true
	for k in btn:
		if k == "swap": continue
		if k == "use" and pl.focus == null: continue
		var p: Vector2 = btn[k][0]; var r: float = btn[k][1]; var on: bool = held.has(k) or (k == "ads" and pl.t_ads) or (k == "crouch" and pl.t_crouch) or (k == "light" and pl.torch.visible); var ink := Color(UI.AMB if on else UI.INK, .95 if on else .72)
		if k == "reload" and pl.gun.w().mag <= pl.gun.w().def.mag * .25: ink = UI.RED.lightened(.3)
		c.draw_circle(p, r, Color(.02, .02, .02, .34 if not on else .5)); c.draw_arc(p, r, 0, TAU, 40, Color(ink, ink.a * .55), 1.8, true); _icon(k, p, r * .5, ink)
		if k in ["grenade", "heal"]: T(p + Vector2(r * .62, r * .92), str(pl.grenades if k == "grenade" else pl.medkits), 14, UI.INK, 1)
func _icon(k: String, p: Vector2, r: float, col: Color) -> void:
	var L := func(a: Array, w := 2.4):
		var q := PackedVector2Array(); for v in a: q.append(p + Vector2(v[0], v[1]) * r)
		c.draw_polyline(q, col, w, true)
	match k:
		"fire", "fire2": for i in 3: var x := (i - 1) * .55 * r; c.draw_rect(Rect2(p + Vector2(x - .16 * r, -.25 * r), Vector2(.32 * r, .85 * r)), col); c.draw_colored_polygon([p + Vector2(x - .16 * r, -.32 * r), p + Vector2(x, -.85 * r), p + Vector2(x + .16 * r, -.32 * r)], col)
		"ads": c.draw_arc(p, r * .75, 0, TAU, 32, col, 2.4, true); L.call([[-1.1, 0], [-.35, 0]]); L.call([[1.1, 0], [.35, 0]]); L.call([[0, -1.1], [0, -.35]]); L.call([[0, 1.1], [0, .35]])
		"reload": c.draw_arc(p, r * .8, -.4, 4.4, 28, col, 2.6, true); L.call([[.35, -.55], [.76, -.3], [1.0, -.78]])
		"jump": L.call([[-.7, .1], [0, -.6], [.7, .1]], 3.0); L.call([[-.7, .7], [0, 0], [.7, .7]], 3.0)
		"crouch": L.call([[-.7, -.6], [0, .1], [.7, -.6]], 3.0); L.call([[-.8, .6], [.8, .6]], 3.0)
		"grenade": c.draw_circle(p + Vector2(0, .25) * r, r * .6, col); c.draw_rect(Rect2(p + Vector2(-.2, -.7) * r, Vector2(.4, .4) * r), col); L.call([[.2, -.7], [.7, -.5], [.75, .1]], 2.0)
		"heal": c.draw_rect(Rect2(p + Vector2(-.24, -.8) * r, Vector2(.48, 1.6) * r), col); c.draw_rect(Rect2(p + Vector2(-.8, -.24) * r, Vector2(1.6, .48) * r), col)
		"melee": L.call([[-.8, .8], [.5, -.5]], 4.0); L.call([[-.7, .3], [-.25, .75]], 3.0); L.call([[.5, -.5], [.85, -.9]], 2.0)
		"light": c.draw_colored_polygon([p + Vector2(-.9, -.22) * r, p + Vector2(0, -.22) * r, p + Vector2(0, .22) * r, p + Vector2(-.9, .22) * r], col); L.call([[.25, -.3], [.9, -.7]]); L.call([[.3, 0], [1, 0]]); L.call([[.25, .3], [.9, .7]])
		"squad": for x in [-.55, .55]: c.draw_circle(p + Vector2(x, -.35) * r, r * .3, col); c.draw_rect(Rect2(p + Vector2(x - .42, .1) * r, Vector2(.84, .6) * r), col)
		"pause": c.draw_rect(Rect2(p + Vector2(-.6, -.7) * r, Vector2(.4, 1.4) * r), col); c.draw_rect(Rect2(p + Vector2(.2, -.7) * r, Vector2(.4, 1.4) * r), col)
		"use": T(p + Vector2(0, 5), "ДІЯ", 17, col, 1)
func _release() -> void: fing.clear(); joy_a = Vector2.ZERO; joy = Vector2.ZERO; if pl: pl.move = Vector2.ZERO; pl.t_fire = false; pl.t_sprint = false; pl.t_ads = false; pl.t_crouch = false; pl.set_meta("t_use", false)
func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pause"): toggle_pause(); get_viewport().set_input_as_handled(); return
	if paused or pl.dead: return
	if not Cfg.touch:
		if e is InputEventMouseButton and e.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED; get_viewport().set_input_as_handled()
		return
	if e is InputEventScreenTouch:
		var p: Vector2 = e.position / S
		if e.pressed: _down(e.index, p)
		elif fing.has(e.index): _up(e.index)
	elif e is InputEventScreenDrag and fing.has(e.index):
		var f: Dictionary = fing[e.index]; f.p = e.position / S
		if f.role == "joy": _joy(f.p)
		elif f.role in ["look", "fire", "ads"]: _look(e.relative / S)
func _look(r: Vector2) -> void:
	var v: Vector2 = r * .20 * Cfg.d.touch_sens; v *= 1.0 + minf(r.length() * .02, .8); if Cfg.d.aim_assist and aim_red: v *= .55
	pl.look(v)
func _down(i: int, p: Vector2) -> void:
	var role := ""
	for k in btn: if (k != "use" or pl.focus) and p.distance_to(btn[k][0]) < btn[k][1] * 1.18: role = k; break
	if role == "": role = "joy" if p.x < W * .42 and joy_a == Vector2.ZERO else "look"
	if role == "joy" and p.y < H * .28: role = "look"
	fing[i] = {role=role, p=p}
	match role:
		"joy": joy_a = Vector2(maxf(p.x, sf[0] + 72), minf(p.y, H - 72)); _joy(p)
		"fire", "fire2": pl.t_fire = true
		"ads": pl.t_ads = not pl.t_ads
		"jump": pl.t_jump = true; pl.t_crouch = false
		"crouch": pl.t_crouch = not pl.t_crouch
		"reload": pl.gun.reload()
		"grenade": pl.grenade()
		"heal": pl.heal()
		"melee": pl.gun.action("melee")
		"light": pl.toggle_light()
		"squad": level.squad_command()
		"swap": pl.swap()
		"use": pl.set_meta("t_use", true)
		"pause": fing.erase(i); toggle_pause()
	if not role in ["look", "joy", "pause"]: Cfg.buzz(12)
func _up(i: int) -> void:
	var r: String = fing[i].role; fing.erase(i)
	match r:
		"joy": joy_a = Vector2.ZERO; joy = Vector2.ZERO; pl.move = Vector2.ZERO; pl.t_sprint = false
		"fire", "fire2": pl.t_fire = fing.values().any(func(f): return f.role in ["fire", "fire2"])
		"use": pl.set_meta("t_use", false)
func _joy(p: Vector2) -> void:
	var o := (p - joy_a) / 66.0; pl.t_sprint = o.y < -1.25 and absf(o.x) < absf(o.y) * .7; joy = o.limit_length(1.0); var m := joy.length(); pl.move = Vector2.ZERO if m < .14 else joy.normalized() * smoothstep(.1, .85, m)
## Допомога прицілу: легке притягування до найближчої цілі біля перехрестя.
func _touch(dt: float) -> void:
	aim_red = false; var o := pl.cam.global_position; var f := -pl.cam.global_basis.z; var best := .055; var bp := Vector3.ZERO
	for z in get_tree().get_nodes_in_group("enemy"):
		if z.cloaked: continue
		var p: Vector3 = z.bpos("Chest"); var d := o.distance_to(p); if d > 45: continue
		var a := f.angle_to(p - o); if a < best + .25 / d: best = a; bp = p
	if bp == Vector3.ZERO or not pl.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, bp, 1)).is_empty(): return
	aim_red = true
	if Cfg.d.aim_assist and (pl.t_fire or pl.gun.ads > .5): var l := pl.cam.global_basis.inverse() * (bp - o).normalized(); pl.yaw -= rad_to_deg(l.x) * dt * 2.6; pl.pitch += rad_to_deg(l.y) * dt * 1.6

# --- пауза ---
func _notification(w: int) -> void: if w in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED] and pl and not paused and not level.over and not level.busy and not "--bot" in OS.get_cmdline_user_args(): toggle_pause()
func toggle_pause() -> void:
	if level.over or pl.dead or level.busy: return
	paused = not paused; get_tree().paused = paused; _release(); c.visible = not paused
	if not paused:
		pause.queue_free(); pause = null; if not Cfg.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; pause = Control.new(); pause.set_anchors_preset(Control.PRESET_FULL_RECT); pause.theme = UI.theme; add_child(pause); _pause_main()
func _shell() -> HBoxContainer:
	UI.clear(pause); var bg := ColorRect.new(); bg.color = Color(.02, .024, .025, .86); bg.set_anchors_preset(Control.PRESET_FULL_RECT); pause.add_child(bg)
	var m := MarginContainer.new(); m.set_anchors_preset(Control.PRESET_FULL_RECT); var q := UI.safe(get_viewport().get_visible_rect().size); var i := 0; for s in ["left", "top", "right", "bottom"]: m.add_theme_constant_override("margin_" + s, int([56, 40, 56, 32][i] + q[i])); i += 1
	pause.add_child(m); var h := UI.hbox(56); m.add_child(h); return h
func _pause_main(sub := "") -> void:
	var h := _shell(); var v := UI.vbox(10); v.custom_minimum_size.x = 330; h.add_child(v); v.add_child(UI.label("ПАУЗА", 46, UI.INK, UI.head)); v.add_child(UI.label(level.info.name, 17, UI.AMB)); v.add_child(UI.gap(14)); v.add_child(UI.button("ПРОДОВЖИТИ", toggle_pause, 330, 54, true)); v.add_child(UI.tog(UI.button("НАЛАШТУВАННЯ", func(): _pause_main("" if sub == "set" else "set"), 330, 50), sub == "set"))
	if Game.mode != "horde": var b := UI.button("ВИКЛИКАТИ ЕВАКУАЦІЮ", func(): toggle_pause(); level.early_exit(), 330, 50); b.disabled = level.exit_open; v.add_child(b)
	v.add_child(UI.button("ЗАВЕРШИТИ ВИЛАЗКУ" if sub != "quit" else "ТОЧНО? ЗБЕРЕЖЕТЬСЯ 30% ЗДОБИЧІ", _quit.bind(sub), 330, 50))
	if sub == "set": h.add_child(UI.panel(SettingsPanel.new())); UI.grow(h.get_child(1))
	else:
		var i := UI.vbox(8); h.add_child(UI.grow(i)); i.add_child(UI.gap(60)); i.add_child(UI.label("ЗАВДАННЯ", 20, UI.DIM, UI.headm)); for k in level.steps.size(): var s: Dictionary = level.steps[k]; i.add_child(UI.label("%s   %d/%d" % [s.text, s.n, s.need], 19, UI.GRN if s.n >= s.need else UI.INK if k == level.step else UI.DIM, null, true))
		for b in level.bonus: i.add_child(UI.label("Додатково: %s   %d/%d" % [b.text, b.n, b.need], 17, UI.GRN if b.n >= b.need else UI.DIM, null, true))
		for q in Quest.lines(level): i.add_child(UI.label(q[0], 17, UI.GRN if q[1] else Color(.55, .82, .95), null, true))
		i.add_child(UI.gap(12)); i.add_child(UI.label("Знищено %d · Зібрано %s" % [level.stat.kills, UI.money(pl.loot.credits, pl.loot.scrap, pl.loot.intel)], 17, UI.AMB, null, true))
func _quit(sub: String) -> void:
	if sub != "quit": _pause_main("quit"); return
	toggle_pause(); level.abandon()
