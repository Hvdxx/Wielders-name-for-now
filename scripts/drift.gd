class_name Drift
extends RefCounted
## The air behind every screen, made of the element, and it knows where the buttons are. Rain breaks on them and runs off; embers catch under them and
## the one you point at burns; leaves settle on them and a vine goes round it; the wind has to go past; lightning jumps from one to the next; hands
## come over the edge. back() is drawn first, under everything; front() last, only along the edges, so that it never covers a word.
var bits := []            ## [x, y, vx, vy, size, seed, resting on (Rect2 or null), t]
var pops := []            ## [x, y, t]
var runs := []            ## drops running down the side of something: [x, y, end, speed]
var arcs := []            ## [from, to, t, seed]
var rects := []
var elem := ""
var was := 0.0
var picked := ""
var since := 0.0
const MANY := {"fire": 60, "water": 90, "grass": 34, "wind": 24, "volt": 9, "dark": 46}

func _spawn(e: String, any: bool) -> Array:
	var z := randi() % 3; var x := randf_range(-20, 660); var y := randf_range(0, 360) if any else -14.0
	match e:
		"fire": return [x, y if any else 368.0, 0.0, -randf_range(26, 74), z, randf() * 9, null, 0.0]
		"water": return [x, y, -26.0 - z * 8, 300.0 + z * 90, z, randf(), null, 0.0]
		"grass": return [x, y, 0.0, randf_range(20, 40), z, randf() * 9, null, 0.0]
		"wind": # clouds, going by at their own pace; feathers, coming down; and now and then some small birds
			var what := [0, 0, 1, 1, 2].pick_random() as int; return [x if any else -39.0, randf_range(10, 340) if what != 2 else randf_range(20, 170), [randf_range(9, 24), randf_range(18, 34), randf_range(52, 74)][what], [0.0, randf_range(7, 13), 0.0][what], what, randf() * 9, null, 0.0]
		"volt": return [x, y, 0.0, randf_range(8, 22), z, randf() * 9, null, 0.0]
	return [x, y if any else 372.0, 0.0, -randf_range(12, 34), z, randf() * 9, null, 0.0]
## boxes: [{id, r}] as they were laid out in the last picture.
func step(e: String, boxes: Array, pick: String, now: float) -> void:
	var dt := clampf(now - was, 0, 0.05); was = now; rects = boxes.filter(func(b): return b.r.size.y < 260).map(func(b): return b.r)
	if e != elem: elem = e; bits = []; pops = []; runs = []; arcs = []; for i in MANY[e]: bits.append(_spawn(e, true))
	if pick != picked: picked = pick; since = now
	for q in bits:
		q[7] += dt
		if q[6] != null: # lying on something
			if q[7] > 2.6 + q[4] or not rects.has(q[6]): q[6] = null; q[7] = 0.0; q[1] += 4; if q[7] == 0.0: q[0] += -9 if q[0] < 320 else 9
			continue
		var x0: float = q[0]; var y0: float = q[1]; q[0] += (q[2] + (sin(now * 1.7 + q[5]) * (22.0 if e in ["grass", "dark"] else 12.0) if e in ["fire", "grass", "dark"] else 0.0)) * dt; q[1] += q[3] * dt
		match e:
			"water": for r in rects: if q[0] > r.position.x and q[0] < r.end.x and y0 <= r.position.y and q[1] > r.position.y: pops.append([q[0], r.position.y, 0.0]); if randf() < 0.10: runs.append([r.position.x - 1.0 if q[0] < r.get_center().x else r.end.x, r.position.y + 2, r.end.y + 26, randf_range(26, 60)]); q[1] = 999.0; break
			"grass": if q[7] > 0.4: for r in rects: if q[0] > r.position.x + 4 and q[0] < r.end.x - 4 and y0 <= r.position.y - 3 and q[1] > r.position.y - 3: q[1] = r.position.y - 3; q[6] = r; q[7] = 0.0; break
			"fire": for r in rects: if q[0] > r.position.x and q[0] < r.end.x and y0 >= r.end.y and q[1] < r.end.y + 2: q[1] = r.end.y + 2; q[0] += (60 if q[0] > r.get_center().x else -60) * dt # along the underside until there is a way up
			"dark": for r in rects: if q[0] > r.position.x and q[0] < r.end.x and y0 >= r.end.y and q[1] < r.end.y + 3: q[1] = r.end.y + 3; q[0] += (26 if q[0] > r.get_center().x else -26) * dt
		if q[1] > 380 or q[1] < -20 or q[0] > 900 or q[0] < -40: var n := _spawn(e, false); for i in 8: q[i] = n[i]
	for q in pops.duplicate(): q[2] += dt * 4; if q[2] >= 1: pops.erase(q)
	for q in runs.duplicate(): q[1] += q[3] * dt * (1.0 if q[1] < q[2] - 26 else 5.0); if q[1] >= q[2]: runs.erase(q)
	if e == "volt" and rects.size() and randf() < dt * 1.0:
		var a: Rect2 = rects.pick_random(); var L := rects.filter(func(r): return r != a and r.get_center().distance_to(a.get_center()) < 230)
		if L.size(): var b: Rect2 = L.pick_random(); arcs.append([_edge(a, b.get_center()), _edge(b, a.get_center()), 0.0, randf() * 99])
	for q in arcs.duplicate(): q[2] += dt * 4.5; if q[2] >= 1: arcs.erase(q)
