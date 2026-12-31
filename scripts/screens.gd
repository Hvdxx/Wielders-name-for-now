class_name Screens
extends RefCounted
## The screens of a run: the title, choosing an element, the Hearth, the way there (loading), the three cards, stopping for a moment, and
## how it ended. Each is one function that draws onto the Hud (`h`) and lays out its buttons; what the buttons do is in `press`.

static var small_: Texture2D = load("res://assets/type/icons_small.png")
static var big_: Texture2D = load("res://assets/type/icons_big.png")
static var huge_: Texture2D = load("res://assets/type/icons_huge.png")
static var emblems: Texture2D = load("res://assets/type/emblems.png")
static var cards: Texture2D = load("res://assets/type/cards.png")
static var AT: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/type/icons.json"))
static var sheets := {}
const INK := Color(0.03, 0.025, 0.05)
const PALE := Color("f4ead6")
const DIMMED := Color("988c9c")
const GOLD := Color("f5d27a")
## What each element is, in a line, for whoever is about to choose it; and things worth knowing while you wait.
const ABOUT := {
	"fire": ["Fast fists. Everything burns.", ["Burning foes lose health on their own. Keep hitting to keep them alight.", "White Heat goes there and back through everyone.", "Fire answers water, earth, air, lightning and the dark. Strike as they strike."]],
	"water": ["Long reach. Always flowing.", ["Wet foes are slow. Many gifts of water ask for them.", "Riptide carries a whole crowd with it before it breaks.", "Water answers fire, earth, air, lightning and the dark."]],
	"grass": ["Holds the ground. Heals.", ["Rooted foes cannot come any closer. Stay just out of reach.", "Wild Hunt ties them all to one vine, and then he pulls.", "Earth answers fire, water, air and the dark. Lightning goes to ground."]],
	"wind": ["Never where you looked.", ["Foes in the air cannot fight back. Keep them there.", "Thousand Cuts lands every blow at once, when he comes back.", "Air answers fire, water, earth and lightning. The dark does not notice it."]],
	"volt": ["Jumps from one to the next.", ["Shocked foes pass it on. He likes them close together.", "Lightning Rod comes down on one foe after another.", "Lightning answers water, fire, air and the dark. Earth only shrugs."]],
	"dark": ["Takes what it is owed.", ["Cursed foes are weaker than they look, and he knows it.", "Nightfall puts everything out, and then it is only him.", "The dark answers fire, water, earth and lightning."]],
}

# ------------------------------------------------------------------ pieces
## The signs, in the element's own colours (tools/build_icons.py): 15, 28 or 46 across.
static func _icon(on: CanvasItem, p: Vector2, id: String, e: String, tex: Texture2D, n: int, c: Color) -> void:
	if AT.has(id): on.draw_texture_rect_region(tex, Rect2((p - Vector2(n, n) / 2.0).round(), Vector2(n, n)), Rect2(int(AT[id]) * n, Elements.ALL.find(e) * n, n, n), c)
static func tiny(on: CanvasItem, p: Vector2, id: String, e: String, c := Color.WHITE) -> void: _icon(on, p, id, e, small_, 15, c)
static func token(on: CanvasItem, p: Vector2, id: String, e: String, c := Color.WHITE) -> void: _icon(on, p, id, e, big_, 28, c)
static func huge(on: CanvasItem, p: Vector2, id: String, e: String, c := Color.WHITE) -> void: _icon(on, p, id, e, huge_, 46, c)
## The two arts of a hero, in the same setting. which: 0 the skill, 1 the great one.
static func emblem(on: CanvasItem, p: Vector2, e: String, which: int, c := Color.WHITE) -> void: on.draw_texture_rect_region(emblems, Rect2((p - Vector2(26, 26)).round(), Vector2(52, 52)), Rect2(which * 52, Elements.ALL.find(e) * 52, 52, 52), c)
## A hero off their sheet, as large as you like, moving.
static func figure(h: Hud, who: String, move: String, foot: Vector2, z := 1.0, c := Color.WHITE, face := 1, t := -1.0, below := 9999.0) -> void:
	var I: Dictionary = PixelSprite.INFO[who]; if not I.moves.has(move): move = "idle"
	var m: Array = I.moves[move]; var fr := int(m[0]) + (int(h.game.clock * 10) % int(m[1]) if t < 0 else mini(int(t * int(m[1])), int(m[1]) - 1))
	for q in [["", I.lit[fr]], ["_glow", I.shine[fr]]]:
		if not sheets.has(who + q[0]): sheets[who + q[0]] = load("res://assets/sprites/%s%s.png" % [who, q[0]])
		var f: Array = q[1]; if f[2] < 2: continue
		h.draw_set_transform(foot.round(), 0, Vector2(z * face, z)); var tall: float = minf(f[3], (below - roundf(foot.y)) / z - f[5]); if tall > 0: h.draw_texture_rect_region(sheets[who + q[0]], Rect2(f[4], f[5], f[2], tall), Rect2(f[0], f[1], f[2], tall), c)
	h.draw_set_transform(Vector2.ZERO)
## The room behind a screen, made of the element: bands of its colour, lit from under, with what it is drifting up through them.
static func air(h: Hud, e: String, a := 1.0) -> void:
	var C: Array = Elements.COLORS[e]; var t := h.game.clock
	for i in 30: var u := i / 29.0; h.draw_rect(Rect2(0, i * 12, 640, 12), Color(INK.lerp(C[0], 0.12 + 0.5 * u * u), a))
	for i in 9: var x := i * 80.0 + 24 * sin(t * 0.2 + i * 2.1); var w := 30 + 16 * sin(i * 1.7); h.draw_primitive(PackedVector2Array([Vector2(x - w, 360), Vector2(x + 34 * sin(t * 0.15 + i), 40 + 60 * absf(sin(i * 2.3))), Vector2(x + w, 360)]), PackedColorArray([Color(C[1], 0.16 * a), Color(C[1], 0.0), Color(C[1], 0.16 * a)]), PackedVector2Array())
	h.drift.step(e, h.before, h.pick, t); h.drift.back(h, a); h.living = true
## A plate to put things on: dark, cut at the corners, lit along the top.
static func plate(h: Hud, R: Rect2, c: Color, on := false, a := 0.94) -> void:
	var k := 5.0; h.draw_rect(Rect2(R.position + Vector2(k, 0), R.size - Vector2(k * 2, 0)), Color(INK, a)); h.draw_rect(Rect2(R.position + Vector2(0, k), R.size - Vector2(0, k * 2)), Color(INK, a))
	for i in 7: h.draw_rect(Rect2(R.position + Vector2(2, 2 + i * 4), Vector2(R.size.x - 4, 4)), Color(c, (0.2 if on else 0.09) * (1 - i / 7.0)))
	var e := c if on else Color(c.darkened(0.45), 0.8); var w := 2.0 if on else 1.0
	for q in [Rect2(k, 0, R.size.x - k * 2, w), Rect2(k, R.size.y - w, R.size.x - k * 2, w), Rect2(0, k, w, R.size.y - k * 2), Rect2(R.size.x - w, k, w, R.size.y - k * 2)]: h.draw_rect(Rect2(R.position + q.position, q.size), e)
	for q in [Vector2(k - 2, k - 2), Vector2(R.size.x - k, k - 2), Vector2(k - 2, R.size.y - k), Vector2(R.size.x - k, R.size.y - k)]: h.draw_rect(Rect2(R.position + q, Vector2(2, 2)), e)
