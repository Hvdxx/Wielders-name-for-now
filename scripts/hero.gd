class_name Hero
extends Node2D
## The three heroes as one player: whoever is out front, their moves, and what they become.

var game: Game
var spr := PixelSprite.new()
var team := []          ## {id, hp, max, cd, down} per hero
var now := 0
var vel := Vector2.ZERO
var ground := true
var jumps := 0
var state := "free"     ## free, attack, dash, hurt, change, down
var act := {}           ## the move being made
var act_t := 0.0
var landed := false
var chain := 0
var chain_t := 0.0
var dash_cd := 0.0
var swap_cd := 0.0
var safe := 0.0         ## seconds nothing can touch you
var surge := 0.0        ## 0..100: the giant form
var form := 0.0         ## seconds left as a giant
var drop := 0.0
var queued := ""
var queue_t := 0.0
var step_t := 0.0
var last_safe := Vector2.ZERO

var id: String: get = _id
func _id() -> String: return team[now].id
var kit: Dictionary: get = _kit
func _kit() -> Dictionary: return Kit.HEROES[team[now].id]
var elem: String: get = _elem
func _elem() -> String: return Elements.EVOLVED[kit.elem] if form > 0 else kit.elem
var mid: Vector2: get = _mid
func _mid() -> Vector2: return position + Vector2(0, -44 if form > 0 else -26)

func setup(g: Game, who: String) -> void:
	game = g; add_child(spr); join(who); spr.setup(id)

## Someone joins: at first you are alone, and the Braided Stone brings the other two.
func join(who: String) -> void: team.append({"id": who, "hp": 1.0, "max": 1.0, "cd": 0.0, "down": false})

func want(what: String) -> void: queued = what; queue_t = 0.22 # pressed a little early still counts

func tick(dt: float) -> void:
	for m in team: m.cd = maxf(0, m.cd - dt)
	dash_cd -= dt; swap_cd -= dt; safe -= dt; chain_t -= dt; queue_t -= dt; drop -= dt
	if chain_t <= 0: chain = 0
	var inp: Dictionary = game.input; var move: float = inp.x
	for k in ["jump", "attack", "skill", "dash", "form"]:
		if inp.get(k, false): want(k)
	if state != "down" and state != "change":
		for i in team.size():
			if inp.get("hero%d" % (i + 1), false): swap(i)
		if inp.get("next", false): swap(_near(1))
		if inp.get("prev", false): swap(_near(-1))
	if form > 0:
		form -= dt
		if form <= 0 and state != "change": _shrink()
	var speed: float = Kit.TITAN.speed if form > 0 else kit.speed
	match state:
		"free":
			vel.x = move_toward(vel.x, move * speed, dt * 1500)
			if move != 0: spr.face = 1 if move > 0 else -1
			if queue_t > 0: _begin(queued)
		"attack":
			act_t += dt / act.len; vel.x = move_toward(vel.x, 0, dt * 520)
			if not ground: vel.y = minf(vel.y, 60)
			if not landed and act_t >= act.at: landed = true; _land()
			if act_t >= minf(0.96, act.at + 0.3) and queue_t > 0: state = "free"; _begin(queued)
			elif act_t >= 1: state = "free"
		"dash":
			act_t += dt / 0.2; vel = Vector2(spr.face * 390 * (1 - act_t * 0.45), 0)
			if int(act_t * 5) != int((act_t - dt / 0.2) * 5): game.glow.ghost(spr, elem)
			if act_t >= 1: state = "free"; vel.x = spr.face * speed
		"hurt":
			act_t += dt / 0.3; vel.x = move_toward(vel.x, 0, dt * 500)
			if act_t >= 1: state = "free"
		"change":
			act_t += dt; vel = Vector2.ZERO
			if act_t >= 1.15: _grow()
		"down": vel.x = move_toward(vel.x, 0, dt * 400)
	if state != "dash" and state != "change": vel.y += (980 if vel.y > 0 or inp.get("hold_jump", false) else 1700) * dt
	_travel(dt)
	if state == "free":
		if not ground: spr.play("jump" if vel.y < 60 else "fallair", 1.0, true, false) if form <= 0 else spr.play("idle", 0.9, true, false)
		elif absf(vel.x) > 12: spr.play("run", (0.62 if form <= 0 else 0.8) * speed / maxf(60, absf(vel.x)), true, false); _steps(dt)
		else: spr.play("idle", 1.1, true, false)
	spr.tick(dt); spr.modulate.a = 0.55 if safe > 0 and state in ["free", "attack"] and form <= 0 and fmod(safe, 0.12) < 0.06 else 1.0

