class_name Hud
extends Control
## Everything flat on the screen: health and levels while you play, and every menu.
## A menu is a list of buttons, laid out again each frame; keys, mouse, pad and touch all use it.

const LOADING := 2.2       ## seconds the loading picture stays, at least
var game: Game
var font: Font = Fx.font
var page := "title"
var since := 0.0           ## when this page opened
var buttons := []          ## {id, r}
var pick := ""             ## the button under the finger, the mouse or the keys
var end_at := 0.0
var big := {}
var cry := {}
var words := {}
var notes := []
var warn := {}             ## the region that is killing you
var near := ""
var gift := {}
var point := 0.0
var shown := {}
var tree_elem := "fire"
var node_ := "root"
var from := "title"        ## where options and help go back to
var orbs := []             ## the three signs on the title: {e, lit}
var airs := []             ## and what gathers round them
var troupe := []           ## the heroes on the title and the choosing screen
var art := {}
var scene := 0
var chosen := 0

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
	for e in Elements.BASE: orbs.append({"e": e, "lit": -9.0})
	for i in 3: var n := Node2D.new(); var s := PixelSprite.new(); n.add_child(s); airs.append(Aura.pair(n, s)); add_child(n); s.setup(Kit.ORDER[i]); troupe.append(s)
	for i in 2: art[i] = load("res://assets/scenery/load_%d.png" % i)
	scene = randi() % 2

func enter(p: String) -> void:
	page = p; since = game.clock; buttons = []; pick = ""
	if p in ["play", "load"]: warn = {}; near = ""
	if p == "load": scene = 1 - scene
	if p == "tree": tree_elem = game.hero.kit.elem; node_ = "root"
	for s in troupe: s.get_parent().visible = false
func banner(a: String, b: String, e: String) -> void: big = {"a": a, "b": b, "e": e, "t": 0.0}
func shout(a: String, e: String) -> void: cry = {"a": a, "e": e, "t": 0.0}
func lore(k: Dictionary) -> void: words = {"k": k, "t": 0.0}
func note(s: String) -> void:
	if notes.is_empty() or notes[-1].s != s: notes.append({"s": s, "t": 0.0})
func tick(dt: float) -> void:
	for d in [big, cry, words, gift]: if d.size(): d.t += dt
	for n in notes: n.t += dt
	notes = notes.filter(func(n): return n.t < 4.0); point -= dt
	if page in ["title", "choose"]: _play_troupe(dt)
	queue_redraw()

# ------------------------------------------------------------------ menus
func menu_input(i: Dictionary) -> void:
	if game.clock < since + 0.15: return
	if i.get("back", false): press("back"); return
	if buttons.is_empty(): return
	var at := buttons.find_custom(func(b): return b.id == pick); var d := Vector2(int(i.get("menu_right", false)) - int(i.get("menu_left", false)), int(i.get("menu_down", false)) - int(i.get("menu_up", false)))
	if at < 0: at = 0; pick = buttons[0].id
	if d != Vector2.ZERO:
		if page == "options" and d.x != 0: slide_(pick, d.x); return
		var c: Vector2 = buttons[at].r.get_center(); var best := -1; var score := 1e9 # the nearest button that way
		for k in buttons.size(): var v: Vector2 = buttons[k].r.get_center() - c; var along := v.dot(d); var s := along + absf(v.dot(d.orthogonal())) * 2.4; if k != at and along > 3 and s < score: best = k; score = s
		if best >= 0: _look(buttons[best].id)
	if i.get("ok", false): press(pick)
func _look(id: String) -> void:
	if id == pick: return
	pick = id; game.sfx.hit("select", -4)
	if page == "tree" and Trees.SHAPE.has(id): node_ = id
	if page == "choose" and id.is_valid_int(): chosen = int(id); troupe[chosen].play(Kit.HEROES[Kit.ORDER[chosen]].combo[0].move, 0.4)
func hover(p: Vector2) -> void: for b in buttons: if b.r.has_point(p): _look(b.id)
func click(p: Vector2) -> void:
	if game.clock < since + 0.15: return
	for b in buttons:
		if not b.r.has_point(p): continue
		var again: bool = pick == b.id or page != "tree" or not Trees.SHAPE.has(b.id); _look(b.id)
		if page == "options" and b.id in ["music", "sound", "shake"]: Save.options[b.id] = snappedf(clampf((p.x - b.r.position.x - 130) / 120.0, 0, 1), 0.1); game.sfx.hit("select")
		elif again: press(b.id)
		return
	if page == "title":
		for i in 3: if p.distance_to(_orb(i)) < 20: _touch_orb(i); return
		for s in troupe: if p.distance_to(s.global_position + Vector2(0, -26)) < 30: s.play(Kit.HEROES[s.who].skill.move, 0.7); game.sfx.hit({"ashka": "fire", "maren": "splash", "linden": "leaf"}[s.who]); game.glow.burst(s.global_position - game.stage.position + Vector2(20, -30), Kit.HEROES[s.who].elem, 30, 170, 40, 4, 0.8)

