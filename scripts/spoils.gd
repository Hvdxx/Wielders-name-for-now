class_name Spoils
extends Node2D
## The loop: what each element leaves lying about for its own, what it does while you carry it, what you can lose, what you go
## out for (hunts) and what you spend it on (tempers). Rules first, all of them plain functions; then what lies in the world.
## You find only what belongs to whoever you are playing. Carried, it makes you stronger. Rested at a fire, it is safe, and is
## no longer in your hands. The longer you go without resting, the more there is, and the worse the company.

const KINDS := {
	"fire": {"one": "Ember", "many": "Embers", "where": "in burnt stumps"},
	"water": {"one": "Frozen Tear", "many": "Frozen Tears", "where": "in the ice"},
	"grass": {"one": "Heartseed", "many": "Heartseeds", "where": "under brambles"},
	"wind": {"one": "Forbidden Feather", "many": "Forbidden Feathers", "where": "high in the air"},
}
const DROPS := {"imp": 1, "moth": 1, "spitter": 1, "drifter": 1, "toad": 2, "shell": 2, "brute": 4}
const EACH := 0.01       ## how much stronger each one you carry makes you
const MOST := 0.3        ## and no more than this
const HEAT_KILL := 0.08  ## what each kill adds, up to HEAT_TOP
const HEAT_TOP := 2.0
const HEAT_HURT := 0.4    ## and what each blow you take costs you
const BOLD := 1.0        ## from here on something worse may come
const STEP := 900.0      ## about how far it is from one place to the next

static func called(e: String, n: int) -> String: return KINDS[e].one if n == 1 else KINDS[e].many
static func boost(n: int) -> float: return minf(MOST, n * EACH)
static func times(heat: float) -> float: return 1.0 + clampf(heat, 0, HEAT_TOP)
static func worth(kind: String, heat: float, elite := false) -> int: return int(round(DROPS.get(kind, 0) * (3 if elite else 1) * times(heat)))
static func all(purse: Dictionary) -> int: return purse.values().reduce(func(n, q): return n + int(q), 0)

# ------------------------------------------------------------------ tempers
## What a move can be made to do. does: patch the ground burns (or floods, or grows) where a heavy blow lands; burst: what you kill
## goes off; dash: whoever you dash through is marked; echo: a heavy blow comes again; leech: a kill mends you; pull: a heavy blow
## drags them in; lift: it throws them up; quick: the form fills sooner.
const TEMPERS := {
	"heel": {"elem": "fire", "does": "patch", "name": "Smouldering Heel", "gives": "Heavy blows set the ground alight"},
	"hunger": {"elem": "fire", "does": "burst", "name": "Hungry Flame", "gives": "Whatever you kill explodes"},
	"backdraft": {"elem": "fire", "does": "dash", "name": "Backdraft", "gives": "Dash through foes to burn them"},
	"twice": {"elem": "fire", "does": "echo", "name": "Twice Lit", "gives": "Heavy blows strike again a moment later"},
	"tinder": {"elem": "fire", "does": "quick", "name": "Dry Tinder", "gives": "Your form fills half as fast again"},
	"flood": {"elem": "water", "does": "patch", "name": "Flood Line", "gives": "Heavy blows leave deep water behind"},
	"tow": {"elem": "water", "does": "pull", "name": "Long Tow", "gives": "Heavy blows drag foes in to you"},
	"rainskin": {"elem": "water", "does": "leech", "name": "Rain Skin", "gives": "Every kill heals you a little"},
	"slipstream": {"elem": "water", "does": "dash", "name": "Slipstream", "gives": "Dash through foes to soak them"},
	"second": {"elem": "water", "does": "echo", "name": "Second Wave", "gives": "Heavy blows strike again a moment later"},
	"longroots": {"elem": "grass", "does": "patch", "name": "Long Roots", "gives": "Heavy blows leave roots in the ground"},
	"seedburst": {"elem": "grass", "does": "burst", "name": "Seedburst", "gives": "Whatever you kill bursts into thorns"},
	"sap": {"elem": "grass", "does": "leech", "name": "Rising Sap", "gives": "Every kill heals you a little"},
	"brush": {"elem": "grass", "does": "dash", "name": "Brush Past", "gives": "Dash through foes to root them"},
	"evergreen": {"elem": "grass", "does": "quick", "name": "Evergreen", "gives": "Your form fills half as fast again"},
	"updraft": {"elem": "wind", "does": "lift", "name": "Rough Lift", "gives": "Heavy blows throw foes into the air"},
	"quills": {"elem": "wind", "does": "burst", "name": "Loose Quills", "gives": "Whatever you kill bursts into blades"},
	"slip": {"elem": "wind", "does": "dash", "name": "Slip Past", "gives": "Dash through foes to sweep them up"},
	"said": {"elem": "wind", "does": "echo", "name": "Said Twice", "gives": "Heavy blows strike again a moment later"},
	"eyewall": {"elem": "wind", "does": "pull", "name": "Eye Wall", "gives": "Heavy blows drag foes in to you"},
}
static func owned(e: String, have: Array) -> Array: return have.filter(func(id): return TEMPERS.has(id) and TEMPERS[id].elem == e)
static func has(does: String, e: String, have: Array) -> bool: return have.any(func(id): return TEMPERS.has(id) and TEMPERS[id].elem == e and TEMPERS[id].does == does)
## Each one costs more than the last, for each element by itself.
static func price(e: String, have: Array) -> int: return 20 + 30 * owned(e, have).size()
## Three to choose from, the same three until you have been out and come back.
static func offers(e: String, have: Array, turn: int) -> Array:
	var left := TEMPERS.keys().filter(func(id): return TEMPERS[id].elem == e and id not in have); var r := RandomNumberGenerator.new(); r.seed = turn * 977 + Elements.ALL.find(e) * 31 + 5; var out := []
	while left.size() and out.size() < 3: out.append(left.pop_at(r.randi_range(0, left.size() - 1)))
	return out

