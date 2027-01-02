# Design

**Fantasy.** You do not cast magic, you are the element. Four people share one road; the one you
need is a button away; and each can take their own element further than anyone has.

**The game is a run** (`scripts/trip.gd`, `scripts/gifts.gd`, `scripts/screens.gd`). You choose one element and go as far as it takes you: five lands (the Gloamwood, the Drowned Hollow, the Cinder Waste, the High Aerie, the Heartspire), five rooms each, the last of them whoever owns the land. A room is a stretch of the land with its ways out shut (`Horde`). Clear it, take one of three cards, choose the next door by its sign: a gift, a new move, a hard fight, a fire (always before a boss), a shrine, a proving, another wielder. Fall and it is over. Nothing about a run depends on another hero. The open world is still there from the title, with a save of its own (`Save.slot`).

- **Gifts** belong to one element and only make sense for it: eleven each, three ranks, three rarities. Fire wants foes burning, water wants them wet and itself moving, grass wants to stand still and hold, wind wants everything off the ground, electricity wants them close together, the dark wants a price paid. What they do is in `Trip` (`harder`, `landed`, `killed`, `softer`) and `Game._tempers`.
- **Moves** (the old skill tree) are cards too, in the same order as the tree. A run begins with the skill and the great art.
- **The Hearth**: what an element finds is kept however the run ends, and buys five things for that element for good.

**Answers** (`Elements.answers`, `Game.answer`). Any two elements that react answer each other. Strike a foe with one while it is attacking with the other, before its blow lands, and it goes off in its own hands: 1.8 times the damage, the reaction round it, and it is held. The same for whatever it throws: hit it out of the air and it goes back. Its rim shines in your colour while you can. A foe can be answered once every 1.2 seconds, a great one every 5.

**Heroes now** (ten to twelve planned): Ashka, fire, fists. Maren, water, currents she holds by the hand. Linden, grass, a staff and what grows from it. Kestrel, wind, one long blade, pale and sea-green. Juno, electricity, two forks of copper, and it jumps from one to the next. Morrow, the dark, one arm that is not his. They are painted 1.18 times larger than they are described (`Tall` in `tools/build_sprites.py`): worked out again, not stretched.

**Evolved elements.** An evolved form is always more of the same element, never another one: ice,
crystal, metal and the rest are kept for the heroes still to come. Nobody turns into a
giant: they stay themselves with nothing held back. Fire > Azure Flame: red is only where a fire
begins. Water > Abyss: the sea keeps its oldest strength at the bottom. Grass > Full Bloom: a forest
is one seed that never stopped. In the form (13 s, `Kit.FORM`) they are faster, have a string of their
own that hits more than twice as hard, take 55% of each blow, and mark the land (`Game.scar`):
scorched ground burns, flooded ground drags, wild ground holds foes and heals you. Ashka also crosses
to her target instantly. Same marks and reactions as their element, half as strong again, a quarter wider.

**Arts** (`Kit.ARTS`, learned in the tree). Down and skill: Eruption, Whirlpool, Strangle. Skill in the
air: Falling Star, Spears of Rain, Seedfall. Call (U): a phoenix, a manta that swallows shots, a sapling
that spits seeds and heals (`scripts/calls.gd`).

**Rules** (`scripts/elements.gd`). Fire beats grass beats water beats fire: 1.5x, or 0.7x the wrong
way. Each element leaves a mark; a different element on a marked foe reacts and uses the mark up.

| Meeting | Reaction | Does |
|---|---|---|
| fire + water | Steam Burst | damage around, stuns |
| fire + grass | Wildfire | spreads burning |
| water + grass | Overgrowth | holds foes, heals you |
| electricity + water | Electrocute | jumps between everyone near |
| electricity + fire | Plasma Burst | a hard blast, burns |
| electricity + wind | Thunderhead | bolts from above, throws them up |
| electricity + dark | Eclipse | jumps, stuns |
| dark + fire | Black Flame | burns, and the ground is cursed |
| dark + water | Drowned Light | drags them in |
| dark + grass | Blight | holds foes, heals you |

