class_name Folk
## Хто і де живе: табір, мандрівники, вільні стрільці, мародери. Викликається рівнем.
static func at(O: Transform3D, x: float, z: float, y := .1) -> Vector3: return O * Vector3(x, y, z)
static func add(L: Level, b: Dictionary, o: Dictionary, p: Vector3) -> Npc: var n := Npc.new(); n.setup(L, o, b, p); L.add_child(n); return n
static func spot(L: Level, O: Transform3D, x: float, z: float, deg: float, anim := "", t := 20.0) -> Array: return [L.nav_at(at(O, x, z)) if not anim in ["sit"] else at(O, x, z, 0), O.basis.get_euler().y + deg_to_rad(deg), anim, t]
## Табір виживших у локальних координатах O (вхід з боку +z).
static func camp(L: Level, O: Transform3D) -> void:
	var b := {id="camp", fac="camp", mood="calm", name="Табір"}; var yw := O.basis.get_euler().y; var S := func(x, z, a, an := "", t := 20.0): return spot(L, O, x, z, a, an, t)
	add(L, b, {name="Степан", model="trader", role="trader", unarmed=true, weapon="shotgun", keep=true, hold=true, talk="trader", post=at(O, -11.1, -6.1, 0), yaw=yw + deg_to_rad(60 + 180 - 180), hi="Заходь, не стій на порозі. Маю все, що стріляє й лікує."}, at(O, -11.1, -6.1))
	add(L, b, {name="Марта", model="doctor", role="doctor", unarmed=true, weapon="glock17", keep=true, hold=true, talk="doctor", routine=[S.call(8.0, -4.6, 200, "talk2", 14), S.call(10.2, -5.2, 100, "", 12), S.call(6.8, -7.6, 160, "", 10)], hi="Поранений? Сідай. Ні — то не тупцяй по чистому."}, at(O, 8, -4.6))
	add(L, b, {name="Олена", model="survivor_f", role="leader", weapon="mp5", unarmed=true, keep=true, talk="leader", routine=[S.call(1.4, 3.4, 180, "talk", 16), S.call(6.6, 5.6, 40, "", 14), S.call(-3.2, 4, 120, "", 14)], hi="Живий. Це вже добра новина."}, at(O, 1.4, 3.4))
	add(L, b, {name="Гончар", model="ally_assault", role="captain", weapon="m4a1", keep=true, talk="captain", routine=[S.call(-3.6, 15.6, 0, "", 22), S.call(3.4, 14.6, 20, "", 18), S.call(0, 9, 180, "", 10)], hi="Зброю на запобіжник. Тут діти."}, at(O, -3.6, 15.6))
	add(L, b, {name="Вартовий", model="wolf", role="guard", weapon="ak74", keep=true, hold=true, talk="guard", post=at(O, 4.4, 18.4), yaw=yw}, at(O, 4.4, 18.4))
	add(L, b, {name="Юрко", model="survivor_m", role="folk", unarmed=true, weapon="ak74", keep=true, talk="folk", routine=[S.call(-1.55, .75, 110, "sit", 60), S.call(-4.4, 5.6, 200, "", 12), S.call(-7, 9, 30, "kneel", 14)]}, at(O, -1.55, .75))
	add(L, b, {name="Ліда", model="survivor_f", role="folk", unarmed=true, weapon="glock17", keep=true, talk="folk", routine=[S.call(1.65, .5, 260, "sit", 50), S.call(8.6, 8.4, 200, "kneel", 16), S.call(-8.6, -3.6, 200, "talk", 14)]}, at(O, 1.65, .5))
	L.sm.camp = b
