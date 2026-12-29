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
## Drawn a few pixels at a time, along it and across: dark at the edges, the current running through it in broken threads, and foam torn off the
## outside of every bend, in hooks that point the way it is going.
func _px(p: Vector2, z: float, c: Color) -> void: draw_rect(Rect2((p - Vector2(z, z) * 0.5).round(), Vector2(z, z)), c)
func _draw() -> void:
	if P.is_empty() or fat < 0.8: return
	var C: Array = Elements.COLORS[game.hero.elem]; var foam: Color = C[3]; var along := 0.0; var teeth := []
	for lay in 2: # its dark side first, then the water
		along = 0.0
		for i in N - 1:
			var a := P[i]; var b := P[i + 1]; var L := a.distance_to(b); if L < 0.2: continue
			var d := (a - b) / L; var n := d.orthogonal(); var u := i / float(N - 1); var w := fat * smoothstep(-0.03, 0.2, u) * pow(1 - u, 0.7) * (1 + 0.22 * sin(u * 23 - t * 15)); var bend := 0.0; if i > 0: bend = signf((P[i - 1] - a).cross(d))
			var many := maxi(1, int(L / 2.4))
			for q in many:
				var p := a.lerp(b, q / float(many)); var s := along + q * 2.4
				if lay == 0: _px(p + n * (w + 1.2), 3, C[0]); _px(p - n * (w + 1.2), 3, C[0]); continue
				var k := -w; while k <= w: # across it
					var v := k / maxf(w, 0.1); var run := sin(s * 0.21 + v * 3.1 + sin(s * 0.07 + v * 2.0) * 1.6 + t * 21); _px(p + n * k, 3, C[2] if run > 0.62 else C[0].lerp(C[1], 0.45) if run < -0.72 else C[1]); if run > 0.93: _px(p + n * k, 2, foam)
					k += 2.4
				if out > 0.15 and bend != 0 and u < 0.8 and fmod(s + 400 - t * 60, 11.0) < 2.4: teeth.append([p - n * bend * w, d, -n * bend, (4.0 + 6.5 * out) * (1 - u * 0.7)])
			along += L
	for q in teeth: var r: Vector2 = q[0] - q[2] * 2; var e: Vector2 = q[1]; var o: Vector2 = q[2]; var z: float = q[3]; draw_primitive(PackedVector2Array([r - e * z * 0.5, r + o * z * 0.7 + e * z * 0.5, r + e * z * 0.5]), PackedColorArray([foam, foam, foam]), PackedVector2Array()); draw_primitive(PackedVector2Array([r + o * z * 0.55 + e * z * 0.1, r + o * z * 0.75 + e * z * 1.5, r + e * z * 0.5]), PackedColorArray([foam, foam, foam]), PackedVector2Array())
	if out > 0.15: # and the front of it is a wave, not a drop
		var d := (P[0] - P[2]).normalized() if P[0].distance_to(P[2]) > 0.1 else Vector2.RIGHT; var n := d.orthogonal() * (1 if d.orthogonal().y < 0 else -1); var z := fat * (0.7 + 0.5 * out); for q in [[-0.6, 1.2, 0.9], [0.1, 1.7, 0.9], [0.7, 1.1, 0.5]]: var b: Vector2 = P[0] - d * z * 0.7 + n * z * q[0]; draw_primitive(PackedVector2Array([b - n * z * 0.5, b + d * z * q[1] + n * z * (q[2] - 0.6), b + n * z * 0.5]), PackedColorArray([C[2] if q[0] == 0.0 else foam, foam, C[2] if q[0] == 0.0 else foam]), PackedVector2Array())
