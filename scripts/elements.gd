class_name Elements
## The rules of the elements, with no scenes involved: the triangle, the mark each element
## leaves on what it hits, and what happens when a second element meets that mark.
##   Elements.matchup("fire", "grass") -> 1.5
##   Elements.reaction("wet", "fire") -> "steam"

const BASE := ["fire", "water", "grass"]
## Wind stands outside the triangle: nothing beats it and it beats nothing. What it does is carry the others further.
const ALL := ["fire", "water", "grass", "wind", "volt", "dark"]
## Each element taken as far as it goes. An evolved form is always more of the same thing, never a
## different one: ice, lightning, crystal and the rest belong to heroes who are still to come.
const FOES := ["fire", "water", "grass", "wind", "volt", "dark"]  ## what they come in
const EVOLVED := {"volt": "arc", "dark": "void", "fire": "azure", "water": "abyss", "grass": "elder", "wind": "gale"}
const FAMILY := {"volt": "volt", "arc": "volt", "dark": "dark", "void": "dark", "fire": "fire", "water": "water", "grass": "grass", "azure": "fire", "abyss": "water", "elder": "grass", "wind": "wind", "gale": "wind"}
const BEATS := {"volt": "water", "fire": "grass", "grass": "water", "water": "fire"}
const STRONG := 1.5
const WEAK := 0.7
const STRONG_GREAT := 1.15  ## against bosses and rivals: they have learned to stand it
const REACT_GREAT := 0.6    ## and reactions of the element that beats them do this much

## The mark each element leaves, and how long it lasts (seconds).
const MARK := {"": "", "volt": "shocked", "arc": "shocked", "dark": "cursed", "void": "cursed", "fire": "burning", "water": "wet", "grass": "rooted", "azure": "burning", "abyss": "wet", "elder": "rooted", "wind": "swept", "gale": "swept"}
const MARK_TIME := {"shocked": 5.0, "cursed": 6.0, "burning": 4.0, "wet": 6.0, "rooted": 5.0, "swept": 5.0}
const FAN := 1.5        ## fire and wind feed each other: each lands this much harder on what the other has marked
static func feeds(mark: String, e: String) -> bool: return mark == "burning" and FAMILY.get(e, "") == "wind" or mark == "swept" and FAMILY.get(e, "") == "fire"
const DEEPER := 1.5     ## how much more a reaction does when an evolved form sets it off

