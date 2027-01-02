class_name Dev
extends CanvasLayer
## The test build: a panel over the game that can change nearly anything while you play. It is only there in an export with the feature `dev`
## (the preset "Web Test"), or with the option `dev`; the game itself never makes one. It has a save of its own.
##   ` or F1, or the DEV button        open and shut it
##   0 lighting   9 unlimited health   8 win this room   7 next room   6 fill the ring
## Gifts, moves, foes, heroes, weapons and weather are read from the game's own tables, so whatever is added to those is here as well.

static func here(opts: Dictionary) -> bool: return OS.has_feature("dev") or opts.has("dev")
const SAVE := "user://wielders_test.json"
const PAGES := ["Cheats", "Run", "Gifts", "Foes", "World", "Light"]
const FRESH := {"life": false, "ghost": false, "ready": false, "ring": false, "jumps": false, "fly": false, "still": false, "stats": false, "live": false, "hit": 1.0, "speed": 1.0}
const INK := Color("f0e6d2")
const GOLD := Color("ffc84a")

var C := FRESH.duplicate()
var game: Game
var open_ := false
var page := "Cheats"
var root := Control.new()
var body := VBoxContainer.new()
var scroll := ScrollContainer.new()
var tabs := HBoxContainer.new()
var knob := Button.new()
var line := Label.new()
var elem := "fire"            ## what the next foe is made of
var many := 1
var deaf := 0.0               ## the click that shuts the panel is not a blow
var drag := Vector2.INF
var moved := 0.0

func begin(g: Game) -> Dev:
	game = g; layer = 10; g.add_child(self); var th := Theme.new(); th.default_font = Fx.small; th.default_font_size = 16; root.theme = th
	for q in [["normal", Color("2a2438")], ["hover", Color("3c3450")], ["pressed", Color("5a4a20")], ["focus", Color(0, 0, 0, 0)], ["disabled", Color("1a1724")]]:
		var b := StyleBoxFlat.new(); b.bg_color = q[1]; b.content_margin_left = 6; b.content_margin_right = 6; b.content_margin_top = 1; b.content_margin_bottom = 2; th.set_stylebox(q[0], "Button", b)
	th.set_color("font_color", "Button", INK); th.set_color("font_hover_color", "Button", Color.WHITE); th.set_color("font_pressed_color", "Button", GOLD); th.set_color("font_color", "Label", INK)
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	var back := ColorRect.new(); back.color = Color(0.05, 0.04, 0.08, 0.93); back.position = Vector2(306, 0); back.size = Vector2(334, 360); back.name = "back"; root.add_child(back)
	tabs.position = Vector2(312, 4); tabs.add_theme_constant_override("separation", 2); back.add_child(tabs); tabs.position -= back.position
	scroll.position = Vector2(6, 28); scroll.size = Vector2(324, 328); scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; back.add_child(scroll); body.custom_minimum_size = Vector2(310, 0); body.add_theme_constant_override("separation", 4); scroll.add_child(body)
	knob.text = "DEV"; knob.position = Vector2(300, 338); knob.focus_mode = Control.FOCUS_NONE; knob.pressed.connect(toggle); root.add_child(knob)
	line.position = Vector2(6, 338); line.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.08)); line.add_theme_constant_override("outline_size", 3); line.add_theme_color_override("font_color", GOLD); root.add_child(line); line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if g.opts.get("dev", "1") in PAGES: page = g.opts.dev; open_ = true
	_show(); return self

func toggle() -> void: open_ = not open_; deaf = 0.2; _show()
func holds() -> bool: return open_ and not C.live and game.mode in ["play", "dead", "won"]
func deafened() -> bool: return open_ or deaf > 0
## While the panel has stopped the game, the picture is still kept up, so that you can see what you change.
func hold(real: float) -> void: game.clock += real; game._camera(real); game._lights(real); game.hud.tick(0.0); game._shine(real); if game.opts.has("shots") and game.clock >= float(game.opts.get("from", "0")): RenderingServer.render_loop_enabled = true; game._shot()

func _process(real: float) -> void:
	deaf -= real; _bury(); var on := []
	for q in [["life", "health"], ["ghost", "untouchable"], ["ready", "no waits"], ["ring", "ring"], ["jumps", "jumps"], ["fly", "fly"], ["still", "foes frozen"]]: if C[q[0]]: on.append(q[1])
	if C.hit > 1: on.append("x%d" % int(C.hit))
	if C.speed != 1: on.append("speed %s" % C.speed)
	if Lumen.on and not Lumen.C.all: on.append("light off")
	if C.stats: on.append("%d fps, %d foes, room %s" % [Engine.get_frames_per_second(), game.foes.size(), int(Save.run.trip.n) + 1 if Save.run.trip.size() else "-"])
	line.text = ", ".join(on); line.visible = on.size() > 0 and game.mode in ["play", "paused"]; line.position.y = 320 if open_ else 338

