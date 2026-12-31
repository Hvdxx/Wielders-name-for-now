class_name Weather
extends Node2D
## What the sky is doing. It comes over by itself, does something to everyone who is out in it, and stops. There is one for each element, and each
## element is stronger in some of them: rain is Maren's, but nobody likes it more than Juno.
##   Weather.lift("rain", "volt") -> 1.35
## Drawn in front of everything, falling from the top of the picture to whatever is under it.

const KINDS := {
	"rain": {"elem": "water", "name": "Rain", "loves": {"water": 1.25, "volt": 1.35, "grass": 1.15}, "say": {"water": "Everything is wet. You hit harder", "volt": "Everyone is wet. Your blows jump between them", "grass": "It is good for you. You heal while it falls"}},
	"cinders": {"elem": "fire", "name": "Cinders", "loves": {"fire": 1.3, "wind": 1.15}, "say": {"fire": "It lights them for you. You hit harder", "wind": "It feeds on your air. You hit harder"}},
	"bloom": {"elem": "grass", "name": "Seedfall", "loves": {"grass": 1.3, "water": 1.15}, "say": {"grass": "Everything takes root. You hit harder", "water": "It grows for you. You hit harder"}},
	"gale": {"elem": "wind", "name": "A gale", "loves": {"wind": 1.3, "fire": 1.2}, "say": {"wind": "It carries you. You hit harder and move faster", "fire": "It fans you. You hit harder"}},
	"storm": {"elem": "volt", "name": "Thunder", "loves": {"volt": 1.3, "water": 1.15}, "say": {"volt": "It falls on them, and fills your form", "water": "The water carries it. You hit harder"}},
	"eclipse": {"elem": "dark", "name": "Eclipse", "loves": {"dark": 1.35}, "say": {"dark": "Hands come up out of the ground for you"}},
}
const LAND := {"gloam": ["rain", "bloom"], "hollow": ["rain", "eclipse"], "cinder": ["cinders", "gale"], "sky": ["gale", "storm"], "spire": ["eclipse", "storm"]}
## How much harder an element hits in it.
static func lift(k: String, e: String) -> float: return KINDS[k].loves.get(e, 1.0) if KINDS.has(k) else 1.0
static func of(e: String) -> String:
	for w in KINDS: if KINDS[w].elem == e: return w
	return ""
## What comes over, somewhere in this land: often what belongs there, often something you will be glad of, sometimes neither.
static func pick(land: String, e: String, r: RandomNumberGenerator) -> String:
	var L: Array = LAND.get(land, ["rain"]).duplicate(); L.append_array(KINDS.keys().filter(func(k): return KINDS[k].loves.has(e))); L.append(KINDS.keys()[r.randi_range(0, KINDS.size() - 1)]); return L[r.randi_range(0, L.size() - 1)]

static var sheet: Texture2D = load("res://assets/type/cards.png")
var game: Game
var kind := ""
var k := 0.0              ## how far it has come over, 0..1
var left := 0.0           ## seconds until it stops
var next_ := 30.0         ## and until the next (only out in the open world)
var beat := 0.0
var drops := []           ## [x, y, speed, size, where it lands]
var marks := []           ## [x, y, t, kind of thing]
var flash := 0.0
var hiss := AudioStreamPlayer.new()

func _ready() -> void:
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m; z_index = 6; hiss.volume_db = -60; add_child(hiss)
func here(e: String) -> float: return lerpf(1.0, lift(kind, e), k) if kind != "" and game.hall == null else 1.0
func elem() -> String: return KINDS[kind].elem if kind != "" else ""
func bring(w: String, secs: float) -> void:
	if not KINDS.has(w): return
	if kind != w: drops = []; marks = []; k = 0.0
	kind = w; left = secs; beat = 1.2; var s: AudioStreamWAV = load("res://assets/audio/rush_%s.wav" % elem()).duplicate(); s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = int(s.get_length() * s.mix_rate); hiss.stream = s; hiss.pitch_scale = 0.7; hiss.play()
	var K: Dictionary = KINDS[w]; game.sfx.hit({"storm": "thunder", "eclipse": "nightfall", "rain": "splash", "bloom": "bloom", "gale": "gale", "cinders": "wildfire"}[w], -6, 0.8); var e: String = game.hero.kit.elem; if K.say.has(e): game.hud.note("%s. %s" % [K.name, K.say[e]])
