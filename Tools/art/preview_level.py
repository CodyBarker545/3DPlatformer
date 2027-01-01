"""Open a free camera in the real village with the fitted terrain."""
import argparse
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_checks import find_godot, ROOT, GAME

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--capture',action='store_true')
parser.add_argument('--study',action='store_true')
parser.add_argument('--bench',action='store_true')
parser.add_argument('--rebuild',action='store_true')
parser.add_argument('--blender',default='D:/Blender/blender.exe')
args = parser.parse_args()
source = ROOT/'SourceAssets/Levels/Village/IronCoveMinerals.blend'
index = ROOT/'Temp/VillageScale/index.json'
exporter = Path(__file__).with_name('export_village_scale.py')
if args.rebuild or (args.study and not index.exists()):
    subprocess.run([args.blender,'-b','--factory-startup',source,'--python-exit-code','1','-P',exporter],check=True)
cmd = [find_godot(),'--path',str(GAME),'--resolution','1280x720','--script','../Tools/art/village_scale.gd']
if args.bench:
    cmd.append('--disable-vsync')
sys.exit(subprocess.call(cmd+['--']+[k for k in ('capture','bench','study') if getattr(args,k)],cwd=ROOT))
