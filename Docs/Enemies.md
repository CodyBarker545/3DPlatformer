# Enemies

The lineup for the company's minions. Rules shared by all combat are in [GameDesign](GameDesign.md), "Combat".

**Spoiler:** the robots hide the game's twist. Don't put it in public text, store pages or tutorials.

## Decided by the developer (22 December 2026)

- **The twist:** the company turns animal people into robots. The player isn't told. Weak robots look like plain machines; stronger ones show more and more of the animal inside. The ending asks how many the player destroyed.
- **They can never be saved.** No mechanic, item or ending frees them, and nothing should hint that the player missed a way.
- Beaten robots **blow up**. Nothing on screen says what was inside.
- **Eerie look, funny acting:** blank glowing eyes and stiff walks, but they bumble and fall over themselves.
- **No music theme** in the story or the enemies. The frog keeps his Newfoundland soundtrack and dances.
- Minions are **robots and animals**, and **animals boss the robots**. The animal list below is liked and can grow later.
- Fights are **a mix**: groups of weak enemies with trickier ones among them. They return in later levels in harder versions and combinations.
- **Stomping hurts weak enemies** and bounces the frog up: 0.7 m by itself, about 3 m if he presses or holds jump. A tap up to 0.2 s before landing or 0.12 s after still counts (`BounceTapBefore`, `BounceTapAfter` on the player; `StompBounce`, `StompBounceHeld` on each robot). `BounceRuntimeCheck` tests it. The tongue is for reach, tricky enemies and chaining in the air.
- The big celebration is saved for waking a squeezebox.

**Open:** whether the animal staff know, and what the minions are doing in the levels.

The robot designs, clues and build order are **proposed**. Names are working names.

## Robots, weak to strong

**Direction (decided 22 December 2026):** robots are the company's pointless little office objects, and they act like corporate slaves: overworked, eager to please, scared of the boss. See "Office objects to pick from" below.

Each is a piece of company equipment. The clue is always something the player could shrug off the first time.

| # | Robot | Look | What it does | How you beat it | The clue |
| --- | --- | --- | --- | --- | --- |
| 1 | Clocker | Round tin time clock on two stubby feet, one dim eye | Waddles at you and bumps | One stomp or one tongue hit | Hops like a rabbit when startled |
| 2 | Stamper | Squat rubber-stamp press | Stands its ground and slams, sending out a shock wave | Jump the wave, then hit or stomp between slams | Scratches itself with its press arm when bored |
| 3 | Sorter | Mail bin on wheels with a chute | Keeps its distance and slides parcels at you | Jump the parcel and close in, or knock it back with the tongue | Hoards parcels in a corner like a squirrel |
| 4 | Lookout | Security lamp on small propellers | Hovers in lines over gaps | One tongue hit in the air, which gives the shot back | They fly in a V, and one honks |
| 5 | Shutter | Rolling steel shutter for a front | Pushes forward; the tongue bounces off | Get behind it: slide past, wall kick over, or pull past | From behind you can see a real tail |
| 6 | Hauler | Forklift as big as a shed | Slams its forks and drops Clockers | Stun it with the tongue, zip in, stomp; three times | The forks are antlers, and the cab window fogs with breath |
| 7 | Prototype | An animal person with machine arms and half a face plate | Fights like the frog: jumps, dashes, dodges | Uses everything; late game only | Stops for a moment when it sees him |

### Clocker: design and behavior (decided)

Design: the middle robot on `SourceAssets/Enemies/Clocker/clocker_concept_2.png`. Hunched, one clock-dial eye under a drooping metal lid, punch cards hanging from the slot, a lever on the side.

1. **Mopes** around slowly, head down, lid half shut.
2. **Startled:** when the frog enters its field it jumps, scared to find him there, and the lid flies open. This is the warning.
3. **Rushes** straight at him, but slowly, like a Goomba.

