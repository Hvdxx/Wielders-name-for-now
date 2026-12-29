class_name Sfx
extends Node
## Every sound by name: sfx.hit("fire"). Music crosses over by itself: sfx.music("boss").
const VOICE := {"fire": "fire", "water": "splash", "grass": "leaf", "wind": "gust", "volt": "zap", "dark": "gloom"}  ## the sound each element makes
var pool: Array[AudioStreamPlayer] = []
var tracks := {}
var now := ""
var last := {}
var loops := {}

func _ready() -> void:
	for i in 16: var p := AudioStreamPlayer.new(); add_child(p); pool.append(p)
	for e in Elements.ALL: var p := AudioStreamPlayer.new(); var s: AudioStreamWAV = load("res://assets/audio/rush_%s.wav" % e).duplicate(); s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); p.stream = s; p.volume_db = -60; add_child(p); loops[e] = p
	hum_ = AudioStreamPlayer.new(); var hs: AudioStreamWAV = load("res://assets/audio/hum.wav").duplicate(); hs.loop_mode = AudioStreamWAV.LOOP_FORWARD; hs.loop_end = int(hs.get_length() * hs.mix_rate); hum_.stream = hs; hum_.volume_db = -60; add_child(hum_)
	for n in ["field", "boss"]:
		var p := AudioStreamPlayer.new(); var s: AudioStreamWAV = load("res://assets/audio/music_%s.wav" % n).duplicate()
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); p.stream = s; p.volume_db = -60; add_child(p); tracks[n] = p

func hit(name: String, vol := 0.0, pitch := 1.0) -> void:
	if Time.get_ticks_msec() - last.get(name, -999) < 35: return # the same sound twice at once is only louder
	last[name] = Time.get_ticks_msec()
	for p in pool:
		if p.playing: continue
		p.stream = load("res://assets/audio/%s.wav" % name); p.volume_db = vol - 5 + linear_to_db(maxf(0.001, Save.options.sound)); p.pitch_scale = pitch * randf_range(0.94, 1.06); p.play(); return

## The roar of whatever is carrying you, for as long as it does. "" lets it die away.
var riding := ""
func rush(e: String) -> void: riding = e

## Something is near. k: how near, 0..1.
var hum_: AudioStreamPlayer
var near_ := 0.0
func hum(k: float) -> void: near_ = k
func music(name: String) -> void:
	if name == now: return
	now = name
	if name != "": tracks[name].play()

func _process(dt: float) -> void:
	hum_.volume_db = move_toward(hum_.volume_db, lerpf(-34, -9, near_) + linear_to_db(maxf(0.001, Save.options.sound)) if near_ > 0.02 and Save.options.sound > 0 else -60.0, dt * 40)
	if near_ > 0.02 and not hum_.playing: hum_.play()
	elif hum_.playing and hum_.volume_db < -58: hum_.stop()
	for e in loops:
		var p: AudioStreamPlayer = loops[e]; var on = e == riding and Save.options.sound > 0; p.volume_db = move_toward(p.volume_db, -13.0 + linear_to_db(maxf(0.001, Save.options.sound)) if on else -60.0, dt * (260 if on else 110));
		if on and not p.playing: p.play()
		elif not on and p.playing and p.volume_db < -58: p.stop()
	for n in tracks:
		var p: AudioStreamPlayer = tracks[n]; p.volume_db = move_toward(p.volume_db, -12.0 + linear_to_db(maxf(0.001, Save.options.music)) if n == now else -60.0, dt * (60 if n == now else 34))
		if p.playing and n != now and p.volume_db <= -59: p.stop()
