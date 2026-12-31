class_name Fx
extends Node2D
## Every effect, drawn straight onto the pixel grid: sparks, slashes, rings, bolts, spikes,
## numbers, shots and patches of ground. Two instances: one lit by the room, one that shines.

var bits := []    ## sparks: [x, y, vx, vy, life, max, size, elem or Color, gravity, drag]
var shapes := []  ## everything else: {kind, t, len, ...}
static var small: Font = _crisp(16)
static var tall: Font = _crisp(24)
## Only the name of an element, and of whoever wields it, is written in a hand of its own. Everything there is to read is in the plain bold one.
static var faces := {}
static func face(e: String, size: int) -> Font:
	var n := 16 if size <= 17 else 24; var k := "Names_%s%d" % [Elements.FAMILY.get(e, "fire"), n]; if not faces.has(k): faces[k] = _crisp(n, k)
	return faces[k]
static func _crisp(n: int, name_ := "") -> Font: # hard pixels, no smoothing (cut by tools/build_font.py)
	var f: FontFile = load("res://assets/fonts/%s.ttf" % (name_ if name_ != "" else "Letters%d" % n)); f.antialiasing = TextServer.FONT_ANTIALIASING_NONE; f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED; f.hinting = TextServer.HINTING_NONE; return f
## The cut of the font for a size, and the nearest size at which it lands exactly on the pixels.
static func cut(s: int) -> Font: return small if s <= 17 or s > 26 and s <= 36 else tall
var game: Game
## How much of all this there may be, 0..1. A plain blow is quiet, the end of a string less so, and only what has been earned (skills, arts, the form) is let off
## the leash. Hero._land sets it; everything that belongs to the blow asks here.
var loud := 1.0
func _loud() -> float: return game.glow.loud if game != null and game.glow != null else 1.0

## Whatever is large is drawn behind the fighters. Only sparks and the blow itself pass in front.
func _back() -> Fx: return game.grove if game != null and self == game.glow else self
func burst(p: Vector2, elem, n := 14, speed := 120.0, up := 40.0, size := 3.0, life := 0.5, grav := 260.0) -> void:
	if elem is String and bright(elem): n = ceili(n * 0.5)
	n = ceili(n * _loud())
	if game != null and game.busy > 0: n = ceili(n * (1.0 - 0.65 * game.busy))
	for i in n:
		var a := randf() * TAU; var v := speed * randf_range(0.25, 1.0); var L := life * randf_range(0.5, 1.2)
		(self if i % 3 == 0 else _back()).bits.append([p.x + randf_range(-3, 3), p.y + randf_range(-3, 3), cos(a) * v, sin(a) * v - up, L, L, randf_range(1, size), elem, grav, 1.6])
	if bits.size() > 900: bits = bits.slice(bits.size() - 900)

func jet(p: Vector2, dir: Vector2, elem, n := 8, speed := 160.0, spread := 0.5, grav := 60.0) -> void:
	if elem is String and bright(elem): n = ceili(n * 0.5)
	n = ceili(n * _loud())
	if game != null and game.busy > 0: n = ceili(n * (1.0 - 0.65 * game.busy))
	for i in n: var d := dir.rotated(randf_range(-spread, spread)) * speed * randf_range(0.4, 1.1); var L := randf_range(0.25, 0.6); (self if i % 3 == 0 else _back()).bits.append([p.x, p.y, d.x, d.y, L, L, randf_range(1, 4), elem, grav, 2.0])

func slash(p: Vector2, r: float, a0: float, a1: float, elem: String, wide := 13.0, secs := 0.24) -> void: shapes.append({"kind": "slash", "p": p, "r": r, "a0": a0, "a1": a1, "elem": elem, "w": wide, "t": 0.0, "len": secs, "s": randf() * 99})
func ring(p: Vector2, r: float, elem, secs := 0.4, flat := 1.0) -> void: _back().shapes.append({"kind": "ring", "p": p, "r": r, "elem": elem, "t": 0.0, "len": secs, "flat": flat})
## The sizes at which this font lands exactly on the pixels.
static func fit(s: int) -> int: return 16 if s <= 17 else 24 if s <= 26 else 32 if s <= 36 else 48