func _edge(r: Rect2, to: Vector2) -> Vector2: return Vector2(clampf(to.x, r.position.x, r.end.x), clampf(to.y, r.position.y, r.end.y))
## How far aside the wind has to go at this point to miss whatever is there.
func _past(x: float, y: float) -> float:
	for r in rects:
		var k := smoothstep(r.position.x - 46, r.position.x, x) * (1 - smoothstep(r.end.x, r.end.x + 60, x)); var c: float = r.get_center().y; var h: float = r.size.y / 2 + 4; if k > 0 and absf(y - c) < h: return lerpf(y, c + h * (1 if y > c else -1), k)
	return y

func back(h: Hud, a: float) -> void:
	var C: Array = Elements.COLORS[elem]; var t := h.game.clock
	match elem:
		"water":
			for q in bits: var s: Vector2 = [Vector2(1, 9), Vector2(2, 14), Vector2(3, 20)][q[4]]; h.draw_texture_rect_region(Weather.sheet, Rect2(Vector2(q[0], q[1] - s.y).round(), s), Rect2(401 + q[4] * 6, 0, s.x, s.y), Color(1, 1, 1, (0.30 + 0.2 * q[4]) * a))
		"fire":
			for q in bits: var u := clampf(q[1] / 360.0, 0, 1); var z: int = 1 + q[4]; var p := Vector2(q[0], q[1]).round(); h.draw_rect(Rect2(p - Vector2(1, 1), Vector2(z + 2, z + 2)), Color(C[1], 0.30 * u * a)); h.draw_rect(Rect2(p, Vector2(z, z)), Color(C[3] if fmod(t * 2 + q[5], 1) < 0.4 else C[2], (0.25 + 0.75 * u) * a)); if z > 1: h.draw_rect(Rect2(p + Vector2(sin(t * 5 + q[5]), z + 2).round(), Vector2(1, 3)), Color(C[1], 0.6 * u * a))
		"grass":
			for i in 9: var p := Vector2(fposmod(i * 83.0 + t * (2 + i % 3), 700) - 30, 40 + i * 37 % 300 + 5 * sin(t * 0.7 + i)); var z := 3 + i % 3 * 2; h.draw_rect(Rect2(p.round(), Vector2(z + 3, z)), Color(0.36, 0.30, 0.24, 0.7 * a)); h.draw_rect(Rect2((p + Vector2(1, -2)).round(), Vector2(z, 2)), Color(0.52, 0.44, 0.34, 0.7 * a)); h.draw_rect(Rect2((p + Vector2(z, z - 1)).round(), Vector2(3, 1)), Color(0.18, 0.14, 0.12, 0.7 * a)) # stones, hanging there
			for q in bits: if q[6] == null: _leaf(h, Vector2(q[0], q[1]), int(t * 4 + q[5]) % 6, q[4] == 0, 0.85 * a)
		"wind":
			for q in bits: if q[4] == 0: _cloud(h, Vector2(q[0], q[1]), 0.7 + fmod(q[5], 0.8), Color(C[2], (0.05 + 0.03 * fmod(q[5], 2.0)) * a))
			for q in bits:
				var p := Vector2(q[0], q[1] + sin(t * 1.3 + q[5]) * (7 if q[4] == 1 else 3))
				if q[4] == 1: _feather(h, p, sin(t * 1.3 + q[5] + 1.2) * 0.9 + 0.5, C, 0.75 * a)
				elif q[4] == 2: for n in 3: var b := p + Vector2(-n * 15, absf(n - 1) * 8 - 4); var up := 3 if sin(t * 9 + n * 1.3 + q[5]) > 0 else -1; for s in [-1, 1]: h.draw_rect(Rect2((b + Vector2(s * 2 - 1, 0)).round(), Vector2(2, 1)), Color(C[3], 0.6 * a)); h.draw_rect(Rect2((b + Vector2(s * 4 - 1, -up)).round(), Vector2(2, 1)), Color(C[3], 0.6 * a))
		"volt": # it is a long way off, and then it is not: a strike down the whole of the picture now and then, and small ones all the time
			var beat := floorf(t / 4.0); var u := (t / 4.0 - beat) * 2.4; if u < 0.42: var x := 268 + 24 * Aura.h(beat * 7.7) + (150 if Aura.h(beat * 3.1) > 0.5 else 0); Arc.draw(h, Arc.make(Vector2(x + 60 * (Aura.h(beat) - 0.5), -12), Vector2(x, 372), int(beat) * 3 + int(u * 14), 6, 0.10), C, (1 - u / 0.42) * 0.3 * a, 2.0, false); h.draw_rect(Rect2(0, 0, 640, 360), Color(C[1], 0.07 * (1 - u / 0.42) * a))
			for q in bits: if fmod(t * 0.5 + q[5], 1.0) < 0.3: var g: float = q[5] * 3.0; Arc.draw(h, Arc.make(Vector2(q[0], q[1]), Vector2(q[0], q[1]) + Vector2.from_angle(g) * (22 + q[4] * 13), int(t * 9) + int(q[5] * 100), 2, 0.18), C, 0.3 * a, 1.2, false)
		"dark":
			for q in bits: var z: int = 2 + q[4]; for i in 5: h.draw_rect(Rect2(Vector2(q[0] + sin(t * 1.6 + i * 0.6 + q[5]) * (3 + i * 1.4), q[1] + i * z).round(), Vector2(maxf(1, z + 1 - i), z)), Color(C[1 if i else 2], (0.55 - i * 0.1) * a))
