# Roadmap

What there is to work on, by area. **Nothing here is in order and nothing has to be done next.** Follow the fun: the developer picks what excites them that day.

Rewritten 27 December 2026. **Picked** marks what the developer chose that day; the rest stays on the list. Drop a line when it is done. A change of direction goes in [Decisions](Decisions.md).

## Level design

- **Outport village** ([page](VillageLevel.md#new-layout-the-bay-shape-agreed-27-december-2026)): becomes a U-shaped bay with a small town behind it and about 15 squeezeboxes ([ideas to pick from](VillageLevel.md#squeezebox-ideas-to-pick-from)). The greybox is built, with the lighthouse climb moved in. Next: the developer judges the size, then the squeezeboxes get built one at a time.
- **Wharf** ([page](WharfLevel.md)): playable start to squeezebox. The way home gets skipped.
- **More levels:** ideas are in [Zones](Art/Zones.md#newfoundland-ideas), such as the clothesline street, iceberg bay and kitchen party.
- **Overworld:** a small hub with ways into levels and back, a squeezebox count and one door. What an entrance is, is still open.
- **Level pieces not used yet:** the pink hooks and company metal are built, but levels still use pink rings.

## Enemies and bosses

- **Built:** Clocker, Lookout, Stamper ([enemies](Enemies.md)).
- **Modeled only:** stapler, desk fan, coffee machine. They need behavior.
- **To design or build:** Shutter (drawn, no pick yet), Sorter, Hauler, Rat clerk (the first animal, needs a skeleton).
- **Picked: the lobster model in the fight** ([page](BossLobster.md)). The fight and the 16 m model both exist, but the fight still uses plain shapes.
- **The villain** who runs the company needs designing.
- **Explosions:** springs, cogs and punch cards instead of grey puffs.

## Sound and music

Details in the [sound plan](SoundPlan.md).

- **First effects are built,** and nobody has judged them by ear.
- **Picked: the missing effects:** footsteps by surface, company metal, last hit and refill, squeezebox fanfare, menu clicks, moving platform creaks, gulls.
- **Music:** none yet. The plan is one original kitchen party tune in layers that fills up as he plays well.
- **Picked: his moves play a tune.** Every chained move raises one shared note ([details](SoundPlan.md#for-later-his-moves-play-a-tune)).
- **Volume settings** for music and effects.

## Art

The look is locked ([art direction](ArtDirection.md)). Work is bringing everything up to [the frog standard](Art/FrogStandard.md).

- **Paused halfway:** stepped root cellar, four hook hangers.
- **To remake, wharf:** buoy, rope coil, lantern, boot, cod, pulley.
- **To remake, village and pieces:** fish flake, pole, old spruce, two icebergs, lighthouse, company metal set, sea boulder and fang.
- **Quick swaps to models we already have:** the prop yard's crate and lobster pot; the wharf's barrel, fish box, lobster pot and mooring post; the pieces' wheelbarrow.
- **Houses:** the remade ones were turned down. None until the developer says what they want.
- **Parked:** the sea arch (three designs drawn, no pick), and the bell checkpoint and jam jar in 3D ([drawings](Images/rewards-concepts.png)).
- **Waiting for a pick:** Calmer or Natural color in `CornerTest.tscn`; paint for the new red shed.
- **Never made:** moving platform rails or ropes that show they move, signs and arrows, one clear "shoot me" object, breakable crates and barrels.

**Picked for art, 27 December: [push the land further](ArtDirection.md#push-the-land-further).** More batches of props can wait.

- **Can be done now, for the bay** ([plan](Art/FrogStandard.md#the-plan)):
  - **Recommended next art task:** the eight-piece rock kit and a sculpted cliff to compare with the existing StageBank trial.
  - Thick turf caps, broad grass color transitions and selected SimpleGrassTextured beds.
  - Reuse the adapted MegaKit spruce family and revised low shrubs. The developer liked the direction; full play approval is pending.
  - A side-by-side test of scenery pushed 25 to 40 percent.
  - Water: broad color areas, broken foam, ripples round posts and hulls, darker under the wharf.
- **Once the bay's greybox has been played:**
  - Rolling terrain, landmarks and far hills with their own outlines.
  - Coastal atmosphere, with subtle haze and distant life once the silhouettes work.
  - Props in little scenes that show someone works there, and that can also be a route.
  - Contact: dark soil at houses, tide marks on posts, stones where dirt meets grass.
  - Fewer bright things fighting the frog: window frames, shiny water, glowing windows.
  - Baked light on one small section. None of our 56 newer props and houses has the second texture coordinates it needs.
- **The world reacts:** [grass, pots, planks, floats and ropes](Effects.md#the-world-reacts) that answer him.
- **Old village:** the coast, bank planting and Outport scenery trials are built. Keep what works for the bay; do not polish that layout further.

## Moves and feel

- **[Feel issues](FeelIssues.md):** twelve things that get in the way of the fun.
- **Gamepad:** a control plan, then stick aiming.
- **Bouncing and breaking:** the mattress, tire, net trampoline and cracked crate are modeled but do nothing.
- **Tongue surfaces:** a look and sound for slick walls.
- **Healing:** two ways are built; play both and keep one.
- **Swimming.**

## Animation and effects

- **Ledge hang and climb, asked for by the developer:** make them move like a frog. Hang: toe pads slap onto the edge, long legs dangle loose. Climb: both feet tuck high against the wall, one big frog kick, over the top into a squat with a small throat puff. He does not pull himself up with his arms.
- Hurt, tumble, defeat, get-up and swim clips.
- **Squeezebox celebration:** he pulls out the ugly stick and plays along to a short jingle, 3 to 4 s and skippable.
- Better versions of the first four [effects](Effects.md), and sparkle on pickups. Waves and spray.

## Game around the levels

- Save and load, pause menu, title screen, screen fade, button pictures.
- Coin and squeezebox count on screen.
- At least three other people play without help.

## To play

At most ten lines. Only the developer takes one off by playing it.

1. **The bay,** `Bay.tscn`: is the town big enough now? Are the light poles hard but fair, and far enough apart? Is crossing the water fun? Is losing a third of his health for falling in too harsh? Do the house groups feel right? The five challenges: which is the most fun, is any too easy or unfair, and does the slide steer well? Are the coins easy to see, and the right size?
2. **The new swing,** `SwingYard.tscn`: is the catch smooth from the side, above and close? Is holding forward too strong, does holding back slow him enough? Do left and right mouse pull him up and let him down at a good speed?
3. **The village** — Run both ways between the red house and wharf. At spawn, turn towards the arch and lighthouse. Do trees hide the frog or hooks? Check the low shrubs for flicker and path clearance by the house. Does the grass shimmer or hide a landing? Turn beside the rocks to check his feet. Can you read the next jump on the roofs and lighthouse climb?
4. **The wharf,** `WharfLevel.tscn`: is the new dust and splat fun, or too much? do his feet touch the new boat's deck, also at the edges? Is it too dark in shade? Do the salt tubs still look slippery?
5. **New hooks,** `PieceYard.tscn`: as easy to spot and hit as the old ones?
6. **Prop yard,** `PropYard.tscn`: do the raft, cart and swing ride as before? Does he stand on air anywhere?
7. **Robots without ink lines,** `EnemyYard.tscn`: do you spot them in time, also in shade?
8. **Lobster fight,** `BossArena.tscn`, the harder version: hard but fair?
9. **Sound,** any level with sound on: is anything late, harsh or tiring? Can you tell stick, miss and slip apart with your eyes closed?
10. **Color,** `CornerTest.tscn`: C swaps Calmer and Natural.

## Questions for the developer

- The Tongue Gauntlet and Sluice Crossing need a 12 m tongue. Rebuild them for 8.5 m, or drop them?
- Is "the little stuff is the level" now decided for every level?
- Should the lobster always drop three pots? Today it is sometimes two.
- The open rules in [GameDesign](GameDesign.md#open).

## Known check failures

- `PlaygroundTraversalCheck`: Sluice Crossing needs a 12 m tongue, and the normal length is 8.5 m. The check stops there, so the rest of that course is untested. On the upper spur he also grabs the tall plinth from the small offset landing, and the plinth itself needs a jump and ledge grab since wall kicks steer back less. It needs changes to the developer's own `test_level.tscn`.
- `RetroChallengesACheck`: in `Retro6_TickTockClock.tscn`, two swinging bobs lost their `SwingDegrees` (40 on `B1/Bob`, 24 on `B3/Bob`).

## Not now

Shops, upgrades, cutscenes, extra playable characters, other platforms, multiplayer.