## A great one that was put there by hand is nobody's business when it has fallen: the game only clears up after its own.
func _bury() -> void:
	if is_instance_valid(game.boss) and (game.boss.state != "dead" or game.hall != null or _running() and Save.run.trip.phase == "boss") or typeof(game.boss) == TYPE_NIL: return
	game.boss = null; game.sfx.music("field")

## Once a frame of play, before anybody moves.
func tick(_dt: float) -> void:
	var h := game.hero; game.god = C.ghost or game.opts.has("god")
	if C.life: for m in h.team: m.hp = m.max
	if C.ready: h.dash_cd = 0; h.guard = 1.0; h.guard_wait = 0; for m in h.team: m.cd = 0.0; for a in m.arts: m.arts[a] = 0.0
	if C.ring: if h.form > 0: h.form = maxf(h.form, 5.0)
	if C.ring and h.form <= 0: h.surge = 100.0
	if C.jumps: h.jumps = 0; h.flung = false; h.fuel = 1.0; game.mods.leap = maxf(1, game.mods.leap)
	if C.fly and game.input.get("hold_jump", false) and h.state in ["free", "attack"]: h.vel.y = -250; h.ground = false
func frozen(f: Foe) -> bool: return C.still and f.state not in ["dead", "in"]

# ------------------------------------------------------------------ what it can do
func _running() -> bool: return game.trip != null and Save.run.trip.size() > 0 and game.mode not in ["title", "choose", "load"]
## Any room of a run, as if you had walked there. Starts a run if there is none.
func room(n: int, kind: String) -> void:
	n = clampi(n, 0, Trip.total() - 1); if kind == "": kind = "boss" if Trip.is_boss(n) else "gift"
	if not _running():
		game.set_out(game.hero.id if game.mode != "title" else str(Save.meta.last) if str(Save.meta.last) != "" else "ashka"); Save.run.trip.n = n; Save.run.trip.kind = kind; open_ = false; return
	var T: Dictionary = Save.run.trip; game.trip._settle(); T.n = n; T.kind = kind; T.phase = ""; T.hp = 1.0; _up(); game._empty(); game.mode = "play"; game.hud.enter("play"); game.trip.enter()
## Back on your feet, whatever has happened.
func _up() -> void: var h := game.hero; h.trying = 0; h.state = "free"; h.form = 0.0; h.locked = 0; h.unseen = 0; h.spr.visible = true; game.slow = 1.0; for m in h.team: m.down = false; m.hp = m.max
func next_room() -> void: if _running(): room(int(Save.run.trip.n) + 1, "")
## Everybody down, and the room is won.
func win() -> void:
	if game.mode != "play": return
	if game.hall != null: for f in game.foes: if f.state != "dead": f.die(1)
	if game.hall != null: game.leave_hall(); return
	slay(); if game.horde != null: game.horde.wave = game.horde.waves.size(); game.horde.done = true
func slay() -> void:
	for f in game.foes.duplicate(): if f.state != "dead": f.hp = 0; f.die(1)
## Somebody else, in the same room of the same run. Gifts belong to an element, so theirs begin again.
func become(who: String) -> void:
	if not _running(): game.set_out(who); open_ = false; return
	var T: Dictionary = Save.run.trip; var n := int(T.n); var kind: String = T.kind; Save.run.hero = who; T.gifts = {}; T.offers = []; T.arms_won = []; Save.run.learned[Kit.HEROES[who].elem] = Trees.SHAPE.keys(); game._empty(); game._hero(who); game.refresh(); game.hero.visible = true; room(n, kind)
func arm(n: int) -> void:
	var id := game.hero.id; for i in [1, 2]: if id + str(i) not in Save.run.earned: Save.run.earned.append(id + str(i))
	Save.run.arms[id] = n; game.refresh(); game.hero.take_up()
func give(id: String) -> void:
	var G: Dictionary = Save.run.trip.gifts; var k := (int(G.get(id, 0)) + 1) % (Gifts.RANKS + 1); if k == 0: G.erase(id)
	else: G[id] = k
	game.refresh()
