"""Puts flies in each challenge course as hints: small groups that point the way, not a line to the end.

    python Tools/record_challenge_trails.py [course numbers]
    python Tools/record_challenge_trails.py retro [course numbers]     the courses of build_retro_challenges.py

Runs the scripted frog from Game/Tests/ChallengeCourseCheck.gd through the course and looks at where he goes:
- Three flies on the first jump, or long walk, after the start and after each checkpoint, pointing at what comes next.
- One fly where the way turns, or goes up out of sight.
- None where the next step is plainly ahead.
Saves them in Tools/challenge_trails.json, which build_challenges.py reads. Run it again after moving
anything in a course, then rebuild that course.
"""
import json
import math
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run_checks import find_godot

ROOT = Path(__file__).resolve().parents[1]
RETRO = "retro" in sys.argv
OUT = ROOT / ("Tools/retro_challenge_trails.json" if RETRO else "Tools/challenge_trails.json")
CHECK = "RetroChallenges.gd" if RETRO else "ChallengeCourseCheck.gd"
CHEST = 0.9
TURN = 50.0  # Degrees. A smaller change of direction needs no hint.
RISE = 3.5  # Metres. A higher step gets one, so he looks up.
QUIET = 9.0  # Metres of route between hints.
ROOM = 3.0  # No hint this near another, or near the lantern, which shows itself.
LONG = 16.0  # Metres in the air. A climb this long gets a second hint near its top.
SPOT = re.compile(r"TRACE \((.+?), (.+?), (.+?)\).* floor=(true|false)|checkpoint \w+ activates")


def heading(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])) if math.hypot(b[0] - a[0], b[2] - a[2]) > 1.5 else None


def turned(a, b):
    return a is not None and b is not None and abs((a - b + 180) % 360 - 180) > TURN


def along(path, metres):
    """The point this far along a stretch of path."""
    for a, b in zip(path, path[1:]):
        step = math.dist(a, b)
        if step >= metres:
            return b
        metres -= step
    return path[-1]


def length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def hints(stretches):
    """Flies for a route given as (kind, path) in order: "ground", "air" or "checkpoint"."""
    flies, last, fresh, quiet = [], None, True, 99.0
    end = stretches[-1][1][-1]

    def put(*spots):
        nonlocal quiet
        free = [s for s in spots if all(math.dist(s, f) > ROOM for f in flies) and math.dist(s, end) > ROOM]
        flies.extend(free)
        quiet = 0.0 if free else quiet
        return bool(free)

    for kind, path in stretches:
        if kind == "checkpoint":
            fresh = True
            continue
        far, way = length(path), heading(path[0], path[-1])
        if kind == "air":
            rise = path[-1][1] - path[0][1]
            if far < 3.0 or (way is None and rise < 2.0):
                continue  # A hop on the spot.
            if fresh:
                gap = min(far * 0.22, 2.2)
                fresh = not put(*[along(path, far * 0.5 + gap * k if far < LONG else 2.5 + gap * (k + 1)) for k in (-1, 0, 1)])
            elif quiet > QUIET and (turned(way, last) or rise > RISE):
                put(along(path, far * (0.8 if rise > RISE else 0.5)))
            if far > LONG:
                put(along(path, far * 0.85))
            last = way if way is not None else last
            quiet += far
        else:
            here = 0.0
            if fresh and far > 13.0:  # A section that begins with a walk.
                fresh = not put(*[along(path, m) for m in (6.0, 8.0, 10.0)])
                last, here = way if way is not None else last, 10.0
            # A walk round a corner: one fly a little past the bend.
            while here + 5.0 <= far:
                bend = heading(along(path, here), along(path, here + 5.0))
                quiet += 5.0
                if turned(bend, last) and quiet > QUIET and not fresh:
                    put(along(path, here + 5.0))
                last = bend if bend is not None else last
                here += 5.0
    return [tuple(round(v, 2) for v in (x, y + CHEST, z)) for x, y, z in flies]


def record(number):
    done = subprocess.run([str(find_godot()), "--headless", "--fixed-fps", "60", "--path", str(ROOT / "Game"), "--script",
                           f"res://Tests/{CHECK}", "--", str(number), "route", "trace"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=170)
    if "PASS" not in done.stdout or done.returncode:
        sys.exit(f"course {number}: the scripted frog did not finish it, nothing saved")
    stretches = []
    for m in SPOT.finditer(done.stdout):
        if m.group(1) is None:
            stretches.append(("checkpoint", []))
            continue
        kind, at = "ground" if m.group(4) == "true" else "air", tuple(map(float, m.groups()[:3]))
        if stretches and stretches[-1][0] == kind:
            stretches[-1][1].append(at)
        else:
            stretches.append((kind, [stretches[-1][1][-1], at] if stretches and stretches[-1][1] else [at]))
    return number, hints(stretches)


if __name__ == "__main__":
    wanted = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3, 4, 5, 6]
    trails = json.loads(OUT.read_text()) if OUT.exists() else {}
    with ThreadPoolExecutor(3) as pool:
        for number, flies in pool.map(record, wanted):
            trails[str(number)] = flies
            print(f"course {number}: {len(flies)} flies")
    OUT.write_text(json.dumps(dict(sorted(trails.items())), indent=None).replace("]], ", "]],\n") + "\n", encoding="utf-8", newline="\n")
