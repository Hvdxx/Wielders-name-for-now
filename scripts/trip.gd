class_name Trip
extends Node2D
## A run: one hero, one element, room after room to the Warden. Each room is a stretch of one of the lands with the ways out shut. Clear it, take
## what it gives, and choose the next door by what is waiting behind it. Fall and it is over, but what your element found is yours to spend.
## The first half is rules with no scenes, for the tests; the state of a run is in Save.run.trip, so that it can be left and gone back to.

const LANDS := ["gloam", "hollow", "cinder", "sky", "spire"]
const ROOMS := 5                                 ## to a land, and the last is whoever owns it
const BOSS := {"gloam": "antler", "hollow": "lure", "cinder": "kiln", "sky": "roc", "spire": "warden"}
const HALF := 430.0                              ## how far a room goes each way from its middle
## What can be behind a door: what you do there, and what it gives.
const DOORS := {
	"gift": {"name": "A gift", "say": "Fight, then choose something for your element"},
	"art": {"name": "A new move", "say": "Fight, then learn a move"},
	"hard": {"name": "Hard fight", "say": "Reavers. Better gifts if you live"},
	"fire": {"name": "A fire", "say": "Rest, and make one gift stronger"},
	"shrine": {"name": "A shrine", "say": "A riddle, its keeper, and a crystal"},
	"proving": {"name": "A proving", "say": "Win a new weapon"},
	"duel": {"name": "Another wielder", "say": "Beat them and take a mythic gift"},
	"boss": {"name": "", "say": "There is no way round"},
}
static func total() -> int: return LANDS.size() * ROOMS
static func land_of(n: int) -> String: return LANDS[clampi(n / ROOMS, 0, LANDS.size() - 1)]
static func is_boss(n: int) -> bool: return n % ROOMS == ROOMS - 1
## How strong you are in the nth room, and how strong they are.
static func level(n: int) -> int: return 1 + int(n * 0.72)
static func foes(n: int) -> int: return 1 + int(n * 0.52 + n * n * 0.011)
## The waves of a room.
static func plan(n: int, hard := false) -> Array:
	var out := []; for w in (2 if n < ROOMS else 3): out.append({"n": mini(40, 6 + w * 3 + int(n * 1.0)) - (3 if hard else 0), "live": mini(20, 6 + w * 2 + int(n * 0.45))})
	return out
## What the doors out of a room lead to. n: the room they lead into. T: the run so far.
static func doors(n: int, T: Dictionary, r: RandomNumberGenerator) -> Array:
	if n >= total(): return []
	if is_boss(n): return ["boss"]
	var k := n % ROOMS; var out := []; var bag := ["gift", "gift", "art", "art"]
	if k == 3: out.append("fire") # always, before whoever owns the land
	if k in [1, 2]:
		if int(T.shrines) <= n / ROOMS: bag.append_array(["shrine", "shrine"])
		if T.arms_won.size() < 2 and n >= 2 and int(T.provings) <= n / ROOMS / 2: bag.append_array(["proving", "proving"])
		if n > ROOMS and int(T.duels) < n / ROOMS: bag.append_array(["duel"])
	if n > 2: bag.append("hard")
	if T.get("kind", "") in ["duel", "proving", "shrine", "hard"]: bag = bag.filter(func(q): return q != T.kind) # not the same again straight away
	while out.size() < (3 if k in [1, 2] else 2): var q: String = bag.pick_random() if r == null else bag[r.randi_range(0, bag.size() - 1)]; if q not in out: out.append(q)
	return out
static func fresh(e: String, seed_: int, meta: Dictionary) -> Dictionary:
	var h: Dictionary = meta.get("hearth", {}).get(e, {})
	return {"seed": seed_, "n": 0, "kind": "art", "phase": "", "doors": [], "gifts": {}, "shrines": 0, "provings": 0, "duels": 0, "arms_won": [], "met": [], "seen": [], "rolls": 1 + int(h.get("luck", 0)), "lives": int(h.get("last", 0)), "hp": 1.0, "at": 0.0, "offers": [], "kills": 0, "found": 0}