## A number or word that floats up. It looks for a clear spot, and never repeats a word already there.
func number(p: Vector2, words: String, c: Color, size := 16) -> void: game.tally.say(p, words, c, size)
## One of the wide blows (painted by tools/build_sweeps.py), whichever form of it the element has.
const SWEEPS := ["wings", "claws", "nova", "koi", "kraken", "frond", "briars", "wings_azure", "claws_azure", "nova_azure", "koi_abyss", "briars_elder", "gust", "cyclone", "gust_gale", "cyclone_gale"]
## One of the great arts (painted by tools/build_greats.py). go: how far it moves, all at once, at the moment it strikes.
## What is painted in the pale colours of the wind, in someone else's.
const OTHER := {"gale": Color(0.68, 1.02, 0.98), "volt": Color(1.3, 1.0, 0.3), "arc": Color(1.1, 1.0, 0.7), "dark": Color(0.5, 0.3, 0.9), "void": Color(0.85, 0.2, 0.45)}
const GREATS := ["sphere", "front", "leviathan", "hand", "twister", "falcon"]
func great(row: String, p: Vector2, face: int, elem: String, z: float, secs: float, go := 0.0) -> void: (self if row == "front" else _back()).shapes.append({"kind": "great", "row": GREATS.find(row), "p": p, "face": face, "elem": elem, "z": z, "t": 0.0, "len": secs, "go": go})
func _great(s: Dictionary) -> void:
	var c: Color = Color.WHITE if s.elem not in ["abyss", "elder", "gale", "volt", "arc", "dark", "void"] else Color(0.75, 1.2, 1.15) if s.elem == "abyss" else OTHER[s.elem] if OTHER.has(s.elem) else Color(1.25, 1.05, 1.1); var i := 0; var u: float = s.t; if s.row == 4 and hot(s.elem): c = Color(1.25, 0.56, 0.2) # a wind with fire in it
	if s.row < 2: # it swells, turns, and is gone
		i = int(u * s.len * 11) % 6; var z: float = s.z * (1 - pow(1 - minf(1, u * 3.2), 3)) * (1 + 0.03 * sin(u * 40)); c.a = (0.62 if s.row == 0 else 0.95) * minf(1, (1 - u) * 8); draw_set_transform(s.p.round(), 0, Vector2(z, z)); draw_texture_rect_region(sheet("greats"), Rect2(-88, -88, 176, 176), Rect2(i * 176, s.row * 176, 176, 176), c); draw_set_transform(Vector2.ZERO); return
	if s.row == 5: # out of the top of the picture, and into the ground
		var k_ := pow(clampf(u / 0.36, 0, 1), 2.2); i = 0 if u < 0.1 else 1 if u < 0.18 else 2 if u < 0.3 else 3 if u < 0.42 else 4 if u < 0.6 else 5; c.a = minf(1, (1 - u) * 2.6) * (0.96 if u < 0.4 else 0.7); draw_set_transform((s.p + Vector2(0, lerpf(-420, -72 * s.z, k_))).round(), 0, Vector2(s.z, s.z)); draw_texture_rect_region(sheet("greats"), Rect2(-88, -92, 176, 176), Rect2(i * 176, 5 * 176, 176, 176), c); draw_set_transform(Vector2.ZERO); return
	if s.row == 4: i = int(u * s.len * 14) % 6; var g_: float = s.z * (1 - pow(1 - minf(1, u * 3.4), 3)); c.a = 0.9 * minf(1, (1 - u) * 6); _planted(sheet("greats"), Rect2(i * 176, 4 * 176, 176, 176), s.p, Vector2(g_, g_), false, c, true); return
	if s.row == 2: i = 0 if u < 0.08 else 1 if u < 0.16 else 2 if u < 0.42 else 3 if u < 0.62 else 4 if u < 0.84 else 5
	else: i = 0 if u < 0.09 else 1 if u < 0.18 else 2 if u < 0.44 else 3 if u < 0.5 else 4 if u < 0.86 else 5
	c.a = minf(1, (1 - u) * 9); var k: float = clampf((u - 0.44) / 0.07, 0, 1); _planted(sheet("greats"), Rect2(i * 176, s.row * 176, 176, 176), s.p + Vector2(s.go * k * k, 0), Vector2(s.z, s.z), s.face < 0, c, true)
## The mark a blow leaves (painted by tools/build_strokes.py): there whole at once, then it comes apart. p: the chest of whoever strikes.
## The mark of each of the other weapons (tools/build_strokes.py), in the order they are carried.
const MARKS := {"ashka": ["chain", "wing"], "maren": ["prong", "whirl"], "linden": ["bark", "rose"], "kestrel": ["fan", "drill"], "juno": ["fletch", "sky"], "morrow": ["reap", "soul"]}
const STROKES := ["over", "under", "thrust", "turn", "rise", "fall"]
const STROKE_AT := [0.1, 0.34, 0.52, 0.69, 0.85] ## when each picture gives way to the next
func stroke(kind: String, p: Vector2, face: int, elem: String, z := 1.0, secs := 0.32, rot := 0.0, go := Vector2.ZERO) -> void:
	var q_ := _loud(); z *= lerpf(0.8, 1.0, q_); secs *= lerpf(0.8, 1.0, q_); z = minf(z, 0.92 if hot(elem) else 1.2) # however long the weapon, there has to be room to see who it is hitting
	var s := {"kind": "stroke", "row": STROKES.find(kind), "p": p, "face": face, "elem": elem, "z": z, "t": 0.0, "len": secs, "rot": rot, "go": go, "part": 0}
	if game != null and Elements.FAMILY.get(elem, "") == game.hero.kin and game.hero.arm > 0: s.look = MARKS[game.hero.id][game.hero.arm - 1] + ("" if elem == game.hero.kin else "x") # what is in their hands says what it leaves behind
	if elem == "volt" and q_ < 0.6 and not s.has("look"): s.look = "lite" # a plain swing of a baton is one clean line
	if game == null: shapes.append(s); return
	game.grove.shapes.append(s); var b := s.duplicate(); b.part = 1; if q_ > 0.6 or kind == "turn": game.grove.shapes.append(b)
	game.blaze(p + Vector2(face * 40 * z, 0), elem, minf(1.6, 0.5 + 0.6 * z) * q_)
func _stroke(s: Dictionary) -> void:
	var i := 0; for q in STROKE_AT: if s.t >= q: i += 1
	if s.part == 1: # what it throws on the air behind, and the far side of a turn
		if i < 4: var h: float = 150.0 * s.z; draw_texture_rect(Game.haze, Rect2(s.p + Vector2(s.face * 34 * s.z - h, -h * 0.8), Vector2(h * 2, h * 1.6)), false, Color(Elements.color(s.elem, 1), [0.5, 0.42, 0.26, 0.12][i] * (0.45 if hot(s.elem) else 0.22 if bright(s.elem) else 1.0)))
		if s.row != 3: return
	var cut := Rect2(0, 0, 240, 176)
	if s.row == 3: cut = Rect2(0, 0, 240, 95) if s.part == 1 else Rect2(0, 95, 240, 81)
	draw_set_transform((s.p + s.go * s.t).round(), s.rot, Vector2(s.face * s.z, s.z)); draw_texture_rect_region(sheet("strokes_" + s.get("look", s.elem)), Rect2(cut.position - Vector2(104, 104), cut.size), Rect2(cut.position + Vector2(i * 240, s.row * 176), cut.size)); draw_set_transform(Vector2.ZERO)
## Someone lets go of themselves (painted by tools/build_changes.py): it comes in, shuts round them, and breaks. secs: until it breaks.
func change(p: Vector2, e0: String, e1: String, secs: float, from := 0.0) -> void:
	for q in [self, game.grove]: q.shapes.append({"kind": "change", "p": p, "e0": e0, "e1": e1, "len": secs + 0.42, "till": secs / (secs + 0.42), "t": from, "part": int(q == game.grove)})
