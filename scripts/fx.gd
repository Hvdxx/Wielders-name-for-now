class_name Fx
extends Node2D
## Every effect, drawn straight onto the pixel grid: sparks, slashes, rings, bolts, spikes,
## numbers, shots and patches of ground. Two instances: one lit by the room, one that shines.

var bits := []    ## sparks: [x, y, vx, vy, life, max, size, elem or Color, gravity, drag]
var shapes := []  ## everything else: {kind, t, len, ...}
static var small: Font = _crisp(16)
static var tall: Font = _crisp(24)
static func _crisp(n: int) -> Font: # hard pixels, no smoothing (cut by tools/build_font.py)
	var f: FontFile = load("res://assets/fonts/Runecut%d.ttf" % n); f.antialiasing = TextServer.FONT_ANTIALIASING_NONE; f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED; f.hinting = TextServer.HINTING_NONE; return f
## The cut of the font for a size, and the nearest size at which it lands exactly on the pixels.
static func cut(s: int) -> Font: return small if s <= 17 or s > 26 and s <= 36 else tall
var game: Game

func burst(p: Vector2, elem, n := 14, speed := 120.0, up := 40.0, size := 3.0, life := 0.5, grav := 260.0) -> void:
	for i in n:
		var a := randf() * TAU; var v := speed * randf_range(0.25, 1.0); var L := life * randf_range(0.5, 1.2)
		bits.append([p.x + randf_range(-3, 3), p.y + randf_range(-3, 3), cos(a) * v, sin(a) * v - up, L, L, randf_range(1, size), elem, grav, 1.6])
	if bits.size() > 900: bits = bits.slice(bits.size() - 900)

func jet(p: Vector2, dir: Vector2, elem, n := 8, speed := 160.0, spread := 0.5, grav := 60.0) -> void:
	for i in n: var d := dir.rotated(randf_range(-spread, spread)) * speed * randf_range(0.4, 1.1); var L := randf_range(0.25, 0.6); bits.append([p.x, p.y, d.x, d.y, L, L, randf_range(1, 4), elem, grav, 2.0])

func slash(p: Vector2, r: float, a0: float, a1: float, elem: String, wide := 13.0, secs := 0.24) -> void: shapes.append({"kind": "slash", "p": p, "r": r, "a0": a0, "a1": a1, "elem": elem, "w": wide, "t": 0.0, "len": secs, "s": randf() * 99})
func ring(p: Vector2, r: float, elem, secs := 0.4, flat := 1.0) -> void: shapes.append({"kind": "ring", "p": p, "r": r, "elem": elem, "t": 0.0, "len": secs, "flat": flat})
## The sizes at which this font lands exactly on the pixels.
static func fit(s: int) -> int: return 16 if s <= 17 else 24 if s <= 26 else 32 if s <= 36 else 48

## A number or word that floats up. It looks for a clear spot, and never repeats a word already there.
func number(p: Vector2, text: String, c: Color, size := 12) -> void:
	size = fit(size)
	var w := cut(size).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; p.x += randf_range(-8, 8)
	for s in shapes: if s.kind == "text" and s.t < 0.5 and s.text == text and text.length() > 5: return
	var near := shapes.filter(func(s): return s.kind == "text" and absf(s.p.x - p.x) < 44 and absf(s.p.y - p.y) < 90) # never a tower: the oldest makes way
	for i in near.size() - 3: shapes.erase(near[i])
	for i in 2: for s in shapes: if s.kind == "text" and s.t < 0.6 and absf(s.p.x - p.x) < w * 0.5 + 12 and absf(s.p.y - p.y) < 13: p.y = s.p.y - 14
	shapes.append({"kind": "text", "p": p, "text": text, "c": c, "size": size, "t": 0.0, "len": 0.7 if size < 18 else 1.1})
## Where a blow lands: a star that is gone almost before you see it.
func impact(p: Vector2, elem, dir: float, big: bool) -> void:
	shapes.append({"kind": "hit", "p": p + Vector2(randf_range(-4, 4), randf_range(-5, 5)), "elem": elem, "dir": dir, "r": 34.0 if big else 21.0, "a": randf() * TAU, "t": 0.0, "len": 0.17 if big else 0.13})
	for i in 7 if big else 4: var a := randf_range(-0.7, 0.7); var v := randf_range(160, 340); bits.append([p.x, p.y, dir * cos(a) * v, sin(a) * v - 30, 0.3, 0.3, 3.0, elem, 120.0, 4.0])
