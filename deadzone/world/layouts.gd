class_name Layouts
## П'ять локацій. Кожна функція розставляє оточення, точки появи, лут і цілі.
const CARS := [Color(.42,.10,.09), Color(.16,.22,.28), Color(.55,.55,.52), Color(.10,.12,.11), Color(.35,.33,.22), Color(.50,.42,.30)]
static func build(L: Level, id: String) -> void:
	L.open = Outland.has(id)
	match id:
		"city": city(L)
		"industrial": industrial(L)
		"metro": metro(L)
		"lab": lab(L)
		"epicenter": epicenter(L)
	if L.open: var o := Outland.new(L, id); o.build(); L.start = o.gp(-3.5, 196, .15)
static func car(L: Level, x: float, z: float, ry: float, r: RandomNumberGenerator, burnt := false) -> void:
	var n: String = "sedan_burnt" if burnt else ["sedan", "sedan", "sedan", "van"][r.randi() % 4]; L.put(n, Vector3(x, 0, z), ry, "convex", CARS[r.randi() % CARS.size()] if not burnt else Color(0, 0, 0, 0))
	if burnt and r.randf() < .5: L.fire(Vector3(x, .8, z), .8)
static func litter(L: Level, r: RandomNumberGenerator, n: int, a: Rect2, props: Array) -> void:
	for i in n: var p: Array = props[r.randi() % props.size()]; L.put(p[0], Vector3(r.randf_range(a.position.x, a.end.x), 0, r.randf_range(a.position.y, a.end.y)), r.randf() * 360, p[1], CARS[r.randi() % CARS.size()], r.randf_range(.85, 1.15))
static func border(L: Level, h: float) -> void:
	if L.open: return
	for s in [-1, 1]: L.blocker(Vector3(s * h, 6, 0), Vector3(1, 14, h * 2)); L.blocker(Vector3(0, 6, s * h), Vector3(h * 2, 14, 1))
static func skyline(L: Level, r: RandomNumberGenerator, R: float, props: Array, n := 18) -> void:
	if L.open: return
	for i in n: var a := TAU * i / n + r.randf() * .1; var d := R + r.randf_range(0, 14); L.put(props[r.randi() % props.size()], Vector3(cos(a) * d, -.5, sin(a) * d), rad_to_deg(-a) - 90 + r.randf_range(-12, 12), "none")
static func use_step(L: Level, i: int, prop: String, p: Vector3, ry: float, text: String, time: float, fn := Callable()) -> Usable:
	var cb := func(_pl, me):
		if fn.is_valid(): fn.call(me)
		L.progress(me)
	var u := L.usable(prop, p, ry, text, cb, time, .9); u.gate = (func(_q): return L.step_active(i) and Game.mode != "horde"); return u

