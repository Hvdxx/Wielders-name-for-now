class_name Gifts
## What a run can give you. Every gift belongs to one element and only makes sense for it: fire burns, water flows, grass grows, wind lifts,
## lightning jumps, the dark takes. Rules only, no scenes. A gift has three ranks; `v` is what `say` puts in place of # at each of them.
##   Gifts.offer("fire", {"kindling": 1}, rng, 3) -> ["fever", "kindling", "spread"]
## k: added to the hero's numbers (Trees.NONE). does: a behaviour, see Trip and Game._tempers. rare: 0 common, 1 rare, 2 the kind you build a run on.

const RARITY := ["", "RARE", "MYTHIC"]
const SHINE := [Color("c8bca8"), Color("78c8f0"), Color("ffc24a")]
const ODDS := [10.0, 5.0, 2.0]
const RANKS := 3

const ALL := {
	"fire": {
		"kindling": {"name": "Kindling", "say": "Burning foes take #% more from you", "v": [15, 24, 34], "does": "marked"},
		"fever": {"name": "Fever", "say": "The closer you are to dying, the harder you hit. Up to #% more", "v": [40, 60, 85], "does": "fever", "rare": 1},
		"flashpoint": {"name": "Flashpoint", "say": "A heavy blow on a burning foe explodes for #% of its damage", "v": [60, 90, 130], "does": "flashpoint", "rare": 2},
		"spread": {"name": "Wildfire Season", "say": "A burning foe that dies sets # others alight", "v": [2, 4, 7], "does": "spread"},
		"cauterize": {"name": "Cauterize", "say": "Killing a burning foe heals #% of your health", "v": [2, 3, 4], "does": "cauterize"},
		"whitest": {"name": "Whiter Still", "say": "For # seconds after White Heat, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"heel": {"name": "Smouldering Heel", "say": "Heavy blows set the ground alight. It burns #% harder", "v": [0, 60, 120], "does": "patch"},
		"hunger": {"name": "Hungry Flame", "say": "What you kill explodes, at #%", "v": [100, 150, 210], "does": "burst", "rare": 1},
		"backdraft": {"name": "Backdraft", "say": "Dash through foes to burn them, for # damage", "v": [9, 16, 25], "does": "dash"},
		"twice": {"name": "Twice Lit", "say": "Heavy blows strike again a moment later, at #%", "v": [40, 60, 85], "does": "echo", "rare": 2},
		"tinder": {"name": "Dry Tinder", "say": "Every reaction fills #% of your form. Turned attacks, twice that", "v": [6, 10, 15], "does": "quick"},
		"again": {"name": "Hot Landing", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "Never Come Down", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "Thermals", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
		"candle": {"name": "Both Ends", "say": "Hit #% harder. Stop hitting, and you are what burns", "v": [30, 45, 62], "does": "candle", "rare": 2, "cost": true},
	},
	"water": {
		"soaked": {"name": "Waterlogged", "say": "Wet foes hit you for #% less", "v": [18, 28, 38], "does": "soaked"},
		"fifth": {"name": "Every Fifth Wave", "say": "Each fifth blow sends a wave along the ground, at #%", "v": [90, 140, 200], "does": "fifth", "rare": 2},
		"current": {"name": "Go With It", "say": "Your first blow after a dash hits #% harder", "v": [45, 70, 100], "does": "current"},
		"pressure": {"name": "Pressure", "say": "#% more damage for every foe near you, up to six", "v": [3, 5, 7], "does": "pressure", "rare": 1},
		"ebb": {"name": "Ebb and Return", "say": "A blow you block gives back #% of your health", "v": [3, 5, 7], "does": "ebb"},
		"undertow": {"name": "Deeper Tide", "say": "For # seconds after Riptide, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"flood": {"name": "Flood Line", "say": "Heavy blows leave deep water behind. It hurts #% more", "v": [0, 60, 120], "does": "patch"},
		"tow": {"name": "Long Tow", "say": "Heavy blows drag in everyone within # paces", "v": [17, 23, 30], "does": "pull", "rare": 1},
		"rainskin": {"name": "Rain Skin", "say": "Every kill heals #% of your health", "v": [1, 2, 3], "does": "leech"},
		"slipstream": {"name": "Slipstream", "say": "Dash through foes to soak them, for # damage", "v": [9, 16, 25], "does": "dash"},
		"second": {"name": "Second Wave", "say": "Heavy blows strike again a moment later, at #%", "v": [40, 60, 85], "does": "echo", "rare": 2},
		"again": {"name": "Depth Charge", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "Above Water", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "Spring Tide", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
		"tide": {"name": "High Tide", "say": "Above half health you hit #% harder. Below it, a tenth softer", "v": [30, 45, 62], "does": "tide", "rare": 2, "cost": true},
	},
	"grass": {
		"ripe": {"name": "Ripe", "say": "Rooted foes take #% more from you", "v": [18, 28, 40], "does": "marked"},
		"strangler": {"name": "Strangler Fig", "say": "Roots squeeze: # damage twice a second to whoever they hold", "v": [4, 7, 11], "does": "squeeze", "rare": 1},
		"flowers": {"name": "Where They Fall", "say": "Every sixth kill grows a flower that heals #%", "v": [6, 9, 13], "does": "flowers"},
		"thornskin": {"name": "Thornskin", "say": "Whoever hits you is rooted and takes # damage", "v": [20, 36, 58], "does": "thorns"},
		"standing": {"name": "Take Root", "say": "Fighting without moving your feet hits #% harder", "v": [20, 30, 42], "does": "standing"},
		"hunt": {"name": "Longer Hunt", "say": "For # seconds after Wild Hunt, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"longroots": {"name": "Long Roots", "say": "Heavy blows leave roots in the ground. They hurt #% more", "v": [0, 60, 120], "does": "patch"},
		"seedburst": {"name": "Seedburst", "say": "What you kill bursts into thorns, at #%", "v": [100, 150, 210], "does": "burst", "rare": 1},
		"sap": {"name": "Rising Sap", "say": "Every kill heals #% of your health", "v": [1, 2, 3], "does": "leech"},
		"brush": {"name": "Brush Past", "say": "Dash through foes to root them, for # damage", "v": [9, 16, 25], "does": "dash"},
		"oldwood": {"name": "Old Wood", "say": "+# health, and a tenth less damage taken", "v": [25, 45, 70], "k": "hp", "does": "bark", "rare": 2},
		"again": {"name": "Burst Pod", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "Never Touch Earth", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "Canopy", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
		"heartwood": {"name": "Heartwood", "say": "Take #% less damage. You move a fifth slower", "v": [24, 34, 44], "does": "heartwood", "rare": 2, "cost": true},
	},
	"wind": {
		"weightless": {"name": "Weightless", "say": "Foes in the air take #% more from you", "v": [25, 40, 58], "does": "aloft"},
		"momentum": {"name": "Momentum", "say": "Every hit in a row makes the next one harder. Up to #% more", "v": [30, 48, 70], "does": "momentum", "rare": 2},
		"freefall": {"name": "Feet Off the Ground", "say": "Everything you do in the air hits #% harder", "v": [20, 32, 45], "does": "freefall"},
		"crosswind": {"name": "Crosswind", "say": "#% more critical blows, and each brings your skill a second closer", "v": [8, 13, 19], "does": "crit"},
		"tailwind": {"name": "Tailwind", "say": "You move #% faster, and sprinting past foes sweeps them up", "v": [10, 16, 23], "does": "speed"},
		"thousand": {"name": "A Thousand More", "say": "For # seconds after Thousand Cuts, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"updraft": {"name": "Rough Lift", "say": "Heavy blows throw foes into the air, #% higher", "v": [0, 20, 40], "does": "lift", "rare": 1},
		"quills": {"name": "Loose Quills", "say": "What you kill bursts into blades, at #%", "v": [100, 150, 210], "does": "burst", "rare": 1},
		"slip": {"name": "Slip Past", "say": "Dash through foes to sweep them up, for # damage", "v": [9, 16, 25], "does": "dash"},
		"said": {"name": "Said Twice", "say": "Heavy blows strike again a moment later, at #%", "v": [40, 60, 85], "does": "echo", "rare": 2},
		"eyewall": {"name": "Eye Wall", "say": "Heavy blows drag in everyone within # paces", "v": [17, 23, 30], "does": "pull"},
		"again": {"name": "Clap", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "Kite", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "Thin Air", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
		"paper": {"name": "Paper Thin", "say": "Strike #% faster. Everything hits you a third harder", "v": [16, 25, 35], "does": "paper", "rare": 2, "cost": true},
	},
	"volt": {
		"arcs": {"name": "Forked", "say": "Every blow also jumps to # more nearby", "v": [1, 2, 4], "does": "arcs", "rare": 1},
		"static": {"name": "Static", "say": "Each twelfth blow calls a bolt down, at #%", "v": [150, 220, 310], "does": "static", "rare": 2},
		"conductor": {"name": "Good Conductor", "say": "Shocked foes take #% more from you", "v": [15, 24, 34], "does": "marked"},
		"seize": {"name": "Seize Up", "say": "A heavy blow on a shocked foe locks it for #/10 of a second", "v": [7, 11, 16], "does": "seize"},
		"overclock": {"name": "Overclocked", "say": "#% more critical blows, and each brings your skill a second closer", "v": [8, 13, 19], "does": "crit"},
		"capacitor": {"name": "Capacitor", "say": "For # seconds after Lightning Rod, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"quickstep": {"name": "Shortest Path", "say": "You move #% faster, and sprinting past foes shocks them", "v": [10, 16, 23], "does": "speed"},
		"livewire": {"name": "Through Current", "say": "Dash through foes to shock them, for # damage", "v": [11, 19, 29], "does": "dash"},
		"fuse": {"name": "Blown Fuse", "say": "What you kill bursts into sparks, at #%", "v": [100, 150, 210], "does": "burst", "rare": 1},
		"thunderclap": {"name": "Thunder After", "say": "Heavy blows strike again a moment later, at #%", "v": [40, 60, 85], "does": "echo", "rare": 2},
		"charge": {"name": "Trickle Charge", "say": "Every reaction fills #% of your form. Turned attacks, twice that", "v": [6, 10, 15], "does": "quick"},
		"again": {"name": "Discharge", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "No Ground", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "No Resistance", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
		"overdraw": {"name": "Overdraw", "say": "Your skill never has to wait. Each use costs # health", "v": [9, 7, 5], "does": "overdraw", "rare": 2, "cost": true},
	},
	"dark": {
		"hunger": {"name": "It Feeds", "say": "#% of the damage you do comes back to you as health", "v": [2, 3, 4], "does": "drain", "rare": 1},
		"pact": {"name": "The Bargain", "say": "Hit #% harder. It costs you a fifth of your health", "v": [30, 45, 62], "does": "pact", "rare": 2, "cost": true},
		"reaper": {"name": "Last Breath", "say": "Foes below #% health simply end", "v": [12, 18, 25], "does": "reap", "rare": 1},
		"doom": {"name": "Marked for It", "say": "Cursed foes take #% more from you", "v": [15, 24, 34], "does": "marked"},
		"shades": {"name": "Company", "say": "Every fourth kill sends its shadow at someone else, at #%", "v": [120, 180, 250], "does": "shades"},
		"longnight": {"name": "Longer Night", "say": "For # seconds after Nightfall, every blow is critical", "v": [4, 6, 8], "does": "great", "rare": 1},
		"grave": {"name": "Open Grave", "say": "Heavy blows leave a dark place behind. It hurts #% more", "v": [0, 60, 120], "does": "patch"},
		"gravity": {"name": "Everything Falls In", "say": "Heavy blows drag in everyone within # paces", "v": [17, 23, 30], "does": "pull", "rare": 1},
		"through": {"name": "Through and Through", "say": "Dash through foes to curse them, for # damage", "v": [11, 19, 29], "does": "dash"},
		"twofold": {"name": "Your Shadow Too", "say": "Heavy blows strike again a moment later, at #%", "v": [40, 60, 85], "does": "echo", "rare": 2},
		"cornered": {"name": "Nothing to Lose", "say": "The closer you are to dying, the harder you hit. Up to #% more", "v": [40, 60, 85], "does": "fever"},
		"again": {"name": "Trapdoor", "say": "Your air jump goes off like a blast, for # damage", "v": [22, 38, 58], "does": "again", "needs": "leap"},
		"aerial": {"name": "Held Up", "say": "A kill in the air gives you the air jump back, and #% of your health", "v": [1, 2, 3], "does": "aerial", "rare": 2, "needs": "leap"},
		"wings": {"name": "No Floor", "say": "Flying costs nothing, and you hit #% harder while you do", "v": [15, 26, 38], "does": "wings", "rare": 1, "needs": "soar"},
	},
}

## What it does at this rank (1 to 3), in words.
static func say(e: String, id: String, rank: int) -> String:
	var g: Dictionary = ALL[e][id]; var n: int = g.v[clampi(rank, 1, RANKS) - 1]; var s: String = g.say
	if n == 0: s = s.get_slice(". It", 0).get_slice(". They", 0).get_slice(", #", 0) # the first rank of these is simply that it happens
	return s.replace("#", str(n))
static func rare(e: String, id: String) -> int: return ALL[e][id].get("rare", 0)
## How strong a behaviour is in this hand, or 0 (a rank whose number is 0 still counts as there: see `has`).
static func has(e: String, does: String, mine: Dictionary) -> bool: return mine.keys().any(func(id): return ALL[e].has(id) and ALL[e][id].does == does)
static func much(e: String, does: String, mine: Dictionary) -> float:
	var n := 0.0; for id in mine: if ALL[e].has(id) and ALL[e][id].does == does: n += ALL[e][id].v[clampi(int(mine[id]), 1, RANKS) - 1]
	return n
## A few to choose from, no two alike, none already as good as it gets. luck: how much likelier the good ones are.
## known: the moves they have; some gifts only mean something with one of them.
static func offer(e: String, mine: Dictionary, r: RandomNumberGenerator, n := 3, luck := 0.0, known := []) -> Array:
	var left: Array = ALL[e].keys().filter(func(id): return int(mine.get(id, 0)) < RANKS and (not ALL[e][id].has("needs") or ALL[e][id].needs in known)); var out := []
	while left.size() and out.size() < n:
		var w: Array = left.map(func(id): return ODDS[rare(e, id)] * (1 + luck * rare(e, id)) * (1.5 if mine.has(id) else 1.0)); var q: float = r.randf() * w.reduce(func(a, b): return a + b, 0.0); var k := 0
		while k < left.size() - 1 and q >= w[k]: q -= w[k]; k += 1
		out.append(left.pop_at(k))
	return out
## Only what you already have, to make better.
static func raise(e: String, mine: Dictionary, r: RandomNumberGenerator, n := 3) -> Array:
	var left: Array = mine.keys().filter(func(id): return ALL[e].has(id) and int(mine[id]) < RANKS); var out := []
	while left.size() and out.size() < n: out.append(left.pop_at(r.randi_range(0, left.size() - 1)))
	return out
## The form is never a card: it comes with the first of the great ones (Trip._felled).
## Two ways to go, and a run only has time for one of them. Up: everything back with a second jump, or flight. Beside you: a companion, or a guard.
const FORKS := [["leap", "soar"], ["ally", "ward"]]
const AFTER := {"dive": "root", "soar": "root", "ward": "form"}   ## what these ask for in a run, where it is not what the tree asks
static func other(id: String) -> String:
	for f in FORKS: if id in f: return f[1 - f.find(id)]
	return ""
static func open_(id: String, known: Array, depth: int) -> bool:
	var from: String = AFTER.get(id, Trees.SHAPE[id].from); return id != "form" and id not in known and other(id) not in known and (from == "" or from in known) and Trees.SHAPE[id].lv <= 4 + depth
## Moves you could learn next: whatever hangs off something you know. Where there are two ways, both are laid down side by side, or neither.
static func arts(known: Array, r: RandomNumberGenerator, depth: int, n := 3) -> Array:
	var left: Array = Trees.SHAPE.keys().filter(func(id): return open_(id, known, depth) and (other(id) == "" or open_(other(id), known, depth))); var out := []
	while left.size() and out.size() < n:
		var id: String = left.pop_at(r.randi_range(0, left.size() - 1)); var o := other(id)
		if o == "": out.append(id)
		elif out.size() <= n - 2: left.erase(o); var f: Array = FORKS.filter(func(q): return id in q)[0]; out.append_array(f)
	return out

# ------------------------------------------------------------------ between runs
## What an element's own treasure buys at the Hearth, for that element and for good. cost: at each step.
const HEARTH := {
	"body": {"name": "Body", "say": "+15 health", "cost": [30, 60, 110, 180]},
	"will": {"name": "Will", "say": "5% more damage", "cost": [40, 80, 140, 220]},
	"luck": {"name": "Second Look", "say": "One more new set of cards in a run", "cost": [35, 90, 170]},
	"head": {"name": "Head Start", "say": "Begin every run with a gift", "cost": [70, 200]},
	"last": {"name": "Not Yet", "say": "Once in a run, get up again", "cost": [150]},
}
static func price(id: String, have: int) -> int: return HEARTH[id].cost[have] if have < HEARTH[id].cost.size() else -1