static func choice(h: Hud, id: String, R: Rect2, label: String, c: Color, size := 14, under := "") -> bool:
	h.buttons.append({"id": id, "r": R}); var on: bool = h.pick == id; plate(h, R, c, on, 0.86)
	if on: h.draw_rect(Rect2(R.position + Vector2(0, R.size.y / 2 - 7), Vector2(3, 14)), c)
	var y := R.size.y / 2 + size * 0.36 - (8 if under != "" else 0); h.text(R.position + Vector2(R.size.x / 2, y), label, size, Color.WHITE if on else PALE, 1); if under != "": h.text(R.position + Vector2(R.size.x / 2, y + 13), under, 12, c if on else DIMMED, 1)
	return on
## The whole way, room by room, and where you are on it.
static func road(h: Hud, p: Vector2, w: float, n: int, c: Color) -> void:
	var step := w / (Trip.total() - 1)
	for i in Trip.total(): if i: h.draw_rect(Rect2((p + Vector2((i - 1) * step + 3, 0)).round(), Vector2(step - 5, 1)), c if i <= n else Color("3a3446"))
	for i in Trip.total():
		var q := (p + Vector2(i * step, 0)).round(); var z := 4.0 if Trip.is_boss(i) else 2.0; var k := c if i < n else Color.WHITE if i == n else Color("4a4458"); if i == n: z += 1 + sin(h.game.clock * 5) * 0.8
		h.draw_primitive(PackedVector2Array([q + Vector2(0, -z - 1), q + Vector2(z + 1, 0), q + Vector2(0, z + 1), q + Vector2(-z - 1, 0)]), PackedColorArray([k, k, k, k]), PackedVector2Array())

# ------------------------------------------------------------------ the title
## Six doors into six places, cut across the picture at a slant, each with somebody standing in it and their own weather going on behind them. One is
## always open wider than the others; they take turns, or you choose.
const HERE := 6.0         ## seconds each of them has
const FEET := {"kestrel": 18.0, "maren": -2.0, "morrow": -4.0, "juno": -8.0, "ashka": -6.0}
const LOW := 304.0        ## where the doors end and the way in begins
const LEAN := 34.0
static var wide := [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]
static var was := 0.0
static func _edge(x: float, y: float) -> float: return x + LEAN * (0.5 - y / LOW)
static func _slab(a: float, b: float, y0: float, y1: float) -> PackedVector2Array: return PackedVector2Array([Vector2(_edge(a, y0), y0), Vector2(_edge(b, y0), y0), Vector2(_edge(b, y1), y1), Vector2(_edge(a, y1), y1)])
## Somebody, but only as much of them as shows through a door.
static func _through(h: Hud, who: String, move: String, foot: Vector2, z: float, door: PackedVector2Array, c: Color) -> void:
	var I: Dictionary = PixelSprite.INFO[who]; var m: Array = I.moves[move]; var fr := int(m[0]) + int(h.game.clock * 10) % int(m[1])
	for q in [["", I.lit[fr]], ["_glow", I.shine[fr]]]:
		var f: Array = q[1]; if f[2] < 2: continue
		if not sheets.has(who + q[0]): sheets[who + q[0]] = load("res://assets/sprites/%s%s.png" % [who, q[0]])
		var tex: Texture2D = sheets[who + q[0]]; var at := foot.round() + Vector2(f[4], f[5]) * z; var box := _box(Rect2(at, Vector2(f[2], f[3]) * z))
		for p in Geometry2D.intersect_polygons(box, door):
			var uv := PackedVector2Array(); for v in p: uv.append(((v - at) / z + Vector2(f[0], f[1])) / tex.get_size())
			h.draw_colored_polygon(p, c, uv, tex)
