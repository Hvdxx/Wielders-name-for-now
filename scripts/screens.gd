class_name Screens
extends RefCounted
## The screens of a run: the title, choosing an element, the Hearth, the way there (loading), the three cards, stopping for a moment, and
## how it ended. Each is one function that draws onto the Hud (`h`) and lays out its buttons; what the buttons do is in `press`.

static var glyphs: Texture2D = load("res://assets/type/gifts.png")
static var AT: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/type/gifts.json"))
static var sheets := {}
const INK := Color(0.03, 0.025, 0.05)
const PALE := Color("f4ead6")
const DIMMED := Color("988c9c")
const GOLD := Color("f5d27a")
## What each element is, in a line, for whoever is about to choose it; and things worth knowing while you wait.
const ABOUT := {
	"fire": ["Fast fists. Everything burns.", ["Burning foes lose health on their own. Keep hitting to keep them alight.", "White Heat goes there and back through everyone.", "Fire answers water, grass, wind, lightning and the dark. Strike as they strike."]],
	"water": ["Long reach. Always flowing.", ["Wet foes are slow. Many gifts of water ask for them.", "Riptide carries a whole crowd with it before it breaks.", "Water answers fire, grass, wind, lightning and the dark."]],
	"grass": ["Holds the ground. Heals.", ["Rooted foes cannot come any closer. Stay just out of reach.", "Wild Hunt ties them all to one vine, and then he pulls.", "Grass answers fire, water, wind and the dark. Lightning goes to ground."]],
	"wind": ["Never where you looked.", ["Foes in the air cannot fight back. Keep them there.", "Thousand Cuts lands every blow at once, when he comes back.", "Wind answers fire, water, grass and lightning. The dark does not notice it."]],
	"volt": ["Jumps from one to the next.", ["Shocked foes pass it on. She likes them close together.", "Lightning Rod comes down on one foe after another.", "Lightning answers water, fire, wind and the dark. Grass only shrugs."]],
	"dark": ["Takes what it is owed.", ["Cursed foes are weaker than they look, and he knows it.", "Nightfall puts everything out, and then it is only him.", "The dark answers fire, water, grass and lightning."]],
}

# ------------------------------------------------------------------ pieces
static func glyph(on: CanvasItem, p: Vector2, id: String, c: Color, z := 2.0) -> void:
	if AT.has(id): on.draw_texture_rect_region(glyphs, Rect2((p - Vector2(6.5, 6.5) * z).round(), Vector2(13, 13) * z), Rect2(AT[id] * 13, 0, 13, 13), c)
## A hero off their sheet, as large as you like, moving.
static func figure(h: Hud, who: String, move: String, foot: Vector2, z := 1.0, c := Color.WHITE, face := 1, t := -1.0) -> void:
	var I: Dictionary = PixelSprite.INFO[who]; if not I.moves.has(move): move = "idle"
	var m: Array = I.moves[move]; var fr := int(m[0]) + (int(h.game.clock * 10) % int(m[1]) if t < 0 else mini(int(t * int(m[1])), int(m[1]) - 1))
	for q in [["", I.lit[fr]], ["_glow", I.shine[fr]]]:
		if not sheets.has(who + q[0]): sheets[who + q[0]] = load("res://assets/sprites/%s%s.png" % [who, q[0]])
		var f: Array = q[1]; if f[2] < 2: continue
		h.draw_set_transform(foot.round(), 0, Vector2(z * face, z)); h.draw_texture_rect_region(sheets[who + q[0]], Rect2(f[4], f[5], f[2], f[3]), Rect2(f[0], f[1], f[2], f[3]), c)
	h.draw_set_transform(Vector2.ZERO)
