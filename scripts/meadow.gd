class_name Meadow
extends Node2D
## What comes up where Linden stands. It grows out of the ground itself, each blade at the height the ground has there, and stays where it
## grew: he walks on and it withers behind him. In the air there is nothing under him but petals.
const APART := 3.2
const GREEN := [Color("2c3a20"), Color("56682e"), Color("8e9a48"), Color("c8c878")]
const PETAL := [[Color("d87c98"), Color("f8c0cc")], [Color("e8d8e0"), Color("ffffff")], [Color("d8a848"), Color("f8e0a0")], [Color("a078c8"), Color("d8b8f0")]]
var game: Game
var blades := {}       ## which one along the ground -> [how far grown, height of the ground there]
var t := 0.0

## wide: how far to each side of him it reaches just now, in pixels. 0: nothing new comes up.
func tick(dt: float, at: Vector2, wide: float) -> void:
	t += dt; var lo := int(floor((at.x - wide) / APART)); var hi := int(ceil((at.x + wide) / APART))
	if wide > 0: for i in range(lo, hi + 1): if not blades.has(i): var y := game.floor_at(i * APART, at.y - 8); if absf(y - at.y) < 26: blades[i] = [0.0, y]
	for i in blades.keys(): var on: bool = wide > 0 and i >= lo and i <= hi; var b: Array = blades[i]; b[0] = move_toward(b[0], 1.0 if on else 0.0, dt * (4.0 + 3.0 * Aura.h(i) if on else 0.7 + 0.6 * Aura.h(i + 3))); if b[0] <= 0 and not on: blades.erase(i)
	visible = blades.size() > 0; if visible: queue_redraw()
func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())
func _draw() -> void:
	var full: bool = game.hero.form > 0
	for i in blades:
		var g: float = blades[i][0]; g = 1 - pow(1 - g, 2); var k := Aura.h(i * 1.7 + 5); var H := (5.0 + 12.0 * k * k) * g * (1.25 if full else 0.9); if H < 1.5: continue
		var x: float = i * APART + (Aura.h(i) - 0.5) * 2; var y: float = blades[i][1] + 1; var bow := (Aura.h(i + 40) - 0.5) * 9 * g + sin(t * 1.7 + i * 0.6) * 1.6; var tip := Vector2(x + bow, y - H); var m := Vector2(x + bow * 0.3, y - H * 0.55); var c := 1 + int(Aura.h(i + 9) * 2)
		_tri(Vector2(x - 2, y), m, Vector2(x + 2, y), GREEN[c - 1]); _tri(Vector2(x - 1.2, y - H * 0.2), tip, m + Vector2(1.3, 0), GREEN[c]); if H > 9: _tri(Vector2(x, y - H * 0.3), Vector2(x - bow * 0.7 - 3, y - H * 0.62), Vector2(x, y - H * 0.42), GREEN[c])
		if posmod(i, 4 if full else 6) == 1 and g > 0.7: # a flower: five petals and a middle
			var P: Array = PETAL[0 if full and posmod(i, 3) else int(Aura.h(i + 77) * 3.99)]; var z := (g - 0.7) / 0.3; for q in 5: var a: float = q * TAU / 5 + i; draw_rect(Rect2((tip + Vector2(cos(a), sin(a)) * 2.4 * z - Vector2(1, 1)).round(), Vector2(3, 2) if z > 0.5 else Vector2(2, 2)), P[q % 2])
			draw_rect(Rect2((tip - Vector2(1, 1)).round(), Vector2(2, 2)), Color("ffd86a"))
