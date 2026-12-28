class_name Ordeal
extends Node2D
## Nothing worth having lies about for free. Whatever an element keeps is sealed, and opens for its own hero by the one thing that
## hero should be good at. Fire: keep hitting. Water: reach everything in time. Grass: hold the ground. Wind: be quick in the air.
## A great find (big) asks for more of it, and then sends its keeper.
const SAY := {
	"fire": ["KEEP IT LIT", "Every blow feeds it. Do not let it go out"], "water": ["BREAK THE ICE", "Shatter every shard before it closes"],
	"grass": ["GUARD THE SHOOT", "Let nothing get near it"], "wind": ["CATCH THE FEATHER", "Reach each one before it is gone"], "keeper": ["ITS KEEPER", "Bring it down, and it opens"]}
const WIDE := 290.0       ## how far either way you may go
const PAY := 9            ## what a small one holds, before the multiplier
## The numbers of each, from how strong you are: secs it lasts, how fast it slips away, how many there are.
static func terms(e: String, big: bool, level: int) -> Dictionary:
	var hard := clampf((level - 1) / 14.0, 0, 1)
	match e:
		"fire": return {"secs": 20.0 if big else 12.0, "fade": lerpf(0.10, 0.15, hard) + (0.015 if big else 0.0), "feed": 0.055, "foes": 3 + int(big)}
		"water": return {"n": 6 if big else 4, "secs": (19.0 if big else 14.0) - 2.5 * hard, "hp": 3 if big else 2, "foes": 2 + int(big)}
		"grass": return {"secs": 22.0 if big else 14.0, "gnaw": lerpf(0.09, 0.15, hard), "foes": 3 + int(big) + int(hard > 0.5)}
	return {"n": 9 if big else 6, "secs": (3.4 if big else 4.0) - 0.5 * hard, "foes": 1 + int(big)}

var game: Game
var elem := "fire"
var big := false
var at := Vector2.ZERO
var level := 1
var key := {}            ## what it seals: {e, i} for a great one, {q} for a small one
var P := {}
var t := 0.0
var left_ := 0.0         ## time
var life := 0.65         ## the flame, or the shoot, 0..1
var shards := []         ## {x, hp, jolt}
var marks := []          ## where the feather will be
var stage_ := "run"      ## run, keeper, won, lost
var keeper: Foe = null
var spawn_t := 0.4
var beat := 0.0

func begin(g: Game, e: String, p: Vector2, b: bool, k: Dictionary) -> Ordeal:
	game = g; elem = e; at = p; big = b; key = k; level = maxi(1, mini(Save.run.level, g.world.foe_level(p.x) + int(b))); P = terms(e, b, Save.run.level); left_ = P.secs; z_index = 1
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m; g.stage.add_child(self)
	if e == "water": for i in P.n: var x: float = p.x + (i - (P.n - 1) / 2.0) * (WIDE * 1.7 / P.n) + randf_range(-10, 10); shards.append({"x": x, "hp": P.hp, "jolt": -9.0})
	if e == "wind":
		var high := 150.0 if g.mods.soar > 0 else 92.0; var x := p.x
		for i in P.n: x = clampf(x + randf_range(90, 170) * (1 if randf() < 0.5 else -1), p.x - WIDE + 50, p.x + WIDE - 50); marks.append(Vector2(x, g.world.ground(x) - randf_range(34, high)))
	return self

func say() -> Array: return SAY["keeper" if stage_ == "keeper" else elem]
## 0..1 for the bar, and what is counted.
func how() -> float: return clampf(keeper.hp / keeper.top, 0, 1) if stage_ == "keeper" and is_instance_valid(keeper) else life if elem in ["fire", "grass"] else left_ / P.secs
func count() -> String:
	if stage_ == "keeper": return ""
	return "%d" % ceili(left_) if elem in ["fire", "grass"] else "%d left" % (shards.size() if elem == "water" else marks.size())

