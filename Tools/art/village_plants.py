"""Models the village's grass clumps and flowers: short, thick and chunky, so they stay calm from the 10 m camera.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_plants.py        (a few seconds)

Runs in Blender. Writes Clump1-3, Clump1Far-3Far (the same clumps with half the triangles), Lupin, Buttercup and Daisy .glb to Game/Assets/Props/VillageArt/. No textures.
Vertex colour: R how far up it bends in the wind (0 root, 1 tip), G what it is (0 leaf, 0.5 petal, 1 heart), B its tone.
Normals point mostly up, so a clump is lit like the ground under it instead of flickering blade by blade.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground_textures import OUT  # noqa: E402

UP = 0.72  # How much of a normal is simply up.


class Plant:
    def __init__(s, seed):
        s.rng, s.P, s.F, s.C, s.N = np.random.default_rng(seed), [], [], [], []

    def add(s, P, F, C, N, up=UP):
        n = sum(map(len, s.P))
        N = np.asarray(N, float)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        N = N * (1 - up) + np.array([0, 0, up])
        s.P.append(np.asarray(P, float))
        s.F += [[i + n for i in f] for f in F]
        s.C.append(np.asarray(C, float))
        s.N.append(N / np.linalg.norm(N, axis=1, keepdims=True))

    def blade(s, at, way, high, wide, reach, kind=0.0, tone=None, bend0=0.0, z0=-0.03, parts=4, fold=0.30, up=UP, belly=0.35):
        """A thick leaf: folded along its middle, widest low down, arching over to a point. reach = how far it leans out."""
        t = np.linspace(0, 1, parts + 1)
        d, side = np.array([math.cos(way), math.sin(way), 0]), np.array([-math.sin(way), math.cos(way), 0])
        mid = np.array(at)[None] + d * (reach * t ** 1.7)[:, None] + np.array([0, 0, 1.0]) * (z0 + (high - z0) * (1 - (1 - t) ** 1.5) - 0.18 * high * t ** 4)[:, None]
        w = wide / 2 * (1 - np.clip((t - belly) / (1 - belly), 0, 1) ** 1.7) * (0.75 + 0.25 * np.clip(t / belly, 0, 1))
        P, C, N, F = [], [], [], []
        tone = s.rng.uniform(0, 1) if tone is None else tone
        for i in range(parts + 1):
            back = d * fold * w[i]
            for k in (-1, 0, 1):
                P.append(mid[i] + side * k * w[i] + (back if k == 0 else 0))
                C.append((bend0 + (1 - bend0) * t[i], kind, tone))
                N.append(-d * 0.7 + side * k * 0.6 + np.array([0, 0, 0.5]))
        for i in range(parts):
            a = i * 3
            if i < parts - 1:
                F += [[a, a + 1, a + 4, a + 3], [a + 1, a + 2, a + 5, a + 4]]
            else:
                F += [[a, a + 1, a + 4], [a + 1, a + 2, a + 4]]
        P[-3] = P[-1] = P[-2]
        s.add(P, F, C, N, up)

    def stem(s, a, b, r, bend=(0.0, 1.0), tone=0.3):
        a, b = np.array(a, float), np.array(b, float)
        P, C, N, F = [], [], [], []
        for i, t in enumerate((0, 0.5, 1)):
            c = a + (b - a) * t + np.array([(b - a)[0], (b - a)[1], 0]) * (-0.25 * math.sin(math.pi * t))
            for k in range(3):
                n = np.array([math.cos(k * 2.094), math.sin(k * 2.094), 0])
                P.append(c + n * r * (1 - 0.3 * t)); N.append(n); C.append((bend[0] + (bend[1] - bend[0]) * t, 0, tone))
        for i in range(2):
            for k in range(3):
                a0, a1 = i * 3 + k, i * 3 + (k + 1) % 3
                F.append([a0, a1, a1 + 3, a0 + 3])
        s.add(P, F, C, N)

    def bead(s, at, r, way, kind, tone, bend, tall=1.0, up=0.35):
        """A small faceted ball."""
        P = [(0, 0, -1)] + [(math.cos(k * 1.2566 + way), math.sin(k * 1.2566 + way), 0.1) for k in range(5)] + [(0, 0, 1)]
        F = [[0, 1 + (k + 1) % 5, 1 + k] for k in range(5)] + [[6, 1 + k, 1 + (k + 1) % 5] for k in range(5)]
        P = np.array(P)
        s.add(np.array(at) + P * (r, r, r * tall), F, [(bend, kind, tone)] * 7, P, up)

    def head(s, at, r, petals, wide, cup, heart, tilt, way, long=1.0):
        """An open flower: thick petals round a heart, tipped toward way."""
        first = sum(map(len, s.P))
        for k in range(petals):
            a = k / petals * 2 * math.pi + s.rng.normal(0, 0.05)
            d, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            P, C, N = [], [], []
            for t, w, h in ((0.15, 0.35, 0), (0.62, 1.0, 0.45), (0.92, 0.78, 0.85), (1.0, 0.25, 1.0)):
                for q in (-1, 1):
                    P.append(d * r * t * long + side * q * w * wide / 2 + np.array([0, 0, cup * r * h])); C.append((1, 0.5, t)); N.append(np.array([0, 0, 1.0]) - d * cup * 0.4)
            s.add(P, [[0, 1, 3, 2][::-1][::-1], [2, 3, 5, 4], [4, 5, 7, 6]], C, N, 0.5)
        s.bead((0, 0, 0.10 * r + 0.3 * cup * r), heart, 0, 1.0, 0.5, 1.0, 0.7)
        c, q = math.cos(tilt), math.sin(tilt)
        T = np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]])
        W = np.array([[math.cos(way), -math.sin(way), 0], [math.sin(way), math.cos(way), 0], [0, 0, 1]])
        i = 0
        for j, P in enumerate(s.P):
            if i >= first:
                s.P[j], s.N[j] = P @ T.T @ W.T + np.array(at), s.N[j] @ T.T @ W.T
            i += len(P)

    def save(s, name):
        P, C, N = map(np.concatenate, (s.P, s.C, s.N))
        me = bpy.data.meshes.new(name)
        me.from_pydata(P.tolist(), [], s.F)
        c = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel().astype(np.float32))
        me.shade_smooth()
        me.normals_split_custom_set_from_vertices(N.tolist())
        me.materials.append(bpy.data.materials.new("Plant"))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), use_selection=True, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                                  export_all_vertex_colors=True, export_animations=False)
        print("PATCH wrote", name, sum(len(f) - 2 for f in s.F), "triangles,", round(float(P[:, 2].max()), 2), "m high")


def clump(name, seed, blades, high, wide, spread, parts=4):
    p = Plant(seed)
    for i in range(blades):
        a = i / blades * 2 * math.pi * 1.62 + p.rng.normal(0, 0.25)
        out = (i / blades) ** 0.7
        h = high * p.rng.uniform(0.8, 1.05) * (1 - 0.38 * out)
        p.blade((math.cos(a) * 0.05 * out, math.sin(a) * 0.05 * out, 0), a, h, wide * p.rng.uniform(0.85, 1.15), spread * (0.25 + 0.75 * out) * p.rng.uniform(0.85, 1.15), parts=parts)
    p.save(name)


def lupin():
    p = Plant(31)
    for i in range(5):                                            # Hands of leaflets low down.
        a = i * 1.2566 + 0.4
        c = np.array([math.cos(a) * 0.13, math.sin(a) * 0.13, 0.13 + 0.04 * (i % 2)])
        p.stem((0, 0, 0), c, 0.009, (0, 0.3))
        for k in range(5):
            p.blade(c, a + (k - 2) * 0.75, 0.035, 0.05, 0.12, tone=0.35 + 0.1 * k, bend0=0.3, z0=0.0, parts=2, fold=0.2)
    p.stem((0, 0, 0), (0.03, 0.01, 0.62), 0.014)
    for ring in range(8):                                         # The spire: rings of fat buds, smaller to the top.
        t = ring / 7
        z, r = 0.24 + 0.37 * t, 0.058 * (1 - 0.72 * t)
        n = 5 if ring < 5 else 3
        for k in range(n):
            a = k / n * 2 * math.pi + ring * 0.6
            p.bead((0.03 * z / 0.62 + math.cos(a) * r, math.sin(a) * r, z), 0.036 * (1 - 0.42 * t), a, 0.5, t, 0.3 + 0.6 * z, 1.15)
    p.save("Lupin")


def small_flowers(name, seed, heads, r, petals, wide, cup, heart, high):
    p = Plant(seed)
    for i in range(5):
        p.blade((0, 0, 0), i * 1.2566 + 0.3, 0.09, 0.055, 0.10, parts=3)
    for i in range(heads):
        a = i / heads * 2 * math.pi + 0.5
        top = np.array([math.cos(a) * 0.09, math.sin(a) * 0.09, high * p.rng.uniform(0.75, 1.0)])
        p.stem((0, 0, 0), top, 0.008)
        p.head(top, r * p.rng.uniform(0.9, 1.1), petals, wide, cup, heart, 0.35, a)
    p.save(name)


bpy.ops.wm.read_factory_settings(use_empty=True)
for end, parts in ("", 4), ("Far", 2):
    clump("Clump1" + end, 11, 11, 0.36, 0.088, 0.22, parts)
    clump("Clump2" + end, 12, 9, 0.27, 0.095, 0.21, parts)
    clump("Clump3" + end, 13, 13, 0.52, 0.090, 0.27, parts)
lupin()
small_flowers("Buttercup", 41, 4, 0.052, 5, 0.062, 0.55, 0.016, 0.27)
small_flowers("Daisy", 42, 3, 0.070, 10, 0.036, 0.10, 0.026, 0.25)
print("PATCH done")
