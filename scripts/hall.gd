class_name Hall
extends Node2D
## A room inside a shrine (painted by tools/build_halls.py, rules in Puzzle). It lies far past the end of the
## world and the camera holds still on it. First whoever is waiting inside, then the riddle, then what the shrine sends (the keeper),
## and then the crystal, which has to be broken open. stage_: ambush, puzzle, keeper, crystal, over.
const X := 20000.0
const DOOR := 50.0
var game: Game
var puz: Puzzle
var data := {}
var back_to := 0.0
var t := 0.0
var show_t := -1.2        ## order: where the showing has got to
var flare := []           ## how brightly each thing answers just now
var turn := []            ## pipes: how far the picture of each piece still has to swing
var lock := 0.0
var near_ := -1
var won_t := -1.0
var level := []           ## tide: the water as it is drawn
var bot_i := 0
var bot_t := 0.0
var plan := []
var duel := false         ## a fight, not a riddle
var stage_ := "ambush"
var rest_ := 1.2          ## a breath before the next thing
var quiet := 10.0         ## how much longer you are left alone with the riddle
var due := 0              ## how many are still to come in
var keeper: Foe = null
var index := 0            ## which shrine this is
func lv() -> int: return Trip.foes(int(Save.run.trip.n)) if game.trip != null else maxi(1, mini(Save.run.level, game.world.foe_level(back_to) + 2 + int(Save.run.depth.get(str(data.at), 0))))
## Somebody in here wants a fight.
func busy() -> bool: return won_t < 0 if duel else due > 0 or game.foes.any(func(q): return q.state != "dead")
var rival: Rival = null
var back: Texture2D       ## kept, because a drawing does not hold on to its picture
static var bits: Texture2D = load("res://assets/scenery/hall.png")
static var slabs: Texture2D = load("res://assets/scenery/hall_slabs.png")

func begin(g: Game, d: Dictionary) -> Hall:
	back = load("res://assets/scenery/hall_%s.png" % d.elem); game = g; data = d; back_to = float(d.at); puz = Puzzle.new().setup(d); position = Vector2(X, 0); z_index = 0; flare = range(puz.count()).map(func(_i): return 0.0); turn = flare.duplicate(); level = puz.state.map(func(v): return float(v)) if puz.kind == "tide" else []; plan = puz.solve()
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m
	duel = d.kind in ["duel", "proving"]; if d.kind == "proving": due = 12
	if not duel: index = Puzzle.HALLS.find(d); due = 5 + mini(7, lv() / 2)
	if not duel and data.boon in Save.run.boons: won_t = 99.0; puz.solved = true; if puz.kind == "tide": puz.state = data.goal.duplicate(); level = data.goal.map(func(v): return float(v))
	return self

## Where the nth thing is, in the room.
func spot(n: int) -> Vector2:
	match puz.kind:
		"pipes": return Vector2(_px() + (n % data.cols) * 72.0, 262.0 - (data.rows - 1 - n / data.cols) * 72.0)
		"climb": return Vector2(data.pods[n].x, data.pods[n].y - 30)
		"tide": return Vector2(176 + n * 100, 270)
	return Vector2(170 + n * 84, 268)
func _px() -> float: return 338.0 - (data.cols - 1) * 36.0
func there(n: int) -> bool: return puz.kind != "climb" or data.pods[n].on < 0 or data.pods[n].on >= 100 or puz.state[data.pods[n].on] > 0

## The thing in front of you, or -1.
func pick() -> int:
	var h := game.hero; var p: Vector2 = h.mid - position + Vector2(h.spr.face * 14, 0); var best := -1; var d0 := 62.0
	for n in puz.count():
		if not there(n) or puz.kind == "climb" and absf(data.pods[n].y - h.position.y) > 26: continue
		var d := ((spot(n) - p) * Vector2(1, 0.8)).length(); if d < d0: d0 = d; best = n
	return best