## Blows landed on foes, and where they fell.
func landed(n: int) -> void: if elem == "fire" and stage_ == "run": life = minf(1, life + P.feed * minf(2, n)); beat = 1.0
func struck(box: Rect2) -> void:
	if elem != "water" or stage_ != "run": return
	for s in shards.duplicate():
		var y := float(game.world.ground(s.x)); if game.clock - s.jolt < 0.14 or not box.intersects(Rect2(s.x - 15, y - 48, 30, 50)): continue
		s.jolt = game.clock; s.hp -= 1; game.sfx.hit("crack", -5, 1.3 - 0.15 * s.hp); game.glow.burst(Vector2(s.x, y - 26), "water", 10, 170, 40, 4, 0.5); game.stop(0.03)
		if s.hp <= 0: shards.erase(s); game.shake(5); game.sfx.hit("crystal", -4, 1.2); game.glow.burst(Vector2(s.x, y - 26), "water", 24, 260, 90, 5, 0.7)

func tick(dt: float) -> void:
	t += dt; beat = maxf(0, beat - dt * 4); var h := game.hero; queue_redraw()
	if h.state == "down": stage_ = "lost"
	if stage_ == "keeper":
		if not is_instance_valid(keeper) or keeper.state == "dead": stage_ = "won"
		return
	if stage_ != "run": return
	left_ -= dt; spawn_t -= dt
	var live := game.foes.filter(func(f): return f.state != "dead").size()
	if spawn_t <= 0 and live < P.foes and (elem in ["fire", "grass"] or left_ > 2.0):
		spawn_t = 0.9; var side := 1.0 if randf() < 0.5 else -1.0; var f := game.spawn(["imp", "imp", "toad"][randi() % 3] if elem != "wind" else "moth", "grass" if elem == "fire" else "fire" if elem == "water" else "water" if elem == "grass" else Elements.BASE.pick_random(), at.x + side * randf_range(200, WIDE - 20), level)
		if elem in ["fire", "grass"]: f.top *= 0.62; f.hp = f.top # many, and none of them for long
		if elem == "grass": f.lure = at.x
	match elem:
		"fire":
			life -= P.fade * dt; if life <= 0: stage_ = "lost"
			elif left_ <= 0: _next()
		"water":
			if shards.is_empty(): _next()
			elif left_ <= 0: stage_ = "lost"
		"grass":
			for f in game.foes: if f.state not in ["dead", "in"] and f.held <= 0 and absf(f.position.x - at.x) < 40: life -= P.gnaw * dt; beat = 1.0
			if life <= 0: stage_ = "lost"
			elif left_ <= 0: _next()
		"wind":
			if marks.size() and marks[0].distance_to(h.mid) < 34: game.sfx.hit("pick", -2, 1.0 + 0.07 * (P.n - marks.size())); game.glow.burst(marks[0], "wind", 18, 200, 30, 4, 0.5); marks.pop_front(); left_ = P.secs
			if marks.is_empty(): _next()
			elif left_ <= 0: stage_ = "lost"

## Done, or, for the great ones, only half done.
func _next() -> void:
	for f in game.foes.duplicate(): if f.state != "dead": f.die(signf(f.position.x - at.x))
	if not big: stage_ = "won"; return
	stage_ = "keeper"; var who: String = ["brute", "shell", "brute"][randi() % 3] if level > 2 else "brute"; var el := {"fire": "grass", "water": "fire", "grass": "water", "wind": "fire"}[elem] as String
	keeper = game.spawn(who, el, clampf(game.hero.position.x + (170 if game.hero.position.x < at.x else -170), at.x - WIDE + 30, at.x + WIDE - 30), level + 1); keeper.embolden(2.4 if who == "brute" else 3.4); keeper.name_ = "keeper"; game.sfx.hit("roar", 2, 1.1); game.shake(10); game.lens.shock(2); game.blaze(keeper.mid, elem, 1.8); game.hud.shout("ITS KEEPER", elem)

