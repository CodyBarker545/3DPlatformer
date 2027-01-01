# Bay playtest sheet

For balancing the [bay's challenges](BayChallenges.md) one at a time. In `Bay.tscn` press F4 and pick the number under "Go to". Write under **You**, or just say it in chat: too easy, right or too hard, and whether the idea itself is right.

"Driver" is the test frog. He knows the way and hardly misses, so a player needs clearly more time than he takes.

| # | Challenge | Numbers now | Driver | You | Tune it in |
| --- | --- | --- | --- | --- | --- |
| 1 | Light the street | 13 lamps, 4 house kicks, no clock; a fall goes back to the last tall house | One go | 31 Dec, with 7 lamps: fun but plain, a straight line; likes the houses mixed in; make it longer. 13 lamps: lit on the third try, both misses at the purple house: "the first house needs a reposition". Then placed lamps 3 to 9 and two houses themselves and lit all 13 in one go: "I like the way it is now" | `LIGHTS`, `KICKS`, `Sections` in `StreetLights.cs` |
| 2 | School bell | 3 waves: 3, 4 and 4 robots | Beats it | | `BellWaves.cs`, `school()` |
| 3 | Caplin roll | 35 points in 60 s; +1, +3, -2; a wave of 5 every 3.5 s | 32 s | | `CaplinRun.cs`, `CAPLIN`, `caplin()` |
| 4 | Race to the lighthouse | The ant takes 17.4 s round the beach | 16.1 s straight over the water, 17.9 s after him with long jumps | 31 Dec: the ant should be faster, go round the beach and not the town, and only the straight line over the water should win; a flagpole is the finish. Then: no barriers on the beach, he is just fast and you cut your own path. Rebuilt, not played | `RaceRival.cs`, `RACE`, `RACE_SECONDS` |
| 5 | Coin dash | 111 coins in 7 timed stretches; the first gives 20 s | 15.7 s for the first; the rest not driven | | `CoinDash.cs`, `DASH`, `dash()` |
| 6 | Stop, thief! | 3 snatches, the gull waits 7 s | Beats it | | `GullChase.cs`, `THIEF`, `THIEF_ENDS` |
| 7 | Hook the big one | 316 m at 8, 9.5 and 11 m/s; 3 hits lose | 34.6 s, no hit | | `CodRide.cs`, `COD`, `COD_BUOYS`, `COD_LOGS` |
| 8 | Iceberg climb and slide | 737 m slide, no clock | 47 s for the slide | | `SLIDE`, `cave()`; the feel is **Chute** in F1 |
| 9 | Lighthouse | No clock | Climbs it | | `build_village_lighthouse.py` |
| 10 | Sawmill | 60 s, 4 stops | 28 s | | `SawRun.cs`, `SAW_SECONDS`, `sawmill()` |
| 11 | Secret level | No checkpoints, no clock | Beats it | | `SecretDoor.cs`, `STAR`, `secret()` |
| 12 | Five lost things | 5 mitts | Placed at each, not walked | | `LostSet.cs`, `MITTS` |
| 13 | All the coins | 50 coins | Placed at each, not walked | | `AllCoins.cs`, `flies()` |
| 14 | Lights out | Seen for 0.2 s brings 2 robots | Unseen until the office door | | `Searchlights.cs`, `LIGHTS_OUT`, `GUARDS` |
| 15 | The boss | The lobster; finish 14 first | Not fought in the bay | | `BossGate.cs`, `SMASH` |

12 and 13 are all over the level and 15 is where 14 ends, so those three have no "Go to" place.

**To change something:** words in capitals are in `Tools/bay_layout.py`, words with `()` in `Tools/build_bay.py`, scripts in `Game/Scripts/Levels/`. Then run `Tools/build_bay.py`, and `Tools/draw_bay_plan.py` if a place moved. Check with `python Tools/run_checks.py Bay`.