## Round on top and flat underneath.
func _cloud(h: Hud, p: Vector2, z: float, c: Color) -> void:
	for q in [[0, 0, 74, 7], [8, -7, 52, 7], [17, -13, 30, 6], [46, -11, 14, 4]]: h.draw_rect(Rect2((p + Vector2(q[0] - 80, q[1]) * z).round(), (Vector2(q[2], q[3]) * z).round()), c)
## One feather, side on: a vane either side of a quill.
func _feather(h: Hud, p: Vector2, g: float, C: Array, a: float) -> void:
	h.draw_set_transform(p.round(), g); h.draw_colored_polygon(PackedVector2Array([Vector2(-8, 1), Vector2(-3, -3), Vector2(5, -3), Vector2(9, 0), Vector2(4, 3), Vector2(-4, 3)]), Color(C[3], a)); h.draw_line(Vector2(-11, 1), Vector2(8, 0), Color(C[1], a), 1.0); h.draw_line(Vector2(-1, 3), Vector2(1, 0), Color(C[0], a), 1.0); h.draw_set_transform(Vector2.ZERO)
func _leaf(h: Hud, p: Vector2, f: int, petal: bool, a: float) -> void: h.draw_texture_rect_region(Weather.sheet, Rect2((p - Vector2(8, 8)).round(), Vector2(16, 16)), Rect2(400 + f * 16, 32 if petal else 16, 16, 16), Color(1, 1, 1, a))