## Its own dice for each room, so that leaving and coming back changes nothing.
static func dice(T: Dictionary, salt := 0) -> RandomNumberGenerator: var r := RandomNumberGenerator.new(); r.seed = int(T.seed) * 131 + int(T.n) * 7919 + salt * 17; return r
## Somewhere in that land with room for it.
static func place(w: World, land: String, r: RandomNumberGenerator, not_near := INF) -> float:
	var g: Dictionary = World.REGIONS.filter(func(q): return q.land == land)[0]; var a := maxf(g.from, World.SKY0 if land == "sky" else World.X0) + HALF + 40; var b := minf(g.to, World.SKY1 if land == "sky" else World.X1) - HALF - 40; var best := (a + b) / 2; var least := 1e9
	for i in 24: # the most even of a good many
		var x := r.randf_range(a, b); var rough := 0.0; for q in 54: rough += absf(w.ground(x - HALF + q * 16) - w.ground(x - HALF + q * 16 + 16))
		if absf(x - not_near) < 700: rough += 400
		if World.CAMPS.any(func(c): return absf(c - x) < 200): rough += 150
		if rough < least: least = rough; best = x
	return roundf(best)

# ------------------------------------------------------------------ in the world
var game: Game
var t := 0.0
var orb := {}            ## what the room gives, hanging there: {p, e, t}
var gates := []          ## the doors: {x, kind, t}
var going := -1.0        ## seconds since a door was taken
var next_ := ""
var blows := 0
var dashed := 0.0        ## since the last dash ended
var still := 0.0         ## how long the feet have not moved
var falls := 0           ## kills, for those that count them
var flowers := []        ## {p, t}
var orbs_: Texture2D
var saved := false
var sky := []            ## what is coming over, and in how long
var keen := 0.0          ## while every blow is critical
var cold := 0.0          ## since the last blow landed

func T() -> Dictionary: return Save.run.trip
func e() -> String: return game.hero.kit.elem
func mine() -> Dictionary: return Save.run.trip.get("gifts", {})
func has(does: String) -> bool: return Gifts.has(e(), does, mine())
func much(does: String) -> float: return Gifts.much(e(), does, mine())
func grown(id: String) -> int: return int(Save.meta.hearth.get(e(), {}).get(id, 0))
func busy() -> bool: return T().phase in ["fight", "boss", "hall"]

func begin(g: Game) -> Trip:
	game = g; var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m; z_index = 1; g.stage.add_child(self); return self

## Into the room the run stands at.
func enter() -> void:
	var q := T(); var h := game.hero; var land := land_of(q.n); var r := dice(q); orb = {}; gates = []; going = -1; keen = 0; cold = 0; game.weather.kind = ""; game.weather.k = 0; game.weather.left = 0; flowers = []; blows = 0; falls = 0; t = 0
	Save.run.level = level(q.n); game.refresh(); h.team[0].hp = maxf(1, h.team[0].max * float(q.hp)); q.phase = "fight"; q.offers = []; q.doors = []
	var at := place(game.world, land, r, float(q.at)); if q.kind == "fire": at = nearest(land, at)
	if q.kind == "boss" and land != "spire": at = float(World.LAIRS[BOSS[land]][0])
	elif q.kind == "boss": at = float(World.THRONE) - 20
	q.at = at; Save.run.camp = int(at); if land not in Save.run.seen: Save.run.seen.append(land)
	h.position = Vector2(at - HALF + 60, game.world.ground(at - HALF + 60)); h.vel = Vector2.ZERO; h.spr.face = 1; h.state = "free"; h.safe = 1.4; game.left = at - HALF - 40; game.right = at + HALF + 40; game.here = game.world.region(at)
	if q.n % ROOMS == 0: game.hud.land(game.here, ""); game.sfx.hit("gate", -7, 0.8)
	if game.opts.has("log"): print("ROOM ", T().n, " ", T().kind, " at ", T().at, " t=", int(Save.run.time), " hp=", int(game.hero.team[0].hp), "/", int(game.hero.team[0].max))
	match q.kind:
		"fire": q.phase = "rest"
		"shrine": # one of their own element, if there is one, that they have not been in
			var own: Array = Puzzle.HALLS.filter(func(d): return d.elem == e() and int(d.at) not in q.seen); var L: Array = own if own.size() else Puzzle.HALLS.filter(func(d): return int(d.at) not in q.seen)
			if L.is_empty(): L = Puzzle.HALLS
			q.phase = "hall"; q.shrines += 1; var at_ := int(L[r.randi_range(0, L.size() - 1)].at); q.seen.append(at_); game.enter_hall(at_)
		"proving": q.phase = "hall"; q.provings += 1; game.prove(2 if h.id + "1" in Save.run.earned else 1)
		"duel": var who: Array = Kit.RIVALS.keys().filter(func(k): return k != h.id and k not in q.met); q.phase = "hall"; q.duels += 1; q.met.append(who[r.randi_range(0, who.size() - 1)]); game.challenge(q.met[-1])
		"boss": q.phase = "boss"; _boss(land)
		_: _crowd(land, q.kind == "hard")
	if q.phase in ["fight", "boss"] and (r.randf() < 0.62 and q.n > 0 or game.opts.has("weather")): var w: String = game.opts.get("weather", Weather.pick(land, e(), r)); sky = [w, 3.4 if q.phase == "fight" else 7.0]
	else: sky = []
	game._camera(0, true); Save.write()
