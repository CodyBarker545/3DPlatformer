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

### Swivel: greybox built

**Picked to try, not approved.** `Scenes/Enemies/Swivel.tscn`, plain shapes. Rules in `SwivelBrain.cs`, movement of the parts in `SwivelView.cs`. Try it in the Enemy Yard: **turn round at the start,** it has its own floor behind him. Checked by `SwivelRuntimeCheck.gd`.

![Wind up, spin, dizzy, fling](Images/swivel-greybox.jpg)

1. **Winds up** when the frog is within 10 m (0.7 s): turns backward and sinks on its post. This is the warning.
2. **Spins** at him for 3 s at 8 m/s, slower at the end. It bends toward him by only 70 degrees a second, so he can sidestep. It bounces off walls and turns back at edges. Tongue and stomps are thrown off. A hit costs a third of his health and ends the spin.
3. **Dizzy** for 2 s, harmless. Landing on the seat, by foot or by tongue, destroys it and flings him up: his feet reach about 6 m, against about 4.5 m for a held stomp on a Clocker. No need to press jump.

All numbers are in the Inspector. Its sounds are borrowed from the Clocker and Stamper. **To judge by playing:** is it too easy to dodge, and is the fling fun or too high? It is in no level yet, because the fling could open shortcuts.

### Stapler: built to try

**Not approved yet.** `Scenes/Enemies/Stapler.tscn`, with Meshy's model (7,596 triangles, body and hinged jaw). Rules in `StaplerBrain.cs`, movement of the parts in `StaplerView.cs`. In the Enemy Yard, **behind the start and to the left as you turn round**: one alone, then two together. Checked by `StaplerRuntimeCheck.gd`.

![Crouch, hop, bite, rest](Images/stapler-hops.jpg)

1. **Crouches** when the frog is within 10 m (0.5 s). This is the warning.
2. **Hops** at him, 3 m high and up to 7 m far, one second in the air. It aims ahead of a running frog (`Lead`, halfway), so running straight on is not always enough. He can run under it. It never hops off an edge.
3. **Bites** as it lands, which costs a third of his health, stops 0.35 s and crouches again. After three hops, or after hitting him, it **rests** 1.5 s with its mouth hanging open.

A stomp always destroys it, even in the air. The tongue only holds while it is down: crouching or hopping, it bites the tongue away. Its sounds are borrowed from the Stamper. **To judge by playing:** can you tell where it will land, and are two at once fun or too much? It is in no level yet.

### Coffee Machine: built to try

**Not approved yet.** `Scenes/Enemies/CoffeeMachine.tscn`, with Meshy's model (8,500 triangles; body, arms and legs). Rules in `CoffeeMachineBrain.cs`, movement of the parts in `CoffeeMachineView.cs`. In the Enemy Yard, **behind the start and to the right as you turn round**: one alone, then one near three Clockers. Checked by `CoffeeMachineRuntimeCheck.gd`.

![Boil, run, blink, burst](Images/coffee-machine.jpg)

1. **Comes to the boil** when the frog is within 10 m (1 s): shakes, steams, throws its arms up. Until it runs, one tongue hit or stomp destroys it and nothing bursts.
2. **Runs** at him for 3 s at 8.5 m/s, blinking red faster and faster. Now it is too hot: the tongue slips off and a stomp only bounces him. It stops at edges.
3. **Bursts** when the time is up, or at once when it catches him. Within 3 m it costs a third of his health, and walls shelter him. The orange ball is as big as the burst really is.

**The burst takes other robots along,** every kind, and sets off other Coffee Machines. A new robot needs `IBlastTarget` for that; the lobster boss does not have it. Hot is orange-red, never pink, because pink means "shoot this".

**Proposed:** one that bursts by itself is not counted in `RobotTally`, as the frog did not destroy it, and it leaves no healing. Those it takes along count. Its sounds are borrowed from the Lookout and Stamper. **To judge by playing:** is 1 s enough to stop it, and is leading it into others fun? It is in no level yet.

### Desk Fan: built to try

**Not approved yet.** `Scenes/Enemies/DeskFan.tscn`, with Meshy's model (9,008 triangles; body, hub, cage, blades and legs). Rules in `DeskFanBrain.cs`, movement of the parts in `DeskFanView.cs`. In the Enemy Yard, **to the right of the start,** across a plank over the drop. Checked by `DeskFanRuntimeCheck.gd`.