func front(h: Hud) -> void:
	if elem == "": return
	var C: Array = Elements.COLORS[elem]; var t := h.game.clock; var at := h.buttons.find_custom(func(b): return b.id == picked); var R: Rect2 = h.buttons[at].r if at >= 0 else Rect2(); var up := clampf((t - since) * 3.0, 0, 1); var big := at >= 0 and R.size.y < 260
	match elem:
		"water":
			for q in pops: h.draw_texture_rect_region(Weather.sheet, Rect2(Vector2(q[0] - 7, q[1] - 11).round(), Vector2(14, 13)), Rect2(424 + mini(4, int(q[2] * 5)) * 14, 0, 14, 13), Color(1, 1, 1, 0.9))
			for q in runs: h.draw_rect(Rect2(Vector2(q[0], q[1]).round(), Vector2(2, 4)), C[3]); h.draw_rect(Rect2(Vector2(q[0], q[1] - 4).round(), Vector2(1, 4)), Color(C[2], 0.6))
			if big: for i in int(R.size.x / 3 * up): var x := R.position.x + i * 3; var y := R.position.y - 1.5 + 1.5 * sin(x * 0.12 + t * 5); h.draw_rect(Rect2(Vector2(x, y - 1).round(), Vector2(3, 3)), C[2]); h.draw_rect(Rect2(Vector2(x, y - 2).round(), Vector2(3, 1)), C[3]) # it stands a little deeper on this one
		"fire":
			if big:
				var n := int(R.size.x / 7); for i in n: # it has caught
					var x := R.position.x + 3 + i * 7.0; var hh := (4 + 9 * absf(sin(i * 1.9 + t * 7) * sin(i * 0.7 - t * 4))) * up; for l in 3: var w := 4.5 - l * 1.3; var c: Color = C[1 + l]; h.draw_primitive(PackedVector2Array([Vector2(x - w, R.position.y + 1), Vector2(x + sin(t * 9 + i) * 2, R.position.y + 1 - hh * (1 - l * 0.28)), Vector2(x + w, R.position.y + 1)]), PackedColorArray([c, c, c]), PackedVector2Array())
			for r in rects: for i in 3: var u := fmod(t * 0.6 + i * 0.4 + r.position.y * 0.1, 1.0); h.draw_rect(Rect2(Vector2(r.position.x + r.size.x * Aura.h(i + r.position.x + floorf(t * 0.6 + i * 0.4)), r.end.y - 1), Vector2(3, 1)), Color(C[2], sin(u * PI)))
		"grass":
			for q in bits: if q[6] != null: _leaf(h, Vector2(q[0], q[1]), 0 if int(q[5]) % 2 else 3, q[4] == 0, minf(1, (2.6 + q[4] - q[7]) * 2))
			if big:
				var L: float = (R.size.x + R.size.y) * 2 * up; var d := 0.0
				for step_ in int(L / 2): d = step_ * 2.0; var p := _round(R, d) + Vector2(sin(d * 0.2) * 1.5, cos(d * 0.23) * 1.5); h.draw_rect(Rect2(p.round() - Vector2(1, 1), Vector2(2, 2)), C[1]); if int(d) % 18 == 0: _leaf(h, p, int(d / 18) * 5 % 6, int(d / 18) % 5 == 0, 1.0)
		"wind": # a bank of cloud has settled along the top of it
			if big: for i in int(R.size.x / 2 * up): var x := R.position.x + i * 2; var hh := roundf(2 + 5 * sqrt(absf(sin((x + t * 7) * 0.13))) * (0.75 + 0.25 * sin(x * 0.05))); h.draw_rect(Rect2(x, R.position.y - hh + 1, 2, hh), C[2]); h.draw_rect(Rect2(x, R.position.y - hh + 1, 2, maxf(1, hh - 3)), C[3])
		"volt":
			for q in arcs: _zig(h, q[0], q[1], q[3] + floorf(q[2] * 4), 1 - q[2], C)
			if big: var O := R.grow(4); var round_ := (O.size.x + O.size.y) * 2; for i in 3: var d := fmod(t * 300 + i * round_ / 3, round_); _zig(h, _round(O, d), _round(O, fmod(d + 40, round_)), i + floorf(t * 16), up, C)
		"dark":
			if big: # somebody has hold of it
				for s in [0, 1]: for k in 4: var x: float = (R.position.x + 9 + k * 6) if s == 0 else (R.end.x - 9 - k * 6); var L: float = (8 + [2, 4, 3, 0][k]) * up; h.draw_rect(Rect2(Vector2(x - 2, R.position.y - 4), Vector2(5, L + 1)), C[0].darkened(0.5)); h.draw_rect(Rect2(Vector2(x - 1, R.position.y - 3), Vector2(3, L - 1)), C[1]); h.draw_rect(Rect2(Vector2(x - 1, R.position.y - 3), Vector2(1, L - 3)), C[2]); h.draw_rect(Rect2(Vector2(x, R.position.y - 4 + L), Vector2(1, 2)), C[3])
			for r in rects: for i in int(r.size.x / 14): var x: float = r.position.x + 5 + i * 14; var hh := 4 + 4 * sin(t * 2 + i * 1.7 + r.position.y); h.draw_rect(Rect2(Vector2(x, r.end.y).round(), Vector2(2, maxf(1, hh))), Color(C[1], 0.6)) # it runs off the bottom of everything
## A point so far round the edge of something.
func _round(r: Rect2, d: float) -> Vector2:
	if d < r.size.x: return r.position + Vector2(d, 0)
	d -= r.size.x; if d < r.size.y: return Vector2(r.end.x, r.position.y + d)
	d -= r.size.y; if d < r.size.x: return Vector2(r.end.x - d, r.end.y)
	return Vector2(r.position.x, r.end.y - (d - r.size.x))
func _zig(h: Hud, a: Vector2, b: Vector2, s: float, k: float, C: Array, w := 2.0) -> void: Arc.draw(h, Arc.make(a, b, int(s * 13) + 1, -1, 0.12), C, k, w, false)
