class_name Beast
extends Foe
## The great ones, one to a land (painted by tools/build_bosses.py, numbers in Kit.BEASTS). Each has
## three ways to hurt you, shows which is coming, and grows worse at half its strength.
var angry := false
var step := 0           ## how far through the present attack it has got
var from := 0.0
var chain := 0          ## more to come without a rest
var forced := []        ## what it has already decided to do next
var last_stand := false ## the last quarter

func setup(g: Game, k: String, _e: String, x: float, lv := 1) -> void:
	born = g.clock; game = g; kind = k; cfg = Kit.BEASTS[k]; elem = cfg.elem; level = lv; top = cfg.hp * (1 + (lv - 1) * 0.17) * Kit.GREAT; hp = top * float(g.opts.get("weak", "1")); position = Vector2(x, game.world.ground(x) - cfg.get("fly", 0.0)); add_child(spr); spr.setup(k); spr.face = 1 if game.hero.position.x > x else -1; spr.modulate.a = 0; t = 0; rest = 1.2; state = "in"
	game.glow.pillar(Vector2(x, game.world.ground(x)), elem, 1.0, 46); game.glow.burst(mid, elem, 60, 260, 60, 5, 1.0); game.shake(14); spr.play("d", 1.5)

## What it does one after another when it means it. Each leaves you somewhere the next one can reach, and after it there is time to hit back.
const COMBO := {"antler": [["a", "a"], ["b", "a"], ["c", "b"], ["b", "c", "a"]], "lure": [["a", "a"], ["b", "a"], ["c", "b"], ["b", "c", "a"]], "kiln": [["a", "a"], ["a", "c"], ["b", "a"], ["b", "b", "c"]], "roc": [["a", "a"], ["c", "a"], ["b", "a"], ["a", "c", "a"]]}
var under := 0.0        ## where it went in
var worn := 0.0         ## how much longer it needs afterwards
func _dmg() -> float: return cfg.dmg * (1 + (level - 1) * 0.085)
func _box(x0: float, x1: float, y0: float, y1: float) -> Rect2: return Rect2(position.x + (x0 if spr.face > 0 else -x1), position.y - y1, x1 - x0, y1 - y0)

func _move(dt: float, d: float) -> void:
	var a := absf(d); spr.face = 1 if d > 0 else -1; var want: float = cfg.near
	if rest <= 0 and game.hero.state != "down": _attack(a); return
	var v: float = cfg.speed * (1.3 if angry else 1.0); vel.x = move_toward(vel.x, signf(d) * v if a > want + 20 else -signf(d) * v * 0.7 if a < want - 50 else 0.0, dt * 340)
	if absf(vel.x) > 8 or cfg.has("fly"): spr.play("run", 0.9 * cfg.speed / maxf(30, absf(vel.x)) if not cfg.has("fly") else 0.8, true, false)
	else: spr.play("idle", 1.4, true, false)

func _attack(a: float) -> void:
	var opts := ["a", "b", "c"]; if a > 190: opts = {"antler": ["a", "b"], "lure": ["b", "c"], "kiln": ["b", "a"], "roc": ["a", "c"]}[kind]
	if angry: opts.append_array({"antler": ["cage", "feed"], "lure": ["dark", "pull"], "kiln": ["vents", "coals"], "roc": ["storm", "gap"]}[kind])
	if last_stand: opts.append({"antler": "vents", "lure": "gap", "kiln": "gap", "roc": "closing"}[kind])
	if kind == "antler" and game.foes.size() > 1: opts.erase("feed")
	if game.opts.has("only"): opts = [game.opts.only, game.opts.only]; last = ""; forced = []; chain = 0
	opts.erase(last); last = forced.pop_front() if forced.size() else opts[randi() % opts.size()] if opts.size() else game.opts.only; warn_(last if last.length() > 1 else kind + "_" + last)
	if chain <= 0 and forced.is_empty() and randf() < (0.35 if not angry else 0.7 if not last_stand else 1.0): # it has thought about this one
		var L: Array = COMBO[kind].filter(func(q): return q[0] == last); if L.size(): var q: Array = L.pick_random(); forced = q.slice(1); chain = forced.size(); worn = 0.35 * chain
	elif chain <= 0 and angry: chain = 1
	if last.length() > 1: _great(last); return
	act = last; hit = false; step = 0; from = position.x; _go("strike"); spr.play(act, cfg.secs[act] * (0.84 if angry else 1.0), false);