const REACTIONS := {
	"wet+volt": "electrocute", "shocked+water": "electrocute", "burning+volt": "plasma", "shocked+fire": "plasma", "swept+volt": "thunderhead", "shocked+wind": "thunderhead",
	"burning+dark": "blackflame", "cursed+fire": "blackflame", "wet+dark": "drowning", "cursed+water": "drowning", "rooted+dark": "blight", "cursed+grass": "blight", "shocked+dark": "eclipse", "cursed+volt": "eclipse",
	"wet+fire": "steam", "burning+water": "steam",
	"rooted+fire": "wildfire", "burning+grass": "wildfire",
	"wet+grass": "bloom", "rooted+water": "bloom",
	"burning+wind": "firestorm", "swept+fire": "flashover",
	"wet+wind": "squall", "swept+water": "squall",
	"rooted+wind": "seedstorm", "swept+grass": "seedstorm",
}
## name on screen, damage as a share of the blow that set it off, radius it reaches, what it does
const REACTION := {
	"electrocute": {"title": "ELECTROCUTE", "dmg": 1.2, "radius": 104.0, "stun": 1.2, "elem": "volt", "color": Color("fff07a")},
	"plasma": {"title": "PLASMA BURST", "dmg": 1.6, "radius": 78.0, "spread": "burning", "elem": "volt", "color": Color("ffc0e8")},
	"thunderhead": {"title": "THUNDERHEAD", "dmg": 1.1, "radius": 100.0, "lift": 240.0, "elem": "volt", "color": Color("f4ecb0")},
	"blackflame": {"title": "BLACK FLAME", "dmg": 1.4, "radius": 84.0, "spread": "burning", "elem": "dark", "color": Color("d08aff")},
	"drowning": {"title": "DROWNED LIGHT", "dmg": 1.0, "radius": 104.0, "hold": 1.4, "elem": "dark", "color": Color("8a9aff")},
	"blight": {"title": "BLIGHT", "dmg": 1.0, "radius": 90.0, "hold": 1.6, "heal": 6.0, "elem": "dark", "color": Color("c0b0d0")},
	"eclipse": {"title": "ECLIPSE", "dmg": 1.5, "radius": 100.0, "stun": 0.9, "elem": "dark", "color": Color("f0e0ff")},
	"steam": {"title": "STEAM BURST", "dmg": 1.4, "radius": 62.0, "stun": 1.1, "color": Color("e9f3f5")},
	"wildfire": {"title": "WILDFIRE", "dmg": 1.0, "radius": 88.0, "spread": "burning", "color": Color("ff9a2e")},
	"bloom": {"title": "OVERGROWTH", "dmg": 0.7, "radius": 70.0, "hold": 2.2, "heal": 6.0, "color": Color("b9c46a")},
	"firestorm": {"title": "FIRE TORNADO", "dmg": 1.0, "radius": 110.0, "spread": "burning", "color": Color("ffb45a")},
	"flashover": {"title": "FLASHOVER", "dmg": 1.3, "radius": 84.0, "spread": "burning", "color": Color("ffd27a")},
	"squall": {"title": "SQUALL", "dmg": 0.8, "radius": 132.0, "spread": "wet", "lift": 260.0, "color": Color("a8e4f0")},
	"seedstorm": {"title": "SEEDSTORM", "dmg": 0.7, "radius": 132.0, "spread": "rooted", "hold": 1.0, "heal": 4.0, "color": Color("d8d890")},
}
## dark, main, light, hot
const COLORS := {
	"fire": [Color("6e1f1c"), Color("d1481f"), Color("f59a36"), Color("ffe9a0")],
	"water": [Color("123478"), Color("2a7cd0"), Color("78d8f0"), Color("e6fdff")],
	"grass": [Color("2c3a20"), Color("66743a"), Color("a9ae5c"), Color("eef5b4")],
	"azure": [Color("2430a8"), Color("3f6cff"), Color("a4d0ff"), Color("ffffff")],
	"abyss": [Color("0c2444"), Color("1f7a98"), Color("54e0e4"), Color("e8ffff")],
	"elder": [Color("4a3a30"), Color("8c8246"), Color("f0b0bc"), Color("fff0ee")],
	"wind": [Color("2c5a60"), Color("6aa8a4"), Color("c4ece0"), Color("ffffff")],
	"gale": [Color("2c4a54"), Color("6a9ca2"), Color("bfe2dc"), Color("ffffff")],
	"volt": [Color("6a4208"), Color("e8a410"), Color("ffe254"), Color("fffce0")],
	"arc": [Color("34308c"), Color("f0b820"), Color("fff27a"), Color("ffffff")],
	"dark": [Color("1c0f34"), Color("5c2c9c"), Color("b47cf0"), Color("f2e2ff")],
	"void": [Color("14061e"), Color("a01c54"), Color("f0588c"), Color("ffe6ee")],
}
## Damage multiplier of `att` against a target of element `def` ("" = none).
static func matchup(att: String, def: String, great := false) -> float:
	var a: String = FAMILY.get(att, "")
	if a == "" or def == "": return 1.0
	if BEATS.get(a, "-") == def: return STRONG if not great else STRONG_GREAT
	if BEATS.get(def, "") == a: return WEAK
	return 1.0

## What `element` sets off on something carrying `mark`, or "".
static func reaction(mark: String, element: String) -> String:
	return REACTIONS.get(mark + "+" + FAMILY.get(element, element), "")

## Two elements that make something of each other. When a foe comes at you with one and you strike back with the other, it is theirs to regret.
static func answers(mine: String, theirs: String) -> String: return reaction(MARK.get(theirs, ""), mine) if theirs != "" else ""
const TURNED := 1.8     ## how hard an attack lands on whoever sent it

## What a waking shrine and your blow make of each other. "" when they are the same.
static func shrine(at: String, element: String) -> String:
	return reaction(MARK[at], element)

static func color(element: String, i := 1) -> Color: return COLORS[element][i]