func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())
func _draw() -> void:
	if game == null: return
	var C: Array = Elements.COLORS[elem]
	for s in [-1, 1]: # the edges of it
		var x: float = at.x + s * WIDE; var y := float(game.world.ground(x)); for i in 12: draw_rect(Rect2(x - 1, y - i * 12 - 10 - fmod(t * 14, 12), 3, 7), Color(C[2], 0.5 * (1 - i / 12.0)))
	if stage_ != "run": return
	var g := Vector2(at.x, game.world.ground(at.x))
	match elem:
		"fire": # a small fire, as tall as it is healthy
			var H := 12 + 46 * life; for i in 9: var x := (i - 4) * 4.4; var k := (1 - absf(i - 4) / 5.0) * (0.75 + 0.25 * sin(t * 13 + i * 2.1)); for l in 3: var hh: float = H * k * [1.0, 0.68, 0.36][l]; _tri(g + Vector2(x - 4 + l, 2), g + Vector2(x + 2 * sin(t * 9 + i), -hh), g + Vector2(x + 4 - l, 2), C[1 + l])
			if beat > 0: draw_arc(g + Vector2(0, -16), 26 + 18 * (1 - beat), 0, TAU, 24, Color(C[3], beat), 2)
		"water":
			for s in shards: var y := float(game.world.ground(s.x)); var sh := maxf(0, 1 - (game.clock - s.jolt) * 6) * sin(t * 90) * 3; draw_texture_rect(Game.haze, Rect2(s.x - 34, y - 56, 68, 68), false, Color(C[2], 0.3)); draw_texture_rect_region(Spoils.holds, Rect2((Vector2(s.x - 36 + sh, y - 57)).round(), Vector2(72, 60)), Rect2(0, 60, 72, 60), Color.WHITE if s.hp >= P.hp else Color(1.25, 0.85, 0.85))
		"grass":
			var w := 1.5 * sin(t * 2) + (3 * sin(t * 60) if beat > 0.8 else 0.0); draw_texture_rect(Game.haze, Rect2(g + Vector2(-44, -60), Vector2(88, 80)), false, Color(C[2] if beat < 0.5 else Tells.RED, 0.4)); draw_line(g, g + Vector2(w, -26), C[1], 3); draw_line(g + Vector2(1, 0), g + Vector2(w + 1, -26), C[2], 1)
			for s in [-1, 1]: _tri(g + Vector2(w * 0.5, -12), g + Vector2(s * 15 + w, -21), g + Vector2(w * 0.5, -17), C[2] if s > 0 else C[1])
			draw_texture_rect_region(Spoils.pics, Rect2((g + Vector2(w - 20, -54)).round(), Vector2(40, 40)), Rect2(int(t * 6) % 6 * 40, 80, 40, 40), Color(1, lerpf(0.5, 1, life), lerpf(0.5, 1, life)))
			draw_rect(Rect2(g.x - 41, g.y - 1, 82, 2), Color(C[2], 0.5))
		"wind":
			for i in mini(3, marks.size()):
				var p: Vector2 = marks[i] + Vector2(0, 2 * sin(t * 4 + i)); var a: float = [1.0, 0.4, 0.18][i]
				if i == 0: draw_texture_rect(Game.haze, Rect2(p - Vector2(46, 46), Vector2(92, 92)), false, Color(C[2], 0.55)); draw_arc(p, 30, -PI / 2, -PI / 2 + TAU * clampf(left_ / P.secs, 0, 1), 28, C[3] if left_ > 1.2 else Tells.RED, 2)
				draw_texture_rect_region(Spoils.pics, Rect2((p - Vector2(20, 22)).round(), Vector2(40, 40)), Rect2(int(t * 8) % 6 * 40, 120, 40, 40), Color(1, 1, 1, a))
			if marks.size(): var a: Vector2 = game.hero.mid; var b: Vector2 = marks[0]; for i in 9: var u := fmod(i / 9.0 + t * 0.8, 1.0); draw_rect(Rect2(a.lerp(b, u).round(), Vector2(2, 2)), Color(C[3], 0.5 * u))