## The room behind a screen, made of the element: bands of its colour, lit from under, with what it is drifting up through them.
static func air(h: Hud, e: String, a := 1.0) -> void:
	var C: Array = Elements.COLORS[e]; var t := h.game.clock
	for i in 30: var u := i / 29.0; h.draw_rect(Rect2(0, i * 12, 640, 12), Color(INK.lerp(C[0], 0.12 + 0.5 * u * u), a))
	for i in 9: var x := i * 80.0 + 24 * sin(t * 0.2 + i * 2.1); var w := 30 + 16 * sin(i * 1.7); h.draw_primitive(PackedVector2Array([Vector2(x - w, 360), Vector2(x + 34 * sin(t * 0.15 + i), 40 + 60 * absf(sin(i * 2.3))), Vector2(x + w, 360)]), PackedColorArray([Color(C[1], 0.16 * a), Color(C[1], 0.0), Color(C[1], 0.16 * a)]), PackedVector2Array())
	for i in 34:
		var u := fmod(i * 0.618 + t * (0.05 + 0.04 * Aura.h(i)) * (1.6 if e in ["fire", "volt"] else 1.0), 1.0); var p := Vector2(fmod(i * 97.3 + 26 * sin(t * 0.7 + i), 640), 370 - u * 380); if e in ["water", "grass", "dark"]: p.y = 380 - p.y
		var z := 1 + i % 3; var c := Color(C[2 + i % 2], (1 - u) * 0.7 * a)
		match e:
			"grass": h.draw_primitive(PackedVector2Array([p, p + Vector2(z * 2.4, -z).rotated(t + i), p + Vector2(0, z * 2).rotated(t + i)]), PackedColorArray([c, c, c]), PackedVector2Array())
			"wind": h.draw_rect(Rect2(Vector2(fmod(p.x + t * 60, 640), p.y).round(), Vector2(z * 6, 1)), c)
			"water": h.draw_rect(Rect2(p.round(), Vector2(1, z * 3)), c)
			"volt": if int(t * 9 + i) % 5 == 0: var q := p; for k in 4: var n := q + Vector2(Aura.h(i + k + floorf(t * 9)) * 14 - 7, 7); h.draw_line(q.round(), n.round(), c, 1); q = n
			_: h.draw_rect(Rect2(p.round(), Vector2(z, z)), c)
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
	var y := R.size.y / 2 + size * 0.36 - (6 if under != "" else 0); h.text(R.position + Vector2(R.size.x / 2, y), label, size, Color.WHITE if on else PALE, 1); if under != "": h.text(R.position + Vector2(R.size.x / 2, y + 13), under, 12, c if on else DIMMED, 1)
	return on
## The whole way, room by room, and where you are on it.
static func road(h: Hud, p: Vector2, w: float, n: int, c: Color) -> void:
	var step := w / (Trip.total() - 1)
	for i in Trip.total(): if i: h.draw_rect(Rect2((p + Vector2((i - 1) * step + 3, 0)).round(), Vector2(step - 5, 1)), c if i <= n else Color("3a3446"))
	for i in Trip.total():
		var q := (p + Vector2(i * step, 0)).round(); var z := 4.0 if Trip.is_boss(i) else 2.0; var k := c if i < n else Color.WHITE if i == n else Color("4a4458"); if i == n: z += 1 + sin(h.game.clock * 5) * 0.8
		h.draw_primitive(PackedVector2Array([q + Vector2(0, -z - 1), q + Vector2(z + 1, 0), q + Vector2(0, z + 1), q + Vector2(-z - 1, 0)]), PackedColorArray([k, k, k, k]), PackedVector2Array())
static func door_sign(on: Node2D, p: Vector2, kind: String, e: String, near: bool) -> void:
	var c := Elements.color(e, 2); on.draw_texture_rect(Game.haze, Rect2(p - Vector2(22, 22), Vector2(44, 44)), false, Color(INK, 0.8)); glyph(on, p, kind, {"boss": Color("ff7a68"), "hard": Color("ffb45a"), "fire": Color("ffd08a"), "duel": Color("ffc24a")}.get(kind, c) if not near else Color.WHITE, 2.0)
## A move's own sign, from the old tree.
static func move_sign(h: Hud, p: Vector2, id: String, c: Color, z := 2.0) -> void: h.icon(p + Vector2(z, z), id, INK, z); h.icon(p, id, c, z)