## You put your hand to it. Only that works a riddle: what flies about in a fight does not count.
func strike() -> void:
	if duel or stage_ != "puzzle": return
	if lock > 0 or puz.solved or puz.kind == "order" and show_t < 90: return
	var n := pick(); if n < 0: return
	lock = 0.3; flare[n] = 1.0; var p := spot(n) + position; var e: String = data.elem; var r := puz.hit(n)
	match puz.kind:
		"pipes": turn[n] = 1.0; game.sfx.hit("gate", -6, 1.5); game.glow.burst(p, e, 6, 90, 20, 3, 0.4)
		"tide": game.sfx.hit("splash", -4, 0.9 + n * 0.1); turn[n] = 1.0; game.glow.jet(p, Vector2(0, -1), e, 8, 180, 0.4, 420)
		"climb": game.sfx.hit("bloom", 0, 1.0 + n * 0.08); game.glow.burst(p, e, 16, 150, 40, 4, 0.7); for i in data.pods[n].grow: var l: Array = data.leaves[i]; game.glow.burst(Vector2(l[0] + l[2] / 2.0, l[1]) + position, e, 18, 120, 20, 3, 0.7)
		_: game.sfx.hit("fire", -3, 0.8 + n * 0.1); game.glow.jet(p + Vector2(0, -14), Vector2(0, -1), e, 14, 220, 0.4, -40)
	if puz.kind == "climb": for i in data.pods[n].kill: var l: Array = data.leaves[i]; game.glow.burst(Vector2(l[0] + l[2] / 2.0, l[1]) + position, Color("8a6c4a"), 12, 90, 0, 3, 0.7)
	match r:
		"wrong": due += 3; game.sfx.hit("select", 2, 0.45); game.shake(5); show_t = -0.8; for i in flare.size(): flare[i] = 0.0
		"turn": if puz.kind == "order": show_t = -0.9; game.sfx.hit("ready", -2)
		"done": _done()

## Two people, one room. When it is over there is a third set of footprints on the way out.
func _duel(dt: float) -> void:
	t += dt; game.world.extra = []; queue_redraw(); if won_t >= 0: won_t += dt
	if rival == null and won_t < 0 and t > 0.5: rival = Rival.new(); rival.z_index = 2; game.stage.add_child(rival); rival.setup(game, data.who, "", X + 430, maxi(Kit.RIVALS[data.who].lv, mini(Save.run.level, Kit.RIVALS[data.who].lv + 5)) if game.trip == null else lv()); game.foes.append(rival); game.boss = rival; game.sfx.music("boss")
	if rival and rival.state == "dead" and won_t < 0:
		won_t = 0.0; game.boss = null; _beaten(); game.refresh(); game._heal_all(); Save.write(); game.sfx.music("field"); game.sfx.hit("win", 2); game.flash(0.5, Elements.color(data.elem, 2)); game.shots = []; game.warns = []; game.rollers = []
		game.hud.prize = {"b": {"gift": data.name, "elem": data.elem, "name": "", "gives": "\"%s\"" % Kit.RIVALS[data.who].won, "more": "%s walks with you. Q and E to trade places" % data.name.capitalize() if game.trip == null else "They leave you something of your own"}, "t": -1.0}
	var p := game.hero.position - position; game.hud.near = "door" if won_t > 0.5 and p.x < DOOR + 34 and p.y > 110 else "" # even up on stilts, or on the wing
	if game.hud.near == "door" and game.input.get("use", false): game.leave_hall()

func _beaten() -> void:
	if game.trip != null: Save.run.trip.beat = true; return
	Save.run.allies.append(data.who); game.hero.join(data.who)

## A proving: a crowd, to learn the weight of it, and then whoever had it last.
func _prove(dt: float) -> void:
	t += dt; rest_ -= dt; game.world.extra = []; queue_redraw(); if won_t >= 0: won_t += dt
	var live := game.foes.filter(func(q): return q.state != "dead").size(); var e: String = data.elem; var n: int = data.arm; var foe_: String = {"fire": "water", "water": "grass", "grass": "fire", "wind": ["fire", "water", "grass"][n % 3], "volt": ["water", "fire", "dark"][n % 3], "dark": ["grass", "volt", "water"][n % 3]}[e]
	if game.opts.has("reveal") and t > 1.0 and won_t < 0: won_t = 0.0; due = 0
	if won_t < 0 and rest_ <= 0:
		if due > 0 and live < 7: due -= 1; rest_ = 0.16; game.spawn(Horde.who(lv_(), randf()), Elements.BASE.pick_random(), position.x + clampf((game.hero.position.x - position.x) + (1 if randf() < 0.5 else -1) * randf_range(120, 330), 60, 590), lv_()).thin(Horde.MOB)
		elif due == 0 and live == 0 and keeper == null: rest_ = 1.0; keeper = game.spawn("reaver", foe_, position.x + (470 if game.hero.position.x - position.x < 320 else 170), lv_()); keeper.embolden(1.25 + 0.25 * n); keeper.cfg.dmg *= 0.72; game.heal(0.5); keeper.cfg.name = "THE LAST TO HOLD IT"; keeper.cfg.rest = [0.8, 1.5]; game.boss = keeper; game.sfx.music("boss"); game.sfx.hit("roar", 3, 0.8); game.shake(12); game.lens.shock(3); game.hud.banner("THE LAST TO HOLD IT", "Show it that it was wrong to let go", foe_)
		elif keeper != null and (not is_instance_valid(keeper) or keeper.state == "dead"): won_t = 0.0; game.boss = null; game.shots = []; for q in game.foes: if q.state != "dead": q.die(1)
	if won_t > 0.9 and won_t - dt <= 0.9: game.won_arm(n)
	if won_t < 0 and randf() < dt * 20: game.glow.bits.append([position.x + randf_range(0, 640), 300.0, randf_range(-10, 10), randf_range(-70, -20), 2.6, 2.6, 2.0, e, -6.0, 0.2])
	var p := game.hero.position - position; game.hud.near = "door" if won_t > 3.0 and p.x < DOOR + 34 and p.y > 110 else ""
	if game.hud.near == "door" and game.input.get("use", false): game.leave_hall()