Skills leave ground burning, wet or rooted, and the ground reacts too. All numbers: `scripts/kit.gd`.

**The world** (`scripts/world.gd`). One long land, walkable both ways from the first campfire.
West: Gloamwood (level 1), then the Drowned Hollow (4) and the shrine. East: Gloamwood, the Cinder
Waste (7), the Heartspire (12) and the Warden. Foes get stronger the further you go. Enter a land
too early and it warns you, then drains your health. Campfires are where you rest, and where you wake if
you fall; levels, skills and everything banked are never lost (see *The loop*). Pools, brambles and embers mark foes, so a lone hero can still make
reactions.

**One, then four.** (The other three have to be beaten: see *Rivals*.) You choose a hero and walk alone. At level 5 the shrine offers its trial: a
wave of each element. Winning gives the Braided Stone, which brings the other two heroes and lets
you trade places at any time.

**Levels and trees** (`scripts/trees.gd`). Up to level 20. Each level gives health, strength and a
point in every element's tree: ten things to learn in three branches (blows, skill, form). The
form has to be learned, at level 6.

**The boss.** The Warden changes element at two thirds and one third health.

**Next.** Lore items and the story of the four peoples; crafting; the other six heroes; a boss
for each land; Steam, App Store, Play Store.

## Moving
- **Run** 152 to 164 px/s, **sprint** 296 to 318. Hold the dash or tap a direction twice; on a phone, press DASH and keep the stick pushed. It costs nothing: it is how you cross the world.
- **Each hero sprints on their element** (`scripts/ride.gd`). Ashka: fire from both palms throws her forward. Maren: surfs a wave that chases her. Linden: stands on one enormous leaf that skims along under him. Giants have their own (ice spikes, bolts, crystal).
- **It joins the rest of the game.** The ground it passes is marked for 1.8 s (burning, wet, rooted), so it sets up reactions. Attacking out of a sprint is a heavy opener of its own (`rush_hit` in `scripts/kit.gd`).
- **Nothing stops the flow.** Steps up to 52 px are hopped by themselves. Dash cancels any attack, jump cancels one that has landed. 0.1 s of grace after an edge, a little float at the top of a jump, a skid on hard turns.
- **Smooth picture.** The game is drawn at the screen's own resolution so motion can be finer than one art pixel. A device that stays under about 42 frames a second falls back to the small picture (Options, Motion).

## How things are drawn
- **Real pixels, readable shapes.** Art is worked out five times finer, then each pixel takes the single part that fills most of it: hard edges, three or four flat tones, no speckle. A dark seam is drawn wherever one part passes in front of another (`Canvas.finish` in `tools/pixels.py`).
- **A hero must be known by shadow alone.** Ashka: compact, huge iron gauntlets, a mane of flame. Maren: a manta's skin for a mantle, its wings spread behind her, its tail trailing, its horns over her hood. Linden: tall, branches like antlers out of a deep hood with nothing in it, a mantle of leaves turning at the hem, plates of bark. Kestrel: a hat wider than his shoulders, a blank mask, a torn scarf twice his length.
- **No eyes** on people or small enemies. The Warden keeps one glowing slit.
- **A form is its hero let loose.** Ashka's mane stands up and burns blue, Maren turns to lit water with a sea beast's skin on it, Linden's antlers break into blossom.
- **Enemies** have one shape per kind, and each element grows its own things on it.

Everything big is painted with `tools/fine.py`: few colours pushed far apart, a grain for each material, a dark line wherever one part passes another. Straight beams of light are kept for a light element that does not exist yet: fire comes up as flame, water as a geyser, grass as thorns (`tools/build_rises.py`).

What stands behind the Hollow, the Aerie, the Heartspire and the Cinder Waste is `tools/build_vistas.py`, run after `build_scenery.py`. `tools/rough.py` goes over all of it, skies too: chipped edges, cracks, grain and hard dithering, so that nothing is left smooth. Nothing may touch the edge of its own frame unless it stands on the ground there.

