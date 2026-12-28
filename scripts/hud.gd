class_name Hud
extends Control
## Everything flat on the screen: health and levels while you play, and every menu.
## A menu is a list of buttons, laid out again each frame; keys, mouse, pad and touch all use it.

const LOADING := 2.2       ## seconds the loading picture stays, at least
var game: Game
var runes_ := {}           ## the painted letters, by the way they are made
var page := "title"
var since := 0.0           ## when this page opened
var buttons := []          ## {id, r}
var pick := ""             ## the button under the finger, the mouse or the keys
var end_at := 0.0
var big := {}
var cry := {}
var words := {}
var rested := 0            ## what was made safe just now
var gained := 0.0          ## something has just been picked up
var by_fire := false       ## the tree and the map go back to where they were opened from
var party_y := 60.0        ## where the portraits end
var notes := []
var said := {}             ## the art just used: {s, e, t}
var warn := {}             ## the region that is killing you
var near := ""
var gift := {}
var point := 0.0
var shown := {}
var rival := ""
var sleeper := ""          ## one you could wake
var asleep := {}           ## a beast you are too weak to wake
var prize := {}            ## what beating one gave you
var mark_ := 0             ## the fire picked out on the map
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
	for e in Elements.ALL: orbs.append({"e": e, "lit": -9.0})
	for i in Kit.ORDER.size(): var n := Node2D.new(); var s := PixelSprite.new(); n.add_child(s); airs.append(Aura.pair(n, s)); add_child(n); s.setup(Kit.ORDER[i]); troupe.append(s)
	for i in 2: art[i] = load("res://assets/scenery/load_%d.png" % i)
	scene = randi() % 2

func enter(p: String) -> void:
	page = p; since = game.clock; buttons = []; pick = ""
	if p in ["play", "load"]: warn = {}; near = ""; by_fire = false
	if p == "fire": by_fire = true; racks = {}
	if p == "load": scene = 1 - scene
	if p == "map": mark_ = game.world.near_camp(game.hero.position.x, 60); if mark_ == 99999: mark_ = Save.run.camp
	if p == "tree": tree_elem = game.hero.kit.elem; node_ = "root"
	for s in troupe: s.get_parent().visible = false
	if p in ["paused", "dead"]: _figure().setup(Arms.sheet(game.hero.id, game.hero.arm))
	elif p in ["title", "choose"]: for i in troupe.size(): troupe[i].setup(Kit.ORDER[i])
	if p == "dead": _figure().play("fall", 0.7)
func banner(a: String, b: String, e: String) -> void: big = {"a": a, "b": b, "e": e, "t": 0.0}
## The sign of a land, whenever you walk into it.
func land(g: Dictionary, b: String) -> void: big = {"a": g.name, "b": b, "e": g.elem, "land": g.land, "t": 0.0}
func say_art(s: String, e: String) -> void: said = {"s": s, "e": e, "t": 0.0}
func shout(a: String, e: String) -> void: cry = {"a": a, "e": e, "t": 0.0}
func lore(k: Dictionary) -> void: words = {"k": k, "t": 0.0}
func note(s: String) -> void:
	if notes.is_empty() or notes[-1].s != s: notes.append({"s": s, "t": 0.0})
func tick(dt: float) -> void:
	for d in [big, cry, words, gift, prize, said]: if d.size(): d.t += dt
	for n in notes: n.t += dt
	notes = notes.filter(func(n): return n.t < 4.0); point -= dt
	if page in ["title", "choose", "paused", "dead"]: _play_troupe(dt)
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
	if page == "map" and id.begins_with("fire"): mark_ = int(id.substr(4))
	if page == "choose" and id.is_valid_int(): chosen = int(id); troupe[chosen].play(Kit.HEROES[Kit.ORDER[chosen]].combo[0].move, 0.4)
func hover(p: Vector2) -> void: for b in buttons: if b.r.has_point(p): _look(b.id)
func click(p: Vector2) -> void:
	if game.clock < since + 0.15: return
	for b in buttons:
		if not b.r.has_point(p): continue
		var again: bool = pick == b.id or page not in ["tree", "map"] or b.id == "back" or page == "tree" and not Trees.SHAPE.has(b.id); _look(b.id)
		if page == "options" and b.id in ["music", "sound", "shake"]: Save.options[b.id] = snappedf(clampf((p.x - b.r.position.x - 130) / 120.0, 0, 1), 0.1); game.sfx.hit("select")
		elif again: press(b.id)
		return
	if page == "title":
		for i in orbs.size(): if p.distance_to(_orb(i)) < 20: _touch_orb(i); return
		for s in troupe: if p.distance_to(s.global_position + Vector2(0, -26)) < 30: s.play(Kit.HEROES[s.who.get_slice("_", 0)].skill.move, 0.7); game.sfx.hit({"ashka": "fire", "maren": "splash", "linden": "leaf", "kestrel": "gust"}[s.who]); game.glow.burst(s.global_position - game.stage.position + Vector2(20, -30), Kit.HEROES[s.who.get_slice("_", 0)].elem, 30, 170, 40, 4, 0.8)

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
				"map": game.mode = "map"; enter("map")
				"options", "help": from = "paused"; game.mode = id; enter(id)
				"leave": game.to_title()
		"dead":
			match id:
				"again": game.again()
				"rise": game._wake()
				"leave": game._wake(); game.to_title()
		"fire":
			match id:
				"out", "back": game.mode = "play"; enter("play")
				"tree", "map", "arms": game.mode = id; enter(id)
				_:
					var n := int(id.right(1))
					if id.begins_with("hunt"): var H: Dictionary = _hunts()[n]; Save.run.hunt = {} if Save.run.hunt.get("at", -1.0) == H.at and Save.run.hunt.kind == H.kind else H; Save.write(); game.sfx.hit("ready", -3)
					elif id.begins_with("temper"): game.buy(Spoils.offers(game.hero.kit.elem, Save.run.tempers, Save.run.turn)[n])
		"arms":
			if id == "back": _back()
			elif id.begins_with("arm"):
				var n := int(id.right(1)); var h := game.hero; if not Arms.can(n, Save.run.finds[h.kit.elem].size()): game.sfx.hit("select", 0, 0.6); return
				Save.run.arms[h.id] = n; game.refresh(); Save.write(); game.sfx.hit("gate", 0, 1.5); game.sfx.hit("ready", -4)
		"gift": if gift.t > 0.6: game.mode = "play"; enter("play")
		"map":
			if id == "back": _back()
			elif id.begins_with("fire"):
				var x := int(id.substr(4)); mark_ = x
				if game.boss or game.trial >= 0: game.sfx.hit("select", 0, 0.6)
				elif near != "camp": note("You can only travel from beside a fire"); game.sfx.hit("select", 0, 0.6)
				elif x != Save.run.camp: game.go_to(x + 26.0)
		"tree":
			if id == "back": _back()
			elif id in Elements.ALL: tree_elem = id
			elif id == "learn" or Trees.SHAPE.has(id): game.learn(tree_elem, node_)

func _back() -> void: game.mode = "fire" if by_fire else "play"; enter(game.mode)
func slide_(id: String, d: float) -> void: if id in ["music", "sound", "shake"]: Save.options[id] = snappedf(clampf(Save.options[id] + d * 0.1, 0, 1), 0.1); game.sfx.hit("select")

func _button(id: String, r: Rect2, label := "", size := 14, c := Color("f0e6d2")) -> bool:
	buttons.append({"id": id, "r": r}); var on := pick == id
	if label != "": text(Vector2(r.position.x + 14 + (4 if on else 0), r.position.y + r.size.y * 0.5 + size * 0.35), label, size, Color("f5d27a") if on else c); if on: _gem(r.position + Vector2(6, r.size.y / 2), Color("f5d27a"))
	return on
func _gem(p: Vector2, c: Color) -> void: for i in 4: draw_rect(Rect2((p + Vector2(i - 3, -i)).round(), Vector2(1, i * 2 + 1)), c); draw_rect(Rect2((p + Vector2(4 - i, -i)).round(), Vector2(1, i * 2 + 1)), c)

## Every line that is written claims its place in `taken`, and nothing else may be written there. What belongs somewhere (text, runes)
## goes first; what floats about in the world (put) looks for room near where it wanted to be, or waits. `seen` is for the test (overlap).
var taken: Array[Rect2] = []
var seen := []
static func box(p: Vector2, s: String, size: int, al := 0) -> Rect2: var z := Fx.fit(size); var w := Fx.cut(size).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x; var u := z / 16.0; return Rect2((p - Vector2(w * al * 0.5, 0)).round() + Vector2(0, -11 * u), Vector2(w, 14 * u))
func claim(r: Rect2, what: String) -> void: taken.append(r); if game.opts.has("overlap"): seen.append([r, what])
func room(r: Rect2) -> bool: return r.position.x >= 0 and r.end.x <= 640 and r.position.y >= 2 and r.end.y <= 358 and not taken.any(func(q): return q.intersects(r))
func text(p: Vector2, s: String, size := 12, c := Color("f0e6d2"), al := 0, edge := 3) -> void:
	if s == "" or c.a <= 0.01: return
	claim(box(p, s, size, al), s); var font := Fx.cut(size); size = Fx.fit(size)
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; p = (p - Vector2(w * al * 0.5, 0)).round()
	if edge: draw_string_outline(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, edge, Color(0.05, 0.03, 0.08, c.a))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
## Write it as near to p as there is room, looking first the way it is told (up -1, down 1). Says whether it could.
func put(p: Vector2, s: String, size := 12, c := Color("f0e6d2"), al := 0, way := -1, far := 60) -> bool:
	var r := box(p, s, size, al); p.x += clampf(r.position.x, 4, 636 - r.size.x) - r.position.x; r = box(p, s, size, al)
	for d in range(0, far, 2): for q in [way, -way]: if room(Rect2(r.position + Vector2(0, d * q), r.size)): text(p + Vector2(0, d * q), s, size, c, al); return true
	return false
func para(p: Vector2, s: String, w: float, size := 12, c := Color("d0c2b0"), al := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var z := Fx.cut(size).get_multiline_string_size(s, al, w, Fx.fit(size)); claim(Rect2(p + Vector2((w - z.x) / 2 if al == HORIZONTAL_ALIGNMENT_CENTER else 0.0, -11), z - Vector2(0, 4)), s); draw_multiline_string(Fx.cut(size), p.round(), s, al, w, Fx.fit(size), -1, c)

func bar(r: Rect2, k: float, c: Color, ease_id = null) -> void:
	draw_rect(r.grow(1), Color("0d0912")); draw_rect(r, Color("2a2230"))
	if ease_id != null: shown[ease_id] = maxf(k, lerpf(shown.get(ease_id, k), k, 0.06)); draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * shown[ease_id]), r.size.y)), Color("e8d9b0"))
	var w := roundf(r.size.x * clampf(k, 0, 1)); draw_rect(Rect2(r.position, Vector2(w, r.size.y)), c); draw_rect(Rect2(r.position, Vector2(w, 1)), c.lightened(0.35))
func panel(r: Rect2, edge := Color("6a5a6a")) -> void: draw_rect(r.grow(2), Color(0.04, 0.03, 0.06, 0.95)); draw_rect(r, Color("1c1824")); draw_rect(r, edge, false, 1); for c in [r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)]: _gem(c, edge)
func dim(a: float) -> void: draw_rect(Rect2(0, 0, 640, 360), Color(0.025, 0.02, 0.045, a))

## A word in letters made of an element: root, fire, water, grass, stone, azure, abyss, elder.
## `t` seconds since it appeared: the letters come up one after another. Below 0 it is simply there.
static var RUNES: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/type/runes.json"))
func rune_width(s: String, z := 1.0) -> float:
	var w := 0.0; for ch in s: w += (RUNES.wide.get(ch, 6.0) + 4.6) * z
	return w - 4.6 * z