# ------------------------------------------------------------------ the title
static func title(h: Hud) -> void:
	var g := h.game; var L := (g.lean * 10).round(); var t := g.clock
	for i in 22: h.draw_rect(Rect2(0, 0 + i * 9, 640, 9), Color(INK, 0.62 * (1 - i / 22.0))); h.draw_rect(Rect2(0, 360 - i * 8, 640, 8), Color(INK, 0.8 * (1 - i / 22.0)))
	h.draw_texture_rect(Game.haze, Rect2(60, -50, 520, 230), false, Color(INK, 0.75)); h.draw_texture_rect_region(Hud.logo, Rect2(Vector2(120, 8) - L, Vector2(400, 116)), Rect2(0, int(t * 7) % 4 * 116, 400, 116))
	h.text(Vector2(320, 134) - L * 0.5, "Pick one element. See how far it takes you.", 12, Color("e8dcc4"), 1)
	# everyone, on one ledge: half of them each side of the way in
	var n := Kit.ORDER.size(); var floor_ := 300.0
	for x in range(0, 640, 4): var y := floor_ + 3 * sin(x * 0.05) + 2 * sin(x * 0.17); h.draw_rect(Rect2(x, y, 4, 70), Color("0b0913")); h.draw_rect(Rect2(x, y, 4, 2), Color("4a4258")); if x % 20 == 8: h.draw_rect(Rect2(x, y - 3, 1, 4), Color("5c5468"))
	for i in n:
		var side := -1 if i < n / 2 else 1; var k := i if i < n / 2 else n - 1 - i; var x := 320 + side * (292.0 - k * (178.0 / maxf(1, n / 2 - 1))); var who: String = Kit.ORDER[i]; var e: String = Kit.HEROES[who].elem; var lit := h.touched == who and g.clock - h.touched_t < 1.6
		h.draw_texture_rect(Game.haze, Rect2(x - 52, floor_ - 92, 104, 120), false, Color(Elements.color(e, 1), 0.42 if lit else 0.26 + 0.05 * sin(t * 2 + i))); h.draw_texture_rect(Game.haze, Rect2(x - 26, floor_ - 6, 52, 14), false, Color(0, 0, 0, 0.8))
		figure(h, who, Kit.HEROES[who].skill.move if lit else "idle", Vector2(x, floor_ + 3 * sin(x * 0.05) + 2), 1.0, Color.WHITE, -side, clampf((g.clock - h.touched_t) / 0.7, 0, 1) if lit else -1.0); h.stands[who] = Rect2(x - 24, floor_ - 74, 48, 80)
		if fmod(t + i * 0.31, 0.24) < 0.016: g.glow.jet(Vector2(x + randf_range(-10, 10), floor_ - randf_range(4, 40)) - g.stage.position, Vector2(0, -1), e, 1, 40, 0.5, -20)
	var y := 152.0; var c := GOLD
	if Save.has_run("trip"): var r: Dictionary = Save.run if Save.slot == "trip" else Save.slots.trip; var e2: String = Kit.HEROES[r.hero].elem; choice(h, "go", Rect2(220, y, 200, 36), "Continue", Elements.color(e2, 2), 16, "%s, room %d of %d" % [Kit.HEROES[r.hero].say.capitalize(), int(r.trip.n) + 1, Trip.total()]); y += 40
	choice(h, "new", Rect2(220, y, 200, 26), "Choose an element", c, 16); y += 30
	choice(h, "wander", Rect2(220, y, 98, 22), "Open world", c, 12); choice(h, "options", Rect2(322, y, 98, 22), "Options", c, 12); y += 26; choice(h, "help", Rect2(220, y, 200, 22), "How to play", c, 12)
	h.text(Vector2(320, 346), "Arrows to choose, Enter to begin" if not g.touch.on else "Tap to choose", 12, DIMMED, 1)

