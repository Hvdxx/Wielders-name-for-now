class_name Aura
extends Node2D
## What an element does around someone who is only standing there. It gathers while they are
## still and thins out when they move; a little of it never leaves. Two of these make a pair, one
## behind the body and one in front, so things really pass round them.
var elem := "fire"
var front := false
var k := 0.0           ## 0..1: how long they have stood
var t := 0.0
var big := 1.0         ## giants are larger
var tall := 52.0
var down := true       ## whether there is ground under them

static func pair(owner_: Node, body: Node) -> Array:
	var out := []
	for i in 2: var a := Aura.new(); a.front = i == 1; var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; a.material = m; owner_.add_child(a); out.append(a)
	owner_.move_child(out[0], body.get_index()); return out

## still: standing quietly. shown: false hides it (falling, sprinting, changing).
func tick(dt: float, e: String, still: bool, shown: bool, size := 1.0, height := 52.0, grounded := true) -> void:
	down = grounded
	if e != elem: elem = e; k = 0
	t += dt; big = size; tall = height; k = move_toward(k, 1.0 if still and shown else 0.22 if shown else 0.0, dt * (0.7 if still else 2.6)); visible = k > 0.02; if visible: queue_redraw()

func _px(x: float, y: float, w: float, h: float, c: Color) -> void: draw_rect(Rect2(roundf(x), roundf(y), roundf(maxf(1, w)), roundf(maxf(1, h))), c)
func _mine(z: float) -> bool: return (z >= 0) == front
static func h(n: float) -> float: return absf(fmod(sin(n * 12.9898) * 43758.5453, 1.0)) ## the same "random" number each time