func teach(id: String) -> void:
	var L: Array = Save.run.learned[game.hero.kit.elem]; if id in L: L.erase(id)
	else: L.append(id)
	game.refresh()
func foe(kind: String) -> void:
	if game.mode != "play": return
	for i in many:
		var x := clampf(game.hero.position.x + game.hero.spr.face * (110 + i * 26), game.left + 20, game.right - 20); var lv: int = Trip.foes(int(Save.run.trip.n)) if _running() else Save.run.level
		if Kit.BEASTS.has(kind): var b := Beast.new(); b.z_index = 2; game.stage.add_child(b); b.setup(game, kind, "", x, lv); game.foes.append(b); game.boss = b; game.sfx.music("boss"); return
		game.spawn(kind, elem if PixelSprite.INFO.has(kind + "_" + elem) else "fire", x, lv); if Kit.FOES[kind].has("boss"): game.boss = game.foes[-1]; return
func world_at(x: float) -> void:
	if game.trip != null or game.mode in ["title", "choose"]: game.start(game.hero.id if game.mode != "title" else "ashka", 12); game.opts["at"] = str(x); open_ = false; var g := game; g.hero.position = Vector2(x, g.world.ground(x)); g._open(); g._camera(0, true); g.opts.erase("at"); return
	game.go_to(x)

# ------------------------------------------------------------------ the keys, and fingers
func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_QUOTELEFT, KEY_F1: toggle()
			KEY_0: Lumen.C.all = not Lumen.C.all
			KEY_9: C.life = not C.life
			KEY_8: win()
			KEY_7: next_room()
			KEY_6: game.hero.surge = 100.0
			KEY_ESCAPE: if open_: toggle()
			else: return
			_: return
		if open_: _show()
		get_viewport().set_input_as_handled()
	elif e is InputEventScreenTouch: # buttons only know a mouse, so a finger is made into one
		var mine: bool = knob.get_global_rect().grow(8).has_point(e.position) or open_ and e.position.x > 306
		if not mine and drag == Vector2.INF: return
		get_viewport().set_input_as_handled(); game.touch.on = true
		if e.pressed: drag = e.position; moved = 0.0
		else:
			var at := drag; drag = Vector2.INF; if moved > 8: return
			for down in [true, false]: var m := InputEventMouseButton.new(); m.button_index = MOUSE_BUTTON_LEFT; m.pressed = down; m.position = at; m.global_position = at; get_viewport().push_input(m, true)
	elif e is InputEventScreenDrag and drag != Vector2.INF: moved += e.relative.length(); scroll.scroll_vertical -= int(e.relative.y); get_viewport().set_input_as_handled()

# ------------------------------------------------------------------ the panel itself
func _show() -> void:
	root.get_node("back").visible = open_; knob.text = "DEV" if not open_ else "BACK TO THE GAME"; knob.reset_size(); knob.position = Vector2(638 - knob.size.x, 341) if not open_ else Vector2(6, 338)
	for q in tabs.get_children() + body.get_children(): q.get_parent().remove_child(q); q.queue_free()
	if not open_: return
	for p in PAGES: _b(tabs, p, func(): page = p; scroll.scroll_vertical = 0, page == p)
	match page:
		"Cheats": _cheats()
		"Run": _run()
		"Gifts": _gifts()
		"Foes": _foes()
		"World": _world()
		"Light": _light()
func _b(to: Node, label: String, what: Callable, lit := false, c := INK) -> Button:
	var b := Button.new(); b.text = label; b.focus_mode = Control.FOCUS_NONE; if c != INK: b.add_theme_color_override("font_color", c)
	if lit: b.add_theme_color_override("font_color", GOLD); b.add_theme_color_override("font_hover_color", GOLD); b.add_theme_stylebox_override("normal", b.get_theme_stylebox("pressed") if b.is_inside_tree() else root.theme.get_stylebox("pressed", "Button"))
	b.pressed.connect(func(): what.call(); game.sfx.hit("select", -6); _show()); to.add_child(b); return b
func _row(title := "") -> HFlowContainer:
	if title != "": var l := Label.new(); l.text = title; l.add_theme_color_override("font_color", Color("a89cc0")); body.add_child(l)
	var r := HFlowContainer.new(); r.add_theme_constant_override("h_separation", 3); r.add_theme_constant_override("v_separation", 3); r.custom_minimum_size.x = 310; body.add_child(r); return r