func _travel(dt: float) -> void:
	var y0 := position.y; position.x = clampf(game.slide(position, vel.x * dt, 7), game.left + 14, game.right - 14); position.y += vel.y * dt
	var was := ground; ground = false; var f := game.floor_at(position.x, y0, drop > 0)
	if vel.y >= 0 and (position.y >= f or was and f - y0 < 18 and drop <= 0): # walks down small steps too
		position.y = f; ground = true; jumps = 0; last_safe = position
		if not was and vel.y > 220: spr.squash = 0.16; game.lit.burst(position, Color("8a8878"), 6, 50, 10, 2, 0.3)
		if not was and form > 0 and vel.y > 200: game.shake(4); game.sfx.hit("slam", -8)
		vel.y = 0

func _steps(dt: float) -> void:
	step_t -= dt
	if step_t <= 0: step_t = 0.24 if form <= 0 else 0.36; game.lit.burst(position, Color("6b6a5e"), 2 if form <= 0 else 8, 26, 14, 2, 0.3); if form > 0: game.shake(1.6)

func _begin(what: String) -> void:
	queue_t = 0
	match what:
		"jump":
			if game.input.get("down", false) and ground and position.y < game.world.ground(position.x) - 4: drop = 0.22; return
			if ground or jumps < 1:
				if not ground: jumps += 1; game.glow.ring(position, 16, elem, 0.25, 0.4)
				vel.y = -372; ground = false; spr.squash = -0.14; game.sfx.hit("whoosh", -9, 1.2)
		"attack":
			var c: Array = Kit.TITAN.combo if form > 0 else kit.combo; _do(c[chain % c.size()].duplicate(), "attack"); chain += 1; chain_t = act.len + 0.45
		"skill":
			if team[now].cd > 0: return
			var s: Dictionary = (Kit.TITAN.skill if form > 0 else kit.skill).duplicate(); s.skill = true; team[now].cd = s.cd * (1 - minf(0.6, game.mods.skill)); _do(s, "attack")
		"dash":
			if dash_cd > 0: return
			if game.input.x != 0: spr.face = 1 if game.input.x > 0 else -1
			state = "dash"; act_t = 0; dash_cd = 0.55 / (1 + game.mods.dash); safe = maxf(safe, 0.26); game.sfx.hit("dash", -3)
			if form <= 0: spr.play("dash", 0.2)
			game.glow.burst(mid, elem, 8, 60, 10, 3, 0.35, 0)
		"form":
			if form > 0 or surge < 100: return
			if game.mods.can_form <= 0: hint_form(); return
			state = "change"; act_t = 0; safe = 2.4; surge = 0; spr.play("transform", 1.15); game.begin_change(self)

func hint_form() -> void: game.title_text("LEARN " + kit.form + " FIRST", Elements.EVOLVED[kit.elem])

func _do(a: Dictionary, s: String) -> void:
	act = a; state = s; act_t = 0; landed = false; spr.play(a.move, a.len); vel.x = spr.face * a.get("step", 0) * (2.2 if ground else 1.4); game.sfx.hit("whoosh", -7, 0.8 if form > 0 else 1.0)