func press(id: String) -> void:
	if id == "": return
	game.sfx.hit("select", 2)
	match page:
		"title":
			match id:
				"go": game.start()
				"new": game.mode = "choose"; enter("choose")
				"options", "help": from = "title"; game.mode = id; enter(id)
		"choose":
			if id == "back": game.mode = "title"; enter("title")
			elif id == "begin" or id == str(chosen): game.sfx.hit("ready"); game.start(Kit.ORDER[chosen])
		"options":
			if id == "numbers": Save.options.numbers = not Save.options.numbers
			if id == "smooth": Save.options.smooth = not Save.options.smooth; game.lag = 0
			if id == "lens": Save.options.lens = not Save.options.lens
			elif id == "full": DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
			elif id == "back": Save.write(); game.mode = from; enter(from)
		"help": if id == "back": game.mode = from; enter(from)
		"paused":
			match id:
				"back", "resume": game.mode = "play"; enter("play")
				"tree": game.mode = "tree"; enter("tree")
				"options", "help": from = "paused"; game.mode = id; enter(id)
				"leave": game.to_title()
		"gift": if gift.t > 0.6: game.mode = "play"; enter("play"); note("Q and E, or 1 2 3, to trade places")
		"tree":
			if id == "back": game.mode = "play"; enter("play")
			elif id in Elements.BASE: tree_elem = id
			elif id == "learn" or Trees.SHAPE.has(id): game.learn(tree_elem, node_)

func slide_(id: String, d: float) -> void: if id in ["music", "sound", "shake"]: Save.options[id] = snappedf(clampf(Save.options[id] + d * 0.1, 0, 1), 0.1); game.sfx.hit("select")

func _button(id: String, r: Rect2, label := "", size := 14, c := Color("f0e6d2")) -> bool:
	buttons.append({"id": id, "r": r}); var on := pick == id
	if label != "": text(Vector2(r.position.x + 14 + (4 if on else 0), r.position.y + r.size.y * 0.5 + size * 0.35), label, size, Color("f5d27a") if on else c); if on: _gem(r.position + Vector2(6, r.size.y / 2), Color("f5d27a"))
	return on
func _gem(p: Vector2, c: Color) -> void: for i in 4: draw_rect(Rect2((p + Vector2(i - 3, -i)).round(), Vector2(1, i * 2 + 1)), c); draw_rect(Rect2((p + Vector2(4 - i, -i)).round(), Vector2(1, i * 2 + 1)), c)

func text(p: Vector2, s: String, size := 12, c := Color("f0e6d2"), al := 0, edge := 3) -> void:
	size = Fx.fit(size)
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; p = (p - Vector2(w * al * 0.5, 0)).round()
	if edge: draw_string_outline(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, edge, Color(0.05, 0.03, 0.08, c.a))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
func para(p: Vector2, s: String, w: float, size := 12, c := Color("d0c2b0"), al := HORIZONTAL_ALIGNMENT_LEFT) -> void: draw_multiline_string(font, p.round(), s, al, w, Fx.fit(size), -1, c)

func bar(r: Rect2, k: float, c: Color, ease_id = null) -> void:
	draw_rect(r.grow(1), Color("0d0912")); draw_rect(r, Color("2a2230"))
	if ease_id != null: shown[ease_id] = maxf(k, lerpf(shown.get(ease_id, k), k, 0.06)); draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * shown[ease_id]), r.size.y)), Color("e8d9b0"))
	var w := roundf(r.size.x * clampf(k, 0, 1)); draw_rect(Rect2(r.position, Vector2(w, r.size.y)), c); draw_rect(Rect2(r.position, Vector2(w, 1)), c.lightened(0.35))
func panel(r: Rect2, edge := Color("6a5a6a")) -> void: draw_rect(r.grow(2), Color(0.04, 0.03, 0.06, 0.95)); draw_rect(r, Color("1c1824")); draw_rect(r, edge, false, 1); for c in [r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)]: _gem(c, edge)
func dim(a: float) -> void: draw_rect(Rect2(0, 0, 640, 360), Color(0.025, 0.02, 0.045, a))

## The sign of an element, painted (tools/build_props.py). `z` 1, 2 or 3 is its size; `c` says how
## it feels: a bright colour shows it lit, a dim one dimmed, and a grey one as not yours yet.
const ORDER_ := ["fire", "water", "grass", "cold", "storm", "diamond"]
static var signs: Texture2D = load("res://assets/scenery/signs.png")
func sign_(p: Vector2, e: String, c: Color, z := 1.0) -> void:
	var j := clampi(int(round(z)) - 1, 0, 2); var n: int = [10, 17, 26][j]; var off := c.s < 0.32 and c.v < 0.5; var k := clampf(0.42 + c.get_luminance() * 1.1, 0.4, 1.0)
	draw_texture_rect_region(signs, Rect2((p + Vector2(3.5, 3.5) * z - Vector2(n, n) / 2).round(), Vector2(n, n)), Rect2(ORDER_.find(e) * 28, (j + (3 if off else 0)) * 28, n, n), Color(k, k, k, c.a) if not off else Color(1, 1, 1, c.a))

