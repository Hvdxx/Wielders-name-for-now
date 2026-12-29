class_name Arc
## Lightning, wherever it is drawn: in a blow, off a heel, between two buttons. It is broken again and again, each time by half as much, so it has
## large bends and small ones; pieces of it go off on their own and give up; it is thick where it starts and nothing where it ends; and it is never
## the same twice. Made once with make(), then drawn for as long as it lasts.
##   Arc.draw(self, Arc.make(a, b), Elements.COLORS.volt, 1.0, 3.0)
static func _broken(a: Vector2, b: Vector2, r: RandomNumberGenerator, wild: float, least := 5.0) -> PackedVector2Array:
	var P := [a, b]; var amp := a.distance_to(b) * wild
	while P.size() < 65 and P[0].distance_to(P[1]) > least:
		var Q := [P[0]]; for i in P.size() - 1: var d: Vector2 = P[i + 1] - P[i]; Q.append(P[i] + d * r.randf_range(0.36, 0.64) + d.orthogonal().normalized() * r.randf_range(-amp, amp)); Q.append(P[i + 1])
		P = Q; amp *= 0.54
	return PackedVector2Array(P)
## seed_: the same one gives the same bolt. twigs: how many pieces leave it.
static func make(a: Vector2, b: Vector2, seed_ := -1, twigs := -1, wild := 0.13) -> Dictionary:
	var r := RandomNumberGenerator.new(); if seed_ < 0: r.randomize()
	else: r.seed = seed_ * 7919 + 13
	var L := a.distance_to(b); var out := {"main": _broken(a, b, r, wild), "twigs": []}; var n := twigs if twigs >= 0 else clampi(int(L / 30), 1, 6); var M: PackedVector2Array = out.main
	for i in n:
		var k := int(M.size() * r.randf_range(0.12, 0.82)); var g := (b - a).angle() + (1 if r.randf() < 0.5 else -1) * r.randf_range(0.4, 1.15); var l := L * r.randf_range(0.14, 0.34) * (1.1 - float(k) / M.size()) + 5; var e := M[k] + Vector2.from_angle(g) * l; var T := _broken(M[k], e, r, 0.17, 4.0); out.twigs.append(T)
		if l > 22 and T.size() > 3: var q := T[T.size() / 2]; out.twigs.append(_broken(q, q + Vector2.from_angle(g + r.randf_range(-0.9, 0.9)) * l * 0.45, r, 0.2, 4.0))
	return out
static func _line(on: CanvasItem, P: PackedVector2Array, c: Color, w0: float, w1: float) -> void: # in three lengths, each thinner than the last
	var n := P.size(); var parts := 3 if n >= 7 else 1
	for i in parts:
		var q := PackedVector2Array(); for j in range(i * (n - 1) / parts, (i + 1) * (n - 1) / parts + 1): q.append(P[j].round())
		if q.size() > 1: on.draw_polyline(q, c, maxf(1, lerpf(w0, w1, float(i) / maxf(1, parts - 1))))
## C: the element's four colours. k: how much of it is left, 1 to 0. w: how thick the thickest of it is.
static func draw(on: CanvasItem, A: Dictionary, C: Array, k := 1.0, w := 3.0, ends := true) -> void:
	if k <= 0.02: return
	var M: PackedVector2Array = A.main; var v := w * (0.45 + 0.55 * k)
	for T in A.twigs: _line(on, T, Color(C[0], 0.6 * k), v * 0.6 + 2, 2); _line(on, T, Color(C[1], k), v * 0.6 + 0.6, 1)
	_line(on, M, Color(C[0], 0.7 * k), v + 4, v * 0.4 + 2); _line(on, M, Color(C[1], k), v + 2, v * 0.4 + 1)
	if k > 0.3: for T in A.twigs: _line(on, T, Color(C[2], k), v * 0.35, 1)
	_line(on, M, C[2] if k > 0.4 else Color(C[2], k), v, 1); if k > 0.45: _line(on, M, C[3] if w < 3 else Color.WHITE, v * 0.45, 1)
	if k > 0.5: for i in range(2, M.size() - 1, 5): on.draw_rect(Rect2((M[i] - Vector2(1, 1)).round(), Vector2(3, 3)), C[3]) # where it hesitated
	if not ends or w < 2: return
	for z in [M[0], M[-1]]: for i in 6: var g: float = i * 1.047 + z.x; var l := (4.0 + 7.0 * Aura.h(i * 3.3 + z.y)) * k * w / 3; on.draw_line(z.round(), (z + Vector2.from_angle(g) * l).round(), C[2] if i % 2 else C[3], 1)
