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

**A run.** Gloamwood > Drowned Hollow > Cinder Waste > Heartspire, an upgrade between each. The
Warden changes element at two thirds and one third health, so no one hero can win it alone.

**Next.** Crafting; more heroes and elements; two more bosses; forms you train for during a run
instead of having from the start; a map to choose your road; saves; Steam, App Store, Play Store.
