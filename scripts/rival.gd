class_name Rival
extends Foe
## One of the other heroes, who will walk with you once you have beaten them. They fight with their own
## moves, slip away when you crowd them, and at half their strength they become what they can become.
var loose := false
var crowd := 0.0        ## how much they have been hit just now
var slip := 0.0         ## out of reach while they dash
var last := ""
var ease_ := 1.0
## You cannot bring anyone else to this fight, so whoever has the upper hand by nature holds back.
static func fair(yours: String, theirs: String) -> float: return 0.68 if Elements.matchup(yours, theirs) < 1 else 1.0

func setup(g: Game, k: String, _e: String, x: float, lv := 1) -> void:
	born = g.clock; game = g; kind = k; cfg = Kit.RIVALS[k]; elem = Kit.HEROES[k].elem; level = lv; ease_ = fair(g.hero.kit.elem, elem); top = cfg.hp * (1 + (lv - 1) * 0.17) * ease_ * Kit.GREAT; hp = top; position = Vector2(x, 300); add_child(spr); spr.setup(k); spr.face = -1; rest = 1.4; state = "in"; t = 0; game.glow.burst(mid, elem, 40, 220, 60, 4, 0.8)

func _dmg(z := 1.0) -> float: return cfg.dmg * z * ease_ * (1 + (level - 1) * 0.085) * (1.2 if loose else 1.0)
func _c() -> Vector2: return position + Vector2(0, -28)
func _hit(reach: float, dmg: float, both := false, tall := 74.0) -> void: _bite(Rect2(position.x - (reach if both or spr.face < 0 else 12.0), position.y - tall, reach + (reach if both else 12.0), tall + 8), dmg)

func tick(dt: float) -> void:
	crowd = maxf(0, crowd - dt * 1.6); slip -= dt
	super(dt)
	if loose and state != "dead" and randf() < dt * 24: game.glow.jet(mid + Vector2(randf_range(-14, 14), randf_range(-10, 24)), Vector2(0, -1), elem, 1, 90, 0.5, -30)

func _move(dt: float, d: float) -> void:
	var a := absf(d); spr.face = 1 if d > 0 else -1; var near: float = cfg.near
	if rest <= 0 and game.hero.state != "down" and ground: _choose(a); return
	if goal_t <= 0: goal_t = randf_range(0.4, 0.9); goal = near * randf_range(0.7, 1.5)
	var v: float = cfg.speed * (1.25 if loose else 1.0); vel.x = move_toward(vel.x, signf(d) * v if a > goal + 14 else -signf(d) * v * 0.8 if a < goal - 30 else 0.0, dt * 900)
	if absf(vel.x) > 10: spr.play("run", 0.56 * v / maxf(50, absf(vel.x)), true, false)
	else: spr.play("idle", 1.1, true, false)

## Away from the crowd, or through it.
func _dash(way: float) -> void: slip = 0.32; vel = Vector2(way * 420, -40); spr.play("dash", 0.24); game.sfx.hit("dash", -2); game.glow.ghost(spr, elem); game.glow.burst(mid, elem, 14, 170, 20, 3, 0.4); rest = 0.22; _go("move"); goal_t = 0.2

