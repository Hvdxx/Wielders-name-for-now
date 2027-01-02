class_name Game
extends Node2D
## Runs everything: the world you roam, what lives in it, what blows do, levels, and the camera.
## Launch options (after --): bot = plays itself, god, hero=maren, level=8, at=2300 (start there),
## stone, form, shots=DIR (a picture a second), screen=tree. Used to test without a person at the keys.

var hero: Hero
var foes: Array[Foe] = []
var world = World.new()
var lit := Fx.new()
var glow := Fx.new()
var tally: Tally        ## the figures
var grove := Fx.new()   ## what grows up behind everyone
var sfx = Sfx.new()
var ride := Ride.new()
var lens := Lens.new()
var halo := Halo.new()
var heat := []           ## hot air that lingers: [place, seconds]
var hud: Hud
var touch := Touch.new()
var input := {"x": 0.0}
var mode := "title"      ## title, choose, options, help, load, play, paused, tree, dead, won
var left := float(World.X0)
var right := float(World.X1)
var shots := []
var calls := []         ## living things the heroes have called up
var pools := []         ## whirlpools: {p, t, tick, dmg, elem}
var patches := []
var warns := []
var busy := 0.0        ## 0..1: how thick the crowd is. The thicker, the less is thrown about and written down, so that you can see
var tense := 0.0       ## 0..1: a great one is here, and nothing else on the screen matters
var rollers := []
var todo := []
var mods: Dictionary = Trees.NONE.duplicate()
var cam := Vector2.ZERO
var kick := Vector2.ZERO ## a heavy blow shoves the camera a little
var run_n := 0           ## blows landed without a pause
var run_t := 0.0
var struck: Array[Foe] = []
var hit_t := 9.0         ## seconds since the last impact picture began
var hit_p := Vector2.ZERO
var hit_e := "fire"
var panel := Panel_.new()
var weather := Weather.new() ## what the sky is doing
var ahead := 0.0         ## how far the camera looks in front of you
var fine := 1.0          ## screen pixels to one of ours: things glide by the finer of the two
var quake := 0.0
var freeze := 0.0
var slow := 1.0
var veil := 0.0          ## black fade, 0..1
var white := 0.0
var white_c := Color.WHITE
var skies := {}          ## land -> its layers
var sun := CanvasModulate.new()
var lamp := PointLight2D.new()
var form_light := PointLight2D.new()
var blaze_ := PointLight2D.new() ## the light a blow throws round the place
var fires := []
var back := Node2D.new()
var stage := Node2D.new()
var front := Node2D.new()
var god := false
var dev: Dev = null      ## the panel of the test build, and the light it is trying out: neither is there in the game itself
var lumen: Lumen = null
var bot := false
var opts := {}
var clock := 0.0
var day := 0.28          ## 0..1: a day lasts eight minutes
var tips := {}
var here := {}           ## the region you stand in
var danger := 0.0        ## how long you have been where you cannot live
var trial := -1          ## wave of the shrine's trial, -1 when it is not on
var boss: Foe = null
var spawn_t := 0.0
var lean := Vector2.ZERO ## the title leans with the mouse
var stats := {"hurt": 0.0, "reactions": 0, "falls": 0}
var shot_n := 0
var turn_t := 0.0
var great_at := -9.0     ## when a great art was last let loose
var bot_t := 0.0
var load_t := 0.0

func _ready() -> void:
	randomize()
	for a in OS.get_cmdline_user_args(): var q := a.split("="); opts[q[0]] = q[1] if q.size() > 1 else "1"
	god = opts.has("god"); bot = opts.has("bot"); _keys(); if opts.has("seed"): seed(int(opts.seed))
	if Dev.here(opts): Save.PATH = Dev.SAVE
	Lumen.on = Dev.here(opts) or opts.has("light"); if not opts.has("hero"): Save.load_all()
	add_child(sfx); add_child(back); add_child(stage); add_child(sun); world.build(); stage.add_child(world); lit.game = self; glow.game = self
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; glow.material = m
	for l in [lamp, form_light, blaze_]: _light(l, Color("ffe6c0"), 2.6, 0.55)
	for c in World.CAMPS: var l := PointLight2D.new(); _light(l, Color("ff9a4a"), 3.0, 0.9); l.position = Vector2(c, world.ground(c) - 14); fires.append(l)
	var s := PointLight2D.new(); _light(s, Color("8df0ff"), 3.0, 0.8); s.position = Vector2(World.SHRINE, world.ground(World.SHRINE) - 60); fires.append(s)
	var foam := Ride.new(); ride.over = foam; foam.under = ride
	for q in [ride, foam]: q.game = self; q.set_meta("shine", m); q.material = m; stage.add_child(q); q.visible = false
	foam.z_index = 4
	grove.game = self; stage.add_child(grove); grove.z_index = 1; var gm := CanvasItemMaterial.new(); gm.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; grove.material = gm; stage.add_child(lit); stage.add_child(glow); lit.z_index = 5; glow.z_index = 6; add_child(front); front.z_index = 20
	panel.game = self; stage.add_child(panel); panel.z_index = 1; panel.visible = false
	weather.game = self; stage.add_child(weather)
	spoils = Spoils.new(); spoils.game = self; var um := CanvasItemMaterial.new(); um.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; spoils.material = um; stage.add_child(spoils); spoils.z_index = 1
	for q in [soil, meadow, stream]: q.game = self; stage.add_child(q); q.z_index = 2
	soil.z_index = 1; soil.material = PixelSprite.plain_
	stream.material = PixelSprite.plain_; halo.game = self; stage.add_child(halo); halo.z_index = 7; lens.game = self; add_child(lens)
	var c := CanvasLayer.new(); c.layer = 2; add_child(c); tally = Tally.new(); tally.game = self; c.add_child(tally); hud = Hud.new(); hud.game = self; c.add_child(hud); touch.game = self; c.add_child(touch)
	if Lumen.on: lumen = Lumen.new().begin(self)
	_hero("ashka"); to_title(); if Dev.here(opts): dev = Dev.new().begin(self)
	var rest_ := Rest.new(); rest_.game = self; add_child(rest_)
	if opts.has("hero"): 
		if opts.has("trip"): set_out(opts.hero)
		else: start(opts.hero, int(opts.get("level", "1")))
	if opts.has("rich"): Save.run.bank[hero.kit.elem] = int(opts.rich); Save.run.carry[hero.kit.elem] = 17; Save.run.heat = 0.9; Save.run.tempers = ["heel", "tow", "sap", "slip"]; Save.run.finds[hero.kit.elem] = [0, 3]; Save.run.hunt = Spoils.hunts(world, World.LANDS, Save.run.level, hero.kit.elem, 3)[1]; Save.run.turn = 3
	if opts.has("crystals"): Save.run.finds[hero.kit.elem] = range(int(opts.crystals)); refresh()
	if opts.has("pickhero"): hud.chosen = int(opts.pickhero)
	if opts.has("screen"): mode = opts.screen; hud.enter(mode)

func _light(l: PointLight2D, c: Color, size: float, e: float) -> void: l.texture = soft; l.texture_scale = size; l.energy = e; l.color = c; l.blend_mode = Light2D.BLEND_MODE_ADD; stage.add_child(l)
static var soft: ImageTexture = _soft()
static var haze: ImageTexture = _haze() ## the same, but it fades to nothing rather than to black: for shade and glow on the screen
static func _haze() -> ImageTexture:
	var im := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	for y in 64: for x in 64: var d := Vector2(x - 31.5, y - 31.5).length() / 32.0; var v := smoothstep(0.0, 1.0, clampf(1 - d, 0, 1)); im.set_pixel(x, y, Color(1, 1, 1, v))
	return ImageTexture.create_from_image(im)
static func _soft() -> ImageTexture: # a round light that falls off in steps, to suit the pixels
	var im := Image.create(128, 128, false, Image.FORMAT_RGBA8)
	for y in 128: for x in 128: var d := Vector2(x - 63.5, y - 63.5).length() / 64.0; var v := floorf(pow(maxf(0, 1 - d), 1.6) * 14) / 14; im.set_pixel(x, y, Color(v, v, v, 1))
	return ImageTexture.create_from_image(im)

const PRESSES := ["jump", "attack", "skill", "dash", "form", "ally", "great", "hero1", "hero2", "hero3", "hero4", "next", "prev", "ok", "back", "pause", "tree", "map", "use", "menu_up", "menu_down", "menu_left", "menu_right", "guard"]
func _keys() -> void:
	var K := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "down": [KEY_S, KEY_DOWN], "up": [KEY_W, KEY_UP], "jump": [KEY_SPACE, KEY_W, KEY_UP], "attack": [KEY_J], "skill": [KEY_K], "dash": [KEY_L, KEY_SHIFT], "form": [KEY_R], "great": [KEY_I, KEY_G], "ally": [KEY_U, KEY_H], "hero1": [KEY_1], "hero2": [KEY_2], "hero3": [KEY_3], "hero4": [KEY_4], "next": [KEY_E], "prev": [KEY_Q], "ok": [KEY_ENTER, KEY_SPACE, KEY_J], "back": [KEY_ESCAPE, KEY_BACKSPACE], "pause": [KEY_ESCAPE, KEY_P], "tree": [KEY_T], "map": [KEY_M, KEY_TAB], "use": [KEY_F], "guard": [KEY_O, KEY_C], "menu_up": [KEY_W, KEY_UP], "menu_down": [KEY_S, KEY_DOWN], "menu_left": [KEY_A, KEY_LEFT], "menu_right": [KEY_D, KEY_RIGHT]}
	var B := {"jump": JOY_BUTTON_A, "attack": JOY_BUTTON_X, "skill": JOY_BUTTON_Y, "dash": JOY_BUTTON_B, "next": JOY_BUTTON_RIGHT_SHOULDER, "guard": JOY_BUTTON_LEFT_SHOULDER, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "down": JOY_BUTTON_DPAD_DOWN, "ok": JOY_BUTTON_A, "back": JOY_BUTTON_B, "pause": JOY_BUTTON_START, "tree": JOY_BUTTON_BACK, "use": JOY_BUTTON_DPAD_UP, "great": JOY_BUTTON_LEFT_STICK, "map": JOY_BUTTON_RIGHT_STICK, "menu_up": JOY_BUTTON_DPAD_UP, "menu_down": JOY_BUTTON_DPAD_DOWN, "menu_left": JOY_BUTTON_DPAD_LEFT, "menu_right": JOY_BUTTON_DPAD_RIGHT}
	for a in K:
		InputMap.add_action(a, 0.4)
		for k in K[a]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
		if B.has(a): var j := InputEventJoypadButton.new(); j.button_index = B[a]; InputMap.action_add_event(a, j)
	for q in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["down", JOY_AXIS_LEFT_Y, 1.0], ["form", JOY_AXIS_TRIGGER_RIGHT, 1.0], ["ally", JOY_AXIS_TRIGGER_LEFT, 1.0], ["menu_left", JOY_AXIS_LEFT_X, -1.0], ["menu_right", JOY_AXIS_LEFT_X, 1.0], ["menu_up", JOY_AXIS_LEFT_Y, -1.0], ["menu_down", JOY_AXIS_LEFT_Y, 1.0]]: var e := InputEventJoypadMotion.new(); e.axis = q[1]; e.axis_value = q[2]; InputMap.action_add_event(q[0], e)
	for q in [["attack", MOUSE_BUTTON_LEFT], ["skill", MOUSE_BUTTON_RIGHT], ["ally", MOUSE_BUTTON_MIDDLE]]: var e := InputEventMouseButton.new(); e.button_index = q[1]; InputMap.action_add_event(q[0], e)

# ------------------------------------------------------------------ beginnings
func _hero(who: String) -> void:
	if hero: hero.zip.queue_free(); hero.queue_free()
	hero = Hero.new(); hero.z_index = 3; stage.add_child(hero); hero.setup(self, who); hero.zip.game = self; stage.add_child(hero.zip)

func to_title() -> void:
	Save.write(); Save.use("trip"); _clear(); world.gates = true; world.forget(); weather.kind = ""; weather.left = 0; mode = "title"; hud.enter("title"); hero.position = Vector2(-9999, 0); hero.visible = false; sfx.music("field"); cam = Vector2(300, 0); _open(0)

func _clear() -> void:
	if trip != null: trip.queue_free(); trip = null
	if horde != null: horde.queue_free(); horde = null
	whirls = []; spoils.stone = {}; spoils.loose = []
	if hall: hall.queue_free(); hall = null
	for f in foes + calls: f.queue_free()
	foes.clear(); calls = []; pools = []; shots = []; patches = []; warns = []; rollers = []; todo = []; trial = -1; boss = null; danger = 0; slow = 1.0; world.extra = []; _open(0); here = {}

## All of this world to walk in: the one below, or the one above.
func _open(x := INF) -> void: var b: Vector2 = world.bounds(hero.position.x if x == INF else x); left = b.x; right = b.y

## A run with this hero, or back to the one you left.
func set_out(who := "", arm := 0) -> void:
	Save.use("trip")
	if who != "": Save.new_run(who); Save.run.trip = Trip.fresh(Kit.HEROES[who].elem, randi() % 1000000, Save.meta); Save.meta.last = who; Save.run.learned[Kit.HEROES[who].elem] = ["root", "great"]; Save.run.tips = true
	if who != "": for n in [1, 2]: if Arms.open_(who, n, Save.meta): Save.run.earned.append(who + str(n)); Save.run.trip.arms_won.append(n)
	if who != "" and Arms.open_(who, arm, Save.meta): Save.run.arms[who] = arm
	_clear(); _hero(Save.run.hero); if who != "": var e_: String = hero.kit.elem; var r_ := Trip.dice(Save.run.trip, 77); for i in int(Save.meta.hearth.get(e_, {}).get("head", 0)): var g_: String = Gifts.offer(e_, Save.run.trip.gifts, r_, 1)[0]; Save.run.trip.gifts[g_] = int(Save.run.trip.gifts.get(g_, 0)) + 1
	if opts.has("room"): Save.run.trip.n = int(opts.room); Save.run.trip.kind = opts.get("kind", "boss" if Trip.is_boss(int(opts.room)) else "gift")
	if opts.has("arm") and who != "": Save.run.earned = [who + "1", who + "2"]; Save.run.arms[who] = int(opts.arm)
	if opts.has("gifts"): for g in opts.gifts.split(","): Save.run.trip.gifts[g] = int(opts.get("rank", "1"))
	if opts.has("learned"): Save.run.learned[hero.kit.elem] = Trees.SHAPE.keys()
	world.gates = false; world.forget(); trip = Trip.new().begin(self); refresh(); var x: float = float(World.CAMPS[0]) if Save.run.trip.at == 0 else float(Save.run.trip.at); hero.position = Vector2(x, world.ground(x)); hero.visible = true; mode = "load"; load_t = 0; hud.enter("load"); _camera(0, true); Save.write()

## A new journey with the hero you chose, or back to the one you left.
func start(who := "", level := 1) -> void:
	Save.use("world")
	if who != "": Save.new_run(who); Save.run.level = level
	if opts.has("stone"): Save.run.stone = true; Save.run.allies = Kit.ORDER.filter(func(q): return q != Save.run.hero)
	if opts.has("learned"): for e in Elements.ALL: Save.run.learned[e] = Trees.SHAPE.keys()
	if opts.has("boons"): Save.run.boons = Puzzle.BOONS.keys()
	if opts.has("all"): Save.run.seen = World.LANDS.duplicate(); Save.run.fires = World.CAMPS.duplicate(); Save.run.beasts = ["antler"]
	_clear(); _hero(Save.run.hero)
	_braid()
	refresh(); _heal_all(); world.gates = true; world.forget()
	var x := float(opts.get("at", str(Save.run.camp + 30))); hero.position = Vector2(x, world.ground(x)); _open(); hero.visible = true; mode = "load"; load_t = 0; hud.enter("load"); _camera(0, true)

func _braid() -> void:
	for h in Kit.ORDER: if h in Save.run.allies and not hero.team.any(func(m): return m.id == h): hero.join(h)
	refresh()

## Asked for something you have yet to learn.
func unlearned(id: String) -> void: hud.note("%s: %s" % [Trees.WORDS[hero.kit.elem][id][0], "learn it in the skill tree (T)" if not touch.on else "learn it in the skill tree"]); sfx.hit("select", 0, 0.6)
## The last of the pictures have come: whoever is out there takes up what they should have had in their hands.
func sheets_here() -> void: if hero != null and hero.state in ["free", "attack"]: hero.take_up()
## Another of the weapons they have. In a run, whenever they like.
func rearm(n: int) -> void:
	if trip == null or hero.trying > 0 or not Arms.mine(hero.id, n, Save.run) or Arms.held(hero.id, Save.run) == n: return
	Save.run.arms[hero.id] = n; refresh(); hero.take_up(); hud.say_art(Arms.ALL[hero.id][n].name, hero.elem); glow.burst(hero.mid, hero.elem, 22, 190, 30, 4, 0.5); glow.ring(hero.mid, 30, hero.elem, 0.3); sfx.hit("gate", -4, 1.6); sfx.hit(Sfx.VOICE[hero.kin], -4, 1.2)