func _change(s: Dictionary) -> void:
	var u: float = s.t / s.till; var i := 0
	if u < 0.52: i = mini(7, int(u / 0.52 * 8))
	elif u < 0.92: i = 8 + int((u - 0.52) * s.till * s.len * 13) % 4
	elif u < 1.0: i = 12
	else: i = mini(16, 13 + int((s.t - s.till) / (1 - s.till) * 4))
	var e: String = s.e0 if u < 0.34 else s.e1; var cut := Rect2(0, 0, 240, 200); var shut := i >= 8
	if s.part == 1: # what goes behind them, and the glow of it on the air
		var g := 60.0 + 110.0 * minf(u, 1); draw_texture_rect(Game.haze, Rect2(s.p + Vector2(-g, -38 - g), Vector2(g, g) * 2), false, Color(Elements.color(e, 1), 0.2 + 0.45 * minf(u, 1) if u < 1 else 0.6 * (1 - s.t) / (1 - s.till))); if shut: return
		cut = Rect2(0, 0, 240, 118)
	elif not shut: cut = Rect2(0, 118, 240, 82)
	var j := Vector2(randf_range(-1, 1), 0) * (2.0 * u if shut and i < 12 else 0.0); draw_texture_rect_region(sheet("change_" + e), Rect2((s.p + j).round() + Vector2(-120, -166) + cut.position, cut.size), Rect2(cut.position + Vector2(i * 240, 0), cut.size))
const AS_STROKE := {"claws": "over", "wings": "turn", "koi": "turn", "frond": "over", "briars": "turn", "gust": "over"}
func sweep(row: String, p: Vector2, face: int, elem: String, z := 1.0, secs := 0.34, go := Vector2.ZERO, rot := 0.0) -> void:
	if AS_STROKE.has(row): stroke(AS_STROKE[row], p, face, elem, z * 0.88, secs, rot, go); return
	if row == "cyclone" and game != null: for i in 3: game.later(i * 0.05, func(): stroke("turn", p + Vector2(0, 14 - i * 26 * z), face if i % 2 else -face, elem, minf(1.1, z) * (0.74 + i * 0.13), secs * 0.8))
	if row == "cyclone" and game != null: return
	_back().shapes.append({"kind": "sweep", "row": maxi(SWEEPS.find(row + "_" + elem), SWEEPS.find(row)), "p": p, "face": face, "elem": elem, "z": z, "t": 0.0, "len": secs, "go": go, "rot": rot})
## A picture from the called things, seen for a moment: a fist, a head, a wave.
func pic(row: String, p: Vector2, face: int, elem: String, z := 1.0, secs := 0.24, go := Vector2.ZERO, rot := 0.0) -> void:
	if row == "blow": stroke("thrust", p - Vector2(face * 46 * z, 0).rotated(rot), face, elem, z * 0.95, secs + 0.08, rot, go * 0.4); return
	_back().shapes.append({"kind": "pic", "row": Call.ROWS.find(row), "p": p, "face": face, "elem": elem, "z": z, "t": 0.0, "len": secs, "go": go, "rot": rot})
## A line of an element from p to q: fire as a run of tongues, water as a twisting jet, leaves in single file.
func _stream(s: Dictionary) -> void:
	var a: Vector2 = s.p; var b: Vector2 = s.q; var L := a.distance_to(b); if L < 2: return
	var d := (b - a) / L; var o := d.orthogonal(); var fam: String = Elements.FAMILY.get(s.elem, ""); var C: Array = Elements.COLORS[s.elem]; var k: float = 1 - s.t
	match fam:
		"fire":
			for l in 2: for i in int(L / 8) + 1: var p := a + d * i * 8.0; var z: float = (15.0 - l * 7) * k * (0.6 + 0.5 * absf(sin(i * 2.3 + l))) * (0.5 + 0.5 * i * 8 / L); _tri(p - d * 5 , p - d * z * 0.5 + Vector2(0, -z * 1.5) + o * sin(i * 1.7 + s.t * 20) * 3, p + d * 5, C[1 + l]); _tri(p - d * 5, p - d * z * 0.4 + Vector2(0, z * 0.5), p + d * 5, C[1 + l])
		"water":
			for l in 3: for i in int(L / 2) + 1: var u := i * 2.0 / L; var p := a + d * i * 2.0 + o * sin(i * 0.33 - s.t * 22) * 3.0; var w: float = (3.0 + 7.0 * u) * k + 1; if l < 2 or i % 9 < 5: draw_rect(Rect2((p - Vector2(w, w) * (0.5 if l < 2 else 0.24) - Vector2(1 - l, 1 - l) * float(l == 0)).round(), Vector2(w + 2, w + 2) if l == 0 else Vector2(w, w) if l == 1 else Vector2(w, w) * 0.42), C[l])
			for i in 12: var u := fmod(i * 0.618 + s.t, 1.0); draw_circle((a + d * u * L + o * sin(i * 2.4) * (5 + 9 * s.t)).round(), 1.6 * k + 0.5, C[3])
			for i in 5: var q := (i - 2) * 0.42; draw_line(b, b + d.rotated(q) * 15 * k, C[3], 2)
		"wind": for l in 5: var y0 := (l - 2) * 3.4; for i in int(L / 6): var u := i * 6.0 / L; if fmod(u * 5 + l * 0.37 - s.t * 4, 1.0) > -0.35: var p := a + d * i * 6.0 + o * (y0 * (0.4 + u) + sin(i * 0.5 + l + s.t * 12) * 1.6); draw_line(p.round(), (p + d * 6).round(), Color(C[3 if l % 2 else 2], k), 2 if l == 2 else 1)
		_: for i in int(L / 12) + 1: _mote(a + d * i * 12.0, s.elem, 9 * k + 1, d.angle(), k)