func _choose(a: float) -> void:
	var h := game.hero; var f := spr.face; var g := game.glow; var far := a > 150
	var opts: Array = {"ashka": ["string", "comet", "road", "star"], "maren": ["whips", "spears", "wall", "tide"], "linden": ["vines", "leaves", "roots", "seeds"], "kestrel": ["fans", "gust", "blades", "stoop"], "juno": ["string", "sky", "gust", "vents"], "morrow": ["whips", "graves", "blades", "drag"]}[kind]
	if loose: opts = {"ashka": ["string", "comet", "meteor", "hail", "vents"], "maren": ["thrust", "arms", "drag", "tide", "spears"], "linden": ["fists", "briar", "grove", "leaves", "closing"], "kestrel": ["fans", "blades", "stoop", "twister", "gap"], "juno": ["string", "sky", "vents", "blades", "gap"], "morrow": ["whips", "graves", "drag", "closing", "blades"]}[kind]
	if far: opts = opts.filter(func(o): return o not in ["string", "wall", "fists", "briar", "fans"])
	opts.erase(last); last = opts[randi() % opts.size()]; warn_(last)
	match last:
		"string": # three, and the third is both ways
			perform("punch1", 0.95, [[0.18, func(): vel.x = f * 150; g.pic("blow", _c() + Vector2(f * 24, 0), f, elem, 0.7, 0.2, Vector2(f * 30, 0)); _hit(64, _dmg(0.6))], [0.45, func(): spr.play("punch2" if spr.info.moves.has("punch2") else "fan2", 0.5); spr.t = 0.42; vel.x = f * 150; g.pic("blow", _c() + Vector2(f * 24, -4), f, elem, 0.7, 0.2, Vector2(f * 30, 0)); _hit(64, _dmg(0.6))], [0.8, func(): g.sweep("wings", _c(), f, elem, 1.25 if loose else 0.95, 0.4); game.sfx.hit(Sfx.VOICE[Elements.FAMILY[elem]], 0); _hit(92, _dmg(), true)]])
		"comet": perform("comet", 0.9, [[0.3, func(): vel.x = f * 520; slip = 0.4; game.sfx.hit("dash", 2)], [0.42, func(): g.sweep("claws", _c() + Vector2(f * 20, 0), f, elem, 1.3, 0.34); _hit(80, _dmg(1.1), true)], [0.6, func(): vel.x *= 0.2]])
		"road": perform("blast", 1.0, [[0.35, func(): game.sfx.hit("wildfire", 0); for i in 8: game.warn_at(position.x + f * (50 + i * 38), 22, 0.35 + i * 0.09, elem, _dmg(0.8))]])
		"star": # up, out of sight, and down where you are standing
			perform("upper", 1.3, [[0.2, func(): vel.y = -560; ground = false; slip = 0.8; game.sfx.hit("whoosh", 2, 0.6)], [0.55, func(): position.x = clampf(h.position.x, game.left + 30, game.right - 30); game.warn_at(position.x, 54, 0.32, elem, _dmg(1.2))], [0.6, func(): vel.y = 700]])
		"meteor": perform("meteor", 1.4, [[0.52, func(): game.shake(18); game.sfx.hit("slam", 4); g.pillar(position + Vector2(f * 50, 0), elem, 0.6, 30); _hit(120, _dmg(1.4)); game.wave(position + Vector2(f * 40, 0), elem, _dmg(0.8))], [0.75, func(): if hp < top * 0.25: game.wave(position, elem, _dmg(0.8))]])
		"hail": perform("roar" if spr.info.moves.has("roar") else "burst", 1.5, [[0.35, func(): game.sfx.hit("roar", 2); g.sweep("nova", _c() + Vector2(0, -30), f, elem, 1.2, 0.5); for i in 9: var to := h.position.x + (i - 4) * 46.0; game.shoot({"p": position + Vector2(0, -130), "v": Vector2((to - position.x) / 1.3, -330), "g": 640.0, "elem": elem, "dmg": _dmg(0.7), "mine": false, "r": 10, "life": 3.0, "burns": true})]])
		"whips": perform("whip1", 1.0, [[0.24, func(): g.whip(position + Vector2(f * 14, -36), position + Vector2(f * 130, -24), elem, 0.32, -f); game.sfx.hit(Sfx.VOICE[Elements.FAMILY[elem]], -2); _hit(130, _dmg(0.8), false, 60)], [0.7, func(): spr.play("whip2", 0.5); spr.t = 0.7; g.whip(position + Vector2(f * 14, -36), position + Vector2(f * 150, -14), elem, 0.32, f); _hit(150, _dmg(0.8), false, 40)]])
		"spears": perform("lance", 1.1, [[0.3, func(): _spear(0)], [0.5, func(): _spear(1)], [0.7, func(): _spear(2)], [0.86, func(): if loose: _spear(3)]])
		"wall": perform("raise", 1.0, [[0.4, func(): game.sfx.hit("splash", 2); g.sweep("koi", _c(), f, elem, 1.2, 0.5); for i in range(-3, 4): g.spikes(position + Vector2(i * 28, 0), elem, 46 - absi(i) * 6, 0.6); _hit(104, _dmg(), true); if absf(h.position.x - position.x) < 130: h.vel.x = signf(h.position.x - position.x) * 330]])
		"tide": perform("crash", 1.3, [[0.35, func(): game.wave(position, elem, _dmg(0.8)); game.sfx.hit("splash", 3, 0.6)], [0.75, func(): game.wave(position, elem, _dmg(0.8))]])
		"thrust": perform("lance", 0.95, [[0.42, func(): vel.x = f * 300; g.shapes.append({"kind": "beam", "p": _c(), "q": _c() + Vector2(f * 170, 0), "elem": elem, "t": 0.0, "len": 0.3}); game.sfx.hit("whoosh", 3, 0.6); _hit(178, _dmg(1.2))], [0.7, func(): vel.x = 0]])
		"arms": perform("undertow", 1.8, [[0.2, func(): game.sfx.hit("roar", 1); _columns(0)], [0.5, func(): _columns(1)], [0.8, func(): _columns(0)]])
		"drag": # it all comes to her, and then she brings it down
			perform("crash", 1.8, [[0.05, func(): game.pull = [position.x, 1.1, 330.0]; game.lens.wave(mid, 300, -8, 1.0); game.sfx.hit("splash", 3, 0.5)], [0.52, func(): game.shake(16); g.sweep("kraken", position + Vector2(0, -27), f, elem, 1.3, 0.6); game.sfx.hit("slam", 3); _hit(120, _dmg(1.5), true, 120)]])
		"vines": perform("lash", 0.95, [[0.4, func(): g.vine(position + Vector2(f * 16, -30), position + Vector2(f * 160, -22), 0.4, elem, 5.0); game.sfx.hit("leaf"); _hit(160, _dmg(0.9), false, 50)], [0.75, func(): g.sweep("frond", _c(), f, elem, 1.1, 0.34); _hit(90, _dmg(0.8))]])
		"leaves": perform("cast1", 1.1, [[0.3, func(): _fan(5 if not loose else 7, 280)], [0.65, func(): _fan(4 if not loose else 6, 320)]])
		"roots": perform("plant", 1.1, [[0.4, func(): game.sfx.hit("roots", 2); for i in 7: game.warn_at(position.x + f * (44 + i * 44), 24, 0.35 + i * 0.1, elem, _dmg(0.8))]])
		"seeds": perform("plant", 1.0, [[0.4, func(): for i in 5: game.shoot({"p": _c(), "v": Vector2(f * (60 + i * 62), -300), "g": 620.0, "elem": elem, "dmg": _dmg(0.7), "mine": false, "r": 8, "life": 3.0, "burns": true})], [0.5, func(): _dash(-f)]])
		"fists": perform("lash", 1.1, [[0.4, func(): vel.x = f * 260; game.shake(8); game.sfx.hit("punch", 3, 0.6); _hit(110, _dmg(1.1), false, 120)], [0.8, func(): spr.play("slam", 0.7); spr.t = 0.5; game.shake(14); game.sfx.hit("slam", 3); for i in 4: g.spikes(position + Vector2(f * (40 + i * 26), 0), elem, 52 - i * 6, 0.6); _hit(130, _dmg(1.2))]])
		"briar": perform("sweep", 1.0, [[0.45, func(): g.sweep("briars", _c() + Vector2(0, 14), f, elem, 1.3, 0.5); game.sfx.hit("roots", 3); _hit(120, _dmg(1.1), true)]])
		"grove": perform("oak", 1.7, [[0.4, func(): game.sfx.hit("roots", 4); game.shake(10); for i in 9: var x: float = game.left + 40 + i * 70; if absf(x - h.position.x) > 30 or i % 2 == 0: game.warn_at(x, 24, 0.55 + 0.12 * (i % 3), elem, _dmg(0.9))], [0.75, func(): g.tree(position + Vector2(f * 60, 0), 120, 1.6)]])
		"fans": perform("fan1", 1.0, [[0.22, func(): vel.x = f * 210; g.sweep("gust", _c(), f, elem, 1.25 if loose else 1.1, 0.3); game.sfx.hit("gust"); _hit(96, _dmg(0.7), false, 60)], [0.55, func(): spr.play("fan2", 0.5); spr.t = 0.36; vel.x = f * 210; g.sweep("gust", _c(), f, elem, 1.25 if loose else 1.1, 0.3); game.sfx.hit("gust", 0, 1.2); _hit(96, _dmg(0.7), false, 60)], [0.8, func(): spr.play("gyre", 0.5); spr.t = 0.3; g.sweep("cyclone", _c(), f, elem, 1.25 if loose else 1.1, 0.4); _hit(100, _dmg(0.8), true, 80)]])
		"gust": perform("gale", 0.95, [[0.36, func(): vel.x = f * 540; slip = 0.35; game.sfx.hit("gust", 3, 0.7); g.sweep("gust", _c() + Vector2(f * 20, 0), f, elem, 1.4, 0.34); _hit(120, _dmg(1.1), false, 60); h.vel.x += f * 260], [0.62, func(): vel.x *= 0.15]])
		"blades": perform("gale" if spr.info.moves.has("gale") else "lance", 1.2, [[0.3, func(): _edges(3)], [0.55, func(): _edges(2)], [0.8, func(): _edges(4 if loose else 3)]])
		"stoop": # gone up, and coming down
			perform("loft", 1.3, [[0.2, func(): vel.y = -600; ground = false; slip = 0.8; game.sfx.hit("gust", 2, 0.7)], [0.5, func(): position.x = clampf(h.position.x, game.left + 30, game.right - 30); game.warn_at(position.x, 46, 0.36, elem, _dmg(1.1)); game.sfx.hit("screech", 0)], [0.6, func(): vel.y = 760], [0.86, func(): if loose: game.wave(position, elem, _dmg(0.7))]])
		"twister": perform("roar", 1.6, [[0.3, func(): game.sfx.hit("gale", 2); _whirl(170)], [0.55, func(): _whirl(240)], [0.8, func(): _whirl(200)]])
		"sky": perform("raise", 1.5, [[0.2, func(): game.sfx.hit("thunder", -4, 1.4); for i in 6: game.warn_at(clampf(h.position.x + (i - 2.5) * 62, game.left + 20, game.right - 20), 24, 0.55 + 0.12 * absi(i - 2), elem, _dmg(0.8))], [0.55, func(): for i in 5: game.warn_at(clampf(h.position.x + (i - 2) * 62, game.left + 20, game.right - 20), 24, 0.6, elem, _dmg(0.8))]])
		"graves": perform("raise", 1.5, [[0.2, func(): game.sfx.hit("gloom", 2, 0.7); game.warn_at(h.position.x, 44, 0.6, elem, _dmg(1.1))], [0.45, func(): for s_ in [-1, 1]: game.warn_at(h.position.x + s_ * 90, 40, 0.6, elem, _dmg())], [0.7, func(): game.warn_at(h.position.x, 44, 0.6, elem, _dmg(1.1))]])
		"gap": pat_gap(_dmg(0.9), "roar")
		"vents": pat_vents(_dmg(0.9), "roar" if loose else "blast" if spr.info.moves.has("blast") else "raise")
		"closing": pat_closing(_dmg(0.9), "roar")

