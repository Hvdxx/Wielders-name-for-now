class_name Call
extends Node2D
## Something living that a hero has called up: painted by tools/build_calls.py, one row each.
##   Call.new().begin(game, "jaw", where, facing, damage, element)
## jaw and fist strike once and sink back. The serpent goes through everything ahead of it. The
## bird, the manta and the sapling stay a while and fight beside you.

const ROWS := ["jaw", "fist", "bird", "blue", "manta", "sapling", "serpent", "blow", "lion", "wyrm", "shark", "tentacle", "breaker", "hedge", "falcon"]
const W := 132; const H := 92
const LIFE := {"jaw": 0.72, "fist": 0.62, "bird": 11.0, "blue": 11.0, "falcon": 12.0, "manta": 13.0, "sapling": 15.0, "serpent": 0.95, "lion": 0.55, "wyrm": 1.05, "shark": 0.72, "tentacle": 0.72, "breaker": 1.35, "hedge": 8.0, "storm": 2.8, "embers": 10.0, "bubble": 9.0, "spark": 13.0}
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
var size := 1.0
## What strikes does not fade: it comes apart along its length, and what is left goes on.
const APART := "shader_type canvas_item; %s uniform float gone = 0.0; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } void fragment(){ vec2 q = floor(UV / TEXTURE_PIXEL_SIZE); vec2 at = q - vec2(floor(gone * 14.0 * h(vec2(floor(q.y / 3.0), 3.0))), 0.0); vec4 c = texture(TEXTURE, mix(UV, (at + 0.5) * TEXTURE_PIXEL_SIZE, step(0.001, gone))); float n = 0.6 * h(floor(q / vec2(9.0, 3.0))) + 0.4 * h(floor(q / vec2(3.0, 2.0)) + 7.0); if (gone > 0.0 && n < gone * 1.05) c.a = 0.0; COLOR = c * COLOR; }"
var apart: Array[ShaderMaterial] = []
static var aparts := [_apart(""), _apart("render_mode unshaded;")]
static func _apart(how: String) -> Shader: var s := Shader.new(); s.code = APART % how; return s
const FOOT := ["jaw", "fist", "sapling", "shark", "tentacle", "breaker", "hedge"]  ## these stand on the ground

## Whether it keeps someone company, rather than striking once.
func stays() -> bool: return kind in ["bird", "blue", "falcon", "manta", "sapling", "embers", "bubble", "hedge", "spark"]
func begin(g: Game, k: String, p: Vector2, f: int, d: float, e: String) -> Call:
	game = g; kind = k; position = p; from = p; face = f; dmg = d; elem = e; row = ROWS.find(k); z_index = 3 if stays() else 1 # what strikes comes up behind them, so that you can see who is being struck
	var bare := row < 0; var hot := e == "azure" and k in ["lion", "wyrm"]
	for n in ["calls_blue", "calls_blue_glow"] if hot else ["calls", "calls_glow"]:
		var s: Node2D = Strip.new() if k in FOOT else Sprite2D.new(); s.texture = load("res://assets/sprites/%s.png" % n)
		if s is Strip: s.game = g
		else: s.region_enabled = true; s.centered = false
		s.offset = Vector2(-W / 2.0, -88 if k in FOOT else -46); s.visible = not bare; add_child(s); parts.append(s)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; parts[1].material = m
	if not bare and not stays():
		for i in 2: var am := ShaderMaterial.new(); am.shader = aparts[i]; parts[i].material = am; apart.append(am)
		g.blaze(p + Vector2(0, -30), e, 1.3)
	if e in ["azure", "abyss", "elder", "gale", "volt", "arc", "dark", "void"] and k not in ["blue", "lion", "wyrm"]: parts[0].self_modulate = {"azure": Color(0.7, 0.8, 1.3), "abyss": Color(0.7, 1.1, 1.1), "elder": Color(1.25, 1.1, 1.0), "gale": Color(0.7, 1.05, 1.0), "volt": Color(1.3, 1.0, 0.35), "arc": Color(1.1, 1.0, 0.7), "dark": Color(0.42, 0.28, 0.72), "void": Color(0.8, 0.2, 0.42)}[e]
	else: parts[0].self_modulate = Color(0.98, 0.98, 1.0)
	if e in ["dark", "void", "volt", "arc"]: parts[1].self_modulate = parts[0].self_modulate # nothing pale about them
	if bare: material = m
	if k in ["bird", "blue", "falcon"]: size = 0.72
	if not stays() and Elements.FAMILY.get(e, e) == "fire": modulate = Color(0.86, 0.78, 0.76, 0.82); size *= 0.74
	_show(0); g.stage.add_child(self); g.calls.append(self); return self