var last := ""
## What they only do once they are hurt.
func _great(what: String) -> void:
	var g := game.glow; var h := game.hero; var d := _dmg() * 0.85
	match what:
		"vents": pat_vents(d, "b")
		"closing", "cage": pat_closing(d, "d")
		"gap": pat_gap(d, "d", 3 if last_stand else 2)
		"feed": # it calls its young, and lives on them while they live
			perform("d", 1.6, [[0.42, func(): game.shake(12); game.sfx.hit("roots", 4); game.sfx.hit("roar", 1, 0.8); for s in [-1, 1]: game.spawn("spitter", "grass", clampf(position.x + s * 190, game.left + 40, game.right - 40), level)]])
		"dark": # the only light left is the one you should not follow
			forced = ["c", "a", "c"]; chain = 3; perform("d", 1.1, [[0.3, func(): game.dusk = 6.0; game.sfx.hit("roar", 2, 0.6)]])
		"pull": forced = ["a"]; chain = 1; perform("d", 1.7, [[0.2, func(): game.pull = [position.x + spr.face * 70, 1.35, 300.0]; game.sfx.hit("splash", 3, 0.5); game.lens.wave(mid, 300, -9, 1.2)], [0.7, func(): for i in 6: g.jet(position + Vector2(randf_range(-80, 80), 0), Vector2(0, -1), elem, 6, 260, 0.4, 420)]])
		"coals": perform("a", 1.4, [[0.56, func(): game.shake(14); game.sfx.hit("slam", 3); game.wave(position, elem, d); perform("a", 1.0, [[0.56, func(): game.shake(14); game.sfx.hit("slam", 3); game.wave(position, elem, d); perform("a", 1.1, [[0.56, func(): game.shake(16); game.sfx.hit("slam", 4); game.wave(position, elem, d); if last_stand: for i in 5: game.warn_at(h.position.x + (i - 2) * 70, 24, 0.8, elem, d)]])]])]])
		"storm": # whirlwinds, some fast and some slow
			perform("b", 2.2, [[0.15, func(): _twister(150)], [0.4, func(): _twister(250)], [0.65, func(): _twister(190)], [0.85, func(): if last_stand: _twister(300)]])
func _twister(v: float) -> void: game.sfx.hit("whoosh", 3, 0.6); var s := 1 if randf() < 0.5 else -1; game.rollers.append({"x": game.left + 10 if s > 0 else game.right - 10, "v": s * v, "t": 4.0, "elem": elem, "dmg": _dmg() * 0.8, "tall": true, "n": 0.0, "hit": false}); g_warn(game.left + 14 if s > 0 else game.right - 14)
func g_warn(x: float) -> void: game.glow.number(Vector2(x, 210), "!", Color("ffe9a8"), 24)