func _edges(n: int) -> void: var h := game.hero; var a := (h.mid - _c()).angle(); game.sfx.hit("gust", 1, 1.2); for i in n: game.shoot({"p": _c() + Vector2(spr.face * 18, 0), "v": Vector2.from_angle(a + (i - (n - 1) / 2.0) * 0.26) * 360, "elem": elem, "dmg": _dmg(0.6), "mine": false, "r": 11, "life": 2.0})
func _whirl(v: float) -> void: var s := 1 if game.hero.position.x > position.x else -1; game.rollers.append({"x": position.x + s * 40, "v": s * v, "t": 3.0, "elem": elem, "dmg": _dmg(0.8), "tall": true, "n": 0.0, "hit": false})
func _spear(n: int) -> void: var h := game.hero; var to := (h.mid - _c()).normalized().rotated([0.0, -0.09, 0.09, 0.0][n]); game.shoot({"p": _c() + to * 24, "v": to * 400, "elem": elem, "dmg": _dmg(0.7), "mine": false, "r": 9, "life": 2.0}); game.sfx.hit("splash", -4, 1.3)
func _fan(n: int, v: float) -> void: var h := game.hero; var a := (h.mid - _c()).angle(); game.sfx.hit("leaf", 2); for i in n: game.shoot({"p": _c() + Vector2(spr.face * 14, 0), "v": Vector2.from_angle(a + (i - (n - 1) / 2.0) * 0.17) * v, "elem": elem, "dmg": _dmg(0.6), "mine": false, "r": 8, "life": 2.2})
func _columns(odd: int) -> void: for i in 5: game.warn_at(game.left + 60 + i * 128 + odd * 64, 34, 0.5, elem, _dmg(0.9))