static func city(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 7; L.start = Vector3(1.5, .1, 53); L.exit_p = Vector3(44, 0, 0)
	L.atmosphere({top=Color(.10,.13,.17), horizon=Color(.52,.42,.33), ground=Color(.10,.09,.08), cloud=Color(.30,.27,.25), glow=Color(1,.55,.25), cover=.62, amb=Color(.40,.46,.55), ambe=1.35, fog=Color(.40,.35,.30), fogd=.011, open=.36, sun=Color(1,.74,.48), sune=1.9, sunr=Vector3(-19, 132, 0), exp=1.1})
	Sfx.ambience("amb_city"); L.air(Vector3(26, 8, 26), Color(.9,.75,.55,.35), 90, [.02, .06])
	L.box(Vector3(0, -.5, 0), Vector3(124, 1, 124), "asphalt", .22, true, 8)
	for sx in [-1, 1]: for sz in [-1, 1]: L.box(Vector3(sx * 34.5, .06, sz * 34), Vector3(55, .16, 50), "concrete", .35, true, 63)
	# розмітка
	for i in 14: L.box(Vector3(0, .012, -54 + i * 8.4), Vector3(.16, .01, 2.6), "white", .5, false, 8)
	for s in [-1, 1]: for i in 7: L.box(Vector3(-4.8 + i * 1.6, .012, s * 11), Vector3(.7, .01, 3), "white", .5, false, 8)
	var B := [["bld_plaster", -17, 46, 90], ["ruin", -15, 26.5, 90], ["bld_brick", -17, -18, 90], ["bld_office", -18, -38, 90], ["bld_panel", 17, 44, -90], ["bld_shop", 17, 23.6, -90], ["bld_plaster", 17, -20, -90], ["ruin", 15, -39, -90], ["bld_panel", -42, -17, 0], ["bld_shop", 38, 17.5, 180], ["bld_brick", 40, -17.5, 0], ["bld_office", -42, 18.5, 180], ["bld_brick", -48, 44, 90], ["bld_office", 49, 45, -90], ["bld_panel", -48, -46, 45], ["bld_plaster", 48, -46, -45]]
	for b in B: L.put(b[0], Vector3(b[1], .1 if b[0] != "ruin" else .12, b[2]), b[3], "tri" if b[0] == "ruin" else "box")
	L.put("shopbuild", Vector3(-14.2, .14, 13), -90, "tri"); L.put("shelf", Vector3(-16.5, .16, 11), 90); L.put("shelf", Vector3(-16.5, .16, 14.6), 90); L.put("desk", Vector3(-11.6, .16, 15.4), 0); L.lamp(Vector3(-14, 3, 13), Color(.75, .9, 1), 1.6, 8, true)
	for q in [[2.6, 41, 12], [-3.4, 33, 170], [3.2, 24, -20], [-2.2, 15, 95], [4.4, 3, 60], [-5, -5, 140], [2.4, -14, 4], [-3.1, -24, 185], [3.6, -31, 30], [-20, 2.2, 88], [-31, -2.6, 95], [22, 2.8, 268], [30, -3, 80], [-26, 38, 0], [27, -34, 15]]: car(L, q[0], q[1], q[2], r, r.randf() < .3)
	L.put("bus", Vector3(-1.6, 0, 2), 68, "convex", Color(.48, .40, .12)); L.put("truck", Vector3(-36, 0, 2.5), 84, "convex"); car(L, 5.2, 46, 0, r, true); L.fire(Vector3(-15, .8, 27.5), 1.3)
	for q in [[-6, 36, 0], [6, 30, 0], [-3.6, -36, 8], [1, -37, -5], [5.5, -36.2, 3], [36, 5.5, 90], [36, -5.5, 90]]: L.put("barrier", Vector3(q[0], 0, q[1]), q[2])
	for q in [[-3, -41, 0], [2.4, -41, 0], [39.5, -7, 90], [39.5, 7, 90]]: L.put("sandbags", Vector3(q[0], 0, q[1]), q[2])
	for i in 6: var z := 50.0 - i * 19; L.put("streetlight", Vector3(-8.4, .14, z), -90, "none"); L.put("streetlight", Vector3(8.4, .14, z - 9), 90, "none"); if i % 2 == 0: L.lamp(Vector3(-6.4, 7.2, z), Color(1, .72, .42), 5, 15, i == 2, false, Vector3.DOWN)
	for q in [[8, 8, 200], [-8, -8, 20], [-8, 8, 110], [8, -8, -70]]: L.put("trafficlight", Vector3(q[0], .14, q[1]), q[2], "none")
	for q in [[-11, 34, .8], [11, -31, 1], [-10.4, 20, .7], [13, 8.6, .8], [-24, 9, 1], [24, -9, .9]]: L.put("rubble_a", Vector3(q[0], .1, q[1]), r.randf() * 360, "none", Color(0,0,0,0), q[2])
	litter(L, r, 26, Rect2(-9, -50, 18, 100), [["rubble_b", "none"], ["trash", "none"], ["rubble_b", "none"]]); litter(L, r, 14, Rect2(-34, 22, 12, 30), [["dumpster", "box"], ["trash", "none"], ["crate", "box"], ["pallet", "none"], ["barrel", "box"]]); litter(L, r, 12, Rect2(23, -44, 14, 18), [["dumpster", "box"], ["trash", "none"], ["crate", "box"], ["barrel", "box"]])
	for q in [[-9.6, 40], [9.6, 12], [-9.6, -28], [9.8, -48], [-30, 9.5], [29, 9.4], [-28, -9.4], [30, -40], [-31, 30]]: L.put("tree", Vector3(q[0], .1, q[1]), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.8, 1.15))
	for i in 9: L.put("fence", Vector3(-12 + i * 3, 0, -58), 0) if not (L.open and i in [3, 4, 5]) else null
	L.put("radiotower", Vector3(2, 0, -51), 30, "none"); L.blocker(Vector3(2, 2, -51), Vector3(2.4, 4, 2.4)); L.put("generator", Vector3(-3, 0, -52), 90); L.put("tent", Vector3(-8, .02, -49), 20, "none"); L.put("tent", Vector3(9, .02, -47), -30, "none")
	border(L, 60); skyline(L, r, 88, ["bld_panel", "bld_office", "bld_brick"], 20)
	for q in [[-26, 44], [-26, 24], [26, 40], [28, 26], [-50, 0], [50, 0], [-26, -30], [27, -28], [0, -56], [-50, 28], [50, -28], [0, 57], [-12, -8], [12, 8]]: L.spawns.append(Vector3(q[0], .2, q[1]))
	var pts := []; for q in [[-15, .15, 25.5, 30], [-26, .15, 33, 80], [25, .15, -38, 10]]:
		if L.open and q[2] < 0: continue   # цей контейнер лежить на АЗС за містом
		pts.append(use_step(L, 0, "supply", Vector3(q[0], q[1], q[2]), q[3], "ЗАБРАТИ МЕДВАНТАЖ", 1.6))
	L.add_step("Знайди контейнери з медвантажем", pts); L.add_step("Запусти радіовежу та виклич гелікоптер", [use_step(L, 1, "terminal", Vector3(4.6, 0, -47.5), 180, "ПЕРЕДАТИ СИГНАЛ", 4.0, func(_m): L.horde(10, "СИГНАЛ ПОЧУЛИ ВСІ. ТРИМАЙСЯ!"))])
	for q in [["supply", -17, 15.6, 90], ["ammo", -11.6, 15.2, 0], ["supply", 13.5, -41, 40], ["med", 15.4, -37, 0], ["supply", -34, 26, 10], ["supply", 34, -30, 70], ["ammo", -4, -43, 0], ["med", 3, -43, 20], ["supply", 41, 9, 0], ["ammo", -38, 6, 40]]: L.crate(q[0], Vector3(q[1], .95 if q[0] == "ammo" and q[2] > 15 else .14 if absf(q[1]) > 9 else 0.0, q[2]), q[3])
	L.crate("stash", Vector3(-55, .14, 32), 90)

