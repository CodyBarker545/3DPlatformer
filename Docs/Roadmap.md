# Roadmap

What there is to work on, by area. **Nothing here is in order and nothing has to be done next,** except the [art order](#art-order). Follow the fun: the developer picks what excites them that day.

Rewritten 27 December 2026. **Picked** marks what the developer chose that day; the rest stays on the list. Drop a line when it is done. A change of direction goes in [Decisions](Decisions.md).

## Level design

- **Outport village** ([challenges](BayChallenges.md)): the level that counts. The bay greybox was rebuilt on 30 December: start in a corner, boss zone opposite, bigger town, Coin dash, school bell, new light poles and the ant, then every other [challenge](BayChallenges.md), with the lobster standing in as the boss. **Next: balance the challenges one at a time** ([sheet](BayPlaytest.md)). Then salt water that burns.
- **Wharf** (`WharfLevel.tscn`): set aside, 29 December.
- **More levels:** themes are open. Only the first level is Newfoundland.
- **Overworld:** a small hub with ways into levels and back, a squeezebox count and one door. What an entrance is, is still open.
- **Hooks need a rethink:** the pink is liked, aiming at a thing instead of a hook is not ([what was said](LevelPieces.md#the-swing-hook)).
- **Company metal** is built, but no level uses it yet.

## Enemies and bosses

- **Built:** Clocker, Lookout, Stamper ([enemies](Enemies.md)). They play fine. **More kinds are needed.**
- **Built to try, in no level yet:** Swivel (plain shapes), Stapler, Coffee Machine and Desk Fan.
- **The ant,** the company's racer, in every level: check whether the old ant model fits.
- **To design or build:** Shutter (drawn, no pick yet), Sorter, Hauler, Rat clerk (the first animal, needs a skeleton).
- **Picked: the lobster model in the fight,** then more moves, then harder ([what was said](BossLobster.md#what-the-developer-said-after-playing)). The fight and the 16 m model both exist, but the fight still uses plain shapes.
- **The villain** who runs the company needs designing.
- **Explosions:** springs, cogs and punch cards instead of grey puffs.

## Sound and music

Details in the [sound plan](SoundPlan.md).

- **All first effects need a better version:** liked, but "very basic".
- **Picked: the missing effects:** footsteps by surface, company metal, last hit and refill, menu clicks, moving platform creaks, gulls.
- **Music:** none yet. The plan is one original kitchen party tune in layers that fills up as he plays well.
- **Picked: his moves play a tune.** Every chained move raises one shared note ([details](SoundPlan.md#for-later-his-moves-play-a-tune)).
- **Volume settings** for music and effects.

## Art

The look is locked ([art direction](ArtDirection.md)). Work is bringing everything up to [the frog standard](Art/FrogStandard.md).

- **Paused halfway:** stepped root cellar. The four hook hangers wait for the hook rethink.
- **To remake, village and pieces:** fish flake, pole, old spruce, two icebergs, lighthouse, company metal set, sea boulder and fang.
- **Quick swaps to models we already have:** the prop yard's crate and lobster pot; the pieces' wheelbarrow.
- **Houses** — [Village house trial](Art/Props.md#houses-and-props-in-the-village) built. All 15 of ours are rebuilt and liked, 28 December. The red house and the store (Codex) still glow by day and have small roof holes; bring them level, then adapt the houses to the bay.
- **Parked:** the sea arch (three designs drawn, no pick), and the bell checkpoint and jam jar in 3D ([drawings](Images/rewards-concepts.png)).
- **Waiting for a pick:** Calmer or Natural color in `CornerTest.tscn`; paint for the new red shed.
- **Never made:** moving platform rails or ropes that show they move, signs and arrows, one clear "shoot me" object, breakable crates and barrels.

### Art order

**The only ordered list in the project; other pages link here.** The developer set the order on 29 December. The village is where the look is tested, and the bay gets it once its new layout has been played.

| # | Job | State |
| --- | --- | --- |
| 1 | [Light](Art/AtmosphereBayLevel.md#forward-first): Forward+, new sun and haze | Built and liked. **Next: make it faster.** The developer still feels the frame rate and would tone the light down for it |
| 2 | [Sea and shoreline](Art/AtmosphereBayLevel.md#3-the-sea) | Built and liked. A sound for the waves is missing |
| 3 | [Movement and weather](Art/AtmosphereBayLevel.md#4-plants-in-light-and-wind): cloud shadows, one shared wind, spray, petals | After the speed |
| 4 | Cliffs, [cut from a sculpt with baked detail](Art/CliffMethod.md). One painted corner in the [harbour study](Art/Harbour.md) first, then the bay | In work. The rock is liked; the big shape is next. Must be **modeled**, with [Ocarina of Time](Art/Terrain.md#cliffs) as the measure |
| 5 | Plant color: blue-green spruce, lighter new growth, dark insides. Reuse the MegaKit spruces and low shrubs | |
| 6 | Signs of life between the houses: nets, firewood, fish flakes, gardens, paths | |
| 7 | Materials, color grading, speed and last touches | |

- **Speed:** it can still dip under 60 fps while moving over the fields. Light and effects cost the most, not props ([measured](Art/AtmosphereBayLevel.md#forward-first)).
- **Alongside, in its own scene:** the [ground test](Art/Terrain.md#order-of-work), 30 × 30 m, asked for 28 December. Waiting for the developer to pick the tested grass and bedrock; then plants on the rocks. Its cliff is job 4.
- **Any time:** a side-by-side test of scenery pushed 25 to 40 percent ([why](ArtDirection.md#push-the-land-further)); thick turf caps and broad grass color changes.

**Once the bay's new layout has been played:**

- Rolling terrain, landmarks and far hills with their own outlines.
- Props in little scenes that show someone works there, and that can also be a route.
- Contact: dark soil at houses, tide marks on posts, stones where dirt meets grass.
- Fewer bright things fighting the frog: window frames, shiny water, glowing windows.
- Baked light on one small section. None of our 56 newer props and houses has the second texture coordinates it needs.

**Also on the list, no order:**

- **The world reacts:** [grass, pots, planks, floats and ropes](Effects.md#the-world-reacts) that answer him.
- **Old village:** its layout and script-made cliffs stay as they are. The art order above is tested on it, to carry over to the bay.

## Moves and feel

- **[Feel issues](FeelIssues.md):** twelve things that get in the way of the fun.
- **Gamepad:** a control plan, then stick aiming.
- **Bouncing and breaking:** the mattress, tire, net trampoline and cracked crate are modeled but do nothing.
- **Tongue surfaces:** a look and sound for slick walls.
- **Healing:** two ways are built; play both and keep one.
- **Water that burns:** he leaps out and loses a third, instead of being sent back ([rule](GameDesign.md#decided)).
- **Swimming:** unclear now that salt water hurts him; see the questions below.

## Animation and effects

- Hurt, tumble, defeat, get-up and swim clips.
- **Squeezebox celebration:** he pulls out the ugly stick and plays along to a short jingle, 3 to 4 s and skippable. **Waits** until the squeezebox, a placeholder, has its replacement.
- Better versions of the first four [effects](Effects.md), and sparkle on pickups. Waves and spray.

## Game around the levels

- Save and load, pause menu, title screen, screen fade, button pictures.
- Coin and squeezebox count on screen.
- At least three other people play without help.

## Tests to fix

From a review on 29 December. Nothing here is urgent.

- `GreeterRuntimeCheck` adds the orca girl itself when she is missing, so it cannot notice her gone.
- `PlaygroundMenuRuntimeCheck`: "a fall brings him back there" never runs.
- `CrookedShapesCheck` loads the old style scene; it should load the wharf.
- `PlaygroundTraversalCheck` stops at Sluice Crossing, so the rest of the main level goes untested.

## To play

At most ten lines. Only the developer takes one off by playing it.

1. **Balance the bay's challenges,** `Bay.tscn`: one at a time with the [playtest sheet](BayPlaytest.md). F4, "Go to", has a place for each number.
2. **Coin dash and the light poles,** `Bay.tscn`: can you follow the purple coins and finish in time, and does the winding lamp route to J5 stay fun, and do its four house kicks read?
3. **Village rooftop run and lighthouse,** `Village.tscn`: do his feet meet every roof, can you see each next jump, and can you climb the lighthouse and ride the raft to the wharf?
4. **Village while running,** the upper fields both ways: do grass and flowers grow into view, does anything shimmer, and where exactly does it get slow?
5. **Prop yard,** `PropYard.tscn`: do the raft, cart and swing ride as before? Does he stand on air anywhere?
6. **Western cliff**, [VillageWestStudy](Archive/TerrainStudies.md#western-headland-trial). Press B to compare, V to change views. Do the tilted beds, grassy shoulder and tide-line rocks read as one headland from the roof and the harbour?
7. **Isolated cliff and lane previews**, [viewer controls](Archive/TerrainStudies.md#current-lighting-and-asset-review). Check shrubs at camera 3, the ledge at 2 and the open lane at running height. Is the sandstone too warm, and do flowers mark the verge clearly?
8. **Four new robots,** `EnemyYard.tscn`. Right of the start, Desk Fan: is being pushed fun or annoying? Then turn round. Ahead, Swivel: too easy to dodge, and is the fling fun? Left, Stapler: can you see where it will land? Right, Coffee Machine: time enough to stop it, and is leading it into others fun?
9. **Harbour strip,** `HarbourStudyCliff.tscn` (F6, H for grey): run from the start to the cliff foot, then along the beach, and climb out of the sea over the flat rocks. Is the beach calm enough at a run, and does anything catch his feet?

Answered on 29 December: the bay, swing, light and sea, hooks, robots, lobster and sound ([what was said](Decisions.md)).

## Questions for the developer

- **Which boss is in the bay's broken construction zone:** the lobster, or a new one? The lobster stands in there now.
- **Does he ever swim?** Salt water hurts him now. Fresh water, such as a pond, could still be swum in, or we drop swimming.
- **Falling where there is no water,** as in the secret room: still back to its start, with a third lost?
- **Calmer or Natural color** in `CornerTest.tscn`: you like the colors, but did not say which.
- The open rules in [GameDesign](GameDesign.md#open) can wait.

## Known check failures

- `PlaygroundTraversalCheck`: Sluice Crossing needs a 12 m tongue, and the normal length is 8.5 m. The check stops there, so the rest of that course is untested. On the upper spur he also grabs the tall plinth from the small offset landing, and the plinth itself needs a jump and ledge grab since wall kicks steer back less. It needs changes to the developer's own `test_level.tscn`. The developer said on 29 December not to worry about these courses.
- `RetroChallengesACheck`: in `Retro6_TickTockClock.tscn`, two swinging bobs lost their `SwingDegrees` (40 on `B1/Bob`, 24 on `B3/Bob`).

## Not now

Shops, upgrades, cutscenes, extra playable characters, other platforms, multiplayer.