Built: `Scenes/Enemies/Clocker.tscn`. Since 26 December 2026 he wears worn green enamel from `Assets/Enemies/Clocker/Worn/` and a soft rim of light instead of an ink line. The model is Meshy's, cut into hull, eyelid, dial, eye and legs and trimmed from 901,000 to 7,748 triangles by `SourceAssets/Enemies/Clocker/scripts/build_clocker.py`. `ClockerView.cs` moves the parts, so he has no skeleton or clips. Try him in `Scenes/Levels/EnemyYard.tscn`. He notices the frog at 6 m, takes 0.6 s of fright, then rushes at 3.2 m/s (the frog runs at 10) and gives up at 11 m. One stomp or tongue hit destroys him. His bump costs the frog a third of his health, and then he stops and laughs at him for 1.2 s (`RecoverTime`), a chance to hit back. `RobotTally` keeps the hidden count for the session; it isn't saved yet.

### Office objects to pick from

Ideas only. The developer fills in the gameplay. "The joke" is how the company mistreats it.

| Object | Body and movement it suggests | The joke |
| --- | --- | --- |
| Stapler | Long jaw on a spring, hops along snapping | Told to hold everything together |
| Desk fan | Caged face on a neck that turns side to side | Never allowed to be switched off |
| Coffee machine | Tall, steaming, shaking on small feet | Runs on its own coffee, hasn't slept |
| Paper shredder | Wide toothy mouth, bin for a belly | Eats the evidence, feels sick about it |
| Desk phone | Handset for a hat, cord for a tail | On hold for eleven years |
| Swivel chair | Spins and rolls, never quite stops | Always sat on |
| Filing cabinet | Tall and heavy, drawers shoot out | Remembers everything, nobody asks |
| Printer | Boxy, coughs out sheets | Always blamed, always jammed |
| Water cooler | Sloshing glass head, wobbly walk | Hears all the gossip, can't tell anyone |
| Desk bell | Tiny dome, one button on its head | Panics when anyone touches it |
| Tape dispenser | Snail-shaped, leaves a sticky trail | Stuck in the same job |
| Hole punch | Flat, low, bites the floor | Its whole job is making nothing |

### Stamper: built

`Scenes/Enemies/Stamper.tscn`, rules in `StamperBrain.cs`, movement of the parts in `StamperView.cs`, the ring in `ShockWave.tscn`. Meshy's model from the right-hand design, cut into body, legs and press and trimmed to 10,100 triangles by `SourceAssets/Enemies/Stamper/scripts/build_stamper.py`. Since 26 December 2026 he wears worn green enamel with violet stamp ink from `Assets/Enemies/Stamper/Worn/`, and no ink line. No skeleton.

1. **Notices** the frog at 10 m and heaves the stamp up (0.8 s). This is the warning.
2. **Smacks** the ground. His legs whip up flat behind the blow, his feet dangle, then he drops back (1.7 s in all).
3. **Rests** 0.9 s, then starts again. If he or his own wave hit the frog, he hops from foot to foot with the stamp held up like a trophy for 1.3 s instead (`CrowTime`), open to a hit.

The wave rolls out at 9 m/s to 9 m and is 0.5 m high, so any jump clears it; walls stop it. It hits whatever the ring passes through, so standing a step below him is no shelter, but a floor 1.4 m or more down is. It costs the frog a third of his health. While the stamp is up it blocks the tongue and stomps; the rest of the time one of either destroys him. That blocking is **proposed**. All the numbers are in the Inspector.

In the Enemy Yard, to the right of the start: one alone, then two out of step.

### Lookout: built

`Scenes/Enemies/Lookout.tscn`, rules in `LookoutBrain.cs`, movement of the parts in `LookoutView.cs`. Meshy's model from the left-hand design, cut into hull, lids, eye, propeller and cable (10,578 triangles) by `SourceAssets/Enemies/Lookout/scripts/build_lookout.py`. Since 26 December 2026 he wears worn green enamel from `Assets/Enemies/Lookout/Worn/` and a soft rim of light instead of an ink line. He hovers in place, dozing with a half-shut lid and sweeping his eye about. When the frog comes within 12 m he wobbles in fright for 0.7 s, then stares at him until he is 16 m away. One tongue hit or one stomp destroys him; the stomp bounce is the Clocker's. Touching him does no harm, only startles him again. He counts in `RobotTally`.

The tongue pulls the frog onto him and he bounces off, with the shot back in the air, so a line of Lookouts can be crossed with shots alone.