static func _box(R: Rect2) -> PackedVector2Array: return PackedVector2Array([R.position, Vector2(R.end.x, R.position.y), R.end, Vector2(R.position.x, R.end.y)])
## What goes on behind each of them. a, b: the sides of the door; k: how far open it is.
static func _place(h: Hud, e: String, a: float, b: float, k: float) -> void:
	var C: Array = Elements.COLORS[e]; var t := h.game.clock; var dot := func(x: float, y: float, s: Vector2, c: Color): if x > _edge(a, y) + 1 and x + s.x < _edge(b, y) - 1 and y > 0 and y + s.y < LOW: h.draw_rect(Rect2(Vector2(x, y).round(), s), c)
	var mid := (a + b) / 2; var w := b - a
	match e:
		"fire": # it is burning, a long way down
			for i in int(w / 6): var x := a + 4 + i * 6; for l in 3: var hh := (54.0 - l * 15) * (0.55 + 0.45 * sin(i * 1.7 + t * (3 + l))) * (0.6 + 0.4 * k); dot.call(x + LEAN * -0.4, LOW - hh, Vector2(6, hh - 1), Color(C[mini(l, 2)], 0.45))
			for i in 16: var u := fmod(t * (0.16 + 0.1 * Aura.h(i)) + Aura.h(i * 3), 1.0); dot.call(a + w * Aura.h(i * 7) + sin(t * 2 + i) * 6, LOW - u * 300, Vector2(2, 2), Color(C[3] if i % 3 else C[2], 1 - u))
		"water": # rain, and it is rising
			for i in 26: var u := fmod(t * (0.9 + 0.5 * Aura.h(i)) + Aura.h(i * 3), 1.0); dot.call(a + w * Aura.h(i * 7) - u * 16, u * 300, Vector2(1, 9 + 6 * Aura.h(i)), Color(C[2], 0.5))
			for x in range(int(a) - 20, int(b) + 20, 4): for l in 3: var y := LOW - 40 + l * 15 + 5 * sin(x * 0.045 + t * (1.4 - l * 0.3) + l * 2); dot.call(x, y, Vector2(4, 15), Color(C[1], 0.5)); dot.call(x, y, Vector2(4, 2), Color(C[3 if l == 0 else 2], 0.7))
		"grass": # stone, one on another, and what grows between them
			for i in 14: var y := LOW - 22 - i / 4 * 21; var x := a - 14 + (i % 4) * (w / 3.2) + (i / 4 % 2) * 14; var s := Vector2(w / 3.6 + 6 * Aura.h(i), 19); for q in int(s.x / 5): dot.call(x + q * 5, y, Vector2(5, s.y), Color(0.27, 0.22, 0.17).lightened(0.05 * (i % 3))); dot.call(x + q * 5, y, Vector2(5, 2), Color(C[1], 0.9) if (q + i) % 3 else Color(0.5, 0.42, 0.32))
			for i in 9: var y := fmod(t * (12 + i * 2) + i * 47, 300.0); dot.call(a + w * Aura.h(i * 7) + 14 * sin(t + i), y, Vector2(4, 2) if sin(t * 3 + i) > 0 else Vector2(2, 3), C[2 if i % 3 else 3])
		"wind": # above everything
			for i in 7: var z := 0.6 + 0.7 * Aura.h(i * 3); var x := fposmod(Aura.h(i) * 400 + t * (6 + 8 * z), w + 160) - 80; for q in [[0, 0, 74, 7], [8, -7, 52, 7], [17, -13, 30, 6]]: for n in int(q[2] * z / 6): dot.call(a + x + q[0] * z + n * 6, 70 + i * 33 + q[1] * z, Vector2(6, q[3] * z), Color(C[3], 0.16))
			for n in 3: var p := Vector2(a + fposmod(t * 26 - n * 15, w + 60) - 30, 126 + absf(n - 1) * 8); var up := 3 if sin(t * 9 + n * 1.3) > 0 else -1; for s in [-1, 1]: dot.call(p.x + s * 2, p.y, Vector2(2, 1), C[3]); dot.call(p.x + s * 4, p.y - up, Vector2(2, 1), C[3])
		"volt": # it is not raining yet
			for i in 11: var y := 22.0 + i * 7; var x0 := a - 20 + fposmod(Aura.h(i) * 90 + t * (3 + i % 3), w * 0.5); var L := w * (0.35 + 0.5 * Aura.h(i * 5)); for n in int(L / 4): dot.call(x0 + n * 4, y, Vector2(4, 6 if n > 2 and n < int(L / 4) - 3 else 3), Color(INK, 0.34))
			var beat := floorf(t / 2.6); var u := (t / 2.6 - beat) * 2.6; if u < 0.3: var x := lerpf(a + 26, b - 26, Aura.h(beat * 5)); Arc.draw(h, Arc.make(Vector2(_edge(x, 60), 60), Vector2(_edge(x, LOW), LOW), int(beat) * 3 + int(u * 14), 5, 0.08), C, (1 - u / 0.3) * (0.4 + 0.5 * k), 2.4, false)
			for i in 6: var q := fmod(t * 0.5 + Aura.h(i), 1.0); dot.call(a + w * Aura.h(i * 7), LOW - q * 120, Vector2(1, 4), Color(C[2], 1 - q))
		"dark": # something large, with something in front of it
			var o := Vector2(_edge(mid, 120), 126); for i in 40: var g := TAU * i / 40; var r := 46.0 + 3 * sin(g * 5 + t); dot.call(o.x + cos(g) * r, o.y + sin(g) * r, Vector2(3, 3), C[2 if i % 4 else 3])
			for i in 14: var u := fmod(t * 0.07 + Aura.h(i * 3), 1.0); dot.call(a + w * Aura.h(i * 7) + 8 * sin(t + i), LOW - u * 260, Vector2(3, 3), Color(C[1 + i % 2], sin(u * PI)))
