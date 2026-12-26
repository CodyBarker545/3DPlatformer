"""The carved wood, brick and stone that the village's houses are put together from (village_houses.py).

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/house_wood.py      sculpts every piece and bakes the two shared pictures, about a minute

Each piece is a Timber from carve.py: one function gives the light game shape and the dense carved one, so they always fit. Metres.
Writes HouseWood_Normal and HouseWood_Surface (R soft shade, G worn edge, B paint left, A how deep in a carving) to Game/Assets/Props/VillageHouses.
Adding or changing a piece moves the others in the picture: bake again, then build all houses again.
"""
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "SourceAssets/Props/Wharf/scripts"))
from carve import Timber  # noqa: E402

OUT = os.path.join(ROOT, "Game/Assets/Props/VillageHouses")
SIZE, PX, PAD = 2048, 158, 6
K, CELL = {}, {}


def add(name, L, T, W, seed, cell, **more):
    """cell = the light shape's grid: (across, along)."""
    K[name] = Timber(name, L, T, W, seed, **more)
    CELL[name] = cell


for i in range(8):
    add(f"wall{i}", 3.7, .12, .62, 101 + i, (9, 2.0), r=.04, grooves=(1, 2, 1, 2, 1, 1, 2, 1)[i], knots=(0, 0, 1, 0, 0, 1, 0, 0)[i], deep=.028, wide=.08,
        paint=(.96, .88, .95, .97, .84, .94, .90, .97)[i], chip=.03, wob=.022, bow=.016, faces="Yz", worn=.4)
for i in range(4):
    add(f"roof{i}", 4.2, .14, .92, 121 + i, (9, 2.2), r=.05, grooves=(3, 2, 3, 2)[i], knots=(0, 1, 0, 0)[i], deep=.030, wide=.10, paint=.93, chip=.04, wob=.03, bow=.014, faces="Yz", worn=.5)
for i in range(8):
    add(f"shingle{i}", 1.05, .10, .80, 131 + i, (9, 9), r=.038, grooves=1 + i % 2, knots=0, deep=.022, wide=.07, paint=.93, chip=.06, wob=.03, bow=0, faces="Yx", worn=.5)
for i in range(3):
    add(f"trim{i}", 4.2, .16, .44, 141 + i, (9, 2.2), r=.045, grooves=2, knots=0, deep=.028, wide=.075, paint=(.93, .88, .95)[i], chip=.04, wob=.03, bow=.03, faces="Yz", worn=.5)
for i in range(4):
    add(f"frame{i}", 1.9, .16, .27, 151 + i, (9, 9), r=.045, grooves=1, knots=0, deep=.024, wide=.06, paint=.93, chip=.04, wob=.022, bow=.014, faces="Yzx", worn=.5)
add("bar", 1.3, .09, .11, 156, (9, 9), r=.03, grooves=0, knots=0, deep=.01, wide=.03, paint=.93, chip=0, wob=.008, bow=.006, faces="Y")
for i in range(3):
    add(f"post{i}", 3.4, .46, .46, 161 + i, (9, 1.8), r=.075, grooves=5, knots=(1, 0, 1)[i], deep=.05, wide=.12, chip=.05, wob=.03, bow=.04, faces="Yyzx")
for i in range(3):
    add(f"plank{i}", 3.4, .14, .58, 171 + i, (9, 1.8), r=.045, grooves=3, knots=(0, 1, 0)[i], deep=.036, wide=.09, chip=.05, wob=.025, bow=.012, faces="Yzx")
for i in range(5):
    add(f"brick{i}", .56, .20, .24, 181 + i, (9, 9), r=.045, grooves=1, knots=0, deep=.016, wide=.05, chip=.02, wob=.02, bow=0, faces="Yzx")
for i in range(5):
    add(f"stone{i}", 1.05, .40, .62, 191 + i, (9, 9), r=.15, grooves=2, knots=0, deep=.04, wide=.10, chip=.08, wob=.08, bow=.03, faces="Yzx")


def rects():
    """Where each side of each piece lies in the picture: shelves, widest first."""
    out = []
    for t in K.values():
        P, N, Q, kinds, U = t.grid((.3, .4), 2)
        kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
        for k in dict.fromkeys(kinds):
            u = U[Q[kinds == k]].reshape(-1, 2)
            out.append((t.name, k, u.min(0), np.ptp(u, axis=0)))
    out.sort(key=lambda r: (-min(r[3]), -max(r[3])))
    spot, shelves, y = {}, [], 0
    for name, k, lo, wh in out:
        turn = wh[0] < wh[1]
        w, h = (wh[::-1] if turn else wh) * PX + 2 * PAD
        best = None
        for sh in shelves:
            if h <= sh[1] and sh[2] + w <= SIZE and (best is None or sh[1] < best[1]):
                best = sh
        if best is None:
            best = [y, h, 0]
            shelves.append(best)
            y += h
        spot[name, k] = (best[2] + PAD, best[0] + PAD, lo, turn)
        best[2] += w
    print("WOOD picture used", round(y), "of", SIZE, "sides", len(out))
    assert y <= SIZE, y
    return spot


SPOT = rects()
_light = {}


