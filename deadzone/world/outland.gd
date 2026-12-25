class_name Outland extends RefCounted
## Великий світ довкола старої локації: рельєф із горами по краю, дороги, ліси, точки інтересу, табір.
const G := 3.0; const N := 220; const H0 := 330.0; const RIM := 212.0
var L: Level
var cfg: Dictionary
var hm := PackedFloat32Array()
var rd := PackedFloat32Array()          ## відстань до найближчої дороги
var nz := FastNoiseLite.new(); var ng := FastNoiseLite.new(); var nf := FastNoiseLite.new()
var r := RandomNumberGenerator.new()
var roads: Array = []                   ## [{p:[Vector2], h:[float], w}]
var pads: Array = []                    ## [{p:Vector2, r, kind, yaw, h}]
var core := 62.0
var O := Transform3D()                  ## локальний фрейм поточної точки інтересу
const SLOT := {A=[Vector2(-118, 128), 36, 200], B=[Vector2(122, 122), 34, 150], C=[Vector2(170, -62), 30, 100], D=[Vector2(74, -170), 30, 20], E=[Vector2(-84, -170), 30, -20], F=[Vector2(-172, -62), 30, -100], G=[Vector2(21, 116), 17, 90], CAMP=[Vector2(44, 178), 25, 75], W=[Vector2(-168, 62), 28, -90], X=[Vector2(168, 58), 28, 90]}
## kinds: слот -> тип точки. biome: temperate | night | ash | alpine
const MAPS := {
	city={seed=11, biome="temperate", kinds={A="village", B="milbase", C="depot", D="crash", E="bandits", F="cemetery", G="gas", CAMP="camp", W="farm"}, mid=["bld_brick", "bld_plaster", "bld_panel", "bld_shop", "bld_office", "bld_brick"]},
	industrial={seed=23, biome="night", kinds={A="depot", B="substation", C="milbase", D="bandits", E="village", F="farm", G="gas", CAMP="camp", X="cemetery"}, mid=["warehouse", "silo", "bld_office", "silo", "warehouse"]},
	epicenter={seed=37, biome="ash", kinds={A="ruins", B="milbase", C="crash", D="ruins", E="cemetery", F="bandits", G="gas", CAMP="camp", X="village"}, mid=["ruin", "bld_brick", "ruin", "bld_panel", "bld_office"]},
	lab={seed=49, biome="alpine", kinds={A="village", B="milbase", G="gas", CAMP="camp", W="bandits", X="substation"}, mid=[]},
}
func _init(l: Level, id: String) -> void:
	L = l; cfg = MAPS[id]; r.seed = cfg.seed; nz.seed = cfg.seed; nz.frequency = .011; nz.fractal_octaves = 4; ng.seed = cfg.seed + 5; ng.frequency = .0045; ng.fractal_octaves = 5; ng.fractal_type = FastNoiseLite.FRACTAL_RIDGED; nf.seed = cfg.seed + 9; nf.frequency = .018; nf.fractal_octaves = 3
	for k in cfg.kinds: var s: Array = SLOT[k]; pads.append({p=s[0], r=float(s[1]), kind=cfg.kinds[k], yaw=float(s[2]), h=0.0})
	var S := [Vector2(0, 58), Vector2(0, 110), Vector2(-10, 150), Vector2(-4, 190), Vector2(4, 231)]
	if id == "lab": _road(S); _road([Vector2(-10, 150), Vector2(-80, 144), Vector2(-138, 100), Vector2(-160, 40)]); _road([Vector2(-10, 150), Vector2(80, 142), Vector2(140, 96), Vector2(160, 40)])
	else:
		_road(S); _road([Vector2(0, -58), Vector2(8, -110), Vector2(0, -160), Vector2(-10, -200), Vector2(-14, -231)]); _road([Vector2(58, 0), Vector2(110, 6), Vector2(160, -8), Vector2(200, 2), Vector2(231, 8)]); _road([Vector2(-58, 0), Vector2(-110, -6), Vector2(-160, 4), Vector2(-200, -4), Vector2(-231, -8)])
		_road([Vector2(-10, 150), Vector2(40, 146), Vector2(90, 140), Vector2(134, 88), Vector2(150, 40), Vector2(160, -8), Vector2(142, -88), Vector2(80, -138), Vector2(0, -160), Vector2(-90, -136), Vector2(-144, -76), Vector2(-160, 4), Vector2(-142, 88), Vector2(-80, 140), Vector2(-10, 150)])
	# під'їзди до точок
	for p in pads: if p.kind != "gas": var b := _near_road(p.p); if b[0] < 90: _road([b[1], p.p.lerp(b[1], .25)], 2.4)
	_grid()
static func has(id: String) -> bool: return MAPS.has(id) and Game.mode != "horde"

# --- рельєф ---
func _road(pts: Array, w := 3.6) -> void:   # згладжена крива
	var o: Array = []; for i in pts.size() - 1:
		var a: Vector2 = pts[maxi(i - 1, 0)]; var b: Vector2 = pts[i]; var c: Vector2 = pts[i + 1]; var d: Vector2 = pts[mini(i + 2, pts.size() - 1)]; var n := maxi(1, int(b.distance_to(c) / 6)); for k in n: o.append(b.cubic_interpolate(c, a, d, float(k) / n))
	o.append(pts[-1]); roads.append({p=o, h=[], w=w})