## Light and lens
Our own versions of effects film editors use (the kind OpenFX plugins provide), kept to whole pixels so the art stays crisp. Options has a switch, and a slow device turns them off by itself.
- **Lens** (`scripts/lens.gd`): shockwaves, hot air, moving water, colours that split on the biggest hits. No cost while nothing happens.
- **Halo** (`scripts/halo.gd`): soft glow on every blow, shot and fire, a flare when a form begins, beams of light in each land.
- **Aura** (`scripts/aura.gd`): what gathers round someone standing still. Fire at Ashka's feet and embers winding up; a ribbon of water circling Maren; flowers and leaves for Linden; a crown of fire, turning deep water and a meadow for the giants.
- **Campfires** (`tools/build_props.py`): a painted fire of 12 frames behind a hanging kettle, with felled trunks to sit on.

## Flight
Keep sprinting off the ground and the element carries you, and you can fight the whole time. Each hero's limits come from what holds them up (`_fly` in `scripts/hero.gd`).
- **Ashka** thrusts in any direction and can hover. It burns heat: about five seconds, slower while striking, refilled by landing and by every hit.
- **Maren** surfs a wave that stands on the ground. It lifts her while she keeps moving, up to 156 px, and breaks when she stops.
- **Linden** stands on one enormous leaf (`tools/build_leaf.py`, `Hero._board`), on the ground and off it. He can stay up as long as he likes. Hold jump while falling and it is over his head instead, and he drifts down under it.
- Turning in the air is a move of its own for each: a rolling tuck, a cutback with a fan of spray, a swing round the staff.
- Down and attack in the air is a dive for everyone.

## Strings
Six blows on the ground, four in the air, different for each hero (`combo` and `air` in `scripts/kit.gd`). Some launch; blows struck in the air keep their target up. Blows lean a little toward whoever they are meant for.

## What you start with
Three blows on the ground, two in the air, one jump, a dash and a sprint. The other 22 things are in the tree (`Trees.SHAPE`): the rest of the string on the left, the skill and arts in the middle, second jump, dive, flight and the form on the right. A run ends near level 14 with four trophies, so no hero can have all of it at once. `Save.TREE` goes up when the tree changes shape, and old saves get every point back.

## Figures
`scripts/tally.gd`, digits from `tools/build_digits.py`, drawn over everything. White an ordinary blow, orange when your element beats theirs, grey when it does not, large gold with a burst for a critical hit (`Kit.CRIT`), red what you lose, green what you get back, blue experience. Fast blows on one foe add up into one figure.

## Wide blows
None is an arc or a ring (`tools/build_sweeps.py`): wings, claws and an eruption for fire, twin carp and reaching arms for water, a swung frond and brambles for grass.

## Shrines at work
Eight gates (`World.ALTARS`), painted by `tools/build_doors.py`. They are only the way into a shrine; what an element does out in the open is the sky's business (see the end of this document).

**Every shrine has a door, and it is shut** until you have beaten what comes round it (*The loop*). Inside is one room with a riddle (`scripts/puzzle.gd` holds the rules, the answers and the eight halls; `scripts/hall.gd` the room; `tools/build_halls.py` the pictures). Five kinds: *order* (fires to repeat), *flip* (a blow turns a brazier and its neighbours), *pipes* (turn the pieces until the water runs), *tide* (each wheel lifts its own column and the next), *climb* (seeds grow leaves that wither, or pull others down). Nobody flies, and there is one jump, so every step is at most 56 up and 58 across. `Puzzle.solve()` finds an answer: the tests use it on every hall, and the bot plays them (`hall=0..7 bot`).

Each teaches something no tree has, one to its own element: Still Water (dash through a blow, time slows), Second Spring (survive a killing blow), Cinder Step (the dash burns), Undertow (heavy blows drag foes in), Afterglow (kills warm you), Gleaning (long strings heal), Echo (skills and arts strike twice), Seed Wings (fly twice as long).

