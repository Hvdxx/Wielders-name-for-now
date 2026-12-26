class_name Elements
## The rules of the elements, with no scenes involved: the triangle, the mark each element
## leaves on what it hits, and what happens when a second element meets that mark.
##   Elements.matchup("fire", "grass") -> 1.5
##   Elements.reaction("wet", "fire") -> "steam"

const BASE := ["fire", "water", "grass"]
## Each base element's evolved form. The lore: a master feels the trace of their element in
## something that seems to be its opposite, and after long training can wield that too.
const EVOLVED := {"fire": "cold", "water": "storm", "grass": "diamond"}
const FAMILY := {"fire": "fire", "water": "water", "grass": "grass", "cold": "fire", "storm": "water", "diamond": "grass"}
const BEATS := {"fire": "grass", "grass": "water", "water": "fire"}
const STRONG := 1.5
const WEAK := 0.7

## The mark each element leaves, and how long it lasts (seconds).
const MARK := {"fire": "burning", "water": "wet", "grass": "rooted", "cold": "chilled", "storm": "", "diamond": ""}
const MARK_TIME := {"burning": 4.0, "wet": 6.0, "rooted": 5.0, "chilled": 4.0, "frozen": 2.4}

const REACTIONS := {
	"wet+fire": "steam", "burning+water": "steam",
	"rooted+fire": "wildfire", "burning+grass": "wildfire", "rooted+storm": "wildfire",
	"wet+grass": "bloom", "rooted+water": "bloom",
	"wet+cold": "freeze", "chilled+water": "freeze", "burning+cold": "steam",
	"wet+storm": "chain", "burning+storm": "chain",
	"rooted+diamond": "harvest", "frozen+diamond": "shatter", "frozen+fire": "shatter", "frozen+storm": "shatter", "frozen+grass": "shatter",
}
## name on screen, damage as a share of the blow that set it off, radius it reaches, what it does
const REACTION := {
	"steam": {"title": "STEAM BURST", "dmg": 1.4, "radius": 62.0, "stun": 1.1, "color": Color("e9f3f5")},
	"wildfire": {"title": "WILDFIRE", "dmg": 1.0, "radius": 88.0, "spread": "burning", "color": Color("ff9a2e")},
	"bloom": {"title": "OVERGROWTH", "dmg": 0.7, "radius": 70.0, "hold": 2.2, "heal": 6.0, "color": Color("b9c46a")},
	"freeze": {"title": "FREEZE", "dmg": 0.5, "radius": 56.0, "spread": "frozen", "color": Color("9fe4ff")},
	"chain": {"title": "CHAIN LIGHTNING", "dmg": 1.1, "radius": 150.0, "stun": 0.6, "color": Color("c7b4ff")},
	"harvest": {"title": "HARVEST", "dmg": 1.5, "radius": 60.0, "heal": 8.0, "color": Color("d8f6ff")},
	"shatter": {"title": "SHATTER", "dmg": 2.2, "radius": 64.0, "color": Color("dff6ff")},
}
## dark, main, light, hot
const COLORS := {
	"fire": [Color("6e1f1c"), Color("d1481f"), Color("f59a36"), Color("ffe9a0")],
	"water": [Color("1b3f6e"), Color("3489b4"), Color("7fd6de"), Color("e2fdff")],
	"grass": [Color("2c3a20"), Color("66743a"), Color("a9ae5c"), Color("eef5b4")],
	"cold": [Color("234a80"), Color("5aa0d6"), Color("b4e6f8"), Color("ffffff")],
	"storm": [Color("3a3270"), Color("7d70cc"), Color("c8b8ff"), Color("ffffff")],
	"diamond": [Color("2b2934"), Color("7fb0cc"), Color("d4f0fa"), Color("ffffff")],
}
## Damage multiplier of `att` against a target of element `def` ("" = none).
static func matchup(att: String, def: String) -> float:
	var a: String = FAMILY.get(att, "")
	if a == "" or def == "": return 1.0
	if BEATS[a] == def: return STRONG
	if BEATS[def] == a: return WEAK
	return 1.0

## What `element` sets off on something carrying `mark`, or "".
static func reaction(mark: String, element: String) -> String:
	return REACTIONS.get(mark + "+" + element, "")

## What a waking shrine and your blow make of each other. "" when they are the same.
static func shrine(at: String, element: String) -> String:
	if at == "storm": return {"fire": "chain", "water": "chain", "grass": "wildfire", "cold": "freeze", "diamond": "harvest"}.get(element, "")
	return reaction(MARK[at], element)

static func color(element: String, i := 1) -> Color: return COLORS[element][i]