func rearm_next(way: int) -> void: for i in [1, 2]: var n := posmod(Arms.held(hero.id, Save.run) + i * way, 3); if Arms.mine(hero.id, n, Save.run): rearm(n); return
## What you have learned and how strong you are, worked out again.
func refresh() -> void:
	Trees.extra = Save.run.beasts.size(); mods = Trees.sum(Save.run.learned[hero.kit.elem], Save.run.level); var gift := 0.0
	for b in Save.run.beasts: for k in Kit.BEASTS[b].k: if k == "hp": gift += Kit.BEASTS[b].k[k]
	else: mods[k] += Kit.BEASTS[b].k[k]
	for m in hero.team: var k: Dictionary = Kit.HEROES[m.id]; var top: float = k.hp + (Save.run.level - 1) * 9 + Trees.sum(Save.run.learned[k.elem]).hp + gift + Spoils.life(k.elem, Save.run.finds); m.hp += maxf(0, top - m.max); m.max = top; m.hp = minf(m.hp, m.max)
	if trip != null: # the Hearth, the Bargain, and whatever else is part of you by now
		var me: Dictionary = hero.team[0]; var top: float = (me.max + 15 * trip.grown("body")) * (1 - 0.2 * float(trip.has("pact"))); for id in trip.mine(): if Gifts.ALL[trip.e()][id].get("k", "") == "hp": top += Gifts.ALL[trip.e()][id].v[int(trip.mine()[id]) - 1]
		me.hp = minf(top, me.hp + maxf(0, top - me.max)); me.max = top; mods.crit += trip.much("crit") / 100; mods.speed += trip.much("speed") / 100 - (0.2 if trip.has("heartwood") else 0.0)
	hero.take_up()
## Something back, for whoever is out in front.
func heal(part: float) -> void: var me: Dictionary = hero.team[hero.now]; me.hp = minf(me.max, me.hp + me.max * part); tally.count(hero, hero.mid + Vector2(0, -34), me.max * part, "heal"); glow.burst(hero.mid, hero.kit.elem, 12, 90, 50, 3, 0.7)
func _heal_all() -> void:
	for m in hero.team: m.hp = m.max; m.down = false
var dusk := 0.0        ## how much longer it stays dark
var dim_ := 0.0
var pull := []         ## [where to, how long, how hard]: water drawing you in
var gap := []          ## [x, secs]: the one safe place
var hush := 0.0        ## Still Water: how much longer the world waits
var warm := 0.0        ## Afterglow: how much longer it lasts
func might() -> float: return (1.0 + Spoils.boost(Save.run.carry[hero.kit.elem])) * (1.0 + Spoils.MIGHT * Save.run.finds[hero.kit.elem].size()) * (1.0 + (Save.run.level - 1) * 0.085) * (1.25 if warm > 0 else 1.0)

func gain(xp: int) -> void:
	if trip != null: return
	if Save.run.level >= Trees.TOP: return
	Save.run.xp += xp
	while Save.run.xp >= Trees.need(Save.run.level) and Save.run.level < Trees.TOP:
		Save.run.xp -= Trees.need(Save.run.level); Save.run.level += 1; refresh(); _heal_all(); sfx.hit("win", -2); hud.shout("LEVEL %d" % Save.run.level, hero.kit.elem); hud.point = 4.0; glow.pillar(hero.position, hero.kit.elem, 0.8, 22); glow.ring(hero.mid, 80, hero.kit.elem, 0.6); glow.burst(hero.mid, hero.kit.elem, 40, 200, 80, 4, 0.9); flash(0.25, Elements.color(hero.kit.elem, 2)); Save.write()
		for g in World.REGIONS: if g.lv == Save.run.level and g.why != "": hud.note(g.name + " will not kill you now")
		for g in Trees.GROWS: if g.lv == Save.run.level: hud.note(g.say)

func learn(e: String, id: String) -> bool:
	var L: Array = Save.run.learned[e]
	if not Trees.can(id, L, Save.run.level): sfx.hit("select", 0, 0.6); return false
	L.append(id); refresh(); sfx.hit("pick"); Save.write(); return true

# ------------------------------------------------------------------ the ground
func floor_at(x: float, y: float, through := false) -> float:
	var best := float(world.ground(x))
	if not through: for l in world.ledges: if x > l[0] and x < l[0] + l[2] and y <= l[1] + 2 and l[1] < best: best = l[1]
	if not through: for l in world.extra: if x > l[0] and x < l[0] + l[2] and y <= l[1] + 2 and l[1] < best: best = l[1]
	return best

## Move sideways by dx, stopped by steps too high to walk up.
func slide(p: Vector2, dx: float, half: float) -> float:
	var s := signf(dx); if s == 0: return p.x
	return p.x + dx if world.ground(p.x + dx + s * half) >= p.y - 17 else p.x

# ------------------------------------------------------------------ the camera and the sky
const PACE := [0.7, 0.84, 1.0]   ## how fast everything goes, as chosen in the options: slow, steady, quick
const STANDS := [0, 7620, -3000, 3600, 5120]  ## the fires the title looks in on, one after another
var stand := 0
var stand_t := 0.0
func _camera(dt: float, snap := false) -> void:
	var to := cam
	if mode in ["title", "choose", "options", "help", "hearth"]:
		var m := get_viewport().get_mouse_position() / Vector2(640, 360) - Vector2(0.5, 0.5) if not touch.on else Vector2.ZERO
		lean = lean.lerp(m.clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5)), 1 - exp(-4.0 * dt)); cam.x = STANDS[stand] - 392 + sin(clock * 0.1) * 26 + lean.x * 46; cam.y = world.ground(cam.x + 320) * 0.0 + 6 + lean.y * 12
	else:
		var g := 0.0; for i in 5: g += world.ground(hero.position.x + (i - 2) * 90) / 5.0
		ahead = lerpf(ahead, hero.spr.face * 30 + hero.vel.x * 0.27, 1 - exp(-3.2 * dt)) if not snap else hero.spr.face * 30.0
		to = Vector2(clampf(hero.position.x - 320 + ahead, left, right - 640), minf(g - 300, hero.position.y - (170 if hero.aloft else 118))); to.y = maxf(to.y, hero.position.y - 312)
		cam = to if snap else Vector2(lerpf(cam.x + hero.vel.x * dt * 0.9 * float(mode == "play"), to.x, 1 - exp(-6.0 * dt)), lerpf(cam.y, to.y, 1 - exp(-(3.6 + maxf(0, hero.vel.y) * 0.016) * dt)))
	if trip != null and hall == null and mode in ["play", "draft", "paused", "dead", "won"]: cam.x = clampf(cam.x, left - 60, right - 580)
	if hall: cam = Vector2(Hall.X, 0)
	front.visible = hall == null; halo.visible = hall == null
	quake = maxf(0, quake - dt * (14 + quake * 5)); var q: float = quake * Save.options.shake; var c := (cam + Vector2(randf_range(-q, q), randf_range(-q, q) * 0.7) + kick); kick = kick.lerp(Vector2.ZERO, 1 - exp(-16 * dt)); c = (c * fine).round() / fine; stage.position = -c; world.show_near(c.x)
	if snap: for i in 4: world.show_near(c.x)
	# the skies of the lands you are near, one fading into the next over a border
	var x := c.x + 320; var want := {}
	for i in World.REGIONS.size():
		var g: Dictionary = World.REGIONS[i]; var a := minf(smoothstep(g.from - 150.0, g.from + 150.0, x) if i > 0 else 1.0, 1.0 - (smoothstep(g.to - 150.0, g.to + 150.0, x) if i < World.REGIONS.size() - 1 else 0.0))
		if a > 0.01: want[g.land] = a
	for k in skies.keys(): if not want.has(k): for l in skies[k]: l[0].queue_free()
	for k in skies.keys(): if not want.has(k): skies.erase(k)
	var tint_ := Color(0, 0, 0); var sum := 0.0
	for g in World.REGIONS:
		if not want.has(g.land): continue
		if not skies.has(g.land): _sky(g.land)
		var a: float = want[g.land]; tint_ += g.tint * a; sum += a
		for l in skies[g.land]: l[0].modulate.a = a; l[0].region_rect.position.x = roundf((c.x * l[1] + clock * l[3] + lean.x * 30 * l[1]) * fine) / fine; if l[0].has_meta("up"): l[0].get_meta("up").region_rect.position.x = l[0].region_rect.position.x
		for l in skies[g.land]: l[0].position.y = l[2] - roundf((c.y * l[4] if c.y < 0 else c.y * l[1] * 0.3) * fine) / fine
	var night := smoothstep(0.0, 1.0, clampf(cos(day * TAU) * 1.6 - 0.3, 0, 1)); sun.color = (tint_ / maxf(sum, 0.01)).lerp((tint_ / maxf(sum, 0.01)) * Color(0.58, 0.64, 0.92), night * 0.8); sun.color.a = 1; dusk = maxf(0, dusk - dt); tense = move_toward(tense, 1.0 if boss != null and boss.state != "dead" else 0.0, dt * 1.6); dim_ = move_toward(dim_, 1.0 if dusk > 0 else 0.0, dt * 3.0); if hall: sun.color = Color(0.9, 0.88, 0.92)
	if dim_ > 0: sun.color = sun.color.lerp(sun.color * Color(0.16, 0.18, 0.26), dim_); sun.color.a = 1

func _sky(land: String) -> void:
	var L := []
	for l in [["sky", 0.03, 0, 1.2, 0.0], ["far", 0.16, -14, 0.0, 0.5], ["mid", 0.36, -8, 0.0, 0.72], ["mist", 0.5, 196, 9.0, 0.9], ["near", 0.62, -4, 0.0, 0.95], ["mist", 0.86, 222, 16.0, 1.0], ["fore", 1.4, 296, 0.0, 1.2]]:
		var s := Sprite2D.new(); s.texture = load("res://assets/scenery/%s_%s.png" % [land, l[0]]); s.centered = false; s.region_enabled = true; s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; s.region_rect = Rect2(0, 0, 640, s.texture.get_height()); s.position.y = l[2]; (front if l[0] == "fore" else back).add_child(s)
		if l[0] == "mist": s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		if l[0] == "near": var r := ColorRect.new(); r.color = {"gloam": Color("1a2526"), "hollow": Color("0f2036"), "cinder": Color("3a1c1c"), "spire": Color("1c1530"), "sky": Color("e4d8dc")}[land]; r.position = Vector2(0, 328); r.size = Vector2(640, 200); r.show_behind_parent = true; s.add_child(r)
		if l[0] in ["far", "mid", "near"]: # more of it above, for when you fly: the same wood, mirrored, or solid rock
			if land == "hollow": var r2 := ColorRect.new(); r2.color = {"far": Color("16314e"), "mid": Color("0f1d38"), "near": Color("090f20")}[l[0]]; r2.position = Vector2(0, -240); r2.size = Vector2(640, 242); s.add_child(r2)
			else: var up := Sprite2D.new(); up.texture = s.texture; up.centered = false; up.region_enabled = true; up.flip_v = true; up.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; up.region_rect = Rect2(0, 0, 640, 240); up.position.y = -240; s.add_child(up); s.set_meta("up", up)
		L.append([s, l[1], l[2], l[3], l[4]])
	skies[land] = L

# ------------------------------------------------------------------ time
## Smooth motion draws at the screen's own resolution, so a step can be smaller than one of our
## pixels. If a device cannot keep up it goes back to the small picture, blown up.
var lag := 0.0
func _pace(real: float) -> void:
	var w := get_window(); var smooth: bool = Save.options.smooth and lag < 2.5; var want := Window.CONTENT_SCALE_MODE_CANVAS_ITEMS if smooth else Window.CONTENT_SCALE_MODE_VIEWPORT
	if w.content_scale_mode != want: w.content_scale_mode = want
	fine = maxf(1, minf(w.size.x / 640.0, w.size.y / 360.0)) if smooth else 1.0
	if smooth and mode == "play" and not opts.has("shots") and clock > 6: lag = maxf(0, lag + (real if real > 1 / 42.0 else -real))

func _process(real: float) -> void:
	_pace(real); if dev != null and dev.holds(): dev.hold(minf(real, 1 / 20.0)); return
	real = minf(real, 1 / 20.0); clock += real; _read(); if bot: _bot(real)
	stand_t += real; if mode == "title" and stand_t > 13.0 and veil >= 0.99: stand = (stand + 1) % STANDS.size(); stand_t = 0; _camera(0, true)
	veil = move_toward(veil, 1.0 if mode == "title" and stand_t > 13.0 or mode == "load" and load_t > 1.0 else 0.0, real * 2.4); white = maxf(0, white - real * 2.2); hud.tick(real)
	if opts.has("shots"): RenderingServer.render_loop_enabled = clock > float(opts.get("from", "0")) - 0.7 # nothing is drawn until just before the first picture
	if opts.has("shots") and clock >= float(opts.get("from", "0")) and fmod(clock, float(opts.get("every", "1"))) < real: _shot()
	if mode == "load": load_t += real; hero.spr.tick(real); _camera(real); if (load_t > hud.LOADING or opts.has("shots") and load_t > 0.2 and not opts.has("slowload")) and (veil >= 0.99 or opts.has("shots")): _arrive()
	if (mode == "dead" or mode == "won" and trip != null) and clock > hud.end_at + 1.0: hud.menu_input(input)
	if mode != "play" and mode not in ["dead", "won"]: hud.menu_input(input); if mode not in ["paused", "tree", "map", "fire", "arms", "draft"]: hero.spr.tick(real); lit.tick(real); grove.tick(real); glow.tick(real); _camera(real); _drift(real); _lights(real)
	if mode not in ["play", "dead", "won"]: _done(); return
	if mode == "play":
		if trip != null and (input.get("tree", false) or input.get("map", false)): input.pause = true
		if input.get("pause", false): mode = "paused"; hud.enter("paused"); _done(); return
		if input.get("tree", false): mode = "tree"; hud.enter("tree"); _done(); return
		if input.get("map", false): mode = "map"; hud.enter("map"); _done(); return
		if opts.has("die") and boss != null and clock > float(opts.die): opts.erase("die"); hero.team[hero.now].hp = 0; hero.state = "down"; hero.spr.play("fall", 0.6); lose()
	elif mode == "dead":
		slow = minf(slow, 0.25); if bot and clock > hud.end_at + 1.5 and not opts.has("shots"):
			if opts.has("again"): again(); print("AGAIN ", fall.by, " hall=", hall != null, " x=", int(hero.position.x), " hp=", int(hero.team[hero.now].hp), " mode=", mode)
			else: _wake()
		if mode == "play": _done(); return
	elif mode == "won" and trip == null and clock > hud.end_at + 2.0 and (input.get("ok", false) or bot): mode = "play"
	freeze -= real; var dt: float = real * slow * PACE[clampi(int(Save.options.pace), 0, 2)] * (0.04 if freeze > 0 else 1.0) * (dev.C.speed if dev != null else 1.0); slow = move_toward(slow, 1.0, real * 1.4); hush -= real; if hush > 0: slow = 0.22 # Still Water: everything but you
	day = fmod(day + dt / 480.0, 1.0); Save.run.time += dt
	run_t -= dt; if run_t <= 0: run_n = 0
	for q in todo.duplicate(): q[0] -= dt; if q[0] <= 0: todo.erase(q); q[1].call()
	if pull.size(): pull[1] -= dt; hero.vel.x += signf(pull[0] - hero.position.x) * pull[2] * dt * 2.2; if pull[1] <= 0 or absf(pull[0] - hero.position.x) < 10: pull = []
	if gap.size(): gap[1] -= dt; if gap[1] <= 0: gap = []
	if dev != null: dev.tick(dt)
	hero.tick(dt if hush <= 0 else minf(real, dt * 4)); stream.tick(dt); warm = maxf(0, warm - dt); if warm > 0 and randf() < dt * 26: glow.jet(hero.mid + Vector2(randf_range(-9, 9), 10), Vector2(0, -1), "fire", 1, 60, 0.4, -30)
	for f in foes.duplicate(): f.tick(dt if dev == null or not dev.frozen(f) else 0.0); if f.state == "dead" and f.dead_t > 1.1: foes.erase(f); f.queue_free()
	for q in calls.duplicate(): q.tick(dt); if q.done: calls.erase(q); q.queue_free()
	_brush(); spoils.tick(dt)
	busy = move_toward(busy, clampf((foes.filter(func(f): return f.state != "dead" and absf(f.position.x - hero.position.x) < 260).size() - 3) / 6.0, 0, 1), dt * 2.0); streak_t -= dt; _whirls(dt); _pools(dt); _shots(dt); _patches(dt); _rollers(dt); lit.tick(dt); grove.tick(dt); glow.tick(dt); _camera(real); _lights(real); _drift(real)
	weather.tick(dt); _winds(dt); tally.tick(real if hush > 0 else dt)
	if mode == "play":
		if hall: hall.tick(dt)
		if trip != null: trip.tick(dt)
		elif hall == null: _roam(dt)
	_done()

