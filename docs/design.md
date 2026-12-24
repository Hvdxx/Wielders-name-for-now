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
