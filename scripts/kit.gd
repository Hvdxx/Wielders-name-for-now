class_name Kit
## What each hero can do, as numbers. Distances in pixels, times in seconds.
## combo: move, time it takes, when it lands (0..1), reach, damage, push, and lift (a height above
## and below him it covers). `both` hits behind him too.
const ORDER := ["ashka", "maren", "linden"]
const HEROES := {
	"ashka": {"name": "ASHKA", "elem": "fire", "hp": 110.0, "tall": 52.0, "speed": 164.0, "rush": 318.0, "rush_hit": {"move": "comet", "len": 0.42, "at": 0.24, "reach": 70, "dmg": 20.0, "push": 280, "step": 170, "heavy": true, "rush": true}, "titan": "titan_sun",
		"air": [{"move": "air1", "like": "punch1", "len": 0.25, "at": 0.34, "reach": 50, "dmg": 9.0, "push": 30, "step": 60}, {"move": "air2", "like": "knee", "len": 0.27, "at": 0.36, "reach": 48, "dmg": 10.0, "push": 30, "step": 80}, {"move": "air3", "like": "backfist", "len": 0.32, "at": 0.4, "reach": 56, "dmg": 11.0, "push": 40, "step": 50, "both": true}, {"move": "air4", "like": "axe", "len": 0.44, "at": 0.48, "reach": 62, "dmg": 20.0, "push": 220, "step": 70, "heavy": true}],
		"combo": [{"move": "punch1", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "punch2", "len": 0.27, "at": 0.34, "reach": 46, "dmg": 9.0, "push": 60, "step": 70}, {"move": "knee", "len": 0.28, "at": 0.36, "reach": 46, "dmg": 10.0, "push": 50, "step": 80}, {"move": "backfist", "len": 0.34, "at": 0.42, "reach": 54, "dmg": 12.0, "push": 80, "step": 50, "both": true}, {"move": "upper", "len": 0.32, "at": 0.36, "reach": 48, "dmg": 14.0, "push": 40, "step": 60, "heavy": true, "lift": 300}, {"move": "kick", "len": 0.44, "at": 0.34, "reach": 58, "dmg": 18.0, "push": 240, "step": 130, "heavy": true}],
		"skill": {"move": "blast", "len": 0.55, "at": 0.38, "cd": 5.0, "name": "Flame Road", "dmg": 14.0},
		"line": "Hits hard, hits close, never backs up.", "say": "FIRE", "form": "SUNFIRE", "lore": ["Every flame is a small piece of the sun.", "She remembered which way was home."], "power": "DAYBREAK"},
	"maren": {"name": "MAREN", "elem": "water", "hp": 95.0, "tall": 62.0, "speed": 158.0, "rush": 304.0, "rush_hit": {"move": "whip2", "len": 0.42, "at": 0.34, "reach": 112, "dmg": 17.0, "push": 300, "step": 110, "heavy": true, "rush": true}, "titan": "titan_abyss",
		"air": [{"move": "air1", "like": "whip1", "len": 0.32, "at": 0.4, "reach": 84, "dmg": 8.0, "push": 30, "step": 30}, {"move": "air2", "like": "whip2", "len": 0.32, "at": 0.4, "reach": 84, "dmg": 8.0, "push": 30, "step": 30}, {"move": "air3", "like": "twirl", "len": 0.42, "at": 0.4, "reach": 74, "dmg": 11.0, "push": 50, "step": 20, "both": true}, {"move": "air4", "like": "crash", "len": 0.46, "at": 0.42, "reach": 90, "dmg": 18.0, "push": 200, "step": 40, "heavy": true}],
		"combo": [{"move": "whip1", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "whip2", "len": 0.34, "at": 0.4, "reach": 82, "dmg": 8.0, "push": 50, "step": 40}, {"move": "lance", "len": 0.34, "at": 0.38, "reach": 118, "dmg": 10.0, "push": 90, "step": 50}, {"move": "twirl", "len": 0.44, "at": 0.4, "reach": 74, "dmg": 11.0, "push": 70, "step": 20, "both": true}, {"move": "crash", "len": 0.48, "at": 0.42, "reach": 98, "dmg": 16.0, "push": 90, "step": 60, "heavy": true, "lift": 250}, {"move": "spin", "len": 0.5, "at": 0.42, "reach": 76, "dmg": 14.0, "push": 180, "step": 30, "both": true, "heavy": true}],
		"skill": {"move": "raise", "len": 0.6, "at": 0.42, "cd": 6.0, "name": "Tidewall", "dmg": 12.0},
		"line": "Keeps her distance and strikes in sweeps.", "say": "WATER", "form": "ABYSS", "lore": ["The sea keeps its oldest strength at the bottom.", "She went down for it, and it came back up with her."], "power": "MAELSTROM"},
	"linden": {"name": "LINDEN", "elem": "grass", "hp": 100.0, "tall": 46.0, "speed": 152.0, "rush": 296.0, "rush_hit": {"move": "cast1", "len": 0.42, "at": 0.34, "reach": 126, "dmg": 17.0, "push": 160, "step": 60, "heavy": true, "rush": true}, "titan": "titan_elder",
		"air": [{"move": "air1", "like": "cast1", "len": 0.3, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 30, "step": 0}, {"move": "air2", "like": "sweep", "len": 0.32, "at": 0.42, "seeds": 1, "reach": 66, "dmg": 8.0, "push": 30, "step": 0}, {"move": "air3", "like": "whirl", "len": 0.42, "at": 0.4, "reach": 70, "dmg": 11.0, "push": 60, "step": 0, "both": true}, {"move": "air4", "like": "slam", "len": 0.46, "at": 0.42, "seeds": 3, "reach": 60, "dmg": 9.0, "push": 90, "step": 0, "heavy": true}],
		"combo": [{"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 1, "dmg": 8.0, "push": 40, "step": 0}, {"move": "sweep", "len": 0.33, "at": 0.42, "seeds": 1, "reach": 66, "dmg": 7.0, "push": 40, "step": 0}, {"move": "cast1", "len": 0.32, "at": 0.42, "seeds": 2, "dmg": 7.0, "push": 40, "step": 0}, {"move": "whirl", "len": 0.42, "at": 0.4, "reach": 70, "dmg": 11.0, "push": 70, "step": 20, "both": true}, {"move": "slam", "len": 0.48, "at": 0.44, "reach": 104, "dmg": 16.0, "push": 60, "step": 20, "heavy": true, "lift": 250}, {"move": "cast1", "len": 0.42, "at": 0.42, "seeds": 3, "dmg": 8.0, "push": 90, "step": -40, "heavy": true}],
		"skill": {"move": "plant", "len": 0.62, "at": 0.44, "cd": 6.0, "name": "Old Roots", "dmg": 14.0},
		"line": "Fights from afar and holds the ground.", "say": "GRASS", "form": "ELDERWOOD", "lore": ["A forest is one seed that never stopped.", "He has been patient long enough."], "power": "OLD GROWTH"},
}
## Down and attack in the air, for everyone.
const DIVE := {"move": "dive", "len": 0.5, "at": 0.9, "reach": 66, "dmg": 22.0, "push": 170, "dive": true, "heavy": true}
const TITAN := {"time": 12.0, "speed": 124.0, "rush": 236.0, "combo": [{"move": "swipeR", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "swipeL", "len": 0.42, "at": 0.42, "reach": 104, "dmg": 24.0, "push": 200, "step": 90}, {"move": "smash", "len": 0.62, "at": 0.58, "reach": 128, "dmg": 44.0, "push": 320, "step": 40, "both": true, "heavy": true}],
	"skill": {"move": "roar", "len": 0.9, "at": 0.42, "cd": 4.0, "dmg": 40.0}}
const FOES := {
	"imp": {"hp": 40.0, "speed": 82.0, "dmg": 12.0, "reach": 34, "wind": 0.5, "rest": [0.7, 1.4], "h": 34, "xp": 11},
	"spitter": {"hp": 32.0, "speed": 52.0, "dmg": 12.0, "reach": 210, "wind": 0.0, "rest": [1.6, 2.6], "h": 34, "xp": 12},
	"brute": {"hp": 160.0, "speed": 40.0, "dmg": 22.0, "reach": 58, "wind": 0.0, "rest": [1.2, 2.0], "h": 62, "xp": 36, "heavy": true},
	"moth": {"hp": 30.0, "speed": 118.0, "dmg": 11.0, "reach": 165, "wind": 0.0, "rest": [1.2, 2.2], "h": 26, "xp": 14, "fly": 80.0},
	"drifter": {"hp": 46.0, "speed": 54.0, "dmg": 12.0, "reach": 58, "wind": 0.0, "rest": [1.6, 2.6], "h": 40, "xp": 17, "fly": 122.0},
	"toad": {"hp": 72.0, "speed": 70.0, "dmg": 16.0, "reach": 180, "wind": 0.0, "rest": [1.3, 2.2], "h": 26, "xp": 20},
	"shell": {"hp": 100.0, "speed": 42.0, "dmg": 16.0, "reach": 96, "wind": 0.0, "rest": [1.2, 2.0], "h": 32, "xp": 27, "guard": true},
	"warden": {"hp": 2100.0, "speed": 60.0, "dmg": 21.0, "reach": 96, "wind": 0.0, "rest": [0.7, 1.2], "h": 110, "xp": 600, "heavy": true, "boss": true},
}