func runes(p: Vector2, s: String, way: String, al := 0, a := 1.0, z := 1.0, t := -1.0) -> void:
	s = s.to_upper(); if not runes_.has(way): runes_[way] = load("res://assets/type/runes_%s.png" % way)
	var x := p.x - rune_width(s, z) * al * 0.5; var n := 0; if a <= 0.01: return
	claim(Rect2(x, p.y - 28 * z, rune_width(s, z), 30 * z), s)
	for ch in s:
		var k: int = RUNES.order.find(ch); if k >= 0:
			var u := 1.0 if t < 0 else clampf(t * 5 - n * 0.22, 0, 1); var pop := 1.0 + 0.6 * sin(u * PI) * float(t >= 0) * (1 - u); var bob := sin(game.clock * 2.6 + n * 0.8) * 0.8 * z
			if u > 0: draw_texture_rect_region(runes_[way], Rect2((Vector2(x - 8 * z, p.y - 34 * z + bob + (1 - u) * 10)).round(), Vector2(36, 44 * pop) * z), Rect2(k % 12 * 36, k / 12 * 44, 36, 44), Color(1.12, 1.12, 1.12, a * u))
		x += (RUNES.wide.get(ch, 6.0) + 4.6) * z; n += 1
func way_(e: String) -> String: return e if e in ORDER_ else "stone"

## The sign of an element, painted (tools/build_props.py). `z` 1, 2 or 3 is its size; `c` says how
## it feels: a bright colour shows it lit, a dim one dimmed, and a grey one as not yours yet.
const ORDER_ := ["fire", "water", "grass", "azure", "abyss", "elder", "wind", "gale"]
const SHOTS := ["fire", "water", "grass", "azure", "abyss", "elder", "wind", "gale"]
static var signs: Texture2D = load("res://assets/scenery/signs.png")
func sign_(p: Vector2, e: String, c: Color, z := 1.0) -> void:
	var j := clampi(int(round(z)) - 1, 0, 2); var n: int = [10, 17, 26][j]; var off := c.s < 0.32 and c.v < 0.5; var k := clampf(0.42 + c.get_luminance() * 1.1, 0.4, 1.0)
	draw_texture_rect_region(signs, Rect2((p + Vector2(3.5, 3.5) * z - Vector2(n, n) / 2).round(), Vector2(n, n)), Rect2(ORDER_.find(e) * 28, (j + (3 if off else 0)) * 28, n, n), Color(k, k, k, c.a) if not off else Color(1, 1, 1, c.a))

func _draw() -> void:
	if game.opts.has("overlap"): _clash()
	buttons = []; taken = []; seen = []
	if game.white > 0: draw_rect(Rect2(0, 0, 640, 360), Color(game.white_c, game.white))
	match page:
		"title": _title()
		"choose": _choose()
		"load": _loading()
		"options": dim(0.72 if from == "paused" else 0.5); _options()
		"help": dim(0.72 if from == "paused" else 0.5); _help()
		"play": _world_hud()
	match page:
		"paused": _paused()
		"fire": _fire()
		"arms": _arms_()
		"tree": _tree()
		"map": _map()
		"gift": _gift()
		"dead": _dead()
		"won": var k := clampf((game.clock - end_at - 0.4) * 1.2, 0, 1); dim(0.62 * k); runes(Vector2(320, 148), "BALANCE", "stone", 1, k, 2.0, game.clock - end_at - 0.4); text(Vector2(320, 178), "The Warden rests. The world is still yours to walk.", 13, Color(Color("f0e6d2"), k), 1); text(Vector2(320, 214), "PRESS ENTER" if not game.touch.on else "TAP", 13, Color(Color("f5d27a"), k), 1)
	if buttons.size() and not buttons.any(func(b): return b.id == pick): pick = buttons[0].id
	if game.veil > 0: draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.015, 0.03, game.veil))

# ------------------------------------------------------------------ the title
## The picture of whoever you are playing, out of those kept for the menus.
func _figure() -> PixelSprite: return troupe[maxi(0, Kit.ORDER.find(game.hero.id))]
func _play_troupe(dt: float) -> void:
	for i in troupe.size():
		var s: PixelSprite = troupe[i]; var n: Node2D = s.get_parent(); var me: bool = s == _figure(); n.visible = game.clock > since and (page in ["title", "choose"] or me); if not n.visible: continue
		if s.done and not s.looped and page != "dead": s.play("idle", 1.1, true)
		n.position = Vector2.ZERO; n.scale = Vector2.ONE; s.position = Vector2.ZERO; s.face = 1; s.modulate = Color.WHITE
		match page:
			"title": var x: float = Game.STANDS[game.stand] + PLACES[i]; s.position = (Vector2(x, game.world.ground(x)) + game.stage.position).round(); s.face = -1; s.modulate = Color(0.9, 0.84, 0.82)
			"choose": n.scale = Vector2(1.5, 1.5); n.position = Vector2(89 + i * 154, 196); s.modulate = Color.WHITE if i == chosen else Color(0.42, 0.42, 0.5)
			"paused": n.scale = Vector2(1.5, 1.5); n.position = Vector2(300, 184)
			"dead": var k := clampf((game.clock - end_at - 0.4) * 1.6, 0, 1); n.scale = Vector2(2, 2); n.position = Vector2(150, 262); s.modulate = Color(1, 0.9, 0.9, k)
		if page == "choose" and i == chosen and s.move == "idle" and fmod(game.clock, 2.6) < dt: var c: Array = Kit.HEROES[s.who.get_slice("_", 0)].combo; s.play(c[randi() % 3].move, 0.5)
		s.tick(dt)
		for a in airs[i]: a.position = s.position; a.modulate = s.modulate; a.tick(dt, Kit.HEROES[s.who.get_slice("_", 0)].elem, page != "choose" or i == chosen, page == "title" or page == "choose" and i == chosen, 1.0, Kit.HEROES[s.who.get_slice("_", 0)].tall)
const PLACES := [40.0, 96.0, 146.0, 200.0] ## where the four stand by the fire
## Each one's sign hangs over their head on the title.
func _orb(i: int) -> Vector2: var x: float = Game.STANDS[game.stand] + PLACES[i]; return Vector2(x, game.world.ground(x) - 88.0) + game.stage.position + Vector2(sin(game.clock * 1.3 + i * 2) * 2, cos(game.clock * 1.6 + i * 1.7) * 4)
## They answer when touched, and two of them together do what they do in the world.
func _touch_orb(i: int) -> void:
	var e: String = orbs[i].e; var p := _orb(i) - game.stage.position; game.glow.burst(p, e, 26, 150, 10, 4, 0.7, 40); game.glow.ring(p, 34, e, 0.4); game.sfx.hit({"fire": "fire", "water": "splash", "grass": "leaf", "wind": "gust"}[e])
	for k in orbs.size():
		if k == i or game.clock - orbs[k].lit > 2.5: continue
		var r := Elements.reaction(Elements.MARK[orbs[k].e], e); if r == "": continue
		game.sfx.hit({"firestorm": "wildfire", "squall": "splash", "seedstorm": "bloom"}.get(r, r)); game.shake(6); game.glow.number(p + Vector2(0, -34), Elements.REACTION[r].title, Elements.REACTION[r].color, 16); game.glow.ring(p, 90, Elements.REACTION[r].color, 0.6); game.glow.burst(p, Elements.REACTION[r].color, 50, 240, 20, 5, 0.9, 60); orbs[k].lit = -9.0; orbs[i].lit = -9.0; return
	orbs[i].lit = game.clock

static var logo: Texture2D = load("res://assets/type/title.png")
const MENU := {"go": "fire", "new": "grass", "options": "water", "help": "wind", "resume": "fire", "tree": "grass", "map": "water", "leave": "wind", "again": "fire", "rise": "grass", "out": "fire"}
## Shade that comes in from the left and lets go before the picture does.
func shade(w: float, a: float, c := Color(0.02, 0.018, 0.04)) -> void: for i in int(w / 8): var u := 1.0 - i * 8.0 / w; draw_rect(Rect2(i * 8, 0, 8, 360), Color(c, a * u * u * (3 - 2 * u)))
## A line of a menu: the element it answers to, large plain letters, and a stripe of colour under the one you are on.
func item(id: String, p: Vector2, label: String, w := 210.0, under := "") -> void:
	var on := pick == id; var e: String = MENU.get(id, "fire"); var c := Elements.color(e, 2); var h := 30.0 if under == "" else 42.0; buttons.append({"id": id, "r": Rect2(p.x - 6, p.y, w, h)}); var k: float = lerpf(shown.get("i" + id, 0.0), 1.0 if on else 0.0, 0.22); shown["i" + id] = k
	if k > 0.02: for i in int(w * k / 6): draw_rect(Rect2(roundf(p.x) - 6 + i * 6, p.y + 1, 6, h - 2), Color(Elements.color(e, 0), 0.8 * (1 - i * 6.0 / w) * k))
	if k > 0.02: draw_rect(Rect2(p.x - 6, p.y + 1, 3, h - 2), Color(c, k)); draw_texture_rect_region(nodes, Rect2((p + Vector2(-4, h / 2 - 23 + sin(game.clock * 4) * 1.5)).round(), Vector2(46, 46)), Rect2(2 * 46, ORDER_.find(e) * 46, 46, 46), Color(1, 1, 1, k))
	text(p + Vector2(10 + 28 * k, 22), label, 20, Color("a89c94").lerp(Color("fff6e4"), k), 0, 4); if under != "": text(p + Vector2(10 + 28 * k, 36), under, 12, Color("8a8088").lerp(c, k))