static func nearest(land: String, x: float) -> float:
	var g: Dictionary = World.REGIONS.filter(func(q): return q.land == land)[0]; var best := x; var d := 1e9
	for c in World.CAMPS: if c > g.from and c < g.to and absf(c - x) < d: d = absf(c - x); best = clampf(c, g.from + HALF + 40, g.to - HALF - 40)
	return best

func _crowd(land: String, hard: bool) -> void:
	var g: Dictionary = game.world.region(T().at); var o := Horde.new().begin(game, {"at": T().at, "elem": g.elem if g.elem != "" else ["dark", "volt", "fire", "water"][int(T().n) % 4], "name": g.name}); o.wide = HALF; o.level = foes(T().n); o.depth = 0; o.waves = plan(T().n, hard); o.hard = hard; o.land = land; if T().n % ROOMS == 0: o.gap = 2.4
	game.horde = o; game.left = T().at - HALF; game.right = T().at + HALF; game.sfx.hit("gate", 0, 0.7)
	if T().n % ROOMS != 0: game.hud.shout({"hard": "HARD FIGHT"}.get(T().kind, "FIGHT"), e())
func _boss(land: String) -> void:
	var at: float = T().at; var lv := foes(T().n); game.left = at - 350; game.right = at + 350; game.hero.position.x = at - 260; game.hero.position.y = game.world.ground(at - 260); var b: Foe
	if land == "spire": b = game.spawn("warden", "fire", at + 90, lv); game.hud.banner("THE WARDEN", "It kept the balance, until it began to wear it", "fire")
	else: b = Beast.new(); b.z_index = 2; game.stage.add_child(b); b.setup(game, BOSS[land], "", at + 90, lv); game.foes.append(b); game.hud.banner(b.cfg.name, b.cfg.line, b.elem)
	var k := float(T().n) / total(); var kinder := 0.68 if land == "cinder" else 1.0 # the Kiln hits harder than its turn
	b.top *= lerpf(0.5, 2.1, k * k * 0.6 + k * 0.4) * kinder; b.hp = b.top; b.cfg = b.cfg.duplicate(); b.cfg.dmg *= lerpf(0.62, 1.15, k) * ({"gloam": 0.82, "cinder": 0.78}.get(land, 1.0)) # each of them is worse than the one before
	game.boss = b; game.sfx.hit("roar", 3); game.sfx.music("boss")

func tick(dt: float) -> void:
	t += dt; queue_redraw(); var q := T(); var h := game.hero; var x: float = h.position.x; game.hud.near = ""
	dashed = 0.0 if h.state == "dash" else dashed + dt; still = still + dt if absf(h.vel.x) < 30 else 0.0
	_flowers(dt); keen -= dt; cold += dt; if h.state == "attack" and h.act.get("art", "") == "great" and has("great"): keen = much("great")
	if has("candle") and cold > 2.5 and game.hall == null and q.phase in ["fight", "boss"]: var me: Dictionary = h.team[0]; me.hp = maxf(me.max * 0.1, me.hp - me.max * 0.02 * dt); if randf() < dt * 20: game.glow.jet(h.mid, Vector2(0, -1), e(), 2, 90, 0.6, -40)
	if has("speed") and h.sprint: for f in game.foes: if f.state not in ["dead", "in"] and f.mark == "" and f.calm <= 0 and absf(f.position.x - x) < 26 and absf(f.mid.y - h.mid.y) < 60: f.mark = Elements.MARK[e()]; f.mark_t = Elements.MARK_TIME[f.mark]; game.glow.burst(f.mid, e(), 8, 120, 30, 3, 0.4)
	if has("wings") and h.aloft: h.fuel = 1.0
	if not game.tips.has("answer") and q.phase == "fight" and h.kit.elem != "": for f in game.foes: if f.coming_at_you() and absf(f.position.x - x) < 120:
		var r := Elements.answers(h.kit.elem, f.elem); if r == "" or game.tips.has("answer_"): continue
		game.tip("answer_"); game.hud.note("%s and %s: hit them as they attack, and it turns on them" % [h.kit.say.capitalize(), {"fire": "fire", "water": "water", "grass": "grass", "wind": "wind", "volt": "electricity", "dark": "the dark"}[f.elem]])
	if sky.size(): sky[1] -= dt; if sky[1] <= 0: game.weather.bring(sky[0], 9999); sky = []
	if going >= 0:
		going += dt; game.veil = clampf(going * 3.2, 0, 1); if going > 0.42: going = -1; _next()
		return
	if game.hall != null: return
	match q.phase:
		"fight":
			game.horde.tick(dt)
			if game.horde.done: var o := game.horde; game.horde = null; o.queue_free(); _clear()
		"boss": if game.boss != null and game.boss.state == "dead": _felled()
		"prize":
			if orb.is_empty(): _hang()
			orb.t += dt; var d: Vector2 = h.mid - orb.p; if orb.t > 0.7 and (d.length() < 34 or orb.t > 1.6): orb.p += d.normalized() * minf(d.length(), (60 + orb.t * 130) * dt) # it comes to you if you wait
			if orb.t > 0.7 and d.length() < 22: _take()
		"rest":
			game.hud.near = "rest" if absf(x - q.at) < 60 and h.ground else ""
			if game.hud.near == "rest" and game.input.get("use", false): _rest()
		"doors":
			if gates.is_empty(): _gates()
			for g in gates: g.t += dt
			var k := gates.find_custom(func(g): return absf(g.x - x) < 30 and h.ground); game.hud.near = "way" if k >= 0 else ""; game.hud.way = gates[k].kind if k >= 0 else ""
			if k >= 0 and game.input.get("use", false): next_ = gates[k].kind; going = 0.0; game.sfx.hit("gate", 2, 1.1); game.sfx.hit("whoosh", -2, 0.8)