func _draw() -> void:
	buttons = []
	if game.white > 0: draw_rect(Rect2(0, 0, 640, 360), Color(game.white_c, game.white))
	match page:
		"title": _title()
		"choose": _choose()
		"load": _loading()
		"options": dim(0.72 if from == "paused" else 0.5); _options()
		"help": dim(0.72 if from == "paused" else 0.5); _help()
		_: _world_hud()
	match page:
		"paused": _paused()
		"tree": _tree()
		"gift": _gift()
		"dead": var k := clampf((game.clock - end_at - 0.3) * 1.4, 0, 1); dim(0.6 * k); text(Vector2(320, 170), "THE ROAD WAITS", 32, Color(Color("d8ccb4"), k), 1, 6); text(Vector2(320, 194), "You wake where you last rested", 13, Color(Color("a89c8c"), k), 1)
		"won": var k := clampf((game.clock - end_at - 0.4) * 1.2, 0, 1); dim(0.62 * k); text(Vector2(320, 150), "BALANCE", 40, Color(Color("f5d27a"), k), 1, 7); text(Vector2(320, 178), "The Warden rests. The world is still yours to walk.", 13, Color(Color("f0e6d2"), k), 1); text(Vector2(320, 214), "PRESS ENTER" if not game.touch.on else "TAP", 13, Color(Color("f5d27a"), k), 1)
	if buttons.size() and not buttons.any(func(b): return b.id == pick): pick = buttons[0].id
	if game.veil > 0: draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.015, 0.03, game.veil))

# ------------------------------------------------------------------ the title
func _play_troupe(dt: float) -> void:
	for i in 3:
		var s: PixelSprite = troupe[i]; var n: Node2D = s.get_parent(); n.visible = game.clock > since
		if s.done and not s.looped: s.play("idle", 1.1, true)
		if page == "title": var x: float = [-64, 46, 100][i]; n.scale = Vector2.ONE; s.position = (Vector2(x, game.world.ground(x)) + game.stage.position).round(); s.face = 1 if i == 0 else -1; s.modulate = Color(0.86, 0.8, 0.78)
		else: n.scale = Vector2(1.5, 1.5); n.position = Vector2(134 + i * 186, 204); s.position = Vector2.ZERO; s.face = 1; s.modulate = Color.WHITE if i == chosen else Color(0.42, 0.42, 0.5)
		if page == "choose" and i == chosen and s.move == "idle" and fmod(game.clock, 2.6) < dt: var c: Array = Kit.HEROES[s.who].combo; s.play(c[randi() % 3].move, 0.5)
		if page == "title": n.position = Vector2.ZERO
		s.tick(dt)
		for a in airs[i]: a.position = s.position; a.modulate = s.modulate; a.tick(dt, Kit.HEROES[s.who].elem, page == "title" or i == chosen, page == "title" or i == chosen, 1.0, Kit.HEROES[s.who].tall)
func _orb(i: int) -> Vector2: return Vector2(472 + [0, 52, 26][i], 118 + [0, 0, 44][i]) + Vector2(sin(game.clock * 1.3 + i * 2), cos(game.clock * 1.1 + i * 2)) * 3 - game.lean * 14
## The title's three signs answer when touched, and two of them together do what they do in the world.
func _touch_orb(i: int) -> void:
	var e: String = orbs[i].e; var p := _orb(i) - game.stage.position; game.glow.burst(p, e, 26, 150, 10, 4, 0.7, 40); game.glow.ring(p, 34, e, 0.4); game.sfx.hit({"fire": "fire", "water": "splash", "grass": "leaf"}[e])
	for k in 3:
		if k == i or game.clock - orbs[k].lit > 2.5: continue
		var r := Elements.reaction(Elements.MARK[orbs[k].e], e); game.sfx.hit(r); game.shake(6); game.glow.number(p + Vector2(0, -40), Elements.REACTION[r].title, Elements.REACTION[r].color, 16); game.glow.ring(p, 90, Elements.REACTION[r].color, 0.6); game.glow.burst(p, Elements.REACTION[r].color, 50, 240, 20, 5, 0.9, 60); orbs[k].lit = -9.0; orbs[i].lit = -9.0; return
	orbs[i].lit = game.clock

