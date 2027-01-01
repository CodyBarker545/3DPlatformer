# Decisions

Newest first. Add an entry when a choice would be expensive to reverse or someone will ask why. Don't rewrite old entries; add a new one that replaces them.

## How the goal changed

| When | The goal |
| --- | --- |
| Before 21 December 2026 | A platformer about an ant and a Dream Bank ([archive](Archive/README.md)) |
| 21 December | A frog in Newfoundland, in place of the punk/metal theme |
| 22 December | A painted wharf where the little stuff is the level |
| 23 December | Back to how it feels: the big playground, and a lobster boss |
| 24 December | Bright, not dark. His tongue is the swing rope |
| 25 December | The look is locked: modern GameCube, with depth. The outport village is next |
| 26 and 27 December | Bring every asset up to the frog |
| 27 December | One open list of work by area, in no order. The village becomes a big bay, with land as exaggerated as the frog |

Add a line here when the goal itself changes.

## 1 January 2027: Land is shaped in Blender by code, cliffs are separate rocks

- **Cliffs are cut from a sculpt, with the detail baked** ([method](Art/CliffMethod.md)). This replaces the earlier rock kit for cliffs; the kit stays for lone rocks.
- **Docs and studio tidied** after an audit, with the developer's yes: old pages went to the archive, and the art director's job went to the artist, who now has terrain and cliffs too.
- **The village's land is rejected again:** "slightly better but still looks like shit, no formation". Detail was laid over square terraces. Claude takes over Codex's harbour study from here.
- **The harbour is a look test for the bay,** not a new level. The bay's challenges stay where they are.
- **Codex's layout stays** (harbour, winding road, six houses, two big rock masses with a low saddle). **Its cliffs are redone** as separate modeled rocks, because one stretched sheet looked like cloth.
- **Cliffs look like layered Newfoundland ledges,** tilted shelves of red stone, 20 to 30 m high. He runs on all the ground, and clear ledges lead up the cliffs; other rock is plainly wall.
- **The ground is built with code** (Python or Geometry Nodes): blended noise, terraces, erosion-style masks, distance versions, chunks that can be repeated, and headless Blender renders in a loop to look and adjust.
- **Rocks are made in Blender first,** with one or two from Meshy to compare, 100 credits at most.
- **The first review is grey land everywhere with one corner finished:** one cliff and a bit of path, painted and planted.
- **First look at the harbour cliffs: better, but not there.** They still don't look like the Blender scene or the reference photos. The target is the Iron Cove study ([picture](Images/fracture-ledge.png)) and the cliff photos in the reference library. The developer confirmed Iron Cove is the scene they meant.
- **The harbour's houses stay as they are.** They are only there to show how a level will look. The work goes into the terrain.
- **Cliff shapes: "they all look good"** ([three shapes](Images/harbour-cliff-shapes.jpg)). The developer named none, so Claude goes on with B, the headland, with its gap turned toward the road.
- **The harbour gets fully finished as the model level** for all later ones: every cliff in the liked rock, then water, light and reflections ([stages](Art/Harbour.md#the-full-scene)).
- **The harbour's ground patch is the right look** ([picture](Images/harbour-patch.jpg)): "Yes, keep going". The strip from beach to cliff gets finished in it.
- **The ground gets the same level of detail as the cliff:** dirt roads, grass, beaches and water, starting with one strip of the harbour from the beach to the cliff.
- **The look to aim for is the Ocarina of Time remake:** "not real life but it is detailed and beautiful". Believable, detailed surfaces on stylized shapes ([the target](ArtDirection.md#the-target)). The chunky, crooked shapes and the bright mood stay.
- **Two kinds of rock.** Red layered rock like Iron Cove on the sea cliffs; rounder grey-brown rock on the hills and the low shore. Change from one to the other at a gully, beach or meadow, never in the middle of a face ([research](Art/TerrainResearch.md)).

## 31 December 2026: Purple challenge coins, the sawmill in the woods, a grid on the map

- **Challenge coins, the ones of Coin dash, get their own color for now,** and later their own model, "so you know what they are and separate from regular coins". Regular coins stay gold. Purple was Claude's pick.
- **The sawmill goes into the forest at the bottom right,** as tough platforming to save an animal from the saw. This replaces the fishing boat. The animal is a beaver.
- **A new challenge, Caplin roll,** on the beach by the farm: waves roll fish up on the sand, he runs back and forth tonguing them, some are worth points and some cost points, and a buddy explains it and starts it. The numbers come with the balancing.
- **The challenges are renumbered 1 to 15,** easy to hard as far as Claude can guess, with the boss last. Old numbers in older entries: 1 street = 1, 4 bell = 2, 9 race = 4, 27 Coin dash = 5, 24 thief = 6, 25 big one = 7, 14 iceberg = 8, 15 lighthouse = 9, 22 sawmill = 10, 17 secret = 11, 18 lost things = 12, 19 all coins = 13, 26 lights out = 14, B boss = 15.
- **Next is playtesting to balance them,** and to settle what each one really is ([sheet](BayPlaytest.md)). The bay as it was "plays okay".
- **The Village, Wharf, Tutorial and Retro challenges pages are deleted** by the developer. The levels themselves stay; older versions of the pages are in Git history.
- **No text on the screen in the bay but the frame rate.** The checkpoint, the counts and the key hint are hidden there; the keys still work. A challenge's own timer and score still show.
- **Light the street goes right across town,** from the white house in C5 to J5, after playing the first one: "fun but plain, straight line, but I like the house mix up". The lamps no longer stand in a line, and each is a swing or a house wall kick from the last. Claude's own additions, to judge by playing: a fall only loses the lamps since the last tall house (set `Sections` to just 1 for all or nothing), and the squeezebox is on the teal roof at the end instead of in the square.
- **The lamps of Light the street stand where the developer put them:** "I like the way it is now". The yellow kick house is now on the other side of the street, and the shop on the harbour side of it, by the blue house. The positions are in `LIGHTS`, `POST_LEFT` and `HOUSES`; do not even them out.
- **The race goes round the beach, not through the town, and only the straight line over the water beats the ant.** The finish is a flagpole in front of the lighthouse: the flag goes up and the time stops. This settles the open question about winning by land with long jumps. **No barriers on the beach:** "he should just be fast and the way to beat him is not follow him but cut your own path. The barriers fuck with the level". Claude's own choice, to judge by playing: the start is at the end of the wharf, which makes following longer and the shortcut shorter.
- **Gameplay videos the developer hands over are kept** in `Videos/` in the project folder, outside Git because of their size.
- **The bay map has a grid,** so places can be named by square ([map](BayChallenges.md)).

## 30 December 2026: All the bay's challenges in greybox

"go greybox the rest". Built in `Bay.tscn` by scripts ([what each does](BayChallenges.md)). Four choices were Claude's, to judge by playing:

- **The lobster stands in as the bay's boss.** Which boss it is stays open.
- **The cod drags him on a lid he cannot run off.** Left and right steer. The player's own movement is untouched.
- **The secret way in is a star under the arch** that pulls him in by the tongue, like a launch star.
- **The sawmill is a first try,** because the developer is still thinking about it.

## 29 December 2026: Playtest answers, and where the bay goes next

The developer played and answered the playtest list. **All of it is planning:** "None of this is to add right now." The bay part was built in greybox on the 30th ([challenges](BayChallenges.md)).

- **The start moves to a corner of the bay.** "the starting zone, being in the middle of the map, is wrong". Like Bob-omb Battlefield, or the first Sunshine level with its hill and slide at the start of every star.
- **Not a slide** (second round, same day): "i do not actual mean a slide but entrance point". He walks in from an opening near town.
- **The challenges,** "not in any order for now just my ideas": all coins and five lost things in every level, a school bell that starts waves of enemies, the light poles with two house kicks, a race from the farm that only the water route wins, the boss twice (shabby early, hard last), something in the sawmill, a massive iceberg with a slide under the sea, and a huge broken lighthouse that goes in and out. [All of them](BayChallenges.md).
- **The boss room goes in the opposite corner, not on a wharf:** "a construction-y zone where ... the actual environment's kind of like broken".
- **The town is still too small:** "I feel like there's more to do". The house groups "feel kind of grouped a little weird" and get rethought.
- **Salt water hurts him.** "we can act like it's lava for the frog because it's salt water versus a freshwater frog". He jumps back out and loses a third, which "is fine". He goes back to a checkpoint only when all three are gone.
- **Harder platforming, in a curve:** early challenges very easy, later ones harder. "I still want it to be kind of hard game", because the tongue can grab almost anything.
- **The village is the level that counts.** "The wharf level, we don't need to worry about that anymore because the village is really like our big seller."
- **Cliffs are modeled, not textured:** the detail of the way to Death Mountain in the Ocarina of Time remake, with grass like Hyrule Field and the elf village.
- **The tongue length stays 8.5 m.** The two old courses that need 12 m are not worth worrying about.
- **"The little stuff is the level" is dropped** as an idea to test: "Get rid of that."
- **Liked:** crossing the water, coins out over the water, the swing ("Everything feels good now"), the new light and sea, the camera, health lost for falling in.
- **Not good enough yet:** frame rate, sounds ("very basic"), the hooks, number of robots, the lobster fight (harder, more moves).

## 29 December 2026: Only the first level is Newfoundland, and an ant races him in every level

- **"Only this first level is newfie inspired."** Later levels get their own themes in the same style. The frog himself stays as he is.
- **The race rival is an ant** who works for the company, "that we race in each level". Not a Newfoundland character. This is a new role for him, not a return of the old ant hero.
- **In for the bay:** hook the big one, Stop, thief! over the rooftops, and Lights out. The first visit to the construction zone is sneaking past; for the last challenge "the company sends the boss because you broke in".
- **The secret level** is reached with the tongue up under the sea arch: "a cool galaxy sunshine themed simple platforming but challenging".
- **Liked, not settled:** the sawmill. **Turned down:** waking a band, too close to the five lost things.
- **No early boss** (later the same day). The boss comes once, at the end. This replaces "shabby early, hard last" below.
- **Coin dash is in:** a timed trail of coins on "a route through the level that way the player gets to see the whole level". **Moving day is out:** "too hard to animate all that". Prefer challenges that need little new animation.
- **The squeezebox is a placeholder:** "that was place holder and will be for now". The big collectible gets a new design later; keep using the squeezebox until then, and make no more finished art or music for it.
- What each one is: [Bay challenges](BayChallenges.md).

## 29 December 2026: One art order, tested in the village

From a review of the docs. The developer was shown the two choices and said "Fix the docs".

- **The village is where the finished look is tested** until the bay has been played. This settles "no art before the bay" against the light and sea work in the village.
- **"Squeezebox" is the word for the big collectible,** in place of "star".
- **One ordered art list,** in the [roadmap](Roadmap.md#art-order). The lists in other pages are gone.

## 29 December 2026: Light and atmosphere come next, and phones do not matter

From an art review the developer passed on: "update need art md files for this". The aim: "a beautiful summer afternoon in Newfoundland".

- **Light before more assets.** Order: light, sea, movement and weather, matching cliffs, plant color, signs of life between the houses. [The plan](Art/AtmosphereBayLevel.md).
- **Mobile gaming is not a goal:** "I do not care about mobile gaming for this one". A computer with a graphics card like the developer's GTX 1660 Ti is what we build for.
- **The game moves to Forward+** from Godot's lighter "Mobile" renderer. After seeing the pictures the developer asked to combine Forward+ with the new sun and haze. With savings it runs in about 11 ms, and the developer said to put it in. It waits for a playtest.

## 28 December 2026: The terrain becomes part of the artwork

From an art review the developer passed on: "update the art so we know what we have to do".

- **Eight ground surfaces, real shape of 10 to 40 cm, better blending, Newfoundland cliffs, more plants and stronger far light.** All on one page: [Terrain](Art/Terrain.md).
- **Routes stay as they are.** Run-ups, landings and ledges stay level.
- **Terrain3D gets tested** for meadow and hills. Cliffs come from the rock kit. The choice follows the test.
- **Codex's grass and flowers are liked,** the [ridge sample](Images/ridge-coast.jpg): "i like ... what codex has done with grass and flowers". Build the rest of the land from there.
- **Rocks get some vegetation:** "also cover rocks with some vegatiain".
- **Cliffs come later:** "the general cliffs need work which we will do later".

## 28 December 2026: Every village house comes up to the art direction

The developer: "fixing houses, they need to match our art direction and fix the issues with roofs and tearing", then "all houses need to be updated and match the art direction we are going to".

- **This lifts the stop of 26 December** on touching the houses. What was turned down then still counts: the same house brought up, not a new one built from boards.
- **Codex has the red house and the store.** Claude agents have the other 15. Each is shown old beside new before it goes in the game.
- **Picked, "Yes, all three":** the tall blue house ([picture](Images/house-tall-review.jpg)), the white one ([picture](Images/house-white-review.jpg)) and the long yellow one ([picture](Images/house-halves-review.jpg)). Same shape and colors, every board rebuilt clean at the raw model's sizes, a real roof, warm worn trim, calm windows. The yellow one's shaded roof still gets a small correction.
- **Picked, "Yes, use it":** the small orange house on the rooftop run ([picture](Images/house-orange-review.jpg)).
- **Picked, "Yes, all 11":** teal shed, orange, blue, long teal and big yellow ([picture](Images/houses-route-review.jpg)), purple house ([picture](Images/house-porch-review.jpg)), church ([picture](Images/house-church-review.jpg)), teal shore shed ([picture](Images/house-shed-teal-review.jpg)), red fishing stage ([picture](Images/house-stage-review.jpg)), small yellow ([picture](Images/house-yellow-small-review.jpg)) and long red ([picture](Images/house-red-long-review.jpg)). On the last two the solid end walls moved back up to 70 cm, to where they are drawn; before, he hit air there.
- **Windows no longer glow by day** on any of the 15.
- **Seen in the game:** "i like the houses".

## 27 December 2026: The ledge climb is a frog kick and a flip

Asked for by the developer over three previews: "what would a frog do", "more of a kick and he flips around up", then "the kick needs to be slower and more impactful and the flip quick".

- **He never pulls himself up with his arms.** Tuck, squash, one big kick, a quick somersault over the edge.
- **The climb takes 0.625 s, up from 0.4,** to give the kick its weight. If it feels slow in play, shorten the squash first and keep the kick.
- **It flows into the run** (28 December, after the first playtest: "slight lock out window and makes it feel clunky"). Holding a direction, he comes out of the flip already running, at full speed after 0.52 s instead of 0.82. Played and approved: "Feels good".

## 27 December 2026: Push the land further

From Codex's second review, confirmed by the developer: "Yes, all eight" (documents).

- **The land gets the same exaggeration as the frog and props:** separate chunky rocks, thick turf, bent spruces, hills with their own outline ([what it means](ArtDirection.md#push-the-land-further)). The modern GameCube look stays.
- **Cliffs come from a [rock kit](Art/PropRecipe.md#the-rock-kit),** no longer from a script that bends one long wall. We tried that several times and it reached its limit.
- **The bay first.** This replaces "Polish one stretch of the outport" below, because the bay replaces that layout.
- **Limits:** what he jumps on keeps its size, exaggeration is tested side by side first, and houses wait for the developer.

## 27 December 2026 — Coastal grass trial

The developer enabled SimpleGrassTextured. Use its wind and custom meshes for the [village banks](Art/VillageArt.md). Keep the existing ground survey, flower materials and distance meshes elsewhere. The trial is waiting for a playtest.

## 27 December 2026 — Polish one stretch of the outport

The developer liked the [art review and plan](Art/FrogStandard.md#the-plan) and asked for terrain work. Keep the modern GameCube look and the frog. Use the lobster pot, fish box and fishing boat as references. Work on the red house slope, wharf and shoreline together before more batches of props. The palette, layout changes and approval of the finished stretch remain open.

## 27 December 2026: Fewer docs, and a roadmap without an order

- **The roadmap is a list of work by area:** sound, level design, art, enemies and bosses, and more. "Now we're not going to set it to like this has to be done this has to be done. It's just things that we need to be done."
- **One asset doc.** `AssetCredits` stays, because it records sources and licences. What still needs making is in the [roadmap](Roadmap.md).
- **The long playtest list is gone.** The developer deleted it; the roadmap keeps ten lines at most. Older results are in Git.
- **The look research is archived,** since the look is locked.
- **Picked from the roadmap:** the lobster model goes into the fight (this replaces "Not yet"), the missing sound effects, and his moves playing a tune.
- **The village:** the developer will explain how the level should look before more of it is built.

## 27 December 2026: The village becomes a U-shaped bay, with 9 squeezeboxes

- **The shape:** beach round a U, houses above it, the wharf on one side, the lighthouse on the other, an iceberg out in the water, and the water full of things to jump on ([map](BayChallenges.md)). "Yes, that's it". It replaces the layout built in greybox.
- **At least 8 squeezeboxes a level, plus one for all the flies.** This replaces five for the village. Every level has a set to collect across it, a secret door to a hard challenge room with simple platforms in space, a race against a character, and classics such as fights and getting to a place.
- **The tongue comes first:** "The whole point of the game is the tongue". Challenges are fun, hard, feel good and are rewarding.
- **Levels were too small** for how fast he moves. After the first greybox the bay and beach were right, but the town needed more ground: it is now 284 m wide.
- **A coin replaces the small fly.** The firefly drawings were turned down. The coin belongs to the company and stays the same in every level, as other levels are not Newfoundland. On it is the company's own money sign, "4" of four: soft curves on top, hard corners below. Turned down: a company face, a cog, a necktie, a frog print, a lily pad, a fly, a brass nut, a pay ticket, a half heart, a barred person and a power switch.
- **More than 9 squeezeboxes:** "9 is small for modern game". About 15 plus the flies; the ideas were listed. The developer took the five suggested first: light the street, the hill slide, the race, the secret door to space and five lost things. After they were built: "remove slide and challege, that will be iceberg you get to top and go inside and do slide course". The hill slide is gone; the slide is now in an ice cave inside the iceberg.
- **Houses stand in groups with a reason,** not in a row. **Swings are fewer and farther apart,** on the light poles. Lighting them all without touching the ground is a challenge.
- **Effects are in the wharf and village, without outlines:** "Remove the edge" ([with and without](Images/effects-in-levels.jpg)). It matches the locked look.

## 27 December 2026: Asset makers, and Meshy sea rocks

- **One agent takes an asset the whole way,** from Meshy picture to 3D to a cleaned, retextured model in the game, in Claude and Codex: [asset maker](Studio/asset-maker.md). The developer wants the result to look like professional, human-made models.
- **Sea rocks come from Meshy:** all three on [the sheet](Images/searock-concepts.jpg), 9 credits and 105 for the 3D. More rocks are then made from these in Blender.
- **Sea arch:** the Tickle Cove sea arch was drawn ([three designs](Images/seaarch-concepts.jpg)), then parked: "nm work on assets we have". No 3D made, no design picked.
- **The brick chimney is in:** "Yes, use it" ([old and new](Images/chimney-review.jpg), [in the game](Images/chimney-in-game.jpg)).
- **The new fishing boat is in:** "Yes, use it", 27 December ([old and new](Images/boat-review.jpg), [in the game](Images/boat-in-game.jpg)). The village's moored boat and two skiffs are the same model.
- **The direction is right:** "i like where we are going so i approve all changes so far", 27 December, about the pieces in the game that day. How they play is still on the [playtest list](Roadmap.md#to-play).
- **The new pulley hook is in:** "Yes, use it", 27 December ([old and new](Images/pulley-review.jpg)). All three hooks are now remade.
- **Eleven more pieces are in:** "Yes, all eleven", 27 December: raft, rail cart, rail track, plank swing, cracked crate, dory, woodpile, killick, jigger, round root cellar and leaning sea stack ([prop yard](Images/yard-eleven.jpg), [village and hooks](Images/village-eleven.jpg)). The cellar door went from red to blue, so that his sweater stands out.
- **Mattress and cable spool are in:** "Yes, both" ([mattress](Images/mattress-review.jpg), [spool](Images/spool-review.jpg), [in the game](Images/mattress-spool-in-game.jpg)). The mattress is the first piece made the new way.

## 26 December 2026: Salt tubs and tire are in

The developer saw both old beside new and said "Yes, both": the salt tubs in the wharf ([old and new](Images/salt-tub-review.jpg)) and the tire ([old and new](Images/tire-review.jpg)). [In the game](Images/tire-tub-in-game.jpg).

- The tubs are deeper blue than other slick things. Whether they still read as slippery is for a playtest.

## 26 December 2026: Third batch in, remade houses turned down

The developer saw six pieces old beside new and said: "everything but houses are good. I do not like the way the new houses look".

- **In:** the pallet ([picture](Images/white-house-pallet-review.jpg)), the fish box ([picture](Images/fish-box-review.jpg)), the net trampoline ([picture](Images/trampoline-review.jpg)) and the Stamper with violet ink ([picture](Images/stamper-review.jpg)).
- **Turned down:** the board-built white house and tall house ([picture](Images/tall-house-review.jpg)). Then the purple one, picked earlier the same day, was taken out again too: "Yes, put it back". The older Meshy houses stay. Remake no more houses until the developer says what they want from them.
- **No ink line on the Clocker, Lookout and Stamper.** `StyleSwitcherCheck` now tests that they have none; it used to test that robots kept one.

## 26 December 2026: Second batch of remade pieces is in

The developer saw them old beside new and said "Yes, all four": the purple house in the lighter paint ([picture](Images/purple-house-review.jpg)), the cargo platform with teal and red boards and the mooring post ([picture](Images/platform-post-review.jpg)), and the Lookout in worn enamel without an ink line ([picture](Images/lookout-review.jpg)). The Clocker's rust chips lost their pale rim at the same time.

- **Why the colored boards:** the first platform was mostly grey and sank into the wharf. What he uses has to stand out.
- **Rough iron exists now** (`rough_iron` in `CarvedProp.gdshader`), first worn by the mooring post. The old anchor still stays.

## 26 December 2026: The first props after the pot

The developer saw six first tries, old beside new ([picture](Images/first-props-review.jpg)), and said: "keep the old anchor all others are good for now".

- **In:** the crooked barrel, crate and wheelbarrow, and the Clocker's worn enamel with an amber eye and no ink line.
- **The old anchor stays.** Its heavy, rough iron is the measure for iron.
- **Fence and washing line in, sea rock turned down** ([picture](Images/fence-washing-rock-review.jpg)): "like fence and clothe line not rocks maybe we should use rock add on?"
- **Pulley hook:** the old one is still in. The advice given with the picture was to keep it, so ask before swapping it.

## 26 December 2026: The crooked lobster pot is the example for the other props

The first remake was turned down: "before was way better". The second was made from the developer's photos of real pots ("try to get a crooked 3d stylized lobster pot out of the one we have"). On it: "i kinda like it we lose some of the worn wood feeling"; after the wood was worn in, "start the agents". So other props are remade the same way: keep what names the real thing, exaggerate it, make it crooked, and let bare wood look old. Each agent shows one prop first. [Prop recipe](Art/PropRecipe.md).

## 25 December 2026: Codex's ground, Claude's props, one village scene

The developer compared both: "i like codex dirt add that and the way you are setting up the props all in the main village scene and remove the others". Codex's turf, dirt and layered sandstone are the ground everywhere in the village. `Village.tscn` is the only village scene; the two test scenes are gone.

## 25 December 2026: The next level is an outport village

The developer chose it over growing the wharf, an iceberg bay or a fish plant. Open from the start, five squeezeboxes, the lighthouse as the landmark (first striped, then "Keep it white" after the greybox, so its shiny metal clearly refuses his tongue), on its own rocky island with a rope bridge and challenges outside and inside the tower, a beach and a wharf, the whole place modeled on Open Hall, Bonavista Bay, with colorful houses, a rooftop tongue chain as the big moment, and the company hardly there yet. On choosing goals: "i like the approach of mario 64... the level select is more of a hint of where the goal is". Goals should mix "sliding, flying, jumping, dodgeing, arcade or other mini games", and may change the level where one needs it.

## 25 December 2026: The look is modern GameCube, with depth

The developer: "it is the flatness of everything. like the boards have no depth or texture to them... i know i said gamecube but i think i want if gamecube were modern. Not AAA graphics". Galaxy and Odyssey are named for their depth, not their style. Their answers:

- **Boards:** chunky and carved, with rounded, worn edges.
- **Light:** soft and round. The two-step light goes.
- **Materials:** clearly different from each other.
- **Paint:** carved in, no brush strokes.
- **Must stay:** very crooked shapes. Painted chipped color, bright strong color and the outline were not picked.
- **Outline:** none; a soft rim of light instead, on the robots too.
- **Feeling in five seconds:** "I want to jump on it".
- **Color:** "i want to try a but c could be something to". So rich but calmer first, with a natural version beside it. **The final choice is open.**

This replaces "the game now is the look" and the 1.0 outline, both from earlier the same day. Existing levels keep their look until a test corner is approved.

## 25 December 2026: Robots carry a little light

The robots went nearly black in shade. Asked, the developer said "Yes, brighten them". Their own paint stays; the teal Cartoon robots stay a test.

## 25 December 2026: No ink on scenery

The developer: "the main game right now all objects outline is too intense, i like the direction of no ink at all but have 1.0 outline for frog and enemies." So objects and buildings have no outline. This replaces the 22 and 23 December choice of ink on scenery.

## 25 December 2026: The game now is the look

After playing the other looks, the developer: "the game now is still the best... we have stylized 3d and we will use shaders but this directions are not working for me." Offered "Cartoon, detailed" the same day (the game's textures under Cartoon's light), the developer chose again: "Keep the game now". So the wharf's own look is the [art direction](ArtDirection.md), and later art work improves it instead of replacing it. Cartoon, Painted comic, the comic looks and cel shading are not directions any more.

The developer first asked for the other looks and their code to be removed, then chose to see the four surfaces first and update the docs now. So nothing is removed yet.

## 25 December 2026: The new red shed's shape is good

The developer, on the [rebuilt red shed](Images/red-shed-shape.jpg): "Good shape". So its size, boards, frames and lean stay. Its paint waits for the pick between four surfaces. Whether other buildings are rebuilt this way is still open.

## 24 December 2026: Hooks, houses, cellars, lighthouse and icebergs picked

From [six Meshy sheets](Images/pieces-concepts.jpg): all three hooks (jigger, pulley, killick), all three saltbox houses, the round and the stepped root cellar, the striped lighthouse, and the arch and slide icebergs. Which places become levels is still open.

## 24 December 2026: His tongue slips off company metal

The one wall that refuses the tongue is shiny, pale metal the evil company bolts over the old walls, in every level. The developer: "yes like the evil metal idea". It gives the white test shape a reason and hints at the story. Slime and ice were the other ideas. The rule that dry-looking walls must hold still stands.

## 24 December 2026: Outline 1

The developer set the ink outline on the frog, robots, orca girl and squeezebox to 1, down from 2. With the camera at 10 m he is smaller, so the old line looked heavier on him. `GameLine` in `StyleSwitcher.cs` must match `pixels` in `Ink.gdshader`.

## 24 December 2026: Camera at 10 m

The developer played with the camera at 10 m and liked it, so it replaces 7. He fills 11% of the screen's height, smaller than in any Super Mario 64 view we measured (14 to 24%), which suits big open levels but makes his face and animations harder to read.

## 24 December 2026: One tongue shot in the air

Decided by the developer after five minutes in the big playground: firing at a wall over and over climbed it, so the tongue was too easy to spam. One shot each time he is in the air, earned back by a wall kick, a swing or an enemy, to reward the shot and the timing of the jump. Landing and grabbing a ledge also give it back, as in the 21 December proposal.

## 24 December 2026: Close swings let the tongue out

The developer likes the big playground and how it is all connected, with many ways to come at a challenge. Swinging is fun for a first try, but the tongue was short when he shot from close to a pole; he asked for the longest tongue or a way to control it. Tried 5.5 to 8.5 m: at 8.5 he hits the far platforms and the courses break, so it lets out to 6.5 m by itself. Controlling it by hand is kept for later, if this is not enough.

## 24 December 2026: The crosshair stays plain

Tried a crosshair that changed color and shape for sticks, enemy and out of reach. Dropped: the changes were distracting. Players should learn the tongue's range instead.

## 24 December 2026: Full jump every time, camera at 7 m

The developer chose both. A tap of jump now gives the full height; `JumpCutMultiplier` in F1 brings the small hop back. The camera stands 7 m behind the frog instead of 5 (`Distance` in F1); 6.5 was tried first.

## 24 December 2026: Jump off enemies

The developer: jump when near an enemy and he bounces as high as a jump; do not, and it is a short bounce. Built with a little forgiveness on both sides of the landing. The high bounce stays at the 3 m it had when jump was held, because the courses are built around it. The middle Lookout of the wharf's chain stays out.

## 24 December 2026: The lobster is about 16 m tall

Chosen by the developer after seeing the 3D model. It replaces "10 to 12 m". Bigger is scarier and makes his tail wide enough to run on.

## 24 December 2026: The dark look is dropped

The developer: the dark look was the wrong direction, he "just didn't feel it". He does feel it a bit in the robots, even though they are cute too. So the world is bright, and only the robots and the lobster boss keep an eerie touch. This replaces "dark, inked, stormy look" in every page, and the darker wharf of 23 December as a goal. The current pick stays: regular sky, regular water, very crooked, ink outline on the characters.

## 24 December 2026: His tongue is the rope

Swinging is "more like Samus grapple beam": the tongue sticks to a spot overhead and he swings on it. There are no ropes to grab. He first showed two Donkey Kong clips, which still guide the timing: the swing keeps going by itself and the player times when to let go. Details in [GameDesign](GameDesign.md), "Swing hooks".

## 23 December 2026: Back to feel, the big playground

Answered by the developer. The [roadmap](Roadmap.md) is rewritten around it.

- **Next goal:** a big, cool playground area with all the moves and a bunch of platforming challenges, where we work things out. The challenge levels really helped.
- It has the debug menu and an **enemy spawn menu**.
- **Swinging must be in:** like Donkey Kong, but he grabs things with his tongue instead of jumping onto a rope. **Healing** gets done too.
- **How we pick work:** follow the fun.
- He has played all the challenge and retro levels. He likes the first four effects; they will need improving.

## 23 December 2026: First boss, a chrome lobster mech

Answered by the developer. This moves one boss up from "Not now" in the Roadmap, as a greybox fight first.

- **Animal:** a lobster, and **he is the machine.** He was a lobster, so the machine is a giant lobster. It has taken him over; it is not armor he wears or an upgrade. Only small remains of him show.
- **Look:** huge and polished **mirror silver**, unlike the dull little robots.
- **Picked: the walking factory** (middle of sheet 3): chrome lobster machine with smokestacks, cranes, a giant rubber stamp on a hook and many spiked legs. He must be a **massive terror robot**, the kind that makes you ask why anyone would build it. He stays in the middle of the arena, 10 to 12 m tall. This is a second exception to the no-scares tone, for this boss only: awe at first sight, still no gore, and he still acts like a fed-up manager.
- **How to win:** bait a big attack so he gets stuck, zip in with the tongue, stomp. Three times, harder each time.
- **Attacks:** claw slam that gets stuck, floor sweep, tail snap, thrown lobster pots.
- **Arena:** platforms that change each round.
- **Attitude:** an overworked manager.
- **Last round:** he loses a claw, and it crawls around on its own.

**He is a crane machine, and partly a platform (developer, 23 December 2026).** Inspired by the port cranes in St. John's harbour. The cranes belong in his design and in the fight, and the frog can climb on him. Real place as a look reference only: no company names, colors or logos.

**The crane drawing was too friendly (developer, 23 December 2026):** go all in on the factory, and bring back the eerie "what is that, and why is this even a thing" feeling. Climbing on him and the cranes stay.

**Final pick (23 December 2026): the cathedral.** A haunted iron factory of tall windows and smokestacks riding on a living lobster, with claws hanging from crane arms. This replaces the walking factory picked from sheet 3, and its dark iron replaces "mirror silver" unless the developer asks for the chrome back.

**First playtest (23 December 2026):** the developer said it was fun, liked the concept, found it far too easy, and asked for the 3D model.

Details and what is still open: [Boss: the lobster](BossLobster.md).

## 23 December 2026: No colored landing edges, and he panics as he falls

Asked for by the developer:

- **No straw or gold rim on landing spots.** The developer could not tell what it was. This replaces "pale straw" below.
- **Thinner ink on lids.**
- **Barrels are modeled in Blender,** not by Meshy.
- **A normal fall, then more panic the further the frog drops.** Panic from 6 m to 18 m is our starting guess, to be judged in play.
- **Crooked, but not leaning walls.** Buildings and props stay bent; the wheelhouse wall was too much and is now close to upright.
- **A lid should look like the box it sits on.**

## 23 December 2026: Regular sky, regular water, crooked wharf

Picked by the developer in the art menu, after trying every look side by side:

- **The look the game already has:** painted surfaces with ink lines, on scenery too.
- **A regular blue sky and regular water** in place of the painted green storm.
- **Very crooked buildings and props.** Tops and floors he lands on never move.
- **Outline 2** on the frog and robots, the size it already was.

This replaces "storm just passed" for the wharf. It is in the real level, not only the test. Whether other zones get it is open.

## 23 December 2026: Darker wharf

Decided by the developer:

- **The wharf is darker:** less fog, deep violet shade, stronger color. Measured against similar games it was too pale for a dark, inked look. See the [report](Archive/Look/LookReport.md#our-biggest-gap-the-wharf-is-not-dark).
- **The painted fish box replaces the old one.**

The final art style is still open: [Art plan](Art/FrogStandard.md).

## 22 December 2026: Life circle and collectibles

Decided by the developer:

- **"Star" and "coin" are only working names.** Each can be any object worth collecting.
- **The small one leads players toward objectives without telling them.**
- **Health on screen is one simple circle.** Each hit takes away a third, and losing all of it is a defeat.

## 22 December 2026: Painted look on the wharf

Decided by the developer:

- **The shed is the stepped one,** the middle of three Meshy drawings (9 credits, then 35 for the model).
- **Walls that look dry must hold the tongue.** Only pale, wet-looking things refuse it.
- **The skip from the second buoy to the shed's low roof stays,** as a trick for good players.
- **No bright gold on landing edges.** They are pale straw now, still to be judged in play.
- **The painted look tried on the red shed goes on the rest of the wharf.** Not approved as finished until he plays it.
- **House boards run level and lap,** like old Newfoundland clapboard, not upright.

## 22 December 2026: Wharf props and first playtest

Decided by the developer:

- **The boat is the red one,** design 1. All 16 wharf props were made in 3D with Meshy (560 credits).
- **The row of round mooring posts is gone** from the wharf. He didn't like that path.
- **A jump off something moving keeps its speed,** and a held ledge takes the frog along.
- **A little aim help near enemies,** "not too much": the shot bends onto an enemy up to 5 degrees off the reticle. `AimHelp` on the tongue, also in the F1 menu.

Chosen while building, easy to change: the hoist waits for him; a kick off a still wall ends the ride's speed.

## 22 December 2026: Sound effects start now

The developer asked for sound effects in the game, matched to the animations. This replaces "sound waits for milestone 7" for effects; music is still to come. The first set is synthesized by script and can be replaced by recordings file for file.

## 22 December 2026: The first level, and zipping to enemies

Decided by the developer:

- **The tongue pulls the frog to an enemy, and he can jump off it.** This gives the bounce for chaining enemies, and replaces the older rule that the tongue only hits them. Stomping also kills.
- **The wharf is the first level:** boot, boxes, pots, boat, wet tubs, buoys, hoist, star under the wooden cod. Greybox first.
- **Falling in the water returns him to the checkpoint for now.** Water gets coded later.
- **Wharf weather: the storm has just passed.**
- **Real places are only a reference for the look.** The level has to be fun to play first.
- **Meshy draws the wharf props, the developer picks, then Meshy makes them in 3D.**
- **Stapler: left design. Desk Fan: middle. Coffee Machine: left.** Models only; the developer comes up with their gameplay.

Chosen while building, easy to change: he bounces off by himself on arrival, and holding or tapping jump on the way in bounces him higher.

## 22 December 2026: After the first playtest

Decided by the developer:

- **Wall kicks commit him away from the wall,** like the long jump. Left and right are easy; going back is hard. One wall can't be climbed by kicking.
- **The run becomes a bounding hop-run:** springy strides with air between steps, upright but clearly a frog.
- **The main idle is tapping along to a tune.** Extras: a step dance, playing the spoons, and playing an ugly stick.
- **The sweater becomes one joined garment** with a few big sculpted folds.
- **The company turns animal people into robots,** and the player finds out gradually: stronger robots show more of the animal. Beaten robots blow up, and the ending asks how many the player destroyed. They can never be saved. This replaces the idea of a company taking the edge off music. The frog keeps his Newfoundland music and dances.
- **The "never creepy" rule now allows an eerie robot look and this dark turn in the story.** Acting and moment-to-moment play stay funny and energetic.
- **Minions are robots and animals, and the animals boss the robots.** Weak ones come in groups with trickier ones mixed in, and return later in harder versions. Stomping hurts weak ones. See [Enemies](Enemies.md).
- **The tongue reaches 8.5 m,** about 5.7 body lengths. It was 12 m, then 7 m, and the developer set it to 8.5 m on 22 December 2026.
- **The small collectible is a glowing fly and the big one is a squeezebox (button accordion) they light up.** The first build used a lantern, and the developer changed it the same day. He picked a black and gold accordion with gold scrollwork, after turning down three cartoon squeezeboxes: he wanted a real instrument. When he wakes one, he will play his ugly stick along with it to a short jingle (later work). Flies lead players without telling them, as small hints: three pointing at a platform, one where you turn, none where the way is plain. A line of them all the way to the end was built and rejected. They replace "coin" and "star", which were only working names.
- **Meshy makes the Clocker,** from the middle design on the second concept sheet. Plain shapes are only for testing.
- **Robots are the company's pointless little office objects, played as corporate slaves:** overworked, loyal and badly treated. The developer comes up with the gameplay for the new ones.
- **The Stamper is the right design on his sheet.** He smacks the ground so hard that his legs whip up flat and his feet dangle, then he drops back down. The smack sends out a shock wave to jump over.
- **The frog's hands get finger bones** so he can grip things.
- **The Lookout is the left design on his sheet:** the droopy hat-brim lamp with one sleepy eye, one bent propeller and a dangling plug. Meshy makes him in 3D.

Still open: how jumping and aiming share a gamepad.

## 22 December 2026: Art direction and how the studio runs

Decided by the developer:

- **A wharf corner replaces the puppet theater** as the art test.
- **Ink lines on key things only:** the frog, enemies and edges he can land on.
- **Light and weather change by zone.**
- **Props are chunky and slightly bent.**
- **Claude Code does most of the work; Codex is mainly for concept images.**
- **The orchestrator asks at key points:** design choices, credits, commits and playtests.
- **Only the developer calls something finished, after playing it.**
- **The orchestrator offers to commit after each checked job** and waits for a yes.

## 22 December 2026: The little stuff is the level

From the developer, as a direction to try:

- **Platform on the small things in a place,** such as fish boxes, boats, tools and lobster pots on a wharf. The place itself is the setting.

Still open: the scale of objects next to the frog, and whether the wharf is the first zone.

## 22 December 2026: Music builds up as you play well

Decided by the developer:

- **The band joins in.** One looping tune, split into parts. More instruments join as the frog moves faster and chains tongue moves, and drop out when he slows down. This is option A in the [sound plan](SoundPlan.md).

- **Sound work waits.** No effects or music are made for now; it stays at milestone 7 in the [roadmap](Roadmap.md).

Not decided: original or traditional tunes, and whether tongue hits also add musical licks.

## 22 December 2026: The hand-built frog is rejected

Decided by the developer:

- **`FrogGameCube` is not used.** The hat and sweater lost their feel and he no longer felt like the same character.
- **Meshy makes the game's 3D models.** Blender is for cleanup, fitting, rigging, baking and simple pieces. Ask the developer before spending credits.
- **The frog's hat is his original hat, rebuilt at higher detail in Blender,** with an anchor badge. Meshy's two hat pictures missed its shape.
- **Generate the new frog with Meshy,** true to the original `FrogHero`, which also came from Meshy.
- **Give him real frog skin:** ridges, wrinkles and a wet, glossy finish, sculpted and baked in Blender. Normal and roughness maps are now allowed on him.

Still wanted: separate clothes, a real mouth and jaw, up to about 8,000 triangles.

## 21 December 2026: Newfoundland replaces punk/metal

Decided by the developer:

- **The Newfoundland direction covers the whole game,** not only the frog. Punk and metal are dropped as a theme because they were hard to design for. This replaces "punk/metal details" in the studio setup entry.

Still true: GameCube shapes, ink accents, the stormy palette, and a fun tone. Specific places, enemies and music are proposals until the developer picks them.

## 21 December 2026: The Newfoundland frog

Decided by the developer:

- **The hero is the Newfoundland frog,** with the yellow hat and red sweater. The punk frog is no longer used. This replaces "Two frog designs continue side by side".
- **Raise him to late-GameCube detail,** with clothes separate from the body and a real mouth and jaw that hides the tongue.

The punk frog's files stay on disk. Nothing was deleted.

## 21 December 2026: Tone

Decided by the developer:

- **The dark look is only a look.** The game is not scary or creepy. This replaces any earlier wording about an eerie game.

Leading story idea: an evil corporation is trying to take the edge away from music.

## 21 December 2026: Tongue shots and stars

Decided by the developer:

- **Every star rewards beating a challenge:** an enemy, a secret, a platforming section and so on.
- **Hitting an enemy in the air gives the tongue shot back,** so hits can be chained.

Leading choice, to confirm in greybox: one tongue shot per time in the air, given back by a wall kick. It stops spamming.

## 21 December 2026: Health, defeat and overworld

Decided by the developer:

- **Three hits, with ways to regain health.** The classic, simple choice.
- **A hit is followed by about 1.5 seconds of safety.**
- **Falling out of the level costs one hit.** Check in playtests that this isn't too harsh on the tongue courses, which hang over a void.
- **Defeat returns the frog to a checkpoint.** Health refills, nearby enemies reset and stars are kept. No lives and no game over.
- **Try two ways to heal:** a pickup, and drops from defeated enemies.
- **A simple overworld where entering or using something loads a level,** like Mario 64's paintings or Sunshine's statues. What the entrances look like is still open.
- **Two frog designs continue side by side.** The one that works best stays.

## 21 December 2026: Studio setup

Decided by the developer:

- **The ant and Dream Bank story are dropped.** Start fresh with the frog; the premise is decided later.
- **Tongue first, no double jump.**
- **The tongue pulls the frog to walls and objects but strikes enemies.** Hits damage small enemies and stun big ones. Add walls it cannot attach to, and swing hooks for rope play.
- **Stars open new places, as in Mario.** Details settle as the story develops. Upgrades and shops depend on how the game feels.
- **Themed zones in one eerie style.** The puppet theater was an example of the art direction, not the setting.
- **Blend the two art references:** GameCube shapes and painted surfaces with the concepts' ink accents, palette and punk/metal details.
- **All mechanics in greybox before a polished level.**
- **Sound has not started.** Ignore the recordings in `SourceAssets/Music`.
- **Part-time, using free tools** and the $20 Claude and Codex plans.
- **Split Claude and Codex by strength and token cost,** based on research. See [Workflow](Archive/Workflow.md).

Chosen during setup, easy to change:

- Shared instructions live in `AGENTS.md`, which Codex reads directly and `CLAUDE.md` imports.
- Role knowledge lives in `Docs/Studio/`, so both tools learn from the same files.
- Engine checks run in fixed-step mode by default. Results matched real time, and the full run fell from 128 to 21 seconds.