func spikes(p: Vector2, elem: String, h := 40.0, secs := 0.9, wide := 9.0) -> void: shapes.append({"kind": "spike", "p": p, "elem": elem, "h": h, "w": wide, "t": 0.0, "len": secs, "s": randf_range(-0.35, 0.35)})
## A small tree in flower, up out of the ground and gone again.
func tree(p: Vector2, h := 60.0, secs := 1.6) -> void: game.grove.shapes.append({"kind": "tree", "p": p, "elem": "elder", "h": h, "t": 0.0, "len": secs, "s": randf_range(-0.2, 0.2), "n": randi() % 97})
## A vine thrown from p to q: out, and back.
func vine(p: Vector2, q: Vector2, secs := 0.34, elem := "grass", wide := 5.0) -> void: shapes.append({"kind": "vine", "p": p, "q": q, "elem": elem, "t": 0.0, "len": secs, "w": wide, "s": randf_range(-1, 1)})
func pillar(p: Vector2, elem: String, secs := 0.7, wide := 26.0) -> void: shapes.append({"kind": "pillar", "p": p, "elem": elem, "w": wide, "t": 0.0, "len": secs})
func bolt(a: Vector2, b: Vector2, elem := "sun", secs := 0.26) -> void:
	var pts := [a]; var n := maxi(4, int(a.distance_to(b) / 13.0)); var side := (b - a).normalized().orthogonal()
	for i in range(1, n): pts.append(a.lerp(b, float(i) / n) + side * randf_range(-8, 8))
	pts.append(b); shapes.append({"kind": "bolt", "pts": pts, "elem": elem, "t": 0.0, "len": secs})
func ghost(s: PixelSprite, elem: String) -> void: shapes.append({"kind": "ghost", "tex": s.body.texture, "rect": s.body.region_rect, "p": to_local(s.global_position), "off": s.body.offset, "face": s.face, "elem": elem, "t": 0.0, "len": 0.26})

func tick(dt: float) -> void:
	var keep := []
	for b in bits:
		b[4] -= dt
		if b[4] <= 0: continue
		b[3] += b[8] * dt; var k := exp(-b[9] * dt); b[2] *= k; b[3] *= k; b[0] += b[2] * dt; b[1] += b[3] * dt
		if b[3] > 0 and b[8] > 0 and b[1] > game.world.ground(b[0]): b[1] = game.world.ground(b[0]); b[3] *= -0.35; b[2] *= 0.6
		keep.append(b)
	bits = keep
	for s in shapes: if s.kind == "slash" and s.t < 0.4 and randf() < dt * 90: var a: float = lerpf(s.a0, s.a1, minf(1, s.t * 2.4)); var d := Vector2(cos(a), sin(a) * 0.82); bits.append([s.p.x + d.x * s.r, s.p.y + d.y * s.r, d.x * 90 - d.y * 60, d.y * 90 + d.x * 60, 0.35, 0.35, 3.0, s.elem, 60.0, 2.0]) # sparks thrown off the edge
	for s in shapes: s.t += dt / s.len
	shapes = shapes.filter(func(s): return s.t < 1.0); queue_redraw()

func _vine(s: Dictionary) -> void:
	var out: float = minf(1, s.t * 3.4) if s.t < 0.6 else 1 - (s.t - 0.6) * 2.5; if out <= 0.03: return
	var a: Vector2 = s.p; var b: Vector2 = a.lerp(s.q, out); var L := a.distance_to(b); var side: Vector2 = (s.q - a).normalized().orthogonal(); var bow: float = 22 * s.s * (1 - minf(1, s.t * 3)) + 9 * sin(s.t * 16); var n := maxi(4, int(L / 2)); var C: Array = Elements.COLORS[s.elem]; var V := [Color("34421e"), Color("66743a"), Color("a9ae5c")] if s.elem == "grass" else [Color("5a3c2c"), Color("a07c54"), Color("f0b0bc")]
	for i in n + 1:
		var u := float(i) / n; var p: Vector2 = a.lerp(b, u) + side * (sin(u * PI) * bow + sin(u * 13 + s.t * 9) * 3 * u); var w: float = s.w * (1 - u * 0.55); draw_rect(Rect2((p - Vector2(w, w) / 2).round(), Vector2(w, w).round()), V[0]); draw_rect(Rect2((p - Vector2(w, w) / 2).round(), Vector2(w, maxf(1, w * 0.6)).round()), V[1]); draw_rect(Rect2((p - Vector2(w, w) / 2).round(), Vector2(maxf(1, w * 0.6), 1).round()), V[2])
		if i % 7 == 3: var d: Vector2 = side * (1 if i % 2 else -1); _tri(p + Vector2(-2, 0), p + d * 6, p + Vector2(2, 0), C[2]) # thorns
		elif i % 11 == 6: var d: Vector2 = side * (1 if i % 2 else -1) * 5; draw_rect(Rect2((p + d - Vector2(2, 1)).round(), Vector2(5, 3)), V[1]); draw_rect(Rect2((p + d - Vector2(1, 1)).round(), Vector2(3, 1)), V[2])
	_tri(b + side * 4, b + (s.q - a).normalized() * 11, b - side * 4, C[3])