func _strike(dt: float) -> void: vel.x = move_toward(vel.x, 0, dt * 260); _perform()

func take(dmg: float, push: float, heavy: bool, from_x: float) -> void:
	if slip > 0: game.tally.say(mid + Vector2(0, -40), "MISS", Color("c8c4d0"), 12); return
	crowd += 0.4; super(dmg, push * 0.4, heavy, from_x)
	if state != "dead" and held <= 0 and crowd > 1.9 and ground and state != "in": crowd = 0; ev = []; _dash(-signf(game.hero.position.x - position.x) if position.x > game.left + 90 and position.x < game.right - 90 else signf(game.hero.position.x - position.x))

## Half way down, nothing is held back.
func _turn() -> void:
	if loose or hp > top * 0.5: return
	loose = true; phase = 1; elem = Elements.EVOLVED[Kit.HEROES[kind].elem]; held = 0; broken = false; mark = ""; ev = []; crowd = 0; vel = Vector2.ZERO; var f := spr.face; spr.setup(kind + "_x"); spr.face = f; game.dusk = 1.2; game.shake(18); game.flash(0.5, Elements.color(elem, 2)); game.sfx.hit("transform", 3); game.sfx.hit("roar", 3); game.lens.shock(5); game.glow.change(position, Kit.HEROES[kind].elem, elem, 1.1, 0.42); game.blaze(mid, elem, 1.8); game.glow.burst(mid, elem, 80, 330, 60, 5, 1.0); game.title_text(Kit.HEROES[kind].form, elem)
	for i in 6: game.later(0.1 + i * 0.07, func(): for s in [-1, 1]: game.glow.spikes(position + Vector2(s * (30 + i * 34), 0), elem, 50, 0.6))
	perform("roar", 1.5, [[0.45, func(): game.shake(14); game.blaze(mid, elem, 2.0); game.lens.shock(4); if absf(game.hero.position.x - position.x) < 150: game.hero.vel.x = signf(game.hero.position.x - position.x) * 420]])
func reel() -> void: # down on one knee
	spr.hold("hurt", 0.5)
## They do not die of it.
func die(dir: float) -> void: super(dir); spr.setup(kind); spr.face = -1 if dir > 0 else 1; spr.play("fall", 0.6)