# ------------------------------------------------------------------ choosing an element
static func choose(h: Hud) -> void:
	var who: String = Kit.ORDER[h.chosen]; var k: Dictionary = Kit.HEROES[who]; var e: String = k.elem; var C: Array = Elements.COLORS[e]; var c: Color = C[2]; var t := h.game.clock; var u := clampf((t - h.turned_) * 4, 0, 1); air(h, e)
	h.text(Vector2(24, 26), "CHOOSE YOUR ELEMENT", 12, DIMMED); h.runes(Vector2(24, 62), k.say, e, 0, 1.0, 1.2); h.text(Vector2(26, 80), k.name.capitalize() + ". " + ABOUT[e][0], 13, PALE)
	# whoever it is, large
	h.draw_texture_rect(Game.haze, Rect2(214, 30, 240, 240), false, Color(C[1], 0.5)); h.draw_texture_rect(Game.haze, Rect2(250, 250, 172, 30), false, Color(0, 0, 0, 0.8))
	var since := t - h.turned_; figure(h, who, k.skill.move if since < 0.7 else "idle", Vector2(334 + (1 - u) * 26, 266), 3.0, Color(1, 1, 1, u), 1, clampf(since / 0.7, 0, 1) if since < 0.7 else -1.0)
	# what they do
	var y := 100.0
	for q in [["art", k.skill.name, Trees.WORDS[e].root[1].get_slice(". ", 1)], ["great", Kit.ARTS[who].great.name, Trees.WORDS[e].great[1].trim_prefix("I. ")]]: glyph(h, Vector2(36, y + 6), q[0], c, 2.0); h.text(Vector2(54, y + 4), q[1], 13, Color.WHITE); h.para(Vector2(54, y + 18), q[2], 166, 12, Color("c8bccc")); y += 26 + Fx.cut(12).get_multiline_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, 166, Fx.fit(12)).y
	# how it stands with the others
	var X := 456.0; h.text(Vector2(X, 26), "ANSWERS", 12, DIMMED); var x := X
	for q in Elements.ALL: if Elements.answers(e, q) != "": h.sign_(Vector2(x, 32), q, Elements.color(q, 2), 1.0); x += 22
	h.para(Vector2(X, 68), "Strike as one of these attacks you, and it goes off in their hands.", 168, 12, Color("c8bccc"))
	for q in 3: var v: float = [k.hp / 120.0, _reach(k) / 150.0, k.speed / 190.0][q]; h.text(Vector2(X, 122 + q * 16), ["Health", "Reach", "Speed"][q], 12, DIMMED); for i in 10: h.draw_rect(Rect2(X + 52 + i * 11, 114 + q * 16, 9, 6), c if i < roundi(v * 10) else Color(1, 1, 1, 0.1))
	var M := Save.meta; var best := int(M.best.get(e, 0)); h.text(Vector2(X, 176), "Best: room %d of %d" % [mini(best + 1, Trip.total()), Trip.total()] if best else "Not tried yet", 12, PALE); if int(M.wins.get(e, 0)) > 0: h.text(Vector2(X, 190), "Finished %d times" % int(M.wins[e]) if int(M.wins[e]) > 1 else "Finished once", 12, GOLD)
	choice(h, "begin", Rect2(X, 198, 168, 30), "Begin", c, 18); choice(h, "hearth", Rect2(X, 233, 168, 34), "The Hearth", c, 13, "%d %s" % [int(M.bank.get(e, 0)), Spoils.called(e, int(M.bank.get(e, 0)))])
	# all of them, along the bottom, with room for the ones still to come
	var n := Kit.ORDER.size(); var w := minf(80, 610.0 / maxi(n, 7)); var x0 := 320 - (n * w) / 2
	for i in n:
		var id: String = Kit.ORDER[i]; var q: String = Kit.HEROES[id].elem; var R := Rect2(x0 + i * w + 3, 282, w - 6, 46); var on := i == h.chosen; plate(h, R, Elements.color(q, 2), on or h.pick == str(i), 0.8); h.buttons.append({"id": str(i), "r": R}); h.sign_(R.position + Vector2(R.size.x / 2 - 7, 9 - (2 if on else 0)), q, Elements.color(q, 2) if on else Elements.color(q, 1), 2.0); h.text(R.position + Vector2(R.size.x / 2, 41), Kit.HEROES[id].say.capitalize(), 12, Color.WHITE if on else DIMMED, 1)
	choice(h, "back", Rect2(16, 336, 70, 20), "Back", c, 12)
static func _reach(k: Dictionary) -> float: return k.combo.slice(0, 3).reduce(func(a, b): return maxf(a, b.reach), 0.0)

## What an element's treasure buys, for good.
static func hearth(h: Hud) -> void:
	var who: String = Kit.ORDER[h.chosen]; var e: String = Kit.HEROES[who].elem; var c := Elements.color(e, 2); air(h, e); var M := Save.meta; var have := int(M.bank.get(e, 0)); var H: Dictionary = M.hearth.get(e, {})
	h.runes(Vector2(320, 44), "THE HEARTH", h.way_(e), 1); h.text(Vector2(320, 62), "What %s keeps, whether you live or not. You have %d %s." % [Kit.HEROES[who].say.capitalize(), have, Spoils.called(e, have)], 12, PALE, 1); var i := 0
	for id in Gifts.HEARTH:
		var q: Dictionary = Gifts.HEARTH[id]; var n := int(H.get(id, 0)); var cost := Gifts.price(id, n); var R := Rect2(130, 78 + i * 47, 380, 42); var on: bool = h.pick == id; h.buttons.append({"id": id, "r": R}); plate(h, R, c, on); glyph(h, R.position + Vector2(24, 21), {"body": "bark", "will": "fever", "luck": "gift", "head": "speed", "last": "cauterize"}[id], c if cost != 0 else DIMMED, 2.0)
		h.text(R.position + Vector2(48, 17), q.name, 14, Color.WHITE if on else PALE); h.text(R.position + Vector2(48, 32), q.say, 12, Color("c0b4c4"))
		for k in q.cost.size(): h.draw_rect(Rect2(R.position + Vector2(366 - (q.cost.size() - k) * 10, 9), Vector2(8, 4)), c if k < n else Color(1, 1, 1, 0.16))
		h.text(R.position + Vector2(366, 33), "All of it" if cost < 0 else "%d" % cost if have < cost else "Take for %d" % cost, 13, GOLD if cost >= 0 and have >= cost else DIMMED, 2)
		i += 1
	choice(h, "back", Rect2(285, 320, 70, 22), "Back", c, 12)