## The moment a move connects.
func _land() -> void:
	var f := spr.face; var e := elem; var dmg: float = act.dmg * (1 + game.mods.dmg) * game.might(); var g := game.glow; if act.get("skill", false): dmg *= 1 + game.mods.power
	if act.get("skill", false):
		if form > 0: _titan_skill(dmg)
		else: _skill(dmg)
		return
	if act.has("seeds"):
		game.sfx.hit("leaf")
		for i in act.seeds: game.shoot({"p": position + Vector2(f * 20, -32), "v": Vector2(f * 330, 0).rotated((i - (act.seeds - 1) / 2.0) * 0.16), "elem": e, "dmg": dmg, "mine": true, "r": 7, "push": act.push, "life": 0.9 * (1 + game.mods.reach)})
		g.jet(position + Vector2(f * 20, -34), Vector2(f, 0), e, 6, 90); return
	var big := form > 0; var r: float = act.reach * (1 + game.mods.reach); var c := position + Vector2(f * r * 0.12, -44 if big else -27)
	game.sfx.hit({"fire": "fire", "water": "splash", "cold": "freeze", "storm": "thunder", "diamond": "crystal"}.get(e, "leaf"), -6 if not act.get("heavy", false) else -2)
	match act.move:
		"punch1", "punch2": g.slash(c, r * 0.72, -0.9 * f if act.move == "punch1" else 0.8 * f, 0.7 * f if act.move == "punch1" else -0.8 * f, e, 15) if f > 0 else g.slash(c, r * 0.72, PI + (0.9 if act.move == "punch1" else -0.8), PI + (-0.7 if act.move == "punch1" else 0.8), e, 15); g.jet(c + Vector2(f * r * 0.5, 0), Vector2(f, -0.1), e, 9, 150)
		"kick": g.slash(c, r * 0.86, _a(1.5), _a(-1.3), e, 24, 0.3); g.jet(c + Vector2(f * r * 0.7, 0), Vector2(f, -0.3), e, 22, 230, 0.7)
		"whip1": g.slash(c, r * 0.86, _a(-2.2), _a(0.6), e, 12, 0.3); g.jet(c + Vector2(f * r * 0.8, 8), Vector2(f, -0.5), e, 10, 120, 0.8, 300)
		"whip2": g.slash(c, r * 0.86, _a(1.1), _a(-1.7), e, 12, 0.3); g.jet(c + Vector2(f * r * 0.7, -14), Vector2(f, -0.8), e, 10, 120, 0.8, 300)
		"spin": g.slash(c, r * 0.9, _a(-2.6), _a(3.2), e, 17, 0.38); g.burst(c, e, 22, 170, 30, 3, 0.5)
		"smash":
			game.shake(9); game.sfx.hit("slam"); g.ring(position + Vector2(f * 40, 0), r, e, 0.45, 0.25)
			for i in range(-3, 4): g.spikes(Vector2(position.x + f * 40 + i * 28, position.y), e, 52 - absi(i) * 9, 0.7, 10)
		_: g.slash(c, r * 0.8, _a(-1.7), _a(1.0), e, 30, 0.32) if act.move == "swipeR" else g.slash(c, r * 0.8, _a(1.2), _a(-1.6), e, 30, 0.32); g.jet(c + Vector2(f * r * 0.6, 0), Vector2(f, -0.2), e, 16, 220, 0.7)
	var box := Rect2(position.x - (r if act.get("both", false) else 14.0) if f > 0 else position.x - r, position.y - (112 if big else 66), r + (r if act.get("both", false) else 14.0), 124 if big else 82)
	game.strike(box, dmg, e, act.push, act.get("heavy", false), position.x)

func _a(x: float) -> float: return x if spr.face > 0 else PI - x

func _skill(dmg: float) -> void:
	var f := spr.face; var g := game.glow
	match id:
		"ashka": # a road of flame that runs along the ground and keeps burning
			game.sfx.hit("wildfire", -3); game.shake(4)
			for i in 6: game.later(i * 0.05, func():
				var p := Vector2(position.x + f * (34 + i * 30), game.floor_at(position.x + f * (34 + i * 30), position.y - 6)); g.jet(p, Vector2(0, -1), "fire", 16, 190, 0.5, -40); g.ring(p, 20, "fire", 0.3, 0.5); game.strike(Rect2(p.x - 19, p.y - 62, 38, 66), dmg, "fire", 110, true, position.x); if i % 2 == 1: game.patch(p, "burning", 34))
		"maren": # a wall of water bursts up round her and leaves the ground wet
			game.sfx.hit("splash", 2); game.sfx.hit("whoosh", 0, 0.7); game.shake(5); g.ring(position, 100, "water", 0.5, 0.3)
			for i in range(-4, 5): g.jet(position + Vector2(i * 20, 0), Vector2(i * 0.1, -1), "water", 9, 250 - absi(i) * 22, 0.2, 420)
			game.strike(Rect2(position.x - 98, position.y - 86, 196, 98), dmg, "water", 260, true, position.x); game.patch(position + Vector2(-46, 0), "wet", 48); game.patch(position + Vector2(46, 0), "wet", 48)
		"linden": # roots older than the wood take hold of everyone ahead
			game.sfx.hit("roots", 2); game.shake(4)
			for i in 7: game.later(i * 0.035, func(): var x := position.x + f * (26 + i * 21); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), "grass", 34 + 8 * (i % 3), 1.0); g.burst(Vector2(x, position.y), "grass", 4, 80, 50, 3))
			game.strike(Rect2(position.x + (10 if f > 0 else -176), position.y - 60, 166, 72), dmg, "grass", 20, true, position.x, "hold"); game.patch(position + Vector2(f * 60, 0), "rooted", 44); game.patch(position + Vector2(f * 130, 0), "rooted", 44)