func _clear() -> void:
	T().phase = "prize"; orb = {}; sky = []; game.weather.left = 1.5; game.shots = []; game.sfx.hit("win", 1); game.shake(9); game.lens.shock(2); game.flash(0.3, Elements.color(e(), 2)); game.heal(0.1); game.hud.shout("CLEAR", e()); _settle(); game.left = T().at - HALF; game.right = T().at + HALF + 30; Save.write()
	game.spoils.scatter(game.hero.mid + Vector2(0, -20), e(), 5 + int(T().n) + (8 if T().kind == "hard" else 0))
func _settle() -> void: T().hp = game.hero.team[0].hp / game.hero.team[0].max
func _felled() -> void:
	var land := land_of(T().n); game.boss = null; game.shots = []; game.warns = []; game.rollers = []; game.sfx.music("field"); for f in game.foes: if f.state != "dead": f.die(1)
	if land == "spire": T().n += 1; won(); return
	if T().n == ROOMS - 1 and "form" not in Save.run.learned[e()]: Save.run.learned[e()].append("form"); game.refresh(); game.later(1.2, func(): game.title_text(game.hero.kit.form, Elements.EVOLVED[e()]); game.sfx.hit("transform", 0); game.hud.note("%s is yours. Fill the ring, then %s" % [game.hero.kit.form.capitalize(), "press R" if not game.touch.on else "FORM"])) # whoever gets past the first of them has earned it
	game.sfx.hit("win", 2); game.shake(14); game.flash(0.4, Elements.color(e(), 2)); game.heal(0.6); game.hud.shout("THE WAY IS OPEN", e()); game.left = T().at - 350; game.right = T().at + 350; game.spoils.scatter(game.hero.mid + Vector2(0, -20), e(), 25 + int(T().n)); T().phase = "prize"; orb = {}; _settle(); Save.write()
func _hang() -> void: var x := clampf(game.hero.position.x + game.hero.spr.face * 70, game.left + 40, game.right - 40); orb = {"p": Vector2(x, game.floor_at(x, game.hero.position.y - 20) - 46), "t": 0.0}
func _take() -> void:
	game.sfx.hit("crystal", 0, 1.1); game.glow.burst(orb.p, e(), 40, 260, 60, 4, 0.7); game.flash(0.25, Elements.color(e(), 3)); orb = {}; deal()
## Three to choose from. What sort depends on the room.
func deal(again := false) -> void:
	var q := T(); var r := dice(q, 3 + (int(q.rolls) + 1) * 5 if again else 3); var k: String = q.kind; var out := []
	if k == "art": out = Gifts.arts(Save.run.learned[e()], r, int(q.n)).map(func(id): return {"art": id})
	if k == "fire": out = Gifts.raise(e(), mine(), r).map(func(id): return {"gift": id})
	if out.is_empty(): out = Gifts.offer(e(), mine(), r, 3, {"hard": 1.6, "boss": 4.0, "duel": 9.0}.get(k, 0.0), Save.run.learned[e()]).map(func(id): return {"gift": id})
	q.offers = out; if out.is_empty(): _doors(); return
	game.mode = "draft"; game.hud.enter("draft"); Save.write()