# ------------------------------------------------------------------ the way there
static func loading(h: Hud) -> void:
	var g := h.game; var t := g.load_t; var trip := g.trip != null; var e: String = g.hero.kit.elem; var C: Array = Elements.COLORS[e]; var k := clampf(t / Hud.LOADING, 0, 1); air(h, e)
	h.draw_texture_rect(Game.haze, Rect2(150, 40, 340, 260), false, Color(C[1], 0.45)); h.sign_(Vector2(320 - 69, 58), e, Color(C[2], 1.0), 3.0) if h.has_big else null
	var y0 := 262.0
	for i in 60: # the ground runs under, made of the element
		var x := fposmod(i * 14.0 - t * 330, 840) - 100; var z := 3 + 10 * Aura.h(i * 3.1) * (0.4 + 0.6 * smoothstep(420.0, 60.0, x)); h.draw_primitive(PackedVector2Array([Vector2(x - 7, y0 + 3), Vector2(x + 5, y0 - z), Vector2(x + 14, y0 + 3)]), PackedColorArray([C[0], C[2] if i % 3 else C[3], C[0]]), PackedVector2Array())
	h.draw_rect(Rect2(0, y0, 640, 100), INK); h.draw_rect(Rect2(0, y0, 640, 2), C[1]); for i in 5: h.draw_rect(Rect2(0, y0 + 2 + i * 3, 640, 3), Color(C[0], 0.5 - i * 0.1))
	for i in 16: var u := fmod(i * 0.23 + t * 2.4, 1.0); h.draw_rect(Rect2(Vector2(300 - u * 260, y0 - 30 - 70 * Aura.h(i * 1.7) + 8 * sin(t * 9 + i)).round(), Vector2(10 + 24 * (1 - u), 2 + i % 3)), Color(C[1 + i % 3], (1 - u) * 0.8))
	figure(h, g.hero.look(), "sprint" if PixelSprite.INFO[g.hero.look()].moves.has("sprint") else "run", Vector2(330, y0 + 1), 3.0, Color.WHITE, 1, fmod(t * 2.1, 1.0))
	if trip: var n := int(Save.run.trip.n); road(h, Vector2(140, 296), 360 , n, C[2]); h.runes(Vector2(24, 40), World.REGIONS.filter(func(q): return q.land == Trip.land_of(n))[0].name.trim_prefix("THE "), h.way_(e), 0, 1.0, 1.0)
	else: h.runes(Vector2(24, 40), g.world.region(g.hero.position.x).name.trim_prefix("THE "), h.way_(e), 0, 1.0, 1.0)
	var tips: Array = ABOUT[e][1]; h.text(Vector2(320, 324), tips[h.scene % tips.size()], 12, PALE, 1)
	h.draw_rect(Rect2(140, 340, 360, 4), Color(1, 1, 1, 0.12)); h.draw_rect(Rect2(140, 340, 360 * k, 4), C[2]); h.draw_rect(Rect2(140 + 360 * k - 3, 338, 3, 8), Color.WHITE)
	if t < 0.4: h.draw_rect(Rect2(0, 0, 640, 360), Color(INK, 1 - t * 2.5))