def light(name):
    """The game shape: points, quads, their places in the picture, normals, points before bending, side of each quad."""
    if name not in _light:
        t = K[name]
        P, N, Q, kinds, U = t.grid(CELL[name], 1)
        kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
        uv = np.zeros((len(Q), 4, 2))
        for k in dict.fromkeys(kinds):
            m = kinds == k
            x, y, lo, turn = SPOT[name, k]
            u = U[Q[m]] - lo
            u = u[..., ::-1] if turn else u
            uv[m] = (np.array([x, y]) + u * PX) / SIZE
        _light[name] = (t.bend(P - N * .004), Q, uv, N, P, kinds)
    return _light[name]


def mesh(name, P, Q, uv=None, cols=None, weld=True):
    import bpy
    cols = cols or {}
    P = np.ascontiguousarray(P)
    if weld:
        key, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
        inv = inv.ravel()
        first = np.zeros(len(key), int)
        first[inv] = np.arange(len(P))
        P, Q, cols = P[first], inv[Q], {k: v[first] for k, v in cols.items()}
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.ravel().astype(np.float32))
    me.loops.add(Q.size)
    me.loops.foreach_set("vertex_index", Q.ravel().astype(np.int32))
    me.polygons.add(len(Q))
    me.polygons.foreach_set("loop_start", np.arange(0, Q.size, Q.shape[1], dtype=np.int32))
    me.update(calc_edges=True)
    if uv is not None:
        me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel().astype(np.float32))
    for k, v in cols.items():
        me.color_attributes.new(k, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[v, np.ones(len(v))].ravel().astype(np.float32))
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def bake():
    import bpy
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    HP, HQ, HC, LP, LQ, LU, n, m, z = [], [], [], [], [], [], 0, 0, 0.
    for t in K.values():
        P, N, Q, kinds, U = t.grid((.0105, .0135), 6)
        d, paint, deep = t.carve(P, N)
        z += t.W / 2 + .8
        move = np.array([0, 0, z])
        HP.append(t.bend(P + N * d[:, None]) + move)
        HQ.append(Q + n)
        HC.append(np.stack([paint, np.clip(deep, 0, 1), np.zeros(len(P))], 1))
        n += len(P)
        P, Q, uv, *_ = light(t.name)
        LP.append(P + move)
        LQ.append(Q + m)
        LU.append(uv)
        m += len(P)
        z += t.W / 2
    high = mesh("high", np.concatenate(HP), np.concatenate(HQ), None, {"carve": np.concatenate(HC)})
    low = mesh("low", np.concatenate(LP), np.concatenate(LQ), np.concatenate(LU))
    print("WOOD dense", len(high.data.polygons), "light", len(low.data.polygons), f"{time.time() - t0:.0f}s", flush=True)
    S.render.engine = "CYCLES"
    S.cycles.device = "CPU"
    S.render.threads_mode = "FIXED"
    S.render.threads = 6
    B = S.render.bake
    B.use_selected_to_active, B.cage_extrusion, B.max_ray_distance, B.margin, B.margin_type = True, .04, .13, PAD, "EXTEND"
    mat = bpy.data.materials.new("m")
    mat.use_nodes = True
    T = mat.node_tree
    T.nodes.clear()
    node = lambda kind: T.nodes.new(kind)
    out, em, ao, ins, at, mix = (node(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeAmbientOcclusion", "ShaderNodeAmbientOcclusion", "ShaderNodeVertexColor", "ShaderNodeCombineColor"))
    T.links.new(em.outputs[0], out.inputs[0])
    for a, far in ((ao, .16), (ins, .07)):
        a.only_local, a.samples = True, 8
        a.inputs["Distance"].default_value = far
    ins.inside = True
    at.layer_name = "carve"
    T.links.new(ao.outputs["AO"], mix.inputs[0])
    T.links.new(ins.outputs["AO"], mix.inputs[1])
    high.data.materials.append(mat)
    lm = bpy.data.materials.new("l")
    lm.use_nodes = True
    target = lm.node_tree.nodes.new("ShaderNodeTexImage")
    lm.node_tree.nodes.active = target
    low.data.materials.append(lm)
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    got = {}
    for what, spp in (("normal", 8), ("form", 6), ("marks", 3)):
        i = bpy.data.images.new(what, SIZE, SIZE, float_buffer=True)
        i.colorspace_settings.name = "Non-Color"
        target.image = i
        S.cycles.samples = spp
        if what != "normal":
            T.links.new((mix if what == "form" else at).outputs[0], em.inputs[0])
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT")
        q = np.empty(SIZE * SIZE * 4, np.float32)
        i.pixels.foreach_get(q)
        got[what] = q.reshape(SIZE, SIZE, 4)
        print("WOOD baked", what, f"{time.time() - t0:.0f}s", flush=True)
    wear = np.clip((1 - got["form"][..., 1] - .12) / .38, 0, 1)
    got["normal"][..., 3] = 1
    surface = np.stack([got["form"][..., 0], wear, got["marks"][..., 0], got["marks"][..., 1]], -1)
    for a, name in ((got["normal"], "HouseWood_Normal"), (surface, "HouseWood_Surface")):
        i = bpy.data.images.new(name, SIZE, SIZE, alpha=True)
        i.colorspace_settings.name = "Non-Color"
        i.alpha_mode = "CHANNEL_PACKED"
        i.pixels.foreach_set(a.astype(np.float32).ravel())
        i.filepath_raw = f"{OUT}/{name}.png"
        i.file_format = "PNG"
        i.save()
    print("WOOD done", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    bake()
