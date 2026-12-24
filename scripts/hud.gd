class_name Hud
extends Control
## Everything flat on the screen: health, skills, the giant-form ring, marks over foes, cards, titles.

var game: Game
var font: Font = Fx.font
var pick := 1
var dealt := 0.0
var moved := 0.0
var end_at := 0.0
var go := 0.0
var big := {}      ## the name of a land or boss
var cry := {}      ## a short shout in the middle
var words := {}    ## the lore of a giant form
var shown := {}    ## health bars ease down

func _ready() -> void: set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
func banner(a: String, b: String, e: String) -> void: big = {"a": a, "b": b, "e": e, "t": 0.0}
func shout(a: String, e: String) -> void: cry = {"a": a, "e": e, "t": 0.0}
func lore(k: Dictionary) -> void: words = {"k": k, "t": 0.0}
func tick(dt: float) -> void:
	for d in [big, cry, words]: if d.size(): d.t += dt
	go -= dt; queue_redraw()

func text(p: Vector2, s: String, size := 12, c := Color("f0e6d2"), al := 0, edge := 3) -> void:
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; p = (p - Vector2(w * al * 0.5, 0)).round()
	if edge: draw_string_outline(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, edge, Color(0.05, 0.03, 0.08, c.a))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)

func bar(r: Rect2, k: float, c: Color, ease_id = null) -> void:
	draw_rect(r.grow(1), Color("0d0912")); draw_rect(r, Color("2a2230"))
	if ease_id != null: shown[ease_id] = maxf(k, lerpf(shown.get(ease_id, k), k, 0.06)); draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * shown[ease_id]), r.size.y)), Color("e8d9b0"))
	var w := roundf(r.size.x * clampf(k, 0, 1)); draw_rect(Rect2(r.position, Vector2(w, r.size.y)), c); draw_rect(Rect2(r.position, Vector2(w, 1)), c.lightened(0.35))

## A small sign for each element, seven pixels wide.
const SIGNS := {"fire": ["...#...", "..##...", "..###..", ".####..", ".##.##.", ".#...#.", "..###.."], "water": ["...#...", "...#...", "..###..", ".#####.", ".#####.", ".##.##.", "..###.."], "grass": [".....##", "..####.", ".####..", ".###...", ".##....", "#......", "......."], "cold": ["...#...", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "...#..."], "storm": ["...###.", "..###..", ".####..", "...##..", "..##...", "..#....", ".#....."], "diamond": ["..###..", ".#####.", "#######", ".#####.", "..###..", "...#...", "......."]}
func sign_(p: Vector2, e: String, c: Color, z := 1.0) -> void:
	for y in 7: for x in 7: if SIGNS[e][y][x] == "#": draw_rect(Rect2(p + Vector2(x, y) * z, Vector2(z, z)), c)

func _draw() -> void:
	if game.white > 0: draw_rect(Rect2(0, 0, 640, 360), Color(game.white_c, game.white))
	if game.mode == "title": _title(); return
	_over_foes()
	if game.mode in ["play", "paused", "cards", "lost", "travel"]: _party()
	if go > 0 and fmod(go, 0.6) > 0.2: text(Vector2(606, 190), "GO", 24, Color("f5d27a"), 2); draw_colored_polygon(PackedVector2Array([Vector2(612, 174), Vector2(628, 182), Vector2(612, 190)]), Color("f5d27a"))
	if big.size() and big.t < 3.4: var a := minf(minf(1, big.t * 2), (3.4 - big.t) * 2); var c := Color("f0e6d2") if big.e == "" else Elements.color(big.e, 2); text(Vector2(320, 112), big.a, 32, Color(c, a), 1, 6); draw_rect(Rect2(320 - 110 * minf(1, big.t * 2), 120, 220 * minf(1, big.t * 2), 1), Color(c, a)); text(Vector2(320, 138), big.b, 12, Color("d8ccb4", a), 1)
	if cry.size() and cry.t < 1.5: text(Vector2(320, 92 - 6 * minf(1, cry.t * 5)), cry.a, 24, Color(Elements.color(cry.e, 2), minf(1, (1.5 - cry.t) * 3)), 1, 6)
	if words.size() and words.t < 3.0:
		var a := minf(minf(1, words.t * 3), (3.0 - words.t) * 2); draw_rect(Rect2(0, 360 - 44 * a, 640, 44 * a), Color("08060c"))
		for i in 2: text(Vector2(320, 334 + i * 16), words.k.lore[i], 13, Color("f0e6d2", clampf(words.t * 2 - i * 0.9, 0, 1) * a), 1)
	if game.mode == "cards": _cards()
	if game.mode == "paused": draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.72)); text(Vector2(320, 120), "PAUSED", 32, Color("f0e6d2"), 1, 6); _keys(150)
	if game.mode in ["lost", "won"]: _end()
	if game.veil > 0: draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.015, 0.03, game.veil))