const WOOD := [Color("38271e"), Color("5a4030"), Color("86664a")]
const LEAF := [Color("3a4628"), Color("596232"), Color("828242"), Color("a8a05c")]
func _tree(s: Dictionary) -> void:
	var k: float = 1 - pow(1 - minf(1, s.t * 6), 3); var out: float = clampf((s.t - 0.78) / 0.22, 0, 1); k *= 1 - out * out; var h: float = s.h * k; if h < 3: return
	var n := int(h / 2)
	for i in n: # trunk, wide at the foot
		var u := float(i) / n; var w: float = lerpf(s.h * 0.13, s.h * 0.05, u) + s.h * 0.07 * pow(1 - u, 6); var x: float = s.p.x + s.s * h * u * u; var y: float = s.p.y + 2 - u * h * 0.8
		draw_rect(Rect2(roundf(x - w / 2), roundf(y - 2), roundf(w), 3), WOOD[0]); draw_rect(Rect2(roundf(x - w / 2), roundf(y - 2), roundf(w * 0.66), 3), WOOD[1]); draw_rect(Rect2(roundf(x - w / 2), roundf(y - 2), maxf(1, roundf(w * 0.24)), 3), WOOD[2])
	var g: float = clampf(s.t * 7 - 0.5, 0, 1) * (1 - out); var top: Vector2 = s.p + Vector2(s.s * h, -h * 0.82); if g <= 0: return
	for l in 3: # crown: three tones, light from the upper left
		for q in [[-0.24, 0.04, 0.2], [0.25, 0.06, 0.19], [0.0, -0.13, 0.25], [-0.11, 0.09, 0.19], [0.14, -0.03, 0.2]]:
			var r: float = q[2] * s.h * g * (1 - l * 0.27); _disc(top + Vector2(q[0], q[1]) * s.h * g - Vector2(l, l) * s.h * 0.028, r, LEAF[l])
	for i in 9: var a: float = (s.n + i * 2.4); var at: Vector2 = top + Vector2(cos(a) * 0.36, sin(a) * 0.22 - 0.03) * s.h * g * (0.45 + 0.55 * fmod(a * 0.37, 1.0)); draw_rect(Rect2(at.round(), Vector2(4, 3)), Color("d87c98")); draw_rect(Rect2(at.round(), Vector2(3, 2)), Color("f4b4c4") if i % 3 else Color("fff0ee"))

func _disc(p: Vector2, r: float, c: Color) -> void: # a round thing in 2 px steps
	var y := -r; while y < r: var w := sqrt(maxf(0, r * r - y * y)); draw_rect(Rect2(roundf(p.x - w), roundf(p.y + y), roundf(w * 2), 3), c); y += 2

func hue(e, k: float) -> Color: # k: 1 = just born, 0 = gone
	if e is Color: return Color(e, minf(1, k * 2))
	return Elements.color(e, 3 if k > 0.78 else 2 if k > 0.5 else 1 if k > 0.22 else 0)