func _title() -> void:
	draw_rect(Rect2(0, 0, 300, 360), Color(0.02, 0.02, 0.04, 0.34)); var L := game.lean * 10
	text(Vector2(40, 88) - L, "WIELDERS", 56, Color("f0e6d2"), 0, 8); draw_rect(Rect2(Vector2(42, 98) - L, Vector2(226, 1)), Color("a89c8c")); text(Vector2(42, 114) - L, "working title", 12, Color("a89c8c"))
	for i in 3: var p := _orb(i); var lit: bool = game.clock - orbs[i].lit < 2.5; draw_circle(p, 17, Color(0.04, 0.03, 0.06, 0.6)); draw_arc(p, 17, 0, TAU, 24, Elements.color(orbs[i].e, 2 if lit else 1), 1); sign_((p - Vector2(10, 10)).round(), orbs[i].e, Elements.color(orbs[i].e, 3 if lit else 2), 3.0)
	for i in 3: var a := _orb(i); var b := _orb([1, 2, 0][i]); var d := (b - a).normalized(); draw_line(a + d * 21, b - d * 21, Color(1, 1, 1, 0.16), 1)
	var y := 158
	if Save.run.hero != "":
		_button("go", Rect2(34, y, 210, 24), "CONTINUE", 18); text(Vector2(160, y + 17), "%s, level %d" % [Kit.HEROES[Save.run.hero].name.capitalize(), Save.run.level], 12, Color("a89c8c")); y += 26
	for b in [["new", "NEW GAME"], ["options", "OPTIONS"], ["help", "HOW TO PLAY"]]: _button(b[0], Rect2(34, y, 210, 24), b[1], 18); y += 26

func _choose() -> void:
	dim(0.62); text(Vector2(320, 34), "WHO WILL YOU BE?", 24, Color("f5d27a"), 1, 5)
	for i in 3:
		var k: Dictionary = Kit.HEROES[Kit.ORDER[i]]; var r := Rect2(48 + i * 186, 50, 172, 236); var on := i == chosen; var c := Elements.color(k.elem, 2)
		draw_rect(r, Color(Elements.color(k.elem, 0), 0.5 if on else 0.2)); draw_rect(r, c if on else Color("4a4250"), false, 2 if on else 1); draw_rect(Rect2(r.position + Vector2(20, 154), Vector2(132, 2)), Color(c, 0.4)); buttons.append({"id": str(i), "r": r})
		text(r.position + Vector2(86, 26), k.name, 18, Color("f0e6d2") if on else Color("8a8088"), 1); sign_(r.position + Vector2(8, 10), k.elem, c, 2.0); text(r.position + Vector2(86, 40), k.say, 12, c, 1)
		para(r.position + Vector2(12, 176), k.line, 148, 12, Color("d0c2b0") if on else Color("7a7078"), HORIZONTAL_ALIGNMENT_CENTER)
		text(r.position + Vector2(12, 216), "HEALTH", 12, Color("a89c8c")); bar(Rect2(r.position + Vector2(74, 208), Vector2(84, 5)), k.hp / 120.0, Color("b83a34")); text(r.position + Vector2(12, 230), "REACH", 12, Color("a89c8c")); bar(Rect2(r.position + Vector2(74, 222), Vector2(84, 5)), [0.35, 0.65, 1.0][i], c)
	text(Vector2(320, 306), "You walk alone until you earn the Braided Stone", 12, Color("a89c8c"), 1)
	_button("begin", Rect2(258, 314, 130, 24), "BEGIN", 18); _button("back", Rect2(20, 326, 80, 22), "BACK", 13)

func _loading() -> void:
	var t := game.load_t; draw_texture_rect_region(art[scene], Rect2(0, 0, 640, 360), Rect2((int(t * 7) % 2) * 640, (int(t * 7) / 2 % 2) * 360, 640, 360)); root_bar(clampf(t / LOADING, 0, 1)); if game.load_t < 0.5: draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.015, 0.03, 1 - game.load_t * 2))
## The loading bar: a root that grows across the dark and wakes the three signs as it reaches them.
func root_bar(k: float) -> void:
	for x in int(260 * k): var y := 334 + roundi(sin(x * 0.09) * 3 + sin(x * 0.031) * 2); draw_rect(Rect2(190 + x, y, 1, 3), Color("5e4532")); draw_rect(Rect2(190 + x, y, 1, 1), Color("a88a5e")); if x % 23 == 11: draw_rect(Rect2(190 + x, y - 4, 2, 4), Color("7f8a44"))
	for i in 3: var x = 190 + [0.2, 0.55, 0.92][i] * 260; var on: bool = k >= [0.2, 0.55, 0.92][i]; sign_(Vector2(roundf(x) - 7, 312), Elements.BASE[i], Elements.color(Elements.BASE[i], 2) if on else Color("2c2834"), 2.0)