func _strike(_dt: float) -> void:
	if act == "script": vel = vel.move_toward(Vector2.ZERO, 400 * _dt); _perform(); _next(); return
	var k := spr.t; var f := spr.face; var g := game.glow; var h := game.hero; var dt := _dt
	match kind + "_" + act:
		"antler_d", "lure_d", "kiln_d", "roc_d": vel = vel.move_toward(Vector2.ZERO, 500 * dt); if k > 0.3 and k < 0.84: h.vel.x += signf(h.position.x - position.x) * 240 * dt; if randf() < dt * 16: game.shake(5); game.lens.wave(mid, 170, 4, 0.4) # you feel that one
		"antler_a": # lowers its head, and then the head arrives
			if k < 0.33:
				vel.x = move_toward(vel.x, -f * 34, 400 * dt); if randf() < dt * 30: game.lit.jet(position + Vector2(-f * 40, -4), Vector2(-f, -0.6), Color("6b6a5e"), 2, 160)
			elif k < 0.82:
				vel.x = f * (450 if angry else 390); if step == 0: step = 1; game.sfx.hit("roar", -2); game.shake(6)
				if randf() < dt * 50: g.burst(position + Vector2(-f * 30, -6), elem, 2, 120, 40, 4, 0.6); game.lit.jet(position + Vector2(-f * 40, -2), Vector2(-f, -0.5), Color("6b6a5e"), 1, 140)
				if not hit and _bite2(_box(40, 130, 0, 110), _dmg() * 1.2): hit = true
				if position.x < game.left + 40 and f < 0 or position.x > game.right - 40 and f > 0: vel.x = 0; spr.t = 0.88; game.shake(16); game.sfx.hit("slam", 2); g.ring(mid + Vector2(f * 90, 0), 90, elem, 0.5); if angry: _line(f * -1, 5)
			else: vel.x = move_toward(vel.x, 0, 1500 * dt)
		"antler_b": # up, and down, and the ground comes up to meet it
			vel.x = 0; if step == 0 and k > 0.545: step = 1; game.shake(18); game.lens.shock(2); game.sfx.hit("slam", 3); game.sfx.hit("roots", 1); g.ring(position + Vector2(f * 46, 0), 110, elem, 0.5, 0.25); _bite2(_box(10, 110, 0, 80), _dmg() * 1.2); _line(1, 6); _line(-1, 6)
		"antler_c": # hooks, and lets go everything caught in its antlers
			vel.x = f * 230 if k > 0.38 and k < 0.5 else move_toward(vel.x, 0, 700 * dt); if step == 0 and k > 0.45:
				step = 1; game.sfx.hit("whoosh", 2, 0.5); g.sweep("frond", position + Vector2(f * 60, -84), f, elem, 1.5, 0.4); _bite2(_box(20, 150, 0, 170), _dmg())
				for i in 9 if angry else 6: var a := -0.95 + i * 0.22; game.shoot({"p": position + Vector2(f * 90, -130), "v": Vector2(f * cos(a), sin(a) * 0.7 + 0.2) * 250, "g": 150.0, "elem": elem, "dmg": _dmg() * 0.6, "mine": false, "r": 8, "life": 3.0})
		"lure_a": # it does not chew
			if k < 0.36: vel = vel.move_toward(Vector2(-f * 70, -10), 500 * dt)
			elif k < 0.6:
				if step == 0: step = 1; vel = (h.mid - mid).normalized() * (480 if angry else 400); game.sfx.hit("whoosh", 2, 0.5)
				if not hit and _bite2(_box(0, 92, 40, 140), _dmg() * 1.3): hit = true
			else: vel = vel.move_toward(Vector2.ZERO, 900 * dt); if step == 1: step = 2; game.shake(8); game.sfx.hit("punch", 2, 0.5)
		"lure_b": # the light gets very bright
			vel = vel.move_toward(Vector2.ZERO, 400 * dt); var n := 7 if angry else 5
			if k > 0.34 and step < n and k > 0.34 + step * 0.07: var p := position + Vector2(f * 96, -160); var a := (h.mid - p).angle() + (step - (n - 1) / 2.0) * 0.17; game.shoot({"p": p, "v": Vector2.from_angle(a) * 235, "elem": elem, "dmg": _dmg() * 0.6, "mine": false, "r": 9, "life": 3.0}); g.ring(p, 26, elem, 0.25); game.sfx.hit("splash", -5, 1.3); step += 1
		"lure_c": # up, over, and in, head first; you can see where it is going; and then it is there
			var g0 := float(game.world.ground(position.x)); vel = Vector2.ZERO
			if k < 0.13:
				position.y -= 210 * dt * (1 - k / 0.13); if step == 0: step = 1; game.sfx.hit("splash", -2, 0.7); under = position.x; g.pool(Vector2(position.x + f * 34, g0), elem, 92, cfg.secs.c * 0.42)
			elif k < 0.36:
				var u := (k - 0.13) / 0.23; position.x += f * 150 * dt * (1 - u); position.y += (120 + 900 * u) * dt
				if step == 1 and position.y > g0 + 6: step = 2; game.shake(9); game.sfx.hit("splash", 4, 0.6); for i in range(-4, 5): g.jet(Vector2(position.x + f * 20 + i * 12, g0), Vector2(i * 0.12, -1), elem, 7, 330, 0.25, 460)
			elif k < 0.55: # nothing to be seen of it but the wake
				if step < 3: step = 3; under = position.x; goal = clampf(h.position.x + h.vel.x * 0.35, game.left + 70, game.right - 70); game.warn_at(goal, 62, cfg.secs.c * 0.19, elem, _dmg() * 0.4); g.pool(Vector2(goal, game.world.ground(goal)), elem, 104, cfg.secs.c * 0.5)
				var u := smoothstep(0.36, 0.53, k); var x := lerpf(under, goal, u); position.x = x; position.y = game.world.ground(x) + 165.0; spr.face = 1 if goal > under else -1
				for i in 2: g.jet(Vector2(x + randf_range(-16, 16), game.world.ground(x)), Vector2(-spr.face * 0.5, -1), elem, 2, 190, 0.4, 460)
				if fmod(k, 0.02) < dt / cfg.secs.c: g.spikes(Vector2(x, game.world.ground(x)), elem, 24, 0.35, 8); game.shake(2)
			else:
				if step == 3: step = 4; game.shake(16); game.sfx.hit("splash", 4, 0.5); game.sfx.hit("roar", -2); game.lens.wave(Vector2(position.x, g0), 200, 8, 0.5); for i in range(-6, 7): g.jet(Vector2(position.x + i * 14, g0), Vector2(i * 0.09, -1), elem, 9, 460 - absi(i) * 22, 0.2, 460)
				if k < 0.70: position.y = move_toward(position.y, g0 - 82, (1150 - 2600 * (k - 0.55)) * dt) # out of it, all the way
				else: position.y = move_toward(position.y, g0 - cfg.fly, 190 * dt)
				if not hit and k < 0.72 and _bite2(Rect2(position.x - 66, position.y - 150, 132, 150), _dmg() * 1.3): hit = true
				if angry and step == 4 and k > 0.76: step = 5; game.wave(Vector2(position.x, g0), elem, _dmg() * 0.7)
				if k < 0.8 and randf() < dt * 50: g.jet(Vector2(position.x + randf_range(-40, 40), position.y - 30), Vector2(0, 1), elem, 2, 90, 0.3, 460)
			spr.floor_ = game.world.ground(position.x) - position.y + 1
		"kiln_a": # both fists
			vel.x = move_toward(vel.x, f * 40 if k < 0.5 else 0.0, 300 * dt); if step == 0 and k > 0.555: step = 1; game.shake(20); game.sfx.hit("slam", 4); game.lens.shock(2); var x := position.x + f * 92; g.ring(Vector2(x, position.y), 150, elem, 0.5, 0.25); g.pillar(Vector2(x, position.y), elem, 0.5, 40); _bite2(_box(-40, 130, 0, 90), _dmg() * 1.4); game.wave(Vector2(x, position.y), elem, _dmg() * 0.8)
		"kiln_b": # the chimneys clear
			vel.x = move_toward(vel.x, 0, 300 * dt); var n := 9 if angry else 6
			if k > 0.42 and step < n and k > 0.42 + step * 0.055: var p := position + Vector2(-34 if step % 2 else 31, -190); var to := h.position.x + (step - n / 2.0) * 34 + h.vel.x * 0.4; game.shoot({"p": p, "v": Vector2((to - p.x) / 1.25, -300), "g": 620.0, "elem": elem, "dmg": _dmg() * 0.7, "mine": false, "r": 10, "life": 3.0, "burns": true}); g.jet(p, Vector2(0, -1), elem, 12, 260, 0.4, -40); game.sfx.hit("fire", -2, 0.7); game.shake(3); step += 1
		"kiln_c": # opens the door
			vel.x = f * 26 if k > 0.42 and k < 0.86 else move_toward(vel.x, 0, 300 * dt)
			if k > 0.4 and k < 0.88:
				if step == 0: step = 1; game.sfx.hit("wildfire", 3, 0.7); game.sfx.hit("roar", -1)
				var L := 215.0 if angry else 175.0; g.jet(position + Vector2(f * 14, -70), Vector2(f, 0.05), elem, 9, L * 2.4, 0.22, -20); game.heat.append([position + Vector2(f * 110, -70), 0.1]); if randf() < dt * 20: game.shake(4)
				_bite2(_box(20, L, 24, 118), _dmg() * 0.8)
		"roc_a": # folds, and falls on you
			if k < 0.32: vel = vel.move_toward(Vector2(-f * 40, -190), 900 * dt)
			elif k < 0.84:
				if step == 0: step = 1; var to := Vector2(h.position.x - position.x, h.mid.y - mid.y + 26); vel = to.normalized() * (600 if angry else 520); vel.y = maxf(vel.y, 120); game.sfx.hit("whoosh", 4, 0.6); game.sfx.hit("roar", -4, 1.7)
				if position.y > game.world.ground(position.x) - 24: position.y = game.world.ground(position.x) - 24; vel.y = -30; if randf() < dt * 60: game.lit.jet(position, Vector2(-f, -0.6), Color("c8bcd0"), 3, 200)
				if randf() < dt * 60: g.jet(mid, -vel.normalized(), elem, 1, 160, 0.4, 0)
				if not hit and _bite2(_box(-20, 84, 10, 120), _dmg() * 1.2): hit = true
			else: vel = vel.move_toward(Vector2(f * 60, -240), 1100 * dt)
		"roc_b": # beats, and you go where the air goes
			vel = vel.move_toward(Vector2(-f * 20, 0), 400 * dt)
			if k > 0.18 and k < 0.92:
				h.vel.x += f * (900 if angry else 700) * dt * (1.0 if signf(h.position.x - position.x) == f else 0.0); if randf() < dt * 70: g.bits.append([position.x + f * randf_range(20, 90), position.y - randf_range(0, 150), f * randf_range(380, 560), randf_range(-14, 14), 0.8, 0.8, 3.0, elem, 0.0, 0.2])
				if step < (6 if angry else 4) and k > 0.24 + step * 0.13: step += 1; game.sfx.hit("whoosh", 1, 0.7); game.shoot({"p": mid + Vector2(f * 50, randf_range(-20, 40)), "v": Vector2(f * 320, (h.mid.y - mid.y) * 0.9), "elem": elem, "dmg": _dmg() * 0.6, "mine": false, "r": 10, "life": 2.4})
		"roc_c": # one beat, and every feather it can spare
			vel = vel.move_toward(Vector2(0, -60 if k < 0.5 else 0), 500 * dt); if step == 0 and k > 0.5:
				step = 1; game.shake(8); game.sfx.hit("whoosh", 4, 0.5); var n := 13 if angry else 9
				for i in n: var a := PI * (0.12 + 0.76 * i / (n - 1.0)); game.shoot({"p": mid + Vector2(0, 10), "v": Vector2(cos(a), sin(a)) * 270, "elem": elem, "dmg": _dmg() * 0.55, "mine": false, "r": 8, "life": 2.6})
				if angry: for i in range(-2, 3): game.warn_at(h.position.x + i * 74, 26, 0.9, elem, _dmg() * 0.7)
	if spr.done: rest = randf_range(cfg.rest[0], cfg.rest[1]) * (0.7 if angry else 1.0) + (worn if chain <= 0 else 0.0); if chain <= 0: worn = 0.0
	if state == "strike" and spr.done: spr.modulate.a = 1; _go("move"); _next()