![Wind up, blow, look away, droop](Images/desk-fan.jpg)

1. **Winds up** when the frog is within 11 m (0.8 s): turns to him, leans back, blades speed up.
2. **Blows** for 4.5 s, sweeping 50 degrees to either side every 3 s. The wind shoves him at up to 7 m/s, less farther away, and ends at 11 m. He runs at 10, so he can push through. Walls shelter him. It never hurts him; what he is blown off or into does.
3. **Droops** 1.5 s, open from every side.

From the front its blades throw the tongue back while they spin. From the side, behind, or while it droops, one tongue hit destroys it. A stomp always works. **With the wind at his back he jumps about 10 m instead of 7,** so a fan could also help him across a gap.

The wind is `PlayerController.Blow()`. It moves him without touching his own speed, and his tongue or a ledge holds him against it. Its sounds are borrowed from the Lookout and Stamper. **To judge by playing:** is being pushed fun or annoying, and is 7 m/s right? It is in no level yet.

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

## Ideas waiting for a pick (1 January 2027)

**Nothing here is decided.** Classic enemy patterns our robots do not cover yet, each with one bot. Names and numbers are working guesses, and no 3D models exist for the first six. Pictures and prompts are in `SourceAssets/Enemies/NAME/`.

![Six new robot ideas](Images/enemy-ideas.jpg)

None needs a wall, pit or ramp built for it. All are stiff parts that turn or slide, like the robots we have: no skeletons. Every attack costs a third of his health unless it says otherwise.

| # | Bot and its old job | Pattern | Tell, then attack | How the frog beats it | Where in the bay | Clue |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Swivel,** office chair. Always sat on | Chaser that stuns itself | Winds up backward 0.7 s, then spins at him, arms out, for about 3 s. Bounces off walls | Jump or sidestep until it is dizzy (2 s). Then a tongue hit, or land on the seat: it flings him high, then falls apart | The square (G7), school yard | Turns round three times before it settles, like a dog |
| 2 | **Ringer,** desk phone. On hold for eleven years | Lunger on a leash | Rings and shakes, then the handset shoots out 5 m, hangs slack 1 s and reels back in | Stay outside its reach, or dodge and tongue the phone while the handset is out. The handset blocks the tongue when it is home | Boarded-up row (J4), beside doors and on the wharf | Curls its cord round itself to sleep |
| 3 | **Filer,** filing cabinet. Remembers everything, nobody asks | Moves only when you look away | Tiptoes closer while off screen, stands still when seen. Close up, its drawers rattle 0.6 s and shoot out | Look at it to stop it. Jump the drawers, then tongue the eye in the open top one. Standing still, it is a step to jump from | Lights out (L2), gardens (J5) | Freezes with one foot up, like a deer |
| 4 | **Stacker,** a tower of in-trays. The work piles up | Tower that splits | Sways, then leans over and topples at him. The trays get up and scurry about | Each tongue hit knocks out one tray. Or get above it and stomp the lid: the whole tower goes at once | Party green (K7), upper town | The small trays follow the big one in a line, like ducklings |
| 5 | **Snapper,** pedal bin. Fed rubbish all day | Pop-up | Looks like a bin. The lid trembles 0.6 s, then it springs up and snaps, and sinks back | Tongue the head while it is up. Shut, the lid is a safe springy step, and nothing hurts it | Wharf (E3), between houses in the huddle | Sniffs the air before it ducks, like a mole |
| 6 | **Spiker,** receipt spike. Very proud of it | Do not stomp | Plods about like a Clocker. No rush; the spike is the danger | One tongue hit. A stomp hurts him instead | Mixed into the school bell waves (E7), so he has to look before he lands | Tucks its feet in when startled, like a hedgehog |

**Left out, already covered:** patroller and slow rusher (Clocker), ground slam (Stamper), one to bounce off in the air (Lookout), blocked front (Shutter), thrower (Sorter), swooping flyer (gull), charger that hits a wall (moose), one that calls help (rat clerk).

**Picked to greybox first: Swivel** (developer, 1 January 2027). [Built](#swivel-greybox-built). The [Stapler](#stapler-built-to-try) came next. Then the [Coffee Machine](#coffee-machine-built-to-try) and the [Desk Fan](#desk-fan-built-to-try). The rest still wait for a pick.

**To decide when one is picked:** the Spiker does the same job as the Clocker with a spiked top under "Harder versions", so keep one of the two. Filer must stay a silly sneak, never a scare.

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
