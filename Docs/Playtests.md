# Playtests

Only the developer can move something out of **Waiting**. Agents add to it, and never mark anything approved.

## Waiting

| Added | Try | Look for |
| --- | --- | --- |
| 24 Dec | **The sweater swings to match the hat:** any level ([before and after](Images/frog-sweater-motion.jpg)). Turn hard while running, fall a long way and land, shoot, get pulled to a wall, dash, somersault, swing on a hook. `SweaterSwing` is on the `TongueBodyPose` node in the player scene: try 0, 1 and 1.5 | Do hat and sweater feel like one costume? Is it heavy wool, or jelly? Can you see it from the normal camera, or should it be stronger? Does the puffed-up hem in a long fall look funny or like a tutu? Is the run calm enough? |
| 24 Dec | **The cartoon look, a test:** open `Game/Scenes/Levels/StyleTest.tscn`, press F6, then **F2**. Under Look pick **Cartoon**, close with F2 and play; pick **The game now** to flip back ([before and after](Images/cartoon-look.jpg)) | Is it closer to the cartoons you sent, or does it miss the ink? Easier on your eyes after ten minutes? Do you always see where to land, now that boxes and floor have no lines? Frog too bright? Do the mint robots look funny and a bit eerie, or too cute? Do you like the warm horizon? |
| 24 Dec | **New level pieces:** `PieceYard.tscn` ([pictures](Images/pieces-built.jpg), [sizes](LevelPieces.md#built-pieces)). Swing on the jigger, pulley and killick, shoot the company metal and the old boards, climb the lighthouse, run up the teal roof and down the ice slide | Do you see at once that the metal will not hold you? Do all three hooks read as "swing here"? Are the houses and icebergs the right size to play on? Does the camera behave on the lighthouse stairs, in the cellar and under the red house? Should ice refuse the tongue too? |
| 24 Dec | **The hat has a life of its own:** any level ([before and after](Images/frog-hat-motion.jpg)). Fire in all directions, run and turn hard, jump, fall a long way, dash, somersault, swing. `HatFloppy` is on the `TongueBodyPose` node in the player scene: try 0, 1 and 1.5 | Does it feel like floppy rubber on a strap? Is it funny, or busy after ten minutes? Is it too high off his head in a normal jump? Is the run lively enough from behind? Does it ever hide what you aim at? |
| 24 Dec | **The tongue shot kicks like a cannon:** any level ([before and after](Images/frog-recoil.jpg)). Fire standing, running, jumping and falling; level, up, down and to the side; at a wall, a robot, a ring and at nothing. `ShotRecoil` is on the `TongueBodyPose` node in the player scene: try 0, 1 and 1.5 | Do you feel the kick on the ground and in the air? Is it funny, or tiring after many shots? Is the ground one different enough from the air one? Does it ever make aiming the next shot harder? |
| 24 Dec | **The starting sizes in the [cheat sheet](LevelCheatSheet.md#what-to-build):** build a few jumps at Easy, Normal and Hard | Do the three columns feel like their names? The limits are measured, these are a starting guess |
| 24 Dec | **No more cream patches on the sweater:** swing, get pulled to a wall, hang from a ledge, run ([before and after](Images/frog-armpit.jpg)) | Is it red wool everywhere now? Do you miss the pale edge on the sweater, or does he still stand out against dark places? The tint is `SweaterEdgeTint` on the Player node |
| 24 Dec | **He fights his own tongue:** Swings in the big playground, then hang on one ring for 20 s. Pull yourself to walls near and far, up, down, and along the floor ([before and after](Images/frog-pull.jpg)). `SwingFrenzy`, `PullFrenzy` and `WallSplat` are on the `TongueBodyPose` node in the player scene, not in F1 | Is it funny, or too much after ten minutes? Does a pull read as "whoa, stop" from behind, even a short one? Does he look uncomfortable but not hurt? Do the stretchy arms look right when he grabs his tongue? Can you still judge where he will land? |
| 24 Dec | **Smooth hat and chin strap:** any level ([before and after](Images/frog-hat.jpg)). Run, fire up and forward, swing, fall a long way, stand still for the idles | Is it still his hat, only better made? Does the strap look right from behind and when the hat flies back? Is the cord too thin at the normal camera distance? Do the loose ends look lively or fussy? |
| 24 Dec | **One tongue shot in the air:** the wall in the Yard, the Tower and the Swings of the big playground | Is climbing by shot, kick, shot fun? Do you ever feel robbed of a shot you earned? Do the hat hop and the pop tell you it is empty? Try AirShots at 2 in F1 to compare |
| 24 Dec | **Swing moves and the tongue shot:** Swings in the big playground, or `SwingYard.tscn` ([pictures](Images/frog-swing.jpg)). Then fire up and forward while standing, running and in the air | Does he feel like a loose weight on the tongue? Is the catch a fun jolt or a twitch? Is the leap big and happy? Does the tongue now come from his mouth, and is the hat flipping back funny, or too busy when you fire a lot? |
| 24 Dec | **Swing sounds:** Swings in the big playground, or `SwingYard.tscn`. Or just play `SourceAssets/Audio/swing_demo.wav`. Nobody has heard them yet | Eyes closed, can you tell a ring catch from a wall? Does the chain sound like a little tune? Hang for a minute: does the air or creak wear on you, or is it too faint? Is the leap's boing big enough? Can you hear the stretch at all? |
| 24 Dec | **Swinging from close by:** Swings in the big playground, or `SwingYard.tscn`. The tongue now lets out to 6.5 m and the drop gives speed | Pole to pole, does every swing feel big enough? Does the drop feel good or like falling? Do you miss controlling the length yourself? |
| 24 Dec | **The big playground:** `BigPlayground.tscn` ([pictures](Images/big-playground.jpg), [what is in it](BigPlayground.md#beats)). Seven areas, seven squeezeboxes, any order. R goes back to the last gold pad | Which area do you want to do again, and which felt like work? Do you always see where to go? Can you find the next ring as they go round the Tower? Does the camera cope inside the trunk? Are the waits in Works dull? |
| 24 Dec | **Lobster boss model,** 16 m tall: open `LobsterPreview.tscn` and press F6 ([picture](Images/boss-lobster-model.jpg)). Keys 1, 2, 3 play idle, claw slam, tail snap; drag to turn. Not in the fight yet | Does he look right that big? Is the iron too dark, the shell the right red? Do the slam and snap feel heavy? |
| 24 Dec | **Healing and the F4 menu:** the big playground once it is built ([picture](Images/playground-menu.jpg)). F4, then switch "Pickups on" and "Robots drop health" one at a time. G spawns the last robot again | Which way of healing is more fun, or both? Do drops come too often (1 in 4, and always by the fourth robot)? Does a jar flying to you feel good or too easy? Did you see the blink in time? Does the circle filling catch your eye? Is anything missing from the menu? |
| 24 Dec | **Frame rate counter,** bottom right in every level, F3 hides it. The target is 60 | Where do you see yellow or red? Is it in the way? |
| 24 Dec | **Full jump on every press, and the camera 10 m back:** any level | Do you miss a small hop anywhere, such as low steps or under roofs? Is the frog still big enough, and is the loft comfortable? F1: `JumpCutMultiplier`, `Distance` |
| 24 Dec | **Tongue swing:** `SwingYard.tscn` ([pictures](Images/tongue-swing.jpg)). Click once on a pink ring, Space lets go. F1, "Tongue Swing": SwingGravity, SwingRestAngle, SwingReleaseLift | Does it grab at once? Is the swing too slow or too fast? Do you know when to let go? Is the leap far enough, or too far? Can you find and hit the next ring in the row? Does the tongue get in your view on the far side? Does he look right hanging by his mouth? |
| 24 Dec | **Jumping off robots:** Enemy Yard and the wharf. Press Space as you land on one, then land on one without it | Does your press always count? Is the high one the right height (3 m; a normal jump is 2 m)? Is the short one too small to chain from? |
| 24 Dec | **Orca girl:** `WharfLevel.tscn`, go into the loft | Does she still feel like your character, above all the eyes? Do you see the wave as you walk in? Right place, and is the bubble easy to read? Keep her third small flipper? |
| 24 Dec | **New camera:** `WharfLevel.tscn` ([before and after](Images/camera-before-after.jpg)). Look up from the dock, run round the anchor and past the squeezebox, fall in the water from each checkpoint. F1 has EaseOut and FadeRadius | Does it still jump or pump anywhere? Does the drift back out feel calm or slow? Is the clear hole in flags and nets easy on your eyes? After a fall, are you facing the right way? |
| 23 Dec | **Lobster boss, harder version:** `BossArena.tscn`. He now answers each hit, mixes attacks from round 2 and leads his aim if you keep running | Hard but fair? When you got hit, did you know why? Do you see the floor marks behind crates and under his claw? Is the fight long enough? Does the camera get lost in him? |
| 23 Dec | Fullscreen: F11 or Alt+Enter in any level, also when started from Godot | Does it open on the right screen, and is it smooth? |
| 23 Dec | Dust, tongue splat and hit stars: `StyleTest.tscn`, F2, "Effects" on and off ([picture](Images/effects-first-four.jpg)) | Do the puffs help you tell a hop from a big drop? Too many puffs on a long run? Is the dark burst clear when you get hurt? Do you miss them when they are off? |
| 23 Dec | Cel shading: `StyleTest.tscn`, F2, the two "Cel shaded" looks ([picture](Images/cel-shaded.jpg)) | Run the whole deck in each. Which is easier on your eyes? Does clean feel too plain next to the painted boat? Try each with "Clear and sunny" water. |
| 23 Dec | Sunny water: run `StyleTest.tscn`, F2, water "Clear and sunny" ([picture](Images/sunny-water.jpg)) | Better than the regular water? Too bright or too tropical for Newfoundland? Are the light lines easy on your eyes? Can you see the sandy floor well enough, and does it tempt you to jump in? |
| 23 Dec | Wharf: lids matched to the boxes, straighter wheelhouse, new tin roof and shade on the big shed ([before and after](Images/shed-before-after.jpg)) | Do lid and box look like one thing? Too much teal? Is the wheelhouse straight enough? Does the shed now sit with the boat? Is the tin busy on your eyes when you run up it? Boot, anchor, cod, pots and buoys got their baked shade back too: better or worse? |
| 23 Dec | Fall a long way: off the shed loft or the cod sign. `PanicFrom` and `PanicFull` are on the Player node | Does the calm fall look natural? Does panic start too early or too late, and is it funny? Does an ordinary jump ever trigger it? |
| 23 Dec | Wharf: thinner lid ink, no straw edges, new barrels, calmer porch and hoist boards | Is the line thin enough? Do you still know where to land on the shed? Do the barrels fit the boat, and does standing on one look right? |
| 23 Dec | Style round 3: run `StyleTest.tscn`, F2 opens the art menu | On "Painted, outlined characters": do you ever lose the frog? Is his red calm enough? Is his line too thick? How crooked is right, and does anything bent make a jump harder to judge? Painted or regular sky, and painted or regular water? **Picked:** the game now, regular sky and water, very crooked, outline 2. |
| 23 Dec | The pick in the real level: run `WharfLevel.tscn` from start to squeezebox | Does anything bent make a jump harder to judge? Do you bump into air beside crate feet? Is the bright sea easy on the eyes? Do the frog and the pink tags still stand out? Do the new worn lids match the deck, and can you still tell them from it? |
| 23 Dec | The wharf repainted like the fish box: baked shadows, worn edges, calmer lids | Do the boxes fit with the boat and shed? Are the lids still clearly something to stand on, now they are less orange? Comfortable on your eyes while running? |
| 23 Dec | The Stamper on the boat's hatch: stand on the deck beside it as he slams | The ring now hits you there too. Fair, and can you jump it from the lower deck? |
| 23 Dec | The wharf floor in hand-painted separate boards | **Stop at once if it bothers your eyes.** The first version did; boards now run along the wharf, are close in brightness, and puddles no longer flash. Does it look like the art now? Grey enough, or too brown? Too busy while running? Do shadows, puddles and pads still stand out? Any shimmer in the distance? Do his feet look planted at the edges? |
| 23 Dec | Getting hit, in the Enemy Yard: he flashes and blinks, and the Clocker or Stamper that got him shows off | Do you know at once that you were hit, and when you can be hit again? Is the blink too slow or annoying? Is the showing off funny, and long enough to hit back? |
| 22 Dec | **Sound, first set**, sound on: run, jump, land, long jump, slide, skid, flip, dash, wall kick, ledge | Does anything feel late, harsh or tiring after ten minutes? Are the footsteps in step and quiet enough? |
| 22 Dec | Sound: tongue at a wall, at nothing, at a slick wall, at an enemy | With eyes closed, can you tell stick, miss, slip and zip apart? Is the pull creak pleasant? |
| 22 Dec | Sound: the robots in the Enemy Yard | Cheerful, not scary? Does each sound different before you see him? Is the propeller hum annoying with a line of Lookouts? Too loud or quiet with distance? |
| 22 Dec | Sound: stand still for the ugly stick and step dance | Do thumps, clacks and taps land on the movements? |
| 22 Dec | Sound: the wharf's flies, checkpoints, water and wind | Is the harbour noticeable without being a hiss? Does the fly chain climb nicely? |
| 22 Dec | Wet skin | Wet enough, or too much? Is it still him from the normal camera? |
| 22 Dec | Lookouts in the Enemy Yard, left of the start: shoot three in one jump | Is there time to hit all three? Does the fright read as funny, and the stare as watching you? |
| 22 Dec | The second line of Lookouts: bounce across 19 m | Can you steer onto each one? Is 5 m apart right? |
| 22 Dec | **Wharf level, start to star** (`WharfLevel.tscn`) | Where is it fun, flat, too easy or unfair? Did you ever not know where to go? Does he feel the right size? |
| 22 Dec | Wharf: robot chain over the water, gaps in the flume | Worth trying again after a miss? Too hard? |
| 22 Dec | Wharf with its props | Can you still tell what to stand on? Does the squeeze past the wheelhouse feel tight or annoying? Are the splash, gulls and mist right? |
| 22 Dec | Jumping off the hoist and the swinging buoy; hanging from a moving ledge | Does the kept speed feel natural? Any jump that now overshoots? |
| 22 Dec | Aim help near enemies (`AimHelp`, F1 menu, 5 degrees) | Is it a small help, or does it take over? Does it ever pick the wrong robot? |
| 22 Dec | The whole wharf in the painted look, with lapped clapboard on the houses | Closer to the painting? Does ink on scenery compete with the frog, most of all in front of the red shed? Do the pale tubs, flume and buoys read as slippery? Are the deck lines too busy while running? |
| 22 Dec | Nets, ropes, torn flags and puddles on the wharf | Does anything look climbable or swingable that is not? Do you try to stand on a rope? Do puddles look slippery? Does anything block the camera at the start? |
| 22 Dec | Ink lines on the frog and robots, ink and worn gold on edges | Are the lines too thick or thin? Are jumps easier to judge? Does gold always feel like "land here"? Are the dark robots easy enough to spot in the shade? |
| 22 Dec | Glowing windows and lanterns, and the pale edge on the frog | Do the windows draw you to the shed? Does the edge help you see him, or look like an outline you do not want? Do yellow windows get mistaken for flies? |
| 22 Dec | Wharf repainted to match the concept: sky, cliffs, water, spray | Is this the painting? Are the cliffs too purple or too busy behind the platforms? Do the white patches read as waves? |
| 22 Dec | Shoot an enemy, zip to him and bounce off | Does it feel good? Should he bounce by himself, or wait for you to press jump? High enough? |
| 22 Dec | Stapler, Desk Fan and Coffee Machine models, left of the start in the Enemy Yard | Do they match your picks? |
| 22 Dec | Robot Run, the Stamper wall (first real play, from a recording) | He got stuck for 40 s. The sign never says to hold Space or push forward, a second Space at the wall kicks him away, and forward must be held within about 0.27 s of the bounce. Clearer sign and a lower wall? |
| 22 Dec | Life circle and three hits | Do you notice losing a third? Is losing one for a fall in the water too harsh? Is the tumble before the checkpoint too long or short (`DefeatTime`)? |
| 22 Dec | The stepped shed, sticky dry walls, paler landing edges | Does the hoist still line up with the loft door? Does any wall still refuse the tongue when it looks dry? Do the pale legs, buoys and tubs read as slippery? Can you still see where to land? |
| 22 Dec | Concept sheet for the Shutter | Which design? |
| 22 Dec | Stampers in the Enemy Yard, right of the start | Is the smack and leg dangle funny enough? Is there time to jump the wave and hit him? Is it fair that the raised stamp blocks hits? |
| 22 Dec | Lookout and Stamper models up close | Do they match the pictures you picked? |
| 22 Dec | Stand still 8 s for the ugly stick, and 8 s more for the dance | Does the playing feel like the video? Do his hands look like they grip? |
| 22 Dec | Landing while running, and starting to run mid-landing | Does it flow into the run? The blend is `RunningLandingBlend` in the F1 menu |
| 22 Dec | Freeze after a tongue pull to a moving wall (Challenge 5, the sliding sign) | Fixed: he let go about a second late. Does he ever still stick? Note where if so |
| 22 Dec | Stamper hit area now follows his body when he bows over the stamp | Do stomps and shots land where they look like they should? |
| 22 Dec | Tongue at 8.5 m | Right length? Found any new shortcut? Tutorial beats 7 and 9 have higher targets now |
| 22 Dec | Glowing flies and the squeezebox | Now small groups instead of a line: do they send you the right way without a sign? Anywhere you were lost, or a group you did not need? Is snapping them up with the tongue fun? |
| 22 Dec | **Prop yard** (`Scenes/Levels/PropYard.tscn`, F6): all 15 platform objects | Are the sizes right next to him? Is walking the dory fun or slippery? Can you kick up between the chimneys, and between the woodpiles? Do the cargo platform, raft, rail cart and swing feel good to ride? |
| 22 Dec | The squeezebox itself (end of any challenge, or the wharf loft) | Is it worth reaching? Does waking it feel good? Can you see it from far off? Is it the right size next to him? |
| 22 Dec | Tutorial rebuilt for the shorter tongue | Does "jump, then shoot" make sense in beat 7? Are the hard routes in 7, 8 and 9 fair, now one kick and a shot? |
| 22 Dec | The Clocker, now with his Meshy model | Is the fright funny and clear? Is the rush the right speed? Can you tell stomp from bump? |
| 22 Dec | Stomp bounce, tapped and with jump held | Good height? Easy to chain? |
| 22 Dec | Joined sweater | Does it read as one garment? Are the folds strong enough? |
| 22 Dec | Hop-run | Bouncy enough, or too much? Can you still aim the tongue while running? |
| 22 Dec | Tapping idle | Does the raised hand get repetitive? |
| 22 Dec | Wall kick, then hold back toward the wall | Locked in enough? He can still stop in the air |
| 22 Dec | Slide up a ramp and long jump | Is the launch too high on steep ramps? |
| 22 Dec | Stand with a wall right behind you and look up | He now vanishes when the camera is under 1 m away. Too sudden? |
| 22 Dec | Hang from a ledge | Do the sleeves and collar look right? |
| 22 Dec | Faces during moves, with the camera in front of him | Only the idle faces have been seen so far |
| 21 Dec | Tutorial level | Where did you get lost or bored? |
| 21 Dec | Tongue length, from the F1 menu | Which length feels best? |
| 22 Dec | **Challenge 1, Stepping Stones** (`Scenes/Levels/Challenges/`, F6; see [ChallengeCourses](ChallengeCourses.md)) | Easy enough for a first go? Does "short, short, long" feel like a rhythm? Which side of the split did you take? |
| 22 Dec | Challenge 2, Skipping Stone | Did you work out that holding Shift chains the long jumps? Is it fast fun, or out of control on the slopes? |
| 22 Dec | Challenge 3, All Change | Are the waits too long after a miss? Does the lift's throw make sense? Is there time to read each hurdle? |
| 22 Dec | Challenge 4, Robot Run | Is leading a Clocker to the wall clear and funny? Can you steer the lamp stairs? Is the wait for the Stamper fair? |
| 22 Dec | Challenge 5, Corkscrew | Is there time to turn and aim after each kick? Does the camera behave inside the tower? |
| 22 Dec | Challenge 6, The Whole Kettle | Hard but fair? Is a ring hit on the small pads, which usually means a fall too, too harsh? Is the last flight worth the climb? |
| 22 Dec | **Retro 1, Whomp's Fortress** (`Scenes/Levels/Challenges/`, F6; see [RetroChallenges](RetroChallenges.md)) | Do the pushing blocks have a beat you can run to? Do you see that they become stairs? |
| 22 Dec | **Retro 2, Ricco Harbor** | Do the arrows and gear lead you? Does the dive off the crane feel good, and do you find the lift after a fall? |
| 22 Dec | **Retro 3, Click Clock Wood** | Is rounding the trunk a nice surprise each time? Can you aim at the next tree in time? Does the camera behave in the tunnel? |
| 22 Dec | **Retro 4, Pinna Park** | Is it clear when to change wheels, and that the last wheel throws you? Any dull riding? |
| 22 Dec | **Retro 5, Hillside Cave** | Does each shape explain itself? Are the rollers and turning bars fun or annoying? |
| 22 Dec | **Retro 6, Tick Tock Clock** | Hard but fair, or too much? Are the waits for the hands and turning plates too long? |

## Results

Write what happened, not just a verdict. A changed rule also goes in [Decisions](Decisions.md).

| Date | What | Who played | What happened | Verdict |
| --- | --- | --- | --- | --- |
| 22 Dec | Slide into long jump | Developer | "Feels good and looks amazing", but glitchy going up slopes | Keep; fix slopes |
| 22 Dec | Jump | Developer | Feels good. Worry: holding jump while aiming on a gamepad | Keep; gamepad plan later |
| 22 Dec | Run | Developer | A little off, generic | Change to a bounding hop-run |
| 22 Dec | Idle | Developer | Very weak, little movement | Change to tapping along to a tune, with extras |
| 22 Dec | Wall kick | Developer | Can drift back and scale one wall forever | Change: hard to steer back, easy left and right |
| 22 Dec | Sweater | Developer | Sleeves and collar better, but it doesn't look like one garment, and folds don't show | Change: join it, then sculpt folds |
| 22 Dec | Faces | Developer | Look good in idle; others not noticed | Keep idle; others still to check |
| 22 Dec | Tongue length | Developer | 12 m feels too far. Try 0.5 to 3 body lengths | Trying lengths |
| 22 Dec | Tongue length, second try | Developer | Set to 7 in the F1 menu (about 4.7 body lengths); feels close to right | Leaning to 7 m; settle it by playing against enemies |
| 22 Dec | Tongue length in the Enemy Yard | Developer | "7 m is right" | Settled: 7 m |
| 22 Dec | Clocker with his Meshy model | Developer | "good job on the enemy super cool" | Explosion sound and effects later |
| 22 Dec | Landing | Developer | Needs to turn into running as he gets moving | Built; waiting for a try |
| 22 Dec | Clocker's look | Developer | Plain shapes don't look good | Have Meshy make the model |
| 22 Dec | Camera | Seen in the recordings | Looking up puts the camera inside his head | Fix |
| 22 Dec | Challenge levels | Developer | "Levels are good, nice quick and I like the concepts, some really cool platforming in there" | Keep this length and style. He named no single level, so the questions above stay open |