func stop() -> void: left = 0
func tick(dt: float) -> void:
	if game.hall != null: k = 0.0; hiss.volume_db = -60; return
	left -= dt; k = move_toward(k, 1.0 if left > 0 else 0.0, dt * (0.5 if left > 0 else 0.4)); flash = maxf(0, flash - dt * 3); hiss.volume_db = lerpf(-60, -27, sqrt(k)) + linear_to_db(maxf(0.001, Save.options.sound)); visible = kind != ""
	if kind != "" and k <= 0 and left <= 0: kind = ""; drops = []; marks = []; hiss.stop(); queue_redraw()
	if game.trip == null and kind == "" and game.mode == "play": next_ -= dt; if next_ <= 0: next_ = randf_range(50, 110); var r := RandomNumberGenerator.new(); r.randomize(); bring(pick(game.world.region(game.hero.position.x).land, game.hero.kit.elem, r), randf_range(26, 44))
	if kind == "": return
	_fall(dt); beat -= dt; if beat <= 0 and k > 0.6: _work()
	queue_redraw()

## Everything that comes down, or goes by.
func _fall(dt: float) -> void:
	var o := game.cam; var want := int({"rain": 120, "storm": 80, "cinders": 46, "bloom": 40, "gale": 34, "eclipse": 44}[kind] * k)
	while drops.size() < want: drops.append(_new(o, drops.size() < want - 4))
	if drops.size() > want + 6: drops.resize(want)
	for i in drops.size():
		var q: Array = drops[i]
		match kind:
			"rain", "storm": q[1] += q[2] * dt; q[0] -= q[2] * 0.10 * dt
			"cinders": q[1] += q[2] * dt; q[0] += sin(game.clock * 2 + q[2]) * 22 * dt - 26 * dt
			"bloom": q[1] += q[2] * dt; q[0] += sin(game.clock * 1.6 + q[2]) * 36 * dt - 14 * dt
			"gale": q[0] += q[2] * dt; q[1] += sin(game.clock * 3 + q[2]) * 16 * dt
			"eclipse": q[1] -= q[2] * dt; q[0] += sin(game.clock + q[2]) * 14 * dt
		var gone: bool = q[1] >= q[4] if kind not in ["gale", "eclipse"] else q[0] > o.x + 700 if kind == "gale" else q[1] < q[4]
		if gone:
			if kind != "gale" and kind != "eclipse" and q[4] < o.y + 380 and (q[3] > 0 or kind != "rain"): marks.append([q[0], q[4], 0.0, i])
			drops[i] = _new(o, false)
		elif q[0] < o.x - 60: q[0] += 740; q[4] = _under(q[0], q[3]) if kind != "gale" and kind != "eclipse" else q[4]
		elif q[0] > o.x + 700 and kind != "gale": q[0] -= 740; q[4] = _under(q[0], q[3]) if kind != "eclipse" else q[4]
	for q in marks.duplicate(): q[2] += dt * {"rain": 3.6, "storm": 3.6, "cinders": 1.3, "bloom": 0.35}.get(kind, 2.0); if q[2] >= 1: marks.erase(q)
func _new(o: Vector2, anywhere: bool) -> Array:
	var z := randi() % 3; var x := o.x + randf_range(-60, 700); var y := o.y - randf_range(10, 60) if not anywhere else o.y + randf_range(-40, 330)
	match kind:
		"rain", "storm": return [x, y, 430.0 + z * 110, z, _under(x, z)]
		"cinders": return [x, y, randf_range(46, 110), z, _under(x, z)]
		"bloom": return [x, y, randf_range(26, 52), z, _under(x, z)]
		"gale": return [o.x - randf_range(20, 200) if not anywhere else x, o.y + randf_range(10, 330), randf_range(420, 760), z, 0.0]
	return [x, o.y + (randf_range(340, 390) if not anywhere else randf_range(0, 380)), randf_range(16, 44), z, o.y - 10]
## Where something falling at x comes to rest. The near ones land on people too.
func _under(x: float, z: int) -> float:
	var g := float(game.world.ground(x)) + (z - 1) * 3; if z < 1: return g - randf_range(4, 40)
	var y := game.floor_at(x, game.cam.y - 20); if y < g: g = y
	for f in game.foes: if f.state != "dead" and absf(f.position.x - x) < f.cfg.h * 0.3 and f.position.y - f.cfg.h < g: g = f.position.y - f.cfg.h * 0.92
	if absf(game.hero.position.x - x) < 8: g = minf(g, game.hero.position.y - game.hero.kit.tall)
	return g