# ------------------------------------------------------------------ three cards
static func draft(h: Hud) -> void:
	var g := h.game; var q: Dictionary = Save.run.trip; var e: String = g.hero.kit.elem; var c := Elements.color(e, 2); var t := g.clock - h.since; h.dim(0.62 * clampf(t * 5, 0, 1)); h.draw_texture_rect(Game.haze, Rect2(60, 20, 520, 330), false, Color(Elements.color(e, 1), 0.2))
	h.runes(Vector2(320, 48), {"art": "A NEW MOVE", "fire": "MAKE IT STRONGER" if q.offers.all(func(o): return o.has("gift") and q.gifts.has(o.gift)) else "CHOOSE A GIFT", "boss": "SPOILS", "duel": "SPOILS"}.get(q.kind, "CHOOSE A GIFT"), h.way_(e), 1, 1.0, 1.0, t); var n: int = q.offers.size()
	for i in n:
		var o: Dictionary = q.offers[i]; var u := clampf(t * 6 - i * 0.6, 0, 1); var R := Rect2(320 - n * 97.0 + i * 194 + 6, 72 + (1 - u) * 40, 182, 210); var id := "card%d" % i; var on: bool = h.pick == id; if on: R.position.y -= 4
		h.buttons.append({"id": id, "r": R}); if u <= 0: continue
		var art: bool = o.has("art"); var rare := 0 if art else Gifts.rare(e, o.gift); var edge: Color = c if art or rare == 0 else Gifts.SHINE[rare]; plate(h, R, edge, on)
		var m := R.position + Vector2(91, 52); h.draw_texture_rect(Game.haze, Rect2(m - Vector2(54, 54), Vector2(108, 108)), false, Color(edge, 0.5 if on else 0.28)); h.draw_primitive(PackedVector2Array([m + Vector2(0, -36), m + Vector2(36, 0), m + Vector2(0, 36), m + Vector2(-36, 0)]), PackedColorArray([Elements.color(e, 0), INK, Elements.color(e, 0), INK]), PackedVector2Array())
		if art: move_sign(h, m, o.art, c, 3.0)
		else: glyph(h, m, Gifts.ALL[e][o.gift].does, edge if rare else c, 3.0)
		var name_: String = Trees.WORDS[e][o.art][0].capitalize() if art else Gifts.ALL[e][o.gift].name; var say: String = Trees.WORDS[e][o.art][1] if art else Gifts.say(e, o.gift, int(q.gifts.get(o.gift, 0)) + 1)
		h.text(R.position + Vector2(91, 108), name_, 16, Color.WHITE, 1); var have := 0 if art else int(q.gifts.get(o.gift, 0))
		h.text(R.position + Vector2(91, 122), "Move" if art else "%s%s" % [Gifts.RARITY[rare].capitalize() + ("  " if rare else ""), "Rank %d to %d" % [have, have + 1] if have else "New"], 12, edge, 1)
		h.para(R.position + Vector2(12, 142), say, 158, 12, Color("e4d8e0"), HORIZONTAL_ALIGNMENT_CENTER)
		if not art: for k in 3: h.draw_rect(Rect2(R.position + Vector2(73 + k * 13, 196), Vector2(10, 4)), edge if k < have else Color.WHITE if k == have and fmod(g.clock, 0.8) < 0.5 else Color(1, 1, 1, 0.15))
	if q.kind != "fire": choice(h, "roll", Rect2(250, 296, 140, 24), "Others  (%d left)" % int(q.rolls), c if int(q.rolls) > 0 else DIMMED, 12)
	road(h, Vector2(140, 338), 360, int(q.n), c)

# ------------------------------------------------------------------ stopping
static func paused(h: Hud) -> void:
	var g := h.game; var q: Dictionary = Save.run.trip; var H := g.hero; var e: String = H.kit.elem; var c := Elements.color(e, 2); h.dim(0.78); h.draw_texture_rect(Game.haze, Rect2(-120, 60, 420, 360), false, Color(Elements.color(e, 1), 0.3))
	h.runes(Vector2(24, 42), "PAUSED", h.way_(e), 0); road(h, Vector2(250, 28), 364, int(q.n), c); h.text(Vector2(250, 50), "Room %d of %d" % [int(q.n) + 1, Trip.total()], 12, PALE); h.text(Vector2(614, 50), World.REGIONS.filter(func(w): return w.land == Trip.land_of(q.n))[0].name.capitalize(), 12, DIMMED, 2)
	var y := 62.0; for b in [["resume", "Resume"], ["options", "Options"], ["help", "How to play"], ["leave", "Save and leave"], ["quit", "End this run"]]: choice(h, b[0], Rect2(24, y, 150, 24), b[1] if b[0] != "quit" or not h.sure else "Sure? It is over", c if b[0] != "quit" else Color("ff8a78"), 13); y += 28
	h.draw_texture_rect(Game.haze, Rect2(30, 326, 140, 24), false, Color(0, 0, 0, 0.8)); figure(h, H.look(), "idle", Vector2(98, 342), 2.0)
	var me: Dictionary = H.team[0]; h.text(Vector2(192, 74), "%d of %d health" % [int(ceil(me.hp)), int(me.max)], 12, PALE); h.text(Vector2(330, 74), "+%d%% damage" % int(round((g.might() * (1 + g.mods.dmg) * (1 + 0.05 * g.trip.grown("will")) - 1) * 100)), 12, PALE); h.text(Vector2(450, 74), "%d%% critical" % int(round((Kit.CRIT.chance + g.mods.crit) * 100)), 12, PALE); h.text(Vector2(614, 74), "%d foes" % int(q.kills), 12, DIMMED, 2)
	# moves on one line, then the gifts, each with what it does now
	var L: Array = Save.run.learned[e]; h.text(Vector2(192, 98), "MOVES", 12, c); var i := 0
	for id in L: i = L.find(id); h.icon(Vector2(250 + i * 25, 94), id, c, 1.0); h.buttons.append({"id": "m_" + id, "r": Rect2(239 + i * 25, 83, 23, 22)}); if h.pick == "m_" + id: h.draw_rect(Rect2(239 + i * 25, 83, 23, 22), c, false, 1)
	i = 0; h.text(Vector2(192, 122), "GIFTS", 12, c); if q.gifts.is_empty(): h.text(Vector2(250, 122), "None yet. Clear a room.", 12, DIMMED)
	var word := ""; var name_ := ""
	for id in q.gifts:
		var R := Rect2(192 + i % 6 * 71, 130 + i / 6 * 47, 67, 43); var on: bool = h.pick == "g_" + id; var rare := Gifts.rare(e, id); var edge: Color = c if rare == 0 else Gifts.SHINE[rare]; h.buttons.append({"id": "g_" + id, "r": R}); plate(h, R, edge, on); glyph(h, R.position + Vector2(33, 17), Gifts.ALL[e][id].does, edge, 2.0); for k in 3: h.draw_rect(Rect2(R.position + Vector2(19 + k * 11, 35), Vector2(8, 3)), edge if k < int(q.gifts[id]) else Color(1, 1, 1, 0.16))
		if on: name_ = Gifts.ALL[e][id].name; word = Gifts.say(e, id, int(q.gifts[id]))
		i += 1
	if h.pick.begins_with("m_"): name_ = Trees.WORDS[e][h.pick.substr(2)][0].capitalize(); word = Trees.WORDS[e][h.pick.substr(2)][1]
	var P := Rect2(192, 278, 422, 62); plate(h, P, c); if name_ == "": name_ = Arms.ALL[H.id][H.arm].name; word = Arms.ALL[H.id][H.arm].say + ". Point at a move or a gift to read it."
	h.text(P.position + Vector2(12, 18), name_, 14, Color.WHITE); h.para(P.position + Vector2(12, 35), word, 398, 12, Color("d8ccd4"))