## The skill tree
Fifteen things to learn, and every one is a move (`Trees.SHAPE`). Six great ones cost two points. Plain numbers (damage, reach, cooldowns, longer form) are not choices, so they come with levels for nothing (`Trees.GROWS`).

## The great arts
One each, on their own key (I), and the same art, larger, is the skill of the form (`Hero.great`, `tools/build_greats.py`). Ashka's **White Heat**: there and back through everyone, ending among them, and then it goes up. Maren's **Riptide**, Linden's **Wild Hunt** and Kestrel's **Thousand Cuts** put them in the middle of it in the same way (*The loop*). No full-screen flash on these; the drawing is the point.

## Gifts belong to their element
What a shrine teaches works only for the hero of that shrine's element (`Puzzle.works`). When heroes trade places, whatever the last one had around them (bubble, embers, companion, warmth) goes with them (`Game.leave_behind`). Trophies from the great ones are plain strength and belong to everyone.

## Being able to see
Anything large that an attack draws goes behind the fighters (`Fx._back`); only sparks and the point of impact are in front. Flames stand on the ground strip by strip (`Fx._planted`). Whoever you have just struck has a pale line round them, and every figure has its own dark plate. Against a boss or a rival the right element gives 1.15x, not 1.5x, and its reactions 0.6x.

## Rivals
You choose one hero. The other two wait by a fire in their own lands (`Kit.RIVALS`, `scripts/rival.gd`): talk to them and you fight, one on one, in their hall. They use their own moves, slip away when crowded, and at half strength become their titan. Beat them and they join. The Braided Stone no longer calls anyone; while you hold it, whoever you trade places with arrives in the middle of a blow.

## Forms
With nothing held back a hero stays their own size, and their element takes them over (`up` in the painters of `tools/build_sprites.py`, sheets `<hero>_x`). Ashka is burnt black and split with orange light, his arms and feet are only flame, and his mane burns blue and orange at once. Maren is water that has kept her shape, with fins, and a hem that reaches. Linden's skin is bark, sap shines in the cracks, and he is in blossom. Kestrel has wings, and from the waist down there is only wind. They keep every move they have, and gain a few. Rivals do the same at half strength.

Letting go takes a second and a half (`Fx.change`, `Game.gather`, painted by `tools/build_changes.py`): the element comes in from all round in the hero's own colours, turns to the colours of the form, shuts round them (a flame, a sphere, a bud, a funnel), strains, flashes, and breaks.

## Nothing is written over anything else

Every line on the screen claims its place (`Hud.claim`). Fixed things come first, then one banner at a time in the middle, then whatever floats in the world, which looks for the nearest room (`Hud.put`) or waits. Figures over a fight stack upward and keep off everything else. Run with `-- overlap` and the game prints any two lines that touch; it should print nothing.

## The great ones
Every boss has a balance bar under its health: fill it and it staggers, cannot act for three seconds and takes half as much again. Below half they chain attacks and gain two new ones; below a quarter comes a last stand. The Kiln takes half until its door is open. Patterns anyone can call are in `scripts/foe.gd` (`pat_vents`, `pat_closing`, `pat_gap`); there is always somewhere to stand.

One to a land (`Kit.BEASTS`, `scripts/beast.gd`, painted by `tools/build_bosses.py`): Old Antler, the Lure, the Kiln, the Roc. They lie asleep until someone strong enough chooses to wake them, by hand or by hitting them, so the road past them is always open. Three attacks each, worse at half health, and a trophy: a lasting gift and one more point to learn.

## The High Aerie, and the map
The wind gate in the Gloamwood carries you up. Columns of air lift you there. The map (M) shows what you have seen; from beside a fire you can travel to any other you have lit.

## Who lives here
Imp, spitter, brute, and now: **moth** (swoops), **drifter** (hangs overhead and drops its element), **toad** (leaps on you), **shell** (blocks the front: go round, go over, or hit it hard).