## The wind at the gate, and in the sky where it lifts you.
func _winds(dt: float) -> void:
	for w in World.WINDS + [World.GATE, World.PERCH]:
		if absf(w - cam.x - 320) > 380: continue
		var y := float(world.ground(w)); for i in 2: if randf() < dt * 46: glow.bits.append([w + randf_range(-22, 22), y - randf_range(0, 60), randf_range(-8, 8), randf_range(-330, -200), 0.9, 0.9, 3.0, "wind", 0.0, 0.0])

## Hot air over fires and burning ground, then the finished picture is bent and lit.
func _shine(dt: float) -> void:
	for c in World.CAMPS: if absf(c - cam.x - 320) < 340: lens.warp(Vector2(c, world.ground(c) - 58), Vector2(22, 34), 1.3, "heat")
	for q in heat: q[1] -= dt; lens.warp(q[0], Vector2(34, 40), 1.5, "heat")
	heat = heat.filter(func(q): return q[1] > 0); lens.tick(dt); halo.queue_redraw(); if lumen != null: lumen.tick(dt)

func _done() -> void:
	_impact(get_process_delta_time())
	_shine(get_process_delta_time())
	if opts.has("perf"): _perf()
	if opts.has("glide") and mode == "play" and hero.sprint: _glide()
	else: glide_at = Vector2.INF
	for k in PRESSES: input[k] = false
func _arrive() -> void:
	mode = "play"; hud.enter("play"); here = {}
	if trip != null: trip.enter(); sfx.hit("ready"); if Save.run.trip.n == 0: hud.note("%s is your great art. It comes back sooner the more you kill" % ("I" if not touch.on else "ART"))
	if trip != null: return
	if Save.regrown: Save.regrown = false; hud.note("The skill trees have grown. All your points are back to spend")
	if opts.has("arm"): Save.run.finds[hero.kit.elem] = [0, 1, 2]; Save.run.earned = [hero.id + "1", hero.id + "2"]; Save.run.arms[hero.id] = int(opts.arm); refresh()
	if opts.has("prove"): prove(int(opts.prove)); return
	if opts.has("horde"): var d_: Dictionary = Puzzle.HALLS[int(opts.horde)]; _wake(d_.at + 40.0); call_up(d_); return
	if opts.has("hall"): enter_hall(Puzzle.HALLS[int(opts.hall)].at); return
	if opts.has("duel"): challenge(opts.duel); return
	hud.note("Hold the dash to ride your element" + (". Jump, and it carries you into the air" if mods.soar > 0 else "")); sfx.hit("ready")

func _read() -> void:
	if bot: return
	if dev != null and dev.deafened(): input = {"x": 0.0}; for k in PRESSES: input[k] = false
	if dev != null and dev.deafened(): touch.fresh = {}; touch.queue_redraw(); return
	input.x = Input.get_axis("left", "right"); input.x = signf(input.x) if absf(input.x) > 0.3 else 0.0; input.down = Input.is_action_pressed("down"); input.hold_jump = Input.is_action_pressed("jump"); input.hold_attack = Input.is_action_pressed("attack"); input.hold_dash = Input.is_action_pressed("dash"); input.hold_guard = Input.is_action_pressed("guard")
	for k in PRESSES: input[k] = Input.is_action_just_pressed(k)
	touch.merge(input); touch.queue_redraw()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and mode != "play" and (dev == null or not dev.deafened()): hud.click(e.position)
	elif e is InputEventMouseMotion and mode != "play": hud.hover(e.position)

func _lights(dt: float) -> void:
	lamp.position = hero.mid + Vector2(0, -10); lamp.energy = 0.5 + 0.04 * sin(clock * 5) if hero.visible else 0.0; form_light.position = hero.mid; form_light.color = Elements.color(hero.elem, 2); form_light.texture_scale = 3.6; lamp.energy *= 0.5 if hero.form > 0 else 1.0
	form_light.energy = move_toward(form_light.energy, 0.42 if hero.form > 0 else (1.0 if hero.kin != "volt" else 0.4) if hero.state == "dash" else (0.75 if hero.kin != "volt" else 0.22) if hero.sprint else 0.5 if hero.state == "attack" else 0.0, dt * 5)
	blaze_.energy = move_toward(blaze_.energy, 0.0, dt * 6.0)
	var day := 0.24 if world.region(hero.position.x).land == "sky" else 1.0; lamp.energy *= day; form_light.energy = minf(form_light.energy, 0.3) if day < 1 else form_light.energy # it is daylight up there
	for l in fires: l.enabled = absf(l.position.x - cam.x - 320) < 560; l.energy = 0.85 + 0.1 * sin(clock * 9 + l.position.x) + 0.06 * sin(clock * 23); l.energy *= day
	for c in World.CAMPS: if absf(c - cam.x - 320) < 380 and randf() < dt * 7: glow.bits.append([c + randf_range(-8, 8), world.ground(c) - 34.0, randf_range(-14, 14), randf_range(-60, -30), 1.6, 1.6, 2.0, "fire", -14.0, 0.5])

## A blow lights the place in its own colour, and is gone.
func blaze(p: Vector2, e: String, a: float) -> void: blaze_.position = p; blaze_.color = Elements.color(e, 1).lerp(Elements.color(e, 2), 0.4); blaze_.texture_scale = 5.5; blaze_.energy = maxf(blaze_.energy, a * (0.5 if Fx.hot(e) else 0.22 if Fx.bright(e) else 1.0) * (0.4 if world.region(p.x).land == "sky" and hall == null else 1.0))

## What hangs in the air of each land: fireflies, bubbles, embers, ash.
func _drift(dt: float) -> void:
	if hall or randf() > dt * 16: return
	var p := cam + Vector2(randf_range(0, 640), randf_range(40, 300))
	match world.region(p.x).land:
		"gloam": glow.bits.append([p.x, p.y, randf_range(-14, 14), randf_range(-10, 4), 2.6, 2.6, 1.6, "grass", 0.0, 0.0])
		"hollow": glow.bits.append([p.x, p.y + 60, randf_range(-5, 5), randf_range(-40, -16), 3.4, 3.4, 2.0, "water", 0.0, 0.0])
		"cinder": glow.bits.append([p.x + 60, p.y, randf_range(-60, -20), randf_range(-34, -8), 2.6, 2.6, 2.0, "fire", 0.0, 0.0])
		"sky": glow.bits.append([p.x - 60, p.y - 30, randf_range(20, 60), randf_range(2, 16), 3.2, 3.2, 2.6, Color("fff4dc") if randf() < 0.7 else Color("e8c878"), 0.0, 0.0])
		"spire": glow.bits.append([p.x, p.y - 60, randf_range(-20, -6), randf_range(6, 22), 3.4, 3.4, 1.6, Color("c8b8e8"), 0.0, 0.0])

func shake(a: float) -> void: quake = maxf(quake, a * (0.6 - 0.25 * maxf(tense, busy)))
func stop(s: float) -> void: freeze = maxf(freeze, s * (1.0 - 0.6 * busy))
## The first time something comes that is worth blocking.
func tip_guard() -> void: if not tips.has("guard_"): tip("guard_"); hud.note("Hold %s to block. Raise it just in time and the blow goes back" % ("O" if not touch.on else "BLOCK"))
func flash(a: float, c: Color) -> void: white = maxf(white, a * (1.0 - 0.75 * tense)); white_c = c
func later(s: float, f: Callable) -> void: todo.append([s, f])
func title_text(s: String, e: String) -> void: hud.shout(s, e)
## The name of what a hero does: across the screen, or beside their portrait when there is a great one to watch.
func own_text(s: String, e: String) -> void:
	if boss == null: hud.shout(s, e)
	else: hud.say_art(s.capitalize(), e)
func tip(k: String) -> void: tips[k] = true

# ------------------------------------------------------------------ roaming
func _roam(dt: float) -> void:
	var x = hero.position.x; var g = world.region(x); var lv: int = Save.run.level
	if g != here and (here.is_empty() or x > g.from + 70 and x < g.to - 70):
		here = g; if g.land not in Save.run.seen: Save.run.seen.append(g.land); Save.write()
		hud.land(g, "Level %d and up" % g.lv if g.lv > lv else ""); sfx.hit("gate", -7, 0.8); sfx.hit({"gloam": "leaf", "hollow": "splash", "cinder": "fire", "spire": "crystal", "sky": "whoosh"}[g.land], -4, 0.7)
	# a place you are not ready for: first a warning, then it starts to kill you
	if g.lv > lv and not god:
		danger += dt; hud.warn = g
		if danger > 3.0 and hero.state != "down" and fmod(danger, 0.5) < dt: var me: Dictionary = hero.team[hero.now]; me.hp -= me.max * 0.035 * minf(3, danger / 4.0); tally.count(hero, hero.mid + Vector2(0, -34), me.max * 0.035, "hurt"); sfx.hit("hurt", -8); if me.hp <= 0: hero.safe = 0; hero.state = "free"; hero.hurt(1, x, g.elem if g.elem != "" else "fire")
	else: danger = maxf(0, danger - dt * 3); if danger <= 0: hud.warn = {}
	# fires: rest, and this is where you will wake
	var c = world.near_camp(x)
	if c != 99999 and trial < 0 and boss == null and horde == null:
		if c not in Save.run.fires: Save.run.fires.append(c); Save.write(); hud.note("This fire is on your map now")
		if Save.run.camp != c: Save.run.camp = c; Save.write(); hud.note("You will wake at this fire"); sfx.hit("ready", -4)
	var door = world.altars.filter(func(a): return not a.braid and absf(a.x - x) < 40)
	hud.near = "camp" if c != 99999 else "hall" if door.size() and boss == null and trial < 0 else "shrine" if absf(x - World.SHRINE) < 60 and trial < 0 and not Save.run.stone else "gate" if minf(absf(x - World.GATE), absf(x - World.PERCH)) < 34 and boss == null else ""
	if horde != null: hud.near = ""
	if hud.near == "gate" and input.get("use", false): go_to(World.PERCH if x < World.X1 else World.GATE); return
	if hud.near == "hall" and input.get("use", false):
		if int(door[0].x) in Save.run.open: enter_hall(int(door[0].x))
		else: call_up(shrine_at(door[0].x))
		return
	if hud.near == "camp" and input.get("use", false): rest(c); return
	if hud.near == "shrine" and input.get("use", false):
		if lv >= 5: _trial()
		else: hud.note("The stone is silent. Come back at level 5"); sfx.hit("select", 0, 0.6)
	if trial >= 0: _trial_step(); return
	if boss != null and boss.state == "dead":
		if boss.kind == "warden": _won()
		else: _tamed()
		return
	if horde != null: _crowded(get_process_delta_time()); return
	_hunting(x)
	if boss == null and _lair(x, lv): return
	if boss == null and trial < 0 and _waiting(x): return
	if boss == null and x > World.THRONE - 260 and x < World.X1 and not Save.run.won and lv >= 12:
		left = World.THRONE - 440; right = World.X1 - 40; for f in foes: f.queue_free()
		foes.clear(); boss = spawn("warden", "fire", World.THRONE + 60, 14); sfx.hit("roar"); sfx.music("boss"); hud.banner("THE WARDEN", "It kept the balance, until it began to wear it", "fire"); return
	if boss != null: return
	# what lives here: a few at a time, always from beyond the edge of sight, never beside a fire
	for f in foes.duplicate(): if absf(f.position.x - x) > 900: foes.erase(f); f.queue_free()
	spawn_t -= dt
	if spawn_t > 0 or opts.has("calm"): return
	spawn_t = 0.45; var level = world.foe_level(x); var many := 5 + (1 if level > 2 else 0) + (2 if level > 5 else 0) + (1 if level > 9 else 0) + (1 if cos(day * TAU) > 0.4 else 0)
	if foes.filter(func(f): return f.state != "dead").size() >= many: return
	var side := 1.0 if randf() < (0.75 if hero.spr.face > 0 else 0.25) else -1.0; var at = x + side * randf_range(390, 560)
	if at < left + 60 or at > right - 60 or at > World.THRONE - 500 and at < World.X1 or World.LAIRS.keys().any(func(k): return absf(World.LAIRS[k][0] - at) < 300 and k not in Save.run.beasts) or world.near_camp(at, 260) != 99999 or absf(at - World.SHRINE) < 460: return
	var e: String = world.region(at).elem; if e == "" or randf() < 0.3: e = Elements.BASE.pick_random()
	var foes_here := foes.filter(func(f): return f.kind == "brute" and f.state != "dead").size(); var r := randf(); spawn("reaver" if level > 2 and randf() < 0.07 and not foes.any(func(f): return f.kind == "reaver" and f.state != "dead") else "brute" if r < 0.07 + level * 0.012 and foes_here < 2 and level > 1 else _who(level) if at < World.X1 else ["moth", "moth", "drifter", "drifter", "spitter", "imp", "shell"].pick_random(), e, at, maxi(1, world.foe_level(at) + randi_range(-1, 1))); if foes[-1].kind not in ["brute", "reaver"]: foes[-1].thin(Horde.MOB_OUT)
	elif foes[-1].kind == "reaver": tip_guard()
	if Save.run.heat >= Spoils.BOLD and randf() < 0.12 + 0.1 * Save.run.heat and not foes.any(func(f): return f.bold and f.state != "dead"): foes[-1].embolden(); sfx.hit("warn", -2, 0.7)

# ------------------------------------------------------------------ the loop (rules in Spoils)
## Sit down. What you carried is safe, and out of your hands; everyone is well again; and the world has moved on a little.
func rest(c: int) -> void:
	var got := Spoils.all(Save.run.carry); for e in Save.run.carry: Save.run.bank[e] += Save.run.carry[e]; Save.run.carry[e] = 0
	if got > 0 or Save.run.heat > 0.3: Save.run.turn += 1
	Save.run.heat = 0.0; Save.run.camp = c; hero.team.map(func(m): m.down = false); _heal_all(); refresh(); for f in foes: f.queue_free()
	foes = []; quarry = null; shots = []; hero.vel = Vector2.ZERO; hero.state = "free"; spawn_t = 2.0; Save.write(); sfx.hit("ready", 0, 0.8); if got > 0: sfx.hit("win", -4, 1.1)
	glow.burst(Vector2(c, world.ground(c) - 20), hero.kit.elem, 40, 200, 90, 4, 0.9); blaze(Vector2(c, world.ground(c) - 20), hero.kit.elem, 1.6); hud.rested = got; mode = "fire"; hud.enter("fire")
func gather_spoil(e: String, n: int) -> void:
	if not tips.has("spoil") and Spoils.all(Save.run.bank) == 0: tip("spoil"); hud.note("Carrying %s makes you stronger. Rest at a fire to keep them" % Spoils.called(e, 2) if trip == null else "%s make you stronger now, and pay for the Hearth later" % Spoils.called(e, 2))
	Save.run.carry[e] += n; hud.gained = 1.0; sfx.hit("pick", -9, 1.2 + 0.02 * (Save.run.carry[e] % 12)); glow.burst(hero.mid, e, 4, 70, 20, 3, 0.35)
	var H: Dictionary = Save.run.hunt; if H.size() and H.kind == "seek" and H.pays == e: H.have += n; if H.have >= H.n: _hunted()
## One of the great ones, broken open. The world waits while it is held up.
func found(e: String) -> void:
	glow.shapes = []; grove.shapes = []; tally.list = []; for c in calls: if not c.stays(): c.t = maxf(c.t, Call.LIFE[c.kind] - 0.1)
	refresh(); var me: Dictionary = hero.team[hero.now]; me.hp = me.max; Save.write(); sfx.hit("treasure", 5); sfx.hit("crystal", 0, 0.7); stop(0.16); shake(12); flash(0.5, Elements.color(e, 3)); lens.shock(4); lens.wave(hero.mid, 300, 9, 0.8); blaze(hero.mid, e, 2.4); hush = 1.5; dusk = 2.0; hero.safe = maxf(hero.safe, 2.6); hero.vel = Vector2.ZERO
	later(0.02, func(): if hero.state != "change": hero._do({"move": "victory", "len": 1.3, "at": 2.0}, "attack"))
	hud.prize = {"b": {"gift": Spoils.GREAT[e], "name": "", "gives": "+%d health and +%d%% strength, for good" % [int(Spoils.LIFE), int(round(Spoils.MIGHT * 100))], "elem": e, "more": "%d of %d found" % [Save.run.finds[e].size(), Spoils.HEARTS] if Save.run.finds[e].size() not in Arms.NEEDS.slice(1) else "%s will hear you now. Try for it at a fire" % Arms.ALL[hero.id][Arms.NEEDS.find(Save.run.finds[e].size())].name}, "t": 0.0}