func lv_() -> int: return Trip.foes(int(Save.run.trip.n)) + 1 if game.trip != null else maxi(1, Save.run.level)

func _done() -> void:
	won_t = 0.0; stage_ = "keeper"; rest_ = 3.4; due = 0; for q in game.foes: if q.state != "dead": q.die(1)
	if game.trip != null: _riddle_done(); return
	Save.run.boons.append(data.boon); Save.write(); game.refresh(); var B: Dictionary = Puzzle.BOONS[data.boon]; game.sfx.hit("win", 2); game.shake(8); game.flash(0.5, Elements.color(data.elem, 2)); game.hud.prize = {"b": {"gift": B.name, "elem": data.elem, "name": "", "gives": B.gives, "more": "It works while you play %s" % Kit.HEROES[Kit.ORDER[Elements.ALL.find(data.elem)]].name.capitalize()}, "t": -0.6}
	for i in 5: game.later(i * 0.16, func(): var x := position.x + 170 + i * 80.0; game.glow.spikes(Vector2(x, Puzzle.FLOOR), data.elem, 44, 1.2); game.glow.burst(Vector2(x, 250), data.elem, 14, 200, 80))
	game._heal_all()

func _riddle_done() -> void:
	game.sfx.hit("win", 2); game.shake(8); game.flash(0.5, Elements.color(data.elem, 2)); game.hud.shout("IT IS OPEN", data.elem); game.heal(0.3); for i in 5: game.later(i * 0.16, func(): var x := position.x + 170 + i * 80.0; game.glow.spikes(Vector2(x, Puzzle.FLOOR), data.elem, 44, 1.2); game.glow.burst(Vector2(x, 250), data.elem, 14, 200, 80))

## One thing after another. Nothing in here is given away.
func _stages(dt: float) -> void:
	rest_ -= dt; var live := game.foes.filter(func(q): return q.state != "dead").size(); if rest_ > 0: return
	if due > 0 and live < 7: due -= 1; rest_ = 0.14; var x := position.x + clampf((game.hero.position.x - position.x) + (1 if randf() < 0.5 else -1) * randf_range(120, 330), 90, 600); game.spawn(Horde.who(lv(), randf()), data.elem if data.elem in Elements.BASE and randf() < 0.6 else Elements.BASE.pick_random(), x, lv()).thin(Horde.MOB); return
	match stage_:
		"ambush": if live == 0 and due == 0: stage_ = "puzzle" if not puz.solved else "keeper"; rest_ = 1.0; if stage_ == "puzzle": game.hud.shout("NOW THE RIDDLE", data.elem); show_t = -1.2
		"puzzle": # it does not leave you alone with it for long, except where you have to climb
			if puz.kind != "climb" and live == 0: quiet -= dt; if quiet <= 0: quiet = 12.0; due = 2 + mini(3, lv() / 4)
		"keeper":
			if keeper == null: _wake()
			elif not is_instance_valid(keeper) or keeper.state == "dead": game.boss = null; stage_ = "crystal"; rest_ = 1.4; game.sfx.music("field"); game.sfx.hit("win", 1); for q in game.foes: if q.state != "dead": q.die(1)
		"crystal":
			var e: String = game.hero.kit.elem; if index in Save.run.finds[e]: _over(); return # that hero has had theirs
			if game.spoils.stone.is_empty() and game.spoils.held.is_empty(): game.spoils.offer(e, index, position + Vector2(338, 262)); game.sfx.hit("crystal", 0, 0.8); game.hud.shout("BREAK IT OPEN", e); rest_ = 0.4
			stage_ = "stone"
		"stone": if game.spoils.stone.is_empty(): _over()