func _say(s: String) -> void: var l := Label.new(); l.text = s; l.autowrap_mode = TextServer.AUTOWRAP_WORD; l.custom_minimum_size.x = 306; l.add_theme_color_override("font_color", Color("c8bca8")); body.add_child(l)
func _flip(r: Node, D: Dictionary, k: String, label: String) -> void: _b(r, label, func(): D[k] = not D[k], D[k])
func _among(r: Node, D: Dictionary, k: String, L: Array) -> void: for q in L: _b(r, q[0], func(): D[k] = q[1], is_equal_approx(D[k], q[1]))

func _cheats() -> void:
	var r := _row(); _flip(r, C, "life", "Unlimited health"); _flip(r, C, "ghost", "Untouchable"); _flip(r, C, "ready", "No waiting for skills"); _flip(r, C, "ring", "Endless form"); _flip(r, C, "jumps", "Endless jumps"); _flip(r, C, "fly", "Fly (hold jump)"); _flip(r, C, "still", "Freeze foes"); _flip(r, C, "stats", "Show numbers"); _flip(r, C, "live", "Keep playing behind this")
	_among(_row("How hard you hit"), C, "hit", [["Normal", 1.0], ["x5", 5.0], ["x25", 25.0], ["One blow", 99999.0]])
	_among(_row("Game speed"), C, "speed", [["1/4", 0.25], ["1/2", 0.5], ["Normal", 1.0], ["x1.5", 1.5], ["x2", 2.0]])
	r = _row("Right now"); _b(r, "Heal", func(): _mend()); _b(r, "Fill the ring", func(): game.hero.surge = 100.0); _b(r, "Everyone falls", slay); _b(r, "Lose", func(): _fall_()); _b(r, "All cheats off", func(): C = FRESH.duplicate())
	_say("Keys while you play: ` this panel, 0 lighting, 9 health, 8 win the room, 7 next room, 6 fill the ring.")
func _mend() -> void: for m in game.hero.team: m.hp = m.max
func _fall_() -> void: if game.mode == "play" and game.hero.state != "down": open_ = false; C.life = false; game.hero.team[game.hero.now].hp = 0; game.hero.state = "down"; game.hero.spr.play("fall", 0.6); game.lose()

func _run() -> void:
	var on := _running(); var T: Dictionary = Save.run.trip; var n := int(T.n) if on else 0
	_say("Room %d of %d" % [n + 1, Trip.total()] if on else "No run yet. Any of these starts one.")
	var r := _row(); if on: _b(r, "Win this room", func(): win(); open_ = false); _b(r, "Next room", next_room); _b(r, "Play it again", func(): room(n, T.kind)); _b(r, "Choose a gift now", func(): game.trip.deal(); open_ = false)
	r = _row("Make this room"); for k in Trip.DOORS: if k != "boss": _b(r, Trip.DOORS[k].name, func(): room(n if not Trip.is_boss(n) else n - 1, k), on and T.kind == k)
	r = _row("Great ones"); for i in Trip.LANDS.size(): var b: String = Trip.BOSS[Trip.LANDS[i]]; _b(r, str(Kit.BEASTS[b].name).capitalize() if Kit.BEASTS.has(b) else "The Warden", func(): room(i * Trip.ROOMS + Trip.ROOMS - 1, "boss"))
	for i in Trip.LANDS.size(): r = _row(str(World.REGIONS.filter(func(g): return g.land == Trip.LANDS[i])[0].name).capitalize()); for j in Trip.ROOMS: var m: int = i * Trip.ROOMS + j; _b(r, "Room %d" % (m + 1), func(): room(m, ""), on and m == n)
	r = _row("Hero"); for w in Kit.ORDER: _b(r, Kit.HEROES[w].name.capitalize(), func(): become(w), game.hero.id == w, Elements.color(Kit.HEROES[w].elem, 2))
	r = _row("Weapon"); for i in 3: _b(r, Arms.ALL[game.hero.id][i].name, func(): arm(i), Arms.held(game.hero.id, Save.run) == i)
	if on: r = _row("Rerolls and lives"); _b(r, "+5 rerolls (%d)" % int(T.rolls), func(): T.rolls += 5); _b(r, "+1 life (%d)" % int(T.lives), func(): T.lives += 1)
	r = _row("Store"); _b(r, "+500 for the Hearth", func(): Save.meta.bank[game.hero.kit.elem] = int(Save.meta.bank.get(game.hero.kit.elem, 0)) + 500; Save.write())