## What it does, to whoever is out in it.
func _work() -> void:
	var out := game.foes.filter(func(f): return f.state not in ["dead", "in"] and not f.nap and absf(f.position.x - game.cam.x - 320) < 340); var h := game.hero; var e: String = h.kit.elem; var me: Dictionary = h.team[h.now]; var mine := lift(kind, e) > 1
	match kind:
		"rain":
			beat = 1.0; for f in out: if f.mark == "" and f.calm <= 0: f.mark = "wet"; f.mark_t = 4.0
			if e == "grass" and out.size(): me.hp = minf(me.max, me.hp + me.max * 0.006)
		"cinders": beat = 0.9; if out.size(): var f: Foe = out.pick_random(); game.glow.jet(f.mid + Vector2(0, -26), Vector2(0, 1), "fire", 12, 180, 0.4, 60); game.hurt(f, 5 * game.might(), "fire", 0, false, f.position.x, true); if f.state != "dead" and f.mark == "" and f.calm <= 0: f.mark = "burning"; f.mark_t = 3.0
		"bloom": beat = 1.5; if out.size(): var f: Foe = out.pick_random(); game.glow.spikes(f.position, "grass", 26, 0.9, 7); game.glow.burst(f.position, "grass", 10, 80, 50, 3, 0.9, 30); if f.mark == "" and f.calm <= 0 and not f.cfg.has("boss"): f.mark = "rooted"; f.mark_t = 1.6
		"gale": beat = 2.4; for f in out: if not f.cfg.has("heavy") and not f.cfg.has("boss") and randf() < 0.45: f.vel.y = -250; f.ground = false; game.glow.jet(f.position, Vector2(0, -1), "wind", 8, 200, 0.4, 0); if f.mark == "" and f.calm <= 0: f.mark = Elements.MARK["wind"]; f.mark_t = 2.0
		"storm":
			beat = randf_range(1.5, 2.6); var f: Foe = out.pick_random() if out.size() and (mine or randf() < 0.6) else null; var x: float = f.position.x if f else game.cam.x + randf_range(30, 610); var y := float(game.floor_at(x, f.position.y - 10 if f else game.cam.y))
			game.glow.bolt(Vector2(x + randf_range(-60, 60), game.cam.y - 20), Vector2(x, y), "volt", 0.3); game.glow.burst(Vector2(x, y - 4), "volt", 18, 220, 70, 3, 0.5); game.sfx.hit("thunder", -5, randf_range(0.8, 1.1)); flash = 1.0
			if f: game.hurt(f, 22 * game.might(), "volt", 40, true, x, true); if e == "volt": game._fill(6)
		"eclipse": beat = 1.8; if out.size() and mine: var f: Foe = out.pick_random(); game.glow.spikes(f.position, "dark", 34, 0.7, 9); game.hurt(f, 7 * game.might(), "dark", 0, false, f.position.x, true); if f.state != "dead": f.hold(0.5); if f.mark == "" and f.calm <= 0: f.mark = "cursed"; f.mark_t = 3.0

