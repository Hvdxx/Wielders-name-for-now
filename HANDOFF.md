# Handoff: Wielders

For a new Claude session with no memory of the old one. Read this, then `CLAUDE.md`, then the part of `docs/design.md` you need. Current to story **WIELDERS-47** (31 December 2026).

To begin a new chat, say something like: *"Read HANDOFF.md and NEXT.md in the wielders repo and carry on from there."*

## 1. What it is
A 2D side-view pixel-art action roguelite in **Godot 4.7.2** (GDScript, `gl_compatibility`, 640x360). You pick one element, go through 25 rooms in five lands with a great one (boss) at the end of each, take a gift after each room, and fall or win. There is also an older **open world** with levels, shrines, hordes, a map and a skill tree. Working title: *Wielders*.

| Element (what is said) | id in code | Who | Weapons (own, second, third) | Form |
|---|---|---|---|---|
| Fire | `fire` | Ashka (he) | Iron Fists, Twin Cinders, Phoenix Wings | Azure Flame (`azure`) |
| Water | `water` | Maren (she) | Tide Song, Tidebreaker, Twin Maelstroms | Abyss (`abyss`) |
| **Earth** | **`grass`** | Linden (he) | Rootstaff, The Stump, Rose Thorn | Full Bloom (`elder`) |
| **Air** | **`wind`** | Kestrel (he) | The Long Wind, War Fans, Needle of the Storm | Tempest (`gale`) |
| Electricity | `volt` | Juno (he) | Live Batons, Stormbow, Skyspear | Overload (`arc`) |
| Dark | `dark` | Morrow (he) | The Other Arm, Harvest Moon, The Cold Lantern | The Hollow (`void`) |

**The ids `grass` and `wind` stay as they are.** Saves, file names and code use them. Only the words on the screen say Earth and Air. Never write "grass" or "wind" as an element's name in anything a player reads.

Great ones: Old Antler, the Lure, the Kiln, the Roc, the Walking Shrine, and the Warden. Lands: Gloamwood, Drowned Hollow, Cinder Waste, High Aerie, Heartspire.

## 2. Where everything is
- **Repository**: https://github.com/Hvdxx/wielders-name-for-now, **public** (so nothing private goes in it). Finished work goes on `main`.
- **Playable page**: https://claude.ai/artifact/1QAjiwvLH6ULjSr3k9iwgo (artifact slug `033c1b6b-647c-44de-a7bb-5de2e02de964`). Always ask for its live version before updating it; it changes with every update.
- **Windows build**: a zip sent to the person in the chat each time. It is not kept anywhere else.
- Chronin is a different game in a different, private repository, with a handoff of its own. Do not mix them.

## 3. How the person wants to work
- **Push finished, tested work live without asking**, until told otherwise. No pull requests unless asked. No subagents unless asked.
- After a round: update the page, send a short clip and the Windows zip, and say briefly and plainly what changed. Say "updated the page", not "published".
- They often send more while you work: fold it into the same round. An interrupted command has always been an accident so far.
- Everything they list gets done, or you say plainly what was not.
- Never put their name, email or other personal details in code, commits or requests to outside services.
- Never file issues or pull requests at Godot's or anybody else's repository.

**Commits**: Conventional Commits (`feat:`, `fix:`, `docs:`), with a body line `Story: WIELDERS-NN`, then the attribution lines the session gives you. No model names anywhere in the repository.

## 4. Taste: what they have asked for, and what they have turned down
**Look**
- Pixelated, crisp and **rough**. Never smooth, never blurry, but always readable.
- **No eyes** on anybody. **No bright green.** No giant heroes: a form is the same size with more power.
- Everybody about as solid as Kestrel, not skinny. Ashka is the largest. Juno's batons are thin. Every outline is different.
- **Text never overlaps** anything. Descriptions are in the bold plain face; only element and hero names have fonts of their own.
- All art, names and story are original. Legends of Elementia, Elden Ring, Nightwing and the like are for mood only.