# ------------------------------------------------------------------ the great finds
## Six for each element, always in the same places, and each of them only once. They have to be broken open, by the one they belong
## to, and what they give is given for good.
const GREAT := {"fire": "Undying Ember", "water": "Frozen Heart", "grass": "First Seed", "wind": "Forbidden Wind"}
const HEARTS := 6
const BLOWS := 3         ## how many it takes
const LIFE := 10.0       ## health from each
const MIGHT := 0.02      ## strength from each
static func whole(f: Dictionary) -> Dictionary: var o := {}; o.assign(f); _ints(o); return o
static func _ints(o: Dictionary) -> void: for e in Elements.ALL: o[e] = o.get(e, []).map(func(q): return int(q))
static func life(e: String, finds: Dictionary) -> float: return LIFE * finds.get(e, []).size()
static func beds(w: World) -> Dictionary:
	var out := {}; var spans := [[-5400, -3150], [-2900, -1600], [-1200, 1000], [1700, 3100], [3700, 5000], [7900, 9500]]
	for e in Elements.BASE + ["wind"]:
		out[e] = []; var r := RandomNumberGenerator.new(); r.seed = 5150 + Elements.ALL.find(e) * 17
		for s in spans:
			var x := 0.0
			for tries in 900: x = r.randf_range(maxf(s[0], World.X0 + 200), s[1]); if not w._flat(x) and w.ground(x) > 60 and absi(w.ground(x - 24) - w.ground(x + 24)) < 12 and w.near_camp(x, 230) == 99999 and (e == "wind" or out.values().all(func(L): return L.all(func(q): return absf(q.x - x) > (80 if tries < 450 else 44)))): break
			out[e].append(Vector2(x, w.ground(x) - (118.0 if e == "wind" else 0.0)))
	return out

