class_name Tells
## What a great one is about to do, in words and in red. say: how to live through it. at: how far through the move it lands.
## box: where, as [from, to, low, high] measured from its feet the way it is facing; both: on both sides of it.
##   Tells.of("antler_a") -> {"say": "CHARGE", "do": "jump over it", ...}
const RED := Color("ff3b30")
const ALL := {
	"antler_a": {"say": "CHARGE", "do": "jump over it, or dash through", "at": 0.33, "box": [30, 420, 0, 96]},
	"antler_b": {"say": "STOMP", "do": "stay off the red marks", "at": 0.545, "box": [10, 110, 0, 80]},
	"antler_c": {"say": "ANTLERS", "do": "back away, watch the leaves", "at": 0.45, "box": [20, 180, 0, 170]},
	"lure_a": {"say": "BITE", "do": "dash aside", "at": 0.36, "box": [0, 170, 0, 120]},
	"lure_b": {"say": "LIGHTS", "do": "keep moving", "at": 0.34},
	"lure_c": {"say": "FROM BELOW", "do": "watch the wake, get off the mark", "at": 0.55},
	"kiln_a": {"say": "BOTH FISTS", "do": "back away, then jump the wave", "at": 0.555, "box": [-40, 140, 0, 90]},
	"kiln_b": {"say": "FALLING COALS", "do": "keep walking", "at": 0.42},
	"kiln_c": {"say": "THE DOOR IS OPEN", "do": "get behind it and hit it now", "at": 0.4, "till": 0.88, "box": [20, 200, 24, 118]},
	"roc_a": {"say": "DIVE", "do": "dash under it", "at": 0.32, "box": [0, 240, -60, 60]},
	"roc_b": {"say": "GALE", "do": "get behind it", "at": 0.2},
	"roc_c": {"say": "FEATHERS", "do": "stand in a gap", "at": 0.5},
	"swipeR": {"say": "SWEEP", "do": "back away", "at": 0.42, "box": [0, 112, 0, 112]}, "smash": {"say": "SMASH", "do": "back away", "at": 0.6, "box": [-14, 108, 0, 60]},
	"sky": {"say": "FROM THE SKY", "do": "keep moving, between the marks", "at": 0.4}, "graves": {"say": "HANDS", "do": "do not stand still", "at": 0.4},
	"orbs": {"say": "ORBS", "do": "find a gap", "at": 0.42}, "rain": {"say": "RAIN", "do": "stay off the red marks", "at": 0.42}, "leap": {"say": "LEAP", "do": "move, then jump the wave", "at": 0.6},
	"vents": {"say": "THE GROUND OPENS", "do": "stand between the red marks", "at": 0.12}, "closing": {"say": "IT CLOSES IN", "do": "get out before it meets", "at": 0.2}, "cage": {"say": "IT CLOSES IN", "do": "get out before it meets", "at": 0.2}, "gap": {"say": "EVERYWHERE", "do": "stand in the gold light", "at": 0.12},
	"feed": {"say": "IT CALLS ITS YOUNG", "do": "kill them, they heal it", "at": 0.56}, "dark": {"say": "LIGHTS OUT", "do": "watch for its lantern", "at": 0.3}, "pull": {"say": "UNDERTOW", "do": "run the other way", "at": 0.1}, "coals": {"say": "THREE BLOWS", "do": "jump each wave", "at": 0.4, "box": [-40, 130, 0, 90]}, "storm": {"say": "WHIRLWINDS", "do": "jump them", "at": 0.15},
	"string": {"say": "FISTS", "do": "back away", "at": 0.18, "box": [0, 80, 0, 60]}, "comet": {"say": "COMET", "do": "jump over", "at": 0.3, "box": [0, 230, 0, 60]}, "road": {"say": "FLAME ROAD", "do": "jump, or get behind", "at": 0.35}, "star": {"say": "FALLING STAR", "do": "get off the red mark", "at": 0.55}, "meteor": {"say": "METEOR", "do": "back away, jump the wave", "at": 0.52, "box": [-20, 120, 0, 90]}, "hail": {"say": "HAIL", "do": "keep walking", "at": 0.35},
	"whips": {"say": "WHIPS", "do": "get in close, or far", "at": 0.24, "box": [0, 150, 0, 60]}, "spears": {"say": "SPEARS", "do": "jump between them", "at": 0.3}, "wall": {"say": "TIDEWALL", "do": "back away", "at": 0.4, "both": true, "box": [0, 104, 0, 80]}, "tide": {"say": "TWO WAVES", "do": "jump each", "at": 0.35}, "thrust": {"say": "TRIDENT", "do": "jump", "at": 0.42, "box": [0, 178, 10, 80]}, "arms": {"say": "ARMS", "do": "stand between the red marks", "at": 0.2}, "drag": {"say": "UNDERTOW", "do": "run, then jump", "at": 0.52, "both": true, "box": [0, 120, 0, 120]},
	"vines": {"say": "VINES", "do": "jump, then back away", "at": 0.4, "box": [0, 160, 0, 50]}, "leaves": {"say": "LEAVES", "do": "find a gap", "at": 0.3}, "roots": {"say": "ROOTS", "do": "jump, or get behind", "at": 0.4}, "seeds": {"say": "SEEDS", "do": "keep walking", "at": 0.4}, "fists": {"say": "FISTS", "do": "back away", "at": 0.4, "box": [0, 130, 0, 120]}, "briar": {"say": "BRIARS", "do": "back away", "at": 0.45, "both": true, "box": [0, 136, 0, 90]}, "grove": {"say": "GROVE", "do": "stay off the red marks", "at": 0.4},
	"fans": {"say": "LONG CUTS", "do": "back away", "at": 0.22, "box": [0, 96, 0, 70]}, "gust": {"say": "GUST", "do": "jump", "at": 0.36, "box": [0, 190, 0, 60]}, "blades": {"say": "WIND BLADES", "do": "find a gap", "at": 0.3}, "stoop": {"say": "STOOP", "do": "get off the red mark", "at": 0.5}, "twister": {"say": "WHIRLWINDS", "do": "jump them", "at": 0.3},
}
static func of(key: String) -> Dictionary: return ALL.get(key, {})
## The part of the world it covers, or an empty box when it is only words.
static func area(tell: Dictionary, at: Vector2, face: int) -> Rect2:
	if not tell.has("box"): return Rect2()
	var b: Array = tell.box; var x0: float = -b[1] if tell.has("both") else b[0] if face > 0 else -b[1]; var x1: float = b[1] if tell.has("both") or face > 0 else -b[0]
	return Rect2(at.x + x0, at.y - b[3], x1 - x0, b[3] - b[2])