func _draw() -> void:
	for s in shapes:
		match s.kind:
			"slash": _slash(s)
			"ring":
				var r: float = s.r * (1.0 - pow(1.0 - s.t, 3)); var n := maxi(16, int(r * 0.6)); var w: float = maxf(1, 5.0 * (1 - s.t))
				for i in n: var a := TAU * i / n; draw_rect(Rect2((s.p + Vector2(cos(a), sin(a) * s.flat) * r).round() - Vector2(w, w) / 2, Vector2(w + 1, w)), hue(s.elem, 1 - s.t))
			"bolt":
				var c := hue(s.elem, 1.0 - s.t * 0.7)
				if fmod(s.t * 5, 1.0) < 0.75:
					for w in [[5.0, Color(Elements.color(s.elem, 1), 0.5)], [3.0, Elements.color(s.elem, 2)], [1.0, c]]: draw_polyline(PackedVector2Array(s.pts), w[1], w[0])
			"tree": _tree(s)
			"spike":
				var k: float = minf(1, s.t * 9) * (1.0 if s.t < 0.75 else (1 - s.t) * 4); var h: float = s.h * k; var tip: Vector2 = s.p + Vector2(s.s * h, -h); var w: float = s.w
				if h > 1: _tri(s.p + Vector2(-w, 3), tip, s.p + Vector2(0, 3), Elements.color(s.elem, 2)); _tri(s.p + Vector2(0, 3), tip, s.p + Vector2(w, 3), Elements.color(s.elem, 1)); draw_line(s.p + Vector2(-w * 0.4, 2), tip, Elements.color(s.elem, 3), 1)
			"hit":
				var c3 := hue(s.elem, 1.0); var k: float = 1 - s.t
				for i in 8: var a: float = s.a + TAU * i / 8 + (0.2 if i % 2 else 0.0); var L: float = s.r * (1.0 if i % 2 == 0 else 0.55) * (0.5 + s.t * 0.8); var d := Vector2(cos(a) * (1.5 if signf(cos(a)) == s.dir else 0.9), sin(a)); var o := d.orthogonal().normalized() * (4.0 * k); _tri(s.p - o, s.p + d * L, s.p + o, hue(s.elem, 0.7) if i % 2 else c3)
				draw_circle(s.p, s.r * 0.3 * k, Color.WHITE)
			"vine": _vine(s)
			"beam":
				var k: float = 1 - s.t; for l in [[13.0, 0, 0.7], [8.0, 1, 0.9], [4.0, 2, 1.0], [2.0, 3, 1.0]]: draw_line(s.p, s.q, Color(Elements.color(s.elem, l[1]), l[2]), maxf(1, l[0] * k))
			"pillar":
				var w: float = s.w * (1.0 - pow(s.t, 2)) * minf(1, s.t * 8)
				for l in [[1.0, 1, 0.45], [0.62, 2, 0.7], [0.28, 3, 1.0]]:
					for y in range(0, 330, 5): var ww: float = w * l[0] * (0.86 + 0.1 * sin(y * 0.045 - s.t * 26) + 0.08 * sin(y * 0.19 + s.t * 41) + y * 0.0006); draw_rect(Rect2(roundf(s.p.x - ww), s.p.y - y - 5, roundf(ww * 2), 5), Color(Elements.color(s.elem, l[1]), l[2]))
			"text":
				var p: Vector2 = s.p + Vector2(0, -22 * (1 - pow(1 - s.t, 3))); var a := minf(1, (1 - s.t) * 3); var font := cut(s.size); var w := font.get_string_size(s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size).x; p = (p - Vector2(w / 2, 0)).round()
				draw_string_outline(font, p, s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size, 4, Color(0.05, 0.03, 0.08, a)); draw_string(font, p, s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size, Color(s.c, a))
			"ghost":
				draw_set_transform(s.p, 0, Vector2(s.face, 1)); draw_texture_rect_region(s.tex, Rect2(s.off, s.rect.size), s.rect, Color(Elements.color(s.elem, 2), 0.5 * (1 - s.t))); draw_set_transform(Vector2.ZERO)
	for b in bits: var k: float = b[4] / b[5]; var z: float = ceilf(b[6] * (0.4 + 0.6 * k)); draw_rect(Rect2(roundf(b[0]), roundf(b[1]), z, z), hue(b[7], k))

func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())

## A swing: it sweeps out, then frays away from its tail. Fire licks, water ripples, thorns bite.
func _slash(s: Dictionary) -> void:
	var head: float = 1.0 - pow(1.0 - minf(1, s.t * 2.4), 2); var tail: float = clampf(s.t * 1.7 - 0.62, 0, 1); var n := 22
	for l in [[1.0, 1], [0.66, 2], [0.3, 3]]:
		var last := []
		for i in n + 1:
			var u := lerpf(tail, head, float(i) / n); var a: float = lerpf(s.a0, s.a1, u); var body: float = sin(pow(float(i) / n, 0.7) * PI) * (1 - s.t * 0.6); var jag := 0.0
			match s.elem:
				"fire": jag = (sin(u * 31 + s.s + s.t * 26) + sin(u * 57 + s.s)) * 0.3
				"grass": jag = 0.6 if i % 4 == 0 else -0.1
				_: jag = sin(u * 16 + s.t * 14) * 0.14
			var w: float = s.w * l[0] * maxf(0, body * (1 + jag)); var d := Vector2(cos(a), sin(a) * 0.82); var q := [s.p + d * (s.r - w * 0.72), s.p + d * (s.r + w * 0.28)]
			var c := Elements.color(s.elem, l[1])
			if last.size() and w > 0.6: draw_primitive(PackedVector2Array([last[0], last[1], q[1], q[0]]), PackedColorArray([c, c, c, c]), PackedVector2Array())
			last = q