## A whip of water from p to q, with its own weight in it.
func whip(p: Vector2, q: Vector2, elem: String, secs := 0.32, over := 1.0) -> void: shapes.append({"kind": "whip", "p": p, "q": q, "elem": elem, "t": 0.0, "len": secs, "over": over})
## Where a blow lands: a star that is gone almost before you see it.
func impact(p: Vector2, elem, dir: float, big: bool) -> void:
	shapes.append({"kind": "hit", "p": p + Vector2(randf_range(-4, 4), randf_range(-5, 5)), "elem": elem, "dir": dir, "r": (34.0 if big else 21.0) * lerpf(0.75, 1.0, _loud()), "a": randf() * TAU, "t": 0.0, "len": 0.17 if big else 0.13})
	for i in ceili((7 if big else 4) * _loud()): var a := randf_range(-0.7, 0.7); var v := randf_range(160, 340); bits.append([p.x, p.y, dir * cos(a) * v, sin(a) * v - 30, 0.3, 0.3, 3.0, elem, 120.0, 4.0])
func spikes(p: Vector2, elem: String, h := 40.0, secs := 0.9, wide := 9.0) -> void: _back().shapes.append({"kind": "spike", "p": p, "elem": elem, "h": h, "w": wide, "t": 0.0, "len": secs, "s": randf_range(-0.35, 0.35)})
## A small tree in flower, up out of the ground and gone again.
func tree(p: Vector2, h := 60.0, secs := 1.6) -> void: game.grove.shapes.append({"kind": "tree", "p": p, "elem": "elder", "h": h, "t": 0.0, "len": secs, "s": randf_range(-0.2, 0.2), "n": randi() % 97})
## A vine thrown from p to q: out, and back.
func vine(p: Vector2, q: Vector2, secs := 0.34, elem := "grass", wide := 5.0) -> void: shapes.append({"kind": "vine", "p": p, "q": q, "elem": elem, "t": 0.0, "len": secs, "w": wide, "s": randf_range(-1, 1)})
func pillar(p: Vector2, elem: String, secs := 0.7, wide := 26.0) -> void: _back().shapes.append({"kind": "pillar", "p": p, "elem": elem, "w": wide, "t": 0.0, "len": secs, "s": randi()})
func bolt(a: Vector2, b: Vector2, elem := "sun", secs := 0.26) -> void:
	var A := [Arc.make(a, b), Arc.make(a, b)]; shapes.append({"kind": "bolt", "pts": A[0].main, "arcs": A, "elem": elem, "t": 0.0, "len": secs * 1.25, "w": clampf(a.distance_to(b) / 60.0, 1.2, 4.2) * lerpf(0.55, 1.0, _loud())})
## Water where there was ground: it opens, something goes in or comes out, and it closes over it.
func pool(p: Vector2, elem: String, wide := 74.0, secs := 1.1) -> void: _back().shapes.append({"kind": "pool", "p": p, "elem": elem, "w": wide, "t": 0.0, "len": secs})
func ghost(s: PixelSprite, elem: String) -> void: _back().shapes.append({"kind": "ghost", "tex": s.body.texture, "rect": s.body.region_rect, "p": to_local(s.global_position), "off": s.body.offset, "face": s.face, "elem": elem, "t": 0.0, "len": 0.26})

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
func _tree(s: Dictionary) -> void: # painted by tools/build_rises.py; it shoots up, sways once, and draws back into the ground
	var k: float = 1 - pow(1 - minf(1, s.t * 6), 3); var out: float = clampf((s.t - 0.78) / 0.22, 0, 1); k *= 1 - out * out; if k < 0.04: return
	var z: float = s.h / 112.0; draw_set_transform(s.p.round() + Vector2(0, 2), s.s * 0.3, Vector2(z * (0.4 + 0.6 * k * k), z * k)); draw_texture_rect_region(sheet("trees"), Rect2(-72, -133, 144, 136), Rect2(s.n % 4 * 144, 0, 144, 136)); draw_set_transform(Vector2.ZERO)

func _disc(p: Vector2, r: float, c: Color) -> void: # a round thing in 2 px steps
	var y := -r; while y < r: var w := sqrt(maxf(0, r * r - y * y)); draw_rect(Rect2(roundf(p.x - w), roundf(p.y + y), roundf(w * 2), 3), c); y += 2

func hue(e, k: float) -> Color: # k: 1 = just born, 0 = gone
	if e is Color: return Color(e, minf(1, k * 2))
	return Elements.color(e, 3 if k > 0.78 else 2 if k > 0.5 else 1 if k > 0.22 else 0)

## Everything behind the fighters falls back into shadow, and what is about to be struck shows red.
func _stage() -> void:
	if game.tense > 0: draw_rect(Rect2(game.cam - Vector2(60, 60), Vector2(760, 480)), Color(0.02, 0.02, 0.06, 0.46 * game.tense))
	var f := game.boss; if f == null or not is_instance_valid(f): return
	var k: float = f.coming(); if k < 0: return
	var a := Tells.area(f.tell, f.position, f.spr.face); if a.size.x <= 0: return
	var low := minf(a.end.y, game.world.ground(f.position.x)); a = Rect2(a.position.round(), Vector2(a.size.x, maxf(8, low - a.position.y)).round()); var c := Tells.RED
	draw_rect(a, Color(c, 0.1 + 0.16 * k)); draw_rect(Rect2(a.position.x, a.end.y - a.size.y * k, a.size.x, a.size.y * k), Color(c, 0.13)) # it fills from the ground, and lands when it is full
	for i in int((a.size.x + a.size.y) / 16) + 1: # hatched, so that it is not only the color that says so
		var x := i * 16.0 + fmod(game.clock * 26, 16.0); var p := Vector2(minf(x, a.size.x), maxf(0, x - a.size.x)); var q := Vector2(maxf(0, x - a.size.y), minf(x, a.size.y)); if p.x >= 0 and q.y >= 0 and p.y <= a.size.y and q.x <= a.size.x: draw_line(a.position + p, a.position + q, Color(c, 0.2 + 0.16 * k), 2)
	draw_rect(a, Color(c, 0.55 + 0.45 * k), false, 2)

