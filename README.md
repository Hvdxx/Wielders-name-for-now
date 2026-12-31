# Wielders (working title)

A 2D side-view pixel-art action roguelite in Godot 4.7: swap between heroes who each wield one
element, make the elements react, and let your element all the way out.
Everything in it (art, sound, music, code) is original and built by the scripts in `tools/`,
except the shapes of the letters and figures, which are cut into pixels from seven open typefaces (SIL Open Font License: `tools/faces/`).

| To do this | Run |
|---|---|
| Open or play it | Godot 4.7.2, open `project.godot` |
| Rule tests | `godot --headless --path . -s tests/run.gd` |
| Let it play itself, start to end | `godot --headless --fixed-fps 60 --path . -- bot log hero=ashka seed=1` |
| Repaint characters / scenery, remake sounds | `python tools/build_sprites.py`, `build_scenery.py`, `build_audio.py` (numpy, pillow) |
| Browser page | export "Web", then `python tools/build_page.py` |

Launch options after `--`: `bot`, `god`, `hero=maren`, `level=8`, `at=2300`, `stone`, `seed=N`, `screen=tree`, `shots=DIR`, `perf`.
Loading pictures: `python tools/build_loading.py`.
