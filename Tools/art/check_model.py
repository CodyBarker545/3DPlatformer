"""Finds the faults of a generated or careless model, in numbers. Changes nothing.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/check_model.py -- MODEL.glb [tris=6000]

FAIL must be fixed. WARN must be fixed or explained. Solid shapes (names with "col") are left out.
"""
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
MOST = int(next((a[5:] for a in ARGS if a.startswith("tris=")), 6000))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ARGS[0])
parts = [o for o in bpy.data.objects if o.type == "MESH" and "col" not in o.name.lower()]
fails = warns = 0


def say(bad, warn, text):
    global fails, warns
    fails += bool(bad)
    warns += bool(warn and not bad)
    print("CHECK", "FAIL" if bad else "WARN" if warn else "ok  ", text)


whole = bmesh.new()
uv_tris, areas, materials, no_uv = [], [], set(), []
for o in parts:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    if o.matrix_world.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    layer = bm.loops.layers.uv.active
    if layer:
        uv_tris += [[loop[layer].uv[:] for loop in f.loops] for f in bm.faces]
        areas += [f.calc_area() for f in bm.faces]
    else:
        no_uv.append(o.name)
    materials |= {m.name for m in o.data.materials if m}
    spare = bpy.data.meshes.new("t")
    bm.to_mesh(spare)
    whole.from_mesh(spare)
    bm.free()
# The file splits points along seams: join them again before looking for holes.
bmesh.ops.remove_doubles(whole, verts=whole.verts, dist=1e-4)
whole.verts.ensure_lookup_table()
whole.faces.ensure_lookup_table()
count = len(whole.faces)
P = np.array([v.co[:] for v in whole.verts])
low, high = P.min(0), P.max(0)
print("CHECK      ", ARGS[0].replace("\\", "/").split("/")[-1], "size", (high - low).round(3), "parts", len(parts))
say(count > MOST * 1.05, count > MOST, f"triangles {count}, aim {MOST}")
say(False, len(materials) > 2, f"materials {len(materials)}: {', '.join(sorted(materials))}")
say(False, abs(low[2]) > .03, f"foot {low[2] * 100:.1f} cm from the origin's height")
say(False, np.abs((low + high)[:2] / 2).max() > .1 * (high - low)[:2].max(), f"middle {((low + high)[:2] / 2).round(3)} from the origin")

seen, islands = set(), []
for f in whole.faces:
    if f.index in seen:
        continue
    stack, part = [f], []
    seen.add(f.index)
    while stack:
        g = stack.pop()
        part.append(g)
        for e in g.edges:
            for n in e.link_faces:
                if n.index not in seen:
                    seen.add(n.index)
                    stack.append(n)
    islands.append(part)
diagonal = np.linalg.norm(high - low)
crumbs = inside_out = 0
for part in islands:
    q = np.array([v.co[:] for f in part for v in f.verts])
    crumbs += np.linalg.norm(q.max(0) - q.min(0)) < .01 * diagonal
    if all(len(e.link_faces) == 2 for f in part for e in f.edges):
        c = Vector(q.mean(0))
        inside_out += sum((f.verts[0].co - c).dot((f.verts[1].co - c).cross(f.verts[2].co - c)) for f in part) < 0
say(crumbs > 3, crumbs, f"loose pieces {len(islands)}, of them crumbs under 1 % of its size: {crumbs}")
say(inside_out, False, f"closed pieces turned inside out {inside_out}")
open_edges = sum(len(e.link_faces) == 1 for e in whole.edges)
shared = sum(len(e.link_faces) > 2 for e in whole.edges)
say(False, open_edges > .02 * len(whole.edges), f"open edges {open_edges} of {len(whole.edges)} (cloth and hidden undersides may be open)")
say(shared > .01 * len(whole.edges), shared, f"edges shared by three or more faces {shared}")
keys = [tuple(sorted(v.index for v in f.verts)) for f in whole.faces]
say(len(keys) != len(set(keys)), False, f"faces twice in the same place {len(keys) - len(set(keys))}")
flat = needles = 0
for f in whole.faces:
    long = max(e.calc_length() for e in f.edges)
    tall = 2 * f.calc_area() / max(long, 1e-9)
    flat += tall < 1e-5
    needles += tall < .03 * long
say(flat > 5, flat, f"triangles without area {flat}")
say(False, needles > .08 * count, f"needle triangles {needles} ({100 * needles / count:.0f} %)")

# Never seen: from a little in front of the face, every way out is blocked close by.
tree = BVHTree.FromBMesh(whole)
ways = [Vector(v).normalized() for v in np.random.default_rng(1).normal(size=(40, 3))]
hidden = 0
for f in (whole.faces if count < 20000 else []):
    n = f.normal
    start = f.calc_center_median() + n * .002
    hidden += all(tree.ray_cast(start, w if w.dot(n) > 0 else -w)[0] is not None for w in ways)
if count < 20000:
    say(False, hidden > .1 * count, f"triangles nobody can see, about {hidden} ({100 * hidden / count:.0f} %)")

if no_uv or not uv_tris:
    say(True, False, f"no picture layout on {', '.join(no_uv) or 'any part'}")
else:
    uv, areas = np.array(uv_tris), np.array(areas)
    say(False, uv.min() < -.001 or uv.max() > 1.001, f"layout from {uv.min():.2f} to {uv.max():.2f} (outside 0 to 1 only for shared or repeating pictures)")
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    room = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
    lost = (room < 1e-9) & (areas > 1e-6)
    say(lost.sum() > .01 * count, lost.any(), f"triangles with no room in the layout {lost.sum()}")
    ok = (areas > 1e-6) & ~lost
    each = np.sqrt(room[ok] / areas[ok])
    order = np.argsort(each)
    share = np.cumsum(areas[ok][order]) / areas[ok].sum()
    a10, a50, a90 = (each[order][np.searchsorted(share, s)] for s in (.1, .5, .9))
    say(False, a90 / a10 > 2.5, f"detail per metre at 2K: {2048 * a50:.0f} dots, uneven by {a90 / a10:.1f} times")
    N, grid = 1024, None
    if uv.min() > -.001 and uv.max() < 1.001 and count < 60000:
        grid = np.zeros((N, N), np.uint16)
        for t in uv * N:
            x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int), N)
            if x1 <= x0 or y1 <= y0:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            s = [(t[(i + 1) % 3, 0] - t[i, 0]) * (Y - t[i, 1]) - (t[(i + 1) % 3, 1] - t[i, 1]) * (X - t[i, 0]) for i in range(3)]
            grid[y0:y1, x0:x1] += (np.minimum.reduce(s) > 1e-6) | (np.maximum.reduce(s) < -1e-6)
        used, twice = (grid > 0).mean(), (grid > 1).sum() / max((grid > 0).sum(), 1)
        say(False, twice > .02, f"layout overlapping itself {100 * twice:.0f} %")
        say(False, used < .5, f"layout filled {100 * used:.0f} %")
for image in bpy.data.images:
    if image.size[0]:
        odd = any(s & (s - 1) for s in image.size)
        say(False, odd or max(image.size) > 2048, f"picture {image.name} {image.size[0]} x {image.size[1]}")
print("CHECK", f"{fails} FAIL, {warns} WARN")