## Depth
Figures are posed in 3D and seen from in front, to one side and a little above (`Body` in `tools/build_sprites.py`). Faces, chests, belts and hats are placed on the body, not on the picture, so they turn with it; the far arm and leg are smaller, darker and painted first.

## Impact pictures
A string's last blow, and a dive that lands, stop the game for three drawings: ink on white, light on black, then the element's own colour, with lines running to the point of the blow. Never more often than every 0.8 s, and off with "Light and heat effects".

## The lands
No colour in the game is a bright green, Linden's form included: his leaves are olive and his effects are blossom. Landmarks stand only where the ground is level for their whole width (`DECOR` in `tools/build_props.py`): five kinds for each land, some of them lit. Steps have masonry sides, old stones lie in the earth, and two banks of mist drift between the trees.

## Lettering
One alphabet of plain strokes is grown as roots, flames, water, vines or cut stone (`tools/build_type.py`): the title, the headings, the names of moves, and a sign for every land that grows out of the ground whenever you walk in. Everything small is set in Jersey (`tools/build_font.py`), a real pixel font under the Open Font License, scaled so that one of its squares is exactly one of our pixels.

## The ground
Painted as one piece for the whole world (`tools/heights.gd`, then `tools/build_ground.py`), so a stone is never cut where the land steps. A test fails if the land changes and the painting does not.

## Telling what is happening

A boss says what it is about to do. `Tells.ALL` gives every one of its moves a name and one line on how to live through it; the line sits under its bar, the place it will strike is hatched in red on the ground, and its outline pulses red while it winds up. While a great one is near, the land falls into shadow, screen shake and flashes shrink to a fifth, and you are outlined in your element. A new move needs a row in `Tells.ALL` (a test checks it, and that the line fits).

## Wind

Kestrel is a swordsman in a straw hat and a blank mask, with a torn scarf that never comes down, and is won over in the High Aerie. Wind takes no side in the triangle: nothing is weak to it, nothing resists it. What it does is carry: on a burning, soaked or rooted foe it sets off a firestorm, a squall or a seedstorm, which spreads to everyone near. In flight only climbing costs Kestrel anything. The evolved form is the Tempest.

## Falling

`Game.lose()` keeps what beat you, how much of it was left and which blow landed. The last screen shows them with the same advice the fight gave, and lets you face it again at once, rise at the fire, or leave. Nothing earned is ever lost.

## The mark a blow leaves

`tools/build_strokes.py` paints six strokes (overhead, rising, thrust, turn, uppercut, slam) in the stuff of each element: tongues of flame, rolling water with foam on its leading edge, overlapping leaves, threads of air. The rules, learned from watching how good action games do it:

- It never grows. It is whole in the first picture, brightest then, and gone in about a third of a second.
- Flat colours, hard edges, thin tail, thick head, a dark twin behind it. No outline.
- It does not fade. It comes apart into pieces of what it is made of, and they keep going the way the blow went.
- For an instant it lights the place in its own colour (`Game.blaze`).
- Few loose sparks, and it reaches exactly as far as it hits, so both fighters can be seen.
- Creatures are for the end of a string. They come apart too (`Call.APART`).
- What you throw is a bare dart; what is thrown at you keeps a dark line and a red ring.

## The loop

**The fun is in the crowd, so everything leads to a bigger fight.** Horde > shrine > crystal > weapon > a harder horde. Rules: `scripts/horde.gd`, `scripts/hall.gd`, `scripts/arms.gd`, `scripts/spoils.gd`.

