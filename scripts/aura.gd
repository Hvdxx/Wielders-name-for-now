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

static func pair(owner_: Node, body: Node) -> Array:
	var out := []
	for i in 2: var a := Aura.new(); a.front = i == 1; var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; a.material = m; owner_.add_child(a); out.append(a)
	owner_.move_child(out[0], body.get_index()); return out

## still: standing quietly. shown: false hides it (falling, sprinting, changing).
func tick(dt: float, e: String, still: bool, shown: bool, size := 1.0, height := 52.0) -> void:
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
				var q := fmod(t * 0.45 + i * 0.5, 1.0); if front: break
				for j in 26: var a := TAU * j / 26; _px(cos(a) * (6 + q * 24), sin(a) * (1 + q * 4), 2, 1, Color(C[2], (1 - q) * k * 0.8))
			var n := 54 # one ribbon of water that keeps circling
			for i in n:
				var u := i / float(n); var a := t * 2.0 - u * 5.4; if not _mine(sin(a)): continue
				var w := (1 + 5 * sin(u * PI)) * minf(1, k * 1.3); if u > 0.25 + k: break
				var x := cos(a) * 21; var y := -tall * 0.46 + sin(a) * 5 + sin(t * 1.3 - u * 4) * 8; _px(x - 1, y - w / 2, 3, w, C[1]); _px(x - 1, y - w / 2, 3, w * 0.4, C[2]); if i % 4 == 0: _px(x, y - w / 2, 1, 1, C[3])
			for i in 5: var a := t * (1.1 + h(i) * 0.6) + i * 2.4; if _mine(sin(a)) and h(i + 7) < 0.3 + k: var y := -tall * (0.2 + 0.75 * h(i)) + sin(t * 2 + i) * 4; _px(cos(a) * 25, y, 3, 3, C[2]); _px(cos(a) * 25, y, 1, 1, C[3])
		"grass":
			for i in 13: # shoots push up where he stands, and the tallest flower
				var x := (i - 6) * 4.6 + (h(i) - 0.5) * 3; if (i % 2 == 0) == front: continue
				var g := clampf(k * 1.9 - h(i + 20) * 0.8, 0, 1); var H := (4 + 9 * h(i + 5)) * g; if H < 1: continue
				var b := sin(t * 1.4 + i) * 1.4; _px(x, -H, 1, H + 1, C[1]); _px(x + b, -H, 2, 2, C[2]); if g > 0.6: _px(x - 2, -H * 0.5, 2, 1, C[2])
				if g >= 0.98 and i % 4 == 1: var f: Color = [Color("e88aa8"), Color("f0e0a0"), Color("c8a0e8")][i % 3]; _px(x + b - 1, -H - 1, 4, 2, f); _px(x + b, -H - 2, 2, 4, f); _px(x + b, -H - 1, 2, 2, Color("fff6d0"))
			for i in 8: # leaves that never quite land
				var a := t * (0.7 + 0.3 * h(i)) + i * 0.8; if not _mine(sin(a)) or h(i + 9) > 0.35 + k: continue
				var x := cos(a) * (20 + 8 * h(i)); var y := -tall * (0.15 + 0.95 * h(i + 2)) + sin(t * 1.7 + i * 2) * 5; var flip := sin(t * 3 + i) > 0; _px(x, y, 4 if flip else 2, 2 if flip else 3, C[2] if i % 3 else C[3]); _px(x + 1, y + 1, 2, 1, C[1])
		"cold":
			for i in 11: var x := (i - 5) * 7.0 * s; if (i % 2 == 0) == front: continue; var H := (5 + 13 * h(i)) * k * s; _tri(Vector2(x - 3 * s, 2), Vector2(x + (h(i + 3) - 0.5) * 8, -H), Vector2(x + 3 * s, 2), C[2] if i % 2 else C[1])
			for i in 16: var q := fmod(t * 0.3 + h(i), 1.0); var x := (h(i + 4) - 0.5) * 74 * s + sin(t + i) * 5; if (i % 2 == 0) == front: _px(x, -tall * 1.1 + q * tall * 1.1, 2, 2, Color(C[3], sin(q * PI) * (0.4 + k * 0.6)))
		"storm":
			for i in 5: # sparks jump from one place on her to another, a new place every blink
				var n := floorf(t * 11) + i * 31; if h(n) > 0.25 + k * 0.4 or (i % 2 == 0) == front: continue
				var a := Vector2((h(n + 1) - 0.5) * 60, -tall * h(n + 2)); var b := a + Vector2((h(n + 3) - 0.5) * 44, (h(n + 4) - 0.5) * 40); var P := PackedVector2Array([a])
				for j in range(1, 5): P.append(a.lerp(b, j / 5.0) + Vector2(h(n + j * 5) - 0.5, h(n + j * 7) - 0.5) * 13)
				P.append(b); draw_polyline(P, C[1], 3); draw_polyline(P, C[3], 1)
			for i in 14: var a := t * 1.5 + i * 0.45; if _mine(sin(a)): var w := 4 + 5 * h(i); _px(cos(a) * 36 - w / 2, -8 - 5 * h(i) + sin(a) * 6, w, 3, Color(C[1], 0.5 * k)) # low cloud, turning
		"diamond":
			for i in 7:
				var a := t * 0.8 + TAU * i / 7; if not _mine(sin(a)): continue
				var p := Vector2(cos(a) * 46, -tall * 0.5 + sin(a) * 9 + sin(t * 1.6 + i) * 7); var H := 4 + 6 * h(i); H *= 0.5 + 0.5 * k; _tri(p + Vector2(-3, 0), p + Vector2(0, -H), p + Vector2(3, 0), C[3]); _tri(p + Vector2(-3, 0), p + Vector2(0, H), p + Vector2(3, 0), C[1])
				if fmod(t * 0.9 + h(i), 1.0) < 0.1: _px(p.x - 5, p.y - 2, 11, 1, C[3]); _px(p.x, p.y - 7, 1, 11, C[3])

func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())