static func title(h: Hud) -> void:
	var g := h.game; var L := (g.lean * 10).round(); var t := g.clock; var dt := clampf(t - was, 0, 0.05); was = t; h.chosen = clampi(h.chosen, 0, 5)
	if t - maxf(h.turned_, h.touched_t) > HERE and h.pick not in ["options", "help"]: h.chosen = (h.chosen + 1) % Kit.ORDER.size(); h.turned_ = t
	var n := Kit.ORDER.size(); var all := 0.0; for i in n: wide[i] = move_toward(wide[i], 1.0 if i == h.chosen else 0.0, dt * 3.2); all += smoothstep(0.0, 1.0, wide[i])
	h.draw_rect(Rect2(0, 0, 640, 360), INK); var x := -LEAN / 2 - 4; var room := 640.0 + LEAN + 8; var thin := (room - 150.0 * all) / n; var now_: String = Kit.HEROES[Kit.ORDER[h.chosen]].elem
	h.drift.step(now_, h.before, h.pick, t); h.living = true; var mid := 320.0
	for i in n:
		var who: String = Kit.ORDER[i]; var e: String = Kit.HEROES[who].elem; var C: Array = Elements.COLORS[e]; var k := smoothstep(0.0, 1.0, float(wide[i])); var a := x; var b := x + thin + 150.0 * k; x = b
		for q in 19: var u := q / 18.0; h.draw_colored_polygon(_slab(a, b, q * 16.0, (q + 1) * 16.0), C[0].darkened(0.55).lerp(C[0].lerp(C[1], 0.35 + 0.3 * k), u * u * (0.6 + 0.4 * k)))
		_place(h, e, a, b, k)
		var c := (a + b) / 2 + (1 - k) * (14.0 if i == 0 else -10.0 if i == n - 1 else 0.0); var door := _slab(a + 1, b - 1, 0, LOW); if k > 0.05: h.draw_texture_rect(Game.haze, Rect2(c - 90, 80, 180, 200), false, Color(C[2], 0.22 * k))
		_through(h, who + "_big", "idle", Vector2(c + FEET.get(who, 0.0) * k - L.x * k, 268), 2.0, door, Color(0.42, 0.40, 0.50).lerp(Color.WHITE, k))
		for q in 5: h.draw_colored_polygon(_slab(a, b, LOW - (q + 1) * 13, LOW), Color(INK, 0.24 * (0.5 + 0.5 * k)))
		h.draw_line(Vector2(_edge(b, 0), 0), Vector2(_edge(b, LOW), LOW), INK, 5.0); if k > 0.3: for s in [a + 4, b - 4]: h.draw_line(Vector2(_edge(s, 0), 0), Vector2(_edge(s, LOW), LOW), Color(C[2], k), 1.0)
		h.stands[who] = Rect2(a, 0, b - a, LOW); if i == h.chosen: mid = c
		if k < 0.5: h.sign_(Vector2(_edge(c, 284) - 7, 276), e, C[2], 2.0)
	var now: Dictionary = Kit.HEROES[Kit.ORDER[h.chosen]]; h.runes(Vector2(clampf(mid - 14, 100, 540), 284), now.say, now_, 1, clampf((t - h.turned_) * 3, 0, 1), 1.0); h.text(Vector2(clampf(mid - 14, 104, 536), 299), ABOUT[now_][0], 12, PALE, 1)
	for i in 9: h.draw_rect(Rect2(0, i * 9, 640, 9), Color(INK, 0.7 * (1 - i / 9.0)))
	h.draw_texture_rect(Game.haze, Rect2(150, -36, 340, 140), false, Color(INK, 0.7)); h.draw_texture_rect_region(Hud.logo, Rect2(Vector2(190, 6) - L * 0.4, Vector2(260, 75)), Rect2(0, int(t * 7) % 4 * 116, 400, 116))
	h.draw_rect(Rect2(0, LOW, 640, 60), INK); h.draw_rect(Rect2(0, LOW, 640, 1), Elements.color(now_, 1)); h.draw_rect(Rect2(0, LOW, 640 * clampf((t - maxf(h.turned_, h.touched_t)) / HERE, 0, 1), 1), Elements.color(now_, 3))
	var y := 311.0; var X := 14.0; var c2 := Elements.color(now_, 2)
	if Save.has_run("trip"):
		var r: Dictionary = Save.run if Save.slot == "trip" else Save.slots.trip; var e2: String = Kit.HEROES[r.hero].elem; choice(h, "go", Rect2(X, y, 190, 34), "Continue", Elements.color(e2, 2), 16, " "); var el: String = Kit.HEROES[r.hero].say.capitalize(); var tail := "room %d of %d" % [int(r.trip.n) + 1, Trip.total()]; var W := Fx.face(e2, 16).get_string_size(el, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 6 + Fx.small.get_string_size(tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; var x_ := X + 95 - W / 2; x_ += h.called(Vector2(x_, y + 29), el, e2, 16, Elements.color(e2, 2)) + 6; h.text(Vector2(x_, y + 29), tail, 12, PALE); X += 196
		for q in [["new", "New run", 104], ["wander", "Open world", 104], ["options", "Options", 88], ["help", "How to play", 104]]: choice(h, q[0], Rect2(X, y, q[2], 34), q[1], c2 if q[0] == "new" else GOLD, 14 if q[0] == "new" else 12); X += q[2] + 5
	else: for q in [["new", "Play", 220], ["wander", "Open world", 130], ["options", "Options", 110], ["help", "How to play", 134]]: choice(h, q[0], Rect2(X, y, q[2], 34), q[1], c2 if q[0] == "new" else GOLD, 18 if q[0] == "new" else 12); X += q[2] + 6
	h.text(Vector2(320, 357), "Pick a door with Q and E, or a click" if not g.touch.on else "Tap a door", 12, DIMMED, 1)

# ------------------------------------------------------------------ choosing an element
static func choose(h: Hud) -> void:
	var who: String = Kit.ORDER[h.chosen]; var k: Dictionary = Kit.HEROES[who]; var e: String = k.elem; var C: Array = Elements.COLORS[e]; var c: Color = C[2]; var t := h.game.clock; var u := clampf((t - h.turned_) * 4, 0, 1); air(h, e)
	h.text(Vector2(24, 26), "CHOOSE YOUR ELEMENT", 12, DIMMED); h.runes(Vector2(24, 62), k.say, e, 0, 1.0, 1.2); var nw := h.called(Vector2(26, 82), k.name.capitalize(), e, 24, c); h.text(Vector2(34 + nw, 81), ABOUT[e][0], 13, PALE)
	# whoever it is, close to, with what they carry in their hands
	h.draw_texture_rect(Game.haze, Rect2(196, 20, 270, 270), false, Color(C[1], 0.55)); h.draw_texture_rect(Game.haze, Rect2(240, 252, 190, 32), false, Color(0, 0, 0, 0.85)); var arm: int = h.holding
	figure(h, who + "_big", ["idle", "idle1", "idle2"][arm], Vector2((334 if who != "kestrel" else 362) + (1 - u) * 26, 268), 2.0, Color(1, 1, 1, u))
	# the two things only they can do
	var y := 92.0
	for q in 2: var words: String = [Trees.WORDS[e].root[1].get_slice(". ", 1), Trees.WORDS[e].great[1].trim_prefix("I. ")][q]; emblem(h, Vector2(46, y + 26), e, q); h.text(Vector2(80, y + 10), [k.skill.name, Kit.ARTS[who].great.name][q], 13, Color.WHITE); h.para(Vector2(80, y + 25), words, 156, 12, Color("d0c4d2")); y += maxf(66, 32 + Fx.cut(12).get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, 156, Fx.fit(12)).y)
	var M := Save.meta; var best := int(M.best.get(e, 0)); h.text(Vector2(24, 272), "Finished %d times" % int(M.wins[e]) if int(M.wins.get(e, 0)) > 1 else "Finished once" if int(M.wins.get(e, 0)) == 1 else "Best: room %d of %d" % [mini(best + 1, Trip.total()), Trip.total()] if best else "Not tried yet", 12, GOLD if int(M.wins.get(e, 0)) > 0 else DIMMED)
	# how it stands with the others, and what they can carry
	var X := 456.0; h.text(Vector2(X, 26), "REACTS WITH", 12, DIMMED); var x := X
	for q in Elements.ALL: if Elements.answers(e, q) != "": h.sign_(Vector2(x, 32), q, Elements.color(q, 2), 1.0); x += 22
	h.text(Vector2(X, 58), "Strike as they strike,", 12, Color("d0c4d2")); h.text(Vector2(X, 70), "and it hits them instead", 12, Color("d0c4d2"))
	for q in 3: var v: float = [k.hp / 120.0, _reach(k) / 150.0, k.speed / 190.0][q]; h.text(Vector2(X, 90 + q * 14), ["Health", "Reach", "Speed"][q], 12, DIMMED); for i in 10: h.draw_rect(Rect2(X + 52 + i * 11, 82 + q * 14, 9, 6), c if i < roundi(v * 10) else Color(1, 1, 1, 0.1))
	for q in 3: var R := Rect2(X + q * 57, 128, 54, 20); h.buttons.append({"id": "w%d" % q, "r": R}); plate(h, R, c, q == arm, 0.86); h.text(R.position + Vector2(27, 14), ["First", "Second", "Third"][q], 12, Color.WHITE if q == arm else PALE if Arms.open_(who, q, Save.meta) else DIMMED.darkened(0.3), 1)
	h.text(Vector2(X, 164), Arms.ALL[who][arm].name, 13, Color.WHITE); h.para(Vector2(X, 177), Arms.ALL[who][arm].say if Arms.open_(who, arm, Save.meta) else "Win it at a proving, and you can begin with it", 168, 12, Color("d0c4d2") if Arms.open_(who, arm, Save.meta) else GOLD)
	choice(h, "begin", Rect2(X, 204, 168, 28), "Begin", c, 18); choice(h, "hearth", Rect2(X, 238, 168, 34), "The Hearth", c, 13, "%d %s" % [int(M.bank.get(e, 0)), Spoils.called(e, int(M.bank.get(e, 0)))])
	# all of them, along the bottom, with room for the ones still to come
	var n := Kit.ORDER.size(); var w := minf(80, 610.0 / maxi(n, 7)); var x0 := 320 - (n * w) / 2
	for i in n:
		var id: String = Kit.ORDER[i]; var q: String = Kit.HEROES[id].elem; var R := Rect2(x0 + i * w + 3, 282, w - 6, 46); var on := i == h.chosen; plate(h, R, Elements.color(q, 2), on or h.pick == str(i), 0.8); h.buttons.append({"id": str(i), "r": R}); h.sign_(R.position + Vector2(R.size.x / 2 - 7, 9 - (2 if on else 0)), q, Elements.color(q, 2) if on else Elements.color(q, 1), 2.0); h.called(R.position + Vector2(R.size.x / 2, 41), Kit.HEROES[id].say.capitalize(), q, 16, Color.WHITE if on else DIMMED, 1)
	choice(h, "back", Rect2(16, 336, 70, 20), "Back", c, 12)
## How far above their feet the top of them is.
static func _top(who: String) -> float: var I: Dictionary = PixelSprite.INFO[who]; return I.lit.slice(0, 10).reduce(func(a, f): return minf(a, f[5]), 0.0)
static func _reach(k: Dictionary) -> float: return k.combo.slice(0, 3).reduce(func(a, b): return maxf(a, b.reach), 0.0)

## What an element's treasure buys, for good.
static func hearth(h: Hud) -> void:
	var who: String = Kit.ORDER[h.chosen]; var e: String = Kit.HEROES[who].elem; var c := Elements.color(e, 2); air(h, e); var M := Save.meta; var have := int(M.bank.get(e, 0)); var H: Dictionary = M.hearth.get(e, {})
	h.runes(Vector2(320, 44), "THE HEARTH", h.way_(e), 1); h.text(Vector2(320, 62), "What %s keeps, whether you live or not. You have %d %s." % [Kit.HEROES[who].say.capitalize(), have, Spoils.called(e, have)], 12, PALE, 1); var i := 0
	for id in Gifts.HEARTH:
		var q: Dictionary = Gifts.HEARTH[id]; var n := int(H.get(id, 0)); var cost := Gifts.price(id, n); var R := Rect2(130, 78 + i * 47, 380, 42); var on: bool = h.pick == id; h.buttons.append({"id": id, "r": R}); plate(h, R, c, on); token(h, R.position + Vector2(24, 21), {"body": "bark", "will": "fever", "luck": "gift", "head": "speed", "last": "cauterize"}[id], e)
		h.text(R.position + Vector2(48, 17), q.name, 14, Color.WHITE if on else PALE); h.text(R.position + Vector2(48, 32), q.say, 12, Color("c0b4c4"))
		for k in q.cost.size(): h.draw_rect(Rect2(R.position + Vector2(366 - (q.cost.size() - k) * 10, 9), Vector2(8, 4)), c if k < n else Color(1, 1, 1, 0.16))
		h.text(R.position + Vector2(366, 33), "All of it" if cost < 0 else "%d" % cost if have < cost else "Take for %d" % cost, 13, GOLD if cost >= 0 and have >= cost else DIMMED, 2)
		i += 1
	choice(h, "back", Rect2(285, 320, 70, 22), "Back", c, 12)

# ------------------------------------------------------------------ the way there
## The land you are going to goes by behind you while you run to it.
static var lands := {}
static func _land_(n: String) -> Texture2D:
	if not lands.has(n): lands = {} if lands.size() > 6 else lands; lands[n] = load("res://assets/scenery/%s.png" % n)
	return lands[n]
static func loading(h: Hud) -> void:
	var g := h.game; var t := g.load_t; var trip := g.trip != null; var e: String = g.hero.kit.elem; var C: Array = Elements.COLORS[e]; var k := clampf(t / Hud.LOADING, 0, 1); var here: Dictionary = World.REGIONS.filter(func(q): return q.land == Trip.land_of(int(Save.run.trip.n)))[0] if trip else g.world.region(g.hero.position.x); h.living = false
	for l in [["sky", 6.0, 0.0], ["far", 40.0, -30.0], ["mid", 100.0, -34.0], ["near", 210.0, -44.0]]:
		var tex := _land_("%s_%s" % [here.land, l[0]]); var w := float(tex.get_width()); var x := fmod(200.0 + t * l[1], w); var a := minf(640, w - x); h.draw_texture_rect_region(tex, Rect2(0, l[2], a, 360), Rect2(x, 0, a, 360)); if a < 640: h.draw_texture_rect_region(tex, Rect2(a, l[2], 640 - a, 360), Rect2(0, 0, 640 - a, 360))
	h.draw_rect(Rect2(0, 0, 640, 360), Color(INK.lerp(C[0], 0.25), 0.34)); for i in 12: h.draw_rect(Rect2(0, i * 7, 640, 7), Color(INK, 0.7 * (1 - i / 12.0)))
	var y0 := 268.0; h.draw_rect(Rect2(0, y0, 640, 100), INK); h.draw_rect(Rect2(0, y0, 640, 2), C[1])
	for i in 40: var x := fposmod(i * 17.0 - t * 330, 680) - 20; var z := 2 + 5 * Aura.h(i * 3.1); h.draw_rect(Rect2(x, y0 - z, 2, z + 1).abs(), Color("2c2836") if i % 3 else C[0])
	h.draw_texture_rect(Game.haze, Rect2(210, 80, 240, 220), false, Color(C[1], 0.4)); h.draw_texture_rect(Game.haze, Rect2(262, y0 - 8, 130, 18), false, Color(0, 0, 0, 0.8))
	figure(h, g.hero.id + "_big", "sprint", Vector2(328, y0 + 2), 2.0, Color.WHITE, 1, fmod(t * 1.7, 1.0))
	h.runes(Vector2(24, 44), here.name.trim_prefix("THE "), h.way_(e), 0, 1.0, 1.0); var tips: Array = ABOUT[e][1]; h.text(Vector2(320, 294), tips[h.scene % tips.size()], 12, PALE, 1)
	if trip: road(h, Vector2(140, 316), 360, int(Save.run.trip.n), C[2])
	h.draw_rect(Rect2(140, 336, 360, 4), Color(1, 1, 1, 0.12)); h.draw_rect(Rect2(140, 336, 360 * k, 4), C[2]); h.draw_rect(Rect2(140 + 360 * k - 3, 334, 3, 8), Color.WHITE)
	if t < 0.3: h.draw_rect(Rect2(0, 0, 640, 360), Color(INK, 1 - t * 3.3))

# ------------------------------------------------------------------ three cards
static func draft(h: Hud) -> void:
	var g := h.game; var q: Dictionary = Save.run.trip; var e: String = g.hero.kit.elem; var c := Elements.color(e, 2); var t := g.clock - h.since; air(h, e, 0.86 * clampf(t * 4, 0, 1)); var n: int = q.offers.size(); var row := Elements.ALL.find(e)
	h.runes(Vector2(320, 40), {"art": "A NEW MOVE", "fire": "MAKE IT STRONGER" if q.offers.all(func(o): return o.has("gift") and q.gifts.has(o.gift)) else "CHOOSE A GIFT", "boss": "SPOILS", "duel": "SPOILS"}.get(q.kind, "CHOOSE A GIFT"), h.way_(e), 1, 1.0, 1.0, t)
	for i in n:
		var o: Dictionary = q.offers[i]; var u := 1 - pow(1 - clampf(t * 3.2 - i * 0.35, 0, 1), 3.0); var at := Vector2(320 - n * 103.0 + i * 206 + 3, 54); var id := "card%d" % i; var on: bool = h.pick == id; var art: bool = o.has("art"); if u <= 0: h.buttons.append({"id": id, "r": Rect2(at + Vector2(12, 18), Vector2(176, 210))}); continue
		match e: # each of them comes the way its element comes, and does not keep still afterwards
			"fire": at.y += (1 - u) * 90 + (sin(g.clock * 21 + i) * 0.6 if on else 0.0)
			"water": at += Vector2((1 - u) * -120, sin(g.clock * 1.7 + i * 1.3) * 2.5 + (1 - u) * 60 * sin(u * 6))
			"grass": at.y += -(1 - u) * 230 + sin(g.clock * 1.2 + i) * 1.4
			"wind": at += Vector2((1 - u) * -460 + sin(g.clock * 1.9 + i * 0.8) * 3.0, sin(g.clock * 2.6 + i) * 1.2)
			"volt": if u < 1 and int(g.clock * 30) % 2: at += Vector2(randf_range(-5, 5), 0)
			"dark": at.y += (1 - u) * 260 + sin(g.clock * 1.4 + i * 2) * 2
		if on: at.y -= 4
		at = at.round(); h.buttons.append({"id": id, "r": Rect2(at + Vector2(12, 18), Vector2(176, 210))}); var a := clampf(u * 2, 0, 1); var rare := 0 if art else Gifts.rare(e, o.gift); var edge: Color = c if art or rare == 0 else Gifts.SHINE[rare]
		if on: h.draw_texture_rect(Game.haze, Rect2(at + Vector2(-46, -40), Vector2(292, 320)), false, Color(Elements.color(e, 1), 0.75))
		h.draw_texture_rect_region(cards, Rect2(at, Vector2(200, 240)), Rect2(0, row * 240, 200, 240), Color(1, 1, 1, a) if on else Color(0.74, 0.74, 0.8, a)); h.draw_texture_rect_region(cards, Rect2(at, Vector2(200, 240)), Rect2(200, row * 240, 200, 240), Color(1, 1, 1, a * (0.7 + 0.3 * sin(g.clock * 6 + i))))
		var m := at + Vector2(100, 68); h.draw_texture_rect(Game.haze, Rect2(m - Vector2(44, 44), Vector2(88, 88)), false, Color(edge, 0.55 if on else 0.3)); huge(h, m + Vector2(0, sin(g.clock * 2.4 + i) * 1.5 if on else 0.0), o.art if art else Gifts.ALL[e][o.gift].does, e, Color(1, 1, 1, a))
		if u < 0.97: continue # nothing to read until it has stopped moving
		var name_: String = Trees.WORDS[e][o.art][0].capitalize() if art else Gifts.ALL[e][o.gift].name; var say: String = Trees.WORDS[e][o.art][1] if art else Gifts.say(e, o.gift, int(q.gifts.get(o.gift, 0)) + 1); var have := 0 if art else int(q.gifts.get(o.gift, 0))
		h.text(at + Vector2(100, 110), name_, 16, Color.WHITE, 1); var fork: String = Gifts.other(o.art) if art else ""
		h.text(at + Vector2(100, 124), "One or the other" if fork != "" else "Move" if art else "A bargain" if Gifts.ALL[e][o.gift].get("cost", false) else "%s%s" % [Gifts.RARITY[rare].capitalize() + ("  " if rare else ""), "Rank %d to %d" % [have, have + 1] if have else "New"], 12, edge if fork == "" else GOLD, 1)
		h.para(at + Vector2(24, 142), say, 152, 12, Color("ece2ea"), HORIZONTAL_ALIGNMENT_CENTER)
		if not art: for k in 3: h.draw_rect(Rect2(at + Vector2(82 + k * 13, 202), Vector2(10, 4)), edge if k < have else Color.WHITE if k == have and fmod(g.clock, 0.8) < 0.5 else Color(1, 1, 1, 0.15))
		if fork != "" and i > 0 and q.offers[i - 1].get("art", "") == fork and t > 0.7: var p := Vector2(at.x - 3, 176); h.draw_texture_rect(Game.haze, Rect2(p - Vector2(26, 26), Vector2(52, 52)), false, INK); h.draw_texture_rect(Game.haze, Rect2(p - Vector2(20, 20), Vector2(40, 40)), false, INK); h.text(p + Vector2(0, 5), "or", 16, GOLD, 1)
	if q.kind != "fire": choice(h, "roll", Rect2(250, 302, 140, 22), "Others  (%d left)" % int(q.rolls), c if int(q.rolls) > 0 else DIMMED, 12)
	road(h, Vector2(140, 340), 360, int(q.n), c)

# ------------------------------------------------------------------ stopping
static func paused(h: Hud) -> void:
	var g := h.game; var q: Dictionary = Save.run.trip; var H := g.hero; var e: String = H.kit.elem; var C: Array = Elements.COLORS[e]; var c: Color = C[2]; var t := g.clock; var up := clampf((t - h.since) * 3.4, 0, 1); up = 1 - pow(1 - up, 3); air(h, e, 0.93)
	var O := Vector2(318, 172); var R0 := 144.0 * lerpf(0.8, 1.0, up)
	# the whole of the way, bent round into a ring: it starts low on the left, and it closes when it is over
	h.draw_texture_rect(Game.haze, Rect2(O - Vector2(170, 170), Vector2(340, 340)), false, Color(C[1], 0.42)); var n := Trip.total()
	var at := func(i: float, r: float) -> Vector2: var g_ := deg_to_rad(-228 + 276.0 * i / (n - 1)); return O + Vector2(cos(g_) * 1.06, sin(g_)) * r
	for i in (n - 1) * 5: if i / 5.0 / (n - 1) < up: h.draw_rect(Rect2((at.call(i / 5.0, R0) - Vector2(1, 1)).round(), Vector2(2, 2)), c if i / 5.0 < int(q.n) else Color("3a3446"))
	for i in n:
		if float(i) / (n - 1) > up: break
		var p: Vector2 = at.call(i, R0); var z := 5.0 if Trip.is_boss(i) else 2.5; var k: Color = c if i < int(q.n) else Color.WHITE if i == int(q.n) else Color("5a5468"); if i == int(q.n): z += 1.5 + sin(t * 5); h.draw_texture_rect(Game.haze, Rect2(p - Vector2(16, 16), Vector2(32, 32)), false, Color(C[3], 0.6))
		h.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -z - 2), p + Vector2(z + 2, 0), p + Vector2(0, z + 2), p + Vector2(-z - 2, 0)]), INK); h.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -z), p + Vector2(z, 0), p + Vector2(0, z), p + Vector2(-z, 0)]), k)
	# down the left, the way out of here
	h.runes(Vector2(20, 40), "PAUSED", h.way_(e), 0, up); var y := 56.0
	for b in [["resume", "Resume"], ["options", "Options"], ["help", "How to play"], ["leave", "Save and leave"], ["quit", "End this run"]]: choice(h, b[0], Rect2(20 - (1 - up) * 60, y, 128, 25), b[1] if b[0] != "quit" or not h.sure else "Sure? It is over", c if b[0] != "quit" else Color("ff8a78"), 13); y += 30
	# whoever it is, in the middle of it, and what they have been given going slowly round them on a thread
	figure(h, H.id + "_big", ["idle", "idle1", "idle2"][H.arm], O + Vector2(FEET.get(H.id, 0.0), 116), 2.0); var word := ""; var name_ := ""; var m: int = q.gifts.size(); var i_ := 0; var last := Vector2.INF
	for id in q.gifts:
		var g_ := deg_to_rad(-212 + (244.0 * i_ / maxf(1, m - 1) if m > 1 else 32.0)) + 0.02 * sin(t * 0.8 + i_); var p := O + Vector2(cos(g_) * 1.12, sin(g_)) * 104 * up; var on: bool = h.pick == "g_" + id; var rare := Gifts.rare(e, id); var edge: Color = c if rare == 0 else Gifts.SHINE[rare]
		if last != Vector2.INF: h.draw_line(last, p, Color(c, 0.28), 1.0)
		last = p; h.buttons.append({"id": "g_" + id, "r": Rect2(p - Vector2(14, 14), Vector2(28, 28))}); h.draw_circle(p, 16 if on else 14, INK); h.draw_arc(p, 16 if on else 14, 0, TAU, 28, edge if on else Color(edge, 0.6), 2.0 if on else 1.0); token(h, p, Gifts.ALL[e][id].does, e)
		for k in int(q.gifts[id]): h.draw_rect(Rect2((p + Vector2(-7 + k * 5, 15)).round(), Vector2(4, 3)), edge)
		if on: name_ = Gifts.ALL[e][id].name; word = Gifts.say(e, id, int(q.gifts[id]))
		i_ += 1
	h.text(Vector2(20, 224), "Room %d of %d" % [int(q.n) + 1, n], 13, Color.WHITE); h.text(Vector2(20, 239), World.REGIONS.filter(func(w): return w.land == Trip.land_of(q.n))[0].name.capitalize(), 12, DIMMED); h.text(Vector2(20, 256), "%d foes behind you" % int(q.kills), 12, DIMMED)
	# down the right, what they are and what they carry
	var X := 492.0; var me: Dictionary = H.team[0]; h.called(Vector2(X, 34), H.kit.name.capitalize(), e, 24, Color.WHITE); h.sign_(Vector2(606, 22), e, c, 2.0); var row := 52.0
	for s in [["Health", "%d of %d" % [int(ceil(me.hp)), int(me.max)]], ["Damage", "+%d%%" % int(round((g.might() * (1 + g.mods.dmg) * (1 + 0.05 * g.trip.grown("will")) - 1) * 100))], ["Critical", "%d%%" % int(round((Kit.CRIT.chance + g.mods.crit) * 100))]]: h.text(Vector2(X, row), s[0], 12, DIMMED); h.text(Vector2(624, row), s[1], 12, PALE, 2); row += 15
	row = 100
	for k in 3: # what they can have in their hands
		var R := Rect2(X, row, 132, 24); var got := Arms.mine(H.id, k, Save.run); h.buttons.append({"id": "arm%d" % k, "r": R}); var on: bool = h.pick == "arm%d" % k; plate(h, R, c, k == H.arm or on); h.text(R.position + Vector2(66, 16), Arms.ALL[H.id][k].name if got else "Not won yet", 12, Color.WHITE if k == H.arm else PALE if got else DIMMED.darkened(0.25), 1); row += 28
		if on: name_ = Arms.ALL[H.id][k].name; word = Arms.ALL[H.id][k].say + (". In your hands" if k == H.arm else ". Choose it to change" if got else ". Behind a door with this sign: a proving")
	h.text(Vector2(X, 202), "Moves", 12, DIMMED); var L: Array = Save.run.learned[e]
	for k in L.size(): var id: String = L[k]; var R := Rect2(X + k % 5 * 27, 208 + k / 5 * 25, 24, 23); h.buttons.append({"id": "m_" + id, "r": R}); plate(h, R, c, h.pick == "m_" + id); tiny(h, R.get_center(), id, e)
	if h.pick.begins_with("m_"): name_ = Trees.WORDS[e][h.pick.substr(2)][0].capitalize(); word = Trees.WORDS[e][h.pick.substr(2)][1]
	if name_ == "": name_ = Arms.ALL[H.id][H.arm].name if m else "Nothing given yet"; word = Arms.ALL[H.id][H.arm].say + ". Point at anything to read it." if m else "Clear a room, and the first of your gifts will hang here."
	var P := Rect2(20, 302, 604, 46); plate(h, P, c); h.text(P.position + Vector2(12, 18), name_, 14, Color.WHITE); h.para(P.position + Vector2(12, 34), word, 580, 12, Color("d8ccd4"))