## One after another, when it is angry: no time to stand and hit it.
func _next() -> void: if state == "move" and chain > 0: chain -= 1; rest = 0.12

## Roots that break the ground in a row, further and further out.
func _line(way: int, n: int) -> void:
	for i in range(1, n): var x := position.x + way * (40 + i * 50.0); if x > game.left and x < game.right: game.warn_at(x, 22, 0.24 + i * 0.13, elem, _dmg() * 0.8)

func _bite2(box: Rect2, dmg: float) -> bool:
	if not box.intersects(Rect2(game.hero.position.x - 9, game.hero.position.y - game.hero.kit.tall, 18, game.hero.kit.tall)): return false
	game.hero.hurt(dmg, position.x, elem); return true

func _hover(dt: float) -> void:
	ground = false
	if state == "strike" and act == "c" and kind == "lure": return
	if state != "strike":
		var want = float(game.world.ground(position.x)) - cfg.fly + sin(t * 2.0) * 7; vel.y = move_toward(vel.y, clampf((want - position.y) * 3, -170, 170), dt * 600)
	position.x = clampf(position.x + vel.x * dt, game.left + 40, game.right - 40); position.y = clampf(position.y + vel.y * dt, game.world.ground(position.x) - 230.0, game.world.ground(position.x) - 4.0)