func _show(i: int) -> void:
	for s in parts: s.region_rect = Rect2(i * W, row * H, W, H)
	scale = Vector2(face * size, size)

func _foe(far: float) -> Foe:
	var best: Foe = null; var d0 := far
	for f in game.foes: if not f.nap and f.state not in ["dead", "in"]: var d := f.mid.distance_to(position); if d < d0: d0 = d; best = f
	return best

func tick(dt: float) -> void:
	if bit and not stays(): dt *= 1.3 # it has done what it came for
	t += dt; beat -= dt; var life: float = LIFE[kind]; if t >= life: done = true; _leave(); return
	if row < 0: queue_redraw()
	for m in apart: m.set_shader_parameter("gone", clampf((t / life - 0.66) / 0.34, 0, 1))
	match kind:
		"lion": # one bite, and it is mostly mouth
			_show(mini(5, int(t / 0.55 * 6))); position.x += face * dt * 130 * (1 - t); if randf() < dt * 60: game.glow.jet(position + Vector2(-face * 20, randf_range(-24, 24)), Vector2(-face, -0.5), elem, 1, 130, 0.6, -40)
			if not bit and t > 0.2: bit = true; game.sfx.hit("roar", -2, 1.4); game.sfx.hit("fire", 2, 0.7); game.shake(8); game.lens.wave(position, 120, 5, 0.4); game.strike(Rect2(position.x - 34, position.y - 44, 88 if face > 0 else 68, 92), dmg, elem, 260, true, position.x - face * 40); if game.struck.size(): game.impact(position + Vector2(face * 20, 0), elem)
		"wyrm":
			_show(int(t * 14) % 6); position.x += face * 440 * dt; var gy := float(game.world.ground(position.x + face * 40)); position.y = lerpf(position.y, gy - 34 + sin(t * 12) * 9, 1 - exp(-9 * dt)); rotation = 0.1 * cos(t * 12) * face; beat -= dt * 8
			if beat <= 0: beat = 0.8; game.glow.jet(Vector2(position.x, gy), Vector2(0, -1), elem, 10, 230, 0.4, -30); game.patch(Vector2(position.x, gy), "burning", 26)
			_through(38, 68, 260)
		"shark":
			_show(mini(5, int(t / 0.72 * 6))); if beat < 0.72 and beat + dt >= 0.72: game.shake(7); game.sfx.hit("splash", 3, 0.7)
			if not bit and t > 0.22: bit = true; game.sfx.hit("punch", 1, 0.6); game.strike(Rect2(position.x - 52, position.y - 86, 104, 92), dmg, elem, 90, true, position.x - face * 30); game.launch(240); if game.struck.size(): game.impact(position + Vector2(face * 14, -46), elem)
			if randf() < dt * 50: game.glow.jet(position + Vector2(randf_range(-34, 34), 0), Vector2(0, -1), elem, 2, 260, 0.4, 420)
		"tentacle":
			_show(mini(5, int(t / 0.72 * 6))); if not bit and t > 0.1: bit = true; game.shake(5); game.sfx.hit("splash", 0, 0.8); game.strike(Rect2(position.x - 34, position.y - 84, 68, 88), dmg, elem, 30, true, position.x - face * 20); game.launch(300)
			elif bit and t > 0.46 and hits.is_empty(): hits.append(null); game.shake(9); game.sfx.hit("slam", -1); game.strike(Rect2(position.x + (0 if face > 0 else -78), position.y - 40, 78, 46), dmg * 0.6, elem, 120, true, position.x); for i in 4: game.glow.jet(position + Vector2(face * (30 + i * 12), 0), Vector2(0, -1), elem, 6, 260, 0.5, 420)
		"breaker": # it picks them up and does not put them down until it breaks
			_show(int(t * 9) % 6); position.x += face * 300 * dt; position.y = lerpf(position.y, float(game.world.ground(position.x)) + 2, 1 - exp(-14 * dt))
			for f in game.foes: if not f.nap and f.state not in ["dead", "in"] and not f.cfg.has("boss") and (f.position.x - position.x) * face > -30 * size and (f.position.x - position.x) * face < 62 * size and f.position.y > position.y - 110 * size: f.position.x = clampf(position.x + face * 50 * size, game.left + 12, game.right - 12); f.vel.y = minf(f.vel.y, -40)
			_through(54 * size, 90 * size, 200); if randf() < dt * 60: game.glow.jet(position + Vector2(randf_range(-50, 50) * size, 0), Vector2(-face * 0.4, -1), elem, 2, 190, 0.4, 420)
			if t > life - 0.12 and not bit: bit = true; game.shake(9); game.sfx.hit("splash", 3, 0.7); for i in range(-3, 4): game.glow.jet(position + Vector2(i * 14, 0), Vector2(i * 0.15, -1), elem, 7, 300, 0.2, 420)
		"hedge": # nothing gets by
			_show(mini(2, int(t * 14)) if t < 0.3 else 2 + int(t * 3) % 4 if t < life - 0.3 else maxi(0, int((life - t) * 8)))
			for s in game.shots.duplicate(): if not s.mine and absf(s.p.x - position.x) < 24 and s.p.y > position.y - 84: game.shots.erase(s); game.glow.burst(s.p, elem, 10, 110)
			for f in game.foes.duplicate():
				if f.nap or f.state in ["dead", "in"] or absf(f.position.x - position.x) > 26 or f.position.y < position.y - 74: continue
				if not f.cfg.has("boss"): f.position.x += face * 120 * dt
				if beat <= 0: game.hurt(f, dmg, elem, 60, false, position.x - face * 10)
			if beat <= 0: beat = 0.45
		"spark": # a small loose piece of her that stays close, and bites
			var hp_ := game.hero.position + Vector2(cos(t * 2.4) * 40, -64 + sin(t * 3.7) * 12); position = position.lerp(hp_, 1 - exp(-6 * dt)); if randf() < dt * 14: var a := randf() * TAU; game.glow.bolt(position, position + Vector2(cos(a), sin(a)) * randf_range(10, 20), elem, 0.1)
			if beat <= 0: var q := _foe(230.0); beat = 0.62; if q != null: game.glow.bolt(position, q.mid, elem, 0.24); game.glow.burst(q.mid, elem, 8, 180, 20, 3, 0.35); game.sfx.hit("zap", -8, 1.3); game.hurt(q, dmg, elem, 20, false, position.x)
		"storm": # a whirl of blades that walks
			position.x += face * 96 * dt; position.y = lerpf(position.y, float(game.world.ground(position.x)), 1 - exp(-12 * dt)); game.sfx.rush(Elements.FAMILY[elem]) if t < life - 0.2 else game.sfx.rush("")
			for f in game.foes: if not f.nap and f.state not in ["dead", "in"] and not f.cfg.has("boss") and absf(f.position.x - position.x) < 78 and f.position.y > position.y - 130: f.position.x = move_toward(f.position.x, position.x, dt * (70 if f.cfg.has("heavy") else 150))
			if beat <= 0: beat = 0.2; game.strike(Rect2(position.x - 40, position.y - 112, 80, 116), dmg, elem, 0, false, position.x); game.launch(90)
		"embers":
			position = position.lerp(game.hero.mid, 1 - exp(-16 * dt))
			for i in 5:
				var p := _orbit(i); for s in game.shots.duplicate(): if not s.mine and s.p.distance_to(p) < 20: game.shots.erase(s); game.glow.burst(s.p, elem, 14, 150); game.sfx.hit("fire", -8, 1.5)
				if beat <= 0: for f in game.foes.duplicate(): if not f.nap and f.state not in ["dead", "in"] and absf(f.position.x - p.x) < f.cfg.h * 0.26 + 11 and p.y > f.position.y - f.cfg.h - 8 and p.y < f.position.y + 8: game.strike(Rect2(p - Vector2(12, 12), Vector2(24, 24)), dmg, elem, 50, false, position.x); break
			if beat <= 0: beat = 0.24
		"bubble":
			position = game.hero.mid; if game.hero.shield <= 0 or game.hero.team[game.hero.now].id != "maren": done = true; game.hero.shield = 0; _leave()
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
		"bird", "blue", "falcon":
			_show(int(t * 11) % 6); var h := game.hero
			if dive <= 0:
				var home := h.position + Vector2(cos(t * 2.1) * 54, -112 + sin(t * 4.2) * 9); var was := position; position = position.lerp(home, 1 - exp(-5 * dt)); if absf(position.x - was.x) > 0.3: face = 1 if position.x > was.x else -1
				rotation = 0; target = _foe(250) if beat <= 0 else null; if target: dive = 0.42; from = position; bit = false; game.sfx.hit("dash", -7, 1.4)
			else:
				dive -= dt; if not is_instance_valid(target) or target.state == "dead": dive = 0; beat = 0.3; return
				var u := 1 - dive / 0.42; var to: Vector2 = target.mid; face = 1 if to.x > from.x else -1; position = from.lerp(to, minf(1, u * u * 1.5)); rotation = (to - from).angle() if face > 0 else (from - to).angle()
				if not bit and u > 0.74: bit = true; game.strike(Rect2(to - Vector2(16, 16), Vector2(32, 32)), dmg, elem, 60, false, from.x); game.glow.ring(to, 30, elem, 0.3); game.sfx.hit("fire" if kind != "falcon" else "gust", -7, 1.3)
				if dive <= 0: beat = 0.75
			if randf() < dt * 40: game.glow.burst(position - Vector2(face * 24, 0), elem, 1, 30, -10, 3, 0.5, 40)
		"manta":
			_show(int(t * 7) % 6); var h := game.hero; target = _foe(260); var goal := h.position + Vector2(cos(t * 1.6) * 70, -70 + sin(t * 2.3) * 12); if target and beat <= 0: goal = target.mid + Vector2(face * 60, 0); if position.distance_to(target.mid) < 34: beat = 0.85; game.strike(Rect2(target.mid - Vector2(20, 18), Vector2(40, 36)), dmg, elem, 90, false, position.x - face * 20); game.sfx.hit("splash", -8, 1.4)
			var v := (goal - position).limit_length(230 if beat <= 0 else 120); position += v * minf(1, dt * 4.5) if v.length() < 120 else v * dt; if absf(v.x) > 14: face = 1 if v.x > 0 else -1
			rotation = clampf(v.y / 400.0, -0.4, 0.4) * face
			for s in game.shots.duplicate(): if not s.mine and s.p.distance_to(position) < 40: game.shots.erase(s); game.glow.burst(s.p, elem, 12, 130); game.sfx.hit("splash", -10, 1.6) # it swallows what is thrown at you
		"sapling":
			_show(4 if beat < 0.16 else 5 if beat > 0.86 else int(t * 5) % 4); var h := game.hero; target = _foe(270); if target: face = 1 if target.position.x > position.x else -1
			scale.y = size * minf(1, t * 5) * minf(1, (life - t) * 4)
			if beat <= 0:
				if target == null: beat = 0.3
				else: beat = 1.0; var at := position + Vector2(face * 14, -32); game.shoot({"p": at, "v": (target.mid - at).normalized() * 330, "elem": elem, "dmg": dmg, "mine": true, "r": 7, "push": 60, "life": 1.1}); game.sfx.hit("leaf", -6, 1.4)
			if h.position.distance_to(position) < 90: # its shade does you good
				var me: Dictionary = h.team[h.now]; me.hp = minf(me.max, me.hp + dt * me.max * 0.022); if randf() < dt * 6: game.glow.burst(h.mid, Color("f4b4c4"), 1, 20, 30, 3, 0.8, -20)