func _over_foes() -> void:
	var o := game.world.position
	for w in game.warns: var k: float = 1 - w.t / w.len; var x: float = w.x + o.x; var c := Elements.color(w.elem, 2); draw_rect(Rect2(x - w.r, Game.FLOOR + o.y - 1, w.r * 2, 3), Color(c, 0.4)); draw_rect(Rect2(x - w.r * k, Game.FLOOR + o.y - 1, w.r * 2 * k, 3), c)
	for p in game.patches: var c := Elements.color({"burning": "fire", "wet": "water", "rooted": "grass"}[p.kind], 2); draw_rect(Rect2(p.p.x - p.r + o.x, p.p.y + o.y, p.r * 2, 1), Color(c, minf(0.7, p.t)))
	for f in game.foes:
		if f.state == "dead" or f.cfg.has("boss"): continue
		var p: Vector2 = (f.position + o + Vector2(0, -f.cfg.h - 12)).round()
		if f.bar > 0: bar(Rect2(p.x - 14, p.y, 28, 3), f.hp / f.top, Elements.color(f.elem, 2), f)
		if f.mark != "": var e: String = {"burning": "fire", "wet": "water", "rooted": "grass", "chilled": "cold", "frozen": "cold"}[f.mark]; draw_rect(Rect2(p.x - 5, p.y - 13, 11, 11), Color(0.05, 0.03, 0.08, 0.8)); sign_(p + Vector2(-3, -11), e, Elements.color(e, 2))
	for s in game.shots: var p: Vector2 = (s.p + o).round(); var z: float = s.r; draw_rect(Rect2(p - Vector2(z, z) / 2, Vector2(z, z)), Elements.color(s.elem, 1)); draw_rect(Rect2(p - Vector2(z, z) / 4, Vector2(z, z) / 2), Elements.color(s.elem, 3))
	for f in game.foes: if f.cfg.has("boss") and f.state != "dead": text(Vector2(320, 330), "THE WARDEN", 13, Color("f0e6d2"), 1); sign_(Vector2(316 + 56, 321), f.elem, Elements.color(f.elem, 2)); bar(Rect2(150, 336, 340, 7), f.hp / f.top, Elements.color(f.elem, 1), f); for k in [0.34, 0.68]: draw_rect(Rect2(150 + 340 * k, 336, 1, 7), Color("0d0912"))

func _party() -> void:
	var h := game.hero
	for i in 3:
		var m: Dictionary = h.team[i]; var k: Dictionary = Kit.HEROES[m.id]; var on := i == h.now; var y := 10 + i * 24 + (8 if i > h.now else 0); var e: String = k.elem; var x := 10; var c := Elements.color(e, 2) if not m.down else Color("5a5560")
		draw_rect(Rect2(x, y, 22 if on else 18, 22 if on else 18), Color("0d0912")); draw_rect(Rect2(x + 1, y + 1, 20 if on else 16, 20 if on else 16), Elements.color(e, 0) if not m.down else Color("221e28")); sign_(Vector2(x + (4 if on else 5), y + (4 if on else 5)), e, c, 2.0 if on else 1.0)
		if on: draw_rect(Rect2(x, y, 22, 22), c, false, 1); bar(Rect2(x + 27, y + 3, 120, 8), m.hp / m.max, Color("b83a34"), m.id); text(Vector2(x + 27, y + 24), k.name, 12); bar(Rect2(x + 72, y + 17, 75, 3), 1 - m.cd / ((Kit.TITAN.skill if h.form > 0 else k.skill).cd), Elements.color(e, 1))
		else: bar(Rect2(x + 23, y + 6, 60, 4), m.hp / m.max, Color("8a3432") if not m.down else Color("3a3440"), m.id); text(Vector2(x + 87, y + 12), str(i + 1), 12, Color("a89c8c"))
	var full := h.surge >= 100; var e2: String = Elements.EVOLVED[h.kit.elem]; var P := Vector2(34, 336); var v: float = h.form / (Kit.TITAN.time + game.mods.form) if h.form > 0 else h.surge / 100.0
	for i in 40: var a := -PI / 2 + TAU * i / 40.0; var lit_: bool = i / 40.0 < v; draw_rect(Rect2((P + Vector2(cos(a), sin(a)) * 17).round() - Vector2(1, 1), Vector2(3, 3)), (Elements.color(e2, 2 if not full or fmod(game.clock, 0.3) < 0.15 else 3)) if lit_ else Color("2a2230"))
	sign_(P - Vector2(7, 7), e2, Elements.color(e2, 3 if full or h.form > 0 else 1) if v > 0.02 else Color("4a4250"), 2.0)
	if full: text(P + Vector2(24, 4), ("R: " if not game.touch.on else "FORM: ") + "BECOME " + h.kit.form, 12, Elements.color(e2, 2 if fmod(game.clock, 0.6) < 0.4 else 3))
	elif not game.tips.has("react") and game.land == 0 and game.fought < 2: text(Vector2(320, 348), "Hit a foe with one element, then swap and hit it with another", 11, Color("d8ccb4"), 1)