# ------------------------------------------------------------------ hunts
const NAMES := {"imp": ["Quick Tam", "The Pickpocket"], "spitter": ["Old Sourmouth", "The Heckler"], "brute": ["Broad Hask", "The Doorstep"], "moth": ["Pale Wick", "The Bad Night"], "drifter": ["The Lodger", "Slow Bell"], "toad": ["Mother Gulp", "The Magistrate"], "shell": ["Hob Undershell", "The Milestone"]}
const NEEDS := {"imp": 1, "moth": 1, "spitter": 1, "brute": 2, "toad": 2, "drifter": 3, "shell": 3}
## Three things to go out for, one of each sort, none of them anywhere that would kill you. e: whose treasure it pays in.
static func hunts(w: World, seen: Array, level: int, e: String, turn: int) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = turn * 1409 + 11; var lands := World.REGIONS.filter(func(g): return g.lv <= level and (g.land in seen or g.land == "gloam")); var out := []
	for kind in ["marked", "nest", "seek"]:
		var at := 0.0; var g: Dictionary = lands[0]
		for tries in 80: g = lands[r.randi_range(0, lands.size() - 1)]; at = float(r.randi_range(int(g.from) + 200, int(g.to) - 200)); if spot(w, at): break
		var hard := maxi(1, mini(level, w.foe_level(at))); var who: String = NEEDS.keys().filter(func(q): return NEEDS[q] <= hard)[r.randi_range(0, NEEDS.keys().filter(func(q): return NEEDS[q] <= hard).size() - 1)]
		var h := {"kind": kind, "at": at, "land": g.land, "where": g.name, "elem": g.elem if g.elem in Elements.BASE else Elements.BASE[r.randi_range(0, 2)], "who": who, "lv": hard, "have": 0, "n": 1, "pays": e, "pay": 14 + hard * 2}
		match kind:
			"marked": h.name = NAMES[who][r.randi_range(0, 1)]; h.task = "Bring down %s" % h.name; h.pay += 6
			"nest": h.n = 7 + mini(5, hard / 2); h.name = "A nest"; h.task = "Clear the nest"
			"seek": h.n = 9 + mini(9, hard); h.name = "Lost things"; h.task = "Find %d %s" % [h.n, called(e, h.n) if e != "wind" else "Feathers"]; h.pay -= 4
		out.append(h)
	return out
## Level ground, clear of fires, shrines and anything asleep.
static func spot(w: World, x: float) -> bool: return not w._flat(x) and w.ground(x) > 60 and World.CAMPS.all(func(c): return absf(c - x) > 380) and World.LAIRS.values().all(func(l): return absf(l[0] - x) > 420)
static func xp(level: int) -> int: return int(Trees.need(level) * 0.22)

# ------------------------------------------------------------------ what lies in the world
var game: Game
var loose := []       ## on its way to you: {p, v, t, e}
var places := {}      ## element -> [{p, full}]
var hearts := {}      ## element -> [Vector2], where the great finds stand
var cracks := {}      ## "fire2" -> how many blows it has had
var jolt := {}        ## and how it still shakes
var held := {}        ## what is being held up just now: {e, t}
var told := false
var wait := 0.0       ## not again just yet
static var stones: Texture2D = load("res://assets/sprites/hearts.png")
static var pics: Texture2D = load("res://assets/sprites/spoils.png")
static var holds: Texture2D = load("res://assets/sprites/holds.png")

## Lays it all out afresh: every time you rest, it is somewhere else.
func lay(turn: int) -> void:
	places = {}; loose = []; hearts = beds(game.world)
	for e in Elements.BASE + ["wind"]:
		var r := RandomNumberGenerator.new(); r.seed = turn * 613 + Elements.ALL.find(e) * 89 + 3; places[e] = []
		for span in [[World.X0 + 160, World.X1 - 500], [World.SKY0 + 260, World.SKY1 - 160]]:
			var x: float = span[0] + r.randf_range(0, STEP)
			while x < span[1]:
				if not game.world._flat(x) and game.world.ground(x) > 60 and game.world.near_camp(x, 120) == 99999: places[e].append({"p": Vector2(x, game.world.ground(x) - (r.randf_range(74, 112) if e == "wind" else 0.0)), "full": true})
				x += STEP * r.randf_range(0.7, 1.35)