1. **Hordes.** All eight shrines are shut, and each is the middle of an arena. Press F at the door: the ways out close and three waves come in, 13 to 52 at a time, up to 24 of them on you at once. The last wave has a chief. One of many has about half the health and half the bite of one met alone.
2. **Kills feed you.** Every kill takes 1.1 seconds off your great art and a little off the rest. Kills within 3 seconds of each other are a streak, and streaks heal.
3. **The shrine.** Open now: an ambush, then its riddle (F works it; more of them drop in while you think, except on the climbs), then the **Walking Shrine**, which is what was guarding it. Then the crystal comes down and you break it open.
4. **Crystals.** One in every shrine for each element, eight each: +10 health and +2% strength for good. There is no other way to get one. The shrine shuts again, and its next horde is larger.
5. **Weapons.** Three to each hero, and none of it steel: each is a piece of their element that has learned to hold a shape. Crystals only give the right to try. At a fire you ask for it, and there is a **proving**: a crowd, then the last one who held it, with the thing itself in your hands and no form to hide in. Win and it is yours.

| Hero | Their own | At 1 crystal | At 3 crystals |
|---|---|---|---|
| Ashka | Iron Fists | Twin Cinders: embers on burning chains, drag them in | Phoenix Wings: wings of fire on his arms, burn the ground |
| Maren | Tide Song | Tidebreaker: a current shaped into a spear, goes through a line | Twin Maelstroms: whirlpools, thrown, and they come back |
| Linden | Rootstaff | The Stump: half a tree, knocks everyone down | Rose Thorn: one great thorn, heals with each cut |
| Kestrel | The Long Wind | War Fans: every stroke sends a blade ahead | Needle of the Storm: a tornado brought to a point, lifts what it touches |

A test holds every string to about the same damage a second, so a weapon is a way of fighting and never simply better.

**Treasure** (Embers, Frozen Tears, Heartseeds, Forbidden Feathers) comes only from fighting. Nothing lies about. Carried, +1% strength each up to 30%; rest to bank it; fall and you have one chance to fetch it. Heat, hunts and tempers are as they were: heat multiplies what drops and brings gold-edged foes, each blow you take cools it, three hunts at every fire, five tempers to each hero (20, and 30 more each time).

**Great arts put the hero in the middle of it.** White Heat was the best thing in the game because he *is* the attack. So: Maren becomes the wave (Riptide), Linden goes from one to the next on a vine and ties them together (Wild Hunt), Kestrel vanishes and every cut lands at once (Thousand Cuts). Learned at level 3. In a form each ends with what it used to be: the leviathans, the hands, the falcon.

**Fire and wind feed each other.** Each lands half as hard again on what the other has marked. Wind on fire: a **fire tornado** that walks about and pulls them in. Fire on wind: **flashover**, a chain of explosions.

**Holding your ground.** O (or C, the left shoulder, BLOCK): the hero's own element stands up in front of them (`Kit.BLOCK`, `Hero._blocked`, `Hero.turn_back`, pictures by `tools/build_guards.py`). It stops blows and throws back whatever is thrown, as your element. Raised within a quarter of a second of the blow it is *perfect*: nothing gets through, nothing is spent, and it goes back nearly three times as hard. Each gives it back in its own way: fire explodes where it lands, water comes back as three and shoves, grass holds them and heals you, wind goes through everyone. Held too long under blows, it breaks.

**Reavers** are the hard ones: empty plate with a cleaver in one hand and its element in the other. Near, it swings twice; further off it throws, or leaps. One in the second wave of a horde, two in the third, and now and then on the road. They are there to be blocked.

**The stream** (`scripts/stream.gd`). Maren's plain blows are not marks in the air: one stream of water never leaves her and never stops. It circles her, trails when she runs, and when she moves a hand it goes where the hand says and comes back. Drawn a few pixels at a time, dark at the edge, with foam torn off the outside of every bend.

**The meadow** (`scripts/meadow.gd`) grows from the ground itself wherever Linden stands and withers behind him. Nothing green ever hangs in the air under him.

**Nothing ends in a straight line.** What stands on the ground meets it wherever it is: pictures are drawn in strips that stretch down or draw in (`scripts/strip.gd`, `Fx._planted`), and tear where there is no ground. Maren's wave is as wide at the foot as it is high (`Ride.size`), and its crest goes over in front of her. Burnt and flooded ground lies in the world (`scripts/soil.gd`), never over the writing.