func _near_road(p: Vector2) -> Array:
	var bd := 1e9; var bp := Vector2.ZERO; for q in roads: for v in q.p: var d: float = p.distance_to(v); if d < bd: bd = d; bp = v
	return [bd, bp]
func _wild(x: float, z: float) -> float:
	var m := maxf(absf(x), absf(z)); var b := (nz.get_noise_2d(x, z) * 9.0 + 1.0) * smoothstep(core + 6, 165, m); var q := Vector2(x, z).length() + nz.get_noise_2d(x * 1.7 + 300, z * 1.7) * 22; var k := smoothstep(RIM, RIM + 52, q); var lab: bool = cfg.biome == "alpine"
	if lab: k = maxf(k, smoothstep(50, -4, z - nz.get_noise_2d(x * 2, z) * 8 - maxf(0, absf(x) - 40) * .10)); 
	var y := b + k * (58 + ng.get_noise_2d(x, z) * 30) + smoothstep(RIM + 40, H0, q) * 26
	if lab and z < 47.5 and absf(x) < 30: y = maxf(y, 10.5)
	return y
func _grid() -> void:
	for p in pads: p.h = _wild(p.p.x, p.p.y) * .7
	for q in roads:
		var a: Array = []; for v in q.p: a.append(_padded(v.x, v.y) if Vector2(v).length() < 205 else 1e9)
		for i in a.size(): if a[i] > 1e8: a[i] = a[i - 1]
		for it in 6: for i in range(1, a.size() - 1): a[i] = (a[i - 1] + a[i] * 2 + a[i + 1]) * .25
		q.h = a
	# спільна висота на перехрестях
	for q in roads: for e in [0, q.p.size() - 1]:
		for o in roads: if o != q: for i in o.p.size(): if q.p[e].distance_to(o.p[i]) < 1.0: for k in 8: var j: int = e + (k if e == 0 else -k); if j >= 0 and j < q.h.size(): q.h[j] = lerpf(o.h[i], q.h[j], k / 8.0)
	hm.resize((N + 1) * (N + 1)); rd.resize(hm.size()); rd.fill(99); var rh := PackedFloat32Array(); rh.resize(hm.size())
	for q in roads: for i in q.p.size() - 1:   # растеризація доріг у сітку
		var a: Vector2 = q.p[i]; var b: Vector2 = q.p[i + 1]; var ab := b - a; var l2 := maxf(ab.length_squared(), .01); var lo := (a.min(b) - Vector2.ONE * 18 + Vector2.ONE * H0) / G; var hi := (a.max(b) + Vector2.ONE * 18 + Vector2.ONE * H0) / G
		for x in range(maxi(0, int(lo.x)), mini(N, int(hi.x)) + 1): for y in range(maxi(0, int(lo.y)), mini(N, int(hi.y)) + 1):
			var p := Vector2(x * G - H0, y * G - H0); var t := clampf((p - a).dot(ab) / l2, 0, 1); var d: float = p.distance_to(a + ab * t) - (q.w - 3.6); var k := y * (N + 1) + x; if d < rd[k]: rd[k] = d; rh[k] = lerpf(q.h[i], q.h[i + 1], t)
	for y in N + 1: for x in N + 1:
		var wx := x * G - H0; var wz := y * G - H0; var k := y * (N + 1) + x; var h := _padded(wx, wz); if rd[k] < 18: h = lerpf(rh[k], h, smoothstep(5.0, 17.0, rd[k]))
		var m := maxf(absf(wx), absf(wz)); if cfg.biome != "alpine": h = -.06 if m < 62 else lerpf(0.0, h, smoothstep(63, 84, m))
		elif wz > 47 and wz < 62 and absf(wx) < 40: h = -.06
		elif wz >= 62 and wz < 84 and absf(wx) < 30: h = lerpf(0.0, h, smoothstep(63, 84, wz))
		hm[k] = h
func _padded(x: float, z: float) -> float:
	var h := _wild(x, z); for p in pads: var d: float = Vector2(x, z).distance_to(p.p); if d < p.r + 20: h = lerpf(p.h, h, smoothstep(p.r, p.r + 20, d))
	return h
func h(x: float, z: float) -> float:
	var u := (x + H0) / G; var v := (z + H0) / G; var i := clampi(int(u), 0, N - 1); var j := clampi(int(v), 0, N - 1); u -= i; v -= j; var a := hm[j * (N + 1) + i]; var b := hm[j * (N + 1) + i + 1]; var c := hm[(j + 1) * (N + 1) + i]; var d := hm[(j + 1) * (N + 1) + i + 1]
	return a + (b - a) * u + (c - a) * v if u + v <= 1 else d + (c - d) * (1 - u) + (b - d) * (1 - v)
func road_d(x: float, z: float) -> float: return rd[clampi(roundi((z + H0) / G), 0, N) * (N + 1) + clampi(roundi((x + H0) / G), 0, N)]
func slope(x: float, z: float) -> float: return Vector2(h(x + 2, z) - h(x - 2, z), h(x, z + 2) - h(x, z - 2)).length() * .25
func pad_d(x: float, z: float) -> float:
	var b := 1e9; for p in pads: b = minf(b, Vector2(x, z).distance_to(p.p) - p.r)
	return b
func gp(x: float, z: float, up := 0.0) -> Vector3: return Vector3(x, h(x, z) + up, z)