func _draw() -> void:
	if kind == "" or k <= 0 or game.hall != null: return
	var o := game.cam; var C: Array = Elements.COLORS[elem()]; var t := game.clock; var veil: Color = {"rain": Color(0.10, 0.17, 0.30, 0.26), "storm": Color(0.10, 0.09, 0.20, 0.38), "cinders": Color(0.34, 0.09, 0.02, 0.15), "bloom": Color(0.24, 0.28, 0.10, 0.10), "gale": Color(0.30, 0.42, 0.42, 0.08), "eclipse": Color(0.07, 0.02, 0.16, 0.36)}[kind]
	for i in 12: draw_rect(Rect2(o.x - 40, o.y - 40 + i * 38, 720, 38), Color(veil, veil.a * k * (1.25 - i * 0.07))) # heavier at the top, where it comes from
	if flash > 0 and Save.options.lens: draw_rect(Rect2(o.x - 40, o.y - 40, 720, 460), Color(1, 0.96, 0.8, 0.13 * flash))
	match kind:
		"rain", "storm":
			for q in drops: var s: Vector2 = [Vector2(1, 9), Vector2(2, 14), Vector2(3, 20)][q[3]]; draw_texture_rect_region(sheet, Rect2(Vector2(q[0], q[1] - s.y).round(), s), Rect2(401 + q[3] * 6, 0, s.x, s.y), Color(1, 1, 1, (0.45 + 0.24 * q[3]) * k))
			for q in marks: draw_texture_rect_region(sheet, Rect2(Vector2(q[0] - 7, q[1] - 11).round(), Vector2(14, 13)), Rect2(424 + mini(4, int(q[2] * 5)) * 14, 0, 14, 13), Color(1, 1, 1, 0.85 * k))
			for i in 9: var x := floorf((o.x + i * 80) / 80.0) * 80 + 30 * Aura.h(floorf((o.x + i * 80) / 80.0)); var y := float(game.world.ground(x)); var u := fmod(t * 0.9 + i * 0.37, 1.0); draw_rect(Rect2(x - 12 * u, y + 1, 24 * u, 1), Color(C[3], (1 - u) * 0.5 * k)) # rings on what is standing on the ground
		"cinders":
			for q in drops:
				var p := Vector2(q[0], q[1]).round(); var z: int = q[3]
				if z == 0: draw_rect(Rect2(p, Vector2(2, 2)), Color("8a7a76", 0.7 * k)); continue
				draw_rect(Rect2(p + Vector2(-1, -1), Vector2(z + 3, z + 3)), Color(C[1], 0.55 * k)); draw_rect(Rect2(p, Vector2(z + 1, z + 1)), Color(C[3] if fmod(t * 3 + q[2], 1.0) < 0.5 else C[2], k)); for i in 3: draw_rect(Rect2(p + Vector2(2 + i * 2 + sin(t * 6 + i + q[2]), -4 - i * 4).round(), Vector2(2 - i / 2, 2)), Color(C[2 if i < 1 else 1], (0.7 - i * 0.2) * k))
			for q in marks: if int(q[3]) % 3 == 0: var h: float = 9 * sin(minf(1, q[2] * 1.4) * PI) * k; for l in 3: var w := 4.0 - l * 1.2; draw_primitive(PackedVector2Array([Vector2(q[0] - w, q[1]), Vector2(q[0] + sin(t * 14 + q[3]) * 2, q[1] - h * (1 - l * 0.27)), Vector2(q[0] + w, q[1])]), PackedColorArray([C[1 + l], C[1 + l], C[1 + l]]), PackedVector2Array())
		"bloom":
			for q in drops: _leaf(Vector2(q[0], q[1]), int(t * 5 + q[2]) % 6, q[2] > 40, k)
			for q in marks: _leaf(Vector2(q[0], q[1] - 2), 3 if int(q[3]) % 2 else 0, int(q[3]) % 3 == 0, k * minf(1, (1 - q[2]) * 3))
		"gale":
			for q in drops: # the wind itself, torn, and now and then a leaf in it
				if int(q[2]) % 4 == 0: _leaf(Vector2(q[0], q[1]), int(t * 14 + q[2]) % 6, int(q[2]) % 8 == 0, k); continue
				var L: float = 44.0 + q[3] * 30; for i in int(L / 4): var u: float = absf(i * 8 / L - 1); if u < 0.96: draw_rect(Rect2(Vector2(q[0] - i * 4, q[1] + sin(i * 0.16 + q[2]) * 3).round(), Vector2(4, 1)), Color(C[2 + int(q[3] > 0)], (1 - u) * (0.24 + 0.10 * q[3]) * k)) # a breath, faint at both ends
		"eclipse":
			for q in drops: var z := 2 + int(q[3]); for i in 4: draw_rect(Rect2(Vector2(q[0] + sin(t * 2 + i * 0.7 + q[2]) * (2 + i), q[1] + i * z).round(), Vector2(maxf(1, z - i), z)), Color(C[1 + int(i == 0)], (0.7 - i * 0.16) * k))
			for i in 26: var x := o.x - 20 + i * 27.0; var y := float(game.world.ground(x)); var h := (7 + 9 * Aura.h(i + floorf(o.x / 27.0))) * (0.6 + 0.4 * sin(t * 2.2 + i * 1.9)) * k; draw_rect(Rect2(Vector2(x, y - h).round(), Vector2(3, h)), Color(C[0], 0.8)); draw_rect(Rect2(Vector2(x, y - h).round(), Vector2(3, 2)), C[1])
func _leaf(p: Vector2, f: int, petal: bool, a: float) -> void: draw_texture_rect_region(sheet, Rect2((p - Vector2(8, 8)).round(), Vector2(16, 16)), Rect2(400 + f * 16, 32 if petal else 16, 16, 16), Color(1, 1, 1, a))
