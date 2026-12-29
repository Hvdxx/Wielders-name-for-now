class_name Horde
extends Node2D
## The heart of it. Every shrine is shut, and round it is room for a great many of them at once. Call them up, the ways out close,
## and they come in waves, more each time. Every kill brings your great art back sooner. Beat the last wave and the shrine opens.
const WIDE := 470.0      ## how far either way the arena goes
const WAVES := 3
const MOB := {"hp": 0.8, "dmg": 0.5, "xp": 0.3, "speed": 1.35}    ## each of them is less than one met alone; it is the number that matters
const MOB_OUT := {"hp": 0.85, "dmg": 0.75, "xp": 0.6, "speed": 1.1} ## and those that roam in packs
const REAVERS := [[], [6], [4, 14]]                  ## which of each wave is one of the hard ones
const BACK := {"great": 1.1, "low": 0.5, "high": 0.5, "rush": 0.5, "ally": 0.4, "ward": 0.4} ## seconds each kill takes off
const STREAK := 3.2      ## kills this close together are one streak
const CRIES := {5: "ON A ROLL", 10: "RAMPAGE", 20: "UNSTOPPABLE", 35: "FORCE OF NATURE", 60: "NOTHING LEFT"}

## Every wave as {n: how many in all, live: how many at once}. depth: how often this shrine has been opened before.
static func plan(level: int, depth := 0) -> Array:
	var h := clampi((level - 1) / 2, 0, 6) + depth * 2; var out := []
	for w in WAVES: out.append({"n": mini(52, 13 + w * 5 + h * (2 + w)), "live": mini(24, 11 + w * 3 + h)})
	return out
static func size(level: int, depth := 0) -> int: return plan(level, depth).reduce(func(n, w): return n + w.n, 0)
## What it all pays, over and above what each of them drops.
static func pay(level: int, depth: int) -> int: return 12 + level + depth * 6
## Who comes: mostly small ones, a few to break it up. r: 0..1.
static func who(level: int, r: float) -> String:
	var L := [["imp", 6.0], ["moth", 2.0], ["toad", 1.6 if level > 1 else 0.0], ["spitter", 1.0], ["drifter", 1.0 if level > 3 else 0.0], ["shell", 0.8 if level > 3 else 0.0]]
	var q: float = r * L.reduce(func(n, k): return n + k[1], 0.0)
	for k in L: q -= k[1]; if q < 0: return k[0]
	return "imp"

var game: Game
var at := 0.0
var elem := "fire"
var name_ := ""
var level := 1
var depth := 0
var waves := []
var wave := 0
var sent := 0
var killed := 0          ## of this wave
var t := 0.0
var gap := 1.4           ## a breath between waves
var next_ := 0.0
var done := false
var wide := WIDE         ## a room of a run is a little smaller
var hard := false        ## and some of them are worse
var land := ""
var chief: Foe = null    ## who leads the last of them

func begin(g: Game, d: Dictionary) -> Horde:
	game = g; at = float(d.at); elem = d.elem; name_ = d.name; depth = int(Save.run.depth.get(str(d.at), 0)); level = maxi(1, mini(Save.run.level, g.world.foe_level(at) + 2 + depth)); waves = plan(level, depth); z_index = 1
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m; g.stage.add_child(self); return self
func left_() -> int: return waves[wave].n - killed if wave < waves.size() else 0
func tick(dt: float) -> void:
	t += dt; gap -= dt; next_ -= dt; queue_redraw(); if done or gap > 0: return
	var W: Dictionary = waves[wave]; var live := game.foes.filter(func(f): return f.state != "dead").size()
	while sent < W.n and live < W.live and next_ <= 0: _send(W); live += 1
	if killed >= W.n:
		wave += 1; sent = 0; killed = 0; gap = 1.8
		if wave >= waves.size(): done = true
		else: game.sfx.hit("roar", -2, 1.2); game.hud.shout("WAVE %d" % (wave + 1), elem); game.heal(0.12 if land == "" else 0.05)
func _send(W: Dictionary) -> void:
	next_ = 0.09; sent += 1; var side := 1.0 if randf() < 0.5 else -1.0; var x: float = clampf(game.hero.position.x + side * randf_range(130, 300), at - wide + 24, at + wide - 24); if absf(x - game.hero.position.x) < 110: x = clampf(game.hero.position.x - side * randf_range(130, 300), at - wide + 24, at + wide - 24)
	var e: String = elem if randf() < [0.75, 0.5, 0.4][mini(wave, 2)] else (Elements.BASE if land not in ["spire", "sky"] else ["fire", "water", "grass", "wind", "volt", "dark"]).pick_random(); if e not in Elements.FOES: e = Elements.BASE.pick_random()
	if hard and sent in [3, 8, 13] and wave < 2: var r2 := game.spawn("reaver", e, x, level); game.sfx.hit("roar", -4, 1.5); game.tip_guard(); r2.rest = 0.8; return
	if wave == waves.size() - 1 and sent == W.n and (land == "" or hard or waves.size() > 2): chief = game.spawn("brute", e, x, level + 1); chief.embolden(1.7); game.sfx.hit("roar", 1, 0.9); game.hud.shout("THEIR CHIEF", e); return
	if sent in REAVERS[mini(wave, 2)] and level > 2: var r_ := game.spawn("reaver", e, x, level); game.sfx.hit("roar", -4, 1.5); game.tip_guard(); r_.rest = 1.2; return
	game.spawn(who(level, randf()), e, x, level).thin(MOB)
func fell(_f: Foe) -> void: killed += 1

func _draw() -> void: # the ways out, shut
	if game == null: return
	var C: Array = Elements.COLORS[elem]; var up := clampf(t * 2.4, 0, 1)
	for s in [-1, 1]:
		var x: float = at + s * wide; if absf(x - game.cam.x - 320) > 380: continue
		var y := float(game.world.ground(x)); draw_texture_rect(Game.haze, Rect2(x - 60, y - 190, 120, 220), false, Color(C[2], 0.35 * up))
		for i in 11: var h := (150.0 + 34 * sin(i * 2.3 + t * 3)) * up; var q: float = x + (i - 5) * 4.0; for l in 3: var hh: float = h * [1.0, 0.72, 0.4][l]; draw_primitive(PackedVector2Array([Vector2(q - 5 + l, y + 4), Vector2(q + 3 * sin(t * 5 + i), y - hh), Vector2(q + 5 - l, y + 4)]), PackedColorArray([Color(C[l], 0.85), Color(C[l + 1], 0.5), Color(C[l], 0.85)]), PackedVector2Array())