func _mat() -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/terrain.gdshader"); var ash: bool = cfg.biome == "ash"; var t := {g="ash" if ash else "grass", f="dirt" if ash else "forest", r="rock"}
	for k in t: m.set_shader_parameter(k + "_a", Mat.tex(t[k] + "_a.jpg")); m.set_shader_parameter(k + "_n", Mat.tex(t[k] + "_n.png"))
	m.set_shader_parameter("d_a", Mat.tex("gravel_a.jpg")); m.set_shader_parameter("tint", {temperate=Color(1.28, 1.34, 1.02), night=Color(.95, 1.04, 1.02), ash=Color(.95, .78, .70), alpine=Color(1.0, 1.12, 1.0)}[cfg.biome]); return m
func terrain() -> void:
	var mt := _mat(); var CH := 22
	for cx in N / CH: for cy in N / CH:
		var V := PackedVector3Array(); var Nn := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var F := PackedVector3Array()
		for y in CH + 1: for x in CH + 1:
			var gx := cx * CH + x; var gy := cy * CH + y; var k := gy * (N + 1) + gx; var p := Vector3(gx * G - H0, hm[k], gy * G - H0); V.append(p); var e := hm[k + 1] if gx < N else hm[k]; var w := hm[k - 1] if gx > 0 else hm[k]; var s := hm[k + N + 1] if gy < N else hm[k]; var n := hm[k - N - 1] if gy > 0 else hm[k]; var nn := Vector3(w - e, G * 2, n - s).normalized(); Nn.append(nn)
			C.append(Color(clampf(nf.get_noise_2d(p.x, p.z) * 1.6 + .5, 0, 1), smoothstep(.12, .34, 1 - nn.y), smoothstep(7.5, 3.0, rd[k]) if rd[k] < 9 else smoothstep(4, -6, pad_d(p.x, p.z)) * .8, 1))
		for y in CH: for x in CH:
			var p := V[y * (CH + 1) + x]; if p.x >= -60.1 and p.x < 59 and p.z >= -60.1 and p.z < 59 and cfg.biome != "alpine": continue
			if cfg.biome == "alpine" and p.z < 47 and p.z > -80 and absf(p.x) < 24 and p.z >= 44: continue
			var a := y * (CH + 1) + x; for q in [a, a + 1, a + CH + 1, a + 1, a + CH + 2, a + CH + 1]: I.append(q); F.append(V[q])
		if I.is_empty(): continue
		var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = V; ar[Mesh.ARRAY_NORMAL] = Nn; ar[Mesh.ARRAY_COLOR] = C; ar[Mesh.ARRAY_INDEX] = I; var tg := PackedFloat32Array(); for q in V.size(): tg.append_array([1, 0, 0, 1])
		ar[Mesh.ARRAY_TANGENT] = tg; var uvs := PackedVector2Array(); for q in V: uvs.append(Vector2(q.x, q.z))
		ar[Mesh.ARRAY_TEX_UV] = uvs; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); am.surface_set_material(0, mt); var mi := MeshInstance3D.new(); mi.mesh = am; L.add_child(mi)
		var cs := ConcavePolygonShape3D.new(); cs.set_faces(F); var sb := StaticBody3D.new(); sb.collision_layer = 1; sb.collision_mask = 0; var co := CollisionShape3D.new(); co.shape = cs; sb.add_child(co); if Vector2(V[0].x + 33, V[0].z + 33).length() < 300: L.geo.add_child(sb)
	_ribbons(); _far(mt)
func _ribbons() -> void:
	var M := {}
	for q in roads:
		var key := "asphalt" if q.w > 3 else "gravel"; if not M.has(key): var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_material(Mat.mat(key)); M[key] = s
		if key == "asphalt" and not M.has("white"): var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_material(Mat.mat("white")); M["white"] = s
		var P: Array = q.p; var at := 0.0; var strip := func(st: SurfaceTool, a: Vector2, b: Vector2, na: Vector2, nb: Vector2, w0: float, w1: float, up: float, u0: float, u1: float) -> void:
			var cs := [a + na * w0, a + na * w1, b + nb * w1, b + nb * w0]; var uv := [Vector2(w0, u0), Vector2(w1, u0), Vector2(w1, u1), Vector2(w0, u1)]
			for i in [0, 1, 2, 0, 2, 3]: st.set_normal(Vector3.UP); st.set_tangent(Plane(1, 0, 0, 1)); st.set_uv(uv[i] * .24); st.add_vertex(gp(cs[i].x, cs[i].y, up))
		for i in P.size() - 1:
			var d0: Vector2 = (P[mini(i + 1, P.size() - 1)] - P[maxi(i - 1, 0)]).normalized().orthogonal(); var d1: Vector2 = (P[mini(i + 2, P.size() - 1)] - P[i]).normalized().orthogonal(); var n := maxi(1, int(P[i].distance_to(P[i + 1]) / 2.0)); var l: float = P[i].distance_to(P[i + 1])
			for k in n:
				var a: Vector2 = P[i].lerp(P[i + 1], float(k) / n); var b: Vector2 = P[i].lerp(P[i + 1], float(k + 1) / n); var na := d0.lerp(d1, float(k) / n); var nb := d0.lerp(d1, float(k + 1) / n); var u := at + l * k / n
				for w in 2: strip.call(M[key], a, b, na, nb, -q.w + w * q.w, w * q.w, .045 if key == "asphalt" else .035, u, u + l / n)
				if key == "asphalt" and i % 2 == 0: strip.call(M["white"], a, b, na, nb, -.08, .08, .058, u, u + l / n)
			at += l
	for k in M: var mi := MeshInstance3D.new(); mi.mesh = M[k].commit(); mi.cast_shadow = 0; L.add_child(mi)