func tempered(does: String) -> bool: return trip.has(does) if trip != null else Spoils.has(does, hero.kit.elem, Save.run.tempers)
## How much of it: a gift says so itself; out in the world it is always the same.
func temper_(does: String, plain: float) -> float: return trip.much(does) if trip != null else plain
func buy(id: String) -> bool:
	var e: String = Spoils.TEMPERS[id].elem; var cost := Spoils.price(e, Save.run.tempers); if id in Save.run.tempers or Save.run.bank[e] < cost: sfx.hit("select", 0, 0.6); return false
	Save.run.bank[e] -= cost; Save.run.tempers.append(id); sfx.hit("transform", -4, 1.3); Save.write(); return true

## The crowd you are in the middle of (rules in Horde), and the shrine whose door it keeps.
var horde: Horde = null
func shrine_at(x: float) -> Dictionary:
	for d in Puzzle.HALLS: if absf(d.at - x) < 60: return d
	return {}
func call_up(d: Dictionary) -> void:
	for f in foes: f.queue_free()
	foes = []; shots = []; patches = []; quarry = null; horde = Horde.new().begin(self, d); left = maxf(left, d.at - Horde.WIDE); right = minf(right, d.at + Horde.WIDE); sfx.hit("roar", 2, 0.8); sfx.hit("gate", 2, 0.6); sfx.music("boss"); shake(12); lens.shock(2); lens.wave(Vector2(d.at, world.ground(d.at) - 40), 300, 9, 0.8); blaze(hero.mid, d.elem, 1.8); hud.banner("%d ARE COMING" % Horde.size(horde.level, horde.depth), "Every one you kill brings your great art back sooner", d.elem)
func _crowded(dt: float) -> void:
	hud.near = ""; horde.tick(dt); if not horde.done: return
	var o := horde; horde = null; _open(); spawn_t = 4.0; o.queue_free(); sfx.music("field"); stats.hordes = stats.get("hordes", 0) + 1; if opts.has("log"): print("HORDE ", o.name_, " by ", hero.id, " level ", Save.run.level, " in ", int(o.t), "s")
	if int(o.at) not in Save.run.open: Save.run.open.append(int(o.at))
	sfx.hit("win", 2); shake(12); lens.shock(3); flash(0.4, Elements.color(o.elem, 2)); heal(0.4); var p := Vector2(o.at, world.ground(o.at) - 40); glow.burst(p, o.elem, 60, 320, 90, 5, 1.0); blaze(p, o.elem, 2.0); spoils.scatter(p, hero.kit.elem, int(round(Horde.pay(o.level, o.depth) * Spoils.times(Save.run.heat)))); hud.shout("THE SHRINE OPENS", o.elem); Save.write()
## Kills close together, and what they are called.
var streak := 0
var streak_t := 0.0
func _count_kill(f: Foe) -> void:
	streak = streak + 1 if streak_t > 0 else 1; streak_t = Horde.STREAK; if horde != null: horde.fell(f)
	var arts: Dictionary = hero.team[hero.now].arts; for k in Horde.BACK: var was: float = arts[k]; arts[k] = maxf(0, arts[k] - Horde.BACK[k] * (1.5 if hero.form > 0 else 1.0)); if k == "great" and was > 0 and arts[k] <= 0 and mods.great > 0: sfx.hit("ready", -2, 1.3); glow.ring(hero.mid, 40, hero.elem, 0.35)
	hero.team[hero.now].cd = maxf(0, hero.team[hero.now].cd - 0.4)
	if Horde.CRIES.has(streak): hud.shout(Horde.CRIES[streak], hero.elem); sfx.hit("win", -5, 0.9 + streak * 0.01); heal(0.08); shake(7)

## Fire tornadoes: wind on a burning foe, and it takes on a life of its own. {p, v, t, tick, dmg, elem}
var whirls := []
func _whirls(dt: float) -> void:
	for w in whirls.duplicate():
		w.t -= dt; w.tick -= dt; if w.t <= 0: whirls.erase(w); glow.burst(w.p + Vector2(0, -40), "fire", 40, 260, 70, 4, 0.7); continue
		var near_ := foes.filter(func(f): return not f.nap and f.state not in ["dead", "in"] and absf(f.position.x - w.p.x) < 150)
		if near_.size(): var goal := 0.0; for f in near_: goal += f.position.x / near_.size()
		w.p.x = clampf(w.p.x + w.v * dt, left + 20, right - 20); if w.p.x <= left + 21 or w.p.x >= right - 21: w.v = -w.v
		w.p.y = lerpf(w.p.y, floor_at(w.p.x, w.p.y - 8), 0.3)
		if randf() < dt * 30: var a := clock * 9; glow.bits.append([w.p.x + cos(a) * 34, w.p.y - randf_range(0, 110), -sin(a) * 260, -50.0, 0.4, 0.4, 3.0, "fire", 0.0, 0.0])
		for f in near_: if not f.cfg.has("boss") and not f.cfg.has("heavy"): f.vel.x += signf(w.p.x - f.position.x) * dt * 1500; if absf(f.position.x - w.p.x) < 44: f.vel.y = minf(f.vel.y, -120); f.ground = false
		if w.tick <= 0: w.tick = 0.26; for f in near_: if absf(f.position.x - w.p.x) < 58 and f.state != "dead": f.calm = 0.5; hurt(f, w.dmg, "fire", 0, false, w.p.x, true)
func whirl(p: Vector2, dmg: float) -> void:
	if whirls.size() >= 3: whirls[0].t = 0.0
	var y := floor_at(p.x, p.y); whirls.append({"p": Vector2(p.x, y), "v": 62.0 * hero.spr.face, "t": 2.6, "tick": 0.1, "dmg": dmg}); glow.great("twister", Vector2(p.x, y), 1, "fire", 0.66, 2.6); sfx.hit("gale", 2, 1.2); sfx.hit("wildfire", 0, 1.2)

var quarry: Foe = null
var brood := 0
## Something you have gone out for: it is there when you get there.
func _hunting(x: float) -> void:
	var H: Dictionary = Save.run.hunt; if H.is_empty() or H.kind == "seek" or boss != null or absf(H.at - x) > 420: return
	if quarry != null and (not is_instance_valid(quarry) or quarry not in foes): quarry = null
	if H.kind == "marked" and quarry == null: quarry = spawn(H.who, H.elem, H.at, int(H.lv) + 1); quarry.embolden(5.0 if H.who != "brute" else 2.6); quarry.name_ = H.name; sfx.hit("roar", -4, 1.3); hud.banner(H.name, "It has been expecting someone", H.elem)
	if H.kind == "nest":
		var live := foes.filter(func(f): return f.state != "dead" and f.name_ == "nest").size()
		while live < 3 and H.have + live < H.n: var f := spawn(_who(int(H.lv)), H.elem, H.at + randf_range(-120, 120), int(H.lv)); f.name_ = "nest"; live += 1
func _hunted() -> void:
	var H: Dictionary = Save.run.hunt; Save.run.hunt = {}; Save.run.hunted += 1; quarry = null; spoils.scatter(hero.mid + Vector2(0, -30), H.pays, int(H.pay)); gain(Spoils.xp(Save.run.level)); Save.write(); sfx.hit("win", 1); hud.prize = {"b": {"gift": "HUNT DONE", "name": "", "gives": "%d %s" % [H.pay, Spoils.called(H.pays, H.pay)], "elem": H.pays, "more": "Bring them to a fire, or see how far you can go"}, "t": 0.0}
## The parts of a heavy blow that somebody paid for.
var again_ := false
func _tempers(box: Rect2, dmg: float, e: String, push: float) -> void:
	var mark: String = Elements.MARK[e] if Elements.MARK[e] != "" else Elements.MARK[hero.kit.elem]; var f: float = hero.spr.face
	if tempered("patch"): patch(Vector2(struck[0].position.x, floor_at(struck[0].position.x, struck[0].position.y - 6)), mark, 34)
	if tempered("pull"): lens.wave(hero.mid, 150, -5, 0.4); for q in foes: if not q.nap and q.state not in ["dead", "in"] and not q.cfg.has("heavy") and absf(q.position.x - hero.position.x) < temper_("pull", 17) * 10: q.vel.x = signf(hero.position.x + f * 30 - q.position.x) * minf(420, absf(hero.position.x + f * 30 - q.position.x) * 5)
	if tempered("lift"): launch(320 * (1 + temper_("lift", 0) / 100))
	if tempered("echo") and not again_: later(0.2, func(): again_ = true; glow.stroke("over", hero.mid + Vector2(0, 2), hero.spr.face, e, clampf(box.size.x / 130.0, 0.6, 1.1), 0.28); strike(box, dmg * temper_("echo", 40) / 100, e, push * 0.5, true, hero.position.x); again_ = false)
var brushed := []
func _brush() -> void: # a dash with something in it
	if hero.state != "dash": brushed = []; return
	if not tempered("dash"): return
	for q in foes.duplicate(): if q not in brushed and not q.nap and q.state not in ["dead", "in"] and absf(q.position.x - hero.position.x) < 26 and absf(q.mid.y - hero.mid.y) < 60: brushed.append(q); hurt(q, temper_("dash", 9) * might(), hero.elem, 20, false, hero.position.x - hero.spr.face * 10); glow.burst(q.mid, hero.elem, 12, 160, 30, 3, 0.4)

# ------------------------------------------------------------------ the great ones, and getting about
var poked := false     ## someone hit it
var sleepers := {}      ## the beasts you can see lying there
func _lair(x: float, lv: int) -> bool:
	for k in World.LAIRS:
		var at: float = World.LAIRS[k][0]; var need: int = World.LAIRS[k][1]; var d := absf(x - at); var due: bool = k not in Save.run.beasts
		if due and d < 900 and not sleepers.has(k): var s := PixelSprite.new(); stage.add_child(s); s.z_index = 2; s.setup(k); s.hold("fall", 0.99); s.tick(0.0); s.position = Vector2(at, world.ground(at) + 2); s.modulate = Color(0.42, 0.42, 0.5); s.face = -1; s.scale.x = -1; sleepers[k] = s
		elif sleepers.has(k) and (d > 1000 or not due): sleepers[k].queue_free(); sleepers.erase(k)
		if not due: continue
		if sleepers.has(k): sleepers[k].scale.y = 1 + 0.012 * sin(clock * 1.5) # it is only asleep
		if d < 170 and lv < need: hud.asleep = {"name": Kit.BEASTS[k].name, "lv": need, "x": at}; return false
		if d < 170 and trial < 0 and not poked: hud.near = "beast"; hud.asleep = {}; hud.sleeper = Kit.BEASTS[k].name; if not input.get("use", false): return false # let it lie, or wake it: that is up to you
		if d < 170 and trial < 0:
			poked = false
			left = maxf(left, at - 330); right = minf(right, at + 330); for f in foes: f.queue_free()
			foes.clear(); shots = []; if sleepers.has(k): sleepers[k].queue_free(); sleepers.erase(k)
			var b = Beast.new(); b.z_index = 2; stage.add_child(b); b.setup(self, k, "", at, maxi(need, mini(lv, need + 4))); foes.append(b); boss = b; sfx.hit("roar", 3); sfx.music("boss"); hud.banner(b.cfg.name, b.cfg.line, b.elem); return true
	hud.asleep = {}; poked = false; return false

## The other heroes, by their fires.
var waiters := {}
func _waiting(x: float) -> bool:
	for k in Kit.RIVALS:
		var at: float = Kit.RIVALS[k].at; var d := absf(x - at); var due: bool = k != Save.run.hero and k not in Save.run.allies
		if due and d < 760 and not waiters.has(k): var s := PixelSprite.new(); stage.add_child(s); s.z_index = 1; s.setup(k); s.position = Vector2(at, world.ground(at)); waiters[k] = s
		elif waiters.has(k) and (d > 860 or not due): waiters[k].queue_free(); waiters.erase(k)
		if not waiters.has(k): continue
		waiters[k].face = 1 if x > at else -1; waiters[k].tick(get_process_delta_time())
		if d < 40: hud.near = "rival"; hud.rival = k; if input.get("use", false): challenge(k); return true
	return false

func _tamed() -> void:
	var k: String = boss.kind; var B: Dictionary = Kit.BEASTS[k]; boss = null; Save.run.beasts.append(k); _open(); refresh(); _heal_all(); hero.team.map(func(m): m.down = false); Save.write(); sfx.music("field"); sfx.hit("win", 2); shake(14); flash(0.4, Elements.color(B.elem, 2)); hud.prize = {"b": B, "t": 0.0}

## Through the door of a shrine, and out again.
var spoils: Spoils
var meadow := Meadow.new()
var stream := Stream.new()
var soil := Soil.new()
var hall: Hall = null
var trip: Trip = null    ## the run, when there is one (rules in Trip); without it this is the open world
func has(b: String) -> bool: return b in Save.run.boons and Puzzle.works(b, hero.kit.elem)
## Someone else takes over: whatever the last one had around them goes too. No element keeps another's gifts.
func leave_behind() -> void:
	warm = 0.0; hush = 0.0; hero.shield = 0.0
	for c in calls: if c.stays() and Elements.FAMILY.get(c.elem, c.elem) != hero.kit.elem: c.t = maxf(c.t, Call.LIFE[c.kind])
## Up in the leaves of a shrine, where nobody flies.
func calm() -> bool: return hall != null and not hall.duel and hall.stage_ == "puzzle" and hall.puz.kind == "climb"
func enter_hall(at: int) -> void:
	var d: Array = Puzzle.HALLS.filter(func(h): return h.at == at); if d.is_empty(): return
	_away(d[0].elem); hall = Hall.new().begin(self, d[0]); stage.add_child(hall); hero.position = Vector2(Hall.X + 92, 300); hero.spr.face = 1; hero.form = 0.0 if hero.form <= 0 else 0.001; _open(); left = Hall.X + 16; right = Hall.X + 624; hall.tick(0.0); _camera(0, true); hud.banner(d[0].name, d[0].hint, d[0].elem); hud.warn = {}; hud.asleep = {}; glow.burst(hero.mid, d[0].elem, 30, 220, 60, 4, 0.8)
func challenge(who: String) -> void:
	var R: Dictionary = Kit.RIVALS[who]; var e: String = Kit.HEROES[who].elem; _away(e); hall = Hall.new().begin(self, {"at": R.at, "elem": e, "kind": "duel", "who": who, "name": R.name, "hint": "", "boon": ""}); stage.add_child(hall); hero.position = Vector2(Hall.X + 180, 300); hero.spr.face = 1; _open(); hall.tick(0.0); _camera(0, true); hud.banner(R.name, R.line, e); hud.warn = {}; hud.asleep = {}
## The proving of a weapon: you are given it, and have to deserve it.
func prove(n: int) -> void:
	var id: String = hero.id; var e: String = hero.kit.elem; var A: Dictionary = Arms.ALL[id][n]; _away(e); _heal_all(); hall = Hall.new().begin(self, {"at": int(Save.run.camp), "elem": e, "kind": "proving", "arm": n, "name": A.name, "hint": "", "boon": ""}); stage.add_child(hall); hero.trying = n; hero.take_up(); hero.position = Vector2(Hall.X + 150, 300); hero.spr.face = 1; hero.form = 0.0 if hero.form <= 0 else 0.001; _open(); left = Hall.X + 16; right = Hall.X + 624; mode = "play"; hud.enter("play"); hall.tick(0.0); _camera(0, true); sfx.music("boss"); hud.banner(A.name.to_upper(), "It is only lent to you. Show it that you are worth keeping", e); hud.warn = {}; hud.asleep = {}
