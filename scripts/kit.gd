class_name Kit
## What each hero can do, as numbers. Distances in pixels, times in seconds.
## combo: move, time it takes, when it lands (0..1), reach, damage, push, and lift (a height above
## and below him it covers). `both` hits behind him too.
const ORDER := ["ashka", "maren", "linden"]
const HEROES := {
	"ashka": {"name": "ASHKA", "elem": "fire", "hp": 110.0, "speed": 142.0, "titan": "titan_cold",
		"combo": [{"move": "punch1", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "punch2", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "kick", "len": 0.44, "at": 0.34, "reach": 58, "dmg": 18.0, "push": 240, "step": 130, "heavy": true}],
		"skill": {"move": "blast", "len": 0.55, "at": 0.38, "cd": 5.0, "name": "Flame Road", "dmg": 14.0},
		"form": "COLDFIRE", "lore": ["Everything warm holds a little fire.", "She learned to call it home."], "power": "HEAT THEFT"},
	"maren": {"name": "MAREN", "elem": "water", "hp": 95.0, "speed": 136.0, "titan": "titan_storm",
		"combo": [{"move": "whip1", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "whip2", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "spin", "len": 0.5, "at": 0.42, "reach": 76, "dmg": 14.0, "push": 180, "step": 30, "both": true, "heavy": true}],
		"skill": {"move": "raise", "len": 0.6, "at": 0.42, "cd": 6.0, "name": "Tidewall", "dmg": 12.0},
		"form": "STORM", "lore": ["A cloud is water that learned to fly.", "She remembered how."], "power": "SKYFALL"},
	"linden": {"name": "LINDEN", "elem": "grass", "hp": 100.0, "speed": 128.0, "titan": "titan_diamond",
		"combo": [{"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 40, "step": 0}, {"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 40, "step": 0}, {"move": "cast1", "len": 0.42, "at": 0.42, "seeds": 3, "dmg": 8.0, "push": 90, "step": -40, "heavy": true}],
		"skill": {"move": "plant", "len": 0.62, "at": 0.44, "cd": 6.0, "name": "Old Roots", "dmg": 14.0},
		"form": "DIAMOND", "lore": ["Coal is a forest that waited.", "Pressed long enough, it still answers him."], "power": "BURIED FOREST"},
}
const TITAN := {"time": 12.0, "speed": 104.0, "combo": [{"move": "swipeR", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "swipeL", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "smash", "len": 0.62, "at": 0.58, "reach": 128, "dmg": 44.0, "push": 320, "step": 40, "both": true, "heavy": true}],
	"skill": {"move": "roar", "len": 0.9, "at": 0.42, "cd": 4.0, "dmg": 40.0}}
const FOES := {
	"imp": {"hp": 40.0, "speed": 82.0, "dmg": 12.0, "reach": 34, "wind": 0.5, "rest": [0.7, 1.4], "h": 34, "worth": 1},
	"spitter": {"hp": 32.0, "speed": 52.0, "dmg": 12.0, "reach": 210, "wind": 0.0, "rest": [1.6, 2.6], "h": 34, "worth": 1},
	"brute": {"hp": 160.0, "speed": 40.0, "dmg": 22.0, "reach": 58, "wind": 0.0, "rest": [1.2, 2.0], "h": 62, "worth": 3, "heavy": true},
	"warden": {"hp": 2100.0, "speed": 60.0, "dmg": 21.0, "reach": 96, "wind": 0.0, "rest": [0.7, 1.2], "h": 110, "worth": 9, "heavy": true, "boss": true},
}
## Each land: its light, and two fights of waves. "e" is the land's own element, "o" any other.
const LANDS := [
	{"id": "gloam", "name": "THE GLOAMWOOD", "elem": "grass", "light": Color(0.7, 0.75, 0.78), "fights": [
		[["imp:e", "imp:e"], ["imp:e", "spitter:e", "imp:o"]], [["imp:o", "imp:o", "spitter:e"], ["imp:e", "imp:e", "spitter:o"]], [["imp:e", "spitter:o", "imp:o"], ["brute:e", "imp:e", "spitter:e"]]]},
	{"id": "hollow", "name": "THE DROWNED HOLLOW", "elem": "water", "light": Color(0.62, 0.72, 0.9), "fights": [
		[["imp:e", "imp:e", "spitter:e"], ["brute:e", "spitter:o"]], [["spitter:e", "spitter:e", "imp:o"], ["imp:e", "imp:o", "imp:e", "spitter:o"]], [["imp:o", "imp:e", "imp:e"], ["brute:e", "imp:o", "spitter:e"], ["brute:o", "imp:e"]]]},
	{"id": "cinder", "name": "THE CINDER WASTE", "elem": "fire", "light": Color(0.82, 0.72, 0.7), "fights": [
		[["imp:e", "imp:e", "imp:o", "imp:e"], ["brute:e", "spitter:e", "imp:e"]], [["spitter:e", "spitter:o", "spitter:e"], ["brute:o", "imp:e", "imp:e", "spitter:e"]], [["imp:o", "imp:e", "spitter:e", "imp:e"], ["brute:e", "brute:o"], ["brute:e", "imp:o", "spitter:o", "imp:e"]]]},
	{"id": "spire", "name": "THE HEARTSPIRE", "elem": "", "light": Color(0.7, 0.64, 0.84), "fights": [[["warden:e"]]]},
]
const UPGRADES := [
	{"id": "might", "name": "Steady Hands", "text": "Every blow deals 15% more damage", "k": "dmg", "v": 0.15}, {"id": "react", "name": "Quick to Mix", "text": "Reactions deal 40% more damage", "k": "react", "v": 0.4},
	{"id": "wide", "name": "Open Ground", "text": "Reactions reach 25% further", "k": "wide", "v": 0.25}, {"id": "heart", "name": "Deep Breath", "text": "Everyone gains 25 health", "k": "hp", "v": 25.0},
	{"id": "surge", "name": "Calling", "text": "Your giant form fills 35% faster", "k": "surge", "v": 0.35}, {"id": "long", "name": "Second Nature", "text": "Giant forms last 4 seconds longer", "k": "form", "v": 4.0},
	{"id": "swift", "name": "Light Feet", "text": "Dash recovers 35% faster", "k": "dash", "v": 0.35}, {"id": "craft", "name": "Practice", "text": "Skills recover 20% faster", "k": "skill", "v": 0.2},
	{"id": "enter", "name": "Bold Entrance", "text": "Swapping heroes strikes 100% harder", "k": "swap", "v": 1.0}, {"id": "drink", "name": "Shared Root", "text": "Every reaction heals 3 health", "k": "leech", "v": 3.0},
	{"id": "ember", "name": "Long Embers", "text": "Burning hurts twice as much", "k": "burn", "v": 1.0}, {"id": "tangle", "name": "Tangleheart", "text": "Rooted and frozen foes stay held 40% longer", "k": "hold", "v": 0.4},
]