func _options() -> void:
	panel(Rect2(170, 70, 300, 272)); text(Vector2(320, 100), "OPTIONS", 24, Color("f5d27a"), 1, 5); var y := 118
	for o in [["music", "Music"], ["sound", "Sounds"], ["shake", "Screen shake"]]: _button(o[0], Rect2(190, y, 260, 24), o[1], 14); bar(Rect2(320, y + 9, 120, 6), Save.options[o[0]], Color("b98a3c")); y += 28
	_button("numbers", Rect2(190, y, 260, 24), "Damage numbers: " + ("on" if Save.options.numbers else "off"), 14); _button("smooth", Rect2(190, y + 28, 260, 24), "Motion: " + ("smooth" if Save.options.smooth else "light, for slow devices"), 14); _button("lens", Rect2(190, y + 56, 260, 24), "Light and heat effects: " + ("on" if Save.options.lens else "off"), 14); _button("full", Rect2(190, y + 84, 260, 24), "Full screen", 14); _button("back", Rect2(190, y + 114, 260, 24), "Back", 14)

func _help() -> void:
	panel(Rect2(90, 40, 460, 282)); text(Vector2(320, 70), "HOW TO PLAY", 24, Color("f5d27a"), 1, 5)
	var rows := [["A D", "walk either way"], ["SPACE", "jump, hold to rise"], ["J / CLICK", "attack (and S: dive)"], ["K / RIGHT CLICK", "skill"], ["L / SHIFT", "dash, hold to sprint and fly"], ["T", "skill tree"], ["R", "become the element"], ["Q E / 1 2 3", "trade places"], ["F", "use"]] if not game.touch.on else [["LEFT THUMB", "walk"], ["HIT, SKILL", "attack"], ["DASH, JUMP", "sprint, then fly"], ["TREE", "learn"], ["FORM", "become the element"], ["SWAP", "trade places"]]
	for i in rows.size(): text(Vector2(226, 94 + i * 17), rows[i][0], 12, Color("f5d27a"), 2); text(Vector2(238, 94 + i * 17), rows[i][1], 12)
	var tips_ := ["Fire beats grass, grass beats water, water beats fire.", "Two different elements on one foe react.", "Strike a shrine while it is awake: it adds its element to yours.", "Enter a land too early and it kills you."]
	for i in 4: para(Vector2(370, 94 + i * 48 - (0 if i == 0 else -4)), tips_[i], 168, 12)
	_button("back", Rect2(270, 290, 100, 24), "Back", 14)

# ------------------------------------------------------------------ in the world
func _world_hud() -> void:
	_over_foes(); _party()
	if warn.size():
		var k := clampf(game.danger, 0, 1); var pulse := 0.5 + 0.5 * sin(game.clock * 6); for i in 6: draw_rect(Rect2(i * 7, i * 7, 640 - i * 14, 360 - i * 14), Color(0.62, 0.08, 0.08, (0.2 - i * 0.03) * k * (0.6 + 0.4 * pulse)), false, 7)
		text(Vector2(320, 172), "TURN BACK", 24, Color(Color("ff8a78"), k), 1, 6); text(Vector2(320, 190), warn.why, 13, Color(Color("f0e6d2"), k), 1); text(Vector2(320, 206), "You are level %d. Come back at level %d." % [Save.run.level, warn.lv], 12, Color(Color("d8ccb4"), k), 1)
	if big.size() and big.t < 3.4 and page == "play": var a := minf(minf(1, big.t * 2), (3.4 - big.t) * 2); var c := Color("f0e6d2") if big.e == "" else Elements.color(big.e, 2); text(Vector2(320, 104), big.a, 32, Color(c, a), 1, 6); draw_rect(Rect2(320 - 110 * minf(1, big.t * 2), 112, 220 * minf(1, big.t * 2), 1), Color(c, a)); text(Vector2(320, 130), big.b, 12, Color("d8ccb4", a), 1)
	if cry.size() and cry.t < 1.5: text(Vector2(320, 74 - 6 * minf(1, cry.t * 5)), cry.a, 24, Color(Elements.color(cry.e, 2), minf(1, (1.5 - cry.t) * 3)), 1, 6)
	if words.size() and words.t < 3.4:
		var a := minf(minf(1, words.t * 3), (3.4 - words.t) * 2); draw_rect(Rect2(0, 360 - 44 * a, 640, 44 * a), Color("08060c"))
		for i in 2: text(Vector2(320, 334 + i * 16), words.k.lore[i], 13, Color("f0e6d2", clampf(words.t * 2 - i * 0.9, 0, 1) * a), 1)
	if page != "play": return
	for i in notes.size(): text(Vector2(320, (330 if game.boss == null else 306) - i * 15), notes[-1 - i].s, 12, Color("d8ccb4", minf(1, (4 - notes[-1 - i].t) * 2)), 1)
	var key := "F" if not game.touch.on else "USE"; var hp: Vector2 = game.hero.position + game.stage.position + Vector2(0, -72)
	var h := game.hero
	if h.elem == "fire" and h.form <= 0 and (h.aloft or h.fuel < 0.99): var p: Vector2 = (h.position + game.stage.position + Vector2(-14, 8)).round(); draw_rect(Rect2(p, Vector2(28, 4)), Color("0d0912")); draw_rect(Rect2(p + Vector2(1, 1), Vector2(26 * h.fuel, 2)), Elements.color("fire", 2 if h.fuel > 0.25 or fmod(game.clock, 0.2) < 0.1 else 0))
	if game.run_n > 2: var a := minf(1, game.run_t * 2); var pop := 1.0 - clampf((game.run_t - 2.0) * 5, 0, 1); text(Vector2(628, 96 - 3 * (1 - pop)), str(game.run_n), 28 if pop > 0.5 else 36, Color(Elements.color(h.elem, 2 if game.run_n < 20 else 3), a), 2, 5); text(Vector2(628, 112), "HITS", 12, Color(Color("d8ccb4"), a), 2)
	for q in game.world.altars:
		if absf(q.x - h.position.x) > 130 or q.braid and not Save.run.stone and game.trial < 0: continue
		var p: Vector2 = Vector2(q.x, game.world.ground(q.x) - 122) + game.stage.position; sign_(p + Vector2(-9, -26), q.elem, Elements.color(q.elem, 2 if q.heat > 0.5 else 0) if q.spent <= 0 else Color("4a4250"), 2.0)
		text(p, "STRIKE THE SHRINE" if q.heat > 0.5 else "it is spent" if q.spent > 0 else "it is stirring" if q.t > 2.0 else "it sleeps", 12, Elements.color(q.elem, 2) if q.heat > 0.5 else Color("a89c8c"), 1)
	if near == "camp": text(hp, key + ": skill tree", 12, Color("f5d27a"), 1)
	if near == "shrine": text(hp, key + ": take the trial" if Save.run.level >= 5 else "The stone is silent (level 5)", 12, Color("8df0ff"), 1)