## And it stays.
func won_arm(n: int) -> void:
	if opts.has("log"): print("ARM ", hero.id, n, " level ", Save.run.level, " in ", int(hall.t), "s")
	var id: String = hero.id; var e: String = hero.kit.elem; var A: Dictionary = Arms.ALL[id][n]; if not Arms.mine(id, n, Save.run): Save.run.earned.append(id + str(n))
	if trip != null: # won once, and it is there at the start of every run after
		if not Save.meta.arms.has(id): Save.meta.arms[id] = []
		if not Arms.open_(id, n, Save.meta): Save.meta.arms[id].append(n)
		if n not in Save.run.trip.arms_won: Save.run.trip.arms_won.append(n)
		later(1.5, func(): hud.note("%s to change weapons" % ("E or Q" if not touch.on else "SWAP")))
	Save.run.arms[id] = n; hero.trying = 0; refresh(); _heal_all(); Save.write(); glow.shapes = []; grove.shapes = []; tally.list = []; sfx.music("field"); sfx.hit("treasure", 5, 0.9); sfx.hit("transform", 0, 1.2); stop(0.16); shake(14); flash(0.6, Elements.color(e, 3)); lens.shock(4); lens.wave(hero.mid, 340, 10, 0.9); blaze(hero.mid, e, 2.6); hush = 1.6; dusk = 2.4; hero.safe = 3.0; hero.vel = Vector2.ZERO; stats.arms = stats.get("arms", 0) + 1
	later(0.02, func(): if hero.state != "change": hero._do({"move": "victory", "len": 1.5, "at": 2.0}, "attack")); for i in [-3, -2, -1, 1, 2, 3]: later(absi(i) * 0.07, func(): grove.pillar(Vector2(hero.position.x + i * 46, 300), e, 0.7, 20))
	hud.prize = {"b": {"gift": A.name.to_upper(), "name": "", "gives": A.say, "elem": e, "more": "It is yours now. Change what you carry at any fire"}, "t": 0.0}
func leave_hall() -> void:
	hero.trying = 0; if trip != null: hall.back_to = float(Save.run.trip.at) - 46
	var x := hall.back_to; var e: String = hall.data.elem; hall.queue_free(); hall = null; world.extra = []; boss = null; spoils.stone = {}; sfx.music("field"); _away(e); hero.position = Vector2(x + 46, world.ground(x + 46)); _open(); here = world.region(x); _camera(0, true); glow.burst(hero.mid, e, 30, 220, 60, 4, 0.8)
	if trip != null: trip.out_of_hall()
## Nothing left of the last place.
func _empty() -> void:
	if horde != null: horde.queue_free(); horde = null
	if hall: hall.queue_free(); hall = null; world.extra = []
	boss = null; spoils.stone = {}; spoils.loose = []; todo = []; stream.position = Vector2.ZERO; sfx.music("field"); _away(hero.kit.elem); white = 0.0
func _away(e: String) -> void:
	sfx.hit("gate", 0, 0.8); flash(1.0, Elements.color(e, 0).darkened(0.5)); for f in foes + calls: f.queue_free()
	foes.clear(); calls = []; shots = []; pools = []; patches = []; warns = []; rollers = []; danger = 0; whirls = []; hero.locked = 0; hero.unseen = 0; hero.shield = 0; hero.vel = Vector2.ZERO; hero.state = "free"; hero.aloft = false; hero.sprint = false; hero.safe = 1.0; spawn_t = 2.0; glow.shapes = []; lit.shapes = []; tally.list = []

## From one place to another without walking: the wind does it, or a fire you have sat at.
func go_to(x: float) -> void:
	glow.pillar(hero.position, "wind", 0.8, 40); sfx.hit("whoosh", 4, 0.6); flash(1.0, Color("fff6e6")); for f in foes + calls: f.queue_free()
	foes.clear(); calls = []; shots = []; pools = []; patches = []; warns = []; danger = 0; hero.shield = 0; hero.position = Vector2(x, world.ground(x)); hero.vel = Vector2.ZERO; hero.state = "free"; hero.aloft = false; hero.sprint = false; hero.safe = 1.0; mode = "play"; hud.enter("play"); _open(); spawn_t = 1.5; here = {}; _camera(0, true); glow.pillar(hero.position, "wind", 0.9, 46); glow.burst(hero.mid, "wind", 40, 260, 80, 4, 0.9)

## Who turns up, by how far out you are: imps and moths at home, everything by the Hollow.
func _who(level: int) -> String:
	var L := {"imp": 5.0, "moth": 3.0, "spitter": 2.5, "toad": 0.0 if level < 2 else 2.5, "drifter": 0.0 if level < 3 else 2.2, "shell": 0.0 if level < 3 else 2.0}; var sum := 0.0
	for k in L: sum += L[k]
	var q := randf() * sum
	for k in L: q -= L[k]; if q <= 0: return k
	return "imp"

func spawn(kind: String, e: String, x: float, level: int) -> Foe:
	var f = Foe.new(); f.z_index = 2; stage.add_child(f); f.setup(self, kind, e, x, level); foes.append(f); return f

## The shrine's trial: three waves, one of each element, for whoever wants the Braided Stone.
func _trial() -> void:
	trial = 0; for f in foes: f.queue_free()
	foes.clear(); left = World.SHRINE - 330; right = World.SHRINE + 330; sfx.hit("gate"); sfx.music("boss"); hud.banner("THE TRIAL", "Stand against all three, alone", "water")
func _trial_step() -> void:
	if foes.any(func(f): return f.state != "dead"): return
	if trial >= 3:
		trial = -1; _open(); Save.run.stone = true; _braid(); _heal_all(); Save.write(); sfx.music("field"); sfx.hit("win", 2); flash(0.9, Color.WHITE); shake(10)
		for e in Elements.BASE: glow.burst(Vector2(World.SHRINE, world.ground(World.SHRINE) - 60), e, 40, 260, 60, 4, 1.2)
		hud.gift = {"t": 0.0}; mode = "paused"; hud.enter("gift"); return
	var e: String = Elements.BASE[trial]; trial += 1; hud.shout({"fire": "FIRE", "water": "WATER", "grass": "EARTH"}[e], e)
	for q in [["imp", -210], ["spitter", 230], ["imp", 190], ["brute", -250]].slice(0, 2 + trial): spawn(q[0], e, World.SHRINE + q[1], 5)

## What happened to you: {by, elem, left (of it), say, do, again}. The last screen tells you, so that next time it does not.
var fall := {}
func lose() -> void:
	if trip != null: hud.ending = {}
	fall = {"by": "", "elem": hero.kit.elem, "left": -1.0, "say": "", "do": "", "again": ""}; var near_: Array = foes.filter(func(f): return f.state != "dead"); near_.sort_custom(func(a, b): return absf(a.position.x - hero.position.x) < absf(b.position.x - hero.position.x))
	if boss != null and is_instance_valid(boss) and boss.state != "dead":
		fall.by = boss.cfg.get("name", "THE WARDEN"); fall.elem = boss.elem; fall.left = boss.hp / boss.top; if boss.tell.size() and boss.told < 4.0: fall.say = boss.tell.say; fall.do = boss.tell.do
		fall.again = "duel" if boss is Rival else "shrine" if hall != null else "lair" if boss is Beast else "throne"; fall.who = boss.kind
	elif hall != null and not hall.duel and near_.size(): fall.by = "THE SHRINE"; fall.elem = near_[0].elem; fall.again = "shrine"
	elif danger > 3.0: fall.by = "THE AIR HERE"; fall.say = "TOO SOON"; fall.do = "come back at level %d" % world.region(hero.position.x).lv
	elif near_.size(): fall.by = {"imp": "AN IMP", "spitter": "A SPITTER", "brute": "A BRUTE", "reaver": "A REAVER", "moth": "A MOTH", "drifter": "A DRIFTER", "toad": "A TOAD", "shell": "A TORTOISE"}.get(near_[0].kind, "THE ROAD"); fall.elem = near_[0].elem
	if fall.again == "shrine": fall.at = hall.data.at; if hall.data.kind == "proving": fall.again = "proving"; fall.arm = hall.data.arm
	hero.trying = 0
	if trip != null:
		hud.ending = trip.settle(false); Save.run.trip = {}; if horde != null: horde.queue_free(); horde = null
		if opts.has("log"): print("DIED room ", hud.ending.n, " to ", fall.by, " ", snappedf(fall.left, 0.01))
		Save.write(); mode = "dead"; hud.enter("dead"); hud.end_at = clock; slow = 0.3; sfx.hit("lose"); stats.falls += 1; return
	fall.dropped = {}; if Spoils.all(Save.run.carry) > 0: fall.dropped = Save.run.carry.duplicate(); Save.run.lost = {"x": clampf(hero.position.x if hall == null else hall.back_to, World.X0 + 40, World.SKY1 - 40), "purse": Save.run.carry.duplicate()}; for e in Save.run.carry: Save.run.carry[e] = 0
	Save.run.heat = 0.0; quarry = null; if horde != null: fall.again = "horde"; fall.at = int(horde.at); horde.queue_free(); horde = null
	if opts.has("log"): print("DIED to ", fall.by, " with ", snappedf(fall.left, 0.01), " left,", " ", fall.again, " level ", Save.run.level, " x ", int(hero.position.x), " stage ", hall.stage_ if hall != null else "-")
	Save.write(); mode = "dead"; hud.enter("dead"); hud.end_at = clock; slow = 0.3; sfx.hit("lose"); stats.falls += 1
## You wake where you last rested, or wherever you are told to. Nothing you earned is lost.
func _wake(at := INF) -> void:
	_clear(); hero.team.map(func(m): m.down = false); _heal_all(); hero.state = "free"; hero.vel = Vector2.ZERO; hero.form = 0; hero.surge = 0; hero.locked = 0; hero.unseen = 0; hero.spr.visible = true; hero.take_up(); var x: float = Save.run.camp + 26.0 if at == INF else at; hero.position = Vector2(x, world.ground(x)); hero.safe = 2; _open(); mode = "play"; hud.enter("play"); _camera(0, true); sfx.music("field")
## Straight back to whatever beat you.
func again() -> void:
	match fall.again:
		"duel": var who: String = fall.who; _wake(Kit.RIVALS[who].at + 40.0); challenge(who)
		"shrine": var a_: int = fall.at; _wake(a_ + 46.0); enter_hall(a_)
		"proving": var n_: int = fall.arm; _wake(); prove(n_)
		"horde": var a_: int = fall.at; _wake(a_ + 46.0); call_up(shrine_at(a_))
		"lair": _wake(World.LAIRS[fall.who][0] - 210.0)
		"throne": _wake(World.THRONE - 460.0)
		_: _wake()
func _won() -> void: boss = null; Save.run.won = true; _open(); Save.write(); mode = "won"; hud.enter("won"); hud.end_at = clock; sfx.hit("win", 2); sfx.music("field")

# ------------------------------------------------------------------ blows
func strike(box: Rect2, dmg: float, e: String, push: float, heavy: bool, from_x: float, extra := "") -> void:
	var n := 0; struck = []; var from_y = hero.mid.y
	for f in foes.duplicate():
		if f.nap or f.state in ["dead", "in"] or not box.intersects(Rect2(f.position.x - f.cfg.h * 0.26, f.position.y - f.cfg.h, f.cfg.h * 0.52, f.cfg.h)): continue
		n += 1
		if f.blocks(Vector2(from_x, from_y)): # it rings off the shell, unless the blow is a heavy one
			glow.impact(f.mid + Vector2(f.spr.face * 16, 0), Color("c8c4d0"), -1.0 * f.spr.face, false); glow.number(f.mid + Vector2(0, -24), "BLOCKED", Color("b8b4c4"), 12); sfx.hit("gate", -6, 1.7); f.vel.x += signf(f.position.x - from_x) * push * 0.5; scratch(f, dmg / might() * (0.5 if heavy else 0.1), e)
			if heavy and f.state != "dead": f.hold(0.9)
			continue
		struck.append(f); glow.impact(f.mid, e, signf(f.position.x - from_x), heavy); var ans := Elements.answers(e, f.elem) if f.coming_at_you() else ""
		if ans != "": answer(f, dmg, e, ans, from_x)
		else: hurt(f, dmg, e, push, heavy, from_x)
		if extra == "hold" and f.state != "dead": f.hold(1.8)
	for k in sleepers: if boss == null and absf(sleepers[k].position.x - hero.position.x) < 170 and box.grow(30).has_point(sleepers[k].position + Vector2(0, -30)): poked = true
	_answer_shots(box, dmg, e)
	spoils.struck(box, e)
	if n:
		if has("gleaning") and (run_n + n) / 12 > run_n / 12: var me: Dictionary = hero.team[hero.now]; me.hp = minf(me.max, me.hp + me.max * 0.06); glow.burst(hero.mid, "grass", 12, 90, 50, 3, 0.7); tally.count(hero, hero.mid + Vector2(0, -34), me.max * 0.06, "heal")
		run_n += n; run_t = 2.2; if hero.aloft: hero.fuel = minf(1, hero.fuel + 0.07)
		kick += Vector2(signf(hero.position.x - from_x) if absf(hero.position.x - from_x) > 1 else hero.spr.face, 0) * (5.0 if heavy else 1.6)
		if heavy and struck.size(): _tempers(box, dmg, e, push)
		stop(0.075 if heavy else 0.04); shake(6 if heavy else 2.5); sfx.hit("punch" if heavy else "foehit", 0 if heavy else -3)
	for p in patches.duplicate(): if box.has_point(p.p + Vector2(0, -4)): _touch(p, e)
	for p in world.wild: if p.t > 0 and box.has_point(p.p + Vector2(0, -4)): _touch(p, e)

## The instant a string ends: for three drawings the world drops away and only the blow is left.
## They came at you with one element and met another that makes something of it: it goes off in their own hands.
var answered := -9.0
func answer(f: Foe, dmg: float, e: String, r: String, from_x: float) -> void:
	f.answered = clock; stats.answers = stats.get("answers", 0) + 1; tip("answer"); if trip != null: trip.reacted(true)
	var p := f.mid; var loud := clock - answered > 0.5; answered = clock; var own := f.elem
	tally.say(p + Vector2(0, -f.cfg.h * 0.5 - 16), "TURNED", Elements.REACTION[r].color, 18); sfx.hit("gate", 2, 1.7); stop(0.1); shake(8); glow.burst(p, own, 20, 260, 40, 4, 0.5); glow.burst(p, e, 20, 260, 40, 4, 0.5); lens.wave(p, 110, 6, 0.35)
	f.ev = []; f.calm = 0.0; f.mark = ""; hurt(f, dmg * Elements.TURNED, e, 160, true, from_x); if f.state != "dead": f.hold(1.0 if not f.cfg.has("boss") else 1.6)
	if loud: react(r, p, dmg * 1.1, f)
func _answer_shots(box: Rect2, dmg: float, e: String) -> void:
	for s in shots:
		if s.mine or s.has("ghost") or not box.grow(12).has_point(s.p): continue
		var r := Elements.answers(e, s.elem); if r == "": continue
		var who: Foe = null; var d0 := 700.0; for q in foes: if not q.nap and q.state not in ["dead", "in"]: var d := q.mid.distance_to(s.p) * (0.4 if q == s.get("by") else 1.0); if d < d0: d0 = d; who = q
		for k in ["g", "burns", "pod", "last"]: s.erase(k)
		glow.burst(s.p, s.elem, 14, 240, 20, 4, 0.4); s.mine = true; s.elem = e; s.v = ((who.mid - s.p).normalized() if who != null else Vector2(hero.spr.face, 0)) * 520; s.dmg = maxf(dmg, 12 * might()) * Elements.TURNED; s.r = 14; s.push = 160; s.life = 1.4; s.answer = r
		stats.answers = stats.get("answers", 0) + 1; tally.say(s.p + Vector2(0, -22), "TURNED", Elements.REACTION[r].color, 16); sfx.hit("gate", 1, 1.9); stop(0.06); shake(4)
func impact(p: Vector2, e: String) -> void:
	if not Save.options.lens or hit_t < 2.6 or busy > 0.3 and clock - great_at > 2.2: return # never a flicker, and in a crowd only for a great art
	hit_t = 0; hit_p = p; hit_e = e; stop(0.13); kick += Vector2(hero.spr.face * 9, -3); sfx.hit("slam", -3, 1.2)

func _impact(real: float) -> void:
	var was := hit_t; hit_t += real; var on := hit_t < 0.135; panel.visible = on
	if on: panel.queue_redraw()
	if on or was < 0.135:
		var dark := hit_t >= 0.045 and hit_t < 0.09
		for s in [hero.spr] + foes.map(func(f): return f.spr): s.ink(Color(0, 0, 0, 0) if not on else Elements.color(hit_e, 3) if dark else Color("0c0810"))

## Send whoever was just struck up into the air.
func launch(v: float) -> void:
	for f in struck: if is_instance_valid(f) and f.state != "dead" and not f.cfg.has("heavy"): f.vel.y = -v; f.ground = false; if v > 200: f._go("hurt"); f.spr.play("hurt", 0.5)

