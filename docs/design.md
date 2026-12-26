# Design

**Fantasy.** You do not cast magic, you are the element. Three friends share one road; the one you
need is a button away; and each has found the trace of their element in something that looks like
its opposite.

**Heroes now** (ten planned): Ashka, fire, fists. Maren, water, long whips. Linden, grass, seeds.

**Evolved elements** (after Toph's metalbending: a trace of your element is hidden in another thing,
and long practice lets you reach it). Fire > Coldfire: everything warm holds a little fire, and it
can be called out. Water > Storm: a cloud is water that learned to fly. Grass > Diamond: coal is a
forest that waited.

**Rules** (`scripts/elements.gd`). Fire beats grass beats water beats fire: 1.5x, or 0.7x the wrong
way. Each element leaves a mark; a different element on a marked foe reacts and uses the mark up.

| Meeting | Reaction | Does |
|---|---|---|
| fire + water | Steam Burst | damage around, stuns |
| fire + grass | Wildfire | spreads burning |
| water + grass | Overgrowth | holds foes, heals you |
| water + coldfire | Freeze | then any other element: Shatter |
| water or burning + storm | Chain Lightning | jumps between foes |
| rooted + diamond | Harvest | big damage, heals you |

Skills leave ground burning, wet or rooted, and the ground reacts too. All numbers: `scripts/kit.gd`.

**The world** (`scripts/world.gd`). One long land, walkable both ways from the first campfire.
West: Gloamwood (level 1), then the Drowned Hollow (4) and the shrine. East: Gloamwood, the Cinder
Waste (7), the Heartspire (12) and the Warden. Foes get stronger the further you go. Enter a land
too early and it warns you, then drains your health. Campfires heal and are where you wake if you
fall; nothing earned is lost. Pools, brambles and embers mark foes, so a lone hero can still make
reactions.

**One, then three.** You choose a hero and walk alone. At level 5 the shrine offers its trial: a
wave of each element. Winning gives the Braided Stone, which brings the other two heroes and lets
you trade places at any time.

**Levels and trees** (`scripts/trees.gd`). Up to level 20. Each level gives health, strength and a
point in every element's tree: ten things to learn in three branches (blows, skill, form). The
giant form has to be learned, at level 6.

**The boss.** The Warden changes element at two thirds and one third health.

**Next.** Lore items and the story of the three peoples; crafting; the other seven heroes; a boss
for each land; Steam, App Store, Play Store.

## Moving
- **Run** 152 to 164 px/s, **sprint** 296 to 318. Hold the dash or tap a direction twice; on a phone, press DASH and keep the stick pushed. It costs nothing: it is how you cross the world.
- **Each hero sprints on their element** (`scripts/ride.gd`). Ashka: fire from both palms throws her forward. Maren: surfs a wave that chases her. Linden: stands on a root that tears along under him. Giants have their own (ice spikes, bolts, crystal).
- **It joins the rest of the game.** The ground it passes is marked for 1.8 s (burning, wet, rooted), so it sets up reactions. Attacking out of a sprint is a heavy opener of its own (`rush_hit` in `scripts/kit.gd`).
- **Nothing stops the flow.** Steps up to 52 px are hopped by themselves. Dash cancels any attack, jump cancels one that has landed. 0.1 s of grace after an edge, a little float at the top of a jump, a skid on hard turns.
- **Smooth picture.** The game is drawn at the screen's own resolution so motion can be finer than one art pixel. A device that stays under about 42 frames a second falls back to the small picture (Options, Motion).

## How things are drawn
- **Real pixels, readable shapes.** Art is worked out five times finer, then each pixel takes the single part that fills most of it: hard edges, three or four flat tones, no speckle. A dark seam is drawn wherever one part passes in front of another (`Canvas.finish` in `tools/pixels.py`).
- **A hero must be known by shadow alone.** Ashka: compact, huge iron gauntlets, a mane of flame. Maren: tall, long gown and wide sleeves, a coral crown. Linden: small and round, a leaf hat wider than he is, a sapling on his back.
- **No eyes** on people or small enemies. Giants and the Warden keep one glowing slit.
- **A giant is its hero grown.** The mane freezes, the gown becomes a thunderhead, the old gardener becomes a hill with crystal trees.
- **Enemies** have one shape per kind, and each element grows its own things on it.

## Light and lens
Our own versions of effects film editors use (the kind OpenFX plugins provide), kept to whole pixels so the art stays crisp. Options has a switch, and a slow device turns them off by itself.
- **Lens** (`scripts/lens.gd`): shockwaves, hot air, moving water, colours that split on the biggest hits. No cost while nothing happens.
- **Halo** (`scripts/halo.gd`): soft glow on every blow, shot and fire, a flare when a giant arrives, beams of light in each land.
- **Aura** (`scripts/aura.gd`): what gathers round someone standing still. Fire at Ashka's feet and embers winding up; a ribbon of water circling Maren; flowers and leaves for Linden; frost, sparks and floating crystal for the giants.
- **Campfires** (`tools/build_props.py`): a painted fire of 12 frames behind a hanging kettle, with felled trunks to sit on.

## Flight
Keep sprinting off the ground and the element carries you, and you can fight the whole time. Each hero's limits come from what holds them up (`_fly` in `scripts/hero.gd`).
- **Ashka** thrusts in any direction and can hover. It burns heat: about five seconds, slower while striking, refilled by landing and by every hit.
- **Maren** surfs a wave that stands on the ground. It lifts her while she keeps moving, up to 156 px, and breaks when she stops.
- **Linden** is held by a root that grows from the earth. He can stay up there as long as he likes, but it is slower; let go and he drifts down under his hat (hold jump).
- Turning in the air is a move of its own for each: a rolling tuck, a cutback with a fan of spray, a swing round the staff.
- Down and attack in the air is a dive for everyone.

## Strings
Six blows on the ground, four in the air, different for each hero (`combo` and `air` in `scripts/kit.gd`). Some launch; blows struck in the air keep their target up. Blows lean a little toward whoever they are meant for.

## Shrines at work
Seven small shrines (`World.ALTARS`). Each sleeps, stirs, then works for four seconds: flames from the ground, rain and spouts, brambles, lightning. While it works it marks and hurts foes nearby and your blows do 35% more. Strike the shrine itself then and its element meets yours in one great reaction; the same element doubles it. Then it is spent for 8 seconds.

## Who lives here
Imp, spitter, brute, and now: **moth** (swoops), **drifter** (hangs overhead and drops its element), **toad** (leaps on you), **shell** (blocks the front: go round, go over, or hit it hard).
