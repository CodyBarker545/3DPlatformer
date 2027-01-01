# Bay challenges

What each squeezebox in the bay is, and how the player beats it. Numbered from the easy ones to the boss, a guess until they are balanced on the [playtest sheet](BayPlaytest.md). The numbers are the ones on the map below. **All of them are built in greybox.** The developer played the bay on 31 December 2026: "plays okay", and the balance needs work. Caplin roll is newer than that. A driven frog has done the moves of the new ones, except three: the boss fight in the bay, collecting all the coins on foot, and Coin dash after its first stretch. The iceberg, lighthouse, secret level and lost things are the older versions, in new places where needed.

- **Yours** came from the developer, or were picked by them, on 29 December 2026. Details they did not give are marked *suggested*.
- **Suggested** and **left over** are Claude's. None of those is picked.
- Salt water costs a third of his health everywhere, and he leaps back out ([rule](GameDesign.md#decided)).

**Name a place by its square:** a letter from the left and a number from the top, such as J9. One square is 34 m.

![The bay from above](Images/bay-plan.png)

## Yours

### 1. Light the street

**What:** light all 13 lamps from the white house in C5 to the teal house in J5 without touching the ground.
**How to beat it:** the lamps wind through the town. Swing from one to the next. Where the wire stops there is a tall house: tongue to its wall, wall kick off it and catch the next lamp. The four tall houses are purple, yellow, teal and red. From the last lamp, swing onto the teal roof, where the squeezebox turns up.
**Rules:** every lamp he swings on lights up. Touching the ground or a roof puts them out, but only back to the last tall house he kicked off. The first lamp after each house can be reached from the ground, so he carries on from there. Missing costs no health.
**Built** on 31 December to replace the seven lamps in a straight line. The developer lit all 13 on the third try; both misses were at the purple house, which was then moved. They then placed lamps 3 to 9 and the yellow and teal houses themselves, lit all 13 in one go and like it. Some gaps are 20 m: swing back and forth first to build up speed.

### 2. School bell

**What:** someone by the school says, more or less, "Yeah, go on, hit the bell." It rings, and robots attack the yard in waves.
**How to beat it:** ring the bell with the tongue, then beat every wave.
**Built** with three waves: Clockers to stomp, then Lookouts in the air to chain, then both with a Stamper. If he loses all his health, the bell waits to be rung again. Nobody stands there to tell him yet, only a sign.

### 3. Caplin roll

**What:** on the beach by the farm (B3 and C3), waves roll caplin up on the sand, now here, now there. A buddy tells the rules and starts it.
**How to beat it:** run back and forth along the beach and tongue the fish before the water takes them back. Reach the number of points before the time is up.
**Built.** Tap the buddy with the tongue to start. 35 points in 60 s: a silver caplin is +1, a golden one +3, a spiny red sculpin -2. A board beside him shows the fish and what they are worth. A pale swell out on the water shows where the next wave lands; the fish lie there for about 3 s. The points never go under 0.
**Claude's picks, to judge by playing:** the points, the sculpin as the bad one, and starting with a tongue tap, since there is no talk button.
**The buddy** is a puffin in a yellow hat, made of simple shapes. Who he is, is open.

### 4. Race to the lighthouse

**What:** race the ant, an animal who works for the company, from the end of the wharf to the flagpole in front of the lighthouse. He runs back to the beach in D4, round the U on the sand and over the sea arch, never through the town. **He is the rival in every level.**
**How to beat it:** do not follow. Cut your own path: jump off the end of the wharf and go straight over the water on the stones. Get there first and the flag goes up and the clock stops.
**The numbers, built:** the ant takes 17.4 s and runs 17 m/s, just faster than the frog's best long jumps, so following him never works. The driven frog takes 16.1 s over the water with plain jumps, and 17.9 s after him with nothing but long jumps. No barriers on the beach: his speed alone does it. Not played yet.
**The ant** is made of blocks. The one from the earlier game is in `SourceAssets/Characters/` and could stand in; check how he looks beside the frog, and where he came from, first.

### 5. Coin dash

**What:** hit a switch near the start, and a trail of coins appears along a loop through the whole level. **The point is that the player gets to see all of it** (developer).
**How to beat it:** follow the coins and grab them all before the time runs out.
**Built.** The route is 961 m. Church and school, upper town, party green, gardens, past the fence of the construction zone, over the sea arch, across the water to the wharf, the farm, then over the huddle's roofs to the square. The iceberg and the sawmill are seen from the way, not visited.
**The time:** about 90 s at a plain run, and more with the climbs and the water. Measure it in greybox.
That is long to lose at the end, so the coins show one stretch at a time, and each finished stretch adds seconds and saves his place. Running out costs no health; step on the pad to try again. These coins are purple for now, with their own model later, and separate from the ones in All the coins (13).
**Cheap:** a timer and the coins we have. No animation.

### 6. Stop, thief!

**What:** a gull steals someone's hat, and the chase goes up over the rooftops. **That is the point of it: getting the player onto the roofs after something.**
**How to beat it:** follow the gull from roof to roof: jump, tongue to the eaves, swing over the street. It stops to laugh, and flies on when he gets close. Get near enough and snatch the hat with the tongue.
*Suggested:* three snatches, each stretch harder. It uses the route of the old rooftop run idea, so the two become one.
**Built.** It waits on the house on stilts, in a pink hat. Yellow, red (snatch), blue, small orange, white (snatch), plum, and back to the stilts (snatch). It laughs for 7 s once he is close, then goes back to the start of that stretch. So does losing the trail on the ground for 5 s.

### 7. Hook the big one

**What:** he tongues a giant cod off the wharf, and it takes off across the bay with him behind it like a water-skier.
**How to beat it:** hold on until the cod is worn out. Steer left and right round rocks and ice, and jump boats and floats. Hitting something costs a third of his health; losing it all lets the cod go.
*Suggested:* the cod gets faster three times, and the last stretch goes through the sea arch.
**Built.** He stands on a fish box lid at the end of the wharf and tongues the fin. 316 m, about 35 s: down the bay, up past the iceberg, round behind the lighthouse and home through the arch. Left and right steer, six buoys to go round, six logs to jump. It gets faster twice. He cannot run off the lid. Three hits and it gets away; standing still loses.

### 8. The iceberg

**What:** climb a massive iceberg, find the hidden way in at the top, and slide down through it, under the sea. It should be a wild thing to look at: clear ice, with the deep water and its lights all round him.
**How to beat it:** pull from ledge to ledge to the top, drop into the hole, then steer: bends, gaps to jump, and rings to catch over the widest ones. The squeezebox waits at the bottom.
**This joins two old ones,** the climb and the slide. Each still has its own squeezebox.
**Built today** as an iceberg climb and a 737 m slide. The iceberg should be bigger, the slide needs more to do, and the underwater view is new.

### 9. The big broken lighthouse

**What:** a huge lighthouse that cannot simply be climbed from outside. A broken stair winds round it, with odd things hanging off the wall.
**How to beat it:** go in and out, higher each time.

1. Outside: tongue to the broken steps and swing round the tower to a way in.
2. Inside: a challenge that lets him out higher up.
3. Outside again: longer gaps, further round.
4. Inside again: a harder room, which leads to the top.
5. At the top: light the lamp and take the squeezebox.

**For the builder:** plain wall must refuse the tongue, or he climbs straight up. It has to look slick or be company metal, never a dry wall that slips for no reason.
**Built today** as a smaller lighthouse with gears and windows inside. Reuse what fits.

### 10. Sawmill: save the beaver

**What:** deep in the woods, bottom right (J9 to L10 on the map), a beaver sits on a log that a belt carries toward the big blade. From the developer: hard platforming in the forest, to save the animal from the saw. The stages are *suggested*.
**How to beat it:** get to the pink lever and hit it with the tongue before the beaver reaches the blade. The beaver on its belt is the clock, and he sees it all the way.
**Built.** 60 s. Out over three stumps and up a belt with a log rolling down it; past a small saw onto a moving deck; back over two big saws on three rings; up a wall with the tongue to the lever. A fall costs one health and puts him back at the last of four stops, while the clock runs on. When the time is up the belt starts over; the beaver never touches the blade. It is made of blocks until it gets a model.

### 11. Secret door to space

**What:** a secret level. The way in is hidden up under the sea arch. Inside is a bright space room in the spirit of Mario Galaxy and the Sunshine secret levels: simple shapes, hard jumps.
**How to beat it:** stand under the arch, look up and tongue to the way in. Then cross in one go: jumps, rings, a moving ring and a wall for the tongue. No checkpoints.
**Built.** The way in is a blue star hanging under the arch, too high to jump to. Hop to the rock beside the leg of the arch, jump, and tongue the star. The room still needs its look.

### 12. Five lost things

**What:** five lost things are hidden around the level. Every level has this one; what is lost changes. In the bay they are red mitts for now.
**How to beat it:** look behind, on top of and under places. At least one can only be reached with the tongue. The squeezebox appears when the fifth is found.
**Built** with five mitts, in new places.

### 13. All the coins

**What:** collect every coin in the level. Every level has this one.
**How to beat it:** explore. Coins point at routes and secrets, and some hang over open water: jump out, grab the coin, then tongue to a platform before he falls in.
**Built.** 50 gold coins. The squeezebox turns up in the square with the last one. Coin dash's coins are purple and do not count.

### 14. Lights out

**What:** the first visit to the construction zone. The company has it guarded, and he sneaks through.
**How to beat it:** keep out of the searchlights. Move from cover to cover, swing over the beams on crane hooks, and reach the squeezebox in the site office.
**What it sets up:** he broke in, so for the last challenge the company sends the boss.
*Suggested:* being seen brings robots, not an instant fail, so a fast player can fight a way out. Cheerful sneaking, never scary.
**Built.** Six circles of light, blocks to hide behind or stand on, and two crane hooks over the middle. Up on something or in the air, no light sees him. Being seen brings two Clockers, four at most. Reaching the office puts the lights out.

### 15. The boss, for real

**What:** the last and hardest challenge. He broke into the construction zone (14), so the company sends the boss.
**How to beat it:** dodge, wait for his weak spot to open, shoot the pink and stomp, while the ground breaks up. There is no early version to learn from, so his first round has to teach the fight.
*Suggested:* it opens after Lights out and a number of other squeezeboxes. **Open:** whether this is the [lobster](BossLobster.md) or a new boss.
**Built with the lobster standing in,** as he is in his own arena: same moves, same grey boxes. He turns up as soon as Lights out is done; no other squeezeboxes are asked for. The blocks he smashes are the ones to hide behind in Lights out.

## Suggested, no answer yet

### Over the broken bridges

**What:** cross from the lighthouse to the boss side over what is left of a bridge.
**How to beat it:** pieces drop soon after he lands, so keep moving. Swing from crane hooks where nothing is left to stand on.
**Also useful:** once crossed, it could stay as a shortcut to the boss.

## Left over: keep or drop

| Name                                                | What it is                                                                                                | How to beat it                                                                                              | My advice                                         |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| Return to sender                              | Stampers stamp on the gardens while four lost parcels lie among them                                      | Jump their shock rings and snatch all four parcels with the tongue                                          | Keep as a spare. It is the only one about dodging |
| Floaters                                     | A line of net floats on the water, each sinking a second after he lands                                   | Tongue to the next before it goes under                                                                     | Drop, or put it on the race's water route         |
| Catch the boats (interseting from developer) | Three boats circle the bay (can circle and time jumps out past the iceberg to island or buoy with reward) | Ride all three without touching rock, shore or water: tongue to the mast as each goes by (can expand later) | Keep as a spare: boats that only circle are cheap |
| Long way down                                | A leap from the top of the lighthouse to the iceberg                                                      | Fall through five rings on the way                                                                          | Drop, or make it the fun way down after the lighthouse        |

## Count

Fifteen are in, counting the boss, so the aim of about 15 is met. That is 16 squeezeboxes, as the iceberg has two. The broken bridges and the left-overs are spares; the developer finds Catch the boats interesting.

## Still to decide

- Whether the broken bridges are in.
- Who tells him to ring the bell.
- Which boss it is.
- Who the buddy on the caplin beach is.