In the Enemy Yard, to the left of the start: three Lookouts 2.5 m apart over a 6.5 m gap, for three shots in one jump; then three 5 m apart over a 19 m gap, crossed by bouncing.

### Stapler, Desk Fan and Coffee Machine: models only

**No gameplay yet; the developer comes up with it.** They stand to the left of the start in the Enemy Yard. Meshy's models, cut and trimmed by `SourceAssets/Enemies/build_office_robot.py`. No skeletons; these parts can already turn:

| Robot | Parts | Triangles |
| --- | --- | --- |
| Stapler | Body, jaw (hinged at the back) | 7,596 |
| Desk Fan | Body, hub with the eye, cage, blades, two legs | 9,008 |
| Coffee Machine | Body, two arms, two legs | 8,500 |

### Zipping to an enemy

`ITongueTarget.TakeTongueHit` returns true when the tongue holds. The frog flies to `TonguePerch`, the robot is destroyed and he bounces off going the way he was shooting. `ZipExitSpeed` on the player sets how fast. Tested on all three built robots.

### Concept sheet waiting for a pick

The Shutter: three designs in `SourceAssets/Enemies/Shutter/shutter_concept_1.png`.

### How the twist comes out

1. **Early:** behavior only. It reads as a funny quirk.
2. **Middle:** a tail, a feather, a breath on glass. A small number tag is left behind after the explosion.
3. **Late:** fur, eyes and a voice. The Prototype can't be mistaken for a machine.
4. **Ending:** the count. The game must count every robot destroyed from the first level, without showing it.

Keep explosions cartoony: springs, bolts and smoke. No blood or bodies at any stage. The clues carry the weight.

## Animals, weak to strong

| # | Animal | Look | What it does | How you beat it | What it teaches |
| --- | --- | --- | --- | --- | --- |
| 1 | Rat clerk | Tie, clipboard | Runs from you to a hatch button and calls in another Clocker, until he is caught | Any hit, if you can catch him | Who to hit first |
| 2 | Gull courier | Mail cap and satchel | Circles, squawks, then swoops | Tongue hit during the swoop, or make him miss and stomp him | Aiming at a moving target |
| 3 | Crab inspector | Hard hat, magnifying glass | Moves sideways and blocks from the front with his claws | Wait for the snap, then hit; or stomp from above | Watching for an opening |
| 4 | Lobster foreman | Overalls, whistle | Whistles so nearby robots speed up; grabs if you get close | Stun, zip in, stomp; two times | Splitting up a group |
| 5 | Moose security | Tiny cap, tight uniform | Charges in a straight line | Make him hit a wall, then zip in while he is dazed | Luring and dodging |
| 6 | Walrus manager | Suit, tusks, gold pen | Mini-boss: belly slides and sends in robots | Uses everything the level taught | End-of-zone test |

The first boss is separate from this list: [the lobster mech](BossLobster.md).

## Harder versions for later levels

Change one thing at a time, and make it visible from the game camera.

- **Clocker:** in a stack of three; with a spiked top (tongue only); greased (stomp only); with propellers.
- **Stamper:** faster, or two out of step.
- **Sorter:** its parcels bounce off walls.
- **Lookout:** moves in patterns, or carries a Clocker.
- **Shutter:** in pairs, back to back.
- **Mixes:** a rat clerk calling in Clockers; a foreman behind Shutters; gulls over a line of Lookouts.

## Rules for every enemy

- Shape tells you what it does. Each has its own outline and one clear warning pose before it attacks.
- Introduce each one alone and in a safe spot, then test it, then mix it with others.
- Moment to moment the game stays fun and energetic. Beaten animal staff run off in a huff.
- Robots share a few bodies and rigs where they can, to save Meshy credits and animation time.
- Settle how each one behaves in plain shapes, then have Meshy make the model from an approved picture (developer, 22 December 2026).

## Build order

1. **Clocker**, with distance marks on the floor, to settle tongue length, plus the hidden count. **Built; the tongue is now 8.5 m.**
2. **Lookout**, to test chaining hits in the air. **Built; waiting for a playtest.** The **Stamper** is built too.
3. **Shutter**, which needs the "tongue bounces off" rule that slick walls also use.
4. **Rat clerk**, the first animal.
5. **Hauler** or **Lobster foreman**, to test stun and zip.
