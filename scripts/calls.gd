class_name Call
extends Node2D
## Something living that a hero has called up: painted by tools/build_calls.py, one row each.
##   Call.new().begin(game, "jaw", where, facing, damage, element)
## jaw and fist strike once and sink back. The serpent goes through everything ahead of it. The
## bird, the manta and the sapling stay a while and fight beside you.

const ROWS := ["jaw", "fist", "bird", "blue", "manta", "sapling", "serpent"]
const W := 132; const H := 92
const LIFE := {"jaw": 0.72, "fist": 0.62, "bird": 11.0, "blue": 11.0, "manta": 13.0, "sapling": 15.0, "serpent": 0.95}
var game: Game
var kind := ""
var elem := ""
var face := 1
var dmg := 0.0
var t := 0.0
var beat := 0.8        ## seconds to the next thing it does
var done := false
var bit := false
var hits := []
var target: Foe = null
var from := Vector2.ZERO
var dive := 0.0
var row := 0
var parts := []

func begin(g: Game, k: String, p: Vector2, f: int, d: float, e: String) -> Call:
	game = g; kind = k; position = p; from = p; face = f; dmg = d; elem = e; row = ROWS.find(k); z_index = 3
	for n in ["calls", "calls_glow"]:
		var s := Sprite2D.new(); s.texture = load("res://assets/sprites/%s.png" % n); s.region_enabled = true; s.centered = false; s.offset = Vector2(-W / 2.0, -88 if k in ["jaw", "fist", "sapling"] else -46); add_child(s); parts.append(s)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; parts[1].material = m
	if e in ["azure", "abyss", "elder"] and k not in ["blue"]: parts[0].self_modulate = {"azure": Color(0.8, 0.9, 1.5), "abyss": Color(0.8, 1.25, 1.25), "elder": Color(1.5, 1.32, 1.12)}[e]
	else: parts[0].self_modulate = Color(1.25, 1.25, 1.2)
	_show(0); g.stage.add_child(self); g.calls.append(self); return self

func _show(i: int) -> void:
	for s in parts: s.region_rect = Rect2(i * W, row * H, W, H)
	scale.x = face

func _foe(far: float) -> Foe:
	var best: Foe = null; var d0 := far
	for f in game.foes: if not f.nap and f.state not in ["dead", "in"]: var d := f.mid.distance_to(position); if d < d0: d0 = d; best = f
	return best