func _wake() -> void:
	keeper = game.spawn("keeper", data.elem, position.x + (500 if game.hero.position.x - position.x < 330 else 150), lv()); keeper.top *= 1.0 + 0.15 * (lv() - 1); keeper.cfg = keeper.cfg.duplicate(); keeper.cfg.dmg *= 1.0 + 0.03 * (lv() - 1); keeper.hp = keeper.top; game.boss = keeper; game.heal(0.3); game.sfx.music("boss"); game.sfx.hit("roar", 3, 0.7); game.shake(14); game.lens.shock(3); game.blaze(keeper.mid, data.elem, 2.0); game.hud.banner("THE WALKING SHRINE", "You solved it. Now it would like a word", data.elem)
func _over() -> void:
	stage_ = "over"; won_t = maxf(won_t, 6.0); Save.run.depth[str(data.at)] = int(Save.run.depth.get(str(data.at), 0)) + 1; Save.run.open.erase(data.at); game.spoils.scatter(position + Vector2(338, 240), game.hero.kit.elem, int(round(Horde.pay(lv(), int(Save.run.depth[str(data.at)])) * Spoils.times(Save.run.heat)))); Save.write()

func tick(dt: float) -> void:
	if data.kind == "proving": _prove(dt); return
	if duel: _duel(dt); return
	t += dt; lock -= dt; puz.tick(dt); _stages(dt); near_ = pick() if not puz.solved and stage_ == "puzzle" else -1; if won_t >= 0: won_t += dt
	for i in flare.size(): flare[i] = move_toward(flare[i], 0.0, dt * 2.2); turn[i] = move_toward(turn[i], 0.0, dt * 6)
	for i in level.size(): level[i] = move_toward(level[i], float(puz.state[i]), dt * 5)
	if puz.kind == "order" and not puz.solved and show_t < 90 and stage_ == "puzzle": # the fires go through it, one after another
		var was := int(floor(show_t / 0.55)); show_t += dt; var now := int(floor(show_t / 0.55))
		if now != was and now >= 0 and now < puz.long: flare[data.seq[now]] = 1.0; game.sfx.hit("fire", -5, 0.8 + data.seq[now] * 0.1)
		if now > puz.long: show_t = 99.0; puz.fresh = false
	game.world.extra = []
	for s in data.get("stones", []): game.world.extra.append([X + s[0], s[1], float(s[2])])
	if puz.kind == "climb": for i in data.leaves.size(): if puz.state[i] > 0: var l: Array = data.leaves[i]; game.world.extra.append([X + l[0], l[1], float(l[2])])
	var h := game.hero; var p := h.position - position
	if puz.kind == "climb" and not puz.solved: var g: Array = data.stones[data.goal]; if h.ground and absf(p.y - g[1]) < 3 and absf(p.x - g[0] - g[2] / 2.0) < 30: puz.reach_goal(); _done()
	var use: bool = game.input.get("use", false); game.hud.near = "door" if p.x < DOOR + 34 and p.y > 290 and not busy() else "work" if near_ >= 0 else ""
	if use and game.hud.near == "door": game.leave_hall(); return
	if use: strike()
	if randf() < dt * 14: # the air of the place
		var c := Vector2(randf_range(0, 640), randf_range(0, 300)) + position
		match data.elem:
			"fire": game.glow.bits.append([c.x, 300.0, randf_range(-10, 10), randf_range(-60, -20), 3.0, 3.0, 2.0, "fire", -6.0, 0.2])
			"water": game.glow.bits.append([c.x, 6.0, 0.0, 150.0, 1.5, 1.5, 2.0, "water", 200.0, 0.0])
			_: game.glow.bits.append([c.x, c.y, randf_range(-16, 16), randf_range(6, 20), 4.0, 4.0, 3.0, "grass", 0.0, 0.0])
	queue_redraw()