## Мандрівні групи на кільцевій дорозі та вільні стрільці.
static func roamers(L: Level) -> void:
	var R: Array = []; for q in L.land.roads: if q.w > 3 and q.p[0].distance_to(q.p[-1]) < 2: for i in range(0, q.p.size() - 1, 4): R.append(q.p[i])
	if R.is_empty(): for q in L.land.roads: if q.w > 3: for i in range(6, q.p.size() - 6, 4): R.append(q.p[i])
	var n := R.size(); var mk := func(b: Dictionary, k: float, cast: Array, rev: bool) -> void:
		var P := R.duplicate(); if rev: P.reverse()
		var i := int(k * n) % n; b.i = (i + 1) % n; b.path = P.map(func(q): return L.land.gp(q.x, q.y, .1)); var a: Vector3 = b.path[i]; for c in cast: add(L, b, c, a + Vector3(randf_range(-1.5, 1.5), .1, randf_range(-1.5, 1.5)))
	mk.call({id="walkers", fac="camp", mood="calm", name="Мандрівники"}, .12, [{name="Богдан", model="survivor_m", role="walker", weapon="shotgun", talk="walker", hi="Свої, свої! Не стріляй."}, {name="Іра", model="survivor_f", role="walker", weapon="mp5", talk="walker"}, {name="Сашко", model="survivor_m", role="walker", weapon="ak74", talk="walker"}], false)
	mk.call({id="wolves", fac="wolves", mood="calm", name="Вовки"}, .52, [{name="Вовк", model="wolf", role="wolf", weapon="m4a1", hp=190.0, talk="wolf", hi="Руки тримай, щоб я бачив."}, {name="Шрам", model="wolf", role="wolf2", weapon="sniper", hp=150.0, talk="wolf2"}, {name="Рись", model="wolf", role="wolf2", weapon="ak74", hp=150.0, talk="wolf2"}], true)
	mk.call({id="patrol", fac="bandit", mood="hostile", name="Патруль мародерів"}, .78, bandits(3), false)
static func bandits(n: int) -> Array:
	var o := []; for i in n: o.append({name=["Цвях", "Кривий", "Мотор", "Шило", "Бугай", "Сірий"][i % 6], model=["bandit_b", "bandit_a"][i % 2], role="bandit", weapon=["ak74", "shotgun", "mp5", "ak74", "glock17"][i % 5], hp=115.0 + (45 if i == 0 else 0)})
	return o
## Лігво мародерів: спершу вимагають данину, з ними можна домовитись.
static func lair(L: Level, P: Dictionary) -> void:
	var b := {id="lair", fac="bandit", mood="warn", t=22.0, at=P.p, name="Мародери"}; var c := bandits(5); c[0].talk = "boss"; c[0].role = "boss"; c[0].name = "Бугай"; c[0].hi = "Стояти! Ще крок — і ти труп. Говорити будеш зі мною."
	for i in 5: c[i].post = L.nav_at(P.spots[i]); c[i].yaw = deg_to_rad(P.yaw) + [0, 0, .6, -.6, 0][i]; add(L, b, c[i], c[i].post + Vector3.UP * .1)
	L.sm.lair = b
	if Quest.st("captive") != "done": var O := Transform3D(Basis(Vector3.UP, deg_to_rad(P.yaw)), P.p); var k := {id="captive", fac="camp", mood="calm", name="Полонений"}; L.sm.captive = add(L, k, {name="Данило", model="survivor_m", role="captive", unarmed=true, weapon="ak74", keep=true, hold=true, talk="captive", anim="kneel", post=at(O, 6.5, -5), yaw=deg_to_rad(P.yaw)}, at(O, 6.5, -5))
## Мародери у перегоні метро: тримають тунель між станціями.
static func tunnel(L: Level) -> void:
	var b := {id="patrol", fac="bandit", mood="hostile", name="Тунельні мародери", i=1, path=[Vector3(-9.8, -.8, 60), Vector3(0, -.8, 73), Vector3(9.8, -.8, 90), Vector3(0, -.8, 73)].map(func(q): return L.nav_at(q))}
	for c in bandits(3): add(L, b, c, b.path[0] + Vector3(randf_range(-1, 1), .1, randf_range(-1, 1)))
	b = {id="walkers", fac="camp", mood="calm", name="Мандрівники"}; add(L, b, {name="Богдан", model="survivor_m", role="walker", weapon="shotgun", talk="walker", routine=[[L.nav_at(Vector3(-2, 0, 166)), PI, "talk2", 30.0], [L.nav_at(Vector3(2, 0, 160)), 0.0, "", 20.0]], hi="Обережно в тунелях. Там люди гірші за тварюк."}, L.nav_at(Vector3(-2, 0, 166)))