## A key, as it looks on the keyboard, and what it does. Returns where the next one goes.
func keycap(p: Vector2, k: String, what: String) -> float:
	var w := Fx.small.get_string_size(k, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; draw_rect(Rect2(p.x, p.y - 12, w + 8, 16), Color("0d0912")); draw_rect(Rect2(p.x + 1, p.y - 11, w + 6, 13), Color("4a4250")); draw_rect(Rect2(p.x + 1, p.y - 11, w + 6, 11), Color("2c2634")); text(p + Vector2(5, 0), k, 12, Color("f5d27a"), 0, 0); text(p + Vector2(w + 13, 0), what, 12, Color("b8aca0")); return p.x + w + 22 + Fx.small.get_string_size(what, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x

func _title() -> void:
	var L := (game.lean * 10).round(); var t := game.clock; shade(430, 0.94); for i in 14: draw_rect(Rect2(0, 360 - 44 + i * 3.2, 640, 4), Color(0.02, 0.018, 0.04, 0.07 * i))
	for q in [[60, "grass"], [140, "fire"], [205, "water"], [262, "wind"], [330, "fire"], [390, "water"]]: draw_texture_rect(Game.haze, Rect2(Vector2(q[0] - 56, 14) - L, Vector2(112, 104)), false, Color(Elements.color(q[1], 1), 0.3 + 0.08 * sin(t * 3 + q[0])))
	draw_texture_rect_region(logo, Rect2(Vector2(18, 4) - L, Vector2(400, 116)), Rect2(0, int(t * 7) % 4 * 116, 400, 116))
	if randf() < 0.3: var x: float = [82, 100, 268, 300][randi() % 4]; game.glow.bits.append([x - game.stage.position.x, 60 - game.stage.position.y, randf_range(-8, 8), randf_range(-50, -24), 1.2, 1.2, 2.0, "fire", -10.0, 0.4]) # embers off its burning letters
	text(Vector2(40, 134) - L, "Four elements. One road. Walk it either way.", 12, Color("d8ccb4"))
	for i in orbs.size(): var p := _orb(i); var lit: bool = game.clock - orbs[i].lit < 2.5; draw_texture_rect(Game.haze, Rect2(p - Vector2(30, 30), Vector2(60, 60)), false, Color(Elements.color(orbs[i].e, 2), 0.6 if lit else 0.22)); draw_texture_rect_region(nodes, Rect2((p - Vector2(23, 23)).round(), Vector2(46, 46)), Rect2((5 if lit else 2) * 46, ORDER_.find(orbs[i].e) * 46, 46, 46), Color(1, 1, 1, 1.0 if lit else 0.85))
	var y := 150.0; var r := Save.run
	if r.hero != "": item("go", Vector2(40, y), "Continue", 260, "%s, level %d, %s" % [Kit.HEROES[r.hero].name.capitalize(), r.level, game.world.region(r.camp).name.capitalize()]); y += 45
	for b in [["new", "New game"], ["options", "Options"], ["help", "How to play"]]: item(b[0], Vector2(40, y), b[1], 260); y += 33
	if not game.touch.on: var x := keycap(Vector2(38, 348), "UP DOWN", "choose"); keycap(Vector2(x, 348), "ENTER", "begin")
	else: text(Vector2(40, 348), "Tap to choose", 12, Color("a89c8c"))
	text(Vector2(626, 348), game.world.region(Game.STANDS[game.stand]).name.capitalize(), 12, Color("a89c8c"), 2)

func _choose() -> void:
	dim(0.66); runes(Vector2(320, 34), "WHO WILL YOU BE?", "root", 1)
	for i in Kit.ORDER.size():
		var k: Dictionary = Kit.HEROES[Kit.ORDER[i]]; var r := Rect2(17 + i * 154, 46, 144, 252); var on := i == chosen; var c := Elements.color(k.elem, 2)
		for q in 18: draw_rect(Rect2(r.position + Vector2(0, q * 14), Vector2(144, 14)), Color(Elements.color(k.elem, 0), (0.74 if on else 0.24) * (0.35 + 0.65 * absf(q - 9) / 9.0)))
		draw_rect(r, c if on else Color("3a3442"), false, 2 if on else 1); if on: for g in [r.position, r.position + Vector2(144, 0), r.end, r.position + Vector2(0, 252)]: _gem(g, c)
		draw_texture_rect(Game.haze, Rect2(r.position + Vector2(12, 40), Vector2(120, 120)), false, Color(c, 0.24 if on else 0.05)); draw_rect(Rect2(r.position + Vector2(18, 151), Vector2(108, 2)), Color(c, 0.5 if on else 0.2)); buttons.append({"id": str(i), "r": r})
		runes(r.position + Vector2(72, 30), k.name, k.elem, 1, 1.0 if on else 0.45); text(r.position + Vector2(72, 46), k.say.capitalize(), 12, c if on else Color("7a7078"), 1); sign_(r.position + Vector2(6, 6), k.elem, c if on else Color("4a4250"), 1.0)
		para(r.position + Vector2(8, 170), k.line, 128, 12, Color("e4d8c4") if on else Color("7a7078"), HORIZONTAL_ALIGNMENT_CENTER)
		for q in 3: var v: float = [k.hp / 120.0, [0.35, 0.65, 1.0, 0.55][i], k.speed / 180.0][q]; text(r.position + Vector2(10, 219 + q * 13), ["Health", "Reach", "Speed"][q], 12, Color("b8aca0") if on else Color("6a6270")); bar(Rect2(r.position + Vector2(56, 212 + q * 13), Vector2(76, 5)), v, [Color("b83a34"), c, Color("d8b050")][q] if on else Color("4a4250"))
	text(Vector2(320, 315), "You walk alone. The others have to be beaten before they will follow.", 12, Color("b8aca0"), 1)
	_button("begin", Rect2(262, 322, 130, 28), "Begin", 20); _button("back", Rect2(20, 326, 80, 22), "Back", 13)

## Stopped for a moment: what you can do on the left, who you are and what you carry on the right.
func _paused() -> void:
	dim(0.5); shade(640, 0.9); var r := Save.run; var h := game.hero; var e: String = h.kit.elem; var c := Elements.color(e, 2); var lv: int = r.level
	runes(Vector2(34, 46), "PAUSED", way_(e), 0); var y := 62.0
	for b in [["resume", "Resume"], ["tree", "Skill tree"], ["map", "Map"], ["options", "Options"], ["help", "How to play"], ["leave", "Save and leave"]]: item(b[0], Vector2(34, y), b[1], 204, "%d to learn" % Trees.points(lv, r.learned[e]) if b[0] == "tree" and Trees.ready(r.learned[e], lv) else ""); y += 45 if b[0] == "tree" and Trees.ready(r.learned[e], lv) else 33
	text(Vector2(34, 348), "%s     %d foes     %d:%02d" % [game.world.region(h.position.x if game.hall == null else game.hall.back_to).name.capitalize(), r.kills, int(r.time) / 60, int(r.time) % 60], 12, Color("a89c8c"))
	var P := Rect2(252, 22, 372, 316); draw_rect(P.grow(2), Color(0.04, 0.03, 0.06, 0.9)); draw_rect(P, Color("16121e")); for q in 12: draw_rect(Rect2(P.position + Vector2(0, q * 14), Vector2(108, 14)), Color(Elements.color(e, 0), 0.7 * (1 - q / 12.0) + 0.15)); draw_rect(P, Color(c, 0.6), false, 1); for g in [P.position, P.position + Vector2(P.size.x, 0), P.end, P.position + Vector2(0, P.size.y)]: _gem(g, c)
	draw_texture_rect(Game.haze, Rect2(236, 50, 140, 140), false, Color(c, 0.2)); draw_rect(Rect2(264, 184, 84, 2), Color(c, 0.5))
	runes(Vector2(374, 52), h.kit.name, way_(e), 0); text(Vector2(374, 70), "%s, level %d" % [h.kit.say.capitalize(), lv], 12, c); bar(Rect2(374, 75, 236, 5), float(r.xp) / Trees.need(lv) if lv < Trees.TOP else 1.0, Color("b98a3c")); text(Vector2(374, 94), "%d of %d to level %d" % [r.xp, Trees.need(lv), lv + 1] if lv < Trees.TOP else "As far as anyone goes", 12, Color("8a8088"))
	for i in Kit.ORDER.size(): # who walks with you
		var id: String = Kit.ORDER[i]; var K: Dictionary = Kit.HEROES[id]; var m: Array = h.team.filter(func(q): return q.id == id); var at := Vector2(374 + i * 60, 104); var have := m.size() > 0; draw_rect(Rect2(at, Vector2(54, 38)), Color(Elements.color(K.elem, 0), 0.8) if have else Color("1e1a26")); draw_rect(Rect2(at, Vector2(54, 38)), Elements.color(K.elem, 2) if id == h.id else Color("3a3442"), false, 1)
		sign_(at + Vector2(23, 4), K.elem, Elements.color(K.elem, 2) if have else Color("3a3442"), 1.0); text(at + Vector2(27, 26), K.name.capitalize() if have else "not yet", 12, Color("f0e6d2") if have else Color("5a5260"), 1); if have: bar(Rect2(at + Vector2(5, 31), Vector2(44, 3)), m[0].hp / m[0].max, Color("b83a34"))
	text(Vector2(374, 160), "Health %d   Damage +%d%%   Crit %d%%" % [int(h.team[h.now].max), int(round((game.might() * (1 + game.mods.dmg) - 1) * 100)), int(round((Kit.CRIT.chance + game.mods.crit) * 100))], 12, Color("d8ccb4"))
	text(Vector2(264, 206), "Shrine gifts  %d of %d" % [r.boons.size(), Puzzle.HALLS.size()], 12, Color("f5d27a"))
	for i in Puzzle.HALLS.size(): var d: Dictionary = Puzzle.HALLS[i]; var got: bool = d.boon in r.boons; var mine: bool = got and d.elem == e; var at := Vector2(264 + i % 2 * 100, 222 + i / 2 * 26); sign_(at + Vector2(1, -7), d.elem, Elements.color(d.elem, 2) if got else Color("3a3442"), 1.0); text(at + Vector2(14, 3), Puzzle.BOONS[d.boon].name.capitalize() if got else "not found", 12, Color("fff0d8") if mine else Color("8a8088") if got else Color("4e4656"))
	text(Vector2(490, 206), "Trophies  %d of %d" % [r.beasts.size(), Kit.BEASTS.size()], 12, Color("f5d27a")); var i_ := 0
	for k in Kit.BEASTS:
		var got: bool = k in r.beasts; var at := Vector2(490, 222 + i_ * 27); i_ += 1; text(at, Kit.BEASTS[k].gift if got else Kit.BEASTS[k].name.capitalize() if World.LAIRS[k][1] <= lv + 2 else "?", 12, Color("f0e6d2") if got else Color("6a6270"))
		text(at + Vector2(0, 11), Kit.BEASTS[k].gives if got else game.world.region(World.LAIRS[k][0]).name.capitalize().trim_prefix("The ") if World.LAIRS[k][1] <= lv + 2 else "not yet", 12, Color("9a8e84") if got else Color("4e4656"))

## Down: who did it, how near you were, how to live through it next time, and straight back in if you like.
func _dead() -> void:
	var t := game.clock - end_at; var k := clampf((t - 0.3) * 1.4, 0, 1); var F: Dictionary = game.fall; var pulse := 0.5 + 0.5 * sin(game.clock * 2.2); dim(0.8 * k); for i in 9: draw_rect(Rect2(i * 8, i * 8, 640 - i * 16, 360 - i * 16), Color(0.5, 0.05, 0.06, (0.16 - i * 0.016) * k * (0.7 + 0.3 * pulse)), false, 8)
	if k <= 0 or F.is_empty(): return
	draw_texture_rect(Game.haze, Rect2(20, 170, 260, 150), false, Color(Elements.color(game.hero.kit.elem, 1), 0.28 * k)); draw_texture_rect(Game.haze, Rect2(60, 246, 180, 32), false, Color(0, 0, 0, 0.7 * k)); shown.erase("fell")
	var X := 300.0; runes(Vector2(X, 96), "YOU FELL", "fire", 0, k, 1.5, t - 0.3); var y := 122.0
	if F.by != "": text(Vector2(X, y), "to %s" % F.by.capitalize(), 20, Color(Elements.color(F.elem, 2), k)); y += 14
	if F.left >= 0: bar(Rect2(X, y, 220, 6), F.left * k, Elements.color(F.elem, 1)); text(Vector2(X + 228, y + 8), "%d%% left" % int(ceil(F.left * 100)), 12, Color(Color("d8ccb4"), k)); y += 22
	else: y += 8
	if F.say != "": var tip_: String = "Next time: " + F.do; var w := maxf(220, Fx.small.get_string_size(tip_, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 24); draw_rect(Rect2(X, y, w, 36), Color(0.26, 0.04, 0.05, 0.9 * k)); draw_rect(Rect2(X, y, 3, 36), Color(Tells.RED, k)); text(Vector2(X + 12, y + 14), F.say, 12, Color(Color("ff9a88"), k)); text(Vector2(X + 12, y + 29), tip_, 12, Color(Color("fff0dc"), k)); y += 46
	var lost_: Dictionary = F.get("dropped", {}); var e_: String = game.hero.kit.elem; if lost_.size() and lost_.get(e_, 0) == 0: for q in lost_: if lost_[q] > 0: e_ = q
	text(Vector2(X, y + 8), "Your %d %s lie where you fell" % [Spoils.all(lost_), Spoils.called(e_, 2)] if lost_.size() else "You were carrying nothing. Nothing is lost.", 12, Color(Elements.color(e_, 2) if lost_.size() else Color("b8aca0"), k)); y += 20
	if t < 1.0: return
	if F.again != "": item("again", Vector2(X, y), "Face it again", 230); y += 33
	item("rise", Vector2(X, y), "Rise at the fire", 230); item("leave", Vector2(X, y + 33), "Leave", 230)

func _loading() -> void:
	var t := game.load_t; draw_texture_rect_region(art[scene], Rect2(0, 0, 640, 360), Rect2((int(t * 7) % 2) * 640, (int(t * 7) / 2 % 2) * 360, 640, 360)); root_bar(clampf(t / LOADING, 0, 1)); if game.load_t < 0.5: draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.015, 0.03, 1 - game.load_t * 2))
## The loading bar: a root that grows across the dark and wakes the four signs as it reaches them.
func root_bar(k: float) -> void:
	for x in int(260 * k): var y := 334 + roundi(sin(x * 0.09) * 3 + sin(x * 0.031) * 2); draw_rect(Rect2(190 + x, y, 1, 3), Color("5e4532")); draw_rect(Rect2(190 + x, y, 1, 1), Color("a88a5e")); if x % 23 == 11: draw_rect(Rect2(190 + x, y - 4, 2, 4), Color("7f8a44"))
	for i in 4: var x = 190 + [0.16, 0.42, 0.68, 0.94][i] * 260; var on: bool = k >= [0.16, 0.42, 0.68, 0.94][i]; sign_(Vector2(roundf(x) - 7, 312), Elements.ALL[i], Elements.color(Elements.ALL[i], 2) if on else Color("2c2834"), 2.0)

func _options() -> void:
	panel(Rect2(170, 46, 300, 292)); runes(Vector2(320, 84), "OPTIONS", "root", 1); var y := 104
	for o in [["music", "Music"], ["sound", "Sounds"], ["shake", "Screen shake"]]: _button(o[0], Rect2(190, y, 260, 24), o[1], 14); bar(Rect2(320, y + 9, 120, 6), Save.options[o[0]], Color("b98a3c")); y += 28
	_button("numbers", Rect2(190, y, 260, 24), "Damage numbers: " + ("on" if Save.options.numbers else "off"), 14); _button("smooth", Rect2(190, y + 28, 260, 24), "Motion: " + ("smooth" if Save.options.smooth else "light, for slow devices"), 14); _button("lens", Rect2(190, y + 56, 260, 24), "Light and heat effects: " + ("on" if Save.options.lens else "off"), 14); _button("full", Rect2(190, y + 84, 260, 24), "Full screen", 14); _button("back", Rect2(190, y + 114, 260, 24), "Back", 14)

func _help() -> void:
	panel(Rect2(24, 20, 592, 322)); runes(Vector2(320, 54), "HOW TO PLAY", "root", 1)
	var rows := [["A D", "walk either way"], ["SPACE", "jump, hold to rise"], ["J", "attack (or click)"], ["K", "skill (or right click)"], ["S + K", "second skill (others: K in the air, K running)"], ["I", "great art"], ["U", "companion; S + U for a ward"], ["SHIFT", "dash; hold it to sprint, then jump to fly"], ["R", "let it all out, when the ring is full"], ["T  M", "skill tree, map"], ["1 2 3 4", "trade places"], ["F", "use"]] if not game.touch.on else [["LEFT THUMB", "walk"], ["HIT  SKILL", "attack"], ["DASH  JUMP", "sprint, then fly"], ["TREE  MAP", "learn, travel"], ["FORM", "let it all out"], ["CALL  ART", "companion, great art"], ["SWAP", "trade places"]]
	for i in rows.size(): var w := Fx.small.get_string_size(rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 8; keycap(Vector2(108 - w, 82 + i * 19), rows[i][0], ""); para(Vector2(118, 82 + i * 19), rows[i][1], 280, 12, Color("e4d8c4"))
	var y := 82.0; for q in [["fire", "Every hero has treasure of their own, and it comes from fighting. Carried, it makes you stronger. Rest at a fire to keep it."], ["wind", "Go without rest and you find more, but worse finds you. Fall, and you drop it."], ["grass", "Fire beats grass, grass beats water, water beats fire. Wind spreads them all."], ["water", "Red is where a boss will strike. Read the line under its name."], ["abyss", "Enter a land too early and it kills you."]]:
		sign_(Vector2(414, y - 9), q[0], Elements.color(q[0], 2), 1.0); para(Vector2(430, y), q[1], 176, 12, Color("c8bcac")); y += Fx.small.get_multiline_string_size(q[1], HORIZONTAL_ALIGNMENT_LEFT, 176, 16).y + 4
	_button("back", Rect2(270, 314, 100, 24), "Back", 14)

# ------------------------------------------------------------------ in the world
func _world_hud() -> void:
	var h := game.hero; var lore_: bool = words.size() > 0 and words.t < 3.4
	if game.touch.on: for b in Touch.BUTTONS: if game.touch.shows(b): var q: Array = Touch.BUTTONS[b]; taken.append(Rect2(q[0] - Vector2(q[1], q[1]), Vector2(q[1], q[1]) * 2))
	_party(lore_); _great_one(game.boss); if game.horde != null: _crowd(game.horde)
	if game.run_n > 2: var a := minf(1, game.run_t * 2); var pop := 1.0 - clampf((game.run_t - 2.0) * 5, 0, 1); text(Vector2(628, 98 - 3 * (1 - pop)), str(game.run_n), 28 if pop > 0.5 else 36, Color(Elements.color(h.elem, 2 if game.run_n < 20 else 3), a), 2, 5); text(Vector2(628, 116), "HITS", 12, Color(Color("d8ccb4"), a), 2)
	if game.streak > 2 and game.streak_t > 0: var a := minf(1, game.streak_t * 2); text(Vector2(628, 136), "%d kills" % game.streak, 13, Color(Color("f5d27a"), a), 2); draw_rect(Rect2(588, 141, 40, 2), Color(0.1, 0.08, 0.12, 0.8 * a)); draw_rect(Rect2(628 - 40 * game.streak_t / Horde.STREAK, 141, 40 * game.streak_t / Horde.STREAK, 2), Color(Elements.color(h.elem, 2), a))
	# one thing at a time has the middle of the screen
	if near in ["rival", "beast"] and big.get("t", 9.0) < 4.0: big.t = 9.0
	if big.has("land") and big.t < 3.5 and (game.run_n > 0 or game.boss != null): big.t = 3.5 # a fight comes first
	var low_ := 34.0 if game.boss != null or game.horde != null else 0.0; var free_ := true
	if warn.size() and game.danger > 0.06:
		var k := clampf(game.danger, 0, 1); var pulse := 0.5 + 0.5 * sin(game.clock * 6); for i in 6: draw_rect(Rect2(i * 7, i * 7, 640 - i * 14, 360 - i * 14), Color(0.62, 0.08, 0.08, (0.2 - i * 0.03) * k * (0.6 + 0.4 * pulse)), false, 7)
		runes(Vector2(320, 172), "TURN BACK", "fire", 1, k); text(Vector2(320, 190), warn.why, 13, Color(Color("f0e6d2"), k), 1); text(Vector2(320, 206), "You are level %d. Come back at level %d." % [Save.run.level, warn.lv], 12, Color(Color("d8ccb4"), k), 1); free_ = false
	if free_ and prize.size() and prize.t >= 0 and prize.t < 6.0:
		var a := minf(minf(1, prize.t * 2), 6 - prize.t); draw_texture_rect(Game.haze, Rect2(120, 36, 400, 150), false, Color(0.02, 0.02, 0.04, 0.8 * a)); runes(Vector2(320, 92), prize.b.gift, way_(prize.b.elem), 1, a, 1.0, prize.t); text(Vector2(320, 116), ("From " + prize.b.name.capitalize() + ": " if prize.b.name != "" else "") + prize.b.gives, 12, Color("f5d27a", a), 1); text(Vector2(320, 134), prize.b.get("more", "And one more thing to learn, for each of you"), 12, Color("d8ccb4", a), 1); free_ = false
	if free_ and big.size() and big.t < 4.2:
		var a := minf(minf(1, big.t * 2), (4.2 - big.t) * 2); free_ = false
		if big.has("land"): _sign_of(big.land, big.t, a); claim(Rect2(180, 8, 280, 150), big.land)
		else: runes(Vector2(320, 104 + low_), big.a, way_(big.e), 1, a, 1.0, big.t)
		text(Vector2(320, 176 if big.has("land") else 128 + low_), big.b, 12, Color("f0d8b4", a), 1)
	if free_ and near == "beast": free_ = false; runes(Vector2(320, 92), sleeper, "stone", 1, 0.9); text(Vector2(320, 112), "It sleeps", 12, Color("d8ccb4"), 1)
	if free_ and near == "rival": free_ = false; runes(Vector2(320, 84), rival.to_upper(), Kit.HEROES[rival].elem, 1); text(Vector2(320, 106), Kit.RIVALS[rival].line, 12, Color("f0e6d2"), 1); text(Vector2(320, 122), "Best met at level %d" % Kit.RIVALS[rival].lv, 12, Color("a89c8c") if Save.run.level >= Kit.RIVALS[rival].lv else Color("ff8a78"), 1)
	if free_ and asleep.size(): free_ = false; runes(Vector2(320, 92), asleep.name, "stone", 1, 0.9); text(Vector2(320, 112), "It sleeps. It would wake for someone of level %d" % asleep.lv, 12, Color("d8ccb4"), 1)
	if cry.size() and cry.t < 1.6: # what has just been let loose finds the nearest gap under all that
		var w := rune_width(cry.a.to_upper()); for y in range(80, 260, 6): if room(Rect2(320 - w / 2, y - 28, w, 30)): runes(Vector2(320, y), cry.a, way_(cry.e), 1, minf(1, (1.6 - cry.t) * 3), 1.0, cry.t); break
	if lore_:
		var a := minf(minf(1, words.t * 3), (3.4 - words.t) * 2); draw_rect(Rect2(0, 360 - 44 * a, 640, 44 * a), Color("08060c"))
		for i in 2: text(Vector2(320, 334 + i * 16), words.k.lore[i], 13, Color("f0e6d2", clampf(words.t * 2 - i * 0.9, 0, 1) * a), 1)
		taken.append(Rect2(0, 316, 640, 44))
	elif game.hall and not game.hall.puz.solved and game.hall.stage_ == "puzzle": put(Vector2(338, 352), game.hall.data.hint, 12, Color("d8ccb4"), 1, -1, 40)
	_errand()
	if said.size() and said.t < 1.5: put(Vector2(12, party_y + 14), said.s, 13, Color(Elements.color(said.e, 2), minf(1, (1.5 - said.t) * 4)), 0, 1)
	for i in notes.size(): put(Vector2(320, 336 - i * 15), notes[-1 - i].s, 12, Color("d8ccb4", minf(1, (4 - notes[-1 - i].t) * 2)), 1, -1, 90)
	# what you could do here, over your head; then what the things near you are
	var key := "F" if not game.touch.on else "USE"; var hp: Vector2 = h.position + game.stage.position + Vector2(0, -78); var do: String = ""; var dc := Color("fff0c0")
	match near:
		"hall": var d_ := game.shrine_at(h.position.x); if d_.size(): var open_: bool = d_.at in Save.run.open; do = key + ": " + ("enter the shrine" if open_ else "call up the horde"); dc = Elements.color(d_.elem, 2); if put(hp + Vector2(0, 13), "It is open" if open_ else "%s's crystal is inside" % h.kit.name.capitalize() if Puzzle.HALLS.find(d_) not in Save.run.finds[h.kin] else "For treasure. Harder each time", 12, Color("d8ccb4"), 1, 1, 30): pass
		"beast": do = key + ": wake it"
		"rival": do = key + ": challenge"
		"door": do = key + ": leave"
		"work": do = key + ": work it"
		"gate": do = key + ": ride the wind " + ("up" if h.position.x < World.X1 else "down")
		"camp": do = key + ": rest"; dc = Color("f5d27a")
		"shrine": do = key + ": take the trial" if Save.run.level >= 5 else "The stone is silent (level 5)"; dc = Color("8df0ff")
	if do != "": put(hp, do, 12, dc, 1, -1, 120)
	if h.kin in ["fire", "wind"] and (h.aloft or h.fuel < 0.99): var p: Vector2 = (h.position + game.stage.position + Vector2(-14, 8)).round(); draw_rect(Rect2(p, Vector2(28, 4)), Color("0d0912")); draw_rect(Rect2(p + Vector2(1, 1), Vector2(26 * h.fuel, 2)), Elements.color(h.elem, 2 if h.fuel > 0.25 or fmod(game.clock, 0.2) < 0.1 else 0))
	for q in game.world.altars:
		if absf(q.x - h.position.x) > 130 or game.horde != null and q.heat <= 0.5 or q.braid and not Save.run.stone and game.trial < 0: continue
		var p: Vector2 = Vector2(q.x, game.world.ground(q.x) - 150) + game.stage.position; var hot: bool = q.heat > 0.5; var w_: String = "STRIKE THE SHRINE" if hot else "it is spent" if q.spent > 0 else "it is stirring" if q.t > 2.0 else "it sleeps"
		if put(p, w_, 12, Elements.color(q.elem, 2) if hot else Color("a89c8c"), 1, -1, 30): var r: Rect2 = taken[-1]; if room(Rect2(p.x - 9, r.position.y - 18, 18, 16)): sign_(Vector2(p.x - 9, r.position.y - 18), q.elem, Elements.color(q.elem, 2 if hot else 0) if q.spent <= 0 else Color("4a4250"), 2.0)
	_over_foes()

## For testing: says so, once, when two lines have been written over each other.
var clashes := {}
func _clash() -> void:
	for q in seen: if (q[0].position.x < -1 or q[0].end.x > 641) and not clashes.has(q[1]): clashes[q[1]] = 1; print("OVERLAP off the edge ", page, " | ", q[1], " ", q[0])
	for i in seen.size(): for j in range(i + 1, seen.size()):
		var a: Rect2 = seen[i][0].grow(-1.5); var b: Rect2 = seen[j][0].grow(-1.5); if not a.intersects(b): continue
		var k := "%s | %s | %s" % [page, seen[i][1], seen[j][1]]; if not clashes.has(k): clashes[k] = 1; print("OVERLAP ", k, " ", a, " ", b)

## It grows up out of its own foot, column by column from the middle, holds, and sinks away again.
func _sign_of(name_: String, t: float, a: float) -> void:
	if not art.has(name_): art[name_] = load("res://assets/type/logo_%s.png" % name_)
	draw_texture_rect(Game.haze, Rect2(110, 0, 420, 190), false, Color(0.02, 0.02, 0.04, 0.75 * a)); var c: Color = {"gloam": Color("c8d8bc"), "hollow": Color("8df0ff"), "cinder": Color("ffb84a"), "spire": Color("f4d684"), "sky": Color("fff0c0")}[name_]
	for i in 75:
		var x := i * 4.0; var far := absf(x - 150) / 150.0; var u := clampf(t * 2.0 - far * 0.9, 0, 1); u = 1 - pow(1 - u, 3); var out := clampf((t - 3.5 + far * 0.25) * 2.2, 0, 1); u *= 1 - out * out; if u <= 0.01: continue
		var h := 150 * u; draw_texture_rect_region(art[name_], Rect2(170 + x, 8 + 150 - h, 4, h), Rect2(x, 0, 4, 150), Color(1.1, 1.1, 1.1, 1))
		if u < 0.98 and out <= 0: draw_rect(Rect2(170 + x, 8 + 150 - h, 4, 2), c)
	var s_ := t * 1.1 - 1.2; if s_ > 0 and s_ < 1: draw_texture_rect(Game.haze, Rect2(170 + s_ * 300 - 26, 60, 52, 90), false, Color(c, 0.3)) # a light goes over it once

## Marked ground: small tongues, drops or shoots along it, following every step.
func _ground(p: Dictionary, o: Vector2, c: Color) -> void:
	if p.has("deep"): _deep(p, o); return
	for i in int(p.r * 2 / 4.0):
		var x: float = p.p.x - p.r + i * 4 + (i * 7 % 3); var y: float = game.floor_at(x, p.p.y - 30); if absf(y - p.p.y) > 26: continue
		var h := 1.0 + absf(sin(i * 2.3 + game.clock * (9 if p.kind == "burning" else 2))) * (3 if p.kind != "wet" else 1); draw_rect(Rect2(x + o.x, y + o.y - h + 1, 2 if p.kind != "wet" else 3, h), Color(c, minf(0.75, p.t)))

func _deep(p: Dictionary, o: Vector2) -> void:
	var C: Array = Elements.COLORS[p.deep]; var t := game.clock; var k := minf(1, p.t)
	for i in int(p.r * 2 / 3.0):
		var x: float = roundf(p.p.x - p.r + i * 3); var y: float = game.floor_at(x, p.p.y - 30); if absf(y - p.p.y) > 30: continue
		var u: float = 1 - absf(x - p.p.x) / p.r; var X := x + o.x; var Y := y + o.y; var n := Aura.h(x * 0.37); var d := (3 + 9 * n) * minf(1, u * 2.4) * k
		match p.kind:
			"burning": # burnt black, and still glowing in the cracks
				draw_rect(Rect2(X, Y - 1, 3, d + 2), Color(0.03, 0.02, 0.05, 0.86)); if n > 0.62: draw_rect(Rect2(X, Y + 1, 2, d * 0.7), Color(C[1], (0.5 + 0.5 * sin(t * 5 + x)) * k))
				var h: float = (2 + 11 * n) * u * (0.5 + 0.5 * absf(sin(t * 9 + x * 0.7))) * k; draw_rect(Rect2(X, Y - h, 3, h), Color(C[1], 0.8)); draw_rect(Rect2(X, Y - h * 0.55, 2, h * 0.55), C[2]); if h > 7: draw_rect(Rect2(X, Y - h * 0.25, 1, h * 0.25), C[3])
			"wet": # a sheet of deep water, lit from under
				var w := sin(x * 0.16 + t * 3.2) * 1.4; var h := (5 * minf(1, u * 3) + w) * k; draw_rect(Rect2(X, Y - h, 3, h + 3), Color(C[0], 0.8)); draw_rect(Rect2(X, Y - h, 3, h * 0.6), Color(C[1], 0.8)); draw_rect(Rect2(X, Y - h, 3, 1), C[3] if n > 0.4 else C[2]); if n > 0.86: draw_rect(Rect2(X, Y - h - 4 - 14 * fmod(t * 0.7 + n * 9, 1.0), 2, 2), C[2])
			"swept": # nothing on it will lie still
				var q := fmod(t * 1.3 + n * 7, 1.0); var a := t * 7 + x * 0.21; draw_rect(Rect2(X, Y - 1, 3, 2), Color(C[1], 0.7)); draw_rect(Rect2(X + cos(a) * 5, Y - 2 - q * 24 * u * k, 4, 1), Color(C[3 if i % 3 else 2], (1 - q) * k)); if n > 0.8: draw_rect(Rect2(X + cos(a) * 9, Y - 6 - 6 * sin(a), 5, 2), C[2])
			_: # grass to the knee, and flowers in it
				var h := (3 + 8 * n) * minf(1, u * 2.4) * k; var b := roundf(sin(t * 1.6 + x * 0.12) * 1.6); draw_rect(Rect2(X, Y - h, 2, h + 1), Color("4c5a30") if i % 2 else Color("76803a")); draw_rect(Rect2(X + b, Y - h - 1, 2, 3), Color("a4a452")); if n > 0.72: draw_rect(Rect2(X + b - 2, Y - h - 3, 6, 3), Color("f4b4c4")); draw_rect(Rect2(X + b - 1, Y - h - 4, 4, 5), Color("ffe4e8")); draw_rect(Rect2(X + b, Y - h - 2, 2, 1), Color("ffd86a"))

func _over_foes() -> void:
	var o := game.stage.position
	for w in game.warns:
		var k: float = 1 - w.t / w.len; var x: float = w.x + o.x; var y := game.world.ground(w.x) + o.y - 1; var c := Tells.RED; var up: float = 34.0 + 10.0 * k
		for q in 6: draw_rect(Rect2(x - w.r, y - up * (q + 1) / 6.0, w.r * 2, up / 6.0), Color(c, (0.1 + 0.24 * k) * (1 - q / 6.0)))
		draw_rect(Rect2(x - w.r - 1, y - 1, w.r * 2 + 2, 6), Color(0.05, 0.02, 0.04, 0.9)); draw_rect(Rect2(x - w.r, y, w.r * 2, 4), Color(c, 0.45)); draw_rect(Rect2(x - w.r * k, y, w.r * 2 * k, 4), c.lerp(Color("fff0d0"), k * k))
	for p in game.patches + game.world.wild: if p.t > 0 and absf(p.p.x + o.x - 320) < 360: _ground(p, o, Elements.color({"burning": "fire", "wet": "water", "rooted": "grass", "swept": "wind"}[p.kind], 2))
	if game.world.SHRINE + o.x > -60 and game.world.SHRINE + o.x < 700 and not Save.run.stone: var p := Vector2(World.SHRINE, game.world.ground(World.SHRINE) - 56 + 2 * sin(game.clock * 2)) + o; _stone(p, 1.0)
	for f in game.foes:
		if f.nap or f.state == "dead" or f.cfg.has("boss"): continue
		var p: Vector2 = (f.position + o + Vector2(0, -f.cfg.h - 12)).round(); var much: bool = f.level > Save.run.level + 2
		if f.bar > 0 or much: bar(Rect2(p.x - 14, p.y, 28, 3), f.hp / f.top, Elements.color(f.elem, 2), f); var lr := box(p + Vector2(18, 5), str(f.level), 12); if not f.mob and room(lr): text(p + Vector2(18, 5), str(f.level), 12, Color("ff8a78") if much else Color("a89c8c"))
		if f.mark != "": var e: String = {"burning": "fire", "wet": "water", "rooted": "grass", "swept": "wind"}[f.mark]; draw_rect(Rect2(p.x - 5, p.y - 13, 11, 11), Color(0.05, 0.03, 0.08, 0.8)); sign_(p + Vector2(-3, -11), e, Elements.color(e, 2))
	for f in game.foes: if not f.nap and f.state != "dead" and not f.cfg.has("boss") and (f.bar > 0 or f.mark != ""): taken.append(Rect2(f.position.x + o.x - 15, f.position.y + o.y - f.cfg.h - (26 if f.mark != "" else 13), 30, 17 if f.mark != "" else 4)) # no figure lands on these
	for s in game.shots:
		if s.has("disc"): # the ring itself, turning
			var dp: Vector2 = (s.p + o).round(); var sq := 0.35 + 0.65 * absf(cos(s.age * 17)); for q in [[10.0, Color("0d0912"), 5.0], [10.0, Color("d0b870"), 3.0], [11.0, Color("fff6d0"), 1.0]]: draw_set_transform(dp, 0.3, Vector2(1, sq)); draw_arc(Vector2.ZERO, q[0], 0, TAU, 20, q[1], q[2])
			draw_set_transform(Vector2.ZERO); continue
		var p: Vector2 = (s.p + o).round()
		if s.has("pod"): # a heavy seed in its husk
			for q in [[6, Color("3e2c24")], [5, Color("8a6a4e")], [3, Color("d8c090")]]: draw_circle(p - Vector2(6 - q[0], 6 - q[0]) * 0.5, q[0], q[1])
			draw_rect(Rect2(p + Vector2(-1, -10), Vector2(2, 5)), Color("76803a")); draw_rect(Rect2(p + Vector2(1, -11), Vector2(5, 3)), Color("a4a452"))
		else: # a thing says what it is made of before it lands, and a ring says that it is coming for you
			if not s.mine: for q in 12: var a := TAU * q / 12 + game.clock * 5; draw_rect(Rect2((p + Vector2(cos(a), sin(a)) * (s.get("r", 7) + 4)).round() - Vector2(1, 1), Vector2(3, 3)), Tells.RED if q % 2 else Color(0.05, 0.02, 0.04, 0.9))
			if s.mine and s.elem in ["wind", "gale"]: draw_set_transform(p, s.v.angle(), Vector2(0.42, 0.42)); draw_texture_rect_region(Fx.sheet("strokes_" + s.elem), Rect2(-96, -73, 116, 146), Rect2((1 + int(game.clock * 15) % 2) * 240 + 92, 14, 116, 146)); draw_set_transform(Vector2.ZERO); continue # a crescent of air
			if s.mine and not s.get("ghost", false): draw_set_transform(p, s.v.angle(), Vector2(0.44, 0.5)); draw_texture_rect_region(Fx.sheet("strokes_" + s.elem), Rect2(-104, -20, 148, 46), Rect2((1 + int(game.clock * 14 + s.life * 7) % 2) * 240 + 84, 2 * 176 + 84, 148, 46)); draw_set_transform(Vector2.ZERO); continue # yours is a dart of the thing itself; theirs keep their dark line
			var big_ := 1.0 if s.mine else 0.86; draw_set_transform(p, s.v.angle(), Vector2(big_, big_)); draw_texture_rect_region(Fx.sheet("shots"), Rect2(-32, -14, 48, 28), Rect2(int(game.clock * 15 + s.life * 7) % 4 * 48, maxi(0, SHOTS.find(s.elem)) * 28, 48, 28)); draw_set_transform(Vector2.ZERO)
	if game.gap.size(): var gx: float = game.gap[0] + o.x; var gy: float = game.world.ground(game.gap[0]) + o.y; var gk: float = 0.5 + 0.5 * sin(game.clock * 16); draw_texture_rect(Game.haze, Rect2(gx - 50, gy - 60, 100, 74), false, Color(1, 0.96, 0.75, 0.4 + 0.2 * gk)); for q in 3: draw_primitive(PackedVector2Array([Vector2(gx - 6, gy - 44 + q * 9 + gk * 4), Vector2(gx + 6, gy - 44 + q * 9 + gk * 4), Vector2(gx, gy - 37 + q * 9 + gk * 4)]), PackedColorArray([Color("fff6dc"), Color("fff6dc"), Color("ffe08a")]), PackedVector2Array())

## A great one: its name, how much is left of it, its balance, and what it is about to do.
func _great_one(f: Foe) -> void:
	if f == null or f.state == "dead": return
	var nm: String = f.cfg.get("name", "THE WARDEN"); var R := Rect2(180, 22, 280, 9); var c := Elements.color(f.elem, 1); var o := game.stage.position
	draw_texture_rect(Game.haze, Rect2(100, -40, 440, 116), false, Color(0.02, 0.02, 0.04, 0.85)); text(Vector2(320, 16), nm, 13, Color("f0e6d2"), 1); sign_(Vector2(332 + Fx.small.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x * 0.5, 5), f.elem, Elements.color(f.elem, 2))
	bar(R, f.hp / f.top, c.lightened(0.12), f); draw_rect(Rect2(R.position + Vector2(0, R.size.y - 2), Vector2(R.size.x * clampf(f.hp / f.top, 0, 1), 2)), c.darkened(0.3))
	for k in [0.34, 0.68] if f.kind == "warden" else [0.25, 0.5] if f is Beast else [0.5]: draw_rect(Rect2(R.position.x + R.size.x * k - 1, R.position.y - 2, 2, R.size.y + 4), Color("0d0912")); draw_rect(Rect2(R.position.x + R.size.x * k, R.position.y - 2, 1, 2), Color("f5d27a"))
	var b: float = clampf(f.poise / (15.0 + 4.0 * f.phase), 0, 1) if not f.broken else f.held / Foe.HOLD; draw_rect(Rect2(R.position.x, 34, R.size.x, 5), Color("0d0912")); draw_rect(Rect2(R.position.x + 1, 35, (R.size.x - 2) * b, 3), Color("e8a43a") if not f.broken else Color("fff6dc") if fmod(game.clock, 0.2) < 0.1 else Color("ffe08a"))
	if f.broken: text(Vector2(320, 54), "STAGGERED: hit it now", 13, Color("ffe08a"), 1)
	elif f.tell.size() and f.told < 1.7 and f.state == "strike": var a := minf(1, (1.7 - f.told) * 4); var w := Fx.small.get_string_size(f.tell.say + ": " + f.tell.do, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; draw_rect(Rect2(312 - w / 2, 42, w + 16, 17), Color(0.3, 0.03, 0.04, 0.85 * a)); text(Vector2(320 - w / 2, 55), f.tell.say + ":", 13, Color("ff8a78", a)); text(Vector2(320 + w / 2, 55), f.tell.do, 13, Color("fff0dc", a), 2)
	var h := game.hero; if h.state != "down" and h.form <= 0:
		var p := (h.position + o + Vector2(0, -h.kit.tall - 16 + 2 * sin(game.clock * 5))).round(); var ec := Elements.color(h.elem, 3); for q in 6: draw_rect(Rect2(p.x - 6 + q, p.y + q - 1, 13 - q * 2, 2), Color("0d0912")); # and where you are
		for q in 5: draw_rect(Rect2(p.x - 4 + q, p.y + q, 9 - q * 2, 1), ec)

## How many are left of this wave, and how many waves.
func _crowd(o: Horde) -> void:
	var c := Elements.color(o.elem, 2); if o.done: return
	var n: int = o.waves[o.wave].n; var k := float(o.left_()) / n; draw_texture_rect(Game.haze, Rect2(140, -40, 360, 100), false, Color(0.02, 0.02, 0.04, 0.8)); text(Vector2(320, 16), "Wave %d of %d" % [o.wave + 1, o.waves.size()], 13, c, 1); bar(Rect2(220, 21, 200, 7), k, Elements.color(o.elem, 1).lightened(0.12), o); text(Vector2(320, 42), "%d left" % o.left_() if o.gap <= 0 else "Get ready", 12, Color("f0e6d2"), 1)
func _stone(p: Vector2, z: float) -> void: # three strands wound into one
	for i in 3: var c := Elements.color(Elements.BASE[i], 2); for k in 26: var a := k * 0.24 + i * TAU / 3; draw_rect(Rect2((p + Vector2(sin(a) * 9 * sin(k * 0.12), k * 0.9 - 12) * z).round(), Vector2(3, 3) * z), c if k % 5 else Elements.color(Elements.BASE[i], 3))

func _party(quiet := false) -> void:
	var h := game.hero; var y := 10
	for i in h.team.size():
		var m: Dictionary = h.team[i]; var k: Dictionary = Kit.HEROES[m.id]; var on := i == h.now; var e: String = k.elem; var x := 10; var c := Elements.color(e, 2) if not m.down else Color("5a5560"); var z := 22 if on else 18
		draw_rect(Rect2(x, y, z, z), Color("0d0912")); draw_rect(Rect2(x + 1, y + 1, z - 2, z - 2), Elements.color(e, 0) if not m.down else Color("221e28")); sign_(Vector2(x + (4 if on else 5), y + (4 if on else 5)), e, c, 2.0 if on else 1.0)
		if on: draw_rect(Rect2(x, y, 22, 22), c, false, 1); bar(Rect2(x + 27, y + 2, 126, 8), m.hp / m.max, Color("b83a34"), m.id); text(Vector2(x + 27, y + 24), k.name, 12); var nw := Fx.small.get_string_size(k.name, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 6; bar(Rect2(x + 27 + nw, y + 16, 126 - nw, 3), 1 - m.cd / ((Kit.FORM[m.id].skill if h.form > 0 else k.skill).cd), Elements.color(e, 1)); _arts(m, Vector2(x + 27, y + 30), h.elem); y += 31 + (15 if game.mods.low + game.mods.high + game.mods.ally + game.mods.rush + game.mods.ward > 0 else 0)
		else: bar(Rect2(x + 23, y + 6, 60, 4), m.hp / m.max, Color("8a3432") if not m.down else Color("3a3440"), m.id); text(Vector2(x + 87, y + 12), str(i + 1), 12, Color("a89c8c")); y += 23
	if game.hall == null: y = _purse(y)
	party_y = y
	var lv: int = Save.run.level; text(Vector2(630, 24), "LEVEL %d" % lv, 14, Color("f0e6d2"), 2); bar(Rect2(538, 30, 92, 4), float(Save.run.xp) / Trees.need(lv) if lv < Trees.TOP else 1.0, Color("b98a3c"))
	var pts := Trees.points(lv, Save.run.learned[h.kit.elem]); if Trees.ready(Save.run.learned[h.kit.elem], lv): text(Vector2(630, 50), ("T: " if not game.touch.on else "") + "%d to learn" % pts, 12, Color("f5d27a") if fmod(game.clock, 1.0) < 0.6 or point <= 0 else Color.WHITE, 2)
	if game.mods.can_form <= 0: return
	var full := h.surge >= 100; var e2: String = Elements.EVOLVED[h.kit.elem]; var P := Vector2(34, 334); var v: float = h.form / (Kit.FORM_TIME + game.mods.form) if h.form > 0 else h.surge / 100.0
	for i in 40: var a := -PI / 2 + TAU * i / 40.0; var lit_: bool = i / 40.0 < v; draw_rect(Rect2((P + Vector2(cos(a), sin(a)) * 17).round() - Vector2(1, 1), Vector2(3, 3)), (Elements.color(e2, 2 if not full or fmod(game.clock, 0.3) < 0.15 else 3)) if lit_ else Color("2a2230"))
	sign_(P - Vector2(7, 7), e2, Elements.color(e2, 3 if full or h.form > 0 else 1) if v > 0.02 else Color("4a4250"), 2.0)
	if full and not quiet: text(P + Vector2(24, 4), ("R: " if not game.touch.on else "FORM: ") + h.kit.form, 12, Elements.color(e2, 2 if fmod(game.clock, 0.6) < 0.4 else 3))

## What you are carrying, what it is doing for you, and how far you have pushed your luck. Then what you are out for.
func _purse(y: float) -> float:
	var h := game.hero; var e: String = h.kit.elem; var n: int = Save.run.carry[e]; var c := Elements.color(e, 2); var heat: float = Save.run.heat; gained = maxf(0, gained - get_process_delta_time() * 3)
	draw_texture_rect_region(Spoils.pics, Rect2(Vector2(0, y - 11 - 3 * gained).round(), Vector2(40, 40)), Rect2(240, (3 if e == "wind" else Elements.BASE.find(e)) * 40, 40, 40))
	text(Vector2(33, y + 14), str(n), 12, Color("fff6e4").lerp(c, gained)); var x := 39 + Fx.small.get_string_size(str(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	if n > 0: var b := "+%d%%" % int(round(Spoils.boost(n) * 100)); text(Vector2(x, y + 14), b, 12, c); x += Fx.small.get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 6
	if heat > 0.05: text(Vector2(x, y + 14), "x%.1f" % Spoils.times(heat), 12, Color("f5d27a") if heat < Spoils.BOLD or fmod(game.clock, 0.8) < 0.5 else Color("ff8a5a"))
	return y + 19
## With nothing chosen: the nearest shrine that still has a crystal for whoever you are, and that will not kill you to reach.
func _nearest() -> Dictionary:
	var best := {}; var d0 := 1e9; var x := game.hero.position.x
	for i in Puzzle.HALLS.size():
		var q: Dictionary = Puzzle.HALLS[i]; var d := absf(q.at - x); if i in Save.run.finds[game.hero.kit.elem] or d >= d0 or (q.at > World.X1) != (x > World.X1) or game.world.region(q.at).lv > Save.run.level: continue
		d0 = d; best = {"kind": "shrine", "at": float(q.at), "task": "Enter the shrine" if q.at in Save.run.open else "Beat the horde at the shrine", "where": q.name, "n": 1, "have": 0}
	return best
## What you went out for, if there is room to say so.
func _errand() -> void:
	var H: Dictionary = Save.run.hunt if Save.run.hunt.size() else _nearest(); var h := game.hero; if H.is_empty() or game.horde != null or game.boss != null or game.hall != null or h.state == "change": return
	var y := party_y; var t: String = H.task + ("  %d/%d" % [H.have, H.n] if H.n > 1 else ""); var p := Vector2(12, y + 12); if not room(box(p, t, 12)): return
	text(p, t, 12, Color("d8ccb4")); party_y += 14; if H.kind == "seek": return
	var d: float = H.at - h.position.x; var c := Elements.color(h.kit.elem, 2); var q := Vector2(26, y + 26); if absf(d) < 200 or not room(box(q, H.where, 12)): return
	var f := signf(d); draw_primitive(PackedVector2Array([Vector2(16 + f * 5, y + 22), Vector2(16 - f * 3, y + 17), Vector2(16 - f * 3, y + 27)]), PackedColorArray([c, c, c]), PackedVector2Array()); text(q, H.where.capitalize(), 12, Color("a89c8c")); party_y += 14

func _hunts() -> Array: return Spoils.hunts(game.world, Save.run.seen, Save.run.level, game.hero.kit.elem, Save.run.turn)
## By the fire: what you brought back, what to go out for next, and what to spend it on.
func _fire() -> void:
	var r := Save.run; var h := game.hero; var e: String = h.kit.elem; var c := Elements.color(e, 2); var row := 3 if e == "wind" else Elements.BASE.find(e); dim(0.55); shade(640, 0.94)
	runes(Vector2(30, 44), "THE FIRE", way_(e), 0); text(Vector2(32, 62), "%d brought back safe" % rested if rested > 0 else "Everyone is rested", 12, Color("d8ccb4"))
	draw_texture_rect(Game.haze, Rect2(8, 62, 76, 70), false, Color(c, 0.35)); draw_texture_rect_region(Spoils.pics, Rect2(26, 76, 40, 40), Rect2(int(game.clock * 7) % 6 * 40, row * 40, 40, 40)); text(Vector2(72, 98), str(r.bank[e]), 20, Color("fff6e4")); text(Vector2(72, 112), Spoils.called(e, r.bank[e]), 12, c)
	var y := 118.0; for b in [["out", "Set out"], ["arms", "Weapons"], ["tree", "Skill tree"], ["map", "Map"]]: item(b[0], Vector2(34, y), b[1], 190); y += 31
	var mine := Spoils.owned(e, r.tempers); text(Vector2(32, 256), "%s's tempers  %d of 5" % [h.kit.name.capitalize(), mine.size()], 12, Color("f5d27a")); for i in mine.size(): text(Vector2(32, 270 + i * 12), Spoils.TEMPERS[mine[i]].name, 12, Color("b8aca0"))
	text(Vector2(32, 336), "%s  %d of %d" % [Spoils.GREAT[e], r.finds[e].size(), Spoils.HEARTS], 12, c); for i in Spoils.HEARTS: draw_rect(Rect2(33 + i * 13, 342, 9, 7), Color("0d0912")); draw_rect(Rect2(34 + i * 13, 343, 7, 5), c if i < r.finds[e].size() else Color("2a2230"))
	text(Vector2(240, 24), "Go out for one of these", 12, Color("f5d27a")); var L := _hunts()
	for i in L.size():
		var H: Dictionary = L[i]; var R := Rect2(240 + i * 130, 32, 122, 132); var on: bool = r.hunt.get("at", -1.0) == H.at and r.hunt.get("kind", "") == H.kind; _card(R, "hunt%d" % i, c, on)
		text(R.position + Vector2(61, 18), {"marked": "A name", "nest": "A nest", "seek": "A search"}[H.kind], 12, c if on or pick == "hunt%d" % i else Color("a89c8c"), 1); para(R.position + Vector2(6, 38), H.task, 110, 12, Color("fff0d8"), HORIZONTAL_ALIGNMENT_CENTER); para(R.position + Vector2(6, 78), "Anywhere" if H.kind == "seek" else H.where.capitalize(), 110, 12, Color("a89c8c"), HORIZONTAL_ALIGNMENT_CENTER)
		if on: text(R.position + Vector2(61, 122), "Chosen", 12, Color("f5d27a"), 1)
		else: draw_texture_rect_region(Spoils.pics, Rect2(R.position + Vector2(24, 96), Vector2(40, 40)), Rect2(240, row * 40, 40, 40)); text(R.position + Vector2(58, 122), "%d" % H.pay, 12, Color("fff6e4"))
	var T := Spoils.offers(e, r.tempers, r.turn); var cost := Spoils.price(e, r.tempers); var can: bool = r.bank[e] >= cost
	text(Vector2(240, 188), "Temper a move for %d %s" % [cost, Spoils.called(e, cost)] if T.size() else "There is nothing left to temper", 12, Color("f5d27a"))
	for i in T.size():
		var q: Dictionary = Spoils.TEMPERS[T[i]]; var R := Rect2(240 + i * 130, 196, 122, 116); _card(R, "temper%d" % i, c, false); para(R.position + Vector2(6, 18), q.name, 110, 12, c if can else Color("8a8088"), HORIZONTAL_ALIGNMENT_CENTER); para(R.position + Vector2(6, 44), q.gives, 110, 12, Color("e4d8c4") if can else Color("7a7078"), HORIZONTAL_ALIGNMENT_CENTER)
		if not can: text(R.position + Vector2(61, 106), "%d more" % (cost - r.bank[e]), 12, Color("a87a6a"), 1)
	text(Vector2(240, 334), "%s come from fighting. While you" % Spoils.KINDS[e].many, 12, Color("8a8088")); text(Vector2(240, 349), "carry them you are stronger. Rest to keep them.", 12, Color("8a8088"))
var racks := {}          ## the sheets on show there: kept, because a drawing does not hold on to its picture
func _sheet(n: String) -> Texture2D:
	if not racks.has(n): racks[n] = load("res://assets/sprites/%s.png" % n)
	return racks[n]
## What hangs by the fire: three to each hero, and what it takes to be given the other two.
func _arms_() -> void:
	var h := game.hero; var e: String = h.kit.elem; var c := Elements.color(e, 2); var have: int = Save.run.finds[e].size(); dim(0.6); shade(640, 0.94); runes(Vector2(320, 40), "WEAPONS", way_(e), 1); text(Vector2(320, 60), "%s has %d %s" % [h.kit.name.capitalize(), have, "crystal" if have == 1 else "crystals"], 12, Color("d8ccb4"), 1)
	for i in 3:
		var A: Dictionary = Arms.ALL[h.id][i]; var R := Rect2(24 + i * 202, 74, 188, 236); var can := Arms.can(i, have); var on := h.arm == i; _card(R, "arm%d" % i, c, on); draw_texture_rect(Game.haze, Rect2(R.position + Vector2(24, 24), Vector2(140, 140)), false, Color(c, 0.3 if can else 0.06))
		var I: Dictionary = PixelSprite.INFO[Arms.sheet(h.id, i)]; var move_: String = Arms.string(h.id, i)[0].move if pick == "arm%d" % i and can else "idle"; var m: Array = I.moves[move_]; var fr := int(m[0]) + (int(game.clock * (11 if move_ == "idle" else 20)) % int(m[1])); var foot := R.position + Vector2(86, 146)
		for q in [[_sheet(Arms.sheet(h.id, i)), I.lit[fr]], [_sheet(Arms.sheet(h.id, i) + "_glow"), I.shine[fr]]]: draw_texture_rect_region(q[0], Rect2(foot + Vector2(q[1][4], q[1][5]) * 1.0, Vector2(q[1][2], q[1][3])), Rect2(q[1][0], q[1][1], q[1][2], q[1][3]), Color.WHITE if can else Color(0.34, 0.3, 0.4))
		text(R.position + Vector2(94, 172), A.name, 13, c if can else Color("8a8088"), 1); para(R.position + Vector2(10, 190), A.say if can else "%d more %s, from the shrines" % [Arms.NEEDS[i] - have, "crystal" if Arms.NEEDS[i] - have == 1 else "crystals"], 168, 12, Color("e4d8c4") if can else Color("7a7078"), HORIZONTAL_ALIGNMENT_CENTER)
		if on: text(R.position + Vector2(94, 228), "In hand", 12, Color("f5d27a"), 1)
	_button("back", Rect2(280, 324, 80, 24), "Back", 14)
func _card(R: Rect2, id: String, c: Color, on: bool) -> void:
	buttons.append({"id": id, "r": R}); var at := pick == id; for q in 8: draw_rect(Rect2(R.position + Vector2(0, q * R.size.y / 8), Vector2(R.size.x, R.size.y / 8)), Color(c.darkened(0.72), 0.95 - q * 0.05) if at or on else Color(0.09, 0.075, 0.12, 0.95))
	draw_rect(R, c if at or on else Color("3a3442"), false, 2 if at else 1); if at or on: for g in [R.position, R.position + Vector2(R.size.x, 0), R.end, R.position + Vector2(0, R.size.y)]: _gem(g, c)

## The arts you have learned, each with how soon it is ready.
const ICONS := ["root", "hit1", "hit2", "hit3", "art1", "art2", "art3", "call", "form", "long", "deep", "high", "rush", "ward", "edge", "str4", "str5", "str6", "leap", "dive", "soar", "ally", "great"]
static var icons: Texture2D = load("res://assets/type/icons.png")
func icon(p: Vector2, id: String, c: Color, z := 1.0) -> void: draw_texture_rect_region(icons, Rect2((p - Vector2(5.5, 5.5) * z).round(), Vector2(11, 11) * z), Rect2(ICONS.find(id) * 11, 0, 11, 11), c)
func _arts(m: Dictionary, p: Vector2, e: String) -> void:
	for q in [["great", "great"], ["low", "deep"], ["high", "high"], ["rush", "rush"], ["ally", "ally"], ["ward", "ward"]]:
		if game.mods[q[0]] <= 0: continue
		var k: float = 1 - m.arts[q[0]] / Kit.ARTS[m.id][q[0]].cd; var r := Rect2(p, Vector2(15, 13)); draw_rect(r, Color("0d0912")); draw_rect(Rect2(p + Vector2(1, 1), Vector2(13, 11)), Color("241e2c")); draw_rect(Rect2(p + Vector2(1, 1 + 11 * (1 - k)), Vector2(13, 11 * k)), Elements.color(e, 0 if k < 1 else 1)); icon(p + Vector2(7.5, 6.5), q[1], Color.WHITE if k >= 1 else Color("8a8088")); p.x += 18


# ------------------------------------------------------------------ the map
static var sheet_: Texture2D = load("res://assets/type/map.png")
const MAP := Vector2(20, 26)
## Where a place in the world is on the sheet (the same sums as tools/build_map.py).
static func on_map(x: float, h: float) -> Vector2: return Vector2(34 + (x - World.X0) / float(World.X1 - World.X0) * 532, 214 + (h - 300) * 0.22) if x < World.X1 else Vector2(236 + (x - 7340) / 2940.0 * 210, 96 + (h - 300) * 0.16)
const FOG := {"hollow": [Rect2(20, 140, 200, 120)], "gloam": [Rect2(180, 146, 190, 112)], "cinder": [Rect2(338, 128, 164, 130)], "spire": [Rect2(470, 118, 116, 140)], "sky": [Rect2(206, 38, 280, 96)]}
func _map() -> void:
	dim(0.8); draw_texture(sheet_, MAP); var t := game.clock; var W_: World = game.world; var ink := Color("3a281e"); var P := func(x: float) -> Vector2: return MAP + on_map(x, W_.ground(x))
	for l in World.LANDS: # what you have not seen is only paper, with a cloud on it
		if l in Save.run.seen: continue
		for r in FOG[l]: for i in 26: var q: Vector2 = r.position + Vector2(fmod(i * 61.8, 1.0 * r.size.x), fmod(i * 37.7, r.size.y)); var z := 46.0 + 14 * sin(i * 2.0); draw_texture_rect(Game.haze, Rect2(MAP + q - Vector2(z, z * 0.8) + Vector2(3 * sin(t * 0.4 + i), 0), Vector2(z, z * 0.8) * 2), false, Color("cdb07c"))
		var m: Vector2 = MAP + FOG[l][0].get_center(); text(m + Vector2(0, 6), "?", 24, ink, 1, 0)
	for g in World.REGIONS: if g.land in Save.run.seen: var at = MAP + {"hollow": Vector2(116, 262), "gloam": Vector2(262, 262), "cinder": Vector2(396, 262), "spire": Vector2(526, 262), "sky": Vector2(341, 150)}[g.land]; text(at, g.name.capitalize(), 12, ink, 1, 0); text(at + Vector2(0, 13), "Level %d" % g.lv, 12, Color("7c5236"), 1, 0)
	var seen := func(x: float) -> bool: return W_.region(x).land in Save.run.seen
	for a in W_.altars: if not a.braid and seen.call(a.x): sign_(P.call(a.x) + Vector2(-4, -13), a.elem, Elements.color(a.elem, 2), 1.0); if Puzzle.HALLS.any(func(q): return q.at == int(a.x) and q.boon in Save.run.boons): draw_rect(Rect2(P.call(a.x) + Vector2(-3, -20), Vector2(5, 5)), ink); draw_rect(Rect2(P.call(a.x) + Vector2(-2, -19), Vector2(3, 3)), Color("ffd84a"))
	if seen.call(World.SHRINE): icon(P.call(World.SHRINE) + Vector2(0, -14), "art3", Color("2c6484") if not Save.run.stone else Color("7c5236"))
	for k in World.LAIRS:
		if not seen.call(World.LAIRS[k][0]): continue
		var p: Vector2 = P.call(World.LAIRS[k][0]) + Vector2(0, -20); var won: bool = k in Save.run.beasts; draw_circle(p, 9, ink); draw_circle(p, 8, Color("a83a2c") if not won else Color("7c8a4a")); icon(p, "hit3" if not won else "form", Color("fff0d8"))
	if Save.run.hunt.size() and Save.run.hunt.kind != "seek" and seen.call(Save.run.hunt.at): var p: Vector2 = P.call(Save.run.hunt.at) + Vector2(0, -24 + sin(game.clock * 3) * 2); draw_circle(p, 9, ink); draw_circle(p, 8, Color("c8902c")); icon(p, "hit2", Color("fff6dc"))
	if Save.run.lost.size() and seen.call(float(Save.run.lost.x)): var p: Vector2 = P.call(float(Save.run.lost.x)) + Vector2(0, -8); draw_texture_rect_region(Spoils.pics, Rect2(p - Vector2(20, 22), Vector2(40, 40)), Rect2(240, 0, 40, 40))
	for who in Kit.RIVALS: # whoever has yet to be won over
		if who == Save.run.hero or who in Save.run.allies or not seen.call(Kit.RIVALS[who].at): continue
		var p: Vector2 = P.call(Kit.RIVALS[who].at) + Vector2(0, -26 + sin(game.clock * 3) * 2); var we: String = Kit.HEROES[who].elem; draw_circle(p, 8, ink); draw_circle(p, 7, Elements.color(we, 1)); sign_(p - Vector2(4, 4), we, Elements.color(we, 3), 1.0)
	if seen.call(World.THRONE): var p: Vector2 = P.call(World.THRONE) + Vector2(0, -78); draw_circle(p, 10, ink); draw_circle(p, 9, Color("6a3058") if not Save.run.won else Color("7c8a4a")); icon(p, "hit3" if not Save.run.won else "form", Color("fff0d8"))
	for c in World.CAMPS:
		if not seen.call(float(c)): continue
		var p: Vector2 = P.call(float(c)) + Vector2(0, -7); var lit: bool = c in Save.run.fires
		if lit: buttons.append({"id": "fire%d" % c, "r": Rect2(p - Vector2(12, 16), Vector2(24, 24))}); draw_texture_rect(Game.haze, Rect2(p - Vector2(17, 17), Vector2(34, 34)), false, Color(1, 0.6, 0.2, 0.7)); sign_(p + Vector2(-7, -10), "fire", Color("ffd88a"), 2.0)
		else: draw_circle(p, 3, ink); draw_circle(p, 2, Color("8a6c4a"))
		if lit and c == mark_: for q in 4: var d: Vector2 = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)][q] * (13 + sin(t * 5)); draw_rect(Rect2((p + d - Vector2(4 if d.x > 0 else 0, 1)).round(), Vector2(5, 2)), Color("a83a2c")); draw_rect(Rect2((p + d - Vector2(1, 4 if d.y > 0 else 0)).round(), Vector2(2, 5)), Color("a83a2c"))
	var me: Vector2 = P.call(game.hero.position.x if game.hall == null else game.hall.back_to) + Vector2(0, -30 + 2 * sin(t * 4)); draw_circle(me, 10, ink); draw_circle(me, 9, Elements.color(game.hero.kin, 0)); sign_(me - Vector2(7, 7), game.hero.kin, Elements.color(game.hero.kin, 2), 2.0); draw_primitive(PackedVector2Array([me + Vector2(-4, 9), me + Vector2(4, 9), me + Vector2(0, 16)]), PackedColorArray([ink, ink, ink]), PackedVector2Array())
	runes(Vector2(320, 30), "THE MAP", "root", 1); text(Vector2(320, 344), ("Pick a fire and travel to it" if near == "camp" else "Sit by a fire, and you can travel to any other you have lit") if notes.is_empty() else notes[-1].s, 12, Color("f0e6d2"), 1); _button("back", Rect2(556, 326, 76, 24), "Back", 14)

# ------------------------------------------------------------------ the skill tree
static var nodes: Texture2D = load("res://assets/type/nodes.png")
func _node(id: String) -> Vector2: var a: Vector2 = Trees.SHAPE[id].at; return Vector2(52 + a.x * 57, 78 + a.y * 59)
func _tree() -> void:
	dim(0.86); var e := tree_elem; var c := Elements.color(e, 2); var L: Array = Save.run.learned[e]; var lv: int = Save.run.level; var pts := Trees.points(lv, L); var mine := Elements.ALL.filter(func(b): return game.hero.team.any(func(m): return Kit.HEROES[m.id].elem == b))
	for i in 4: var b: String = Elements.ALL[i]; var r := Rect2(24 + i * 98, 14, 94, 26); var have := b in mine; draw_rect(r, Color(Elements.color(b, 0), 0.75 if b == e else 0.3)); draw_rect(r, Elements.color(b, 2) if b == e else Color("4a4250"), false, 1); sign_(r.position + Vector2(7, 6), b, Elements.color(b, 2) if have else Color("5a5560"), 2.0); text(r.position + Vector2(28, 18), b.to_upper() if have else "LOCKED", 14, Color("f0e6d2") if have else Color("6a6270")); if have: buttons.append({"id": b, "r": r}); if pick == b: draw_rect(r.grow(1), Color("f5d27a"), false, 1)
	for id in Trees.SHAPE: # branches first
		var n: Dictionary = Trees.SHAPE[id]; if n.from == "": continue
		var a := _node(n.from); var b := _node(id); var got: bool = id in L; for k in 24: var t := k / 23.0; var p := a.lerp(b, t) + Vector2(sin(t * PI) * 5 * signf(b.x - a.x), 0); draw_rect(Rect2(p.round() - Vector2(1, 1), Vector2(3, 3) if got else Vector2(2, 2)), c if got else Color("3e3646"))
	for id in Trees.SHAPE: # each thing to learn is a flame, a drop or a leaf, and what they open into
		var p := _node(id); var got: bool = id in L; var can := Trees.can(id, L, lv); var big_: bool = id in ["root", "form", "great", "deep", "high", "ally", "rush", "ward", "edge"]; buttons.append({"id": id, "r": Rect2(p - Vector2(23, 23), Vector2(46, 46))})
		var s := Elements.EVOLVED[e] as String if id in ["call", "form", "long"] else e; var row_ := ORDER_.find(s); var col := (2 if got else 1 if can else 0) + (3 if big_ else 0); var lift := sin(game.clock * 2 + p.x) * 1.5 if got or can else 0.0; var at := p + Vector2(0, lift)
		if id == node_ or can: draw_texture_rect(Game.haze, Rect2(at - Vector2(34, 34), Vector2(68, 68)), false, Color(Elements.color(s, 2) if id != node_ else Color.WHITE, 0.55 if id == node_ else 0.25 + 0.2 * sin(game.clock * 5)))
		draw_texture_rect_region(nodes, Rect2((at - Vector2(23, 23)).round(), Vector2(46, 46)), Rect2(col * 46, row_ * 46, 46, 46), Color.WHITE if id != node_ else Color(1.25, 1.25, 1.25))
		icon(at + ({"fire": Vector2(0, 5), "azure": Vector2(0, 5), "water": Vector2(0, 5), "abyss": Vector2(0, 5)}.get(s, Vector2.ZERO)), id, Color("fffaf0") if got else Color("e8dcc4") if can else Color("6a6276"))
		if id == node_: for q in 4: var d: Vector2 = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)][q] * (22 + sin(game.clock * 4)); draw_rect(Rect2((at + d - Vector2(3 if d.x > 0 else 0, 0)).round(), Vector2(4, 1)), Color("f5d27a")); draw_rect(Rect2((at + d - Vector2(0, 3 if d.y > 0 else 0)).round(), Vector2(1, 4)), Color("f5d27a"))
	var w: Array = Trees.WORDS[e][node_]; var n: Dictionary = Trees.SHAPE[node_]; panel(Rect2(432, 60, 188, 196), c); text(Vector2(526, 86), w[0], 16, c, 1); para(Vector2(444, 110), w[1], 164, 13, Color("f0e6d2"), HORIZONTAL_ALIGNMENT_CENTER)
	if node_ == "form": for i in 2: para(Vector2(444, 146 + i * 28), Kit.HEROES[Kit.ORDER[Elements.ALL.find(e)]].lore[i], 164, 12, Color("a89c8c"), HORIZONTAL_ALIGNMENT_CENTER)
	if node_ in L: text(Vector2(526, 236), "Learned", 13, c, 1)
	elif Trees.can(node_, L, lv): _button("learn", Rect2(498 if Trees.cost(node_) < 2 else 462, 220, 128, 24), "LEARN" if Trees.cost(node_) < 2 else "LEARN (2 points)", 16 if Trees.cost(node_) < 2 else 13)
	else: text(Vector2(526, 236), "Needs level %d" % n.lv if lv < n.lv else "Learn %s first" % Trees.WORDS[e][n.from][0] if n.from != "" and n.from not in L else "Costs %d points" % Trees.cost(node_), 12, Color("ff8a78"), 1)
	text(Vector2(526, 282), "%d to learn" % pts, 16, Color("f5d27a") if pts > 0 else Color("6a6270"), 1); text(Vector2(526, 298), "A point comes with every level", 12, Color("a89c8c"), 1)
	var next := Trees.GROWS.filter(func(g): return g.lv > lv); panel(Rect2(108, 294, 304, 52), Color("4a4250")); text(Vector2(260, 311), "These come by themselves as you level up", 12, Color("f5d27a"), 1)
	text(Vector2(260, 327), Trees.GROWS[Trees.GROWS.size() - next.size() - 1].say if next.size() < Trees.GROWS.size() else "None yet", 12, Color("f0e6d2"), 1); text(Vector2(260, 341), "Level %d: %s" % [next[0].lv, next[0].say] if next.size() else "You have all of them", 12, Color("8a8088"), 1)
	_button("back", Rect2(480, 318, 100, 24), "Back", 14)

func _gift() -> void:
	dim(0.78); var k := clampf(gift.t * 1.2, 0, 1); _stone(Vector2(320, 120), 3.0); runes(Vector2(320, 206), "THE BRAIDED STONE", "stone", 1, k, 1.0, gift.t)
	for i in 3: text(Vector2(320, 230 + i * 17), ["Strands of old stone, one from each people, wound before they stopped speaking.", "While you hold it, whoever you trade places with arrives in the middle of a blow.", "But you have to win them over first. They wait by their own fires."][i], 13, Color(Color("f0e6d2"), clampf(gift.t - i * 0.5, 0, 1)), 1)
	if gift.t > 0.6: _button("ok", Rect2(262, 292, 130, 24), "TAKE IT", 16)