## Marked ground: small tongues, drops or shoots along it, following every step.
func _ground(p: Dictionary, o: Vector2, c: Color) -> void:
	for i in int(p.r * 2 / 4.0):
		var x: float = p.p.x - p.r + i * 4 + (i * 7 % 3); var y: float = game.floor_at(x, p.p.y - 30); if absf(y - p.p.y) > 26: continue
		var h := 1.0 + absf(sin(i * 2.3 + game.clock * (9 if p.kind == "burning" else 2))) * (3 if p.kind != "wet" else 1); draw_rect(Rect2(x + o.x, y + o.y - h + 1, 2 if p.kind != "wet" else 3, h), Color(c, minf(0.75, p.t)))

func _over_foes() -> void:
	var o := game.stage.position
	for w in game.warns: var k: float = 1 - w.t / w.len; var x: float = w.x + o.x; var y := game.world.ground(w.x) + o.y - 1; var c := Elements.color(w.elem, 2); draw_rect(Rect2(x - w.r, y, w.r * 2, 3), Color(c, 0.4)); draw_rect(Rect2(x - w.r * k, y, w.r * 2 * k, 3), c)
	for p in game.patches + game.world.wild: if p.t > 0 and absf(p.p.x + o.x - 320) < 360: _ground(p, o, Elements.color({"burning": "fire", "wet": "water", "rooted": "grass"}[p.kind], 2))
	if game.world.SHRINE + o.x > -60 and game.world.SHRINE + o.x < 700 and not Save.run.stone: var p := Vector2(World.SHRINE, game.world.ground(World.SHRINE) - 56 + 2 * sin(game.clock * 2)) + o; _stone(p, 1.0)
	for f in game.foes:
		if f.nap or f.state == "dead" or f.cfg.has("boss"): continue
		var p: Vector2 = (f.position + o + Vector2(0, -f.cfg.h - 12)).round(); var much: bool = f.level > Save.run.level + 2
		if f.bar > 0 or much: bar(Rect2(p.x - 14, p.y, 28, 3), f.hp / f.top, Elements.color(f.elem, 2), f); text(p + Vector2(18, 5), str(f.level), 12, Color("ff8a78") if much else Color("a89c8c"))
		if f.mark != "": var e: String = {"burning": "fire", "wet": "water", "rooted": "grass", "chilled": "cold", "frozen": "cold"}[f.mark]; draw_rect(Rect2(p.x - 5, p.y - 13, 11, 11), Color(0.05, 0.03, 0.08, 0.8)); sign_(p + Vector2(-3, -11), e, Elements.color(e, 2))
	for s in game.shots: var p: Vector2 = (s.p + o).round(); var z: float = s.r; draw_rect(Rect2(p - Vector2(z, z) / 2, Vector2(z, z)), Elements.color(s.elem, 1)); draw_rect(Rect2(p - Vector2(z, z) / 4, Vector2(z, z) / 2), Elements.color(s.elem, 3))
	if game.boss and game.boss.state != "dead": var f := game.boss; text(Vector2(320, 330), "THE WARDEN", 13, Color("f0e6d2"), 1); sign_(Vector2(372, 321), f.elem, Elements.color(f.elem, 2)); bar(Rect2(150, 336, 340, 7), f.hp / f.top, Elements.color(f.elem, 1), f); for k in [0.34, 0.68]: draw_rect(Rect2(150 + 340 * k, 336, 1, 7), Color("0d0912"))