func roll() -> void:
	if int(T().rolls) > 0 and T().kind != "fire": T().rolls -= 1; game.sfx.hit("card", 0, 1.2); deal(true)
	else: game.sfx.hit("select", 0, 0.6)
func choose(i: int) -> void:
	var o: Dictionary = T().offers[i]
	if o.has("art"): Save.run.learned[e()].append(o.art)
	else: mine()[o.gift] = int(mine().get(o.gift, 0)) + 1
	game.refresh(); game.sfx.hit("transform", -5, 1.3); game.sfx.hit("ready", -2); game.glow.pillar(game.hero.position, e(), 0.6, 26); game.glow.burst(game.hero.mid, e(), 34, 220, 60, 4, 0.7); game.mode = "play"; game.hud.enter("play"); _doors()
func _doors() -> void:
	var q := T(); q.offers = []; q.phase = "doors"; if q.doors.is_empty(): var c := q.duplicate(); c.n = int(q.n) + 1; q.doors = doors(c.n, c, dice(q, 9))
	gates = []; _settle(); Save.write()
## Where the doors stand: level ground with nothing on it or hanging over it, as near to you as there is, and never two of them close together.
func spots(n: int) -> Array:
	var w: World = game.world; var a := game.left + 76.0; var b := game.right - 76.0; var L := []; var x := a; var from: float = game.hero.position.x
	while x <= b:
		var bad := 0.0; for i in 9: bad += absf(w.ground(x - 48 + i * 12) - w.ground(x)) * 2.0
		for d in w.decor: if absf(d.x - x) < World.WIDTH[World.LANDS.find(d.land)][d.n] + 58: bad += 400
		for c in World.CAMPS: if absf(c - x) < 130: bad += 700
		for l in w.ledges: if x > l[0] - 62 and x < l[0] + l[2] + 62 and l[1] > w.ground(x) - 170: bad += 500
		for q in World.WINDS + [World.GATE, World.PERCH]: if absf(q - x) < 90: bad += 700
		L.append([x, bad]); x += 8
	var out := []
	for i in n:
		var want := from + (150 + i * 124.0) * (1 if from < (a + b) / 2 or n == 1 and from < b - 160 else -1); var best := []; var least := 1e9
		for q in L: var s: float = q[1] + absf(q[0] - want) * 0.5 + (200 if absf(q[0] - from) < 60 else 0); if s < least and out.all(func(o): return absf(o - q[0]) >= 120): least = s; best = q
		if best.is_empty(): best = [clampf(want, a, b), 0]
		out.append(best[0]); if best[1] >= 400: w.clear(best[0], 110)
	out.sort(); return out
func _gates() -> void:
	var L: Array = T().doors; var X := spots(L.size()); game.glow.shapes = game.glow.shapes.filter(func(s): return s.kind != "spike")
	for i in L.size(): gates.append({"x": X[i], "kind": L[i], "t": -i * 0.16}); game.glow.pillar(Vector2(X[i], game.world.ground(X[i])), e(), 0.4, 18)
	game.sfx.hit("gate", 0, 1.3); game.weather.left = 0
func _rest() -> void:
	var c := Vector2(T().at, game.world.ground(T().at) - 20); game.heal(0.5); game.sfx.hit("ready", 0, 0.8); game.glow.burst(c, e(), 40, 200, 90, 4, 0.9); game.blaze(c, e(), 1.6); game.mode = "arms"; game.hud.enter("arms"); game.hud.pick = "back"
## Up from the fire, with whatever they chose there in their hands.
func rested() -> void: game.mode = "play"; game.hud.enter("play"); if T().phase == "rest": deal()
## Out of a shrine, a proving or somebody else's company.
func out_of_hall() -> void:
	var q := T(); game.left = q.at - HALF - 30; game.right = q.at + HALF + 30; _settle()
	if q.kind == "duel" and q.get("beat", false): q.beat = false; q.phase = "prize"
	else: _doors()
	Save.write()
func _next() -> void: var q := T(); _settle(); q.n += 1; q.kind = next_; q.phase = ""; game._empty(); enter()