# ------------------------------------------------------------------ how it ended
static func ended(h: Hud, won: bool) -> void:
	var g := h.game; var q: Dictionary = h.ending; if q.is_empty(): return
	var t := g.clock - h.end_at; var k := clampf((t - 0.3) * 1.4, 0, 1); var e: String = q.elem; var c := Elements.color(e, 2); air(h, e, k * (0.97 if not won else 0.9)); if k <= 0: return
	h.draw_texture_rect(Game.haze, Rect2(10, 120, 280, 230), false, Color(Elements.color(e, 1), 0.45 * k)); h.draw_texture_rect(Game.haze, Rect2(60, 292, 180, 30), false, Color(0, 0, 0, 0.8 * k)); figure(h, g.hero.look(), "victory" if won else "fall", Vector2(150 if won else 176, 308), 3.0 if won else 2.0, Color(1, 1, 1, k), 1, clampf(t / 0.9, 0, 0.99) if not won else fmod(t / 1.3, 1.0))
	h.runes(Vector2(24, 52), "BALANCE" if won else "THE RUN ENDS", e if not won else "stone", 0, k, 1.4, t - 0.3); var F: Dictionary = g.fall
	h.text(Vector2(26, 74), "The Warden rests. %s was enough." % Kit.HEROES[g.hero.id].say.capitalize() if won else "%s stopped you in %s" % [F.get("by", "Something").capitalize(), World.REGIONS.filter(func(w): return w.land == q.land)[0].name.capitalize()], 13, Color(PALE, k)); if not won and F.get("do", "") != "": h.text(Vector2(26, 90), "Next time: " + F.do, 12, Color(Color("ff9a88"), k))
	var X := 316.0; road(h, Vector2(X, 116), 300, int(q.n), c); var rows := [["Rooms", "%d of %d%s" % [q.n, Trip.total(), "   your best" if q.best else ""]], ["Foes", str(q.kills)], ["Time", "%d:%02d" % [int(q.time) / 60, int(q.time) % 60]]]
	for i in rows.size(): h.text(Vector2(X, 140 + i * 16), rows[i][0], 12, Color(DIMMED, k)); h.text(Vector2(X + 60, 140 + i * 16), rows[i][1], 12, Color(PALE, k))
	var got := int(minf(1, maxf(0, t - 0.8) / 1.2) * int(q.got)); h.text(Vector2(X, 196), "+%d %s for the Hearth" % [got, Spoils.called(e, 2)], 14, Color(GOLD, k)); var i := 0
	for id in q.gifts: if i < 12: glyph(h, Vector2(X + 12 + i * 25, 218), Gifts.ALL[e][id].does, Color(c, k), 1.6); i += 1
	if t < 1.0: return
	choice(h, "again", Rect2(X, 240, 300, 30), "Again, with " + Kit.HEROES[g.hero.id].say.capitalize(), c, 16); choice(h, "hearth", Rect2(X, 275, 148, 26), "The Hearth", c, 13); choice(h, "other", Rect2(X + 152, 275, 148, 26), "Another element", c, 13); choice(h, "leave", Rect2(X, 306, 300, 22), "Title", c, 12)