# ------------------------------------------------------------------ how it ended
static func ended(h: Hud, won: bool) -> void:
	var g := h.game; var q: Dictionary = h.ending; if q.is_empty(): return
	var t := g.clock - h.end_at; var k := clampf((t - 0.3) * 1.4, 0, 1); var e: String = q.elem; var c := Elements.color(e, 2); air(h, e, k * (0.97 if not won else 0.9)); if k <= 0: return
	h.draw_texture_rect(Game.haze, Rect2(10, 120, 280, 230), false, Color(Elements.color(e, 1), 0.45 * k)); h.draw_texture_rect(Game.haze, Rect2(60, 292, 180, 30), false, Color(0, 0, 0, 0.8 * k)); figure(h, g.hero.id + "_big", "victory" if won else "fall", Vector2(150, 316), 2.0, Color(1, 1, 1, k), 1, clampf(t / 0.9, 0, 0.99) if not won else fmod(t / 1.3, 1.0))
	h.runes(Vector2(24, 52), "BALANCE" if won else "THE RUN ENDS", e if not won else "stone", 0, k, 1.4, t - 0.3); var F: Dictionary = g.fall
	h.text(Vector2(26, 74), "The Warden rests. %s was enough." % Kit.HEROES[g.hero.id].say.capitalize() if won else "%s stopped you in %s" % [F.get("by", "Something").capitalize(), World.REGIONS.filter(func(w): return w.land == q.land)[0].name.capitalize()], 13, Color(PALE, k)); if not won and F.get("do", "") != "": h.text(Vector2(26, 90), "Next time: " + F.do, 12, Color(Color("ff9a88"), k))
	var X := 316.0; road(h, Vector2(X, 116), 300, int(q.n), c); var rows := [["Rooms", "%d of %d%s" % [q.n, Trip.total(), "   your best" if q.best else ""]], ["Foes", str(q.kills)], ["Time", "%d:%02d" % [int(q.time) / 60, int(q.time) % 60]]]
	for i in rows.size(): h.text(Vector2(X, 140 + i * 16), rows[i][0], 12, Color(DIMMED, k)); h.text(Vector2(X + 60, 140 + i * 16), rows[i][1], 12, Color(PALE, k))
	var got := int(minf(1, maxf(0, t - 0.8) / 1.2) * int(q.got)); h.text(Vector2(X, 196), "+%d %s for the Hearth" % [got, Spoils.called(e, 2)], 14, Color(GOLD, k)); var i := 0
	for id in q.gifts: if i < 12: tiny(h, Vector2(X + 9 + i * 25, 218), Gifts.ALL[e][id].does, e, Color(1, 1, 1, k)); i += 1
	if t < 1.0: return
	choice(h, "again", Rect2(X, 240, 300, 30), "Again, with " + Kit.HEROES[g.hero.id].say.capitalize(), c, 16); choice(h, "hearth", Rect2(X, 275, 148, 26), "The Hearth", c, 13); choice(h, "other", Rect2(X + 152, 275, 148, 26), "Another element", c, 13); choice(h, "leave", Rect2(X, 306, 300, 22), "Title", c, 12)