# ------------------------------------------------------------------ what the gifts do
## How much harder this blow lands, all told.
func harder(f: Foe, _by: String, _heavy: bool, chained: bool) -> float:
	var g := mine(); if g.is_empty() and grown("will") == 0: return 1.0
	var h := game.hero; var k := 1.0 + 0.05 * grown("will"); var me: Dictionary = h.team[0]
	if f.mark != "" and f.mark == Elements.MARK[e()]: k += much("marked") / 100
	if has("pact"): k += much("pact") / 100
	if has("fever"): k += much("fever") / 100 * clampf(1.15 - me.hp / me.max, 0, 1)
	if has("candle"): k += much("candle") / 100
	if has("tide"): k += much("tide") / 100 if me.hp > me.max * 0.5 else -0.1
	if chained: return k
	if has("wings") and h.aloft: k += much("wings") / 100
	if has("current") and dashed > 0 and dashed < 0.9 and h.state == "attack": k += much("current") / 100
	if has("pressure"): k += much("pressure") / 100 * mini(6, game.foes.filter(func(q): return q.state != "dead" and absf(q.position.x - h.position.x) < 130).size())
	if has("standing") and still > 0.35: k += much("standing") / 100
	if has("aloft") and (not f.ground or f.cfg.has("fly")): k += much("aloft") / 100
	if has("freefall") and not h.ground: k += much("freefall") / 100
	if has("momentum"): k += minf(much("momentum"), game.run_n * 1.2) / 100
	return k
## A blow has landed on somebody still standing or not.
func landed(f: Foe, d: float, mark: String, heavy: bool, chained: bool) -> void:
	if not chained: cold = 0
	if mine().is_empty(): return
	if has("drain"): var me: Dictionary = game.hero.team[0]; me.hp = minf(me.max, me.hp + minf(d * much("drain") / 100, me.max * 0.02))
	if f.state != "dead" and has("reap") and not f.cfg.has("boss") and f.hp < f.top * much("reap") / 100: game.glow.burst(f.mid, e(), 24, 200, 60, 4, 0.6); game.glow.stroke("over", f.mid, 1, e(), 0.6, 0.24); f.hp = 0; f.die(1)
	if chained: return
	var on: bool = mark != "" and mark == Elements.MARK[e()]
	if heavy and on and has("flashpoint"): var p := f.mid; f.mark = ""; f.calm = 0.6; game.later(0.05, func(): game.sfx.hit("wildfire", 0, 1.2); game.glow.burst(p, e(), 46, 300, 50, 5, 0.6, -30); game.glow.pillar(Vector2(p.x, game.floor_at(p.x, p.y)), e(), 0.4, 22); game.shake(6); _round(p, 74, d * much("flashpoint") / 100, f))
	if heavy and on and has("seize") and f.state != "dead": f.hold(much("seize") / 10)
	if has("arcs"):
		var near_ := game.foes.filter(func(q): return q != f and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(f.mid) < 170); near_.sort_custom(func(a, b): return a.mid.distance_to(f.mid) < b.mid.distance_to(f.mid)); var from := f.mid
		for q in near_.slice(0, int(much("arcs"))): game.glow.bolt(from, q.mid, e()); from = q.mid; game.hurt(q, d * 0.35, e(), 20, false, f.position.x, true)
	blows += 1
	if has("fifth") and blows % 5 == 0: var s := game.hero.spr.face; game.sfx.hit("splash", -2, 1.1); game.shoot({"p": game.hero.mid + Vector2(s * 20, 14), "v": Vector2(s * 420, 0), "r": 20, "dmg": d * much("fifth") / 100, "elem": game.hero.elem, "push": 160, "life": 0.8, "mine": true, "pierce": {f: 1}, "wave": true})
	if has("static") and blows % 12 == 0: var p := Vector2(f.position.x, f.position.y); game.later(0.08, func(): game.glow.bolt(p + Vector2(randf_range(-30, 30), -330), p, e(), 0.3); game.sfx.hit("thunder", 0, 1.1); game.shake(8); game.flash(0.2, Elements.color(e(), 3)); _round(p + Vector2(0, -20), 60, d * much("static") / 100))
func _round(p: Vector2, r: float, d: float, but: Foe = null) -> void:
	for q in game.foes.duplicate(): if q != but and not q.nap and q.state not in ["dead", "in"] and q.mid.distance_to(p) < r + q.cfg.h * 0.3: game.hurt(q, d, e(), 120, false, p.x, true)
	if but != null and is_instance_valid(but) and but.state != "dead": game.hurt(but, d, e(), 60, false, p.x, true)