func _draw() -> void:
	if self == game.grove: _stage()
	for s in shapes:
		match s.kind:
			"slash": _slash(s)
			"pic": _pic(s)
			"stroke": _stroke(s)
			"change": _change(s)
			"sweep": var i := mini(5, int(pow(s.t, 0.8) * 6)); draw_set_transform((s.p + s.go * s.t).round(), s.rot, Vector2(s.face * s.z, s.z)); draw_texture_rect_region(sheet("sweeps"), Rect2(-96, -70, 192, 120), Rect2(i * 192, s.row * 120, 192, 120), _calm(s.elem, minf(1, (1 - s.t) * 5))); draw_set_transform(Vector2.ZERO)
			"whip": _whip(s)
			"great": _great(s)
			"ring":
				var deep: float = s.p.y + 400 if s.flat < 0.6 or game.hall else game.floor_at(s.p.x, s.p.y) + 2 # it does not go into the ground
				# not a circle: a burst, thrown further one way than another, every piece the shape of what it is
				var out: float = 1.0 - pow(1.0 - s.t, 3); var n := clampi(int(s.r * 0.26), 6, 22); var k: float = 1 - s.t; var q0: float = s.p.x * 0.37 + s.r
				for i in n:
					var u := fposmod(sin(q0 + i * 12.9898) * 43758.5453, 1.0); var a := TAU * (i + u * 0.8) / n; var r: float = s.r * out * (0.55 + 0.6 * fposmod(u * 7.3, 1.0)); var d := Vector2(cos(a), sin(a) * s.flat); var p: Vector2 = s.p + d * r + Vector2(0, 16 * s.t * s.t); if p.y > deep: continue
					var w: float = (3.0 + 4.0 * u) * k + 1
					if i % 3 == 0: draw_line(p - d * minf(r, 10 + s.r * 0.14) * k, p, hue(s.elem, 0.4 + 0.5 * k), maxf(1, 2.4 * k))
					if s.elem is String and Elements.FAMILY.has(s.elem): _mote(p, s.elem, w * 1.5, a, k)
					else: draw_rect(Rect2((p - Vector2(w, w) / 2).round(), Vector2(w, w)), hue(s.elem, k))
			"bolt":
				Arc.draw(self, s.arcs[int(s.t * s.len * 22) % 2], Elements.COLORS[s.elem], pow(1 - s.t, 0.6), s.w)
			"tree": _tree(s)
			"pool":
				var C: Array = Elements.COLORS[s.elem]; var open: float = minf(1, s.t * 6) * minf(1, (1 - s.t) * 3.5); var w: float = s.w * open; var c_ := game.clock
				for i in range(-int(w / 2), int(w / 2) + 1):
					var x: float = s.p.x + i * 2; var y := float(game.world.ground(x)); var u := i * 2 / maxf(1, w); var d := 11.0 * sqrt(maxf(0, 1 - u * u)) * open; draw_rect(Rect2(roundf(x), y - 2, 2, d + 3), C[0].darkened(0.55)); draw_rect(Rect2(roundf(x), y + d * 0.45, 2, d * 0.5), C[0])
					draw_rect(Rect2(roundf(x), y - 3 - 2.5 * absf(sin(i * 0.5 + c_ * 9)), 2, 3), C[3] if absf(u) > 0.75 or (i + int(c_ * 12)) % 7 < 3 else C[2]); if (i * 3 + int(c_ * 10)) % 17 == 0: draw_rect(Rect2(roundf(x), y + d * 0.3, 5, 1), C[2])
			"orb": # a ball of it, that does not keep its shape
				var C: Array = Elements.COLORS[s.elem]; var rr: float = s.r * (0.9 + 0.2 * sin(game.clock * 40)); draw_circle(s.p.round(), rr + 3, Color(C[1], 0.5)); draw_circle(s.p.round(), rr, C[2]); draw_circle(s.p.round(), rr * 0.6, C[3])
			"spike" when SHEET.has(s.elem): # the ground breaks open: lava, a splash, briars
				var i := 0 if s.t < 0.07 else 1 if s.t < 0.16 else 5 if s.t > 0.9 else 4 if s.t > 0.78 else 2 + int(s.t * s.len * 9) % 2; var z: float = clampf(s.h / 44.0, 0.5, 1.3) * (FIRE_Z if hot(s.elem) else 1.0); _planted(sheet("bursts"), Rect2(i * 72, SHEET.find(s.elem) * 64, 72, 64), s.p, Vector2(z, z), s.s < 0, _calm(s.elem, 0.62 if hot(s.elem) else 1.0))
			"spike":
				var k: float = minf(1, s.t * 9) * (1.0 if s.t < 0.75 else (1 - s.t) * 4); var h: float = s.h * k; var tip: Vector2 = s.p + Vector2(s.s * h, -h); var w: float = s.w
				if h > 1: _tri(s.p + Vector2(-w, 3), tip, s.p + Vector2(0, 3), Elements.color(s.elem, 2)); _tri(s.p + Vector2(0, 3), tip, s.p + Vector2(w, 3), Elements.color(s.elem, 1)); draw_line(s.p + Vector2(-w * 0.4, 2), tip, Elements.color(s.elem, 3), 1)
			"hit":
				var k: float = 1 - s.t; var fam: String = Elements.FAMILY.get(s.elem, "") if s.elem is String else ""
				for i in 9:
					var a: float = s.a + TAU * i / 9; var L: float = s.r * (1.1 if i % 2 == 0 else 0.7) * (0.45 + s.t * 0.9); var d := Vector2(cos(a) * (1.5 if signf(cos(a)) == s.dir else 0.9), sin(a)); var o := d.orthogonal().normalized() * (4.2 * k); var q: Vector2 = s.p + d * L
					match fam:
						"fire": _tri(s.p - o * 1.5, q + Vector2(0, -7 * k), s.p + o * 1.5, hue(s.elem, 0.4)); _tri(s.p - o, s.p + d * L * 0.66 + Vector2(0, -4 * k), s.p + o, hue(s.elem, 0.95))
						"water": draw_line(s.p + d * L * 0.4, q, hue(s.elem, 0.6), 3 * k + 1); _mote(q, s.elem, 5 * k + 1, a, k)
						"grass": _mote(q, s.elem, 9 * k + 2, a, k)
						_: _tri(s.p - o, q, s.p + o, hue(s.elem, 0.7) if i % 2 else hue(s.elem, 1.0))
				draw_circle(s.p, s.r * 0.26 * k, Color.WHITE)
			"vine": _vine(s)
			"beam": _stream(s)
			"cut": # a line so thin that you only see it because it stays
				var u: float = minf(1, s.t * 9); var a_ := minf(1, (1 - s.t) * 4); var b: Vector2 = s.p.lerp(s.q, u); var m: Vector2 = (s.p + b) / 2; var n_: Vector2 = (s.q - s.p).normalized().orthogonal() * (2.6 if s.t < 0.2 else 1.5)
				for k in [[1.9, 1, 0.55], [1.0, 3, 1.0]]: draw_primitive(PackedVector2Array([s.p, m + n_ * k[0], b, m - n_ * k[0]]), PackedColorArray([Color(Elements.color(s.elem, k[1]), a_ * k[2]), Color(Elements.color(s.elem, k[1]), a_ * k[2]), Color(Elements.color(s.elem, k[1]), a_ * k[2]), Color(Elements.color(s.elem, k[1]), a_ * k[2])]), PackedVector2Array())
			"pillar" when SHEET.has(s.elem): # it has a shape of its own: a flame, a geyser, a knot of roots
				var i := 0 if s.t < 0.08 else 5 if s.t > 0.88 else 4 if s.t > 0.72 else 1 + int(s.t * s.len * 15 + s.s) % 3; var z: float = clampf(s.w / 15.0, 0.5, 1.5) * minf(1, 0.4 + s.t * 9) * (FIRE_Z if hot(s.elem) else 1.0); _planted(sheet("rises"), Rect2(i * 72, SHEET.find(s.elem) * 128, 72, 128), s.p, Vector2(z, z), s.s % 2 == 0, _calm(s.elem, (FIRE_A if hot(s.elem) else 1.0) * minf(1, (1 - s.t) * 6)))
			"pillar":
				var w: float = s.w * (1.0 - pow(s.t, 2)) * minf(1, s.t * 8)
				for l in [[1.0, 1, 0.45], [0.62, 2, 0.7], [0.28, 3, 1.0]]:
					for y in range(0, 330, 5): var ww: float = w * l[0] * (0.86 + 0.1 * sin(y * 0.045 - s.t * 26) + 0.08 * sin(y * 0.19 + s.t * 41) + y * 0.0006); draw_rect(Rect2(roundf(s.p.x - ww), s.p.y - y - 5, roundf(ww * 2), 5), Color(Elements.color(s.elem, l[1]), l[2]))
			"text":
				var p: Vector2 = s.p + Vector2(0, -22 * (1 - pow(1 - s.t, 3))); var a := minf(1, (1 - s.t) * 3); var font := cut(s.size); var w := font.get_string_size(s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size).x; p = (p - Vector2(w / 2, 0)).round()
				draw_string_outline(font, p, s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size, 4, Color(0.05, 0.03, 0.08, a)); draw_string(font, p, s.text, HORIZONTAL_ALIGNMENT_LEFT, -1, s.size, Color(s.c, a))
			"ghost":
				draw_set_transform(s.p, 0, Vector2(s.face, 1)); draw_texture_rect_region(s.tex, Rect2(s.off, s.rect.size), s.rect, Color(Elements.color(s.elem, 2), (0.5 - 0.3 * game.tense) * (1 - s.t))); draw_set_transform(Vector2.ZERO)
	for b in bits:
		var k: float = b[4] / b[5]; var z: float = ceilf(b[6] * (0.4 + 0.6 * k)); var c := hue(b[7], k); var fam: String = Elements.FAMILY.get(b[7], "") if b[7] is String and z > 2 else ""
		if b[7] is String and b[7] in ["wind", "gale"]: var tail := Vector2(b[2], b[3]) * 0.045; draw_line(Vector2(b[0], b[1]).round(), (Vector2(b[0], b[1]) - tail).round(), Color(c, 0.75 * k), 2 if z > 2 else 1); continue
		match fam:
			"grass": var up := sin(b[4] * 14 + b[0] * 0.1) > 0; draw_rect(Rect2(roundf(b[0] - z * 0.3), roundf(b[1]), z * 1.7 if up else z * 0.8, z * 0.7 if up else z * 1.5), c) # leaves turn over as they fall
			"water": var v := clampf(absf(b[3]) / 90.0, 0, 2.2); draw_rect(Rect2(roundf(b[0]), roundf(b[1] - v), z - 1, z + v * 2), c); draw_rect(Rect2(roundf(b[0]), roundf(b[1] - v), 1, 2), Elements.color(b[7], 3))
			"fire": draw_rect(Rect2(roundf(b[0]), roundf(b[1]), z, z), c); draw_rect(Rect2(roundf(b[0] + 1), roundf(b[1] - z * 0.7), maxf(1, z - 2), z), c)
			_: draw_rect(Rect2(roundf(b[0]), roundf(b[1]), z, z), c)

