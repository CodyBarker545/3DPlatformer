# Roadmap

Milestones are finished when their exit test passes, not on a date. Work on one at a time. Sized for a part-time developer using free tools.

## Now: 0. Solid ground

- [x] Commit the work in progress: Tongue Gauntlet, art direction, level concepts, studio setup.
- [x] Fix the playground check's 7 failures. A stray cube blocked the path north from the hub.
- [ ] Add gamepad bindings. The input map has only keyboard and mouse today, and the tongue needs stick aiming tested early.
- [ ] Bring `Movement.md` up to date with the air dash, ledge grab, wall slide and current values.

**Exit:** `python Tools/run_checks.py` passes fully, and the playground can be finished with a gamepad.

### Known check failures

None. All 187 unit tests and 17 engine checks passed on 22 December 2026.

## 1. Tongue surfaces

- [ ] Let the target decide what the tongue does ([Technology](Technology.md), "Tongue targets").
- [ ] Slick walls that bounce the tongue.
- [ ] Reticle feedback for attach, bounce and out of range.
- [ ] A greybox course that mixes slick and ordinary walls.

**Exit:** a first-time player can tell slick from ordinary walls without being told.

## 2. Swing hooks

- [ ] Swing, pump, release with momentum.
- [ ] Chain swing to pull, wall kick and air dash.
- [ ] A greybox swing course with a safe practice hook first.

**Exit:** swinging for its own sake is fun for five minutes.

## 3. Tongue combat

- [ ] Three-hit health with 1.5 s of safety after a hit. Falls cost one hit.
- [ ] Defeat: return to the checkpoint, refill health, reset nearby enemies, keep stars.
- [ ] Two ways to heal: a pickup and enemy drops. Playtest both.
- [ ] One small enemy: hit, knockback, defeat.
- [ ] One large enemy: stun, zip in, finish.
- [ ] An arena that uses movement as well as aiming.

**Exit:** fighting while moving works better than standing still and shooting.

## 4. Star loop

- [ ] A small greybox overworld with one entrance that loads a level and returns the frog to the same spot.
- [ ] Unique stars, a star count, and one door that needs stars.
- [ ] Save and load, with unit tests for the rules.
- [ ] Pause menu and return to the start.

**Exit:** collect stars, quit, reopen, and the door is still open.

## 5. Greybox verdict

- [ ] One greybox level using every mechanic, with at least four stars.
- [ ] Watch at least three people play without helping them. Write down where they get lost or stop having fun.

**Exit:** a clear decision to continue, change or cut each mechanic.

## Later

- **6. Style test:** one small wharf corner in the final look. See [StyleTest](Art/StyleTest.md).
- **7. Sound start:** movement and tongue sounds, one piece of zone music.
- **8. First polished level:** premise settled, final art, sound, enemies and stars.
- **9. More zones:** plan the number from how long the first one took.

## Not now

Shops, upgrades, bosses, cutscenes, extra characters, other platforms, multiplayer. Move one up only by recording it in [Decisions](Decisions.md).