**Turning.** A blow not yet landed comes round with you; one that has landed is cut short. With no direction pressed and nobody ahead, it goes to whoever is behind.

**A crowd is quieter than a duel** (`Game.busy`): fewer sparks, only critical figures, no full-screen drawings but for great arts, a line round you, and red round whoever is about to strike. Strokes are always behind the fighters.

**Fire is kept low**: smaller, thinner and behind the fighters (`Fx.FIRE_Z`, `FIRE_A`), and no stroke is ever larger than you can see past.

**Next: the Turning.** Beating the Warden should make the world harder, lean it to one element, and bring someone new.

## Sky, dashes and choices (WIELDERS-42)
- **Sky.** Rain, falling cinders, seedfall, gale, thunder and eclipse come over by themselves. Each belongs to an element, does something to everyone out in it, and makes some elements stronger: lightning gains more from rain than water does, because its blows jump between whoever is wet. The shrines no longer do anything in the open; they are only the way in.
- **Dash.** For the length of a dash a hero is the element and cannot be touched. One dash in the air.
- **Air jump.** Not height: it gives back both skills and the dash. In a run it is one side of a fork; the other is flight. A companion or a guard is the second fork.
- **Gifts.** Some only appear once the move they need is known. Each element has a bargain, which costs something for as long as you hold it.

## Pace, smears and the great ones (WIELDERS-43)
- **Pace.** `Game.PACE`: slow, steady (to begin with), quick; chosen in the options. A hero's blows also take 14% longer than they are written, so that they can be seen.
- **Smears.** Where a hand or a foot goes far between two pictures, the way it went is painted into the second (`smear` in build_sprites.py). A dash is a smear of the hero themselves (`Zip`).
- **Lightning** is made in one place, `Arc`: broken again and again, with pieces that leave it. Nothing electric is ever a straight line.
- **Juno** bounds: a long time in the air, one bolt to push off from. In the air he goes on running. His second weapon is the Stormbow.
- **The great ones** have a fourth pose, a roar, for whatever they call up, and combinations (`Beast.COMBO`) with a longer rest afterwards. What hurts lands on the picture that shows it.
- **The form** comes for certain with the first of the great ones in a run.
- **Weapons in a run.** Won at a proving; from then on E / Q or the pause screen changes between them, and every run after can begin with them (`Save.meta.arms`). The form keeps whatever is in their hands: `<hero>_2_x`, `<hero>_3_x`, and `Hero._loosed` for what they do with it.
- **The Cold Lantern** is swung on its chain (`SWING` in build_sprites.py), leaves small flames where it went (`souls` in build_strokes.py), and lets go of what is in it at the end of a heavy blow.
- **The Lure** dives: a pool opens, it goes in, the wake crosses the floor, and it comes out of another. Nothing of it is drawn below the ground (`PixelSprite.floor_`).
- **A fire in a run** heals, then lays out the weapons; whatever is chosen is in their hands when they get up, and the gift comes after.

