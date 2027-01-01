"""Builds one of the three shapes of the harbour's west cliff into the game, from SourceAssets/Levels/Village/HarbourCliff_v04.blend.

    python Tools/art/build_harbour_cliff.py            The chosen shape, B. Under a minute. Save the wedge file first; it is only read.
    python Tools/art/build_harbour_cliff.py A          Another one: A sea cliff, B headland, C Battery hill.
    python Tools/art/build_harbour_cliff.py B cut      Also cuts and bakes the two rock sections again, five minutes more. It does so by itself if F:/PlatformerScratch/cliff was cleared.
"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; ART = ROOT/'Tools/art'; LAND = ROOT/'SourceAssets/Levels/Village'; DEFAULT = 'B'
BLENDER = 'D:/Blender/blender.exe'; GODOT = 'D:/Downloads/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe'
def run(*words, show):
    r = subprocess.run([str(w) for w in words], cwd=ROOT, capture_output=True, text=True, errors='replace'); lines = (r.stdout+r.stderr).splitlines()
    print('\n'.join(l for l in lines if any(k in l for k in show) or 'ERROR' in l or 'Error' in l))
    if r.returncode: sys.exit('\n'.join(lines[-25:]))
option = next((w.upper() for w in sys.argv[1:] if w.upper() in ('A', 'B', 'C')), DEFAULT)
if 'cut' in sys.argv or not all(Path(f'F:/PlatformerScratch/cliff/{n}.npz').exists() for n in ('Shoulder', 'Tall')): run(BLENDER, '-b', LAND/'IronCoveFractures.blend', '--python-exit-code', 1, '-P', ART/'harbour_cliff_cut.py', '--', 'Shoulder', 'Tall', show=('SECTION', 'cut', 'slabs'))
run(BLENDER, '-b', LAND/'HarbourCliff_v04.blend', '--python-exit-code', 1, '-P', ART/'harbour_cliff_shapes.py', '--', 'read', option, show=('READ',))
run(sys.executable, ART/'harbour_cliff_pack.py', option, show=('climb', 'rock', 'packed')); run(GODOT, '--headless', '--path', 'Game', '--script', '../Tools/art/harbour_cliff_bake.gd', show=('MB', 'saved', 'scene'))
