class_name Zip
extends Node2D
## What a hero is for the length of a dash: not somebody running, but the element itself, going from here to there. Nothing can touch it.
## fire: a comet. water: a swell. grass: under the ground. wind: torn into strips. volt: one stroke of lightning. dark: his own shadow, along the floor.
const STEP := {"fire": {"len": 0.20, "v": 700.0}, "water": {"len": 0.25, "v": 580.0}, "grass": {"len": 0.26, "v": 560.0}, "wind": {"len": 0.18, "v": 780.0}, "volt": {"len": 0.13, "v": 1120.0}, "dark": {"len": 0.27, "v": 540.0}}
var game: Game
var from := Vector2.ZERO
var pts := []          ## where the lightning broke
var on := false

func _ready() -> void: var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m; z_index = 3
func start() -> void:
	var h := game.hero; var g := game.glow; var f := h.spr.face; from = h.position; pts = [h.mid]; on = true; g.ghost(h.spr, h.elem)
	match h.kin:
		"fire": g.jet(h.mid, Vector2(-f, 0), h.elem, 18, 260, 0.5, -20); g.pillar(h.position, h.elem, 0.3, 12)
		"water": g.jet(h.position + Vector2(0, -6), Vector2(-f * 0.4, -1), h.elem, 16, 220, 0.5, 420)
		"grass": g.burst(h.position, h.elem, 14, 120, 80, 3, 0.7, 200)
		"wind": g.jet(h.mid, Vector2(-f, 0), h.elem, 16, 330, 0.7, 0)
		"volt": g.burst(h.mid, h.elem, 10, 200, 0, 2, 0.25)
		"dark": g.burst(h.position + Vector2(0, -10), h.elem, 12, 70, 20, 4, 0.6, -20)
func step() -> void:
	var h := game.hero; var g := game.glow; var f := h.spr.face; queue_redraw()
	match h.kin:
		"fire": g.jet(h.mid + Vector2(-f * 14, 0), Vector2(-f, -0.1), h.elem, 3, 200, 0.4, -40); if h.ground and randf() < 0.5: g.pillar(h.position, h.elem, 0.3, 6)
		"water": g.jet(h.position + Vector2(f * 14, -12), Vector2(-f * 0.5, -1), h.elem, 3, 200, 0.5, 460)
		"grass": if randf() < 0.6: g.spikes(Vector2(h.position.x - f * 10, game.floor_at(h.position.x, h.position.y - 6)), h.elem, 20, 0.5, 6)
		"wind": g.jet(h.mid + Vector2(0, randf_range(-24, 24)), Vector2(-f, 0), h.elem, 2, 260, 0.2, 0)
		"volt": if absf(h.mid.x - pts[-1].x) > 34: pts.append(h.mid + Vector2(0, (-1 if pts.size() % 2 else 1) * randf_range(9, 20)))
		"dark": pass
func stop() -> void:
	if not on: return
	on = false; queue_redraw(); var h := game.hero; var g := game.glow; var f := h.spr.face
	match h.kin:
		"fire": g.burst(h.mid, h.elem, 18, 220, 30, 4, 0.4, -30); g.ring(h.mid, 24, h.elem, 0.22)
		"water": g.jet(h.position, Vector2(f * 0.5, -1), h.elem, 16, 240, 0.6, 460)
		"grass": g.burst(h.position + Vector2(0, -14), h.elem, 18, 140, 90, 4, 0.8, 120); g.spikes(h.position, h.elem, 30, 0.5, 8)
		"wind": g.jet(h.mid, Vector2(f, -0.2), h.elem, 10, 240, 0.9, 0)
		"volt": pts.append(h.mid); for i in pts.size() - 1: g.bolt(pts[i], pts[i + 1], h.elem, 0.24)
		"dark": g.burst(h.position, h.elem, 14, 80, 70, 4, 0.6, -10)