## WIELDERS-45: bodies, feet, and quiet
- **Weight.** Everybody is built about as solidly as Kestrel (`fat` in their skeletons, build_sprites.py). Ashka is the largest of them. Juno has a baton in each hand and nothing hanging off him; Maren is a person, with wet hair and a wrapped tunic, and her water is water: a sheet of it with round foam, no teeth.
- **A blow** (`blow`, `stand`): hips first, then trunk, arm, hand; each runs a little past and settles. On the ground the feet are placed and stay there, or take a step; the hips go as low as the feet need. A shoe is flat on the ground and points in the air. Four more pictures to every blow.
- **Foes** (`STATURE`): small things are small, the husk and the acolyte come to a hero's shoulder, the bulwark, the brute and the reaver look them in the face. `Kit.FOES[k].h` is what is struck.
- **Quiet** (`Fx.loud`, `Hero.volume`): 0.35 for a plain blow, 0.7 for the end of a string, all of it for skills, arts and the form. New effects belonging to a blow go through `burst`, `jet`, `stroke`, `bolt` or ask `_loud()`.
- **The web page** fetches the game without the sheets for other weapons and the form (`rest.pck`, `tools/pack.gd`), starts, and brings those in while you choose (`Rest`). Until then `PixelSprite.have` keeps people in their own.
- **The title** shows one of them at a time, close to. The loading picture on the page is six runners cut from their own sheets (`tools/build_loading.py`, after the sprites).
- **Every weapon is its own.** Two blows and an end that nobody else has (`cin`, `wng`, `tri`, `mae`, `stu`, `ros`, `fnn`, `ndl`, `sky`, `scy` in clips.py; the bow draws, the lantern swings), the first two again with nothing underfoot (`air_...`), and a mark of its own in the air (`Fx.MARKS`, `held` in build_strokes.py). Four waves one above the other belong to water alone.
- **Marks are rough and thin**: bitten into like the people who make them, half clear inside, whole only along the edge that leads (`broken`). You must be able to see who is behind one.

## WIELDERS-46: the Skyspear throws
- Each thrust sends a small spear on ahead of it (`_hurl`), which skips whoever the point has already met. Hold the attack: the blow lands, he draws it back (`charge`, `DRAW` seconds to full, slow steps, a dash or a jump lets it go), and letting go throws one as large as it has grown, through everybody. A full one calls the sky down on each of them.
- The Stormbow has four shots of its own in the air (`airs`): it is never swung at anybody there.

## WIELDERS-47: lettering, air and earth, doors
- **Lettering.** Everything there is to read is in one bold plain face (`Letters16/24`, `Hud.text`). Only the name of an element, and of whoever wields it, is written in a hand of its own (`Names_<element>16/24`, `Hud.called`, `Fx.face`): six elements, six hands. Damage has figures of its own (`digits.png`). All cut into real pixels by `tools/build_font.py` and `build_digits.py` from the open typefaces in `tools/faces/`. Small letters that could be taken for one another are cut by hand there (the K, the C, the E of earth, the Q's tail, stops and commas).
- **Air and earth.** The fourth element is AIR and the third is EARTH. In the code and in saves they are still `wind` and `grass`: only what is said has changed. Earth has stone in it: its sign is a mossy peak, its strokes carry stones, stones hang in its air.
- **The air behind the screens** for air is clouds, feathers and small birds. Never a line with a round end and a tail, anywhere.
- **The title** is six slanted doors, the chosen one wide (`Screens.title`). Q and E, or a click.
- **Paused in a run**: the run is a ring round the hero, room by room, and the gifts hang on a thread inside it (`Screens.paused`). The open world still has its old one (`Hud._paused`).

## The test build, and light with a direction (WIELDERS-48)
The idea came from Wet Pixels (MIT), which lights flat pixel art as if it had depth. It is a renderer of its own for another version of Godot, so none of it is used: this is the same thought done with the lights the game already had.

- **Shape without painting.** Which way a surface faces is worked out in the shader from the picture's own outline and its lights and darks. No second sheet for each hero, nothing more to download, and whatever is added later is lit too.
- **In steps.** Light falls on people and ground in five hard steps, never a smooth slope, so that it stays rough.
- **Everything darker, and lights that matter.** Each land has a colour of its own from the sky, which leans with the time of day; the rest is darker by about a third. Fires, blows, shots, doors, lamps and great ones light what is round them (the nine strongest at once, three of them with shadows).
- **Shadows.** The land and the ledges stop light. Everybody throws their own outline along the ground, away from the strongest light near them, and is darkest under the feet.
- **Wet ground** in rain, and always in the Drowned Hollow: a sheen, streaks under lights, and people upside down in pieces.
- **Green is held back** in strong light: nothing here is ever bright green.

The panel (`Dev`) stops the game while it is open, unless told not to. Six pages: cheats, run, gifts, foes, world, light.
