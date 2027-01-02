# Wielders

A 2D side-view pixel-art action game in **Godot 4.7.2** (GDScript, `gl_compatibility`, 640x360). Everything is built in code from `main.tscn`; there are no other scenes. Design and rules: `docs/design.md`. New here: read `HANDOFF.md`, then `NEXT.md`.

## Working on it
- Art, lettering, ground and sound are made by the Python tools in `tools/`, never edited by hand. If the shape of the land changes, run `tools/heights.gd` and then `tools/build_ground.py`.
- Numbers live in `scripts/kit.gd`, `scripts/trees.gd`, `scripts/gifts.gd` and `scripts/elements.gd`. Screens of the run: `scripts/screens.gd`.
- Rule tests: `godot --headless --path . -s tests/run.gd`. New rules get a test.
- Anything a player can see is run and looked at before it is called done. The bot plays a whole game: `godot --headless --path . --fixed-fps 60 -- hero=ashka bot seed=51`. A run: add `trip` (and `room=7 kind=shrine gifts=twice,heel rank=2 learned`).
- Characters have no eyes, and nothing is bright green. All art, names and story are original.

- What is said is AIR and EARTH; the ids are still `wind` and `grass`. Reading text goes through `Hud.text`; only the name of an element or a hero is written with `Hud.called`, in its own hand.
- Helpers for running, pictures, bots and the page are in `tools/dev/`.

## The test build
- `scripts/dev.gd` (the cheat panel) and `scripts/lumen.gd` (the light being tried out) exist only with the export feature `dev` (preset `Web Test`) or the option `dev`; `light` gives the light alone. The game itself must stay exactly as it is without them, and the two never share a page or a save.
- New things under trial go behind `Dev` or `Lumen` until the person says to put them in the game. The panel reads the game's own tables, so new gifts, moves, foes, heroes and weather appear in it by themselves.
- After touching either: `tools/dev/godot.sh h --fixed-fps 60 -s res://tools/dev/press.gd -- hero=juno trip room=6 seed=4 dev` presses every button.

## Skills
`.claude/skills/` holds 14 guides chosen from awesome-gamedev-agent-skills (Apache-2.0, see the LICENSE and NOTICE there). Read the one that fits before a change in its area: GDScript, tests, shaders, export, audio, game feel, saves, input, performance, menus, jumping and flight, levels and items, Steam.
- They describe Godot 4.8 and ordinary scene-based projects. This game is on 4.7.2 and draws and moves things itself, so take their advice and not their scene layouts.
- What the person asked for and how this game already works come first.

## Screens, signs and sky
- Signs (gifts, doors, moves, the paired emblems) are painted by `tools/build_icons.py`; doors and shrine gates by `tools/build_doors.py`; the cards, raindrops and leaves by `tools/build_cards.py`. Draw them with `Screens.tiny/token/huge/emblem`.
- `<hero>_big` sheets are the heroes for the screens: painted at 1.5, shown at 2, with broken shading (`rough`). They must look rough, never smooth.
- `Weather` (rules at the top of the file) replaces the waking shrines. `Drift` is the air behind the screens; it knows where the buttons are.
- `Zip` is what a hero becomes in a dash (untouchable). The air jump gives back skills and dash. In a run `Gifts.FORKS` closes one move when the other is taken.
- A loop after a one-line `if` is part of the `if`, and an `elif` or `else` after a one-line `if` that has another `if` in it belongs to the second one: put them on their own lines (`_hanging` in the tests looks for it).
- Web build: export `Web`, then `godot --headless --path . -s tools/pack.gd`, then `python tools/build_page.py` (in that order; the page wants both halves).