func _draw() -> void:
	var C: Array = Elements.COLORS[elem]; var s := big
	match elem:
		"fire":
			for i in 14: # a ring of low fire about her feet
				var a := TAU * i / 14 + t * 0.35; if not _mine(sin(a)): continue
				var H := (3 + 8 * h(i)) * (0.55 + 0.45 * sin(t * 9 + i * 2.6)) * k; if H < 1.2: continue
				var x := cos(a) * 19; var y := sin(a) * 3.4; _px(x - 1.5, y - H, 4, H, C[1]); _px(x - 0.5, y - H * 1.35, 2, H, C[2]); _px(x, y - H * 0.55, 1, H * 0.55, C[3])
			for i in 9: # embers wind up round her
				var q := fmod(t * 0.42 + i / 9.0, 1.0); var a := q * 7 + i * 1.7; if not _mine(sin(a)) or h(i + 3) > 0.35 + k: continue
				var z := 3.0 if q < 0.35 else 2.0 if q < 0.75 else 1.0; _px(cos(a) * (19 - q * 9), -q * (tall + 16), z, z, C[3] if q < 0.3 else C[2] if q < 0.7 else C[1])
		"water":
			for i in 2: # rings spreading on the ground
				var q := fmod(t * 0.45 + i * 0.5, 1.0); if front or not down: break
				for j in 26: var a := TAU * j / 26; _px(cos(a) * (6 + q * 24), sin(a) * (1 + q * 4), 2, 1, Color(C[2], (1 - q) * k * 0.8))
			for i in 5: var a := t * (1.1 + h(i) * 0.6) + i * 2.4; if _mine(sin(a)) and h(i + 7) < 0.3 + k: var y := -tall * (0.2 + 0.75 * h(i)) + sin(t * 2 + i) * 4; _px(cos(a) * 25, y, 3, 3, C[2]); _px(cos(a) * 25, y, 1, 1, C[3])
		"grass":
			for i in 8: # leaves that never quite land
				var a := t * (0.7 + 0.3 * h(i)) + i * 0.8; if not _mine(sin(a)) or h(i + 9) > 0.35 + k: continue
				var x := cos(a) * (20 + 8 * h(i)); var y := -tall * (0.15 + 0.95 * h(i + 2)) + sin(t * 1.7 + i * 2) * 5; var flip := sin(t * 3 + i) > 0; _px(x, y, 4 if flip else 2, 2 if flip else 3, C[2] if i % 3 else C[3]); _px(x + 1, y + 1, 2, 1, C[1])
		"azure": # it stands all round her, taller than she is, and never still
			if not front:
				for i in 25:
					var x := (i - 12) * 2.0; var u := absf(x) / 25.0; var H: float = tall * 1.12 * pow(1 - u * u, 0.62) * (0.8 + 0.2 * sin(t * 17 + i * 1.9) + 0.14 * sin(t * 29 - i * 2.7)) * k; if H < 3: continue
					var sway := sin(t * 9 + i) * 2; var low := 0.0 if down else (1 - u * u) * 11.0 - 9.0 * u - 3.0 * h(i + floorf(t * 11)) # off the ground it closes to a point under him
					_px(x + sway - 1, -H, 3, H + low, Color(C[0], 0.32)); _px(x + sway * 0.6 - 1, -H * 0.8, 3, H * 0.8 + low * 0.8, Color(C[1], 0.34)); if u < 0.6: _px(x - 1, -H * 0.5, 3, H * 0.5 + low * 0.5, Color(C[2], 0.26))
			for i in 7: # sparks that jump off her
				var n := floorf(t * 9) + i * 31; if h(n) > 0.5 or (i % 2 == 0) == front: continue
				var a := Vector2((h(n + 1) - 0.5) * 44, -tall * h(n + 2)); var P := PackedVector2Array([a]); for j in 3: P.append(P[-1] + Vector2((h(n + j * 5) - 0.5) * 16, (h(n + j * 7) - 0.5) * 16))
				draw_polyline(P, C[1], 2); draw_polyline(P, C[3], 1)
			for i in 14: var q := fmod(t * 0.9 + h(i), 1.0); if (i % 2 == 0) == front: _px((h(i + 3) - 0.5) * 46, -q * tall * 1.5, 3 - q * 2, 5 - q * 3, C[3 if q < 0.3 else 2 if q < 0.7 else 1])
			if front and down: for i in 16: var x := (i - 7.5) * 3.4; var H := (3 + 6 * h(i)) * (0.5 + 0.5 * sin(t * 13 + i * 2.6)) * k; if H > 1: _px(x, -H, 3, H, C[1]); _px(x + 1, -H * 0.6, 1, H * 0.6, C[3])
		"abyss":
			for i in 2: # the pull of deep water, turning
				var n := 40
				for j in n:
					var u := j / float(n); var a := t * (1.5 + i * 0.3) + i * 2.1 - u * 4.6; if not _mine(sin(a)): continue
					var w := (1 + (2.4 if front else 5.0) * sin(u * PI)) * minf(1, k * 1.3); var R := 34.0 - i * 5; _px(cos(a) * R - 2, -7 - i * 17 + sin(a) * 8 + sin(t + u * 5) * 4 - w / 2, 4, w, C[1]); _px(cos(a) * R - 2, -7 - i * 17 + sin(a) * 8 + sin(t + u * 5) * 4 - w / 2, 4, w * 0.3, C[2])
			for i in 14: var q := fmod(t * 0.22 + h(i), 1.0); if (i % 2 == 0) == front: var z := 2.0 + 2 * h(i + 3); draw_rect(Rect2(roundf((h(i + 4) - 0.5) * 60 + sin(t * 2 + i) * 4), roundf(-q * tall * 1.2), z, z), Color(C[2], sin(q * PI)), i % 3 == 0) # bubbles
		"elder":
			for i in 16: var q := fmod(t * 0.16 + h(i), 1.0); if (i % 2 == 0) == front: _px((h(i + 4) - 0.5) * 74 + sin(t * 1.3 + i * 2) * 12, -tall * 1.15 + q * tall * 1.15, 4 if sin(t * 4 + i) > 0 else 2, 2, Color([Color("f4b4c4"), Color("ffe4e8"), Color("d87c98")][i % 3], sin(q * PI))) # petals
		"volt", "arc": # it will not stay in her
			var n := floorf(t * (11 if elem == "volt" else 16)); var many := (1 if k > 0.5 else 0) if elem == "volt" else 3
			for i in many:
				var r := i * 17 + n; if h(r) > 0.45 + 0.3 * k or (i % 2 == 0) == front: continue
				var a := Vector2((h(r + 1) - 0.5) * 40, -tall * (0.05 + 1.05 * h(r + 2))); var P := PackedVector2Array([a]); for j in 4: P.append(P[-1] + Vector2((h(r + j * 5) - 0.5) * 20, (h(r + j * 7) - 0.5) * 20))
				draw_polyline(P, C[1], 3 if elem == "arc" else 2); draw_polyline(P, C[3], 1)
			for i in (3 if elem == "volt" else 7): var q := fmod(t * 1.4 + h(i), 1.0); if (i % 2 == 0) == front: _px((h(i + 3) - 0.5) * 48, -q * tall * 1.2, 2, 2 + 3 * (1 - q), C[2 if i % 3 else 3])
		"dark", "void": # it is thicker near him, and it goes up
			if not front: for i in (13 if elem == "dark" else 23):
				var x := (i - (6 if elem == "dark" else 11)) * 3.4; var u := absf(x) / 42.0; var H: float = tall * (0.5 if elem == "dark" else 1.25) * (1 - u * u) * (0.7 + 0.3 * sin(t * 3.1 + i * 1.9)) * maxf(0.4, k); var sway := sin(t * 2.2 + i) * 4; for j in 5: var v := j / 5.0; _px(x + sway * v * v, -H * (v + 0.2), 4 - 3 * v, H * 0.2 + 1, Color(C[0] if j < 3 else C[1], 0.62 * (1 - v * 0.6)))
			for i in (7 if elem == "dark" else 15): var q := fmod(t * 0.3 + h(i), 1.0); if (i % 2 == 0) == front: var z := 1.0 + 2.4 * (1 - q); _px((h(i + 4) - 0.5) * 56 + sin(t * 1.4 + i * 2) * 6, -q * tall * 1.3, z, z, Color(C[2 if i % 3 else 3], sin(q * PI)))
		"wind", "gale": # the air will not leave him alone
			var many := 4 if elem == "wind" else 6
			for r in many: # loops of it, at different heights and speeds
				var n := 30; var y0 := -tall * (0.08 + 0.86 * r / (many - 1.0)); var R := 17.0 + 7.0 * h(r + 1) + (7.0 if elem == "gale" else 0.0)
				for i in n:
					var u := i / float(n); var a := t * (2.2 + h(r) * 1.4) * (1 if r % 2 else -1) + r * 2.1 - u * 3.4; if not _mine(sin(a)) or u > 0.2 + k: continue
					var w := (0.6 + 2.2 * sin(u * PI)) * minf(1, k * 1.4); _px(cos(a) * R - 1, y0 + sin(a) * 4 - w / 2, 3, w, Color(C[2 if u > 0.4 else 1], 0.9)); if i % 5 == 0: _px(cos(a) * R, y0 + sin(a) * 4 - w / 2, 2, 1, C[3])
			for i in 6: # quills that never land
				var a := t * (0.9 + 0.4 * h(i)) + i * 1.05; if not _mine(sin(a)) or h(i + 9) > 0.35 + k: continue
				var y := -tall * (0.1 + 0.9 * h(i + 2)) + sin(t * 1.9 + i * 2) * 6; _px(cos(a) * (22 + 7 * h(i)), y, 5, 1, C[3]); _px(cos(a) * (22 + 7 * h(i)) + 1, y + 1, 3, 1, C[1])

func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())