func _gifts() -> void:
	var e: String = game.hero.kit.elem; var L: Array = Save.run.learned[e]
	var r := _row("Moves"); _b(r, "All of them", func(): Save.run.learned[e] = Trees.SHAPE.keys(); game.refresh()); _b(r, "None", func(): Save.run.learned[e] = ["root", "great"]; game.refresh())
	r = _row(); for id in Trees.SHAPE: _b(r, str(Trees.WORDS[e][id][0]).capitalize(), func(): teach(id), id in L)
	if not _running(): _say("Gifts belong to a run. Start one on the Run page."); return
	r = _row("Gifts: press again for the next rank"); _b(r, "Every gift, rank 3", func(): _every(3)); _b(r, "None", func(): Save.run.trip.gifts = {}; game.refresh())
	for q in 3: r = _row(["Common", "Rare", "Mythic"][q]); for id in Gifts.ALL[e]: if Gifts.rare(e, id) == q: var k := int(Save.run.trip.gifts.get(id, 0)); _b(r, str(Gifts.ALL[e][id].get("name", id)).capitalize() + ("" if k == 0 else " " + str(k)), func(): give(id), k > 0).tooltip_text = Gifts.say(e, id, maxi(1, k))
func _every(k: int) -> void: for id in Gifts.ALL[game.hero.kit.elem]: Save.run.trip.gifts[id] = k
func _foes() -> void:
	var r := _row("Made of"); for e in Elements.FOES: _b(r, {"grass": "Earth", "wind": "Air", "volt": "Electricity"}.get(e, e.capitalize()), func(): elem = e, elem == e, Elements.color(e, 2))
	r = _row("How many"); for n in [1, 3, 6, 12]: _b(r, str(n), func(): many = n, many == n)
	r = _row("Put one in front of you"); for k in Kit.FOES: if PixelSprite.INFO.has(k + "_fire"): _b(r, {"shell": "Tortoise"}.get(k, k.capitalize()), func(): foe(k))
	r = _row("Great ones, here"); for k in Kit.BEASTS: _b(r, str(Kit.BEASTS[k].name).capitalize(), func(): foe(k))
	r = _row("Duels"); for w in Kit.RIVALS: _b(r, str(Kit.RIVALS[w].name).capitalize(), func(): if game.mode == "play" and game.hall == null: game.challenge(w))
	r = _row(); _b(r, "Everyone falls", slay); _flip(r, C, "still", "Freeze foes")
func _world() -> void:
	var r := _row("Weather"); for w in Weather.KINDS: _b(r, Weather.KINDS[w].name, func(): game.weather.bring(w, 9999); game.weather.k = 1.0, game.weather.kind == w)
	_b(r, "Clear", func(): game.weather.stop(); game.weather.k = 0.0; game.weather.kind = "", game.weather.kind == "")
	r = _row("Time of day"); for q in [["Dawn", 0.27], ["Noon", 0.5], ["Dusk", 0.73], ["Midnight", 0.0]]: _b(r, q[0], func(): game.day = q[1], absf(game.day - q[1]) < 0.02)
	r = _row("The open world, by land"); for g in World.REGIONS: _b(r, str(g.name).capitalize(), func(): world_at(float({"gloam": 60, "hollow": -2950, "cinder": 3640, "spire": 5170, "sky": 7680}[g.land])))
	_say("Going to the open world leaves your run where it is. The Run page takes you back to a new one.")
	r = _row(); _b(r, "Title screen", func(): open_ = false; game.to_title())
func _light() -> void:
	var L := Lumen.C; var r := _row(); _flip(r, L, "all", "New lighting"); _say("Key 0 switches it on and off while you play, to compare.")
	r = _row("Parts"); _flip(r, L, "shape", "Lit from one side"); _flip(r, L, "cast", "Land blocks light"); _flip(r, L, "floor", "Shadows on the ground"); _flip(r, L, "wet", "Wet ground"); _flip(r, L, "moon", "Light from the sky")
	_among(_row("How bright the lights are"), L, "glow", [["Half", 0.5], ["Less", 0.75], ["Normal", 1.0], ["More", 1.4], ["Double", 2.0]])
	_among(_row("How dark the rest is"), L, "dark", [["Not at all", 0.0], ["A little", 0.5], ["Normal", 1.0], ["Darker", 1.5], ["Darkest", 2.2]])
	r = _row("Try it in"); _b(r, "Rain", func(): game.weather.bring("rain", 9999); game.weather.k = 1.0); _b(r, "Thunder", func(): game.weather.bring("storm", 9999); game.weather.k = 1.0); _b(r, "Midnight", func(): game.day = 0.0); _b(r, "Noon", func(): game.day = 0.5); _b(r, "Clear sky", func(): game.weather.stop())
