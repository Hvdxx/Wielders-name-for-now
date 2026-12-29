class_name Soil
extends Node2D
## Ground that has been burnt, flooded, swept or grown over (Game.patches, World.wild), each strip of it at the height the land has there. It lies in the
## world, under everyone's feet and under anything written on the screen.
var game: Game
func _process(_dt: float) -> void: queue_redraw()
func _draw() -> void:
	if game == null: return
	var o := Vector2.ZERO
	for p in game.patches + game.world.wild: if p.t > 0 and absf(p.p.x - game.cam.x - 320) < 360: _ground(p, o, Elements.color(Game.of_(p.kind), 2))

func _ground(p: Dictionary, o: Vector2, c: Color) -> void:
	if p.has("deep"): _deep(p, o); return
	for i in int(p.r * 2 / 4.0):
		var x: float = p.p.x - p.r + i * 4 + (i * 7 % 3); var y: float = game.floor_at(x, p.p.y - 30); if absf(y - p.p.y) > 26: continue
		var h := 1.0 + absf(sin(i * 2.3 + game.clock * (9 if p.kind == "burning" else 2))) * (3 if p.kind != "wet" else 1); draw_rect(Rect2(x + o.x, y + o.y - h + 1, 2 if p.kind != "wet" else 3, h), Color(c, minf(0.75, p.t)))

func _deep(p: Dictionary, o: Vector2) -> void:
	var C: Array = Elements.COLORS[p.deep]; var t := game.clock; var k := minf(1, p.t)
	for i in int(p.r * 2 / 3.0):
		var x: float = roundf(p.p.x - p.r + i * 3); var y: float = game.floor_at(x, p.p.y - 30); if absf(y - p.p.y) > 30: continue
		var u: float = 1 - absf(x - p.p.x) / p.r; var X := x + o.x; var Y := y + o.y; var n := Aura.h(x * 0.37); var d := (3 + 9 * n) * minf(1, u * 2.4) * k
		match p.kind:
			"burning": # burnt black, and still glowing in the cracks
				draw_rect(Rect2(X, Y - 1, 3, d + 2), Color(0.03, 0.02, 0.05, 0.86)); if n > 0.62: draw_rect(Rect2(X, Y + 1, 2, d * 0.7), Color(C[1], (0.5 + 0.5 * sin(t * 5 + x)) * k))
				var h: float = (2 + 11 * n) * u * (0.5 + 0.5 * absf(sin(t * 9 + x * 0.7))) * k; draw_rect(Rect2(X, Y - h, 3, h), Color(C[1], 0.8)); draw_rect(Rect2(X, Y - h * 0.55, 2, h * 0.55), C[2]); if h > 7: draw_rect(Rect2(X, Y - h * 0.25, 1, h * 0.25), C[3])
			"wet": # a sheet of deep water, lit from under
				var w := sin(x * 0.16 + t * 3.2) * 1.4; var h := (5 * minf(1, u * 3) + w) * k; draw_rect(Rect2(X, Y - h, 3, h + 3), Color(C[0], 0.8)); draw_rect(Rect2(X, Y - h, 3, h * 0.6), Color(C[1], 0.8)); draw_rect(Rect2(X, Y - h, 3, 1), C[3] if n > 0.4 else C[2]); if n > 0.86: draw_rect(Rect2(X, Y - h - 4 - 14 * fmod(t * 0.7 + n * 9, 1.0), 2, 2), C[2])
			"swept": # nothing on it will lie still
				var q := fmod(t * 1.3 + n * 7, 1.0); var a := t * 7 + x * 0.21; draw_rect(Rect2(X, Y - 1, 3, 2), Color(C[1], 0.7)); draw_rect(Rect2(X + cos(a) * 5, Y - 2 - q * 24 * u * k, 4, 1), Color(C[3 if i % 3 else 2], (1 - q) * k)); if n > 0.8: draw_rect(Rect2(X + cos(a) * 9, Y - 6 - 6 * sin(a), 5, 2), C[2])
			"shocked": # it runs about in the ground looking for a way out
				draw_rect(Rect2(X, Y - 1, 3, 3), Color(C[0], 0.8 * k)); var z := floorf(t * 12); var a := Aura.h(floorf(x / 9) + z); if a > 0.55: var y0 := Y - 2 - 9 * Aura.h(x + z) * u; draw_rect(Rect2(X, y0, 3, 2), C[2]); draw_rect(Rect2(X + 1, y0, 1, 2), C[3])
			"cursed": # the light does not reach it
				draw_rect(Rect2(X, Y - 2, 3, d + 4), Color(0.03, 0.01, 0.07, 0.92 * k)); var h := (4 + 12 * n) * u * (0.6 + 0.4 * sin(t * 2.4 + x * 0.3)) * k; draw_rect(Rect2(X, Y - h, 3, h), Color(C[0], 0.85)); draw_rect(Rect2(X + 1, Y - h, 1, h * 0.6), C[1]); if n > 0.84: draw_rect(Rect2(X, Y - h - 3 - 10 * fmod(t * 0.4 + n * 7, 1.0), 2, 2), C[2])
			_: # grass to the knee, and flowers in it
				var h := (3 + 8 * n) * minf(1, u * 2.4) * k; var b := roundf(sin(t * 1.6 + x * 0.12) * 1.6); draw_rect(Rect2(X, Y - h, 2, h + 1), Color("4c5a30") if i % 2 else Color("76803a")); draw_rect(Rect2(X + b, Y - h - 1, 2, 3), Color("a4a452")); if n > 0.72: draw_rect(Rect2(X + b - 2, Y - h - 3, 6, 3), Color("f4b4c4")); draw_rect(Rect2(X + b - 1, Y - h - 4, 4, 5), Color("ffe4e8")); draw_rect(Rect2(X + b, Y - h - 2, 2, 1), Color("ffd86a"))