## A picture that stands on the ground, drawn in narrow strips so that it follows the ground: it climbs a step,
## reaches down off one, and ends in a ragged line among the grass, never in a straight cut.
const STRIP := 4
## Where the ground is, remembered for a moment: every flame on the screen asks, for every strip, in every frame.
var feet_ := {}
var feet_t := 0.0
func _foot(x: float, y: float) -> float:
	if game.clock > feet_t or game.clock < feet_t - 1: feet_.clear(); feet_t = game.clock + 0.5
	var k := Vector2i(int(x), int(y)); if not feet_.has(k): feet_[k] = game.floor_at(x, y)
	return feet_[k]
## Fire behind the fighters burns a little lower, so that they stand out against it.
## Fire is bright and there is a great deal of it: it is kept low, thin and behind, so that you can see who you are fighting.
const FIRE_Z := 0.58
const FIRE_A := 0.5
## Lightning too: it lights the place, but you still have to see who it is hitting.
static func bright(e: String) -> bool: return Elements.FAMILY.get(e, "") in ["fire", "volt"]
static func hot(e: String) -> bool: return Elements.FAMILY.get(e, "") == "fire"
func _calm(e: String, a: float) -> Color: return Color(0.8, 0.68, 0.66, a) if Elements.FAMILY.get(e, "") == "fire" else Color(0.9, 0.9, 0.9, a)
func _planted(tex: Texture2D, src: Rect2, p: Vector2, z: Vector2, flip: bool, c: Color, rigid := false) -> void:
	if rigid and game.hall == null: for i in 9: var y := _foot(p.x + (i - 4) * src.size.x * z.x * 0.07, p.y - 6); if y < p.y + 40: p.y = maxf(p.y, y) # a solid thing stands on the lowest ground under it, and the rest hides its foot
	var wide := src.size.x * z.x; var tall := src.size.y * z.y; var x0 := roundf((p.x - wide / 2) / STRIP) * STRIP; var x := 0.0
	while x < wide:
		var w := minf(STRIP, wide - x); var gx := x0 + x; var g: float = _foot(gx + w / 2, p.y - 6 if not rigid else p.y - 46) if game.hall == null else p.y; if rigid: g = minf(g, p.y)
		var foot := absi(int(gx) * 7919 >> 3) % 4
		if g > p.y + 26: x += w; continue # nothing under it here
		var high: float = _foot(gx + w / 2, 9999.0) if game.hall == null else p.y; if high < p.y - 1 and high < g: g = high
		var top := roundf(p.y - tall + 5 * z.y); var low := g + 1 - foot; var down := maxf(0, g - p.y); top += down; var h := low - top; if h > 1:
			var sx := (x if not flip else wide - x - w) / z.x; draw_texture_rect_region(tex, Rect2(gx, top, w, h), Rect2(src.position + Vector2(sx, 0), Vector2(w / z.x, minf(src.size.y, h / z.y))), c)
		x += w

