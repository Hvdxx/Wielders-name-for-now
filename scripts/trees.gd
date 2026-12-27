class_name Trees
## The skill tree of each element. Sixteen things to learn, laid out the same way for all three, but
## each with its own name and meaning. A point comes with every level, and each element has its
## own points, so a hero you meet later has theirs waiting.
##   Trees.can("fire", "form", ["root", "call"], 6, 4) -> true

## id: where it sits (column, row), what must be learned first, level needed, what it changes
const SHAPE := {
	"root": {"at": Vector2(3, 0), "from": "", "lv": 1, "k": {"hp": 20.0}},
	"hit1": {"at": Vector2(1, 1), "from": "root", "lv": 1, "k": {"dmg": 0.15}}, "hit2": {"at": Vector2(0, 2), "from": "hit1", "lv": 3, "k": {"reach": 0.2}}, "hit3": {"at": Vector2(1, 3), "from": "hit2", "lv": 7, "k": {"dmg": 0.25, "feed": 3.0}},
	"art1": {"at": Vector2(3, 1), "from": "root", "lv": 2, "k": {"skill": 0.25}}, "art2": {"at": Vector2(3, 2), "from": "art1", "lv": 4, "k": {"power": 0.5}}, "art3": {"at": Vector2(3, 3), "from": "art2", "lv": 8, "k": {"react": 0.5, "wide": 0.25}},
	"deep": {"at": Vector2(2, 2), "from": "art1", "lv": 3, "k": {"low": 1.0}}, "high": {"at": Vector2(4, 2), "from": "art1", "lv": 5, "k": {"high": 1.0}}, "ally": {"at": Vector2(3, 4), "from": "art3", "lv": 9, "k": {"ally": 1.0}},
	"edge": {"at": Vector2(1, 4), "from": "hit3", "lv": 10, "k": {"edge": 1.0}}, "rush": {"at": Vector2(2, 4), "from": "deep", "lv": 6, "k": {"rush": 1.0}}, "ward": {"at": Vector2(4, 4), "from": "high", "lv": 8, "k": {"ward": 1.0}},
	"call": {"at": Vector2(5, 1), "from": "root", "lv": 3, "k": {"surge": 0.35}}, "form": {"at": Vector2(6, 2), "from": "call", "lv": 6, "k": {"can_form": 1.0}}, "long": {"at": Vector2(5, 3), "from": "form", "lv": 10, "k": {"form": 5.0}},
}
const WORDS := {
	"fire": {"root": ["Banked Coals", "+20 health"], "hit1": ["Kindled Fists", "+15% damage"], "hit2": ["Licking Flame", "Blows reach 20% further"], "hit3": ["Fed Fire", "+25% damage, and a kill heals 3"],
		"art1": ["Dry Tinder", "Flame Road returns 25% sooner"], "art2": ["Bonfire", "Flame Road hits 50% harder"], "art3": ["Firestorm", "Reactions hit 50% harder and reach further"], "deep": ["Eruption", "DOWN and SKILL. Pillars of fire break out on both sides"], "high": ["Falling Star", "SKILL in the air. Come down burning, and explode"], "ally": ["Phoenix", "CALL. A bird of fire hunts beside you"], "rush": ["Wyrm", "SKILL at a sprint. A dragon of flame runs on without you"], "ward": ["Ring of Embers", "DOWN and CALL. Fire circles you, burns foes and eats shots"], "edge": ["Backdraft", "The last blow of a string explodes"], "call": ["Inner Heat", "Your form fills 35% faster"], "form": ["AZURE FLAME", "Burn blue: very fast, and the ground stays scorched"], "long": ["Slow Fuse", "Azure Flame lasts 5 seconds longer"]},
	"water": {"root": ["Still Pool", "+20 health"], "hit1": ["Sharp Current", "+15% damage"], "hit2": ["Long Tide", "Whips reach 20% further"], "hit3": ["Undertow", "+25% damage, and a kill heals 3"],
		"art1": ["Quick Ebb", "Tidewall returns 25% sooner"], "art2": ["Breaker", "Tidewall hits 50% harder"], "art3": ["Flood", "Reactions hit 50% harder and reach further"], "deep": ["Whirlpool", "DOWN and SKILL. It drags them in and drowns them"], "high": ["Spears of Rain", "SKILL in the air. The rain comes down pointed"], "ally": ["Manta", "CALL. It swallows shots and strikes for you"], "rush": ["Breaker", "SKILL at a sprint. A great wave carries them off"], "ward": ["Bubble", "DOWN and CALL. It takes blows for you, then bursts"], "edge": ["Second Wave", "The last blow of a string sends a wave on"], "call": ["Rising Damp", "Your form fills 35% faster"], "form": ["ABYSS", "The deep rises in you: the ground stays flooded"], "long": ["No Shore", "Abyss lasts 5 seconds longer"]},
	"grass": {"root": ["Deep Soil", "+20 health"], "hit1": ["Hard Seeds", "+15% damage"], "hit2": ["Windborne", "Seeds fly 20% further"], "hit3": ["Windfall", "+25% damage, and a kill heals 3"],
		"art1": ["Early Spring", "Old Roots returns 25% sooner"], "art2": ["Heartwood", "Old Roots hits 50% harder"], "art3": ["Wild Growth", "Reactions hit 50% harder and reach further"], "deep": ["Strangle", "DOWN and SKILL. Vines take hold of everyone near"], "high": ["Seedfall", "SKILL in the air. Heavy pods that burst into thorns"], "ally": ["Sapling", "CALL. It spits seeds, and its shade heals you"], "rush": ["Leafstorm", "SKILL at a sprint. A whirl of sharp leaves walks ahead"], "ward": ["Thorn Hedge", "DOWN and CALL. Two walls of thorns; nothing gets by"], "edge": ["Razor Season", "The last blow of a string throws five blades"], "call": ["Sap Rising", "Your form fills 35% faster"], "form": ["FULL BLOOM", "Everything flowers at once, and the ground stays wild"], "long": ["Ten Thousand Years", "Full Bloom lasts 5 seconds longer"]},
}
const NONE := {"dmg": 0.0, "react": 0.0, "wide": 0.0, "surge": 0.0, "form": 0.0, "dash": 0.0, "skill": 0.0, "swap": 0.0, "leech": 0.0, "burn": 0.0, "hold": 0.0, "hp": 0.0, "reach": 0.0, "power": 0.0, "feed": 0.0, "can_form": 0.0, "low": 0.0, "high": 0.0, "ally": 0.0, "rush": 0.0, "ward": 0.0, "edge": 0.0, "leap": 0.0}
const TOP := 20

static var extra := 0   ## one more point for each great beast that has been beaten
static func points(level: int, learned: Array) -> int: return level + extra - learned.size()
static func can(id: String, learned: Array, level: int) -> bool: return id not in learned and points(level, learned) > 0 and level >= SHAPE[id].lv and (SHAPE[id].from == "" or SHAPE[id].from in learned)
## Everything a hero's learning adds up to.
static func sum(learned: Array) -> Dictionary:
	var m := NONE.duplicate()
	for id in learned: for k in SHAPE[id].k: m[k] += SHAPE[id].k[k]
	return m
## Experience from this level to the next.
static func need(level: int) -> int: return 50 + level * 46 + level * level * 11
