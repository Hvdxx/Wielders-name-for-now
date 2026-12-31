class_name Stream
extends Node2D
## Maren does not swing at anything. There is one stream of water that never leaves her and never stops: it goes round her while she stands,
## trails when she runs, and when she moves a hand it goes where the hand says, and comes back. This is the water of her plain blows; the
## head of it is led along a path (`lead`), and the rest follows as water would.
const N := 30
var game: Game
var P := PackedVector2Array()
var fat := 0.0         ## how thick it is just now
var t := 0.0
var out := 0.0         ## 0..1: how much of it is out in a blow

## Where the head is, for a blow of this kind, u of the way through it, for one facing right and with this much reach.
static func lead(like: String, move: String, u: float, r: float) -> Vector2:
	var e := 1 - pow(1 - clampf(u, 0, 1), 2.2)
	match like:
		"spear": return Vector2(-14 + (r + 10) * sin(minf(1, e * 1.05) * PI * 0.62) / sin(PI * 0.62), -4 + 7 * sin(e * 9.0))
		"twirl": var a := 0.6 + e * TAU * 1.25; return Vector2(cos(a) * r * 0.92, 2 + sin(a) * r * 0.26)
		"whip": var over := move in ["whip1", "air1"]; var a := lerpf(-2.7, 0.55, e) if over else lerpf(2.6, -0.75, e); return Vector2(cos(a) * r * (0.55 + 0.45 * e), sin(a) * r * 0.62)
	return Vector2.INF

func tick(dt: float) -> void:
	var h := game.hero; visible = h.kin == "water" and h.visible and h.state not in ["down", "change"] and h.unseen <= 0
	if not visible: P = PackedVector2Array(); fat = 0.0; return
	t += dt; var mid := h.mid; if P.is_empty(): P.resize(N); P.fill(mid)
	var a: Dictionary = h.act; var to := Vector2.INF; if h.state == "attack" and h.arm == 0 and not a.has("art") and not a.has("skill"): to = lead(a.get("like", ""), a.get("move", ""), h.act_t / (a.get("at", 0.4) + 0.3), a.get("reach", 90) * (1 + game.mods.reach))
	out = move_toward(out, 1.0 if to != Vector2.INF else 0.0, dt * (14.0 if to != Vector2.INF else 5.0)); var gap_ := lerpf(4.1, 6.2 if a.get("like", "") != "twirl" else 7.4, out)
	if to != Vector2.INF: to = mid + Vector2(to.x * h.spr.face, to.y)
	else: var w := t * 2.7; to = mid + Vector2(cos(w) * 33, -2 + sin(w) * 10 + 9 * sin(w * 0.31)) - Vector2(clampf(h.vel.x * 0.07, -20, 20), 0)
	var step := (to - P[0]); P[0] += step * (1 - exp(-(46.0 if out > 0.3 else 17.0) * dt)); if P[0].distance_to(mid) > 300: P.fill(mid)
	for i in range(1, N): var d := P[i] - P[i - 1]; var L := d.length(); if L > gap_: P[i] = P[i - 1] + d / L * gap_ # drawn along by what is ahead of it
	var low := float(game.floor_at(mid.x, h.position.y - 4)) - 5 if h.ground else 9999.0; for i in N: P[i].y = minf(P[i].y, low)
	for i in range(2, N - 1): P[i] = P[i].lerp((P[i - 1] + P[i + 1]) / 2, 0.18 if out > 0.2 else 0.05) + Vector2(0, sin(t * 8 - i * 0.55)) * 14 * dt * (1 - out)
	fat = lerpf(fat, (2.5 if h.arm == 0 else 1.9) * (1.4 if h.form > 0 else 1.0) * (0.0 if h.sprint and out < 0.1 else 1.0) + 6.6 * out, 1 - exp(-14 * dt))
	if out > 0.5 and randf() < dt * 40: var v := (P[0] - P[2]).normalized(); game.glow.bits.append([P[0].x, P[0].y, v.x * 160 + randf_range(-40, 40), v.y * 160 - 50, 0.35, 0.35, 3.0, h.elem, 420.0, 1.0])
	z_index = 4 if out < 0.2 and P[0].y > mid.y - 4 else 2; queue_redraw()
## Drawn a few pixels at a time, along it and across: deep along its underside, clear above, one long light lying on it, and a little foam where it turns.
const WATER := [Color("10364f"), Color("247096"), Color("52a8c0"), Color("e8f7f4")]
func _px(p: Vector2, z: float, c: Color) -> void: draw_rect(Rect2((p - Vector2(z, z) * 0.5).round(), Vector2(z, z)), c)
func _thick(u: float) -> float: return fat * sqrt(clampf(u * 11, 0, 1)) * pow(1 - u, 0.62) * (1 + 0.13 * sin(u * 13 - t * 9) + 0.07 * sin(u * 29 - t * 15))
func _draw() -> void:
	if P.is_empty() or fat < 0.8: return
	var C: Array = WATER if game.hero.form <= 0 else Elements.COLORS[game.hero.elem]
	for lay in 2: # its dark side first, then the water
		var along := 0.0
		for i in N - 1:
			var a := P[i]; var b := P[i + 1]; var L := a.distance_to(b); if L < 0.2: continue
			var d := (a - b) / L; var n := d.orthogonal(); if n.y > 0: n = -n # n is up
			var bend := 0.0; if i > 0: bend = (P[i - 1] - a).normalized().cross(d)
			for q in maxi(1, int(L / 2.0)):
				var f := q * 2.0 / L; var p := a.lerp(b, minf(1, f)); var w := _thick((i + f) / float(N - 1)); var s := along + q * 2.0; if w < 0.7: continue
				if lay == 0: _px(p, w * 2 + 3, C[0]); continue
				var k := -w; while k <= w: # across it, from the underside up
					var v := k / w; var c: Color = C[1] if v < 0.1 else C[1].lerp(C[2], 0.5) if v < 0.55 else C[2]; var glint := sin(s * 0.06 - t * 7 + v * 1.4); if absf(v - 0.42 - 0.2 * glint) < 0.17 and glint > -0.5: c = C[3]
					_px(p + n * k, 3, c); k += 2.0
				if out > 0.3 and absf(bend) > 0.10 and fmod(s + 600 - t * 70, 13.0) < 5.0: var z := 2.0 + 2.0 * Aura.h(floorf(s / 13.0)); _px(p + n * (w + 0.5) * (1 if bend * d.x < 0 else -1), z, C[3])
			along += L
	var r := _thick(0.05) # the front of it is round, and white where it meets the air
	for i in 9: var g := i * 0.7 + t * 3; _px(P[0] + Vector2(cos(g), sin(g)) * r * 0.7, 3 + r * 0.25, C[2]); 
	if out > 0.15: var d := (P[0] - P[2]).normalized(); for i in 6: var g := (i - 2.5) * 0.42; _px(P[0] + d.rotated(g) * r * 1.05, 2.0 + 2.0 * Aura.h(i + floorf(t * 12)), C[3])