func _cell(i: int, p: Vector2, c := Color.WHITE, z := 1.0, rot := 0.0) -> void: draw_set_transform(p.round(), rot, Vector2(z, z)); draw_texture_rect_region(bits, Rect2(-36, -66, 72, 72) if rot == 0.0 and z <= 1.0 and i not in [2, 3, 4, 5, 6, 7, 8] else Rect2(-36, -36, 72, 72), Rect2(i * 72, 0, 72, 72), c); draw_set_transform(Vector2.ZERO)
func _slab(l: Array, leaf: bool, k := 1.0) -> void: var w: float = l[2] + 8; draw_texture_rect_region(slabs, Rect2(l[0] - 4 + w * (1 - k) / 2, l[1] - 4, w * k, 30), Rect2(96 if leaf else 0, 0, 96, 30))
func _draw() -> void:
	draw_rect(Rect2(-60, -60, 760, 480), Color("050408")); draw_texture(back, Vector2.ZERO); var e: String = data.elem; var done := puz.solved; var F := puz.kind
	var glow_ := 0.5 + 0.5 * sin(t * 1.6); draw_texture_rect(Game.haze, Rect2(230, 24, 200, 200), false, Color(Elements.color(e, 2), 0.1 + 0.05 * glow_ + (0.25 if done else 0.0)))
	for l in data.get("stones", []): _slab(l, false)
	match F:
		"order", "flip":
			for n in data.n:
				var p := Vector2(170 + n * 84, 300); var lit: bool = done or (puz.state[n] == 1 if F == "flip" else flare[n] > 0.12)
				if lit: draw_texture_rect(Game.haze, Rect2(p + Vector2(-46, -92), Vector2(92, 92)), false, Color(1, 0.6, 0.2, 0.42)); _cell(1, p); var i = 1 + (int(t * 13) + n) % 3; draw_texture_rect_region(Fx.sheet("rises"), Rect2(p + Vector2(-16, -90), Vector2(32, 57)), Rect2(i * 72, 0, 72, 128))
				else: _cell(0, p)
			if F == "order": for i in puz.long if not done else 0: draw_circle(Vector2(338 + (i - (puz.long - 1) / 2.0) * 16, 206), 5, Color("140a0c")); draw_circle(Vector2(338 + (i - (puz.long - 1) / 2.0) * 16, 206), 3.5, Color("ffc84a") if i < puz.step else Color("5c2a20"))
		"pipes":
			var wet: Array = puz.flow().wet; var x0 := _px(); var y0 := 262.0; _cell(6, Vector2(x0 - 72, y0 - (data.rows - 1 - data["in"]) * 72.0)); _cell(8 if done else 7, Vector2(x0 + data.cols * 72.0, y0 - (data.rows - 1 - data.out) * 72.0 + 8))
			for n in data.types.size(): _cell(data.types[n] + (4 if n in wet and turn[n] <= 0 else 2), spot(n), Color(1, 1, 1) if n in wet else Color(0.8, 0.8, 0.86), 1.0, (puz.state[n] - turn[n]) * PI / 2 + (0.0001))
		"tide":
			for n in data.n:
				var p := spot(n); var x: float = p.x + 34; var h: float = level[n] * 31.0 + 6; var C: Array = Elements.COLORS.water; draw_rect(Rect2(x - 15, 158, 30, 128), Color(0.02, 0.06, 0.12, 0.8))
				for q in 15: var y: float = 286 - h + sin(t * 3 + q * 0.8 + n) * 1.6; draw_rect(Rect2(x - 15 + q * 2, y, 2, 286 - y), C[0].lerp(C[1], 0.5)); draw_rect(Rect2(x - 15 + q * 2, y, 2, 3), C[3]); draw_rect(Rect2(x - 15 + q * 2, y + 3, 2, 5), C[2])
				var gy: float = 286 - data.goal[n] * 31.0 - 6; draw_texture_rect_region(slabs, Rect2(x - 24, 148, 48, 150), Rect2(192, 0, 48, 150)); var ok: bool = puz.state[n] == data.goal[n]; draw_rect(Rect2(x - 22, gy - 1, 44, 3), Color("3a2412")); draw_rect(Rect2(x - 21, gy, 42, 1), Color("fff0b8") if ok else Color("e8a43a")); for s in [-1, 1]: draw_circle(Vector2(x + s * 22, gy), 3.5, Color("fff0b8") if ok else Color("b87a28"))
				_cell(9 + int(turn[n] * 5) % 3, p + Vector2(-18, 30))
		"climb":
			for i in data.leaves.size(): if puz.state[i] > 0 or done: var left: float = puz.state[i]; var l: Array = data.leaves[i]; if left > 1.6 or done or fmod(left, 0.2) > 0.08: _slab(l, true, minf(1, (left if left < 9000 else 9.0) * 4) if not done else 1.0)
			for n in data.pods.size(): if there(n) or done: _cell(13 if flare[n] > 0.05 else 12, Vector2(data.pods[n].x, data.pods[n].y + 1), Color.WHITE)
			var g: Array = data.stones[data.goal]; var at := Vector2(g[0] + g[2] / 2.0, g[1] + 1); draw_texture_rect(Game.haze, Rect2(at + Vector2(-40, -72), Vector2(80, 80)), false, Color(1, 0.85, 0.4, 0.3 + 0.15 * glow_)); _cell(15 if done else 14, at)
	if near_ >= 0 and not busy() and not (F == "order" and show_t < 90): var p := spot(near_); var c := Elements.color(e, 3); for q in 4: var d: Vector2 = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)][q] * (31 + sin(t * 6) * 1.5); draw_rect(Rect2((p + d - Vector2(7 if d.x > 0 else 0, 1)).round(), Vector2(8, 2)), c); draw_rect(Rect2((p + d - Vector2(1, 7 if d.y > 0 else 0)).round(), Vector2(2, 8)), c)
	if won_t >= 0 and won_t < 6: # what it taught you, coming down into your hands
		var k := minf(1, won_t / 1.6); var p := Vector2(330, 120).lerp(game.hero.mid - position, k * k * (3 - 2 * k)); var a := 1 - clampf(won_t - 1.6, 0, 1); draw_texture_rect(Game.haze, Rect2(p - Vector2(50, 50), Vector2(100, 100)), false, Color(Elements.color(e, 2), 0.7 * a)); draw_circle(p, 6 * a, Elements.color(e, 3))