# ------------------------------------------------------------------ options, and how to play
static func _here(h: Hud) -> String: return h.game.hero.kit.elem if h.from == "paused" else Kit.HEROES[Kit.ORDER[h.chosen]].elem
static func options(h: Hud) -> void:
	var e := _here(h); var c := Elements.color(e, 2); air(h, e); h.runes(Vector2(320, 50), "OPTIONS", h.way_(e), 1); var y := 64.0
	for o in [["music", "Music"], ["sound", "Sounds"], ["shake", "Screen shake"]]:
		var R := Rect2(150, y, 340, 28); var on: bool = h.pick == o[0]; h.buttons.append({"id": o[0], "r": R}); plate(h, R, c, on); h.text(R.position + Vector2(16, 19), o[1], 14, Color.WHITE if on else PALE); var v: float = Save.options[o[0]]
		for i in 10: h.draw_rect(Rect2(R.position + Vector2(150 + i * 15, 10), Vector2(13, 8)), c if i < roundi(v * 10) else Color(1, 1, 1, 0.12))
		h.text(R.position + Vector2(328, 19), "%d" % roundi(v * 10), 12, DIMMED, 2); y += 31
	for o in [["pace", "Game speed", ["slow", "steady", "quick"][clampi(int(Save.options.pace), 0, 2)]], ["numbers", "Damage numbers", "on" if Save.options.numbers else "off"], ["smooth", "Motion", "smooth" if Save.options.smooth else "light, for slow devices"], ["lens", "Light and heat", "on" if Save.options.lens else "off"], ["full", "Full screen", ""]]:
		var R := Rect2(150, y, 340, 28); var on: bool = h.pick == o[0]; h.buttons.append({"id": o[0], "r": R}); plate(h, R, c, on); h.text(R.position + Vector2(16, 19), o[1], 14, Color.WHITE if on else PALE); h.text(R.position + Vector2(328, 19), o[2], 13, c, 2); y += 31
	choice(h, "back", Rect2(270, y + 6, 100, 24), "Back", c, 14)