**Attacks**
- Nothing may look like **a round head with a tail** (thin streaks with a knob on the end). It has read as something rude more than once: Juno's cloth, the air background, projectiles. Check every new streak for it.
- No plain circles as attacks, and no spikes for everything.
- The four-layered stacked crescent uppercut is **water's alone**.
- Weapons are made of the element and held in the hands. **Every weapon has its own animations and its own mark.** A bow is drawn and shot, in the air as well, never swung.
- Effects are see-through, not too bright, and not in the way. **The impressive ones belong to skills, arts and forms**, not plain blows.
- Feet must look right: planted on the ground, pointed in the air.
- Water should look like natural water.

**Play**: easy to pick up and fun, not trivial. The best things are earned. Attack signals must be clear. Foes scale to their element and to the heroes.

## 5. Setting up a fresh machine
The old session's private folder is gone, so:
1. Godot 4.7.2 and its export templates, from https://github.com/godotengine/godot/releases (`Godot_v4.7.2-stable_linux.x86_64.zip`, `Godot_v4.7.2-stable_export_templates.tpz`; templates go in `~/.local/share/godot/export_templates/4.7.2.stable/`).
2. Python with `numpy`, `pillow`, `fonttools`. Also `xvfb` and `ffmpeg`, for pictures and clips.
3. `export GODOT=/path/to/godot PYTHON=/path/to/python`, then `tools/dev/godot.sh h --import` once.

### Helpers in `tools/dev/`
| Do this | For |
|---|---|
| `tools/dev/godot.sh h -s res://tests/run.gd` | all rule tests (about 3,600, under a minute) |
| `tools/dev/parse.sh` | script errors, by file |
| `tools/dev/shots.sh look "4 screen=title" "9 hero=maren trip room=8 kind=hard seed=9 bot god"` | pictures at a second, in `shots/look.png`: **look at them** |
| `LIM=75 tools/dev/bots.sh "juno 621" "maren 622"` | bots play runs: rooms, health, overlapping text, errors |
| `node tools/dev/page.cjs` and `PHONE=1 node tools/dev/page.cjs` | the browser page (serve `build/page` on port 4180 first) |

**Options after `--`**: `hero=`, `trip` (a run), `room=N`, `kind=hard|gift|art|shrine|proving|duel|fire|boss`, `gifts=a,b` (keys from `Gifts.ALL`, right for that hero, or it fails), `rank=`, `learned`, `arm=N`, `god`, `calm`, `bot`, `seed=`, `level=`, `at=X`, `screen=title|choose|paused|help|options|draft|dead`, `pickhero=N`, `weather=rain|cinders|bloom|gale|storm|eclipse`, `overlap`, `log`, `perf`, `shots=DIR from= every= max=`.

## 6. Where things are in the code
Everything is built in code from `main.tscn`.

| Files in `scripts/` | What |
|---|---|
| `kit.gd`, `arms.gd`, `trees.gd`, `gifts.gd`, `elements.gd` | **the numbers**: heroes, foes, weapons, skill tree, gifts, reactions |
| `game.gd`, `trip.gd`, `world.gd`, `save.gd` | the whole game, a run and its rooms, the open world, saves (`Save.run`, `Save.meta`, two slots) |
| `hero.gd`, `ride.gd`, `zip.gd` | blows, skills, blocking, throwing (`_hurl`), charging; flight; the dash |
| `foe.gd`, `beast.gd`, `rival.gd`, `horde.gd`, `tells.gd` | foes, great ones, rivals, crowds, warnings before an attack |
| `fx.gd`, `arc.gd`, `stream.gd`, `aura.gd`, `halo.gd`, `lens.gd`, `soil.gd`, `strip.gd`, `meadow.gd` | effects. `Fx.loud` and `Hero.volume()` decide how strong they are; `Fx.MARKS` is each weapon's mark |
| `hud.gd`, `screens.gd`, `drift.gd`, `touch.gd` | in play; title, choose, pause, end; the air behind the screens; touch buttons |
| `hall.gd`, `puzzle.gd`, `spoils.gd`, `weather.gd`, `calls.gd` | shrines, riddles, treasure, weather, companions |
| `sprite.gd`, `rest.gd` | sheets, and the half of the web build that arrives later |

**Text**: `Hud.text` for anything to read, `Hud.called(p, name, element, size)` for the name of an element or hero, `Hud.runes` for the big element lettering.

