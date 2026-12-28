class_name Trees
## The skill tree of each element. Fifteen things to learn, every one a new move, laid out the same way for all four, but
## each with its own name and meaning. A point comes with every level, and each element has its
## own points, so a hero you meet later has theirs waiting.
##   Trees.can("fire", "form", ["root", "call"], 6, 4) -> true

## id: where it sits (column, row), what must be learned first, level needed, what it changes
## A hero begins with three blows, one jump and a dash. The rest is in here: left the string, middle the arts, right the way they move and the form.
const SHAPE := {
	"root": {"at": Vector2(3, 0), "from": "", "lv": 1, "k": {"art": 1.0, "hp": 10.0}},
	"str4": {"at": Vector2(0, 1), "from": "root", "lv": 2, "k": {"string": 1.0}}, "leap": {"at": Vector2(6, 1), "from": "root", "lv": 2, "k": {"leap": 1.0}}, "deep": {"at": Vector2(2, 1), "from": "root", "lv": 3, "k": {"low": 1.0}},
	"dive": {"at": Vector2(6, 2), "from": "leap", "lv": 3, "k": {"dive": 1.0}}, "str5": {"at": Vector2(0, 2), "from": "str4", "lv": 4, "k": {"string": 1.0}}, "high": {"at": Vector2(4, 1), "from": "root", "lv": 5, "k": {"high": 1.0}}, "soar": {"at": Vector2(6, 3), "from": "dive", "lv": 5, "k": {"soar": 1.0}},
	"str6": {"at": Vector2(0, 3), "from": "str5", "lv": 7, "k": {"string": 1.0}}, "great": {"at": Vector2(3, 1), "from": "root", "lv": 6, "cost": 2, "k": {"great": 1.0}}, "form": {"at": Vector2(3, 2), "from": "great", "lv": 8, "cost": 2, "k": {"can_form": 1.0}}, "rush": {"at": Vector2(2, 3), "from": "deep", "lv": 7, "cost": 2, "k": {"rush": 1.0}}, "ward": {"at": Vector2(4, 3), "from": "high", "lv": 9, "cost": 2, "k": {"ward": 1.0}},
	"ally": {"at": Vector2(3, 3), "from": "form", "lv": 10, "cost": 2, "k": {"ally": 1.0}}, "edge": {"at": Vector2(0, 4), "from": "str6", "lv": 11, "cost": 2, "k": {"edge": 1.0}},
}
## What simply comes with a level. Nothing here is a choice, so nobody is asked to spend a point on it.
const GROWS := [
	{"lv": 3, "k": {"skill": 0.2}, "say": "Skills and arts return 20% sooner"}, {"lv": 4, "k": {"dmg": 0.1}, "say": "10% more damage"}, {"lv": 5, "k": {"reach": 0.15, "crit": 0.07}, "say": "Longer reach, and critical hits come twice as often"}, {"lv": 6, "k": {"surge": 0.35}, "say": "Your form fills 35% faster"},
	{"lv": 7, "k": {"power": 0.4}, "say": "Skills and arts hit 40% harder"}, {"lv": 8, "k": {"react": 0.4, "wide": 0.25}, "say": "Reactions hit harder and reach further"}, {"lv": 10, "k": {"dmg": 0.15, "feed": 3.0}, "say": "15% more damage, and a kill heals 3"}, {"lv": 12, "k": {"form": 5.0}, "say": "Your form lasts 5 seconds longer"},
]
const WORDS := {
	"fire": {"great": ["White Heat", "I. There and back through everyone, too fast to follow. Then all of it goes up"], "root": ["Flame Road", "SKILL. A road of fire runs along the ground. And +10 health"], "str4": ["Phoenix Wings", "A fourth blow: wings of fire strike on both sides. One more blow in the air"], "str5": ["Dragon Fist", "A fifth blow that throws them into the air. One more blow in the air too"], "str6": ["Lion's Roar", "A sixth blow to finish the string: a lion of flame"], "leap": ["Hot Air", "Jump once more in the air"], "dive": ["Meteor", "DOWN and ATTACK in the air. Also: ATTACK at a sprint, to charge"], "soar": ["Take Wing", "Sprint and jump, and the fire carries you: you can fly"], 
		"deep": ["Eruption", "DOWN and SKILL. Pillars of fire break out on both sides"], "high": ["Falling Star", "SKILL in the air. Come down burning, and explode"], "ally": ["Phoenix", "CALL. A bird of fire hunts beside you"], "rush": ["Wyrm", "SKILL at a sprint. A dragon of flame runs on without you"], "ward": ["Ring of Embers", "DOWN and CALL. Fire circles you, burns foes and eats shots"], "edge": ["Backdraft", "The last blow of a string explodes"], "form": ["AZURE FLAME", "Burn blue: very fast, and the ground stays scorched"]},
	"water": {"great": ["Leviathan", "I. A sphere of water lifts them off the ground, and something comes up through it"], "root": ["Tidewall", "SKILL. A wall of water bursts up round you. And +10 health"], "str4": ["Twin Carp", "A fourth blow: two great carp leap out, one to each side. One more blow in the air"], "str5": ["Drowned Arm", "A fifth blow that throws them into the air. One more blow in the air too"], "str6": ["Shark", "A sixth blow to finish the string. It comes up under them"], "leap": ["Spray", "Jump once more in the air"], "dive": ["Cataract", "DOWN and ATTACK in the air. Also: ATTACK at a sprint, to charge"], "soar": ["Ride the Wave", "Sprint and jump, and the wave rises with you: you can fly"], 
		"deep": ["Whirlpool", "DOWN and SKILL. It drags them in and drowns them"], "high": ["Spears of Rain", "SKILL in the air. The rain comes down pointed"], "ally": ["Manta", "CALL. It swallows shots and strikes for you"], "rush": ["Breaker", "SKILL at a sprint. A great wave carries them off"], "ward": ["Bubble", "DOWN and CALL. It takes blows for you, then bursts"], "edge": ["Second Wave", "The last blow of a string sends a wave on"], "form": ["ABYSS", "The deep rises in you: the ground stays flooded"]},
	"grass": {"great": ["The Old Hands", "I. Two hands of root rise on either side of them, and clap"], "root": ["Old Roots", "SKILL. Roots take hold of everyone ahead. And +10 health"], "str4": ["Briar Lash", "A fourth blow: brambles strike out on both sides. One more blow in the air"], "str5": ["Oak Fist", "A fifth blow that throws them into the air. One more blow in the air too"], "str6": ["Flytrap", "A sixth blow to finish the string. It is very hungry"], "leap": ["Springwood", "Jump once more in the air"], "dive": ["Windfall", "DOWN and ATTACK in the air. Also: ATTACK at a sprint, to charge"], "soar": ["High Branches", "Sprint and jump, and a branch grows under you: you can cross the sky"], 
		"deep": ["Strangle", "DOWN and SKILL. Vines take hold of everyone near"], "high": ["Seedfall", "SKILL in the air. Heavy pods that burst into thorns"], "ally": ["Sapling", "CALL. It spits seeds, and its shade heals you"], "rush": ["Leafstorm", "SKILL at a sprint. A whirl of sharp leaves walks ahead"], "ward": ["Thorn Hedge", "DOWN and CALL. Two walls of thorns; nothing gets by"], "edge": ["Razor Season", "The last blow of a string throws five blades"], "form": ["FULL BLOOM", "Everything flowers at once, and the ground stays wild"]},
	"wind": {"great": ["Eye of the Storm", "I. A whirlwind takes them off the ground. Then something very large falls on it"], "root": ["Gust Front", "SKILL. Two walls of air roll out, one to each side. And +10 health"], "str4": ["Pinwheel", "A fourth blow: round and round with both fans open. One more blow in the air"], "str5": ["Lift", "A fifth blow that throws them into the air. One more blow in the air too"], "str6": ["Three Edges", "A sixth blow to finish the string: three blades of air at once"], "leap": ["Second Step", "Jump once more in the air"], "dive": ["Stoop", "DOWN and ATTACK in the air. Also: ATTACK at a sprint, to charge"], "soar": ["Ride the Air", "Sprint and jump, and you are flying. Falling costs nothing, climbing does"],
		"deep": ["Updraft", "DOWN and SKILL. The air goes up, and so does everyone near you"], "high": ["Feather Rain", "SKILL in the air. A fan of blades, straight down"], "ally": ["Falcon", "CALL. It circles, and falls on whatever you fight"], "rush": ["Whirlwind", "SKILL at a sprint. It walks ahead and keeps what it catches"], "ward": ["Ring of Knives", "DOWN and CALL. Blades circle you, cut foes and eat shots"], "edge": ["Slipstream", "The last blow of a string sends two blades on"], "form": ["TEMPEST", "The storm puts on armour: very fast, and the ground stays swept"]},
}
const NONE := {"dmg": 0.0, "react": 0.0, "wide": 0.0, "surge": 0.0, "form": 0.0, "dash": 0.0, "skill": 0.0, "swap": 0.0, "leech": 0.0, "burn": 0.0, "hold": 0.0, "hp": 0.0, "reach": 0.0, "power": 0.0, "feed": 0.0, "can_form": 0.0, "low": 0.0, "high": 0.0, "ally": 0.0, "rush": 0.0, "ward": 0.0, "edge": 0.0, "leap": 0.0, "art": 0.0, "string": 0.0, "dive": 0.0, "soar": 0.0, "crit": 0.0, "great": 0.0}
const TOP := 22

static var extra := 0   ## one more point for each great beast that has been beaten
static func cost(id: String) -> int: return SHAPE[id].get("cost", 1)
static func points(level: int, learned: Array) -> int: return level + extra - learned.reduce(func(n, id): return n + cost(id), 0)
static func can(id: String, learned: Array, level: int) -> bool: return id not in learned and points(level, learned) >= cost(id) and level >= SHAPE[id].lv and (SHAPE[id].from == "" or SHAPE[id].from in learned)
## Whether there is anything to spend a point on just now.
static func ready(learned: Array, level: int) -> bool: return SHAPE.keys().any(func(id): return can(id, learned, level))
## Everything a hero's learning, and their level, add up to.
static func sum(learned: Array, level := 1) -> Dictionary:
	var m := NONE.duplicate()
	for id in learned: for k in SHAPE[id].k: m[k] += SHAPE[id].k[k]
	for g in GROWS: if level >= g.lv: for k in g.k: m[k] += g.k[k]
	return m
## Experience from this level to the next.
static func need(level: int) -> int: return int((50 + level * 46 + level * level * 11) * 2.5)