## Rain and lightning: what she strikes, goes on to whoever is standing nearest in the wet.
func _wet_arc(f: Foe, d: float, e: String) -> void:
	var L := foes.filter(func(q): return q != f and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(f.mid) < 170); if L.is_empty(): return
	L.sort_custom(func(a, b): return a.mid.distance_to(f.mid) < b.mid.distance_to(f.mid)); glow.bolt(f.mid, L[0].mid, e); hurt(L[0], d * 0.4, e, 20, false, f.position.x, true)

## Where its figures go: clear of its head, so that they never cover it or you.
func _over(f: Foe) -> Vector2: return f.mid + Vector2(0, -f.cfg.h * 0.5 - 27) if not f.cfg.has("boss") else Vector2(f.position.x + (-70 if hero.position.x > f.position.x else 70), minf(f.position.y - f.cfg.h * 1.05 - 24, world.ground(f.position.x) - 130))
## One blow on one foe: the triangle, then whatever its mark makes of this element.
func hurt(f: Foe, dmg: float, e: String, push: float, heavy: bool, from_x: float, chained := false) -> void:
	if f.state == "dead": return
	var great: bool = f.cfg.has("boss"); var m := Elements.matchup(e, f.elem, great); var d := dmg * m * (Elements.REACT_GREAT if great and chained and m > 1 else 1.0) * (Kit.FORM_GREAT if great and hero.form > 0 else 1.0) * randf_range(0.92, 1.08) * (weather.here(hero.kit.elem) if not chained else 1.0)
	var r := Elements.reaction(f.mark, e) if not chained and f.calm <= 0 else ""
	var fed := not chained and Elements.feeds(f.mark, e); if fed: d *= Elements.FAN
	var crit: bool = not chained and (randf() < Kit.CRIT.chance + mods.crit or trip != null and trip.keen > 0); if crit and trip != null and trip.has("crit"): hero.team[hero.now].cd = maxf(0, hero.team[hero.now].cd - 1.0)
	if crit: d *= Kit.CRIT.times; stop(0.05); shake(5); sfx.hit("punch", 2, 1.35); glow.burst(f.mid, Color("ffd92e"), 14, 240, 30, 4, 0.5)
	if dev != null: d *= dev.C.hit
	if f.broken: d *= 1.5 if m <= 1 else 1.3
	var was_: String = f.mark; if trip != null: d *= trip.harder(f, e, heavy, chained)
	tally.count(f, _over(f), d, Tally.kind_of(maxf(m, 1.5) if fed else m, crit))
	glow.burst(f.mid, e, 9 if not heavy else 18, 150 if not heavy else 230, 20, 3, 0.4)
	if not chained: _fill(d / might() * 0.17 * (1.5 if trip == null and tempered("quick") else 1.0))
	if r != "": f.mark = ""; f.calm = 1.1
	elif f.mark == "" or f.mark == Elements.MARK[e]: if Elements.MARK[e] != "": f.mark = Elements.MARK[e]; f.mark_t = Elements.MARK_TIME[f.mark]
	f.take(d, push, heavy, from_x); if r != "": react(r, f.mid, dmg * (Elements.DEEPER if e in Elements.EVOLVED.values() else 1.0), f, 1.25 if e in Elements.EVOLVED.values() else 1.0)
	if not chained and hero.kin == "volt" and weather.kind in ["rain", "storm"] and weather.k > 0.5: _wet_arc(f, d, e)
	if trip != null: trip.landed(f, d, was_, heavy, chained)

func _fill(v: float) -> void: if hero.form <= 0 and mods.can_form > 0: var was = hero.surge; hero.surge = minf(100, was + v * (1 + mods.surge)); if was < 100 and hero.surge >= 100: sfx.hit("ready")

## Two elements meet at p. `on` is the foe it happened to, if any.
func react(r: String, p: Vector2, dmg: float, on: Foe = null, wide := 1.0) -> void:
	var R: Dictionary = Elements.REACTION[r]; var rad: float = R.radius * (1 + mods.wide) * wide; var power: float = maxf(12 * might(), dmg) * R.dmg * (1 + mods.react); stats.reactions += 1; sfx.hit({"firestorm": "wildfire", "flashover": "wildfire", "squall": "splash", "seedstorm": "bloom", "electrocute": "thunder", "plasma": "thunder", "thunderhead": "thunder", "eclipse": "thunder", "blackflame": "wildfire", "drowning": "splash", "blight": "roots"}.get(r, r), 1); if r in ["firestorm", "squall", "seedstorm"]: sfx.hit("gale", -3, 1.3)
	lens.wave(p, rad * 1.5, 5, 0.45); if r in ["steam", "wildfire", "firestorm", "flashover"]: heat.append([p + Vector2(0, -20), 1.4])
	shake(7); stop(0.09); if trip != null: trip.reacted(false)
	glow.number(p + Vector2(0, -34), R.title, R.color, 16); glow.ring(p, rad, R.color, 0.5); _fill(6); tip("react")
	if R.has("heal"): var me: Dictionary = hero.team[hero.now]; me.hp = minf(me.max, me.hp + R.heal); tally.count(hero, hero.mid + Vector2(0, -34), R.heal, "heal")
	match r:
		"steam": for i in 34: var a := randf() * TAU; var v := randf_range(30, 150); lit.bits.append([p.x, p.y, cos(a) * v, sin(a) * v - 30, 0.9, 0.9, randf_range(4, 9), Color("dfe8ea"), -40.0, 2.5])
		"wildfire": glow.burst(p, "fire", 60, 260, 60, 5, 0.8, -30); patch(Vector2(p.x, floor_at(p.x, p.y)), "burning", 46)
		"flashover": # it runs along the wind from one to the next
			glow.burst(p, "fire", 40, 320, 40, 5, 0.6, -30); glow.ring(p, 80, "fire", 0.4); var next_ := foes.filter(func(q): return q != on and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(p) < 300); next_.sort_custom(func(a, b): return a.mid.distance_to(p) < b.mid.distance_to(p))
			for i in mini(7, next_.size()): later(0.1 + i * 0.09, func():
				var q = next_[i]; if not is_instance_valid(q) or q.state == "dead": return
				glow.burst(q.mid, "fire", 20, 280, 40, 5, 0.5, -20); glow.ring(q.mid, 44, "fire", 0.3); sfx.hit("fire", -1, 0.8 + i * 0.1); shake(5); hurt(q, power * 0.8, "fire", 120, true, p.x, true))
		"firestorm", "squall", "seedstorm": # the wind takes it and does not give it back
			var e_: String = {"firestorm": "fire", "squall": "water", "seedstorm": "grass"}[r]; for i in 3: later(i * 0.05, func(): glow.stroke("turn", p + Vector2(0, 22 - i * 30), 1 if i % 2 else -1, "wind", minf(1.0, wide) * (0.62 + i * 0.13), 0.32));
			if r == "firestorm": whirl(p, power * 0.45)
			for i in 16: var a := TAU * i / 16; glow.jet(p, Vector2(cos(a), sin(a) * 0.5 - 0.2), e_, 3, 330, 0.2, 0 if e_ == "fire" else 160)
		"electrocute", "eclipse": # from one to the next, as far as it can
			var from := p; var E_: String = R.elem; var L_ := foes.filter(func(q): return q != on and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(p) < rad * 1.3); L_.sort_custom(func(a, b): return a.mid.distance_to(p) < b.mid.distance_to(p)); for q in L_.slice(0, 7): glow.bolt(from, q.mid, E_, 0.3); from = q.mid
		"plasma": glow.burst(p, "volt", 40, 330, 40, 5, 0.5); glow.burst(p, "fire", 30, 240, 40, 5, 0.6, -30); glow.ring(p, rad, "volt", 0.3); for i in 5: var a := TAU * i / 5 + randf(); glow.bolt(p, p + Vector2(cos(a), sin(a) * 0.6) * rad, "volt", 0.24)
		"thunderhead": for i in 5: var x := p.x + (i - 2) * rad * 0.4; later(i * 0.06, func(): glow.bolt(Vector2(x + randf_range(-30, 30), p.y - 320), Vector2(x, floor_at(x, p.y)), "volt", 0.26))
		"blackflame": glow.burst(p, "dark", 50, 280, 60, 5, 0.8, -30); glow.burst(p, "fire", 16, 200, 40, 3, 0.6, -40); patch(Vector2(p.x, floor_at(p.x, p.y)), "cursed", 46)
		"drowning": lens.wave(p, rad * 1.6, -7, 0.5); glow.burst(p, "dark", 40, 220, 30, 5, 0.8); for q in foes: if q != on and q.state not in ["dead", "in"] and not q.cfg.has("heavy") and absf(q.position.x - p.x) < rad * 1.4: q.vel.x = (p.x - q.position.x) * 3.4
		"blight": for i in 9: var x := p.x + (i - 4) * rad / 4.5; glow.spikes(Vector2(x, floor_at(x, p.y)), "dark", randf_range(26, 52), 1.3)
		"bloom": for i in 9: var x := p.x + (i - 4) * rad / 4.5; glow.spikes(Vector2(x, floor_at(x, p.y)), "grass", randf_range(26, 52), 1.3)
	for f in foes.duplicate():
		if f.nap or f.state in ["dead", "in"] or f.mid.distance_to(p) > rad + f.cfg.h * 0.3: continue
		if R.has("spread"): f.mark = R.spread; f.mark_t = 4.0
		if R.has("stun"): f.hold(R.stun)
		if R.has("lift") and not f.cfg.has("heavy"): f.vel.y = -R.lift; f.ground = false
		if R.has("hold"): f.hold(R.hold); f.mark = "rooted"; f.mark_t = 2.5
		f.calm = 1.1; hurt(f, power, R.elem if R.has("elem") else {"steam": "water", "wildfire": "fire", "bloom": "grass", "firestorm": "fire", "flashover": "fire", "squall": "water", "seedstorm": "grass"}[r], 90, true, p.x, true)

func scratch(f: Foe, d: float, e: String) -> void:
	d *= might(); f.hp -= d; f.bar = 2; tally.count(f, _over(f), d, "weak")
	if f.hp <= 0: f.die(1)

func slain(f: Foe) -> void:
	if trip != null: trip.killed(f, f.last_)
	if opts.has("log") and f.cfg.has("boss"): print("FELL ", f.kind, " by ", hero.id, " level ", Save.run.level, " in ", int(clock - f.born), "s")
	if has("afterglow"): warm = 5.0
	_count_kill(f); Save.run.kills += 1; stop(0.08 if not f.mob else 0.03); shake(5 if not f.mob else 3); _fill(4); var xp := int(f.cfg.xp * (1 + (f.level - 1) * 0.3)); gain(xp); if trip == null: tally.count("xp", hero.mid + Vector2(0, -66), xp, "xp")
	Save.run.heat = minf(Spoils.HEAT_TOP, Save.run.heat + Spoils.HEAT_KILL); var spoil: int = Spoils.worth(f.kind, Save.run.heat, f.bold); if spoil > 0 and (hall == null or not hall.duel) and trial < 0 and (not f.mob or randf() < (0.16 if horde != null or hall != null else 0.4)): spoils.scatter(f.mid, hero.kit.elem, spoil)
	if tempered("leech"): var me_: Dictionary = hero.team[hero.now]; me_.hp = minf(me_.max, me_.hp + me_.max * temper_("leech", 4) / 100); glow.burst(hero.mid, hero.kit.elem, 6, 60, 30, 3, 0.5)
	if tempered("burst"): var at := f.mid; later(0.1, func(): sfx.hit("wildfire" if hero.kin == "fire" else "gust", -4, 1.3); glow.stroke("turn", at + Vector2(0, 8), 1, hero.elem, 0.72, 0.28); glow.burst(at, hero.elem, 20, 260, 30, 4, 0.5); for q in foes.duplicate(): if q != f and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(at) < 84: hurt(q, 13 * might() * temper_("burst", 100) / 100, hero.elem, 120, false, at.x, true))
	var H: Dictionary = Save.run.hunt; if H.size() and (H.kind == "marked" and f == quarry or H.kind == "nest" and f.name_ == "nest"): H.have += 1; if H.have >= H.n: _hunted()
	if mods.feed > 0: var me: Dictionary = hero.team[hero.now]; me.hp = minf(me.max, me.hp + mods.feed)
func may_attack(f: Foe) -> bool: return mode == "play" and foes.filter(func(q): return q != f and q.state in ["wind", "strike"]).size() < (2 if f.level < 7 else 3) + (2 if horde != null else 0)

# ------------------------------------------------------------------ things in the air and on the ground
func shoot(s: Dictionary) -> void: s.trail = 0.0; shots.append(s)
func _shots(dt: float) -> void:
	for s in shots.duplicate():
		s.life -= dt; s.v.y += s.get("g", 0.0) * dt; s.p += s.v * dt; s.trail -= dt
		if s.trail <= 0: s.trail = 0.025; glow.jet(s.p, -s.v.normalized(), s.elem, 1, 40, 0.5, 0)
		var gone: bool = s.life <= 0 or s.p.y > world.ground(s.p.x) + 2 and not s.has("disc")
		if s.has("ghost"): pass # only for the look of it
		elif not s.mine and hero.guarding() and (s.p.x - hero.position.x) * hero.spr.face > -6 and absf(s.p.x - hero.position.x) < Kit.BLOCK.far and s.p.y > hero.position.y - hero.kit.tall - 34 and s.p.y < hero.position.y + 12: hero.turn_back(s); gone = false
		elif s.has("pierce"):
			for f in foes.duplicate(): if not f.nap and f.state not in ["dead", "in"] and not s.pierce.has(f) and Rect2(f.position.x - f.cfg.h * 0.26, f.position.y - f.cfg.h, f.cfg.h * 0.52, f.cfg.h).grow(s.r).has_point(s.p): s.pierce[f] = 1; hero.passed(s, f); glow.impact(f.mid, s.elem, signf(s.v.x), true); sfx.hit("foehit", 0, 1.3); hurt(f, s.dmg, s.elem, s.push, true, s.p.x - s.v.x)
		elif s.has("disc"): # out, round, and home to the hand
			s.age += dt; gone = s.life <= 0; if s.age > 0.3: s.v = s.v.lerp((hero.mid - s.p).normalized() * 560, 1 - exp(-9 * dt)); if s.p.distance_to(hero.mid) < 22: gone = true
			for f in foes.duplicate(): if not f.nap and f.state not in ["dead", "in"] and clock - s.cut.get(f, -9.0) > 0.35 and Rect2(f.position.x - f.cfg.h * 0.26, f.position.y - f.cfg.h, f.cfg.h * 0.52, f.cfg.h).grow(s.r).has_point(s.p): s.cut[f] = clock; glow.impact(f.mid, s.elem, signf(s.v.x), false); sfx.hit("foehit", -6, 1.4); run_n += 1; run_t = 2.2; hurt(f, s.dmg, s.elem, s.push, false, s.p.x - s.v.x)
		elif s.mine:
			for f in foes:
				if f.nap or f.state in ["dead", "in"] or absf(f.position.x - s.p.x) >= f.cfg.h * 0.26 + s.r or s.p.y <= f.position.y - f.cfg.h or s.p.y >= f.position.y + 6: continue
				strike(Rect2(s.p.x - 12, s.p.y - 10, 24, 20), s.dmg, s.elem, s.push, false, s.p.x - s.v.x); gone = true; if s.has("answer"): react(s.answer, s.p, s.dmg * 0.7, struck[0] if struck.size() else null)
				if s.get("last", false) and struck.size(): impact(struck[0].mid, s.elem) # the seeds that end a string
				break
		elif Rect2(hero.position.x - 9, hero.position.y - hero.kit.tall, 18, hero.kit.tall).has_point(s.p): hero.hurt(s.dmg, s.p.x - s.v.x, s.elem); gone = hero.state != "dash"
		if gone and s.has("burns"): glow.pillar(Vector2(s.p.x, floor_at(s.p.x, s.p.y - 8)), s.elem, 0.4, 16); shake(3); sfx.hit("fire", -4, 0.8); if absf(hero.position.x - s.p.x) < 26 and hero.position.y > s.p.y - 40: hero.hurt(s.dmg * 0.7, s.p.x, s.elem)
		if gone and s.mine and s.get("turned", "") == "fire": glow.pillar(Vector2(s.p.x, floor_at(s.p.x, s.p.y - 8)), s.elem, 0.4, 16); glow.burst(s.p, s.elem, 30, 260, 40, 5, 0.6); shake(6); sfx.hit("wildfire", -2, 1.2); strike(Rect2(s.p.x - 58, s.p.y - 58, 116, 100), s.dmg * 0.7, s.elem, 160, true, s.p.x)
		if gone and s.mine and s.get("turned", "") == "grass": for i in 3: glow.spikes(Vector2(s.p.x + (i - 1) * 14, floor_at(s.p.x, s.p.y - 8)), s.elem, 34, 1.0, 7); for f in struck: if is_instance_valid(f) and f.state != "dead": f.hold(1.6)
		if gone and s.has("pod"): # it comes up where it came down
			sfx.hit("roots", -5, 1.2); var gy := floor_at(s.p.x, s.p.y - 8); for i in range(-1, 2): glow.spikes(Vector2(s.p.x + i * 14, gy), "grass", 40 - absi(i) * 10, 0.8, 8)
			strike(Rect2(s.p.x - 30, s.p.y - 40, 60, 46), s.dmg * 0.8, s.elem, 50, true, s.p.x); launch(220); patch(Vector2(s.p.x, gy), "rooted", 26)
		if gone: shots.erase(s); glow.burst(s.p, s.elem, 10, 110, 20, 3, 0.35)