func _stone(p: Vector2, z: float) -> void: # three strands wound into one
	for i in 3: var c := Elements.color(Elements.BASE[i], 2); for k in 26: var a := k * 0.24 + i * TAU / 3; draw_rect(Rect2((p + Vector2(sin(a) * 9 * sin(k * 0.12), k * 0.9 - 12) * z).round(), Vector2(3, 3) * z), c if k % 5 else Elements.color(Elements.BASE[i], 3))

func _party() -> void:
	var h := game.hero; var y := 10
	for i in h.team.size():
		var m: Dictionary = h.team[i]; var k: Dictionary = Kit.HEROES[m.id]; var on := i == h.now; var e: String = k.elem; var x := 10; var c := Elements.color(e, 2) if not m.down else Color("5a5560"); var z := 22 if on else 18
		draw_rect(Rect2(x, y, z, z), Color("0d0912")); draw_rect(Rect2(x + 1, y + 1, z - 2, z - 2), Elements.color(e, 0) if not m.down else Color("221e28")); sign_(Vector2(x + (4 if on else 5), y + (4 if on else 5)), e, c, 2.0 if on else 1.0)
		if on: draw_rect(Rect2(x, y, 22, 22), c, false, 1); bar(Rect2(x + 27, y + 2, 126, 8), m.hp / m.max, Color("b83a34"), m.id); text(Vector2(x + 27, y + 24), k.name, 12); bar(Rect2(x + 78, y + 16, 75, 3), 1 - m.cd / ((Kit.TITAN.skill if h.form > 0 else k.skill).cd), Elements.color(e, 1)); y += 31
		else: bar(Rect2(x + 23, y + 6, 60, 4), m.hp / m.max, Color("8a3432") if not m.down else Color("3a3440"), m.id); text(Vector2(x + 87, y + 12), str(i + 1), 12, Color("a89c8c")); y += 23
	var lv: int = Save.run.level; text(Vector2(630, 24), "LEVEL %d" % lv, 14, Color("f0e6d2"), 2); bar(Rect2(538, 30, 92, 4), float(Save.run.xp) / Trees.need(lv) if lv < Trees.TOP else 1.0, Color("b98a3c"))
	var pts := Trees.points(lv, Save.run.learned[h.kit.elem]); if pts > 0: text(Vector2(630, 50), ("T: " if not game.touch.on else "") + "%d to learn" % pts, 12, Color("f5d27a") if fmod(game.clock, 1.0) < 0.6 or point <= 0 else Color.WHITE, 2)
	if game.mods.can_form <= 0: return
	var full := h.surge >= 100; var e2: String = Elements.EVOLVED[h.kit.elem]; var P := Vector2(34, 334); var v: float = h.form / (Kit.TITAN.time + game.mods.form) if h.form > 0 else h.surge / 100.0
	for i in 40: var a := -PI / 2 + TAU * i / 40.0; var lit_: bool = i / 40.0 < v; draw_rect(Rect2((P + Vector2(cos(a), sin(a)) * 17).round() - Vector2(1, 1), Vector2(3, 3)), (Elements.color(e2, 2 if not full or fmod(game.clock, 0.3) < 0.15 else 3)) if lit_ else Color("2a2230"))
	sign_(P - Vector2(7, 7), e2, Elements.color(e2, 3 if full or h.form > 0 else 1) if v > 0.02 else Color("4a4250"), 2.0)
	if full: text(P + Vector2(24, 4), ("R: " if not game.touch.on else "FORM: ") + h.kit.form, 12, Elements.color(e2, 2 if fmod(game.clock, 0.6) < 0.4 else 3))

func _paused() -> void:
	dim(0.66); text(Vector2(320, 84), "PAUSED", 32, Color("f0e6d2"), 1, 6); var y := 108
	for b in [["resume", "RESUME"], ["tree", "SKILL TREE"], ["options", "OPTIONS"], ["help", "HOW TO PLAY"], ["leave", "SAVE AND LEAVE"]]: _button(b[0], Rect2(236, y, 180, 26), b[1], 18); y += 28
	var r := Save.run; text(Vector2(320, 278), "%s, level %d     %d foes     %d:%02d" % [Kit.HEROES[r.hero].name.capitalize(), r.level, r.kills, int(r.time) / 60, int(r.time) % 60], 12, Color("a89c8c"), 1); text(Vector2(320, 294), game.world.region(game.hero.position.x).name, 12, Color("a89c8c"), 1)