static func help(h: Hud) -> void:
	var e := _here(h); var c := Elements.color(e, 2); air(h, e); var g := h.game; h.runes(Vector2(320, 42), "HOW TO PLAY", h.way_(e), 1)
	var keys := [["A D", "Walk"], ["SPACE", "Jump. Hold to rise"], ["J", "Attack"], ["K", "Skill"], ["I", "Great art"], ["SHIFT", "Dash. Hold to sprint"], ["O", "Hold to block"], ["S  K", "Second skill"], ["U", "Companion"], ["R", "Form, at a full ring"], ["F", "Doors and fires"]] if not g.touch.on else [["LEFT", "Walk"], ["JUMP", "Hold to rise"], ["HIT", "Attack"], ["SKILL", "Skill"], ["ART", "Great art"], ["DASH", "Hold to sprint"], ["BLOCK", "Hold to block"], ["CALL", "Companion"], ["FORM", "When the ring is full"], ["USE", "Doors and fires"]]
	plate(h, Rect2(20, 56, 268, 262), c)
	for i in keys.size(): var y := 78.0 + i * 22; var w := Fx.cut(12).get_string_size(keys[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, Fx.fit(12)).x; h.draw_rect(Rect2(34, y - 13, w + 12, 18), Color(c, 0.22)); h.draw_rect(Rect2(34, y + 5, w + 12, 1), c); h.text(Vector2(40, y), keys[i][0], 12, Color.WHITE); h.text(Vector2(112, y), keys[i][1], 12, PALE)
	var y := 56.0
	for q in [["gift", "The run", "Clear a room, take a card, choose the next door by its sign. Five lands, five rooms each, and a boss at the end of each."], ["duel", "Turn it back", "Foes attack with an element. If yours answers it, hit them just as they strike. It hits them instead, and harder."], ["marked", "Your mark", "What you hit is left burning, wet, rooted, swept, shocked or cursed. Many gifts use that."], ["cauterize", "The end", "Fall, and the run is over. Spend what you found at the Hearth."]]:
		var T: Vector2 = Fx.cut(12).get_multiline_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, 268, Fx.fit(12)); var R := Rect2(296, y, 324, T.y + 22); plate(h, R, c); token(h, R.position + Vector2(22, R.size.y / 2), q[0], e); h.text(R.position + Vector2(44, 15), q[1], 13, Color.WHITE); h.para(R.position + Vector2(44, 30), q[2], 268, 12, Color("cabfcc")); y += R.size.y + 4
	choice(h, "back", Rect2(20, 326, 100, 22), "Back", c, 13)