func _tri(a: Vector2, b: Vector2, c: Vector2, col: Color) -> void: draw_primitive(PackedVector2Array([a, b, c]), PackedColorArray([col, col, col]), PackedVector2Array())

## One small thing made of an element, pointing along a: a flame, a drop or a leaf.
func _mote(p: Vector2, e: String, z: float, a: float, k: float) -> void:
	var d := Vector2(cos(a), sin(a)); var o := d.orthogonal()
	match Elements.FAMILY.get(e, ""):
		"fire": _tri(p - Vector2(z * 0.5, 0), p + Vector2(0, -z * 1.5), p + Vector2(z * 0.5, 0), hue(e, k * 0.7)); _tri(p - Vector2(z * 0.25, 0), p + Vector2(0, -z * 0.8), p + Vector2(z * 0.25, 0), hue(e, 0.9))
		"water": draw_circle(p.round(), maxf(1, z * 0.42), hue(e, k * 0.8)); draw_rect(Rect2(p.round() - Vector2(z * 0.3, z * 0.3), Vector2(maxf(1, z * 0.3), maxf(1, z * 0.3))), Elements.color(e, 3))
		"grass": _tri(p - d * z * 0.8, p + d * z, p + o * z * 0.42, hue(e, k * 0.5)); _tri(p - d * z * 0.8, p + d * z, p - o * z * 0.42, hue(e, 0.72))
		"volt": # a splinter of it, broken once
			_tri(p - d * z, p + o * z * 0.5, p + d * z * 0.2, hue(e, k)); _tri(p + d * z, p - o * z * 0.5, p - d * z * 0.2, hue(e, 1.0))
		"wind": # a quill
			_tri(p - d * z, p + d * z * 1.1, p + o * z * 0.34, hue(e, k * 0.6)); _tri(p - d * z, p + d * z * 1.1, p - o * z * 0.34, hue(e, 0.9))
		_: draw_rect(Rect2((p - Vector2(z, z) / 2).round(), Vector2(z, z)), hue(e, k))

const SHEET := ["fire", "water", "grass", "azure", "abyss", "elder", "wind", "gale", "volt", "arc", "dark", "void"]  ## the rows of rises.png
static var sheets := {}
static func sheet(n: String) -> Texture2D:
	if not sheets.has(n): sheets[n] = load("res://assets/sprites/%s.png" % n)
	return sheets[n]
func _pic(s: Dictionary) -> void:
	var u: float = s.t; var i := mini(5, int(u * 6)); var blue: bool = s.elem == "azure" and s.row >= 7 and s.row <= 9; var z: float = s.z * (0.7 + 0.3 * minf(1, u * 5)); var a := minf(1, (1 - u) * 3); var c := _calm(s.elem, a) if s.elem not in ["abyss", "elder"] else Color(0.8, 1.25, 1.25, a) if s.elem == "abyss" else Color(1.4, 1.1, 1.15, a)
	draw_set_transform((s.p + s.go * u).round(), s.rot, Vector2(s.face * z, z)); for n in ["calls_blue" if blue else "calls", "calls_blue_glow" if blue else "calls_glow"]: draw_texture_rect_region(sheet(n), Rect2(-66, -46, 132, 92), Rect2(i * 132, s.row * 92, 132, 92), c)
	draw_set_transform(Vector2.ZERO)

