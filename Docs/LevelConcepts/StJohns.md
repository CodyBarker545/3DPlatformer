# Scouting St. John's for the frog

**First experiment — Can a player see a faster way across the inlet while taking the easy way around it?** Try this with the [Cod Hoist painting](wharf.png). These are proposals for a greybox. Zone choices, stars and story remain open.

The older [environment asset checklist](../Archive/LevelConcepts/NewfoundlandAssets.md), with Google Maps references by location, is archived.

## Five places to scout

I viewed the first two links in Google Maps. The other pins are starting points for scouting, with observations drawn from the linked local sources.

| Google Maps | What makes the place recognizable | What the frog could do |
| --- | --- | --- |
| [Quidi Vidi, by the artisan studios](https://www.google.com/maps/search/?api=1&query=Quidi+Vidi+Village+Artisan+Studios+St+Johns+NL) | Sheltered water narrows at the outlet. Boats sit low against high wharf faces. [Newfoundland and Labrador Tourism](https://www.newfoundlandlabrador.com/trip-ideas/travel-stories/picture-perfect-on-the-avalon) describes the fishing stages and slipways. | Use the slipway as a recovery ramp. Climb the wharves to get a clear shot across the boats. |
| [Signal Hill, North Head Street View](https://www.google.ca/maps/@47.5710543,-52.6803327,3a,75y,166.27h,67.59t/data=!3m6!1e1!3m4!1sghm4F34okYH_PhGftYCkYw!2e0!7i13312!8i6656) | A pale handrail dips over a grassy crest against open ocean. The [trail connects Outer Battery Road and the summit](https://parks.canada.ca/lhn-nhs/nl/signalhill/activ/ran-hik/nht). | Follow a rail over the ridge. Reveal the next shelf and a view back to the houses before asking for a jump. Keep the sea side open for the camera. |
| [Cabot Tower](https://www.google.com/maps/search/?api=1&query=Cabot+Tower+Signal+Hill+St+Johns+NL) | [Parks Canada describes its flag signalling role](https://parks.canada.ca/lhn-nhs/nl/signalhill/culture/histoire-history/tour-tower). | Show an enormous pennant from below. Wrap a climbing route around the stone tower, with pink flag pulleys on projecting platforms. Let the frog raise the flag at the top. |
| [Gower Street](https://www.google.com/maps/search/?api=1&query=Gower+Street+St+Johns+NL) | [Jellybean Row spans multiple streets](https://destinationstjohns.com/jellybean-row-and-more-colour/). Repeated house fronts and changing colours give the hill a rhythm. | In [Laundry Day](roofs.png), group roofs by colour at each turn. Give the player a flat landing before a blind descent and an alley stair back after a miss. |
| [Cape Spear](https://www.google.com/maps/search/?api=1&query=Cape+Spear+Lighthouse+National+Historic+Site+NL) | The [historic light includes the keeper's residence](https://parks.canada.ca/lhn-nhs/nl/spear/cult/pha-lig). | Contrast a windy outdoor climb with [a giant kitchen](kitchen.png) inside. Repeat the kettle silhouette in the window to hint at the detour. |

## Quidi Vidi study — The Cod Hoist

Original plan, looking down. The water is in the middle. Letters mark places to stop and aim. Heights are relative to the starting wharf. Distances are gameplay proposals independent of the map.

```
        C  net loft +3 m  ── short hops ── D  crane deck +4 m
        ↑                                  ↑             │
    timber steps                       high bow          ↓
        │                                  ↑         E  red shed +5 m
        B  split +1 m ── quick pull ── boat deck         │
        ↑                                                │
     safe hop                                      roof slide
        │                                                ↓
        A  slipway 0 m ←──── return boardwalk ─────── lower quay
```

1. **Frame the goal.** From A, look diagonally across the inlet at a red shed with an oversized cod weathervane. Put the nearer boat below the skyline. Leave the crane's pink target against pale sky. Use violet slate shadows, deep teal water and warm windows.
2. **Teach the landing.** Give A a 6 m run-up. Cross a 3 m gap to a 5 × 5 m deck at B, 1 m higher. Put a continuous catch deck 2 m below A and a ramp back. Let the player practise a pull onto B from below.
3. **Offer a choice.** Around the shore, climb two 1 m steps to C. Use two 4 m gaps with a broad intermediate landing, rising 0.5 m each time to D. Across the water, aim from B at a pink panel on a stationary boat, then pull from its raised bow to D. Start with each shot 6–7 m from the mouth, measured in 3D. Both routes meet at the same gold checkpoint.
4. **Make the shortcut legible.** From C, let players see the boat and both targets in profile. Keep D more than 12 m from B and test jump-assisted skips. Let skilled players bypass the boat if it feels good. If the boat is always ignored, move it into the first sightline and shorten the crossing before changing any physics.
5. **Finish and loop.** From D, jump a 4 m gap to E. Place a broad dry landing before the roof descent. Keep the return boardwalk visible from the lip. Catch missed boat pulls on low floating docks with a short ramp to B. Deep falls use the last checkpoint.

## Going from a painting to Godot

- **Scout by eye.** Record the place link, a silhouette, a change in elevation and a view worth revealing. Keep the sketches original. [Google's geo guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/) restrict Street View screenshots and tracing, and prohibit reconstructing models from Earth output. Use original or separately licensed textures and geometry.
- **Draw two views.** Use the plan to decide where routes reconnect. Sketch a side view through B, the bow and D to check whether the boat hides the second target. Then paint the view from the frog's shoulder. A side-on illustration can hide a bad camera angle.
- **Size for the controller.** [The Level Design Book](https://book.leveldesignbook.com/process/blockout/metrics) explains how player measurements inform space. Current defaults are [10 m/s running, 10 m/s jump and 24 m/s² gravity](../../Game/Scripts/Player/PlayerController.cs). The ideal full jump rises about 2.1 m and covers 7.8 m at speed on level ground ([cheat sheet](../LevelCheatSheet.md)). Leave room for late turns and early takeoffs. The [tongue](../../Game/Scripts/Player/TongueGrapple.cs) reaches 8.5 m. Test every solid beam as a possible alternate target.
- **Block one crossing first.** Use plain boxes for B, the boat, D and the catch docks. Start with a fixed boat, then try the existing shuttle movement only after aiming works. Give the [10 m camera arm at 70° FOV](../../Game/Scenes/Player/PlayerController.tscn) room to orbit at both ends. Check the reticle and mouth have clear shots. Compare against the tutorial level and [gauntlet](../Playground.md#tongue-gauntlet).
- **Test before dressing.** Drive the real frog through both paths, a missed pull, the return and a direct skip attempt. Watch a new player without hints. Can they point to the goal from A, spot the shortcut by C and recover without getting lost? Time both paths. The boat should save time for a clean run. If the camera hides the landing, adjust the deck or crane first.
- **Dress the proven shapes.** Reuse one wharf section, one clapboard shed, one ramp and one hoist. Paint seams and wear into the surfaces. Keep decorative netting clear of the reticle and collision. Recheck at running speed with [the project's ink and lighting treatment](../Art/Light.md).