func _col(x: float, y: float, h: float, c: Color) -> void: draw_rect(Rect2(roundf(x / 2) * 2, roundf(y / 2) * 2, 2, maxf(2, roundf(h / 2) * 2)), c)
func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())
func _draw() -> void:
	if not on: return
	var h := game.hero; var C: Array = Elements.COLORS[h.elem]; var f := h.spr.face; var t := game.clock; var p := h.position; var m := h.mid
	match h.kin:
		"fire": # a head, and everything it was streaming off it
			var n := floorf(t * 30); for i in range(-7, 44): # in columns, each torn off where it likes
				var u := maxf(0, i) / 44.0; var x := m.x + f * (12 - i * 2) - (2 if f < 0 else 0); var w := (17.0 * pow(1 - u, 0.6) if i > 0 else 17.0 * sqrt(1 - pow(i / 7.5, 2))) * (0.72 + 0.5 * Aura.h(i * 1.7 + n)); var y := m.y + sin(i * 0.3 - t * 40) * 5 * u
				_col(x, y - w - 2, w * 2 + 4, C[0]); _col(x, y - w, w * 2, C[1]); if u < 0.72: _col(x, y - w * 0.66, w * 1.32, C[2])
				if u < 0.42: _col(x, y - w * 0.36, w * 0.72, C[3]); if u < 0.16: _col(x, y - w * 0.16, w * 0.32, Color.WHITE)
				if i > 6 and i % 4 == int(n) % 4: _col(x, y - w - 7 - 5 * Aura.h(i + n), 5, C[2]); _col(x, y + w + 3 + 5 * Aura.h(i + n + 3), 4, C[1])
		"water": # low, and going over at the front of itself; dark under, torn white along the top
			var n := floorf(t * 24); for i in range(-30, 19):
				var u := i / 18.0 if i > 0 else i / 30.0; var hh := (33.0 * pow(maxf(0, 1 - u * u), 0.55 if i > 0 else 1.5) + 4 * Aura.h(floorf(i / 2.0) * 1.3 + n)); if hh < 3: continue
				var x := p.x + f * i * 2 - (2 if f < 0 else 0); _col(x, p.y - hh - 2, hh + 2, C[0]); _col(x, p.y - hh, hh * 0.86, C[1]); var b := fposmod(i * 2.2 + t * 90, 22.0) / 22.0; _col(x, p.y - hh * (0.2 + 0.62 * b), 3, C[2]); if i % 3: _col(x, p.y - hh * (0.1 + 0.5 * fposmod(b + 0.45, 1.0)), 2, C[2])
				_col(x, p.y - hh, 3 + 4 * Aura.h(i + n), C[3]); if i % 3 == 0: _col(x, p.y - hh - 4 - 6 * Aura.h(i * 2.1 + n), 3, C[3])
			for i in 11: var a := lerpf(-2.7, 1.0, i / 10.0); var z := 7.0 - i * 0.45; draw_rect(Rect2(((p + Vector2(f * (27 + 11 * cos(a)), -25 + 10 * sin(a))) / 2).round() * 2, Vector2(z, z)), C[3] if i % 3 else C[2])
		"grass": # the ground lifts, and something is going along under it
			var y := game.floor_at(p.x, p.y - 6); for i in range(-17, 18): var hh := 15.0 * cos(i / 18.0 * PI / 2) + 2 * sin(i * 1.7 + floorf(t * 24)); var x := p.x + i * 2; draw_rect(Rect2(Vector2(x, y - hh).round(), Vector2(2, hh + 3)), Color("4a3a28") if i % 5 else Color("6b5438")); draw_rect(Rect2(Vector2(x, y - hh).round(), Vector2(2, 3)), C[1 + absi(i) % 2])
			for i in 5: var x := p.x + (i - 2) * 11 - f * 4; _tri(Vector2(x - 4, y - 10), Vector2(x - f * 9, y - 28 + 3 * absf(i - 2)), Vector2(x + 4, y - 10), C[2 if i % 2 else 1])
		"wind": # long strips of him
			for i in 9: var y := m.y - 30 + i * 7.5; var L := 40 + 46 * Aura.h(i + floorf(t * 30)); var o := 18 * Aura.h(i * 3.3 + floorf(t * 30)); for q in int(L / 4): var u := q * 4 / L; draw_rect(Rect2(Vector2(m.x + f * (20 - o - q * 4), y + 3 * sin(q * 0.5 + i + t * 30)).round(), Vector2(4, 3 if u < 0.4 and i % 2 else 2 if u < 0.7 else 1)), Color(C[3 if i % 2 else 2], 1 - u * 0.8))
		"volt": # one line, broken in a few places, and she is the end of it
			var P := pts + [m]; for w in [[7.0, C[1]], [4.0, C[2]], [2.0, Color.WHITE]]: for i in P.size() - 1: draw_line(P[i], P[i + 1], w[1], w[0]); draw_circle(P[i], w[0] * 0.5, w[1])
			for i in 8: var a := i * TAU / 8 + floorf(t * 40); var r := 9 + 15 * Aura.h(i + floorf(t * 40)); draw_line(m, m + Vector2(cos(a), sin(a)) * r, C[2] if i % 2 else Color.WHITE, 2)
		"dark": # flat on the floor, with the hands of it out in front
			var y := game.floor_at(p.x, p.y - 6) if h.ground else p.y; for i in range(-19, 20): var hh := 5.0 * cos(i / 20.0 * PI / 2); draw_rect(Rect2(Vector2(p.x + i * 2, y - hh).round(), Vector2(2, hh * 2)), C[0]); draw_rect(Rect2(Vector2(p.x + i * 2, y - hh).round(), Vector2(2, 1)), C[2])
			for s in 3: var b := Vector2(p.x + f * (6 + s * 12), y - 2); var e := b + Vector2(f * (14 + 3 * sin(t * 30 + s)), -20 + s * 5 + 3 * sin(t * 24 + s * 2)); draw_line(b, e, C[0], 6); draw_line(b, e, C[1], 3); for q in 4: var a := (-0.9 + q * 0.42) * f + (0.0 if f > 0 else PI); draw_line(e, e + Vector2(cos(a), sin(a)) * 9, C[1], 2)
