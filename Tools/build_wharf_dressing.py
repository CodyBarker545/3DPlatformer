"""Ropes, nets and torn flags for the wharf, in the level's own coordinates. Look only: nothing here is solid.

    D:/Blender/blender.exe -b --factory-startup --python Tools/build_wharf_dressing.py

Writes Game/Assets/Props/Wharf/Dressing{Ropes,Nets,Flags}.glb. Tools/build_wharf_level.py places them at the origin,
along with the solid posts they hang from. Move a post there and its ropes here together.
The first UV map is in metres. The second one's u is how far the wind may move that spot, from 0 to 1.
"""
import math
import os
import random
import sys

import bpy

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Game/Assets/Props/Wharf")
bpy.ops.wm.read_factory_settings(use_empty=True)
rnd = random.Random(7)

# Posts along the start's west rim and by the anchor. Same numbers as POSTS in build_wharf_level.py.
WEST = [(1, 56), (1, 63.5), (1, 71.5), (1, 78.6)]
EAST = [(83, 56), (83, 67), (83, 78.6)]
TIE = 3.0  # Height of the ropes on the posts.

# from, to, sag, radius
ROPES = [((x1, TIE, z1), (x2, TIE, z2), 0.9 + 0.35 * (i % 3), 0.1) for line in (WEST, EAST) for i, ((x1, z1), (x2, z2)) in enumerate(zip(line, line[1:]))]
ROPES += [((21, 1.5, 78.6), (46, 1.5, 78.6), 1.25, 0.11), ((46, 1.5, 78.6), (72, 1.5, 78.6), 1.25, 0.11), ((1, TIE, 78.6), (21, 1.5, 78.6), 1.2, 0.1),
          ((72, 1.5, 78.6), (83, TIE, 78.6), 0.9, 0.1),
          ((78, 13.2, 27), (81, 1.6, 11.5), 2.6, 0.13)]  # The boat's bow line.
# Strung with torn flags: across the shed's front from the crane beam, and from the anchor to a post.
FLAGGED = [((47.4, 38.9, 9.2), (38, 33.2, 3.6), 2.0, 0.1), ((47.4, 38.9, 9.2), (56.6, 33.2, 3.6), 2.4, 0.1), ((75, 6.6, 66), (83, TIE, 67), 0.9, 0.08)]
# Top corners, how far it hangs, how far it bellies out along (x, z).
NETS = [((1, 2.95, 56), (1, 2.95, 63.5), 2.6, (0.5, 0)), ((49, 12.9, 3.5), (55.8, 12.9, 3.5), 7.5, (0, 0.9)),
        ((66, 0.06, 51.9), (77, 0.06, 51.9), 3.6, (0, -0.5)), ((83, 2.95, 56), (83, 2.95, 67), 2.5, (-0.5, 0))]


def between(a, b, t):
    return [p + (q - p) * t for p, q in zip(a, b)]


def hang(a, b, sag, t):
    p = between(a, b, t)
    p[1] -= sag * 4 * t * (1 - t)
    return p


class Shape:
    def __init__(self):
        self.verts, self.faces, self.uv, self.wind = [], [], [], []

    def add(self, p, uv, wind=0.0):
        self.verts.append((p[0], -p[2], p[1]))  # Godot to Blender.
        self.uv.append(uv)
        self.wind.append(wind)
        return len(self.verts) - 1

    def save(self, name, smooth=True):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        metres, wind = mesh.uv_layers.new(name="Metres"), mesh.uv_layers.new(name="Wind")
        for i, loop in enumerate(mesh.loops):
            metres.data[i].uv = self.uv[loop.vertex_index]
            wind.data[i].uv = (self.wind[loop.vertex_index], 0)
        for p in mesh.polygons:
            p.use_smooth = smooth
        mesh.materials.append(bpy.data.materials.new(name))
        o = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_animations=False)
        print("DRESSING", name, len(self.faces))