### Art is made by tools, never by hand
`build_sprites.py` with `clips.py` (heroes and foes, from posed skeletons), `build_bosses.py`, `build_strokes.py` (attack marks), `build_props.py`, `crests.py`, `build_icons.py`, `build_ground.py`, `build_vistas.py`, `build_type.py` (big element lettering), `build_font.py`, `build_digits.py`, `build_loading.py` (after the sprites), `build_audio.py`. Set `OMP_NUM_THREADS=1`. In `build_sprites.py` look for `blow` and `stand` (how a blow moves), `STATURE` (foe sizes), `fat` (thickness), `OWNED` and `MORE` (a weapon's own pictures; add to them **before** the line `for h_ in MORE:`).

After repainting a picture run `--import`. If the old one still shows, delete that file's entry in `.godot/imported/` and import again.

## 7. Letting it out
1. Tests, then look at pictures of whatever changed.
2. Web, **in this order**: `tools/dev/godot.sh h --export-release Web build/web/index.html`, then `tools/dev/godot.sh h -s res://tools/pack.gd`, then `$PYTHON tools/build_page.py`.
3. Windows: `tools/dev/godot.sh h --export-release Windows build/windows/Wielders.exe`, and zip it.
4. Page check, desktop and phone. Good is `second half in: true` and `no errors`.
5. Commit, push `main`.
6. Update the page with `publish_files`: `index.html`, `index.pck`, `rest.pck`, `rest2.pck` (and `load.png` if the loading picture changed), with the slug above and the live version as `base_version`.
7. Clip: run with `shots=DIR from=1 every=0.0333 max=N` at `--fixed-fps 30`, and join with ffmpeg.

`build/` and `shots/` are not in the repository.

### The test build, which is another page
The person asked for it apart from the game, for trying things out. **Never publish it to the game's page, or the game to its.**
1. `mkdir -p build/web-test`, then `tools/dev/godot.sh h --export-release "Web Test" build/web-test/index.html`, `tools/dev/godot.sh h -s res://tools/pack.gd -- test`, `$PYTHON tools/build_page.py test`.
2. The page is in `build/page-test`. It is called "Wielders Test Build": https://claude.ai/artifact/DqV6Y5cGon37fZGdS8P6XY (slug `67f2ade7-7d22-4f84-9810-ff6ff5b0529f`). Ask for its live version before updating it. All the files together pass the limit for one call, so send `rest.pck` and `rest2.pck` in a second one.
3. Its own save: `user://wielders_test.json`.

`Lumen` is the new light, in that build only, until the person says it goes in. To put it in the game: set `Lumen.on` in `game.gd` for everybody, and check the speed on a phone first.

## 8. Traps
- A `DirectionalLight2D` falls on everything in this renderer, whatever its cull mask says: `Lumen` uses a far off `PointLight2D` instead. A shader cannot hand `TEXTURE` to a function of its own; use a `#define`.
- `:=` cannot work out a type from a Dictionary value. Write the type.
- After a one-line `if`, a loop on the same line belongs to the `if`; and `elif`/`else` after a one-line `if` containing another `if` belongs to the inner one. The tests look for this (`_hanging`).
- New classes and assets need `--import` before anything finds them.
- A picture from an old run looks like a result: check that the file is new.
- A new weapon, form or element needs its sheets, its mark, its air blows, a sound and a place in the tests. `PixelSprite.have()` hides a missing sheet by showing the hero's own, so check that the right one is shown.
- A new element needs: `elements.gd` (ids, family, mark, colours, reactions, `EVOLVED`), `kit.gd`, `trees.gd`, `gifts.gd`, `arms.gd`, a face in `build_font.py`, a sign, lettering, `drift.gd`, `aura.gd`, weather, a loading picture, a door on the title (it is laid out for six) and on the choose screen.
- `ERROR: ... leaked at exit` after the tests or an export without a window means nothing.

## 9. How things stand
Everything asked for up to WIELDERS-47 is in. Last round: new fonts; clouds and feathers behind air; Air and Earth named; the title as six doors; the pause ring; earth given stones.

**Not checked, or known**
- Never tried on a real phone, and nobody has judged the sound by ear.
- The Skyspear's fully charged throw has not been balanced.
- The open world's pause screen still has the old layout.
- Some lore and one weapon name (The Long Wind) still say "wind" as a word, on purpose. Change them if the person minds.

**What next**: `NEXT.md`.