# ------------------------------------------------------------------ options, and how to play
static func _here(h: Hud) -> String: return h.game.hero.kit.elem if h.from == "paused" else Kit.HEROES[Kit.ORDER[h.chosen]].elem
static func options(h: Hud) -> void:
	var e := _here(h); var c := Elements.color(e, 2); air(h, e); h.runes(Vector2(320, 50), "OPTIONS", h.way_(e), 1); var y := 70.0
	for o in [["music", "Music"], ["sound", "Sounds"], ["shake", "Screen shake"]]:
		var R := Rect2(150, y, 340, 30); var on: bool = h.pick == o[0]; h.buttons.append({"id": o[0], "r": R}); plate(h, R, c, on); h.text(R.position + Vector2(16, 20), o[1], 14, Color.WHITE if on else PALE); var v: float = Save.options[o[0]]
		for i in 10: h.draw_rect(Rect2(R.position + Vector2(150 + i * 15, 11), Vector2(13, 8)), c if i < roundi(v * 10) else Color(1, 1, 1, 0.12))
		h.text(R.position + Vector2(328, 20), "%d" % roundi(v * 10), 12, DIMMED, 2); y += 34
	for o in [["numbers", "Damage numbers", "on" if Save.options.numbers else "off"], ["smooth", "Motion", "smooth" if Save.options.smooth else "light, for slow devices"], ["lens", "Light and heat", "on" if Save.options.lens else "off"], ["full", "Full screen", ""]]:
		var R := Rect2(150, y, 340, 30); var on: bool = h.pick == o[0]; h.buttons.append({"id": o[0], "r": R}); plate(h, R, c, on); h.text(R.position + Vector2(16, 20), o[1], 14, Color.WHITE if on else PALE); h.text(R.position + Vector2(328, 20), o[2], 13, c, 2); y += 34
	choice(h, "back", Rect2(270, y + 6, 100, 24), "Back", c, 14)
static func help(h: Hud) -> void:
	var e := _here(h); var c := Elements.color(e, 2); air(h, e); var g := h.game; h.runes(Vector2(320, 42), "HOW TO PLAY", h.way_(e), 1)
	var keys := [["A D", "Walk"], ["SPACE", "Jump. Hold to rise"], ["J", "Attack"], ["K", "Skill"], ["I", "Great art"], ["SHIFT", "Dash. Hold to sprint"], ["O", "Hold to block"], ["S  K", "Second skill"], ["U", "Companion"], ["R", "Form, at a full ring"], ["F", "Doors and fires"]] if not g.touch.on else [["LEFT", "Walk"], ["JUMP", "Hold to rise"], ["HIT", "Attack"], ["SKILL", "Skill"], ["ART", "Great art"], ["DASH", "Hold to sprint"], ["BLOCK", "Hold to block"], ["CALL", "Companion"], ["FORM", "When the ring is full"], ["USE", "Doors and fires"]]
	plate(h, Rect2(20, 56, 268, 262), c)
	for i in keys.size(): var y := 78.0 + i * 22; var w := Fx.cut(12).get_string_size(keys[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, Fx.fit(12)).x; h.draw_rect(Rect2(34, y - 13, w + 12, 18), Color(c, 0.22)); h.draw_rect(Rect2(34, y + 5, w + 12, 1), c); h.text(Vector2(40, y), keys[i][0], 12, Color.WHITE); h.text(Vector2(112, y), keys[i][1], 12, PALE)
	var y := 56.0
	for q in [["gift", "The run", "Clear a room, take a card, choose the next door by its sign. Five lands, five rooms each, and a boss at the end of each."], ["duel", "Turn it back", "Foes attack with an element. If yours answers it, hit them just as they strike. It hits them instead, and harder."], ["marked", "Your mark", "What you hit is left burning, wet, rooted, swept, shocked or cursed. Many gifts use that."], ["cauterize", "The end", "Fall, and the run is over. Spend what you found at the Hearth."]]:
		var T: Vector2 = Fx.cut(12).get_multiline_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, 268, Fx.fit(12)); var R := Rect2(296, y, 324, T.y + 22); plate(h, R, c); glyph(h, R.position + Vector2(22, R.size.y / 2), q[0], c, 2.0); h.text(R.position + Vector2(44, 15), q[1], 13, Color.WHITE); h.para(R.position + Vector2(44, 30), q[2], 268, 12, Color("cabfcc")); y += R.size.y + 4
	choice(h, "back", Rect2(20, 326, 100, 22), "Back", c, 13)