def tube(shape, points, radius, sides=7):
    along, rows = 0.0, []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        d = [q - r for q, r in zip(b, a)]
        n = math.sqrt(sum(c * c for c in d))
        d = [c / n for c in d]
        flat = math.hypot(d[0], d[2]) or 1
        side = (-d[2] / flat, 0, d[0] / flat)
        up = (side[1] * d[2] - side[2] * d[1], side[2] * d[0] - side[0] * d[2], side[0] * d[1] - side[1] * d[0])
        if i:
            along += math.dist(p, points[i - 1])
        rows.append([shape.add([c + radius * (math.cos(t) * s + math.sin(t) * u) for c, s, u in zip(p, side, up)], (k / sides, along))
                     for k in range(sides + 1) for t in [math.tau * k / sides]])
    for r, q in zip(rows, rows[1:]):
        for k in range(sides):
            shape.faces.append((r[k], r[k + 1], q[k + 1], q[k]))


ropes, flags, nets = Shape(), Shape(), Shape()
for a, b, sag, radius in ROPES + FLAGGED:
    count = max(10, int(math.dist(a, b) / 0.8))
    tube(ropes, [hang(a, b, sag, i / count) for i in range(count + 1)], radius)
for x, z in WEST + EAST:  # Three turns round each post, with a loose end.
    turns = [(x + 0.55 * math.cos(t), TIE - 0.28 + 0.035 * t, z + 0.55 * math.sin(t)) for t in [k * math.tau / 14 for k in range(43)]]
    tube(ropes, turns, 0.1)
    e = rnd.uniform(0, 6)
    tube(ropes, [(x + (0.55 + 0.07 * k) * math.cos(e), TIE - 0.1 - 0.22 * k, z + (0.55 + 0.07 * k) * math.sin(e)) for k in range(5)], 0.08)

for a, b, sag, _ in FLAGGED:
    length = math.dist(a, b)
    t = 1.2 / length
    while t < 1 - 1.6 / length:
        wide, tall = rnd.uniform(0.7, 1.15), rnd.uniform(1.0, 2.0) * (0.7 if length < 9 else 1)
        cells, tag = 6, rnd.random()
        rows = []
        for r in range(cells + 1):
            row = []
            for c in range(4):
                p = hang(a, b, sag, t + wide / length * c / 3)
                p[1] -= tall * r / cells
                row.append(flags.add(p, (c / 3 + math.floor(tag * 90), r / cells), r / cells))
            rows.append(row)
        for r in range(cells):
            for c in range(3):
                flags.faces.append((rows[r][c], rows[r + 1][c], rows[r + 1][c + 1], rows[r][c + 1]))
        t += (wide + rnd.uniform(0.25, 1.3)) / length

for a, b, drop, belly in NETS:
    across, down = 20, 14
    wide = math.dist(a, b)
    first = len(nets.verts)
    for r in range(down + 1):
        v = r / down
        for c in range(across + 1):
            u = c / across
            p = between(a, b, u)
            swag = 0.35 * abs(math.sin(u * math.pi * 3)) * (1 - v * 0.4)  # Pegged at a few points, loose between them.
            ragged = 1 + 0.16 * math.sin(u * 9.1) + 0.1 * math.sin(u * 23)
            p[1] -= swag + drop * v * ragged
            out = math.sin(v * math.pi * 0.8) * (0.7 + 0.3 * math.sin(u * 7))
            p[0] += belly[0] * out
            p[2] += belly[1] * out
            nets.add(p, (u * wide, v * drop), v * (0.4 + 0.6 * math.sin(u * math.pi)))
    for r in range(down):
        for c in range(across):
            k = first + r * (across + 1) + c
            nets.faces.append((k, k + across + 1, k + across + 2, k + 1))

ropes.save("DressingRopes")
nets.save("DressingNets")
flags.save("DressingFlags")