func _core(e: String, i: int) -> Vector2: return hearts[e][i] + Vector2(0, -34 if e != "wind" else 0)
## A blow has landed somewhere: on one of these?
func struck(box: Rect2, e: String) -> void:
	var fam: String = Elements.FAMILY.get(e, e)
	for k in hearts: for i in hearts[k].size():
		if i in Save.run.finds[k] or not box.intersects(Rect2(_core(k, i) - Vector2(18, 24), Vector2(36, 48))): continue
		var id: String = k + str(i); if game.clock - jolt.get(id, -9.0) < 0.12: return
		jolt[id] = game.clock; var p := _core(k, i)
		if k != fam: game.glow.number(p + Vector2(0, -44), "It is waiting for %s" % k, Elements.color(k, 2), 12); game.sfx.hit("gate", -8, 1.8); return
		var hr := game.hero; hr.vel.x = 0; hr.position.x = game.slide(hr.position, clampf(p.x - signf(p.x - hr.position.x if absf(p.x - hr.position.x) > 4 else float(hr.spr.face)) * 30 - hr.position.x, -16, 16), 7) # it holds you there: a string does not carry you past it
		if id not in Save.run.open: game.sfx.hit("gate", -8, 1.8); return
		cracks[id] = cracks.get(id, 0) + 1; game.stop(0.06); game.shake(4 + cracks[id] * 2); game.sfx.hit("crack", 0, 0.8 + 0.14 * cracks[id]); game.glow.burst(p, k, 10 + cracks[id] * 6, 200, 40, 4, 0.5); game.blaze(p, k, 0.8 + 0.3 * cracks[id]); game.lens.wave(p, 90, 3, 0.3)
		if cracks[id] >= BLOWS: _open(k, i, p)
		return
func _open(e: String, i: int, p: Vector2) -> void:
	for q in 26: var a := randf() * TAU; var v := randf_range(90, 330); game.glow.bits.append([p.x, p.y, cos(a) * v, sin(a) * v - 90, 1.1, 1.1, randf_range(4, 8), e, 520.0, 1.0])
	Save.run.finds[e].append(i); held = {"e": e, "t": 0.0, "from": p}; game.found(e)

## What is sealed and within reach of whoever you are: {e, p, big, key}, or nothing.
func sealed(x: float) -> Dictionary:
	var e: String = game.hero.kit.elem
	for i in hearts.get(e, []).size(): if absf(hearts[e][i].x - x) < 44 and i not in Save.run.finds[e] and e + str(i) not in Save.run.open: return {"e": e, "p": Vector2(hearts[e][i].x, game.world.ground(hearts[e][i].x)), "big": true, "key": {"id": e + str(i)}}
	for q in places.get(e, []): if q.full and q.get("rest", 0.0) <= game.clock and absf(q.p.x - x) < 38: return {"e": e, "p": Vector2(q.p.x, game.world.ground(q.p.x)), "big": false, "key": {"q": q}}
	return {}
func _bands(p: Vector2, c: Array, z := 1.0) -> void: # shut, and it says so
	for a in [-0.5, 0.5]: draw_set_transform(p.round(), a, Vector2(z, z)); draw_rect(Rect2(-30, -4, 60, 9), Color("0d0912")); draw_rect(Rect2(-29, -3, 58, 7), c[0]); draw_rect(Rect2(-29, -3, 58, 2), c[1]); for k in 5: draw_rect(Rect2(-24 + k * 11, -1, 3, 3), c[2])
	draw_set_transform(p.round(), PI / 4, Vector2(z, z)); draw_rect(Rect2(-7, -7, 14, 14), Color("0d0912")); draw_rect(Rect2(-5, -5, 10, 10), c[1]); draw_rect(Rect2(-3, -3, 6, 6), Color(c[3], 0.7 + 0.3 * sin(game.clock * 4))); draw_set_transform(Vector2.ZERO)

func scatter(p: Vector2, e: String, n: int) -> void:
	for i in mini(n, 14): loose.append({"p": p, "v": Vector2(randf_range(-90, 90), randf_range(-240, -120)), "t": -i * 0.03, "e": e, "n": n / mini(n, 14) + int(i < n % mini(n, 14))})