func card_box(i: int) -> Rect2: return Rect2(95 + i * 155, 112, 140, 150)
func _cards() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.66)); text(Vector2(320, 84), "WHAT THE ROAD TAUGHT YOU", 20, Color("f5d27a"), 1, 5)
	for i in 3:
		var k := clampf((game.clock - dealt) * 4 - i * 0.4, 0, 1); var r := card_box(i); r.position.y += (1 - k) * 40 - (6 if i == pick else 0); var on := i == pick; var u: Dictionary = game.cards[i]
		draw_rect(r.grow(2), Color(0.05, 0.03, 0.08, k)); draw_rect(r, Color(Color("2b2434") if not on else Color("3d3044"), k)); draw_rect(r, Color(Color("f5d27a") if on else Color("6a5a6a"), k), false, 2 if on else 1)
		text(r.position + Vector2(70, 28), u.name, 14, Color("f0e6d2", k), 1); draw_rect(Rect2(r.position + Vector2(30, 36), Vector2(80, 1)), Color("6a5a6a", k)); draw_multiline_string(font, (r.position + Vector2(10, 58)).round(), u.text, HORIZONTAL_ALIGNMENT_CENTER, 120, 12, -1, Color("d0c2b0", k)); text(r.position + Vector2(70, 138), str(i + 1), 12, Color("a89c8c", k), 1)
	text(Vector2(320, 300), "Choose one. Everyone rests on the way.", 12, Color("d8ccb4"), 1)

func _keys(y: int) -> void:
	var rows := [["A D", "move"], ["SPACE", "jump, twice"], ["J / CLICK", "attack"], ["K / RIGHT CLICK", "skill"], ["L / SHIFT", "dash"], ["1 2 3 / Q E", "swap hero"], ["R", "become the element"]]
	for i in rows.size(): text(Vector2(312, y + i * 16), rows[i][0], 12, Color("f5d27a"), 2); text(Vector2(328, y + i * 16), rows[i][1], 12)

func _title() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.02, 0.04, 0.42)); text(Vector2(320, 92), "WIELDERS", 56, Color("f0e6d2"), 1, 8); text(Vector2(320, 114), "working title", 10, Color("a89c8c"), 1)
	for i in 3: var e: String = Elements.BASE[i]; var x := 236 + i * 72; sign_(Vector2(x, 128 + 2 * sin(game.clock * 2 + i)), e, Elements.color(e, 2), 3.0); if i < 2: text(Vector2(x + 48, 144), ["<", "<"][i], 14, Color("a89c8c"), 1)
	var tap := game.touch.on or DisplayServer.is_touchscreen_available()
	if not tap: _keys(186)
	if fmod(game.clock, 1.2) < 0.85: text(Vector2(320, 326 if not tap else 230), "PRESS ENTER" if not tap else "TAP TO BEGIN", 16, Color("f5d27a"), 1)

func _end() -> void:
	var k := clampf((game.clock - end_at - 0.6) * 1.2, 0, 1); var won := game.mode == "won"; draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.7 * k)); text(Vector2(320, 120), "BALANCE" if won else "THE ELEMENTS REST", 40, Color(Color("f5d27a") if won else Color("d8ccb4"), k), 1, 7)
	var s := game.stats; text(Vector2(320, 158), "%d foes     %d reactions     %d:%02d" % [s.kills, s.reactions, int(s.time) / 60, int(s.time) % 60], 14, Color("f0e6d2", k), 1); text(Vector2(320, 182), ", ".join(game.picks), 11, Color("a89c8c", k), 1); if k >= 1 and fmod(game.clock, 1.2) < 0.85: text(Vector2(320, 240), "PRESS ENTER TO WALK AGAIN" if not game.touch.on else "TAP TO WALK AGAIN", 14, Color("f5d27a"), 1)