func killed(f: Foe, mark: String) -> void:
	T().kills = int(T().kills) + 1; falls += 1; var me: Dictionary = game.hero.team[0]; var on: bool = mark != "" and mark == Elements.MARK[e()]
	if on and has("cauterize"): me.hp = minf(me.max, me.hp + me.max * much("cauterize") / 100)
	if on and has("spread"): var L := game.foes.filter(func(q): return q != f and q.state not in ["dead", "in"] and q.mid.distance_to(f.mid) < 190); for q in L.slice(0, int(much("spread"))): q.mark = mark; q.mark_t = Elements.MARK_TIME[mark]; game.glow.jet(f.mid, (q.mid - f.mid).normalized(), e(), 8, q.mid.distance_to(f.mid) * 3, 0.1, -20)
	if has("aerial") and not game.hero.ground: game.hero.jumps = 0; me.hp = minf(me.max, me.hp + me.max * much("aerial") / 100); game.glow.ring(game.hero.position, 22, e(), 0.25, 0.4)
	if has("flowers") and falls % 6 == 0: flowers.append({"p": Vector2(f.position.x, game.floor_at(f.position.x, f.position.y - 20)), "t": 0.0})
	if has("shades") and falls % 4 == 0:
		var L := game.foes.filter(func(q): return q != f and not q.nap and q.state not in ["dead", "in"]); if L.is_empty(): return
		L.sort_custom(func(a, b): return a.mid.distance_to(f.mid) < b.mid.distance_to(f.mid)); var q: Foe = L[0]; game.shoot({"p": f.mid, "v": (q.mid - f.mid).normalized() * 380, "r": 16, "dmg": 11 * game.might() * much("shades") / 100, "elem": game.hero.elem, "push": 60, "life": 1.2, "mine": true, "shade": true})
## What reaches you, once your element has had its say.
func softer(dmg: float, from_x: float) -> float:
	if has("bark"): dmg *= 0.9
	if has("heartwood"): dmg *= 1 - much("heartwood") / 100
	if has("paper"): dmg *= 1.33
	var who: Foe = null; for f in game.foes: if f.state != "dead" and (who == null or absf(f.position.x - from_x) < absf(who.position.x - from_x)): who = f
	if who == null or absf(who.position.x - from_x) > 40: return dmg
	if has("soaked") and who.mark == "wet": dmg *= 1 - much("soaked") / 100
	if has("thorns"): var q := who; game.later(0.05, func(): if is_instance_valid(q) and q.state != "dead" and T().size(): game.glow.spikes(q.position, e(), 40, 0.8, 8); game.hurt(q, much("thorns") * (1 + int(T().n) * 0.05), e(), 40, true, game.hero.position.x, true); if q.state != "dead": q.hold(1.2))
	return dmg
## The jump in the air, when there is something in it.
func again() -> void: if has("again"): var h := game.hero; game.glow.burst(h.position, e(), 36, 280, 10, 5, 0.5); game.sfx.hit("thunder" if e() == "volt" else "wildfire", -4, 1.4); game.shake(5); _round(h.mid, 84, much("again") * game.might())
## Another skill, paid for.
func drew() -> void: if has("overdraw"): var me: Dictionary = game.hero.team[0]; me.hp = maxf(1, me.hp - much("overdraw"))
func reacted(turned: bool) -> void: if has("quick"): game._fill(much("quick") * (2 if turned else 1))
func blocked() -> void: if has("ebb"): game.heal(much("ebb") / 100)
func _flowers(dt: float) -> void:
	for q in flowers.duplicate():
		q.t += dt; if q.t > 0.5 and absf(q.p.x - game.hero.position.x) < 22 and absf(q.p.y - game.hero.position.y) < 50: flowers.erase(q); game.heal(much("flowers") / 100); game.sfx.hit("bloom", -4, 1.3)
		elif q.t > 14: flowers.erase(q)
	if has("squeeze") and fmod(t, 0.5) < dt: for f in game.foes.duplicate(): if f.state != "dead" and f.mark == "rooted": game.scratch(f, much("squeeze"), e())

# ------------------------------------------------------------------ the end of it
## Once in a run, if you have paid for it.
func spared() -> bool:
	if int(T().lives) <= 0: return false
	T().lives -= 1; var h := game.hero; var me: Dictionary = h.team[0]; me.down = false; me.hp = me.max * 0.5; h.safe = 2.4; h.state = "free"; game.hush = 0.8; game.title_text("NOT YET", e()); game.sfx.hit("transform", 2); game.flash(0.7, Elements.color(e(), 3)); game.lens.shock(4); game.glow.pillar(h.position, e(), 0.9, 40); _round(h.mid, 170, 40 * game.might()); return true
## What the element keeps: everything found, and something for every room.
func settle(win: bool) -> Dictionary:
	var q := T(); var n := int(q.n); var got := int(Save.run.carry[e()]) + int(Save.run.bank[e()]) + n * 3 + (60 if win else 0); Save.run.carry[e()] = 0; Save.run.bank[e()] = 0; var M := Save.meta
	M.bank[e()] = int(M.bank.get(e(), 0)) + got; var best := int(M.best.get(e(), 0)); M.best[e()] = maxi(best, n); M.runs = int(M.get("runs", 0)) + 1; if win: M.wins[e()] = int(M.wins.get(e(), 0)) + 1
	return {"n": n, "got": got, "best": n > best, "win": win, "kills": int(q.kills), "time": Save.run.time, "gifts": q.gifts.duplicate(), "elem": e(), "land": land_of(mini(n, total() - 1))}