## Далекі гори на обрії — лише силует, без колізій.
func _far(mt: Material) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_material(mt); var R := [322.0, 400.0, 500.0, 640.0, 820.0]; var A := 120
	for j in R.size(): for i in A + 1: var a := TAU * (i % A) / A; var x: float = cos(a) * R[j]; var z: float = sin(a) * R[j]; st.set_color(Color(.7, .25 + .15 * j, 0, 1)); st.set_uv(Vector2(x, z)); st.add_vertex(Vector3(x, 34 + j * 26 + ng.get_noise_2d(x * .75, z * .75) * (24 + 34 * j) if j > 0 else 30.0, z))
	for j in R.size() - 1: for i in A: var a := j * (A + 1) + i; for q in [a, a + A + 1, a + 1, a + 1, a + A + 1, a + A + 2]: st.add_index(q)
	st.generate_normals(); st.generate_tangents(); var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = 0; L.add_child(mi)

# --- наповнення ---
func build() -> void:
	L.bounds = Rect2(-220, -220, 440, 440); terrain(); L.land = self
	for i in 40: var a := TAU * i / 40; L.blocker(Vector3(cos(a) * 276, 40, sin(a) * 276), Vector3(46, 120, 46))
	for p in pads: O = Transform3D(Basis(Vector3.UP, deg_to_rad(p.yaw)), Vector3(p.p.x, p.h, p.p.y)); L.poi[p.kind] = {p=O.origin, r=p.r, yaw=p.yaw, seen=false}; call("p_" + p.kind)
	_extra(); _mid(); _roadside(); _forest(); _spawns()
## Локальна розстановка в межах точки: x вправо, z до в'їзду з дороги... y = майданчик.
func P(x: float, z: float, y := 0.0) -> Vector3: return O * Vector3(x, y, z)
func U(n: String, x: float, z: float, ry := 0.0, kind := "box", tint := Color(0, 0, 0, 0), s := 1.0, y := 0.0, tilt := Vector3.ZERO) -> void: L.put(n, P(x, z, y), ry + rad_to_deg(O.basis.get_euler().y), kind, tint, s, tilt)
func crate(k: String, x: float, z: float, ry := 0.0, y := 0.0) -> void: L.crate(k, P(x, z, y), ry + rad_to_deg(O.basis.get_euler().y))
func lamp(x: float, y: float, z: float, col := Color(1, .78, .5), e := 3.0, rg := 14.0, fl := false) -> void: L.lamp(P(x, z, y), col, -e, rg, fl)
func litter(n: int, rad: float, props: Array) -> void: for i in n: var a := r.randf() * TAU; var d := sqrt(r.randf()) * rad; U(props[r.randi() % props.size()], cos(a) * d, sin(a) * d, r.randf() * 360, "none", Layouts.CARS[r.randi() % 6], r.randf_range(.8, 1.15))
func car(x: float, z: float, ry: float, burnt := false) -> void: U("sedan_burnt" if burnt else ["sedan", "van", "sedan"][r.randi() % 3], x, z, ry, "convex", Color(0, 0, 0, 0) if burnt else Layouts.CARS[r.randi() % 6])
func p_village() -> void:
	for q in [["house", -17, -14, 20], ["house", 16, -17, -25], ["cabin", -21, 10, 80], ["house", 20, 9, -95], ["cabin", 2, -25, 5], ["cabin", -6, 22, 170]]: U(q[0], q[1], q[2], q[3], "tri")
	U("well", 1, -3, 30); U("log", -8, 6, 70); U("stump", 9, 2, 0, "none"); U("table", 6, 16, 20); U("watertower", -29, -4, 0, "none"); L.blocker(P(-29, -4, 4), Vector3(2.4, 8, 2.4)); car(8, -6, 140, true); car(-12, 27, 95)
	for i in 7: U("fence", -26 + i * 3, -30, 0, "box") if i != 3 else null
	litter(14, 28, ["trash", "crate", "barrel", "pallet"]); crate("supply", -18, -13, 20, .15); crate("med", 17, -18, -25, .15); crate("ammo", 21, 9, 0, .15); crate("supply", 2, -26, 5, .15); lamp(1, 2.6, -3, Color(1, .55, .25), 1.8, 10, true)
func p_farm() -> void:
	U("warehouse", 2, -10, 90, "tri", Color(0,0,0,0), .8); U("house", -18, 8, 60, "tri"); U("silo", 20, -14, 0, "none"); L.blocker(P(20, -14, 4), Vector3(4.6, 8, 4.6)); U("silo", 20, -7, 40, "none"); L.blocker(P(20, -7, 4), Vector3(4.6, 8, 4.6)); U("truck", 8, 11, 60, "convex"); U("well", -8, 14, 0); U("generator", -9, -2, 90)
	for i in 8: U("fence", -13 + i * 3, 24, 0) if i != 4 else null
	litter(12, 22, ["pallet", "barrel", "crate", "trash"]); crate("supply", 2, -12, 0); crate("supply", -18, 8, 60, .15); crate("ammo", 6, -5, 0); lamp(2, 5, -10, Color(1, .7, .4), 3, 16)