## The bot's way through: walk to the next thing, and work it. Climbs one leaf at a time.
func play(dt: float) -> void:
	var I := game.input; var h := game.hero; var p := h.position - position; bot_t -= dt; I.hold_jump = true
	if stage_ == "stone" and not game.spoils.stone.is_empty(): var d_: float = game.spoils.stone.p.x - h.position.x; I.hold_jump = false; I.x = signf(d_) if absf(d_) > 34 or signf(d_) != h.spr.face else 0.0; I.attack = absf(d_) < 60 and randf() < 0.3; return
	if stage_ not in ["puzzle", "over"] and not duel: return
	if puz.solved or duel: I.hold_jump = false; I.x = -1.0 if won_t > 3.0 and game.spoils.loose.is_empty() else 0.0; I.use = won_t > 3.0 and p.x < DOOR + 20; return
	if puz.kind == "order" and show_t < 90: return
	if bot_i >= plan.size(): plan = puz.solve(); bot_i = 0; if plan.is_empty(): return
	var a = plan[bot_i]
	if a is Array and a[0] == "go":
		var l := puz.place(a[1]); var x: float = clampf(p.x, l[0] + 20, l[0] + l[2] - 20) if a[1] < 100 else l[0] + l[2] / 2.0
		if absf(p.y - l[1]) < 3 and h.ground and absf(p.x - x) < 8: bot_i += 1; return
		if a[1] >= 0 and a[1] < 100 and puz.state[a[1]] <= 0 or h.ground and p.y - l[1] > Puzzle.RISE + 2: plan = []; return # it withered, or we fell
		I.x = signf(x - p.x) if absf(x - p.x) > 4 and (bot_t <= 0 or not h.ground) else 0.0
		var gap: float = maxf(l[0] - p.x, p.x - l[0] - l[2]); if h.ground and (p.y > l[1] + 6 or a[1] >= 0 and gap > 0) and bot_t <= 0 and gap < 56: I.jump = true; bot_t = 0.3
		return
	var n: int = a[1] if a is Array else a; var q := spot(n)
	if absf(q.x - p.x) > 22: I.x = signf(q.x - p.x); return
	if q.y < p.y - 70 and h.ground and bot_t <= 0: I.jump = true; bot_t = 0.3; return
	if near_ == n and lock <= 0 and (h.ground or h.vel.y > -60): I.use = true; bot_i += 1; bot_t = 0.35
