extends Node
## Пул звуків: 3D/2D, обмеження кількості одночасних голосів, музика з кросфейдом.
var cache := {}
var p3: Array[AudioStreamPlayer3D] = []
var p2: Array[AudioStreamPlayer] = []
var i3 := 0
var i2 := 0
var music: AudioStreamPlayer
var amb: AudioStreamPlayer
var music2: AudioStreamPlayer
var last := {}
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 28: var p := AudioStreamPlayer3D.new(); p.bus = "SFX"; p.attenuation_filter_cutoff_hz = 9000; add_child(p); p3.append(p)
	for i in 14: var p := AudioStreamPlayer.new(); p.bus = "SFX"; add_child(p); p2.append(p)
	music = AudioStreamPlayer.new(); music.bus = "Music"; add_child(music); music2 = AudioStreamPlayer.new(); music2.bus = "Music"; add_child(music2); amb = AudioStreamPlayer.new(); amb.bus = "SFX"; add_child(amb)
func get_s(n: String) -> AudioStream:
	if not cache.has(n): var p := "res://assets/audio/%s.ogg" % n; cache[n] = load(p) if ResourceLoader.exists(p) else null; if cache[n] == null: push_warning("нема звуку " + n)
	return cache[n]
func looped(n: String) -> AudioStream:
	var a = get_s(n); if a: a.loop = true
	return a
func play(n: String, vol := 0.0, pitch := 1.0) -> void:
	var a := get_s(n); if a == null: return
	var p := p2[i2]; i2 = (i2 + 1) % p2.size(); p.stream = a; p.volume_db = vol; p.pitch_scale = maxf(pitch, 0.05); p.play()
func at(n: String, pos: Vector3, vol := 0.0, pitch := 1.0, dist := 45.0) -> void:
	var now := Time.get_ticks_msec(); if now - last.get(n, -99) < 28: return
	last[n] = now; var a := get_s(n); if a == null: return
	var c := get_viewport().get_camera_3d(); if c and c.global_position.distance_to(pos) > dist * 1.2: return
	var p := p3[i3]; i3 = (i3 + 1) % p3.size(); p.stream = a; p.global_position = pos; p.volume_db = vol; p.pitch_scale = maxf(pitch, 0.05); p.max_distance = dist; p.unit_size = dist * 0.16; p.play()
func rnd(n: String, count: int, pos: Vector3, vol := 0.0, dist := 30.0) -> void: at(n + str(randi() % count), pos, vol, randf_range(0.9, 1.1), dist)
func play_music(n: String, vol := -6.0) -> void:
	var a = looped(n) if n != "" else null; if music.stream == a and music.playing: return
	var o := music; music = music2; music2 = o; create_tween().tween_property(o, "volume_db", -60.0, 1.6).finished.connect(func(): if o == music2: o.stop())
	if a: music.stream = a; music.volume_db = -40; music.play(); create_tween().tween_property(music, "volume_db", vol, 1.6)
func ambience(n: String, vol := -5.0) -> void:
	if n == "": amb.stop(); return
	amb.stream = looped(n); amb.volume_db = vol; amb.play()