func p_depot() -> void:
	U("warehouse", -4, -8, 0, "tri"); U("container", 15, -14, 0, "box", Color(.42,.13,.08)); U("container", 15, -5, 90, "box", Color(.12,.24,.32)); U("container", 18, 4, 20, "box", Color(.45,.35,.12)); U("container", 15, -14, 6, "box", Color(.30,.34,.18), 1, 2.6); U("truck", 5, 15, 100, "convex"); U("truck", -14, 14, 20, "convex"); U("conveyor", -4, -8, 0); U("pipes", 22, 14, 60, "none")
	for i in 8: U("fencewall", -24, -20 + i * 3, 90) if i != 5 else null
	litter(16, 25, ["pallet", "barrel", "crate", "pallet", "rubble_b"]); crate("supply", -7, -14); crate("supply", 1, -3, 90); crate("ammo", -4, -16); crate("med", 12, -9); lamp(-4, 5.4, -8, Color(.8, .92, 1), 5, 16, true); lamp(8, 5, 12, Color(1, .74, .42), 4, 16)
func p_milbase() -> void:
	for i in 20:
		var x := -28.5 + (i % 10) * 3 * 2.1; if i < 10: U("fencewall", x if absf(x) < 30 else 28, -27, 0)
	for i in 18: U("fencewall", -28.5 + i * 3.0, 27, 0) if absf(-28.5 + i * 3.0) > 5 else null; U("fencewall", -30, -25.5 + i * 3.0, 90); U("fencewall", 25.5, -25.5 + i * 3.0, 90)
	U("tank", 9, 6, 200, "convex"); U("tank", -21, -14, 80, "convex"); for q in [[-12, -18, 0], [-4, -18, 0], [4, -18, 0]]: U("tent", q[0], q[1], q[2], "none")
	U("bunker", 16, -17, 0); U("watchtower", -26, 22, 0, "none"); U("watchtower", 21, 22, 0, "none"); U("truck", -14, 6, 10, "convex"); U("container", 18, -5, 90, "box", Color(.24,.27,.17)); U("generator", -6, -9, 0); U("radiotower", -25, -23, 0, "none"); L.blocker(P(-25, -23, 2), Vector3(2.4, 4, 2.4))
	for q in [[-6, 24, 15], [6, 24, -15], [-9, 14, 60], [0, -4, 0], [13, 14, 90]]: U("sandbags", q[0], q[1], q[2])
	U("barrier", -2, 30, 10); U("barrier", 3, 32, -8); litter(10, 22, ["crate", "barrel", "pallet"]); crate("ammo", -12, -18); crate("ammo", 4, -18); crate("supply", -4, -18, 90); crate("supply", 18, -9, 0); crate("med", 1, -6); lamp(-24, 7, 20, Color(.9, .95, 1), 5, 22); lamp(19, 7, 20, Color(.9, .95, 1), 5, 22, true); lamp(16, 3, -13, Color(1, .2, .12), 2, 10, true)
func p_substation() -> void:
	U("pylon", 0, -16, 0, "none"); L.blocker(P(0, -16, 2), Vector3(4.4, 4, 4.4)); U("pylon", -20, 6, 60, "none"); L.blocker(P(-20, 6, 2), Vector3(4.4, 4, 4.4)); for q in [[8, -6, 0], [8, 0, 0], [8, 6, 0], [-6, 2, 90]]: U("generator", q[0], q[1], q[2])
	U("container", -8, -10, 0, "box", Color(.5, .5, .46)); U("cabin", 16, 14, -120, "tri"); for i in 14: U("fence", -20 + i * 3, -24, 0); U("fence", 21, -22.5 + i * 3, 90) if i != 10 else null
	U("pipes", 12, -14, 0, "none"); litter(10, 20, ["barrel", "crate", "trash"]); crate("supply", -8, -7); crate("ammo", 16, 14, 0, .15); crate("supply", 13, -2, 90); lamp(4, 6, 0, Color(.6, .8, 1), 5, 20, true); lamp(8, 2.4, 3, Color(1, .3, .1), 2, 8, true)
func p_crash() -> void:
	U("heli", 0, -4, 35, "convex", Color(0,0,0,0), 1, -.5, Vector3(9, 0, 24)); L.fire(P(-2, -5, .8), 1.4); L.fire(P(5, 1, .2), .8); for i in 9: U("rubble_b", r.randf_range(-12, 12), r.randf_range(-14, 10), r.randf() * 360, "none"); U("log", r.randf_range(-16, 16), r.randf_range(-16, 14), r.randf() * 360, "none")
	for q in [[9, 8, 40], [-9, 7, -30]]: U("sandbags", q[0], q[1], q[2])
	U("tent", -13, -12, 40, "none"); crate("supply", 4, -8, 30); crate("ammo", -5, 1); crate("med", 8, 4); crate("supply", -12, -12, 40); car(16, 10, 70, true)
func p_ruins() -> void:
	for q in [[-14, -12, 20], [13, -14, 160], [-16, 11, 90], [15, 10, -70], [0, 2, 45]]: U("ruin", q[0], q[1], q[2], "tri")
	for i in 7: U("rubble_a", r.randf_range(-24, 24), r.randf_range(-24, 24), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.8, 1.4))
	car(4, 18, 30, true); car(-5, -20, 100, true); L.fire(P(4, 18, .8), 1.0); L.fire(P(-14, -10, .2), 1.2); crate("supply", 1, 3, 40); crate("ammo", 13, -13); crate("med", -16, 12); crate("supply", 15, 11)