func won() -> void:
	game.hud.ending = settle(true); Save.run.trip = {}; Save.write(); game.mode = "won"; game.hud.enter("won"); game.hud.end_at = game.clock; game.sfx.hit("win", 2); game.sfx.music("field")

func _draw() -> void:
	if game == null or Save.run.trip.is_empty() or game.hall != null: return
	var C: Array = Elements.COLORS[e()]; var c := game.clock
	for q in flowers: var k := clampf(q.t * 2, 0, 1); var p: Vector2 = q.p; for i in 5: var a := i * TAU / 5 + c * 0.6; draw_rect(Rect2((p + Vector2(cos(a) * 6 * k - 2, -22 * k + sin(a) * 5 * k - 2)).round(), Vector2(5, 5)), Color("f4b4c4") if i % 2 else Color("ffe4e8")); draw_rect(Rect2((p + Vector2(-2, -24 * k)).round(), Vector2(4, 4)), Color("ffd86a")); draw_rect(Rect2((p + Vector2(-1, -20 * k)).round(), Vector2(2, 20 * k)), Color("5a6a34"))
	if orb.size(): _orb(orb.p + Vector2(0, sin(c * 3) * 3), T().kind, minf(1, orb.t * 2))
	for g in gates: if g.t > 0: _door(g, C)
func _orb(p: Vector2, kind: String, k: float) -> void:
	var C: Array = Elements.COLORS[e()]; draw_texture_rect(Game.haze, Rect2(p - Vector2(46, 46) * k, Vector2(92, 92) * k), false, Color(C[2], 0.5)); var s := 13.0 * k
	for l in [[s + 3, Color("0c0a14")], [s, C[1]], [s * 0.72, C[2]], [s * 0.36, C[3]]]: draw_primitive(PackedVector2Array([p + Vector2(0, -l[0] * 1.25), p + Vector2(l[0], 0), p + Vector2(0, l[0] * 1.25), p + Vector2(-l[0], 0)]), PackedColorArray([l[1], l[1], l[1], l[1]]), PackedVector2Array())
	for i in 3: var a := game.clock * 2.2 + i * TAU / 3; draw_rect(Rect2((p + Vector2(cos(a) * 22, sin(a) * 8) * k - Vector2(1, 1)).round(), Vector2(3, 3)), C[3])
	if kind == "": return
static var art := {}
func _door(g: Dictionary, C: Array) -> void: # painted by tools/build_doors.py. It comes up out of the ground, and then it opens
	var q := e(); if not art.has(q): art[q] = ["door_%s", "door_%s_glow", "way_%s"].map(func(n): return load("res://assets/scenery/%s.png" % (n % q)))
	var y := 1e9; for i in 5: y = minf(y, game.world.ground(g.x - 32 + i * 16))
	var p := Vector2(g.x, y).round(); var u := clampf(g.t * 2.4, 0, 1); u = 1 - pow(1 - u, 3); var on: bool = absf(game.hero.position.x - g.x) < 30; var open := clampf(g.t * 2.4 - 0.8, 0, 1); var c := game.clock; var h := roundf(146 * u)
	draw_texture_rect(Game.haze, Rect2(p + Vector2(-70, -120), Vector2(140, 140)), false, Color(C[2], (0.5 if on else 0.24) * open))
	if open > 0: draw_texture_rect_region(art[q][2], Rect2(p + Vector2(-24, -92), Vector2(48, 84)), Rect2(int(c * (12 if on else 8)) % 8 * 48, 0, 48, 84), Color(1, 1, 1, open) if on else Color(0.66, 0.66, 0.72, open))
	if open >= 1: draw_texture_rect(Game.haze, Rect2(p + Vector2(-26, -76), Vector2(52, 52)), false, Color(0.02, 0.01, 0.04, 0.85)); Screens.token(self, p + Vector2(0, -50 + sin(c * 2.4 + g.x) * 2), g.kind, q)
	draw_texture_rect_region(art[q][0], Rect2(p + Vector2(-64, -h), Vector2(128, h)), Rect2(0, 0, 128, h), Color(1, 1, 1) if on else Color(0.82, 0.82, 0.88)); draw_texture_rect_region(art[q][1], Rect2(p + Vector2(-64, -h), Vector2(128, h)), Rect2(0, 0, 128, h), Color(1, 1, 1, 0.75 + 0.25 * sin(c * 5 + g.x)))
