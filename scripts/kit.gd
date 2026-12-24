class_name Kit
## What each hero can do, as numbers. Distances in pixels, times in seconds.
## combo: move, time it takes, when it lands (0..1), reach, damage, push, and lift (a height above
## and below him it covers). `both` hits behind him too.
const ORDER := ["ashka", "maren", "linden"]
const HEROES := {
	"ashka": {"name": "ASHKA", "elem": "fire", "hp": 110.0, "tall": 52.0, "speed": 164.0, "rush": 318.0, "rush_hit": {"move": "comet", "len": 0.42, "at": 0.24, "reach": 70, "dmg": 20.0, "push": 280, "step": 170, "heavy": true, "rush": true}, "titan": "titan_cold",
		"combo": [{"move": "punch1", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "punch2", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "kick", "len": 0.44, "at": 0.34, "reach": 58, "dmg": 18.0, "push": 240, "step": 130, "heavy": true}],
		"skill": {"move": "blast", "len": 0.55, "at": 0.38, "cd": 5.0, "name": "Flame Road", "dmg": 14.0},
		"line": "Hits hard, hits close, never backs up.", "say": "FIRE", "form": "COLDFIRE", "lore": ["Everything warm holds a little fire.", "She learned to call it home."], "power": "HEAT THEFT"},
	"maren": {"name": "MAREN", "elem": "water", "hp": 95.0, "tall": 62.0, "speed": 158.0, "rush": 304.0, "rush_hit": {"move": "whip2", "len": 0.42, "at": 0.34, "reach": 112, "dmg": 17.0, "push": 300, "step": 110, "heavy": true, "rush": true}, "titan": "titan_storm",
		"combo": [{"move": "whip1", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "whip2", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "spin", "len": 0.5, "at": 0.42, "reach": 76, "dmg": 14.0, "push": 180, "step": 30, "both": true, "heavy": true}],
		"skill": {"move": "raise", "len": 0.6, "at": 0.42, "cd": 6.0, "name": "Tidewall", "dmg": 12.0},
		"line": "Keeps her distance and strikes in sweeps.", "say": "WATER", "form": "STORM", "lore": ["A cloud is water that learned to fly.", "She remembered how."], "power": "SKYFALL"},
	"linden": {"name": "LINDEN", "elem": "grass", "hp": 100.0, "tall": 46.0, "speed": 152.0, "rush": 296.0, "rush_hit": {"move": "cast1", "len": 0.42, "at": 0.34, "reach": 126, "dmg": 17.0, "push": 160, "step": 60, "heavy": true, "rush": true}, "titan": "titan_diamond",
		"combo": [{"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 40, "step": 0}, {"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 40, "step": 0}, {"move": "cast1", "len": 0.42, "at": 0.42, "seeds": 3, "dmg": 8.0, "push": 90, "step": -40, "heavy": true}],
		"skill": {"move": "plant", "len": 0.62, "at": 0.44, "cd": 6.0, "name": "Old Roots", "dmg": 14.0},
		"line": "Fights from afar and holds the ground.", "say": "GRASS", "form": "DIAMOND", "lore": ["Coal is a forest that waited.", "Pressed long enough, it still answers him."], "power": "BURIED FOREST"},
}
const TITAN := {"time": 12.0, "speed": 124.0, "rush": 236.0, "combo": [{"move": "swipeR", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "swipeL", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "smash", "len": 0.62, "at": 0.58, "reach": 128, "dmg": 44.0, "push": 320, "step": 40, "both": true, "heavy": true}],
	"skill": {"move": "roar", "len": 0.9, "at": 0.42, "cd": 4.0, "dmg": 40.0}}
const FOES := {
	"imp": {"hp": 40.0, "speed": 82.0, "dmg": 12.0, "reach": 34, "wind": 0.5, "rest": [0.7, 1.4], "h": 34, "xp": 11},
	"spitter": {"hp": 32.0, "speed": 52.0, "dmg": 12.0, "reach": 210, "wind": 0.0, "rest": [1.6, 2.6], "h": 34, "xp": 12},
	"brute": {"hp": 160.0, "speed": 40.0, "dmg": 22.0, "reach": 58, "wind": 0.0, "rest": [1.2, 2.0], "h": 62, "xp": 36, "heavy": true},
	"warden": {"hp": 2100.0, "speed": 60.0, "dmg": 21.0, "reach": 96, "wind": 0.0, "rest": [0.7, 1.2], "h": 110, "xp": 600, "heavy": true, "boss": true},
}