func p_cemetery() -> void:
	for i in 6: for j in 4: U("grave", -13 + i * 4.4 + r.randf_range(-.4, .4), -14 + j * 5.2, 180 + r.randf_range(-8, 8), "none") if r.randf() < .88 else null
	U("cabin", 17, 6, -90, "tri"); for i in 12: U("fence", -18 + i * 3, -22, 0); U("fence", -20, -20.5 + i * 3, 90) if i != 9 else null
	for q in [[-17, 12], [14, -12], [2, 14]]: U("tree", q[0], q[1], r.randf() * 360, "none")
	U("growth", 0, 6, 0, "none", Color(0,0,0,0), 1.4); crate("supply", 17, 6, 0, .15); crate("med", -4, 8); crate("supply", -16, -19, 30); L.lamp(P(17, 6, 2.2), Color(1, .5, .2), -2.0, 8, true)
func p_gas() -> void:
	U("gasstation", 0, 0, 0, "none"); for x in [-4.6, 4.6]: L.blocker(P(x, 0, 2.5), Vector3(.6, 5, .6))
	for x in [-3, 3]: L.blocker(P(x, 0, .8), Vector3(1.4, 1.9, 3.4))
	U("shopbuild", -1, -11, 0, "tri"); U("shelf", -3.5, -13, 0, "box"); U("desk", 1.8, -12.6, 180); U("billboard", 11, 7, 200, "none"); car(2, 5.2, 80); car(-9, 4, 200, true); U("dumpster", 7, -10, 0); U("barrel", 6, -8, 0); U("sandbags", -7, -5.5, 25); U("sandbags", 6, 9, -10); crate("ammo", 2, -13.6, 0, .06); crate("supply", -3.8, -9.5, 90, .06); lamp(0, 4.4, 0, Color(.95, .95, 1), 4.5, 16, true); lamp(-1, 3, -11, Color(1, .75, .5), 2.5, 9)
func p_bandits() -> void:
	U("cabin", -9, -13, 15, "tri"); U("cabin", 10, -12, -30, "tri"); U("bus", -14, 6, 78, "convex", Color(.30, .25, .18)); U("container", 15, 3, 80, "box", Color(.42, .13, .08)); U("campfire", 0, 0, 0, "none"); L.fire(P(0, 0, .2), .7); U("log", 2.4, 1.2, 60); U("log", -2.2, 1.6, -50); U("stove", -5, -6, 0)
	for q in [[-7, 15, 10], [7, 15, -10], [15, -3, 90]]: U("sandbags", q[0], q[1], q[2])
	for q in [[-3, 18], [3, 19]]: U("barrier", q[0], q[1], r.randf_range(-20, 20))
	U("watchtower", -19, 14, 0, "none"); litter(10, 18, ["trash", "crate", "barrel", "pallet"]); L.sm["stash_at"] = P(10, -12, .15); crate("ammo", -9, -13, 15, .15); crate("supply", 12, -6, 20); crate("med", 13, 0); lamp(0, 3.4, -9, Color(1, .6, .3), 3, 14, true)
	L.poi["bandits"].spots = [P(3, 4), P(-4, 5), P(-8, -8), P(9, -7), P(0, 12), P(12, 8)]
## Безпечний табір: торговець, лікарка, вартові.
func p_camp() -> void:
	L.safe.append([O.origin, 27.0]); for i in 18: var a := TAU * i / 18; var x := cos(a) * 21; var z := sin(a) * 21; if absf(wrapf(a - PI * .5, -PI, PI)) > .32: U("fencewall" if i % 3 else "container", x, z, 90 - rad_to_deg(a), "box", [Color(.42,.13,.08), Color(.12,.24,.32), Color(.30,.34,.18)][i % 3]); if i % 3 == 0: U("sandbags", cos(a) * 18.6, sin(a) * 18.6, 90 - rad_to_deg(a), "none")
	for a in [.62, 2.52, 4.0, 5.2]: U("fencewall", cos(a) * 21.4, sin(a) * 21.4, 90 - rad_to_deg(a))
	U("campfire", 0, 0, 0, "none"); L.fire(P(0, 0, .2), .8); var f := AudioStreamPlayer3D.new(); f.stream = Sfx.looped("campfire"); f.bus = "SFX"; f.unit_size = 4; f.max_distance = 26; f.position = P(0, 0, .3); f.autoplay = true; L.add_child(f)
	for q in [[2.3, .6, 80], [-2.2, 1, -70], [.3, -2.4, 5]]: U("log", q[0], q[1], q[2], "none", Color(0,0,0,0), .8)
	U("stall", -11, -6, 60); U("tent", -9, 7.5, -110, "none"); U("tent", 11, -8, 60, "none"); U("tent", 4, -13.5, 0, "none"); U("cabin", -3, -13, 6, "tri"); U("bed", 11, -7, 60); U("bed", 9.4, -10.4, 60); U("medcase", 8.6, -6, 0, "none"); U("table", 8, 7, 30); U("stove", -5, 5, 0); U("shelf", -13.4, -3.4, 60); U("generator", 14, 5, 90); U("watchtower", 8.5, 16.5, 0, "none"); U("watchtower", -8.5, 16.5, 0, "none")
	for q in [["crate", -13, 1, 10], ["supply", 5, -9, 30], ["barrel", 14, 1, 0], ["barrel", 13.4, .2, 0], ["pallet", -7, 11, 40], ["crate", 12, 9, 60]]: U(q[0], q[1], q[2], q[3])
	for q in [[-10.6, 2.6, -5], [9.6, 3, -7], [0, 4.5, 15.5], [4, 3.4, -12], [-7, 3, 7]]: lamp(q[0], q[1], q[2], Color(1, .74, .45), 3.2, 12)
	crate("med", 9.6, -5.2); crate("ammo", -9.2, -8.4)