func tick(dt: float) -> void:
	t += dt; beat -= dt; var life: float = LIFE[kind]; if t >= life: done = true; _leave(); return
	match kind:
		"jaw":
			_show([0, 1, 2, 3, 3, 4, 5][mini(6, int(t / 0.72 * 9))])
			if not bit and t > 0.24:
				bit = true; game.sfx.hit("punch", 1, 0.6); game.sfx.hit("leaf", 0, 0.6); game.strike(Rect2(position.x - 14 if face > 0 else position.x - 46, position.y - 76, 60, 80), dmg, elem, 60, true, position.x - face * 30); if game.struck.size(): game.impact(position + Vector2(face * 24, -44), elem)
		"fist":
			_show([0, 1, 2, 3, 3, 4][mini(5, int(t / 0.62 * 7))])
			if not bit and t > 0.05: bit = true; game.shake(6); game.sfx.hit("roots"); game.lit.burst(position, Color("6b6a5e"), 16, 120, 90, 5, 0.6); game.strike(Rect2(position.x - 30, position.y - 82, 60, 86), dmg, elem, 40, true, position.x - face * 20); game.launch(290)
		"serpent":
			_show(int(t * 14) % 6); position.x += face * 400 * dt; position.y = lerpf(position.y, game.world.ground(position.x + face * 40) - 34 + sin(t * 11) * 10, 1 - exp(-9 * dt)); rotation = 0.12 * cos(t * 11) * face
			for i in 2: game.glow.jet(position + Vector2(-face * randf_range(0, 60), randf_range(0, 16)), Vector2(-face * 0.5, -0.6), elem, 1, 160, 0.6, 420)
			for f in game.foes.duplicate(): if f not in hits and not f.nap and f.state not in ["dead", "in"] and absf(f.position.x - position.x - face * 30) < 34 and absf(f.mid.y - position.y) < 62: hits.append(f); game.strike(Rect2(f.position.x - 4, f.position.y - 20, 8, 20), dmg, elem, 300, true, position.x); if game.struck.size(): game.impact(f.mid, elem)
			modulate.a = minf(1, (life - t) * 5)
		"bird", "blue":
			_show(int(t * 11) % 6); var h := game.hero
			if dive <= 0:
				var home := h.position + Vector2(cos(t * 2.1) * 54, -92 + sin(t * 4.2) * 9); var was := position; position = position.lerp(home, 1 - exp(-5 * dt)); if absf(position.x - was.x) > 0.3: face = 1 if position.x > was.x else -1
				rotation = 0; target = _foe(250) if beat <= 0 else null; if target: dive = 0.42; from = position; bit = false; game.sfx.hit("dash", -7, 1.4)
			else:
				dive -= dt; if not is_instance_valid(target) or target.state == "dead": dive = 0; beat = 0.3; return
				var u := 1 - dive / 0.42; var to: Vector2 = target.mid; face = 1 if to.x > from.x else -1; position = from.lerp(to, minf(1, u * u * 1.5)); rotation = (to - from).angle() if face > 0 else (from - to).angle()
				if not bit and u > 0.74: bit = true; game.strike(Rect2(to - Vector2(16, 16), Vector2(32, 32)), dmg, elem, 60, false, from.x); game.glow.ring(to, 30, elem, 0.3); game.sfx.hit("fire", -7, 1.3)
				if dive <= 0: beat = 0.75
			if randf() < dt * 40: game.glow.burst(position - Vector2(face * 24, 0), elem, 1, 30, -10, 3, 0.5, 40)
		"manta":
			_show(int(t * 7) % 6); var h := game.hero; target = _foe(260); var goal := h.position + Vector2(cos(t * 1.6) * 70, -70 + sin(t * 2.3) * 12); if target and beat <= 0: goal = target.mid + Vector2(face * 60, 0); if position.distance_to(target.mid) < 34: beat = 0.85; game.strike(Rect2(target.mid - Vector2(20, 18), Vector2(40, 36)), dmg, elem, 90, false, position.x - face * 20); game.sfx.hit("splash", -8, 1.4)
			var v := (goal - position).limit_length(230 if beat <= 0 else 120); position += v * minf(1, dt * 4.5) if v.length() < 120 else v * dt; if absf(v.x) > 14: face = 1 if v.x > 0 else -1
			rotation = clampf(v.y / 400.0, -0.4, 0.4) * face
			for s in game.shots.duplicate(): if not s.mine and s.p.distance_to(position) < 40: game.shots.erase(s); game.glow.burst(s.p, elem, 12, 130); game.sfx.hit("splash", -10, 1.6) # it swallows what is thrown at you
		"sapling":
			_show(4 if beat < 0.16 else 5 if beat > 0.86 else int(t * 5) % 4); var h := game.hero; target = _foe(270); if target: face = 1 if target.position.x > position.x else -1
			scale.y = minf(1, t * 5) * minf(1, (life - t) * 4)
			if beat <= 0:
				if target == null: beat = 0.3
				else: beat = 1.0; var at := position + Vector2(face * 14, -32); game.shoot({"p": at, "v": (target.mid - at).normalized() * 330, "elem": elem, "dmg": dmg, "mine": true, "r": 7, "push": 60, "life": 1.1}); game.sfx.hit("leaf", -6, 1.4)
			if h.position.distance_to(position) < 90: # its shade does you good
				var me: Dictionary = h.team[h.now]; me.hp = minf(me.max, me.hp + dt * me.max * 0.022); if randf() < dt * 6: game.glow.burst(h.mid, Color("f4b4c4"), 1, 20, 30, 3, 0.8, -20)

func _leave() -> void:
	if kind in ["bird", "blue", "manta"]: game.glow.burst(position, elem, 30, 150, 20, 4, 0.7)
	elif kind != "serpent": game.lit.burst(position, Color("6b6a5e"), 8, 60, 30, 3, 0.4)