## Whirlpools: whatever is near goes round, and in, and under.
func _pools(dt: float) -> void:
	for q in pools.duplicate():
		q.t -= dt; q.tick -= dt; if q.t <= 0: pools.erase(q); glow.burst(q.p, q.elem, 30, 200, 60, 4, 0.6); continue
		for i in 2: var a := randf() * TAU; var r := randf_range(30, 78); glow.bits.append([q.p.x + cos(a) * r, q.p.y - 4 + sin(a) * r * 0.2, -sin(a) * 150 - cos(a) * 60, cos(a) * 26, 0.4, 0.4, 3.0, q.elem, 0.0, 0.0])
		var hit: bool = q.tick <= 0; if hit: q.tick = 0.4; glow.ring(q.p + Vector2(0, -4), 80, q.elem, 0.4, 0.2)
		for f in foes.duplicate():
			if f.nap or f.state in ["dead", "in"] or absf(f.position.x - q.p.x) > 120 or absf(f.position.y - q.p.y) > 150: continue
			if not f.cfg.has("boss"): f.position.x = move_toward(f.position.x, q.p.x, dt * (95 if not f.cfg.has("heavy") else 40)); if f.cfg.has("fly"): f.position.y = move_toward(f.position.y, q.p.y - 24, dt * 80)
			if hit: hurt(f, q.dmg * might() * (1 + mods.power), q.elem, 0, false, q.p.x)

## Ground that will not forget what stood on it: scorched, flooded or grown wild. It reacts like any
## other marked ground, but it also hurts, drags or holds, and the wild kind heals you.
func scar(p: Vector2, e: String, r: float, secs := 9.0) -> void:
	p.y = floor_at(p.x, p.y - 4); for q in patches: if q.get("deep", "") == e and absf(q.p.x - p.x) < (q.r + r) * 0.6 and absf(q.p.y - p.y) < 14: q.t = maxf(q.t, secs); q.r = maxf(q.r, minf(120, absf(q.p.x - p.x) + r)); return
	patches.append({"p": p, "kind": Elements.MARK[e], "r": r, "t": secs, "tick": 0.0, "deep": e}); if patches.size() > 14: patches.pop_front()

const OF := {"burning": "fire", "wet": "water", "rooted": "grass", "swept": "wind", "shocked": "volt", "cursed": "dark"}
static func of_(kind: String) -> String: return OF.get(kind, "fire")
func patch(p: Vector2, kind: String, r: float) -> void:
	for q in patches.duplicate(): if absf(q.p.x - p.x) < (q.r + r) * 0.7 and absf(q.p.y - p.y) < 20 and q.kind != kind: _touch(q, of_(kind)); if kind != "burning" or q.kind == "wet": return
	patches.append({"p": p, "kind": kind, "r": r, "t": 5.0, "tick": 0.0}); if patches.size() > 10: patches.pop_front()

## The ground a sprint has passed over carries its element for a moment.
func trail(p: Vector2, kind: String) -> void:
	for q in patches: if q.kind == kind and absf(q.p.x - p.x) < 60 and absf(q.p.y - p.y) < 20: q.t = maxf(q.t, 1.6); return
	patch(p, kind, 26); if patches.size() and patches[-1].p == p: patches[-1].t = 1.8

## An element reaches a patch of ground: grass takes fire, fire meets water. The land's own patches grow back.
func _touch(p: Dictionary, e: String) -> void:
	var r := Elements.reaction(p.kind, e); if r == "" or p.t <= 0: return
	if p.has("wild"): p.t = -20.0
	elif patches.has(p): patches.erase(p)
	else: return
	react(r, p.p + Vector2(0, -12), 10.0)

func _patches(dt: float) -> void:
	for p in world.wild: if p.t <= 0: p.t += dt; if p.t > 0: p.t = 9.0
	var near = world.wild.filter(func(p): return p.t > 0 and absf(p.p.x - hero.position.x) < 420)
	for p in patches + near:
		if not p.has("wild"): p.t -= dt; if p.t <= 0: patches.erase(p); continue
		p.tick -= dt
		if p.kind == "burning":
			if randf() < dt * (40 if not p.has("wild") else 22): glow.jet(p.p + Vector2(randf_range(-p.r, p.r), 0), Vector2(0, -1), p.get("deep", "fire"), 1, 90, 0.3, -60)
		elif randf() < dt * 6: glow.burst(p.p + Vector2(randf_range(-p.r, p.r), -2), p.get("deep", of_(p.kind)), 1, 16, 16, 2, 0.6, 20)
		if p.tick > 0: continue
		p.tick = 0.5
		if p.get("deep", "") == "elder" and hero.kit.elem == "grass" and absf(hero.position.x - p.p.x) < p.r: var me: Dictionary = hero.team[hero.now]; me.hp = minf(me.max, me.hp + me.max * 0.01)
		for f in foes: if not f.nap and f.state not in ["dead", "in"] and absf(f.position.x - p.p.x) < p.r and absf(f.position.y - p.p.y) < 20:
			if p.has("deep"):
				scratch(f, 6.0 if p.kind == "burning" else 3.5, p.deep); if f.state == "dead": continue
				if p.kind == "rooted": f.hold(0.35)
				elif p.kind == "wet": f.vel.x *= 0.3
				elif p.kind == "swept" and not f.cfg.has("heavy") and not f.cfg.has("boss"): f.vel.y = -210; f.ground = false
			elif p.kind in ["burning", "cursed", "shocked"] and not p.has("wild"): scratch(f, 3.0 * (1 + (trip.much("patch") / 100 if trip != null else 0.0)), of_(p.kind))
			elif trip != null and trip.has("patch") and not p.has("wild"): scratch(f, 2.0 * (1 + trip.much("patch") / 100), of_(p.kind))
			if f.state != "dead" and f.mark == "": f.mark = p.kind; f.mark_t = 3.5

func warn_at(x: float, r: float, secs: float, e: String, dmg: float) -> void: warns.append({"x": x, "r": r, "t": secs, "len": secs, "elem": e, "dmg": dmg})
func wave(p: Vector2, e: String, dmg: float) -> void: for s in [-1, 1]: rollers.append({"x": p.x + s * 40.0, "v": s * 230.0, "t": 1.6, "elem": e, "dmg": dmg, "n": 0.0, "hit": false})
func _rollers(dt: float) -> void:
	for w in warns.duplicate():
		w.t -= dt; if w.t > 0: continue
		var y = world.ground(w.x); warns.erase(w); glow.pillar(Vector2(w.x, y), w.elem, 0.45, w.r); glow.burst(Vector2(w.x, y), w.elem, 16, 160, 60); shake(3); sfx.hit("fire" if w.elem == "fire" else "splash" if w.elem == "water" else Sfx.VOICE.get(Elements.FAMILY.get(w.elem, ""), "roots"), -4)
		if absf(hero.position.x - w.x) < w.r: hero.hurt(w.dmg, w.x, w.elem)
	for w in rollers.duplicate():
		w.t -= dt; w.x += w.v * dt; w.n -= dt; if w.t <= 0 or w.x < left or w.x > right: rollers.erase(w); continue
		var y = world.ground(w.x)
		if w.n <= 0:
			w.n = 0.05 if not w.has("tall") else 0.09
			if w.has("tall"): glow.pillar(Vector2(w.x + w.v * 0.05, y), w.elem, 0.13, 11)
			else: glow.spikes(Vector2(w.x, y), w.elem, 28, 0.35, 8)
			glow.jet(Vector2(w.x, y), Vector2(0, -1), w.elem, 3, 90)
		if not w.hit and absf(hero.position.x - w.x) < 14 and hero.position.y > y - (22 if not w.has("tall") else 54): w.hit = true; hero.hurt(w.dmg, w.x, w.elem)

# ------------------------------------------------------------------ becoming the element
func begin_change(h: Hero) -> void:
	slow = 0.6; dusk = 1.6; sfx.hit("transform", 2); lens.wave(h.mid, 190, -7, 0.55); if not tips.has("form") and boss == null: hud.lore(h.kit)
	glow.change(h.position, h.kit.elem, Elements.EVOLVED[h.kit.elem], Hero.CHANGE); ticks = 0
var ticks := 0
## Everything near that is made of it goes to them: more of it, and faster, until they cannot hold any more.
func gather(h: Hero, u: float, dt: float) -> void:
	var e: String = h.kit.elem if u < 0.34 else Elements.EVOLVED[h.kit.elem]; var p := h.mid + Vector2(0, -8)
	if u < 0.8: for i in int(randf() + dt * (60 + 200 * u)): var a := randf() * TAU; var d := randf_range(90, 240); var o := Vector2(cos(a), sin(a) * 0.7) * d; var L := 0.42; glow.bits.append([p.x + o.x, p.y + o.y, -o.x / L * 1.05 - o.y * 0.8, -o.y / L * 1.05 + o.x * 0.8, L, L, randf_range(2, 5), e, 0.0, 0.0])
	if randf() < dt * 40 * u: var x := h.position.x + randf_range(-80, 80); lit.bits.append([x, float(world.ground(x)), 0.0, randf_range(-60, -20), 0.9, 0.9, randf_range(2, 4), Color("6b6a5e"), -60.0, 0.4]) # the ground lets go of what is loose
	var n := int(u * 7); if n > ticks: ticks = n; sfx.hit(Sfx.VOICE[h.kit.elem], -6 + n, 0.7 + n * 0.09); shake(1.5 + n); lens.wave(p, 220 - n * 14, -4 - n * 0.6, 0.35); blaze(p, e, 0.4 + n * 0.14)
	if u > 0.5: blaze(p, e, 0.7 + 0.3 * sin(clock * 30))
func end_change(h: Hero) -> void:
	flash(0.45, Elements.color(h.elem, 2)); shake(16); lens.shock(5); lens.wave(h.mid, 420, 12, 0.9); later(0.12, func(): lens.wave(h.mid, 300, 6, 0.8)); scar(h.position, h.elem, 80, 8.0); hit_t = 9.0; impact(h.mid, h.elem); blaze(h.mid, h.elem, 2.4); glow.burst(h.mid, h.elem, 60, 330, 60, 5, 1.0); for i in [-4, -3, -2, 2, 3, 4]: later(absi(i) * 0.05, func(): var x: float = h.position.x + i * 34; grove.pillar(Vector2(x, floor_at(x, h.position.y - 6)), h.elem, 0.45, 20 - absi(i) * 4))
	sfx.hit("roar", 2); strike(Rect2(h.position.x - 150, h.position.y - 130, 300, 140), 22 * might(), h.elem, 340, true, h.position.x); own_text(h.kit.form, h.elem)

# ------------------------------------------------------------------ testing
var perf := []
var perf_at := 0
func _perf() -> void: # how long our own work takes, over ten seconds of play
	if mode != "play": return
	var now_ := Time.get_ticks_usec(); if perf_at > 0: perf.append((now_ - perf_at) / 1000.0) # with --fixed-fps and no window, a frame takes exactly as long as its work
	perf_at = now_
	if perf.size() >= 600: perf.sort(); print("PERF work per frame: usual %.2f ms, worst 1%% %.2f ms, draws %d, texture memory %.1f MB, nodes %d" % [perf[300], perf[594], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)]); get_tree().quit()

## How evenly the hero and the land move across the screen at a sprint, in our pixels a frame.
var glides := []
var glide_at := Vector2.INF
func _glide() -> void:
	var on = hero.position + hero.spr.position - cam
	if glide_at != Vector2.INF: glides.append((on - glide_at).length())
	glide_at = on
	if glides.size() == 400: glides.sort(); print("GLIDE hero across the screen per frame: usual %.2f px, worst 1%% %.2f px" % [glides[200], glides[396]]); get_tree().quit()

func _shot() -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [opts.shots, shot_n]); shot_n += 1
	if shot_n >= int(opts.get("max", "20")): get_tree().quit()

## Up, along, striking all the way, about, hang there, and down: each hero's flight.
func _flight() -> void:
	for k in ["hold_jump", "hold_dash", "down"]: input[k] = false
	input.x = 0.0
	if mode != "play": return
	if tour_t == 0: for i in 3: var f = spawn(["moth", "drifter", "moth"][i], Elements.BASE[i], hero.position.x + 150 + i * 70, 4); f.rest = 99
	var t0 := tour_t; tour_t += get_process_delta_time(); var t := tour_t; var at := func(x: float) -> bool: return t0 < x and t >= x
	input.x = 0.0 if t < 0.4 or t > 6.0 and t < 7.6 or t > 9.4 else 1.0 if t < 3.6 or t > 7.6 else -1.0
	input.hold_dash = t > 0.5 and t < 8.8; input.dash = at.call(0.5); input.jump = at.call(0.95); input.hold_jump = t > 0.95 and t < 2.0 or t > 4.0 and t < 4.6 or t > 9.0
	input.attack = t > 1.7 and t < 3.4 and fmod(t, 0.16) < 0.02 or t > 6.2 and t < 7.4 and fmod(t, 0.16) < 0.02 or at.call(8.4); input.down = t > 8.3 and t < 8.6

## Every ability in turn, then the form and its string.
func _recital() -> void:
	input.hold_jump = false; input.hold_dash = false; input.x = 0.0
	if mode != "play": return
	if opts.has("titan") and hero.form <= 0 and tour_t == 0: mods.can_form = 1.0; hero.surge = 100; input.form = hero.state == "free"; return
	if tour_t == 0: for id in Trees.SHAPE: if not id in Save.run.learned[hero.kit.elem]: Save.run.learned[hero.kit.elem].append(id)
	if tour_t == 0: refresh(); for i in 3: spawn("brute", Elements.BASE[i], hero.position.x + 100 + i * 40, 6)
	if tour_t == 0 and float(opts.cast) > 1: tour_t = float(opts.cast) # straight to a later part of it
	var t0 := tour_t; tour_t += get_process_delta_time(); var t := tour_t; var at := func(x: float) -> bool: return t0 < x and t >= x
	input.down = t > 3.4 and t < 3.6; input.skill = at.call(1.2) or at.call(3.5) or at.call(5.6) or at.call(12.6); input.ally = at.call(2.3); input.jump = at.call(5.2)
	input.attack = t > 6.6 and t < 8.2 and fmod(t, 0.12) < 0.02 or t > 9.7 and t < 12.4 and fmod(t, 0.12) < 0.02
	if at.call(8.3): hero.surge = 100; input.form = true
	if at.call(13.6): spawn("brute", "fire", hero.position.x + 150, 6); spawn("moth", "grass", hero.position.x - 90, 6)
	input.great = at.call(0.3) or at.call(12.0)
	if t > 13.8 and t < 14.6: input.x = 1.0; input.hold_dash = true; input.dash = at.call(13.85); input.skill = at.call(14.5)
	if at.call(16.2): input.ally = true; input.down = true
	if t > 17.0 and t < 20.0: input.attack = fmod(t, 0.12) < 0.02

## Runs through the moves in order: sprint, leap, somersault, hard turn, blow out of a sprint.
var tour_t := 0.0
func _tour() -> void:
	input.hold_jump = false; input.hold_dash = false
	if mode != "play": return
	var t0 := tour_t; tour_t += get_process_delta_time(); var t := tour_t; var at := func(x: float) -> bool: return t0 < x and t >= x
	input.x = 0.0 if t < 0.5 or t > 9.3 else 1.0 if t < 5.2 or t > 7.4 else -1.0
	input.hold_dash = t > 1.5; input.dash = at.call(1.5); input.jump = at.call(2.9) or at.call(3.3) or at.call(6.3); input.hold_jump = t > 2.9 and t < 3.7 or t > 6.3 and t < 6.7
	input.attack = at.call(4.5) or at.call(7.0) or at.call(8.6)