## Частина головних цілей винесена у великий світ.
func _extra() -> void:
	match L.info.id:
		"city": O = Transform3D(Basis(Vector3.UP, deg_to_rad(90)), L.poi.gas.p); L.steps[0].points.append(Layouts.use_step(L, 0, "supply", P(-4.4, -8.6, .08), 0, "ЗАБРАТИ МЕДВАНТАЖ", 1.6)); L.steps[0].need = 3
		"industrial": O = Transform3D(Basis(Vector3.UP, deg_to_rad(L.poi.substation.yaw)), L.poi.substation.p); var u := Layouts.use_step(L, 0, "generator", P(2, 10), 0, "ЗАПУСТИТИ ГЕНЕРАТОР", 3.0, func(me): L.noise(me.global_position, 45); L.horde(4, "ГЕНЕРАТОР ЧУТИ НА ВСЮ ДОЛИНУ")); L.steps[0].points.append(u); L.steps[0].need = 3

func _mid() -> void:   # щільне кільце кварталів між старою локацією і передмістям
	if cfg.mid.is_empty(): return
	for i in 64:
		var a := TAU * i / 64; var k := 1.0 / maxf(absf(cos(a)), absf(sin(a))); var d := (76.0 if i % 2 else 101.0) + r.randf_range(-3, 5); var x := cos(a) * d * lerpf(1, k, .75); var z := sin(a) * d * lerpf(1, k, .75)
		if road_d(x, z) < 15.5 or pad_d(x, z) < 12 or r.randf() < .16 or slope(x, z) > .3: continue
		var n: String = cfg.mid[r.randi() % cfg.mid.size()]; var big: bool = n in ["bld_panel", "bld_office", "warehouse"]; if big and i % 2 and absf(x) < 90 and absf(z) < 90 and r.randf() < .3: n = "ruin"
		var fy := rad_to_deg(atan2(-x, -z)); fy = snappedf(fy, 90) + r.randf_range(-4, 4); L.put(n, gp(x, z, -.35), fy, "tri" if n in ["ruin", "warehouse"] else "box" if n != "silo" else "none", Color(0,0,0,0), 1, Vector3(r.randf_range(-4, 4), 0, r.randf_range(-4, 4)) if cfg.biome == "ash" and n.begins_with("bld") else Vector3.ZERO)
		if n == "silo": L.blocker(gp(x, z, 4), Vector3(4.6, 8, 4.6))
	for i in 46: var a := r.randf() * TAU; var d := r.randf_range(66, 116); var x := cos(a) * d; var z := sin(a) * d; if maxf(absf(x), absf(z)) > 65 and road_d(x, z) < 12 and road_d(x, z) > 4.6: L.put(["trash", "rubble_b", "rubble_a", "barrel", "dumpster", "crate"][r.randi() % 6], gp(x, z), r.randf() * 360, "none")
func _roadside() -> void:
	var i := 0
	for q in roads:
		if q.w < 3: continue
		for k in range(3, q.p.size() - 2, 1):
			i += 1; var p: Vector2 = q.p[k]; var t: Vector2 = (q.p[k + 1] - q.p[k - 1]).normalized(); var n := t.orthogonal(); var ry := rad_to_deg(atan2(t.x, t.y)); if maxf(absf(p.x), absf(p.y)) < 66: continue
			if i % 7 == 0: var s := 1 if i % 2 else -1; var g: Vector2 = p + n * s * 5.2; L.put("streetlight", gp(g.x, g.y, -.05), ry + (90 if s > 0 else -90), "none")
			if i % 11 == 5: var g := p + n * r.randf_range(-2.4, 2.4); L.put("sedan_burnt" if r.randf() < .5 else ["sedan", "van", "truck", "bus"][r.randi() % 4], gp(g.x, g.y, .03), ry + r.randf_range(-50, 50), "convex", Layouts.CARS[r.randi() % 6])
			if i % 5 == 2 and slope(p.x + n.x * 9, p.y + n.y * 9) > .22: for s in [-1, 1]: var g: Vector2 = p + n * s * 4.6; L.put("guardrail", gp(g.x, g.y), ry + 90 + (180 if s > 0 else 0), "box")
			if i % 41 == 9: var g := p + n * 12; if pad_d(g.x, g.y) > 4: L.put("billboard", gp(g.x, g.y, -.2), ry + 12, "none"); L.blocker(gp(g.x, g.y, 3), Vector3(5, 6, .6))
			if i % 53 == 20: for s in [-1, 0, 1]: var g: Vector2 = p + n * s * 2.6; L.put("barrier", gp(g.x, g.y, .03), ry + r.randf_range(-20, 20)) if s != 0 else null
		var e: Vector2 = q.p[-1]; if e.length() > 225: var d := (q.p[-1] - q.p[-4] as Vector2).normalized(); L.put("portal", gp(e.x, e.y, -.1), rad_to_deg(atan2(d.x, d.y)), "tri"); var bk := e + d * 4; L.blocker(gp(bk.x, bk.y, 5), Vector3(12, 14, 12)); L.lamp(gp(e.x - d.x * 5, e.y - d.y * 5, 6.4), Color(1, .3, .12), -3, 15, true)
	# лінія електропередач через усю долину
	if cfg.biome != "alpine": var prev := []; for k in 9:
		var x := -205.0 + k * 51.0; var z := 96.0 + sin(k * .8) * 9; if road_d(x, z) < 6 or pad_d(x, z) < 2: z += 14
		L.put("pylon", gp(x, z, -.3), 90, "none"); L.blocker(gp(x, z, 2), Vector3(4.4, 5, 4.4)); var tips := [gp(x, z + 5.2, 15.1), gp(x, z - 5.2, 15.1), gp(x, z + 4.2, 18.6), gp(x, z - 4.2, 18.6)]; if not prev.is_empty(): for w in 4: _wire(prev[w], tips[w])
		prev = tips
	if cfg.biome != "alpine": for q in [[8, 219], [-219, 9]]: L.put("signpost", gp(q[0] + 2, q[1] - 24), 180, "none")