func tick(dt: float) -> void:
	var h := game.hero; var e: String = h.kit.elem; var to := h.mid
	if h.state != "down" and game.hall == null:
		if Save.run.lost.size() and absf(Save.run.lost.x - h.position.x) < 24: # what you dropped when you fell
			for k in Save.run.lost.purse: if Save.run.lost.purse[k] > 0: scatter(Vector2(Save.run.lost.x, game.world.ground(Save.run.lost.x) - 16), k, int(Save.run.lost.purse[k]))
			Save.run.lost = {}; game.sfx.hit("win", -3, 1.2); game.hud.note("You have it back"); Save.write()
	for q in loose.duplicate():
		q.t += dt; if q.t < 0: continue
		if q.t < 0.45: q.v.y += 620 * dt; q.p += q.v * dt; var g := float(game.world.ground(q.p.x)) - 4; if q.p.y > g: q.p.y = g; q.v.y *= -0.4
		else: q.p = q.p.lerp(to, 1 - exp(-(4 + 16 * (q.t - 0.45)) * dt))
		if q.t > 0.45 and (q.p.distance_to(to) < 14 or q.t > 2.2) and h.state != "down": loose.erase(q); game.gather_spoil(q.e, q.n)
	if held.size(): held.t += dt; if held.t > 2.6: held = {}
	var best := 9999.0; for i in hearts.get(e, []).size(): if i not in Save.run.finds[e]: best = minf(best, _core(e, i).distance_to(to))
	game.sfx.hum(clampf(1 - best / 420.0, 0, 1) if game.hall == null else 0.0)
	if best < 340 and not told: told = true; game.hud.note("Something near here is humming")
	if best > 700: told = false
	queue_redraw()