## Plays the game roughly like a person: levels up where it is safe, learns, takes the trial, then the boss.
func _bot(dt: float) -> void:
	for k in PRESSES: input[k] = false
	input.x = 0.0; input.hold_guard = false; input.down = false; input.hold_jump = true; input.hold_dash = opts.has("rush") or absf(hero.vel.x) > 100 and fmod(clock, 7.0) < 5.0; bot_t -= dt
	if hall and not hall.busy():
		input.hold_dash = false; hall.play(dt); if opts.has("hall") and hall.stage_ == "over" and hall.won_t > 8.0: print("HALL %s %s solved in %.0f" % [opts.hall, Save.run.hero, hall.t]); get_tree().quit()
		return
	if opts.has("show"): _tour(); return
	if opts.has("zips"):
		input.x = 1.0; input.hold_dash = opts.has("on"); input.dash = fmod(clock, 1.0) < dt if not opts.has("nodash") else clock < 1.0; input.hold_jump = opts.has("fly")
		input.jump = opts.has("fly") and hero.ground and hero.sprint or opts.has("air") and fmod(clock + 0.25, 1.0) < dt
		if opts.has("shoot"): input.x = 0.0; input.dash = false; input.attack = true
		if opts.has("hop"): input.jump = hero.ground; input.hold_jump = true; input.attack = input.attack and not hero.ground
		if opts.has("charge"): input.x = 0.0; input.dash = false; input.attack = fmod(clock, 2.0) < dt; input.hold_attack = fmod(clock, 2.0) < 1.6
		if opts.has("titan") and hero.form <= 0: mods.can_form = 1.0; hero.surge = 100.0; input.attack = false; input.form = hero.state == "free"
		return
	if opts.has("cast"): _recital(); return
	if opts.has("weak") and hud.near == "beast": input.use = true
	if opts.has("titan"): hero.surge = 100.0; if mode == "play" and hero.form <= 0 and hero.state == "free" and hero.ground: input.form = true
	if opts.has("block"): # one of the hard ones, and nothing but the wall
		if mode != "play": return
		if foes.size() < 2: spawn("reaver", Elements.BASE[randi() % 3], hero.position.x + 190, 6); spawn("spitter", "grass", hero.position.x + 230, 5)
		var due_ := shots.any(func(q): return not q.mine and absf(q.p.x - hero.position.x) < 74) or foes.any(func(q): return q.state == "strike" and q.act == "script" and q.ev.size() and q.spr.t > q.ev[0][0] - 0.16 and absf(q.position.x - hero.position.x) < 130)
		input.hold_jump = false; input.hold_guard = due_ or hero.guarding() and hero.guard_t < 0.4; return
	if opts.has("great"): # a crowd, and the great art, over and over
		if mode != "play": return
		if foes.size() < 5: for i in 12: spawn(Horde.who(6, i / 12.0), Elements.BASE[i % 3], hero.position.x + (i - 3) * 26, int(opts.get("foe", "6"))).thin(Horde.MOB)
		if opts.has("mark"): for f in foes: if f.mark == "" and f.calm <= 0: f.mark = opts.mark; f.mark_t = 3.0
		if tour_t == 0: tour_t = clock
		if opts.has("turn"): input.x = signf(sin(clock * TAU / float(opts.turn))) if fmod(clock, float(opts.turn) / 2) < 0.12 else 0.0; if input.x != 0 and signf(input.x) != hero.spr.face: turn_t += get_process_delta_time() # how long the wrong way is faced after asking
		if opts.has("turn") and clock > 12 and not opts.has("shots"): print("TURN %s wrong way for %.3f s of %.1f" % [hero.id, turn_t, clock]); get_tree().quit()
		input.hold_jump = false; input.great = opts.great == "1" and clock - tour_t > 1.2; input.attack = opts.great != "1" and fmod(clock, 0.12) < 0.04; if hero.locked <= 0 and hero.position.x > Save.run.camp + 700: input.x = -1.0
		return
	if opts.has("string"): # only the plain blows, for looking at
		input.hold_jump = false; input.hold_dash = false; input.attack = mode == "play" and fmod(clock, 0.12) < 0.04
		if opts.has("hop"): input.hold_jump = true; input.jump = mode == "play" and hero.ground; input.attack = input.attack and not hero.ground # and the same off the ground
		if mode == "play" and foes.is_empty(): spawn("brute", opts.string, hero.position.x + 80, int(opts.get("foe", "14")))
		return
	if opts.has("air"): _flight(); return
	if mode == "paused" and hud.page == "gift": input.ok = hud.gift.t > 0.5; return
	if mode == "fire" and bot_t <= 0:
		bot_t = 0.3; var be: String = hero.kit.elem; var of: Array = Spoils.offers(be, Save.run.tempers, Save.run.turn)
		if of.size() and Save.run.bank[be] >= Spoils.price(be, Save.run.tempers): buy(of[0])
		elif Arms.due(hero.id, 1, Save.run) and Save.run.level > 3: prove(1)
		elif Arms.due(hero.id, 2, Save.run) and Save.run.level > 5: prove(2)
		elif Arms.held(hero.id, Save.run) != (Save.run.turn % 3) and Arms.mine(hero.id, Save.run.turn % 3, Save.run): Save.run.arms[hero.id] = Save.run.turn % 3; refresh()
		elif Save.run.hunt.is_empty(): Save.run.hunt = Spoils.hunts(world, Save.run.seen, Save.run.level, be, Save.run.turn)[Save.run.turn % 3]
		else: mode = "play"; hud.enter("play")
		return
	if trip != null and _bot_trip(): return
	if mode != "play" or hero.state in ["down", "change"]: return
	var lv: int = Save.run.level; var e: String = hero.kit.elem
	if trip == null: for id in Trees.SHAPE: if Trees.can(id, Save.run.learned[e], lv): learn(e, id)
	if trip == null and Save.run.won or trip == null and Save.run.time > float(opts.get("limit", "3000")): print("BOT %s won=%s level=%d time=%.0f kills=%d reactions=%d falls=%d hurt=%.0f guard=%s stone=%s x=%.0f beasts=%s allies=%s bank=%s tempers=%s hunts=%d finds=%s hordes=%s arms=%s" % [Save.run.hero, Save.run.won, lv, Save.run.time, Save.run.kills, stats.reactions, stats.falls, stats.hurt, [stats.get("blocks", 0), stats.get("turned", 0), stats.get("perfect", 0)], Save.run.stone, hero.position.x, Save.run.beasts, Save.run.allies, Save.run.bank, Save.run.tempers, Save.run.hunted, Save.run.finds, stats.get("hordes", 0), Save.run.earned]); get_tree().quit(); return
	if opts.has("log") and fmod(Save.run.time, 60.0) < dt: print("  t=%.0f level=%d x=%.0f falls=%d stone=%s" % [Save.run.time, lv, hero.position.x, stats.falls, Save.run.stone])
	var live := foes.filter(func(f): return f.state not in ["dead", "in"] and absf(f.position.x - hero.position.x) < (330 if horde == null else 900))
	if live.is_empty():
		var me: Dictionary = hero.team[hero.now]; var goal := 1500.0 if fmod(Save.run.time, 100.0) < 50 else 300.0
		if Save.run.lost.size() and absf(Save.run.lost.x - hero.position.x) < 1500 and me.hp > me.max * 0.5: goal = Save.run.lost.x
		var lairs_ := ["antler", "lure", "kiln"].filter(func(q): return q not in Save.run.beasts and lv >= World.LAIRS[q][1] + 2)
		var due_ := Kit.RIVALS.keys().filter(func(q): return q != Save.run.hero and q not in Save.run.allies and lv >= Kit.RIVALS[q].lv + 1)
		if due_.size() and Save.run.stone:
			goal = Kit.RIVALS[due_[0]].at; input.use = hud.near == "rival"
			if goal > World.X1 and hero.position.x < World.X1: goal = World.GATE; input.use = hud.near == "gate"
			elif goal < World.X1 and hero.position.x > World.X1: goal = World.PERCH; input.use = hud.near == "gate"
		elif lv >= 5 and not Save.run.stone: goal = World.SHRINE
		elif lairs_.size() and hero.position.x > World.X1: goal = World.PERCH; input.use = hud.near == "gate" # what it wants is down there
		elif lairs_.size(): goal = World.LAIRS[lairs_[0]][0]; input.use = hud.near == "beast"
		elif hero.position.x > World.X1: goal = World.LAIRS.roc[0] if "roc" not in Save.run.beasts else World.PERCH; input.use = hud.near == "gate" and "roc" in Save.run.beasts or hud.near == "beast"
		elif lv >= 11 and "roc" not in Save.run.beasts: goal = World.GATE; input.use = hud.near == "gate"
		elif lv >= 13: goal = World.THRONE
		elif lv >= 7: goal = 4600.0 if fmod(Save.run.time, 120.0) < 60 else 2500.0
		elif lv >= 4: goal = -3600.0 if fmod(Save.run.time, 120.0) < 60 else -1700.0
		elif Save.run.hunt.size() and Save.run.hunt.kind != "seek": goal = Save.run.hunt.at; if (goal > World.X1) != (hero.position.x > World.X1): goal = World.GATE if hero.position.x < World.X1 else World.PERCH; input.use = hud.near == "gate"
		if horde != null: return
		if fmod(Save.run.time, 150.0) < 110 and me.hp > me.max * 0.6: # a shrine it has not had its crystal from, near enough and not too much for it
			for q in Puzzle.HALLS.size(): var at_: float = Puzzle.HALLS[q].at; if q not in Save.run.finds[e] and lv >= world.region(at_).lv and absf(at_ - hero.position.x) < 1300 and (at_ > World.X1) == (hero.position.x > World.X1): goal = at_; input.use = hud.near == "hall"; break
		if me.hp < me.max * 0.45 or Spoils.all(Save.run.carry) > 45: # home to a fire, by whichever is nearest
			var best := 1e9; for q in World.CAMPS: if (q > World.X1) == (hero.position.x > World.X1) and absf(q - hero.position.x) < best and world.region(q).lv <= lv: best = absf(q - hero.position.x); goal = q; input.use = hud.near == "camp"
		input.x = signf(goal - hero.position.x) if absf(goal - hero.position.x) > 20 else 0.0; input.use = input.use or absf(hero.position.x - World.SHRINE) < 50 and not Save.run.stone
		if slide(hero.position, input.x * 12, 7) == hero.position.x and input.x != 0 and hero.ground: input.jump = true
	else:
		live.sort_custom(func(a, b): return absf(a.position.x - hero.position.x) < absf(b.position.x - hero.position.x)); var f: Foe = live[0]; var d = f.position.x - hero.position.x; var reach := 40.0 if hero.id == "ashka" else 70.0 if hero.id in ["maren", "kestrel"] else 110.0; if hero.form > 0: reach = 60 if hero.id == "ashka" else 100
		if absf(d) > reach: input.x = signf(d)
		elif signf(d) != hero.spr.face: input.x = signf(d)
		else: input.attack = randf() < 0.3; input.down = randf() < 0.2 and mods.low > 0 and hero.team[hero.now].arts.low <= 0; if input.down: input.skill = true; input.attack = false
		if mods.ally > 0 and hero.team[hero.now].arts.ally <= 0: input.ally = true
		elif mods.ward > 0 and hero.team[hero.now].arts.ward <= 0: input.ally = true; input.down = true
		if input.x != 0 and slide(hero.position, input.x * 12, 7) == hero.position.x and hero.ground or f.position.y < hero.position.y - 50 and randf() < dt * 2: input.jump = true
		if f.mid.y < hero.mid.y - 34: input.hold_dash = true; if hero.ground and randf() < dt * 5: input.jump = true
		input.hold_jump = f.mid.y < hero.mid.y - 14
		if hero.surge >= 100: input.form = true
		if mods.great > 0 and absf(d) < 160 and (hero.ground or hero.kin == "fire") and hero.team[hero.now].arts.great <= 0 and randf() < dt * 2: input.great = true
		if absf(d) < 110 and hero.ground and randf() < dt * 0.8: input.skill = true
		if hero.guarding() and hero.guard_t < 0.45 or shots.any(func(q): return not q.mine and absf(q.p.x - hero.position.x) < 110 and (hero.position.x - q.p.x) * q.v.x > 0) and randf() < dt * 14: input.hold_guard = true; input.attack = false; input.skill = false; input.great = false; if shots.size() and not hero.guarding(): input.x = signf(shots[0].p.x - hero.position.x)
		if hero.guard > 0.3 and live.any(func(q): return not q.mob and q.state == "strike" and q.act == "script" and q.ev.size() and q.ev[0][0] - q.spr.t < 0.2 and absf(q.position.x - hero.position.x) < 120) and randf() < dt * 9: input = {"x": signf(live[0].position.x - hero.position.x), "hold_guard": true}; return
		if live.any(func(q): return q.state in ["wind", "strike"] and absf(q.position.x - hero.position.x) < 90) and randf() < dt * 3.0: input.dash = true; input.x = -signf(d)
		if bot_t <= 0 and hero.team.size() > 1: bot_t = 1.6; input.next = true

## The same, in a run: take the first card, go to whatever is next. True when there is nothing left to do but that.
func _bot_trip() -> bool:
	if mode in ["dead", "won"]:
		if clock > hud.end_at + 1.0: print("RUN %s %s rooms=%d kills=%d time=%.0f gifts=%s answers=%d hurt=%.0f guard=%s" % [hero.id, "WON" if hud.ending.win else "fell to " + str(fall.by), hud.ending.n, hud.ending.kills, hud.ending.time, hud.ending.gifts, stats.get("answers", 0), stats.hurt, [stats.get("blocks", 0), stats.get("turned", 0)]]); get_tree().quit()
		return true
	if mode == "draft": if clock > hud.since + 0.7 and not opts.has("hold"): trip.choose(randi() % Save.run.trip.offers.size()); return true
	if mode == "arms": if clock > hud.since + 0.7 and not opts.has("hold"): hud.press("arm%d" % (randi() % 3)); hud.press("back"); return true
	if mode == "arms" and opts.has("take"): hud.press("arm" + opts.take); return true
	if mode != "play" or hero.state in ["down", "change"] or hall != null and hall.busy(): return mode != "play"
	if clock > float(opts.get("stop", "99999")): get_tree().quit()
	if opts.has("log") and fmod(clock, 20.0) < 0.0167: print("  .. ", Save.run.trip.phase, " hall=", hall != null, " x=", int(hero.position.x), " near=", hud.near, " ", trip.gates.map(func(g): return [g.x, g.t]), " ", hero.state, hero.ground, " ", left, " ", right, " mode ", mode)
	if hall != null: return false
	var q: Dictionary = Save.run.trip; if q.phase in ["fight", "boss"]: return false
	var goal := hero.position.x; if q.phase == "rest": goal = q.at; input.use = hud.near == "rest"
	elif q.phase == "doors" and trip.gates.size():
		goal = trip.gates[int(q.n) % trip.gates.size()].x; input.use = hud.near == "way" and absf(goal - hero.position.x) < 24 and not opts.has("holddoor"); if absf(goal - hero.position.x) < 90: input.hold_dash = false; input.dash = false; input.jump = false; input.hold_jump = false
	elif trip.orb.size(): goal = trip.orb.p.x
	input.x = signf(goal - hero.position.x) if absf(goal - hero.position.x) > 12 else 0.0; input.hold_dash = false
	if slide(hero.position, input.x * 12, 7) == hero.position.x and input.x != 0 and hero.ground: input.jump = true
	return true

## The drawing behind an impact: flat colour, and lines that all run to where the blow landed.
class Panel_ extends Node2D:
	var game: Game
	func _draw() -> void:
		var n := int(game.hit_t / 0.045); var r := RandomNumberGenerator.new(); r.seed = 7 + n; var C: Array = Elements.COLORS[game.hit_e]; var o := game.cam - Vector2(40, 40); var bg: Color = [Color("fff8ec"), Color("0c0810"), C[1]][mini(n, 2)]; var ink: Color = [Color("0c0810"), C[2], C[3]][mini(n, 2)]
		draw_rect(Rect2(o, Vector2(720, 440)), bg)
		for i in 46:
			var a := TAU * i / 46 + r.randf_range(-0.05, 0.05); var d := Vector2(cos(a), sin(a)); var near := r.randf_range(56, 150) * (1.0 if n else 0.8); var w := r.randf_range(2, 13); var e := game.hit_p + d * 760; draw_primitive(PackedVector2Array([game.hit_p + d * near, e + d.orthogonal() * w * 2.4, e - d.orthogonal() * w * 2.4]), PackedColorArray([ink, ink, ink]), PackedVector2Array())
		var P := PackedVector2Array(); for i in 18: var a := TAU * i / 18 + 0.1; P.append(game.hit_p + Vector2(cos(a), sin(a) * 0.86) * (r.randf_range(50, 74) if i % 2 else r.randf_range(24, 34))) # the burst itself
		draw_colored_polygon(P, C[2] if n == 0 else C[3] if n == 1 else Color.WHITE)