func _wm() -> Material:
	if not wm: wm = StandardMaterial3D.new(); wm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; wm.albedo_color = Color(.02, .02, .022)
	return wm
var wm: StandardMaterial3D
func _wire(a: Vector3, b: Vector3) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_LINE_STRIP); st.set_material(_wm()); for i in 15: var t := i / 14.0; st.set_normal(Vector3.UP); st.add_vertex(a.lerp(b, t) - Vector3.UP * 3.2 * sin(PI * t))
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = 0; mi.visibility_range_end = 190; L.add_child(mi)
func _forest() -> void:
	var ash: bool = cfg.biome == "ash"; var trees := 0; var st := 6.2
	var g := int(H0 * 2 / st)
	for i in g: for j in g:
		var x := -H0 + (i + r.randf_range(.1, .9)) * st; var z := -H0 + (j + r.randf_range(.1, .9)) * st; var m := maxf(absf(x), absf(z)); if m < 66 and (cfg.biome != "alpine" or z > 44): continue
		if cfg.biome == "alpine" and z < 50 and z > 40 and absf(x) < 34: continue
		var q := Vector2(x, z).length(); if q > 318: continue
		var f := nf.get_noise_2d(x, z); var rim: bool = q > RIM - 6 or (cfg.biome == "alpine" and z < 44); var dens := clampf(f * 1.7 + (.20 if m > 118 else -.14), 0, .85) if not rim else .62 + f * .5; if ash: dens *= .55
		if q > 262: dens *= .75
		if road_d(x, z) < 8.5 or pad_d(x, z) < 2: continue
		var y := h(x, z); var sl := slope(x, z)
		if r.randf() < dens and sl < 1.5:
			var s := r.randf_range(.75, 1.3); var inner := q < 232
			if ash: L.put("tree", Vector3(x, y - .3, z), r.randf() * 360, "none", Color(0,0,0,0), s * 1.1)
			else:
				var n: String = ["fir", "fir", "fir_b", "fir_c"][r.randi() % 4]; if q < 250: L.put(n, Vector3(x, y - .25, z), r.randf() * 360, "none", Color(0,0,0,0), s)
				var fs: float = s * {fir=1., fir_b=.66, fir_c=1.2}[n]; L.put("fir_far" if q < 250 else "fir_farx", Vector3(x, y - .25, z), r.randf() * 360, "none", Color(0,0,0,0), fs)
			if inner and sl < .7: var c := CylinderShape3D.new(); c.radius = .30 * s; c.height = 4; L._col(c, Transform3D(Basis(), Vector3(x, y + 1.8, z)))
			trees += 1
		elif q < 225:
			var k := r.randf(); if k < .62 and f > -.45 and not ash: for c in 5: var gx := x + r.randf_range(-3, 3); var gz := z + r.randf_range(-3, 3); L.put("grass", gp(gx, gz, -.02), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.8, 1.5)) if road_d(gx, gz) > 4.6 else null
			if k > .30 and k < .40: L.put("shrub", Vector3(x, y - .05, z), r.randf() * 360, "none", Color(0,0,0,0), r.randf_range(.7, 1.3))
			elif k < .425 and pad_d(x, z) > 5: L.put("boulder", Vector3(x, y + .5, z), r.randf() * 360, "convex", Color(0,0,0,0), r.randf_range(.5, 1.5), Vector3(r.randf_range(-20, 20), 0, r.randf_range(-20, 20)))
			elif k < .44: L.put(["stump", "log"][r.randi() % 2], Vector3(x, y, z), r.randf() * 360, "none")
	for i in 46: var a := TAU * i / 46 + r.randf() * .1; var d := RIM + r.randf_range(8, 26); var x := cos(a) * d; var z := sin(a) * d; if road_d(x, z) > 14: L.put("cliff", gp(x, z, r.randf_range(-1, 1.5)), rad_to_deg(atan2(-x, -z)) + r.randf_range(-30, 30), "none", Color(0,0,0,0), r.randf_range(1.0, 2.2))
	L.sm["trees"] = trees
func _spawns() -> void:
	for i in range(-9, 10): for j in range(-9, 10):
		var x := i * 23.0 + r.randf_range(-6, 6); var z := j * 23.0 + r.randf_range(-6, 6); if maxf(absf(x), absf(z)) < 66 or Vector2(x, z).length() > 206 or slope(x, z) > .45 or Vector2(x, z).distance_to(SLOT.CAMP[0]) < 46: continue
		if cfg.biome == "alpine" and z < 56: continue
		L.spawns.append(gp(x, z, .2))
