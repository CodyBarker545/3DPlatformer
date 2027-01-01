"""Run in Blender, after editing village outlines. Sample straight spans between corners.
The original playable wall remains continuous wherever the stone has to taper out.
"""
from pathlib import Path
import sys
import numpy as np
base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base / "Tools/art"))
from village_ground_mesh import g, delaunay

rng = np.random.default_rng(821)
faces = []
for w in g.walls(delaunay):
    if w.name.startswith(("Sunker","Boulder")):
        continue
    # At a change of terrace, start a new face at the new foot height.
    pieces = np.flatnonzero((np.abs(np.diff(w.foot)) > .42) | (np.abs(np.diff(w.top)) > .42)) + 1
    for run in np.split(np.arange(len(w.u)), pieces):
        start, end = run[0], run[-1]
        while start < end:
            length = rng.uniform(7.0,12.4) * w.scale**.6
            stop = min(end, np.searchsorted(w.u,w.u[start]+length))
            if w.u[end]-w.u[stop] < 3.2: stop = end
            while stop > start and w.u[stop]-w.u[start] > 2.9:
                span = slice(start,stop+1)
                axis = w.p[stop]-w.p[start]
                width = np.linalg.norm(axis)
                if width < .1:
                    stop -= 1
                    continue
                normal = np.array([axis[1],-axis[0]])/width
                dev = (w.p[span]-w.p[start]) @ normal
                if np.ptp(dev) < .15*w.scale and np.ptp(w.top[span]) < .38*w.scale and np.ptp(w.foot[span]) < .65*w.scale:
                    break
                stop -= 1
            else:
                start += 1
                continue
            foot, top = w.foot[span].min(), w.top[span].min()
            start = stop
            if top-foot < 1.5 or top < .9 or width < 2.9: continue
            centre = (w.p[span.start]+w.p[stop])*.5 + normal*np.min(dev)
            x,y = centre
            # Keep the original rose ledge and the wharf's bespoke rock group.
            if 67 < x < 83 and -2 < y < 3 and top > 17: continue
            if -38 < x < -13 and -11 < y < -3 and top <= 4.2: continue
            sea = foot <= g.SEA+.05
            depth = rng.uniform(.67,1.1) if sea or w.scale > 1.5 else rng.uniform(.125,.157)
            if sea or w.scale > 1.5:
                top -= .22
            else:
                top -= .12
            faces.extend([x,foot,-y,np.arctan2(normal[0],-normal[1]),width/10.,(top-foot)/3.89,depth])
assert len(faces)>350
path = base / 'Game/Assets/Props/OpenHall/WallRuns.tres'
path.write_text('[gd_resource type="Resource" format=3]\n\n[resource]\nmetadata/runs = PackedFloat32Array('+
                ', '.join(str(round(float(v),4)) for v in faces)+')\n')
print(len(faces)//7, 'outcrops spanning',round(sum(faces[4::7])*10),'metres')
