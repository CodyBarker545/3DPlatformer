"""Open an isolated Forward+ view of the western cliff or upper lane."""
import argparse
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_checks import find_godot, ROOT, GAME

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('view', nargs='?', default='overview',
                        choices=['overview','ledge','shrub','meadow','tide','lane'])
    parser.add_argument('--capture', type=Path, help='Save a PNG and exit')
    parser.add_argument('--smoke', action='store_true', help='Open the viewer for 15 frames')
    parser.add_argument('--bench', action='store_true', help='Measure a fixed camera pass')
    parser.add_argument('--seed', type=int, help='Load a generated terrain kit')
    args = parser.parse_args()
    lane = args.view == 'lane'
    kit = ROOT / 'SourceAssets/Levels/Village'
    files = ['LaneBase.glb','LanePlants.json']
    if not lane:
        kit /= 'CoastGame'
        files = ['all_visible.glb','manifest.json']
    if args.seed is not None:
        kit = ROOT / 'SourceAssets/Levels/Village/Generated' / str(args.seed)
    for file in files:
        if not (kit/file).is_file():
            parser.error(f"Missing {kit/file}. See Docs/Archive/TerrainStudies.md for rebuild steps.")
    cmd = [find_godot(), '--path', str(GAME), '--resolution', '1280x800' if lane else '1280x900',
           '--script', '../Tools/art/west_game_preview.gd']
    if args.bench:
        cmd += ['--disable-vsync']
    if args.smoke:
        cmd += ['--quit-after','15']
    cmd += ['--', str(kit), str(args.capture.resolve()) if args.capture else '-',
            'lane' if lane else 'relief', args.view]
    if args.seed is not None:
        cmd.append('generated')
    if args.bench:
        cmd.append('bench')
    elif not args.capture:
        cmd.append('view')
    return subprocess.run(cmd,cwd=ROOT).returncode

if __name__ == '__main__':
    sys.exit(main())