func _turn() -> void:
	if angry and not last_stand and hp <= top * 0.25: last_stand = true; phase = 2; game.dusk = 1.4; game.shake(16); game.sfx.hit("roar", 4, 0.7); game.lens.shock(5); game.flash(0.3, Elements.color(elem, 2)); game.title_text("ITS LAST STAND", elem); game.glow.burst(mid, elem, 80, 330, 60, 5, 1.0); rest = 0.3; return
	if angry or hp > top * 0.5: return
	angry = true; phase = 1; held = 0; mark = ""; act = "d"; step = 0; hit = false; forced = []; chain = 0; _go("strike"); spr.play("d", cfg.secs.d); game.shake(16); game.stop(0.12); game.sfx.hit("roar", 3); game.lens.shock(4); game.flash(0.3, Elements.color(elem, 2)); game.glow.ring(mid, 190, elem, 0.7); game.glow.burst(mid, elem, 70, 330, 60, 5, 1.0); game.title_text(cfg.rage, elem)
func tick(dt: float) -> void:
	super(dt)
	if kind == "lure": spr.floor_ = game.world.ground(position.x) - position.y + 3 # what is under the ground is under the ground
	if state == "dead": return
	if kind == "antler" and game.foes.size() > 1 and hp < top: hp = minf(top, hp + top * 0.012 * dt * (game.foes.size() - 1)); if randf() < dt * 20: game.glow.burst(mid + Vector2(randf_range(-50, 50), 20), "grass", 1, 40, 60, 3, 0.9, -20)
	if last_stand and randf() < dt * 30: game.glow.jet(mid + Vector2(randf_range(-60, 60), randf_range(-30, 40)), Vector2(0, -1), elem, 1, 90, 0.5, -30)
	if kind == "kiln" and held <= 0 and not open_(): spr.tint = Color(0.1, 0.09, 0.12, 0.16)
	elif kind == "kiln": spr.tint = Color(0, 0, 0, 0)
## The Kiln is brick all round, until it opens its door or loses its balance.
func open_() -> bool: return kind != "kiln" or broken or held > 0 or state == "strike" and (act == "c" or spr.t > 0.55)
func take(dmg: float, push: float, heavy: bool, from_x: float) -> void: super(dmg if open_() else dmg * 0.5, push, heavy, from_x)

func hold(secs: float) -> void:
	if state == "strike" and act == "c" and kind == "lure": return # nothing to take hold of
	super(secs)
	if held > 0: spr.modulate.a = 1