# ------------------------------------------------------------------ the skill tree
func _node(id: String) -> Vector2: var a: Vector2 = Trees.SHAPE[id].at; return Vector2(64 + a.x * 52, 92 + a.y * 62)
func _tree() -> void:
	dim(0.86); var e := tree_elem; var c := Elements.color(e, 2); var L: Array = Save.run.learned[e]; var lv: int = Save.run.level; var pts := Trees.points(lv, L); var mine := Elements.BASE.filter(func(b): return game.hero.team.any(func(m): return Kit.HEROES[m.id].elem == b))
	for i in 3: var b: String = Elements.BASE[i]; var r := Rect2(24 + i * 112, 14, 106, 26); var have := b in mine; draw_rect(r, Color(Elements.color(b, 0), 0.75 if b == e else 0.3)); draw_rect(r, Elements.color(b, 2) if b == e else Color("4a4250"), false, 1); sign_(r.position + Vector2(7, 6), b, Elements.color(b, 2) if have else Color("5a5560"), 2.0); text(r.position + Vector2(28, 18), b.to_upper() if have else "LOCKED", 14, Color("f0e6d2") if have else Color("6a6270")); if have: buttons.append({"id": b, "r": r}); if pick == b: draw_rect(r.grow(1), Color("f5d27a"), false, 1)
	for id in Trees.SHAPE: # branches first
		var n: Dictionary = Trees.SHAPE[id]; if n.from == "": continue
		var a := _node(n.from); var b := _node(id); var got: bool = id in L; for k in 24: var t := k / 23.0; var p := a.lerp(b, t) + Vector2(sin(t * PI) * 5 * signf(b.x - a.x), 0); draw_rect(Rect2(p.round() - Vector2(1, 1), Vector2(3, 3) if got else Vector2(2, 2)), c if got else Color("3e3646"))
	for id in Trees.SHAPE:
		var p := _node(id); var got: bool = id in L; var can := Trees.can(id, L, lv); var big_: bool = id == "form"; var z := 19.0 if big_ else 14.0; buttons.append({"id": id, "r": Rect2(p - Vector2(20, 20), Vector2(40, 40))})
		draw_circle(p, z + 2, Color("0d0912")); draw_circle(p, z, Elements.color(e, 0) if got else Color("241e2c")); draw_arc(p, z, 0, TAU, 28, c if got else Color("f5d27a") if can else Color("4a4250"), 2 if got or can else 1)
		var s := Elements.EVOLVED[e] as String if id in ["call", "form", "long"] else e; sign_((p - Vector2(7, 7)).round(), s, Elements.color(s, 3 if got else 1) if got or can else Color("4a4250"), 2.0)
		if id == node_: draw_arc(p, z + 5, 0, TAU, 30, Color.WHITE, 1)
		if can and fmod(game.clock, 1.0) < 0.5: draw_arc(p, z + 3, 0, TAU, 28, Color("f5d27a"), 1)
	var w: Array = Trees.WORDS[e][node_]; var n: Dictionary = Trees.SHAPE[node_]; panel(Rect2(432, 60, 188, 196), c); text(Vector2(526, 86), w[0], 16, c, 1); para(Vector2(444, 112), w[1], 164, 13, Color("f0e6d2"), HORIZONTAL_ALIGNMENT_CENTER)
	if node_ == "form": for i in 2: para(Vector2(444, 146 + i * 28), Kit.HEROES[Kit.ORDER[Elements.BASE.find(e)]].lore[i], 164, 12, Color("a89c8c"), HORIZONTAL_ALIGNMENT_CENTER)
	if node_ in L: text(Vector2(526, 236), "Learned", 13, c, 1)
	elif Trees.can(node_, L, lv): _button("learn", Rect2(476, 220, 110, 24), "LEARN", 16)
	else: text(Vector2(526, 236), "Needs level %d" % n.lv if lv < n.lv else "Learn %s first" % Trees.WORDS[e][n.from][0] if n.from != "" and n.from not in L else "No points left", 12, Color("ff8a78"), 1)
	text(Vector2(526, 282), "%d to learn" % pts, 16, Color("f5d27a") if pts > 0 else Color("6a6270"), 1); text(Vector2(526, 298), "A point comes with every level", 12, Color("a89c8c"), 1); _button("back", Rect2(480, 318, 100, 24), "Back", 14)

func _gift() -> void:
	dim(0.78); var k := clampf(gift.t * 1.2, 0, 1); _stone(Vector2(320, 120), 3.0); text(Vector2(320, 206), "THE BRAIDED STONE", 28, Color(Color("f5d27a"), k), 1, 6)
	for i in 3: text(Vector2(320, 230 + i * 17), ["Three strands, one from each people, wound before they stopped speaking.", "Hold it and the other two can hear you.", "They have been walking toward you for some time."][i], 13, Color(Color("f0e6d2"), clampf(gift.t - i * 0.5, 0, 1)), 1)
	if gift.t > 0.6: _button("ok", Rect2(262, 292, 130, 24), "CALL THEM", 16)