static func industrial(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 21; L.start = Vector3(0, .1, 52); L.exit_p = Vector3(-44, 0, 40); L.dark = true
	L.atmosphere({top=Color(.012,.018,.028), horizon=Color(.05,.065,.085), ground=Color(.01,.01,.012), cloud=Color(.05,.06,.075), glow=Color(.10,.13,.18), cover=.75, amb=Color(.34,.42,.54), ambe=1.25, fog=Color(.095,.115,.145), fogd=.017, open=.40, sun=Color(.50,.62,.85), sune=1.1, sunr=Vector3(-48, -35, 0), exp=1.35, sat=.8})
	Sfx.ambience("amb_industrial"); var rain := FX.particles({n=700, life=.8, v=[16, 20], s=[.7, 1.2], g=-12, dir=Vector3.DOWN, spread=2, once=false, exp=0.0, stretch=true, size=Vector2(.012, .42), box=Vector3(16, 1, 16), mat=FX.pmat("spark", Color(.55,.65,.8,.32))}); rain.name = "Rain"; rain.set_script(load("res://world/follow.gd")); rain.offset = Vector3(0, 10, 0); L.add_child(rain); rain.emitting = true
	L.box(Vector3(0, -.5, 0), Vector3(124, 1, 124), "concrete", .22, true, 8); for x in [-24, 24]: L.box(Vector3(x, .01, 0), Vector3(9, .02, 110), "asphalt", .22, false, 8)
	L.put("warehouse", Vector3(0, 0, 18), 0, "tri"); L.put("warehouse", Vector3(0, 0, -30), 0, "tri")
	for q in [[-42, -10], [-42, -20], [-50, -15], [40, 30], [48, 34]]: L.put("silo", Vector3(q[0], 0, q[1]), r.randf() * 360, "none"); L.blocker(Vector3(q[0], 4, q[1]), Vector3(4.6, 8, 4.6))
	for z in [22, 14, -26, -34]: L.put("conveyor", Vector3(-4, 0, z), 90)
	for q in [[4, 24, 0], [5.6, 24, 40], [6, 12, 0], [-6.5, 9.5, 15], [4.5, -22, 0], [6, -37, 20], [-7, -38, 0], [2.6, 14, 80]]: L.put("crate", Vector3(q[0], 0, q[1]), q[2]); L.put("crate", Vector3(q[0] + .1, 1.0, q[1]), q[2] + 14, "box")
	var C := [Color(.42,.13,.08), Color(.12,.24,.32), Color(.30,.34,.18), Color(.45,.35,.12), Color(.35,.36,.37)]
	for q in [[16, 40, 0], [16, 33.6, 0], [19, 37, 4], [34, 12, 90], [40.4, 12, 90], [34, 6, 90], [36, -6, 0], [39, -6, 0], [36, -13, 2], [44, -20, 90], [34, -26, 90], [40.3, -26.5, 93], [-18, 34, 0], [-34, 14, 90], [-40.4, 14, 90], [-34, 19, 88], [-16, -6, 90], [16, -8, 90], [-34, -36, 0], [-37, -36, 0], [20, -44, 90]]:
		L.put("container", Vector3(q[0], 0, q[1]), q[2], "box", C[r.randi() % 5]); if r.randf() < .45: L.put("container", Vector3(q[0], 2.6, q[1]), q[2] + r.randf_range(-4, 4), "box", C[r.randi() % 5])
	for q in [[-16, 10, 90], [-16, 26, 90], [16, 18, 90], [14, -24, 90], [-14, -36, 90]]: L.put("pipes", Vector3(q[0], 0, q[1]), q[2], "none")
	L.put("truck", Vector3(24, 0, 20), 178, "convex"); L.put("truck", Vector3(-25, 0, -48), 20, "convex"); L.put("watchtower", Vector3(-50, 0, 52), 0, "none"); L.put("watchtower", Vector3(50, 0, -50), 0, "none"); L.put("bunker", Vector3(48, 0, 8), 90)
	for q in [[25, -2, 5], [-23, 4, 170], [28, 44, 90]]: car(L, q[0], q[1], q[2], r, true)
	litter(L, r, 40, Rect2(-54, -54, 108, 108), [["barrel", "none"], ["pallet", "none"], ["rubble_b", "none"], ["trash", "none"], ["barrel", "none"]]); L.fire(Vector3(-20, .5, 20), .6); L.fire(Vector3(30, .5, -34), .6)
	for i in 38:
		if L.open and absf(-56 + i * 3) < 7: continue   # чотири в'їзди на завод
		var fk := "box" if L.open else "none"; L.put("fence", Vector3(-56 + i * 3, 0, -58), 0, fk); L.put("fence", Vector3(-56 + i * 3, 0, 58), 0, fk); L.put("fence", Vector3(-58, 0, -56 + i * 3), 90, fk); L.put("fence", Vector3(58, 0, -56 + i * 3), 90, fk)
	border(L, 57.5); skyline(L, r, 86, ["warehouse", "silo", "bld_office", "silo"], 22)
	for q in [[-10, 44, 0], [28, 30, 180], [-28, -6, 0], [28, -16, 180], [-28, 40, 0], [10, -46, 0], [-28, -30, 0]]: L.put("streetlight", Vector3(q[0], 0, q[1]), q[2], "none"); L.lamp(Vector3(q[0], 7.1, q[1]) + Basis(Vector3.UP, deg_to_rad(q[2])) * Vector3(0, 0, -1.9), Color(1, .74, .42), 20, 24, r.randf() < .3, q[0] == -10, Vector3.DOWN)
	for z in [24, 12, -24, -36]: L.lamp(Vector3(0, 5.6, z), Color(.80, .92, 1), 12, 15, z == 12 or z == -36, z == 12, Vector3.DOWN)
	L.lamp(Vector3(-44, 4, 40), Color(1, .25, .15), 2, 14, true)
	for q in [[-50, 0], [50, 20], [50, -34], [-46, -44], [0, -52], [44, 50], [-50, 28], [-22, 50], [30, 0], [-28, -20], [10, 2], [-10, -8]]: L.spawns.append(Vector3(q[0], .2, q[1]))
	var gp := []; for q in [[5.5, 19, 90], [-30, -26, 0], [44, -12, 180]]:
		if L.open and q[0] == 44: continue   # третій генератор — на підстанції
		gp.append(use_step(L, 0, "generator", Vector3(q[0], 0, q[1]), q[2], "ЗАПУСТИТИ ГЕНЕРАТОР", 3.0, func(me): var a := AudioStreamPlayer3D.new(); a.stream = Sfx.looped("generator"); a.unit_size = 5; a.max_distance = 35; a.bus = "SFX"; me.add_child(a); a.play(); L.noise(me.global_position, 45); L.heat = minf(1, L.heat + .3); L.lamp(me.position + Vector3.UP * 2.4, Color(.4, 1, .5), -1.6, 8)))
	L.add_step("Запусти генератори", gp); var pump := Node3D.new(); pump.position = Vector3(0, 0, -30); L.add_child(pump); L.add_step("Утримуй цех, поки качається паливо", [pump], "hold", 60.0); L.sm["on1"] = func(): L.horde(16, "ПАЛИВО ПІШЛО. УТРИМУЙ ЦЕХ!")
	for q in [["supply", 7, 27, 90], ["ammo", 3, 10, 0], ["med", -7.6, 26, 0], ["supply", -7.4, -22, 90], ["ammo", 7, -28, 0], ["supply", 42, 2, 0], ["med", 38, 22, 0], ["supply", -48, -30, 40], ["supply", 30, 50, 0], ["ammo", -30, 44, 0]]: L.crate(q[0], Vector3(q[1], 0, q[2]), q[3])
	L.crate("stash", Vector3(52, 0, -52.5), 0)

static func metro(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 33; L.start = Vector3(0, .1, 172); L.exit_p = Vector3(0, 0, -66); L.exit_kind = "door"; L.dark = true
	L.atmosphere({amb=Color(.36,.46,.48), ambe=.95, fog=Color(.050,.066,.068), fogd=.022, exp=1.5, sat=.82}); Sfx.ambience("amb_metro", -2); L.air(Vector3(14, 3, 40), Color(.7,.8,.8,.3), 70, [.015, .04])
	# зала: платформа x -7..7, колії x ±7..±12 нижче на .9
	L.box(Vector3(0, -.5, 0), Vector3(14, 1, 92), "labfloor", .35, true, 8); for s in [-1, 1]:
		L.box(Vector3(s * 9.8, -1.4, -8), Vector3(5.6, 1, 124), "rubble", .4, true, 8); L.box(Vector3(s * 6.95, -.45, 0), Vector3(.12, .9, 92), "tiles", .5, false); L.box(Vector3(s * 6.75, .008, 0), Vector3(.35, .012, 92), "gen_yellow", .5, false, 8)
		for x in [-.72, .72]: L.box(Vector3(s * 9.8 + x, -.83, -8), Vector3(.08, .13, 124), "wpn_steel" if false else "rust", 1, false)
		for i in 62: L.box(Vector3(s * 9.8, -.88, -69 + i * 2), Vector3(2.4, .08, .26), "wood", 1, false, 63)
		L.wall(Vector3(s * 12.6, -.9, -70), Vector3(s * 12.6, -.9, 54), 6.2, "tiles", [[30.0, 2.4, 3.1], [92.0, 2.4, 3.1]] if s == 1 else [[56.0, 2.4, 3.1]], .4, .3)
		for z in [-36, -8, 16, 40]: L.box(Vector3(s * 7.85, -.75, z), Vector3(1.7, .3, 3.4), "concrete", .5); L.box(Vector3(s * 7.4, -.6, z), Vector3(.8, .6, 3.3), "concrete", .5)
		for z in range(-40, 46, 8): L.put("column", Vector3(s * 4.6, 0, z), 0)
	L.box(Vector3(0, 5.5, -8), Vector3(26, .4, 124), "panel", .3, false, 4); L.box(Vector3(0, 2.2, 46.2), Vector3(14, 6.4, .5), "tiles", .3); L.box(Vector3(0, 2.2, -70.3), Vector3(26, 6.4, .5), "concrete", .3)
	L.box(Vector3(0, -.5, -58), Vector3(14, 1, 24), "concrete", .35, true, 8); for s in [-1, 1]: L.wall(Vector3(s * 7, 0, -46), Vector3(s * 7, 0, -70), 5.3, "concrete", [[14.0, 3.0, 2.8]], .4)
	L.wall(Vector3(-7, 0, -46), Vector3(7, 0, -46), 5.3, "tiles", [[7.0, 4.0, 3.2]], .4)
	# технічні приміщення збоку
	for q in [[1, -40.0, 14.0], [1, 22.0, 14.0], [-1, -14.0, 14.0]]:
		var s: int = q[0]; var z: float = q[1]; L.box(Vector3(s * 20, -1.4, z), Vector3(14.4, 1, q[2]), "labfloor", .4, true, 8); L.box(Vector3(s * 20, 2.9, z), Vector3(14.4, .3, q[2]), "concrete", .4, false, 4); L.wall(Vector3(s * 27, -.9, z - 7), Vector3(s * 27, -.9, z + 7), 3.8, "concrete"); for e in [-7, 7]: L.wall(Vector3(s * 13 if s > 0 else -27, -.9, z + e), Vector3(27 if s > 0 else -13, -.9, z + e), 3.8, "concrete")
		L.put("shelf", Vector3(s * 25.9, -.9, z - 3.5), 90); L.put("locker", Vector3(s * 25.9, -.9, z + 3), -90 * s); L.put("serverrack", Vector3(s * 16, -.9, z - 6.2), 0); L.put("serverrack", Vector3(s * 17, -.9, z - 6.2), 0); L.lamp(Vector3(s * 20, 2.4, z), Color(1, .55, .30), -3.2, 11, true); L.put("pipes", Vector3(s * 21, -.9, z + 5.8), 0, "none"); L.crate("supply", Vector3(s * 23.5, -.9, z + 5), 180); L.crate("ammo", Vector3(s * 15, -.9, z + 5.6), 0)
	L.put("metrocar", Vector3(9.8, -1.0, 4), 0, "tri"); L.put("metrocar", Vector3(9.8, -1.0, -12.6), 0, "tri"); L.put("metrocar", Vector3(-9.8, -1.0, -24), 0, "tri"); L.put("metrocar", Vector3(-9.6, -1.0, 30), 2, "tri")
	for q in [[1, 4.0], [1, -12.6], [-1, -24.0], [-1, 30.0]]:   # підніжки: з колій у вагон і з вагона на платформу
		L.box(Vector3(q[0] * 11.75, -.79, q[1]), Vector3(.6, .24, 15), "rust", .5); L.box(Vector3(q[0] * 7.55, -.55, q[1]), Vector3(1.1, .7, 15), "concrete", .5)
	for z in range(-36, 44, 16): L.put("bench", Vector3(0, 0, z), 90); L.put("trash", Vector3(1.6, 0, z + 5), z, "none")
	for i in 5: L.put("turnstile", Vector3(-3.6 + i * 1.8, 0, 32), 0)
	for q in [[-3, 8, 20], [3, -20, -14], [-4, -34, 5]]: L.put("rubble_a", Vector3(q[0], 0, q[1]), q[2] * 7, "none")
	for q in [[2, 24], [-2, -8], [3, -30]]: L.put("sandbags", Vector3(q[0], 0, q[1]), r.randf_range(-15, 15))
	for q in [[-10, 6], [10, -44], [-3, -52], [4, -60], [-10, -46], [10, -58], [-4, -64]]: L.put("growth", Vector3(q[0], 0 if absf(q[1]) > 45 and absf(q[0]) < 7 else -.9, q[1]), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.8, 1.3))
	for q in [[2, 14, 0], [-1.6, 37, 90], [5.8, -6, 40]]: L.put("bed", Vector3(q[0], 0, q[1]), q[2])
	for z in range(-36, 45, 16): L.box(Vector3(0, 5.2, z), Vector3(.5, .12, 3), "lamp_dim", 1, false); L.lamp(Vector3(0, 5.0, z), Color(.72, .92, .95), 3.6, 15, z % 32 == 12 or z == -20, z == 28, Vector3.DOWN)
	for q in [[-10, 44], [10, -50], [-10, -56], [10, 30], [-3, 10], [3, -14], [-9, -36], [0, 42]]: L.lamp(Vector3(q[0], 3.4, q[1]), Color(1, .20, .12), -3.4, 13, true)
	L.lamp(Vector3(0, 3, -60), Color(.95, .55, .10), -3.4, 12, true); L.lamp(Vector3(0, 3.4, -69), Color(.3, 1, .5), -2.4, 9)
	for q in [[-10, 50], [10, 50], [-10, -66], [10, -66], [20, -40], [-20, -14], [20, 22], [0, -58], [-10, 4], [10, -20]]: L.spawns.append(Vector3(q[0], -.7, q[1]))
	L.power = false; L.sm["no_power"] = true; var pw := func(me): L.power = L.steps[0].n >= 1 or L.power; Sfx.play("power_on"); L.noise(me.global_position, 40); L.heat = minf(1, L.heat + .35); if L.power: L.sm["no_power"] = false; L.hud.msg("ЖИВЛЕННЯ СТАНЦІЇ ВІДНОВЛЕНО", Color(.5, 1, .6))
	L.add_step("Увімкни щити живлення", [use_step(L, 0, "terminal", Vector3(25.4, -.9, -37), 90, "УВІМКНУТИ ЩИТ", 2.5, pw), use_step(L, 0, "terminal", Vector3(25.4, -.9, 25), 90, "УВІМКНУТИ ЩИТ", 2.5, pw)])
	var np := []; for q in [[-10, -52, .0], [0, -62, 0], [10, -62, 0]]: np.append(use_step(L, 1, "bomb", Vector3(q[0], 0 if q[0] == 0 else -.9, q[1]), 0, "ПІДІРВАТИ ГНІЗДО", 1.8, func(me): var p: Vector3 = me.global_position; L.spawn("stalker", L.nav_near(p + Vector3(5, 0, 6)), true); L.create_tween().tween_callback(func(): L.explode(p, 6, 260, L.player); me.queue_free()).set_delay(4.0)))
	L.add_step("Знищ гнізда сталкерів у тунелях", np); L.sm["on1"] = func(): L.spawn("stalker", L.nav_near(Vector3(0, 0, -55))); L.horde(5, "ВОНИ ВИЛАЗЯТЬ ІЗ ТУНЕЛІВ")
	L.put("bunker", Vector3(0, -.2, -74.5), 0, "none"); L.crate("med", Vector3(-2, 0, 28)); L.crate("supply", Vector3(3, 0, -10), 20); L.crate("med", Vector3(2, 0, -49)); L.crate("stash", Vector3(-10, -.9, 50.5), 0)
	_metro_south(L)

## Другий перегін і станція-притулок: два тунелі, депо, ринок виживших на платформі.
static func _metro_south(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 71; L.bounds = Rect2(-30, -76, 60, 262); L.box(Vector3(0, 5.5, 117), Vector3(26, .4, 126), "panel", .3, false, 4); L.wall(Vector3(-12.8, -.9, 180), Vector3(12.8, -.9, 180), 6.2, "tiles", [], .4)
	for s in [-1, 1]:
		L.box(Vector3(s * 9.8, -1.4, 117), Vector3(5.6, 1, 126), "rubble", .4, true, 8); L.wall(Vector3(s * 12.6, -.9, 54), Vector3(s * 12.6, -.9, 180), 6.2, "concrete", [[24.0, 2.6, 3.1]] if s == 1 else [[14.0, 2.6, 3.1]], .4, .3)
		L.wall(Vector3(s * 7, -.9, 46.4), Vector3(s * 7, -.9, 100), 6.2, "concrete", [[27.0, 3.0, 3.0]], .4, .3); for x in [-.72, .72]: L.box(Vector3(s * 9.8 + x, -.83, 117), Vector3(.08, .13, 126), "rust", 1, false)
		for i in 63: L.box(Vector3(s * 9.8, -.88, 55 + i * 2), Vector3(2.4, .08, .26), "wood", 1, false, 63)
		L.box(Vector3(s * 6.95, -.45, 140), Vector3(.12, .9, 80), "tiles", .5, false); L.box(Vector3(s * 6.75, .008, 140), Vector3(.35, .012, 80), "gen_yellow", .5, false, 8)
		for z in [106, 120, 156, 172]: L.box(Vector3(s * 7.85, -.75, z), Vector3(1.7, .3, 3.4), "concrete", .5); L.box(Vector3(s * 7.4, -.6, z), Vector3(.8, .6, 3.3), "concrete", .5)
		for z in range(108, 178, 8): L.put("column", Vector3(s * 4.6, 0, z), 0)
		for z in range(56, 104, 12): L.lamp(Vector3(s * 11.8, 2.8, z), Color(1, .42, .18), -2.6, 10, z % 24 == 8); L.put("pipes", Vector3(s * 12.2, -.9, z + 6), 90, "none")
		var zr := 78.0 if s == 1 else 68.0; L.box(Vector3(s * 20, -1.4, zr), Vector3(14.4, 1, 14), "labfloor", .4, true, 8); L.box(Vector3(s * 20, 2.9, zr), Vector3(14.4, .3, 14), "concrete", .4, false, 4); L.wall(Vector3(s * 27, -.9, zr - 7), Vector3(s * 27, -.9, zr + 7), 3.8, "concrete")
		for e in [-7, 7]: L.wall(Vector3(13 if s > 0 else -27, -.9, zr + e), Vector3(27 if s > 0 else -13, -.9, zr + e), 3.8, "concrete")
		for q in [["shelf", 25.8, -3, 90], ["locker", 25.9, 2.4, -90 * s], ["crate", 22, 5, 20], ["barrel", 16, -5, 0], ["generator", 19, -5.4, 0], ["supply", 24, 5.4, 10]]: L.put(q[0], Vector3(s * q[1], -.9, zr + q[2]), q[3])
		L.crate(["ammo", "med"][int(s > 0)], Vector3(s * 24, -.9, zr), 90); L.crate("supply", Vector3(s * 17.5, -.9, zr + 5.6), 180); L.lamp(Vector3(s * 20, 2.4, zr), Color(1, .55, .30), -3.2, 11, true)
	L.box(Vector3(0, -.5, 140), Vector3(14, 1, 80), "labfloor", .35, true, 8); L.box(Vector3(0, 2.2, 100), Vector3(14, 6.4, .4), "tiles", .3); L.box(Vector3(0, -1.4, 73), Vector3(14, 1, 53), "rubble", .4, true, 8)
	for q in [["metrocar", 9.8, 63, 2], ["metrocar", -9.8, 88, 0], ["metrocar", -9.8, 128, 0], ["metrocar", 9.8, 146, 0], ["rubble_a", -8.4, 60, 40], ["rubble_a", 8.8, 96, 140], ["growth", 11, 84, 30], ["growth", -11, 74, 200], ["growth", 0, 60, 90], ["barrier", 1.5, 71, 20], ["pallet", -3, 78, 10], ["cablespool", 3, 86, 0]]: if q[0] != "cablespool": L.put(q[0], Vector3(q[1], -.9 if q[0] != "metrocar" else -1.0, q[2]), q[3], "tri" if q[0] == "metrocar" else "none")
	# станція «Притулок»
	var C := Vector3(0, 0, 140); L.safe.append([C, 21.0]); L.sm["camp_at"] = Transform3D(Basis.from_scale(Vector3(.47, 1, 1)), C); L.put("campfire", C, 0, "none"); L.fire(C + Vector3.UP * .2, .7)
	for q in [["log", 1.1, .6, 80], ["log", -1.05, 1, -70], ["stall", -5.2, -6, 90], ["tent", -5, 8, -110], ["tent", 5, -14, 60], ["tent", -4.8, -14, 20], ["bed", 5.4, -7, 0], ["bed", 5.4, -10, 0], ["medcase", 4.4, -5.6, 0], ["table", 4.6, 7, 90], ["stove", -5.6, 3, 0], ["shelf", -6.2, -2.6, 90], ["generator", 5.6, 12, 90], ["crate", -6, 13, 10], ["supply", 5.8, 2, 90], ["barrel", 6, 9.6, 0]]: L.put(q[0], C + Vector3(q[1], 0, q[2]), q[3], "none" if q[0] in ["log", "tent", "medcase"] else "box", Color(0,0,0,0), .8 if q[0] == "log" else 1.0)
	for q in [[-4, 19.5], [4, 19.5], [-4, -19.5], [4, -19.5]]: L.put("sandbags", C + Vector3(q[0], 0, q[1]), 0)
	for q in [[0, 4.4, 15], [-4.4, 3, -6], [4.4, 3, -7], [0, 4.4, -16], [0, 4.4, 32]]: L.lamp(C + Vector3(q[0], q[1], q[2]), Color(1, .74, .45), -3.0, 13)
	L.crate("med", C + Vector3(5.6, 0, -4)); L.crate("ammo", C + Vector3(-5.8, 0, -8.6)); L.crate("supply", Vector3(0, -.9, 92), 0)
	for q in [[-10, 60], [10, 78], [0, 64], [0, 90], [-10, 100], [20, 78], [-20, 68], [10, 58]]: L.spawns.append(Vector3(q[0], -.8, q[1]))
	var f := AudioStreamPlayer3D.new(); f.stream = Sfx.looped("campfire"); f.bus = "SFX"; f.unit_size = 4; f.max_distance = 26; f.position = C; f.autoplay = true; L.add_child(f)

## Фасад бункера в скелі: назовні гори й ліс, усередині — стара лабораторія.
static func lab_gate(L: Level) -> void:
	L.box(Vector3(0, -.5, 50.75), Vector3(48, 1, 9.5), "concrete", .3, true, 8); L.wall(Vector3(-25, 0, 47), Vector3(25, 0, 47), 11.5, "concrete", [[25.0, 3.4, 3.2]], 1.2, .3); L.box(Vector3(0, 3.9, 48.2), Vector3(7, .5, 3), "metal_dark", .5); for s in [-1, 1]: L.box(Vector3(s * 3.1, 1.9, 48.2), Vector3(1.2, 3.8, 3), "panel", .5); L.box(Vector3(s * 12, 5.5, 47.9), Vector3(1.4, 11, 1.4), "concrete", .4); L.lamp(Vector3(s * 2.2, 3.4, 50.2), Color(1, .25, .15), -3, 9, true)
	L.box(Vector3(0, 11.6, 46), Vector3(50, .4, 4), "concrete", .3); L.lamp(Vector3(0, 6.5, 50.5), Color(.85, .93, 1), 8, 20, false, false, Vector3(0, -1, .5))
	for q in [[-7, 54, 10], [7, 55, -12]]: L.put("sandbags", Vector3(q[0], 0, q[1]), q[2])
	for q in [[-15, 53, 80], [13, 51.5, 20]]: L.put("truck" if q[0] < 0 else "tent", Vector3(q[0], 0, q[1]), q[2], "convex" if q[0] < 0 else "none")
	L.sm["indoor"] = func(p: Vector3) -> float: return smoothstep(49.0, 44.0, p.z) if absf(p.x) < 24 and p.y < 8 else 0.0
	L.start = Vector3(-3.5, .1, 196); L.exit_p = Vector3(16, 0, 57); L.exit_kind = "heli"
	L.atmosphere({top=Color(.16,.21,.27), horizon=Color(.52,.57,.60), ground=Color(.12,.13,.13), cloud=Color(.42,.45,.48), glow=Color(.85,.85,.80), cover=.78, amb=Color(.50,.58,.66), ambe=1.15, fog=Color(.48,.54,.58), fogd=.012, open=.32, sun=Color(.93,.93,.90), sune=1.4, sunr=Vector3(-34, 152, 0), exp=1.08, sat=.86})
	L.sm["out"] = [L.env.ambient_light_color, L.env.ambient_light_energy, L.env.fog_light_color, L.env.fog_density, L.env.tonemap_exposure, L.sun.light_energy]; L.sm["in"] = [Color(.42,.52,.60), .70 * (1.0 if not Cfg.mobile_renderer() else 1.6), Color(.05,.07,.08), .012, 1.25, 0.0]
static func lab(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 44; L.start = Vector3(0, .1, 42); L.exit_p = Vector3(0, 0, 42); L.exit_kind = "door"; L.dark = false
	if not L.open: L.atmosphere({amb=Color(.42,.52,.60), ambe=.70, fog=Color(.05,.07,.08), fogd=.014, exp=1.25, sat=.85, vol=.008})
	Sfx.ambience("amb_forest" if L.open else "amb_lab", -3); L.air(Vector3(16, 2, 36), Color(.8,.9,1,.25), 50, [.01, .03])
	if L.open: lab_gate(L)
	var H := 3.6; L.box(Vector3(0, -.5, 0), Vector3(40, 1, 92), "labfloor", .4, true, 8); L.box(Vector3(0, H + .15, 8), Vector3(40, .3, 76), "labwall", .3, false, 4)
	var dz := [36.0 - 28, 36.0 - 12, 36.0 + 4 - 0]; for s in [-1, 1]:
		L.wall(Vector3(s * 3, 0, 46), Vector3(s * 3, 0, -30), H, "labwall", [[10.0, 2.2, 2.5], [29.0, 2.2, 2.5], [48.0, 2.2, 2.5], [67.0, 2.2, 2.5]], .25); L.wall(Vector3(s * 19, 0, 46), Vector3(s * 19, 0, -30), H, "labwall", [], .3)
		for z in [46.0, 27.0, 8.0, -11.0, -30.0]: L.wall(Vector3(minf(s * 3, s * 19), 0, z), Vector3(maxf(s * 3, s * 19), 0, z), H, "labwall", [[5.0 if s < 0 else 11.0, 2.0, 2.5]] if z in [27.0, -11.0] else [], .25)
	L.wall(Vector3(-3, 0, 46), Vector3(3, 0, 46), H, "metal_dark", [[3.0, 2.4, 2.6]] if L.open else [], .3); L.wall(Vector3(-3, 0, -30), Vector3(3, 0, -30), H, "labwall", [[3.0, 3.0, 2.8]], .3)
	# кімнати
	for q in [[-15, 40, 0], [-9, 42, 90], [15, 12, 0], [9, 4 + 8, 0], [-15, -20, 0]]: L.put("desk", Vector3(q[0], 0, q[1]), q[2])
	for q in [[-18, 34], [-18, 31.5], [18, 38], [18, 35.4], [-18, 0], [18, -16], [18, -19]]: L.put("shelf", Vector3(q[0], 0, q[1]), 90)
	for i in 4: L.put("bed", Vector3(8 + i * 2.6, 0, 43.2), 0); L.put("bed", Vector3(-8 - i * 2.6, 0, 11), 180)
	for i in 5: L.put("serverrack", Vector3(7 + i * 1.6, 0, 18), 0); L.put("serverrack", Vector3(7 + i * 1.6, 0, 22.4), 180)
	for q in [[-8, -3], [-12, -3], [-16, -3], [-8, 3], [-12, 3], [8, -23], [12, -23], [16, -26]]: L.put("labtank", Vector3(q[0], 0, q[1]), r.randf() * 360, "convex"); L.lamp(Vector3(q[0], 1.6, q[1]), Color(.15, 1, .55), -.9, 4.5)
	for q in [[-16, 21, 90], [-6, 19, 0], [14, -2, 0], [17, 0, 90], [-17, -26, 90]]: L.put("locker", Vector3(q[0], 0, q[1]), q[2])
	for q in [[1, 30, .7], [-1, 6, .5], [1.4, -14, .7], [-14, 24, .6]]: L.put("rubble_a", Vector3(q[0], 0, q[1]), r.randf() * 360, "none", Color(0,0,0,0), q[2])
	for q in [[2, -24], [-2, -27], [15, 30], [-7, -26], [16, -6]]: L.put("growth", Vector3(q[0], 0, q[1]), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.7, 1.1))
	for z in range(-24, 45, 11): L.box(Vector3(0, H - .03, z), Vector3(1.2, .06, .5), "lamp_dim", 1, false); L.lamp(Vector3(0, H - .25, z), Color(.80, .93, 1), 2.1, 10, z in [-2, 20], false)
	for s in [-1, 1]: for z in [36, 17, -1, -20]: L.box(Vector3(s * 11, H - .03, z), Vector3(1.6, .06, .6), "lamp_dim", 1, false); L.lamp(Vector3(s * 11, H - .3, z), Color(.80, .93, 1) if r.randf() < .7 else Color(1, .2, .12), 2.3, 12, r.randf() < .4)
	# арена SUBJECT X
	L.box(Vector3(0, -.5, -47), Vector3(34, 1, 34), "labfloor", .4, true, 8); L.box(Vector3(0, 7.2, -47), Vector3(34, .3, 34), "labwall", .3, false, 4); L.wall(Vector3(-17, 0, -30.2), Vector3(17, 0, -30.2), 7.2, "labwall", [[17.0, 3.0, 2.8]], .4, .25); L.wall(Vector3(-17, 0, -64), Vector3(17, 0, -64), 7.2, "labwall"); for s in [-1, 1]: L.wall(Vector3(s * 17, 0, -64), Vector3(s * 17, 0, -30), 7.2, "labwall")
	for q in [[-12, -36], [12, -36], [-12, -58], [12, -58], [-14, -47], [14, -47]]: L.put("labtank", Vector3(q[0], 0, q[1]), 0, "convex", Color(0,0,0,0), 1.4); L.lamp(Vector3(q[0], 2.4, q[1]), Color(.15, .75, 1), 2.4, 9, true)
	for q in [[-6, -42], [6, -52], [6, -41], [-6, -53]]: L.box(Vector3(q[0], 1.2, q[1]), Vector3(1.6, 2.4, 1.6), "metal_dark", .5)
	L.lamp(Vector3(0, 6.6, -47), Color(.7, .9, 1), 5, 22, true, true, Vector3.DOWN)
	var gate := Mat.node("container", Color(.35, .36, .38)); var gb := StaticBody3D.new(); gb.collision_layer = 1; var gs := CollisionShape3D.new(); var gx := BoxShape3D.new(); gx.size = Vector3(3.2, 3, .5); gs.shape = gx; gs.position.y = 1.5; gb.add_child(gs); gate.queue_free()
	var dm := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(3.1, 2.85, .22); dm.mesh = bm; dm.material_override = Mat.mat("metal_door"); dm.position.y = 1.42; gb.add_child(dm); for i in 4: var st := MeshInstance3D.new(); var sb := BoxMesh.new(); sb.size = Vector3(2.9, .16, .28); st.mesh = sb; st.material_override = Mat.mat("stripe" if i % 2 == 0 else "metal_dark"); st.position.y = .4 + i * .68; gb.add_child(st)
	gb.position = Vector3(0, 0, -30.1); L.add_child(gb)
	for q in [[0, -20], [-11, 36], [11, 36], [-11, -20], [11, -2], [-11, 17], [11, -22], [0, 8], [0, 44], [-14, -1]]: L.spawns.append(Vector3(q[0], .2, q[1]))
	var sp := []; for q in [[-15, 40, .78], [15.3, 12.1, .78], [-15.4, -20, .78]]: var u := use_step(L, 0, "sample", Vector3(q[0] + .4, q[2], q[1]), 0, "ЗРАЗОК СИРОВАТКИ", 1.2, func(me): me.visible = false; L.gain("intel", 1); L.heat = minf(1, L.heat + .3); L.spawn("runner", L.nav_near(Vector3(0, 0, me.global_position.z - 14)), true)); L.lamp(u.position + Vector3.UP * .4, Color(.3, 1, .6), -1.2, 4); sp.append(u)
	L.add_step("Забери зразки сироватки", sp)
	var term := use_step(L, 1, "terminal", Vector3(2.3, 0, -28.6), 180, "ВИВАНТАЖИТИ ДАНІ", 5.0, func(_m): L.horde(8, "ТРИВОГА! ОБ'ЄКТ ЗАБЛОКОВАНО")); L.add_step("Вивантаж дані з термінала біля гермодверей", [term])
	# секретний бос
	var open := L.usable("terminal", Vector3(-2.3, 0, -28.6), 180, "ВІДКРИТИ КАМЕРУ SUBJECT X (НЕБЕЗПЕЧНО)", func(_p, _u): Sfx.play("door"); Sfx.play("alarm", -10); L.create_tween().tween_property(gb, "position:y", 3.0, 1.6); await L.story("subject_x", Scenes.subject); L.hud.title("SUBJECT X", "ЗРАЗОК ВИРВАВСЯ"); L.spawn("subject_x", Vector3(0, .1, -52), true); L.get_tree().create_timer(2.0).timeout.connect(func(): NavigationServer3D.map_force_update(L.get_world_3d().navigation_map)), 2.5, .9)
	open.gate = (func(_q): return Game.mode != "horde"); L.sm["gate"] = gb
	for q in [["ammo", 8, 38, 0], ["med", 16, 41, 0], ["supply", -17, 23, 90], ["supply", 17.6, 24, 90], ["ammo", 0, -34, 0], ["med", 2, -34, 0], ["supply", 6, -8, 0], ["ammo", -6, -14, 0], ["supply", -5, 25, 0]]: L.crate(q[0], Vector3(q[1], 0, q[2]), q[3])
	L.crate("stash", Vector3(17.2, 0, -28.6), 0)

static func epicenter(L: Level) -> void:
	var r := RandomNumberGenerator.new(); r.seed = 55; L.start = Vector3(0, .1, 54); L.exit_p = Vector3(0, 0, 44); L.dark = true
	L.atmosphere({top=Color(.05,.012,.012), horizon=Color(.42,.12,.05), ground=Color(.05,.015,.01), cloud=Color(.20,.055,.035), glow=Color(1,.30,.08), cover=.7, amb=Color(.58,.42,.38), ambe=1.0, fog=Color(.24,.075,.04), fogd=.015, open=.42, sun=Color(1,.42,.22), sune=1.3, sunr=Vector3(-24, 25, 0), exp=1.2, sat=.95})
	Sfx.ambience("amb_epicenter", -1); L.air(Vector3(26, 9, 26), Color(1, .38, .10), 130, [.02, .06], .25, [.3, 1.4])
	L.box(Vector3(0, -.5, 0), Vector3(124, 1, 124), "dirt", .22, true, 8); L.box(Vector3(0, .01, 30), Vector3(10, .02, 60), "asphalt", .22, false, 8)
	for q in [["ruin", -20, 38, 90], ["ruin", 20, 36, -90], ["ruin", -34, 14, 40], ["ruin", 36, 10, -30], ["ruin", -36, -26, 120], ["ruin", 38, -24, 200], ["ruin", 0, -50, 180]]: L.put(q[0], Vector3(q[1], 0, q[2]), q[3], "tri")
	for q in [["bld_office", -50, 36, 90], ["bld_panel", 50, 34, -90], ["bld_brick", -52, -8, 90], ["bld_office", 52, -4, -90], ["bld_panel", -26, -54, 0], ["bld_brick", 28, -54, 0]]: L.put(q[0], Vector3(q[1], -1, q[2]), q[3], "box", Color(0,0,0,0), 1, Vector3(r.randf_range(-5, 5), 0, r.randf_range(-5, 5)))
	for i in 26: var a := TAU * i / 26; var d := r.randf_range(21, 25); L.put("rubble_a", Vector3(cos(a) * d, -.1, sin(a) * d - 6), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(1., 1.6))
	for i in 34: var a := r.randf() * TAU; var d := r.randf_range(14, 52); L.put("growth", Vector3(cos(a) * d, -.05, sin(a) * d - 4), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.8, 2.0)) if not (absf(cos(a) * d) < 4 and sin(a) * d > 20) else null
	for q in [[4, 40, 20], [-4, 28, 160], [14, 22, 60], [-26, 2, 90], [28, 24, 10], [-14, -34, 45], [24, -38, 100]]: car(L, q[0], q[1], q[2], r, true)
	L.put("truck", Vector3(-7, 0, 48), 15, "convex"); L.put("bus", Vector3(12, 0, -28), 30, "convex", Color(.3, .22, .16)); for q in [[-3, 46, 0], [4, 46, 4], [-14, 12, 60], [15, 8, -50], [12, -18, 30], [-14, -18, -40]]: L.put("sandbags", Vector3(q[0], 0, q[1]), q[2])
	for q in [[-9, 6], [9, 4], [0, -20], [-11, -10], [11, -9]]: L.box(Vector3(q[0], 1.0, q[1]), Vector3(2.2, 2.2, 1.0), "concrete", .5); L.put("rubble_b", Vector3(q[0] + 1, 0, q[1] + .8), 0, "none")
	litter(L, r, 30, Rect2(-50, -50, 100, 100), [["rubble_b", "none"], ["rubble_a", "none"], ["tree", "none"], ["trash", "none"]]); for q in [[-8, 34], [18, 16], [-22, -14], [22, -20], [0, -38]]: L.fire(Vector3(q[0], .2, q[1]), 1.2)
	for q in [[-28, 22], [30, 0], [-6, -44], [26, 34], [-30, -14], [16, -34]]: L.lamp(Vector3(q[0], 2.5, q[1]), Color(1, .35, .10), 2.6, 13, true)
	border(L, 58); skyline(L, r, 84, ["bld_panel", "ruin", "bld_office", "bld_brick"], 18)
	for q in [[-48, 20], [48, 18], [-48, -30], [46, -34], [0, -56], [-20, 54], [22, 54], [-40, 0], [42, 6], [18, -46], [-18, -46]]: L.spawns.append(Vector3(q[0], .2, q[1]))
	var np := []; for q in [[-30, 20], [32, 2], [-4, -40]]:
		L.put("growth", Vector3(q[0], 0, q[1]), 0, "none", Color(0,0,0,0), 2.6); np.append(use_step(L, 0, "bomb", Vector3(q[0] + 2.8, 0, q[1] + 1), 30, "ЗАКЛАСТИ ЗАРЯД", 3.0, func(me): var p: Vector3 = me.global_position; L.hud.msg("ЗАРЯД ВСТАНОВЛЕНО — ВІДХОДЬ! 6 с", Color(1, .5, .2)); L.horde(5); L.create_tween().tween_callback(func(): L.explode(p, 9, 500, L.player); me.queue_free()).set_delay(6.0)))
	L.add_step("Заклади заряди в гнізда", np); var arena := Node3D.new(); arena.position = Vector3(0, 0, -6); L.add_child(arena); L.add_step("Знищ TITAN", [arena], "boss")
	L.sm["on1"] = (func(): await L.story("titan", Scenes.titan); L.hud.title("TITAN", "ЯДРО ЕПІДЕМІЇ"); L.player.shake(1); Sfx.play("titan_alert", 4); L.spawn("titan", Vector3(0, .1, -10), true)); L.sm["boss"] = func(): L.progress(arena)
	for q in [["ammo", -5, 44, 0], ["med", 5, 47, 0], ["supply", -20, 39, 0], ["supply", 21, 35, 90], ["ammo", -13, 14, 0], ["med", 14, 10, 0], ["ammo", 10, -20, 0], ["supply", -34, 15, 0], ["supply", 37, 9, 0], ["med", -12, -20, 0], ["supply", -37, -25, 0], ["ammo", 38, -26, 0]]: L.crate(q[0], Vector3(q[1], 0, q[2]), q[3])
	L.crate("stash", Vector3(0, 0, -50), 0)