func _titan_skill(dmg: float) -> void:
	var g := game.glow; game.shake(12); game.title_text(kit.power, elem); game.sfx.hit("roar", -2)
	match elem:
		"cold": # every bit of heat nearby comes home, and what is left stands frozen
			game.sfx.hit("freeze", 3)
			for i in 40: var a := randf() * TAU; var d := randf_range(80, 220); var p := mid + Vector2(cos(a), sin(a) * 0.6) * d; g.bits.append([p.x, p.y, -cos(a) * d * 2.6, -sin(a) * d * 1.6, 0.4, 0.4, 3.0, "fire", 0.0, 0.0])
			g.ring(mid, 230, "cold", 0.6); for foe in game.foes.duplicate(): if absf(foe.position.x - position.x) < 260: foe.freeze(3.0); game.hurt(foe, dmg * 0.6, "cold", 0, true, position.x)
		"storm":
			var n := 0
			for i in 9: game.later(i * 0.09, func():
				var t: Array = game.foes.filter(func(q): return absf(q.position.x - position.x) < 330); var p: Vector2 = t[i % t.size()].position if t.size() else position + Vector2(randf_range(-200, 200), 0)
				g.bolt(Vector2(p.x + randf_range(-40, 40), p.y - 330), p); g.burst(p, "storm", 14, 150); g.ring(p, 34, "storm", 0.3, 0.4); game.sfx.hit("thunder", -3); game.shake(5); game.flash(0.12, Elements.color("storm", 2))
				if t.size(): game.hurt(t[i % t.size()], dmg * 0.42, "storm", 60, true, p.x))
		"diamond":
			game.sfx.hit("crystal", 3); game.sfx.hit("slam")
			for i in range(1, 9): game.later(i * 0.05, func():
				for s in [-1, 1]: var x: float = position.x + s * (24 + i * 27); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), "diamond", 46 + 34 * randf(), 1.1, 11); g.burst(Vector2(x, position.y), "diamond", 5, 120, 80); game.strike(Rect2(x - 15, position.y - 96, 30, 104), dmg * 0.8, "diamond", 80, true, position.x))

func _grow() -> void:
	form = Kit.TITAN.time + game.mods.form; game.tips.form = true; state = "free"; spr.setup(kit.titan); spr.squash = -0.3; safe = 1.0; chain = 0; team[now].cd = 0; team[now].hp = minf(team[now].max, team[now].hp + team[now].max * 0.25); game.end_change(self)

func _shrink() -> void:
	form = 0; var f := spr.face; spr.setup(id); spr.face = f; state = "free"; safe = 1.2; game.glow.burst(mid, Elements.EVOLVED[kit.elem], 40, 190, 30, 4, 0.7); game.sfx.hit("swap", 0, 0.7)

func _near(d: int) -> int:
	for i in range(1, team.size()): var k := posmod(now + d * i, team.size()); if not team[k].down: return k
	return now

## Trade places. The one who arrives lands a blow of their element, so a swap is a combo.
func swap(i: int, forced := false) -> void:
	if i == now or i >= team.size() or team[i].down or form > 0 or (swap_cd > 0 and not forced): return
	game.glow.ghost(spr, elem); var f := spr.face; now = i; game.refresh(); spr.setup(id); spr.face = f; spr.squash = -0.2; state = "free"; swap_cd = 0.7; chain = 0; safe = maxf(safe, 0.25)
	game.sfx.hit("swap", -2); game.glow.ring(mid, 44, elem, 0.35); game.glow.burst(mid, elem, 24, 170, 20, 3, 0.5); game.tip("swap")
	if not forced: game.strike(Rect2(position.x - 48, position.y - 62, 96, 72), 8.0 * (1 + game.mods.dmg) * game.might(), elem, 90, false, position.x)

func hurt(dmg: float, from_x: float, e: String) -> void:
	if safe > 0 or state in ["down", "change", "dash"] or game.god: return
	var m := Elements.matchup(e, kit.elem); dmg *= m * (0.4 if form > 0 else 1.0); var me: Dictionary = team[now]; me.hp -= dmg; game.stats.hurt += dmg; safe = 0.7; spr.flash = 1; game.sfx.hit("hurt"); game.shake(5); game.stop(0.07); game.lit.number(mid + Vector2(0, -24), str(int(ceil(dmg))), Color("ff8a78"), 12); game.glow.burst(mid, e, 10, 130)
	if form <= 0: state = "hurt"; act_t = 0; spr.play("hurt", 0.3); vel = Vector2(signf(position.x - from_x) * 170, -120)
	if me.hp > 0: return
	me.hp = 0; me.down = true
	if form > 0: form = 0; spr.setup(id)
	var k := _near(1)
	if k != now: game.title_text(kit.name + " IS DOWN", kit.elem); swap(k, true); safe = 1.6; surge = minf(100, surge + 25)
	else: state = "down"; spr.play("fall", 0.6); game.lose()