## It goes through everything once.
func _through(wide: float, tall: float, push: float) -> void:
	for f in game.foes.duplicate(): if f not in hits and not f.nap and f.state not in ["dead", "in"] and absf(f.position.x - position.x - face * 24) < wide and absf(f.mid.y - position.y) < tall + f.cfg.h * 0.3: hits.append(f); game.strike(Rect2(f.position.x - 4, f.position.y - 20, 8, 20), dmg, elem, push, true, position.x)

func _orbit(i: int) -> Vector2: var a := t * 3.6 + TAU * i / 5; return position + Vector2(cos(a) * 46, sin(a) * 17 + 6 * sin(t * 2 + i))
func _draw() -> void:
	if row >= 0: return
	var S := Fx.sheet("shots"); var C: Array = Elements.COLORS[elem]; var r_ := Hud.SHOTS.find(elem) * 28; var fade := minf(1, minf(t * 4, (LIFE[kind] - t) * 3))
	match kind:
		"storm":
			for i in 44: # blades going round, faster and wider the higher they are
				var u := fmod(i * 0.618 + t * 0.35, 1.0); var a := t * (9 + 3 * u) + i * 2.4; var R := (10 + 34 * pow(u, 0.8)) * fade; var p := Vector2(cos(a) * R, -u * 112 + sin(a) * R * 0.2); var back := sin(a) < 0; draw_set_transform(p.round(), 0.3 * sin(a), Vector2(-signf(sin(a)) * (0.5 + 0.4 * u), 0.5 + 0.4 * u)); draw_texture_rect_region(S, Rect2(-24, -14, 48, 28), Rect2((i + int(t * 16)) % 4 * 48, r_, 48, 28), Color(0.55, 0.55, 0.6, fade) if back else Color(1, 1, 1, fade))
			draw_set_transform(Vector2.ZERO)
			for i in 9: var u := i / 9.0; var R := (12 + 34 * u) * fade; var a := t * 12 + i; draw_arc(Vector2(0, -u * 110), R, a, a + 2.2, 10, Color(C[3], 0.35 * fade), 1)
		"spark": var z := 7.0 + 1.6 * sin(t * 30); draw_texture_rect(Game.haze, Rect2(-26, -26, 52, 52), false, Color(C[2], 0.5 * fade)); draw_circle(Vector2.ZERO, z + 2, C[1]); draw_circle(Vector2.ZERO, z, C[2]); draw_circle(Vector2.ZERO, z * 0.55, C[3])
		"embers":
			for i in 5: var a := t * 3.6 + TAU * i / 5; var p := _orbit(i) - position; draw_set_transform(p.round(), Vector2(-sin(a) * 46, cos(a) * 17).angle(), Vector2.ONE * (0.52 + 0.1 * sin(a)) * fade); draw_texture_rect_region(S, Rect2(-34, -14, 48, 28), Rect2((int(t * 14) + i) % 4 * 48, r_, 48, 28), Color(1, 1, 1, 1) if sin(a) > 0 else Color(0.7, 0.62, 0.7))
			draw_set_transform(Vector2.ZERO)
		"bubble":
			var R: float = (game.hero.kit.tall * 0.62 + 2 * sin(t * 5)) * minf(1, t * 5); var k: float = clampf(game.hero.shield / 40.0, 0.25, 1); draw_circle(Vector2.ZERO, R, Color(C[1], 0.16)); for i in 40: var a := TAU * i / 40; var w := 1.0 + 1.6 * absf(sin(a * 2 + t * 3)); draw_rect(Rect2((Vector2(cos(a), sin(a)) * R).round() - Vector2(w, w) / 2, Vector2(w, w)), Color(C[3] if sin(a + 0.8) < -0.4 else C[2], 0.5 + 0.5 * k))
			draw_arc(Vector2.ZERO, R - 5, -2.6, -1.7, 9, C[3], 3); draw_arc(Vector2.ZERO, R - 5, 0.4, 0.8, 5, Color(C[3], 0.6), 2)

func _leave() -> void:
	if kind == "storm": game.sfx.rush("")
	if kind == "bubble": # it was holding a great deal
		game.glow.ring(position, 90, elem, 0.5); game.glow.burst(position, elem, 50, 300, 40, 5, 0.7); game.sfx.hit("splash", 3); game.lens.wave(position, 150, 6, 0.5); game.shake(7); game.strike(Rect2(position.x - 86, position.y - 70, 172, 120), dmg, elem, 240, true, position.x); game.hero.shield = 0; return
	if kind in ["bird", "blue", "falcon", "manta"]: game.glow.burst(position, elem, 30, 150, 20, 4, 0.7)
	elif kind not in ["serpent", "wyrm", "lion", "breaker", "embers", "storm"]: game.lit.burst(position, Color("6b6a5e"), 8, 60, 30, 3, 0.4)