func _draw() -> void:
	if game == null or game.hall != null: return
	var e: String = game.hero.kit.elem; var row := Elements.BASE.find(e) if e != "wind" else 3; var t := game.clock; var mid := game.cam.x + 320
	for q in places.get(e, []):
		if absf(q.p.x - mid) > 370: continue
		var f := int(t * 7 + q.p.x) % 6; var up := 34.0 if e != "wind" else 12.0; var bob := 2.0 * sin(t * 2.2 + q.p.x)
		if q.full: draw_texture_rect(Game.haze, Rect2(q.p + Vector2(-38, -up - 38), Vector2(76, 76)), false, Color(Elements.color(e, 2), 0.34 + 0.08 * sin(t * 3)))
		if e != "wind": draw_texture_rect_region(holds, Rect2((q.p + Vector2(-36, -57)).round(), Vector2(72, 60)), Rect2(0 if q.full else 72, row * 60, 72, 60), Color(0.62, 0.62, 0.7))
		elif q.full: draw_texture_rect_region(holds, Rect2((q.p + Vector2(-36, -40 + bob)).round(), Vector2(72, 60)), Rect2(0, 180, 72, 60), Color(1, 1, 1, 0.5))
		if q.full: _one(q.p + Vector2(0, -up + bob), row, f); if game.ordeal == null: _bands(q.p + Vector2(0, -up + bob), Elements.COLORS[e], 0.5)
	for k in hearts: # the great ones: anyone may see them, but they wake for only one
		var kr := 3 if k == "wind" else Elements.BASE.find(k); var mine: bool = k == e; var c := Elements.color(k, 2); var C_: Array = Elements.COLORS[k]
		for i in hearts[k].size():
			var at: Vector2 = hearts[k][i]; if absf(at.x - mid) > 380: continue
			var gone: bool = i in Save.run.finds[k]; if k != "wind": draw_texture_rect_region(stones, Rect2((at + Vector2(-32, -70)).round(), Vector2(64, 72)), Rect2(256, kr * 72, 64, 72), Color(0.8, 0.8, 0.86) if mine else Color(0.42, 0.42, 0.48))
			if gone: continue
			var p := _core(k, i); var beat := 0.5 + 0.5 * sin(t * 2.4 + i); var id: String = k + str(i); var sh: float = maxf(0, 1 - (t - jolt.get(id, -9.0)) * 5); var off := Vector2(sin(t * 90) * 3 * sh, 2.0 * sin(t * 1.7 + i) - 2)
			if mine:
				for q in 7: var a := q * TAU / 7 + t * 0.25; var L := 46.0 + 14 * sin(t * 1.9 + q * 2.1); draw_primitive(PackedVector2Array([p + off, p + off + Vector2(cos(a - 0.09), sin(a - 0.09)) * L, p + off + Vector2(cos(a + 0.09), sin(a + 0.09)) * L]), PackedColorArray([Color(c, 0.42), Color(c, 0), Color(c, 0)]), PackedVector2Array())
				draw_texture_rect(Game.haze, Rect2(p + off - Vector2(74, 74), Vector2(148, 148)), false, Color(c, 0.34 + 0.2 * beat))
				for q in 6: var u := fmod(t * 0.4 + q / 6.0, 1.0); var a := q * 2.4 + t * 0.7; draw_rect(Rect2((p + off + Vector2(cos(a), sin(a) * 0.8) * (62 * (1 - u) + 14)).round(), Vector2(2, 2)), Color(Elements.color(k, 3), sin(u * PI)))
			var n: int = cracks.get(id, 0); draw_texture_rect_region(stones, Rect2((p + off - Vector2(32, 31)).round(), Vector2(64, 72)), Rect2((0 if n == 0 and fmod(t + i, 1.7) > 0.22 else 3 if n == 0 else 1 if n < 2 else 2) * 64, kr * 72, 64, 72), (Color.WHITE if id in Save.run.open else Color(0.72, 0.72, 0.78)) if mine else Color(0.42, 0.42, 0.5)); if id not in Save.run.open: _bands(p + off, C_)
	if held.size(): # held up for everyone to see
		var kr := 3 if held.e == "wind" else Elements.BASE.find(held.e); var c := Elements.color(held.e, 2); var u := clampf(held.t * 3.2, 0, 1); u = 1 - pow(1 - u, 3); var a_ := minf(1, (2.6 - held.t) * 2.5); var p: Vector2 = held.from.lerp(game.hero.position + Vector2(0, -game.hero.kit.tall - 40 - 3 * sin(t * 4)), u); var z := 1.0 if held.t < 2.2 else maxf(0.05, 1 - (held.t - 2.2) * 2.5)
		draw_texture_rect(Game.haze, Rect2(p - Vector2(120, 120), Vector2(240, 240)), false, Color(c, 0.7 * a_))
		for q in 12: var a := q * TAU / 12 + t * 0.6; var L := (120.0 if q % 2 else 74.0) * (0.8 + 0.2 * sin(t * 5 + q)); draw_primitive(PackedVector2Array([p, p + Vector2(cos(a - 0.11), sin(a - 0.11)) * L, p + Vector2(cos(a + 0.11), sin(a + 0.11)) * L]), PackedColorArray([Color(Elements.color(held.e, 3), 0.75 * a_), Color(c, 0), Color(c, 0)]), PackedVector2Array())
		draw_set_transform(p.round(), 0, Vector2(z, z)); draw_texture_rect_region(stones, Rect2(-32, -31, 64, 72), Rect2(192, kr * 72, 64, 72)); draw_set_transform(Vector2.ZERO)
	if Save.run.lost.size() and absf(Save.run.lost.x - mid) < 370: # it burns where you fell, so that you can see it from far off
		var p := Vector2(Save.run.lost.x, game.world.ground(Save.run.lost.x)); var k: String = Elements.BASE[0]; for c in Save.run.lost.purse: if Save.run.lost.purse[c] > Save.run.lost.purse.get(k, 0): k = c
		for i in 9: var w := 9.0 - i; draw_rect(Rect2(p.x - w / 2, p.y - 130, w, 130), Color(Elements.color(k, 2), 0.05 + 0.02 * sin(t * 4)))
		draw_texture_rect(Game.haze, Rect2(p + Vector2(-34, -44), Vector2(68, 60)), false, Color(Elements.color(k, 2), 0.6)); for i in 3: _one(p + Vector2((i - 1) * 11, -8 - 3 * sin(t * 3 + i)), 3 if k == "wind" else Elements.BASE.find(k), 6 + (i + int(t * 4)) % 2)
	for q in loose: if q.t >= 0: _one(q.p, 3 if q.e == "wind" else Elements.BASE.find(q.e), 6 + int(t * 9) % 2)
func _one(p: Vector2, row: int, f: int) -> void: draw_texture_rect_region(pics, Rect2((p - Vector2(20, 22)).round(), Vector2(40, 40)), Rect2(f * 40, row * 40, 40, 40))