func _whip(s: Dictionary) -> void:
	var out: float = 1 - pow(1 - minf(1, s.t * 2.6), 2); var fade: float = clampf((s.t - 0.6) * 2.5, 0, 1); var a: Vector2 = s.p; var b: Vector2 = a.lerp(s.q, out); var n := maxi(5, int(a.distance_to(b) / 2.0)); var side: Vector2 = (s.q - a).normalized().orthogonal(); var C: Array = Elements.COLORS[s.elem]; var bow: float = 34 * s.over * (1 - out) + 8 * sin(s.t * 13)
	for i in n + 1:
		var u := float(i) / n; if u < fade: continue
		var p := a.lerp(b, u) + side * (sin(u * PI) * bow + sin(u * 11 - s.t * 17) * 5 * u); var w: float = (3.5 + 6.5 * pow(u, 1.6)) * (1 - fade * 0.6); draw_rect(Rect2((p - Vector2(1, w * 0.5 + 1)).round(), Vector2(3, roundf(w) + 2)), C[0]); draw_rect(Rect2((p - Vector2(1, w * 0.5)).round(), Vector2(3, roundf(w))), C[1]); draw_rect(Rect2((p - Vector2(1, w * 0.5)).round(), Vector2(3, maxf(1, roundf(w * 0.4)))), C[2]); if i % 5 < 2: draw_rect(Rect2((p - Vector2(1, w * 0.5)).round(), Vector2(2, 1)), C[3])
		if i % 6 == 0 and u > 0.3: draw_circle((p + side * (w * 0.8 + 2 * sin(i + s.t * 20))).round(), 1.6, C[3]) # beads thrown off it
	for i in 7: var q := i * 0.9 - 2.7; var d = (s.q - a).normalized().rotated(q * 0.5); draw_line(b, b + d * (9 + 13 * out * (1 - fade)) * (1 - absf(q) * 0.12), C[3] if i % 2 else C[2], 2) # and a crown of spray where it breaks

## A swing. Fire is all tongues along its outer edge, water a curling wave with foam on it, and grass a row of blades.
func _slash(s: Dictionary) -> void:
	var head: float = 1.0 - pow(1.0 - minf(1, s.t * 2.4), 2); var tail: float = clampf(s.t * 1.7 - 0.62, 0, 1); var fam: String = Elements.FAMILY.get(s.elem, ""); var C: Array = Elements.COLORS[s.elem]; var way := signf(s.a1 - s.a0); var at := func(u: float, r: float) -> Vector2: var a: float = lerpf(s.a0, s.a1, u); return s.p + Vector2(cos(a), sin(a) * 0.82) * r
	if fam == "grass":
		var m := maxi(6, int(absf(s.a1 - s.a0) * s.r / 11.0)); var last: Vector2 = at.call(tail, s.r)
		for i in 15: var q: Vector2 = at.call(lerpf(tail, head, i / 14.0), s.r * 0.96); draw_line(last, q, C[0], 2); last = q
		for i in m + 1:
			var u := lerpf(tail, head, float(i) / m); var a: float = lerpf(s.a0, s.a1, u) ; var body: float = sin(pow(float(i) / m, 0.75) * PI) * (1 - s.t * 0.5); var z: float = s.w * (0.5 + 0.75 * body) * (1.0 if i % 2 else 0.72); if z < 2: continue
			var p: Vector2 = at.call(u, s.r); var d := Vector2(-sin(a), cos(a) * 0.82).normalized() * way; d = (d + Vector2(cos(a), sin(a)) * (0.55 if i % 2 else -0.2)).normalized(); var o := d.orthogonal(); var tip := p + d * z * 1.25; var root := p - d * z * 0.75
			_tri(root - d * 2, tip + d * 2, p + o * (z * 0.42 + 1.4), Color(0.05, 0.05, 0.04)); _tri(root - d * 2, tip + d * 2, p - o * (z * 0.42 + 1.4), Color(0.05, 0.05, 0.04)); _tri(root, tip, p + o * z * 0.4, C[1]); _tri(root, tip, p - o * z * 0.4, C[2]); draw_line(root, tip, C[3] if s.t < 0.4 else C[0], 1)
		return
	var n := 26
	for l in [[1.0, 1], [0.66, 2], [0.3, 3]]:
		var last := []
		for i in n + 1:
			var u := lerpf(tail, head, float(i) / n); var body: float = sin(pow(float(i) / n, 0.7) * PI) * (1 - s.t * 0.6); var jag: float = sin(u * 16 + s.t * 14) * 0.14 if fam == "water" else (sin(u * 31 + s.s + s.t * 26) + sin(u * 57 + s.s)) * 0.2 if fam == "fire" else 0.0
			var w: float = s.w * l[0] * maxf(0, body * (1 + jag)); var q := [at.call(u, s.r - w * 0.72), at.call(u, s.r + w * 0.28)]
			if last.size() and w > 0.6: var c: Color = C[l[1]]; draw_primitive(PackedVector2Array([last[0], last[1], q[1], q[0]]), PackedColorArray([c, c, c, c]), PackedVector2Array())
			last = q
	for i in n + 1:
		var u := lerpf(tail, head, float(i) / n); var body: float = sin(pow(float(i) / n, 0.7) * PI) * (1 - s.t * 0.6); if body < 0.12: continue
		var a: float = lerpf(s.a0, s.a1, u); var e: Vector2 = at.call(u, s.r + s.w * body * 0.24); var d := Vector2(cos(a), sin(a)); var o := d.orthogonal() * way
		if fam == "fire": # tongues, leaning back from where it is going
			var z: float = s.w * body * (0.65 + 0.55 * absf(sin(i * 2.3 + s.s + s.t * 19))); _tri(e - o * 3.4, e + d * z - o * z * 0.7, e + o * 3.4, C[1]); if i % 2: _tri(e - o * 2, e + d * z * 0.6 - o * z * 0.4, e + o * 2, C[2])
		elif fam == "water": # foam along the lip, and drops off the end of it
			var z: float = maxf(1, s.w * 0.2 * body * (1 + 0.4 * sin(i * 2.1 + s.t * 12))); draw_circle(e.round(), z + 1, C[2]); draw_circle((e - Vector2(0.6, 0.8)).round(), z, C[3]); if i % 4 == 0: draw_circle((e + d * s.w * body * (0.5 + s.t * 1.3)).round(), maxf(1, z * 0.5), C[3])
