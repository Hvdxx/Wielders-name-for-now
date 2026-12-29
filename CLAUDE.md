# Wielders

A 2D side-view pixel-art action game in **Godot 4.7.2** (GDScript, `gl_compatibility`, 640x360). Everything is built in code from `main.tscn`; there are no other scenes. Design and rules: `docs/design.md`.

## Working on it
- Art, lettering, ground and sound are made by the Python tools in `tools/`, never edited by hand. If the shape of the land changes, run `tools/heights.gd` and then `tools/build_ground.py`.
- Numbers live in `scripts/kit.gd`, `scripts/trees.gd`, `scripts/gifts.gd` and `scripts/elements.gd`. Screens of the run: `scripts/screens.gd`.
- Rule tests: `godot --headless --path . -s tests/run.gd`. New rules get a test.
- Anything a player can see is run and looked at before it is called done. The bot plays a whole game: `godot --headless --path . --fixed-fps 60 -- hero=ashka bot seed=51`. A run: add `trip` (and `room=7 kind=shrine gifts=twice,heel rank=2 learned`).
- Characters have no eyes, and nothing is bright green. All art, names and story are original.

## Skills
`.claude/skills/` holds 14 guides chosen from awesome-gamedev-agent-skills (Apache-2.0, see the LICENSE and NOTICE there). Read the one that fits before a change in its area: GDScript, tests, shaders, export, audio, game feel, saves, input, performance, menus, jumping and flight, levels and items, Steam.
- They describe Godot 4.8 and ordinary scene-based projects. This game is on 4.7.2 and draws and moves things itself, so take their advice and not their scene layouts.
- What the person asked for and how this game already works come first.
