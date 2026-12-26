"""Run the project's automated checks: C# unit tests, then every in-engine check.

    python Tools/run_checks.py                 everything
    python Tools/run_checks.py Ledge WallJump  unit tests plus matching engine checks
    python Tools/run_checks.py --realtime      engine checks at wall-clock speed
    python Tools/run_checks.py --list          show the engine checks

Engine checks are discovered from Game/Tests/*Check.gd. A check with a matching
.tscn runs as a scene; one without runs as a SceneTree script. They run headless,
a few at a time, each in its own process with its own log in Temp/checks.

Godot is found through the GODOT environment variable, then PATH, then DEFAULT_GODOT.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "Game"
LOGS = ROOT / "Temp" / "checks"
DEFAULT_GODOT = Path(
    r"D:\Downloads\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64"
    r"\Godot_v4.7.2-stable_mono_win64_console.exe"
)


def find_godot():
    configured = os.environ.get("GODOT")
    for candidate in (configured, shutil.which("godot"), DEFAULT_GODOT):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    sys.exit("Godot .NET not found. Set the GODOT environment variable to its console exe.")


def run_logged(name, command, timeout):
    """Run one command with its output in a log. Returns (name, passed, summary)."""
    log = LOGS / f"{name}.log"
    started = time.monotonic()
    with log.open("wb") as output:
        try:
            code = subprocess.run(
                command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=output,
                stderr=subprocess.STDOUT, timeout=timeout,
            ).returncode
            result = "passed" if code == 0 else f"FAILED (exit {code})"
        except subprocess.TimeoutExpired:
            code, result = 1, f"FAILED (no result after {timeout}s)"
    # A script that never loads, or crashes halfway, can still exit 0 and print PASSED.
    text = log.read_text(encoding="utf-8", errors="replace")
    if code == 0 and any(m in text for m in ("Parse Error", "Failed to load script")):
        code, result = 1, "FAILED (script did not load)"
    elif code == 0 and "SCRIPT ERROR" in text:
        code, result = 1, "FAILED (script error, see the log)"
    seconds = time.monotonic() - started
    return name, code == 0, f"{name:<32} {result}, {seconds:.0f}s, {log.relative_to(ROOT)}"


def main():
    parser = argparse.ArgumentParser(description="Run unit tests and in-engine checks.")
    parser.add_argument("filters", nargs="*", help="only engine checks whose name contains one of these")
    parser.add_argument("--jobs", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)))
    parser.add_argument("--timeout", type=int, default=240, help="seconds allowed per engine check")
    parser.add_argument("--realtime", action="store_true", help="run engine checks at wall-clock speed")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    checks = sorted((GAME / "Tests").glob("*Check.gd"))
    if args.filters:
        checks = [c for c in checks if any(f.lower() in c.stem.lower() for f in args.filters)]
        if not checks:
            sys.exit("No engine check matches: " + ", ".join(args.filters))
    if args.list:
        print("\n".join(c.stem for c in checks))
        return 0

    godot = find_godot()
    LOGS.mkdir(parents=True, exist_ok=True)

    # The unit tests also build the game assembly that every engine check loads.
    results = [run_logged("UnitTests", [
        "dotnet", "test", "Tests/Platformer.Tests.csproj", "--disable-build-servers"], 300)]
    print(results[0][2], flush=True)
    if not results[0][1]:
        print("Engine checks skipped: fix the build or unit tests first.")
        return 1

    def engine_check(script):
        command = [godot, "--headless", "--path", str(GAME)]
        if not args.realtime:
            # Same 60 Hz physics steps, without waiting for the wall clock.
            command += ["--fixed-fps", "60"]
        if script.with_suffix(".tscn").exists():
            command.append(f"res://Tests/{script.stem}.tscn")
        else:
            command += ["--script", f"res://Tests/{script.name}"]
        result = run_logged(script.stem, command, args.timeout)
        print(result[2], flush=True)
        return result

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results += pool.map(engine_check, checks)

    failed = [name for name, passed, _ in results if not passed]
    print(f"\n{len(results) - len(failed)} of {len(results)} passed."
          + (f" Failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
