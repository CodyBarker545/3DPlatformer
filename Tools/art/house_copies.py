"""Edited copies of our three house models, each with a shape and a coat of paint of its own. The originals in Assets/Props/Pieces are only read.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/house_copies.py -- [NAME ...] [paint]

A copy is cut and put together again like a loaf: a slice across the boards taken out makes it a storey lower, a slice between the windows laid in
twice makes it longer. Boards run level, so the cuts do not show. Then parts from house_kit.py are snapped on where windows, stairs or a ramp were.
Writes Game/Assets/Props/VillageHouses/NAME.glb and, with "paint" or when it is not there yet, NAME_Color.png.
"""
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from house_kit import DARK, DOOR, ROOF, TRIM, UPV, WALL, WOOD, Face, House  # noqa: E402,F401
from village_houses import OUT, land  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PIECES = os.path.join(ROOT, "Game/Assets/Props/Pieces")
DEPTH = os.path.join(ROOT, "Game/Assets/Props/VillageArt")
COPIES, PLACES = {}, {}


class Copy:
    """A house model being edited. Axes as in house_kit: x, y level, z up. axis = "x", "y" or "z"."""

    def __init__(s, model):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=f"{PIECES}/{model}.glb")
        s.model, s.solids = model, []
        for o in list(bpy.data.objects):
            if o.type != "MESH":
                continue
            o.data.transform(o.matrix_world)
            if o.name.startswith("Solid"):
                faces = [list(p.vertices) for p in o.data.polygons]
                s.solids.append([o.name, np.array([v.co for v in o.data.vertices]), None if "convcol" in o.name else faces])
            else:
                me = o.data
        n = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get("vector", n)
        me.attributes.new("kept", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", n)
        s.b = bmesh.new()
        s.b.from_mesh(me)
        s.n = s.b.loops.layers.float_vector["kept"]

    def _cut(s, k, at):
        no = Vector((0, 0, 0))
        no[k] = 1
        geom = s.b.verts[:] + s.b.edges[:] + s.b.faces[:]
        bmesh.ops.bisect_plane(s.b, geom=geom, dist=1e-5, plane_co=no * at, plane_no=no)

    def _slab(s, k, a, b):
        return [f for f in s.b.faces if a < f.calc_center_median()[k] < b]

    def _solids(s, k, move):
        for one in s.solids:
            one[1][:, k] = move(one[1][:, k])

    def take_out(s, axis, a, b):
        """The slice from a to b goes, and what is beyond it closes up."""
        k = "xyz".index(axis)
        s._cut(k, a)
        s._cut(k, b)
        bmesh.ops.delete(s.b, geom=s._slab(k, a, b), context="FACES")
        for v in s.b.verts:
            if v.co[k] > (a + b) / 2:
                v.co[k] -= b - a
        s._solids(k, lambda q: np.where(q > b, q - (b - a), np.minimum(q, a)))

    def lay_in(s, axis, a, b, times=1):
        """The slice from a to b is laid in again, so many times, and what is beyond it moves out."""
        k, w = "xyz".index(axis), b - a
        s._cut(k, a)
        s._cut(k, b)
        slab = s._slab(k, a, b)
        beyond = [v for v in s.b.verts if v.co[k] > b - 1e-4 and any(f.calc_center_median()[k] > b for f in v.link_faces)]
        new = []
        for i in range(times):
            got = bmesh.ops.duplicate(s.b, geom=slab)["geom"]
            new.append([g for g in got if isinstance(g, bmesh.types.BMVert)])
        split = {f for f in slab}
        # The rim is shared by the slice and what lies beyond: part them before moving.
        edges = [e for e in s.b.edges if all(abs(v.co[k] - b) < 1e-4 for v in e.verts) and any(f in split for f in e.link_faces) and any(f not in split for f in e.link_faces)]
        bmesh.ops.split_edges(s.b, edges=edges)
        out = {v for f in s.b.faces if f.calc_center_median()[k] > b for v in f.verts}
        fresh = {v for vs in new for v in vs}
        for v in out - fresh:
            v.co[k] += w * times
        for i, vs in enumerate(new):
            for v in vs:
                v.co[k] += w * (i + 1)
        del beyond
        s._solids(k, lambda q: np.where(q > (a + b) / 2, q + w * times, q))

    def bend(s, axis, points):
        """Stretches: points = (from, to), ... and straight between them."""
        k = "xyz".index(axis)
        a, b = zip(*points)

        def move(q):
            q = np.asarray(q, float)
            return np.where(q < a[0], q + b[0] - a[0], np.where(q > a[-1], q + b[-1] - a[-1], np.interp(q, a, b)))
        co = np.array([v.co for v in s.b.verts])
        to = move(co[:, k])
        for v, q in zip(s.b.verts, to):
            v.co[k] = q
        s._solids(k, move)

    def remove(s, low, high, solids=()):
        """Everything wholly inside this box goes, such as the stairs, and the solids with these numbers."""
        for k in range(3):  # Cut what sticks out of the box first, but nothing far from it.
            no = Vector((0, 0, 0))
            no[k] = 1
            for at in (low[k], high[k]):
                near = [f for f in s.b.faces if all(min(v.co[i] for v in f.verts) < high[i] and max(v.co[i] for v in f.verts) > low[i] for i in range(3))]
                bmesh.ops.bisect_plane(s.b, geom=near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts}), dist=1e-5, plane_co=no * at, plane_no=no)
        gone = [f for f in s.b.faces if all(low[i] <= f.calc_center_median()[i] <= high[i] for i in range(3))]
        bmesh.ops.delete(s.b, geom=gone, context="FACES")
        s.solids = [o for o in s.solids if not any(o[0].startswith(f"Solid{n}-") for n in solids)]

    def flip(s):
        """Left becomes right."""
        for v in s.b.verts:
            v.co.x *= -1
        bmesh.ops.reverse_faces(s.b, faces=s.b.faces[:], flip_multires=False)
        for f in s.b.faces:
            for q in f.loops:
                q[s.n].x *= -1
        for one in s.solids:
            one[1][:, 0] *= -1
            if one[2]:
                one[2] = [f[::-1] for f in one[2]]

    def lift(s, up):
        for v in s.b.verts:
            v.co.z += up
        for one in s.solids:
            one[1][:, 2] += up

    def onto(s, h):
        """Joins the copy to the parts of h, and writes both."""
        h.copied = (s.b, s.solids)


def backing(h, axis, ridge, eaves, ends):
    """Roof-coloured planes just under a copy's roof, so that no light shows where slices meet or a chimney stood.
    ridge = (place, height), eaves = two of them, ends = from and to along the ridge."""
    k = 1 if axis == "x" else 0
    at = lambda along, across, z: (along, across, z) if k else (across, along, z)
    for side, z in eaves:
        q = [at(ends[0], side, z), at(ends[1], side, z), at(ends[1], ridge[0], ridge[1]), at(ends[0], ridge[0], ridge[1])]
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0]))
        h.flat(q if n[2] > 0 else q[::-1], ROOF, shade=.8)


def join(h):
    """Runs inside House.finish, after the scene was cleared: the edited model and its solids."""
    b, solids = h.copied
    me = bpy.data.meshes.new(h.name + "Copy")
    b.to_mesh(me)
    me.shade_smooth()
    n = np.empty(len(me.loops) * 3, np.float32)
    me.attributes["kept"].data.foreach_get("vector", n)
    n = n.reshape(-1, 3)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    me.attributes.remove(me.attributes["kept"])
    me.normals_split_custom_set(n)
    me.materials.clear()
    me.materials.append(bpy.data.materials.new("HouseCopy"))
    for p in me.polygons:
        p.material_index = 0
    o = bpy.data.objects.new(h.name + "Copy", me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- paint


def texel_places(model):
    """Where on the original each dot of its picture lies, and which way it faces."""
    if model in PLACES:
        return PLACES[model]
    c = Copy(model)
    me = bpy.data.meshes.new("m")
    c.b.to_mesh(me)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o)
    S = bpy.context.scene
    S.render.engine, S.cycles.samples, S.render.bake.margin = "CYCLES", 1, 12
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    T = m.node_tree
    T.nodes.clear()
    g, e, u, t = (T.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeTexImage"))
    T.links.new(e.outputs[0], u.inputs[0])
    me.materials.clear()
    me.materials.append(m)
    for p in me.polygons:
        p.material_index = 0
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    T.nodes.active = t
    out = []
    for name in ("Position", "True Normal"):
        i = bpy.data.images.new(name, 1024, 1024, float_buffer=True)
        i.colorspace_settings.name = "Non-Color"
        t.image = i
        T.links.new(g.outputs[name], e.inputs[0])
        bpy.ops.object.bake(type="EMIT")
        q = np.empty(1024 * 1024 * 4, np.float32)
        i.pixels.foreach_get(q)
        out.append(q.reshape(1024, 1024, 4)[..., :3].repeat(2, 0).repeat(2, 1))
    PLACES[model] = out
    return out


def noise(p, seed):
    """Soft random bumps in space, 0 to 1."""
    r = np.random.default_rng(seed).uniform(0, 1, (32, 32, 32)).astype(np.float32)
    i = np.floor(p).astype(np.int32)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                out = out + w * r[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]
    return out


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hexa = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def picture(path, size=2048):
    i = bpy.data.images.load(path)
    i.colorspace_settings.name = "Non-Color"
    if i.size[0] != size:
        i.scale(size, size)
    q = np.empty(size * size * 4, np.float32)
    i.pixels.foreach_get(q)
    return q.reshape(size, size, 4)


def repaint(name, model, old, wall, roof, eave, worn=.4, seed=1, trim="cfc9b8", bare="8f8375", bare_wood=()):
    """A new coat over the old picture: walls and roof get colours of their own, paint is gone along the grooves and in weathered patches. old = the paint it had.
    bare_wood = boxes (low, high) on the original that never were painted, such as stairs."""
    c = picture(f"{PIECES}/{model}_Color.png")
    dark = picture(f"{DEPTH}/{model}_Dark.png")[..., 0]
    p, n = texel_places(model)
    col = c[..., :3]
    light = col @ np.array([.3, .5, .2], np.float32)
    top, low = col.max(-1), col.min(-1)
    sat = (top - low) / np.maximum(top, 1e-3)
    way = lambda q: (lambda d: d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-4))(q - q.min(-1, keepdims=True))
    old = hexa(old)
    coat = step(.80, .93, way(col) @ way(old)) * step(.32, .52, sat)
    for low_, high_ in bare_wood:
        coat = coat * (1 - np.all((p > np.array(low_)) & (p < np.array(high_)), -1))
    is_roof = coat * step(eave - .15, eave + .15, p[..., 2]) * step(.25, .4, n[..., 2])
    is_wall = coat * (1 - is_roof)
    white = step(.45, .62, light) * (1 - step(.22, .38, sat)) * (c[..., 3] > .98)
    grain = np.stack([p[..., 0] * 1.1, p[..., 1] * 1.1, p[..., 2] * 5.], -1)
    fine, broad = noise(grain + 40, seed), noise(p * np.array([.4, .4, .6]) + 60, seed + 50)
    smooth_light = light / np.maximum(np.median(light[coat > .8]), .05)
    shade = np.clip(.45 + .55 * smooth_light, .35, 1.35)[..., None]
    fade = (.18 + .5 * broad)[..., None]
    out = col.copy()
    for mask, colour, wear in ((is_wall, hexa(wall), worn), (is_roof, hexa(roof), worn * .35)):
        grey = colour * (1 - fade * .45) + (colour @ np.array([.3, .5, .2]) * 1.2 + .04) * fade * .45
        gone = step(.60, .74, fine * .5 + broad * .35 + (1 - dark) * .30 + (wear - .5) * .45)[..., None] * .8
        painted = grey * shade * (1 - gone) + (hexa(bare) * .72 + colour * .28) * shade * gone
        out = out * (1 - mask[..., None]) + painted * mask[..., None]
    aged = hexa(trim) * np.clip(light / .8, .4, 1.15)[..., None]
    out = out * (1 - white[..., None] * .92) + aged * white[..., None] * .92
    foot = step(eave * .32, 0, p[..., 2] - p[..., 2].min()) * .14 * coat
    out = out * (1 - foot[..., None])
    i = bpy.data.images.new(name, 2048, 2048, alpha=True)
    i.colorspace_settings.name = "Non-Color"
    i.alpha_mode = "CHANNEL_PACKED"
    i.pixels.foreach_set(np.concatenate([np.clip(out, 0, 1), c[..., 3:]], -1).astype(np.float32).ravel())
    i.filepath_raw = f"{OUT}/{name}_Color.png"
    i.file_format = "PNG"
    i.save()
    print("PAINT", name, "wall", round(float(is_wall.mean()), 2), "roof", round(float(is_roof.mean()), 2), "trim", round(float(white.mean()), 2), flush=True)


# ---------------------------------------------------------------- the copies


def copy(x, y, turn, size, eave, base, seed, coat):
    """coat = what repaint() needs."""
    def wrap(make):
        def run(paint):
            name = make.__name__
            if paint or not os.path.exists(f"{OUT}/{name}_Color.png"):
                repaint(name, *coat[:-1], **coat[-1])
            h = House(name, size, seed, eave, lambda u, v, f=land(x, y, turn): f(u, v) - base, 0)
            make(h)
            h.finish(OUT, 0.)
        COPIES[make.__name__] = run
        return run
    return wrap


@copy(-45, 14, 20, (9.8, 4.7), 4.7, 4, 21, ("HouseYellow", "c08a1a", "b9914f", "7c6550", 7.2, dict(worn=.45, seed=3, bare_wood=(((-9, -6, -1), (-3.95, 3, 4.6)), ((-9, -6, -1), (5, -2.62, 5.8)), ((-4, -3, -1), (5, 3, .42))))))
def YellowSmall(h):
    """The yellow house as a one-storey cottage: the upper floor and the stairs are gone, it is longer, with a stone chimney at its end."""
    c = Copy("HouseYellow")
    c.remove((-3.35, -5.4, -1), (3.4, -2.35, 6.9), solids=(9, 10, 11, 12, 13, 14, 15))
    c.remove((-3.75, -5.4, .85), (4.6, -2.62, 6.9))
    c.remove((3.3, -5.4, -1), (4.6, -2.62, 1))
    c.remove((-3.78, -5.4, -1), (-3.3, -2.62, .9))
    c.take_out("z", 4.45, 6.85)
    c.lay_in("x", -1.0, 1.1)
    c.onto(h)
    backing(h, "x", (0, 7.15), ((-3.1, 4.62), (3.0, 4.62)), (-4.1, 6.3))
    front, back, end = Face((0, -1), 2.46), Face((0, 1), 2.36), Face((1, 0), 5.98)
    h.boards(front, -3.5, 5.75, .45, 4.85, .4)  # A new front, where the stairs went up.
    h.run(front, -3.7, 5.9, 4.62, .02, wide=.8)
    for u, wide in ((-1.6, 1), (3.1, 2)):
        h.window(front, u, 2.7, 1.15, 1.35, wide=wide, shutters=wide == 2)
    h.window(back, -3.6, 2.7, 1.1, 1.3)
    h.window(back, .8, 2.7, 1.1, 1.3, lit=False)
    h.window(end, -1.3, 2.7, .95, 1.2)
    h.chimney(6.45, .55, -.4, 8.6, 1.25, code=6)


@copy(-7, 34, -12, (7.6, 4.7), 7.2, 9, 22, ("HouseYellow", "c08a1a", "7d6674", "5c565c", 7.2, dict(worn=.36, seed=8, bare_wood=(((-9, -6, -1), (-3.95, 3, 4.6)), ((-9, -6, -1), (5, -2.62, 5.8)), ((-4, -3, -1), (5, 3, .42))))))
def Plum(h):
    """The yellow house the other way round, a steeper roof, deeper at the back, with a shed leaning there and a chimney through the ridge."""
    c = Copy("HouseYellow")
    c.flip()
    c.bend("y", ((.95, .95), (2.4, 3.9), (3.12, 4.7)))
    c.bend("z", ((7.15, 7.15), (9.75, 11.0)))
    c.onto(h)
    back = Face((0, 1), 3.86)
    h.leanto(back, 1.3, 3.4, 1.9, 2.3, 3.3, window=False)
    for u, z in ((-2.0, 2.6), (-1.9, 5.6), (1.7, 5.6)):
        h.window(back, u, z, 1.05, 1.3, lit=z > 3)
    h.chimney(1.4, .15, 9.6, 12.3, 1.05)


@copy(-52, 40, 30, (9.8, 9.5), 4.0, 9, 23, ("HouseTeal", "0d807a", "8a3d33", "564a48", 4.3, dict(worn=.55, seed=12)))
def RedLong(h):
    """The teal house as a barn: the ramp is gone and two big doors stand there, it is longer, and a cart shed leans on its end."""
    c = Copy("HouseTeal")
    c.remove((2.1, -6.0, -1), (4.7, -2.88, 4.32), solids=(3, 2))
    c.remove((-2.62, -10, -1), (2.12, -2.9, 4.62))
    c.lay_in("x", 2.2, 3.3, 2)
    c.onto(h)
    backing(h, "x", (1.95, 8.55), ((-3.3, 4.32), (7.3, 4.32)), (-4.2, 6.4))
    front = Face((0, -1), 2.80)
    h.flat([front.at(-2.5, -.2, -.12), front.at(2.1, -.2, -.12), front.at(2.1, 4.2, -.12), front.at(-2.5, 4.2, -.12)], DARK, shade=.5)
    h.boards(front, -2.62, 2.2, -.1, 4.15, .42, trim_at=lambda z: (-2.62, 2.2))
    h.boards(front, 2.55, 5.75, .0, 4.3, .5, o=.03)  # New boards where the rain pipe and the ramp's edge left holes.
    for u in (-1.5, 1.1):
        h.put("roof0", (u, -3.22, 4.60), (1, 0, 0), (0, -.62, .78), ROOF, 2.72, .62)
    for u in (-1.18, .72):
        h.door(front, u, .1, 1.72, 3.1, double=True, steps=False)
    h.run(front, -2.8, 6.2, 4.16, .10, wide=.9)
    h.put("frame0", (5.88, -2.76, 2.05), (0, 0, 1), (0, -1, 0), TRIM, 4.3, 1.5, .7)  # The corner, where one could see through.
    h.window(Face((0, -1), 2.86), 4.0, 2.1, 1.0, 1.2)
    h.hoist(front, -.23, 4.75, 1.6, 1.5)
    h.leanto(Face((1, 0), 6.02), 2.0, 5.2, 2.6, 2.3, 3.4)


@copy(66, 22, 8, (6.6, 8.6), 5.4, 14, 24, ("HouseRed", "a01a17", "4f8578", "52605f", 7.75, dict(worn=.3, seed=17, bare_wood=(((-9, -9, -1), (9, 9, 3.36)),))))
def TealHigh(h):
    """The red house on short legs, with one floor instead of two, longer, under a steeper roof, with a porch and stairs in front."""
    c = Copy("HouseRed")
    c.remove((.3, -3.0, 9.0), (2.1, -1.2, 12.2), solids=(12,))
    c.bend("z", ((.05, .05), (2.05, .65)))
    c.take_out("z", 4.3, 6.35)  # The upper floor.
    c.lay_in("y", -.62, .62, 2)
    c.bend("y", ((-9, -10.24), (9, 7.76)))
    c.bend("z", ((4.45, 4.45), (7.6, 8.7)))
    c.onto(h)
    backing(h, "y", (0, 8.35), ((-3.65, 4.4), (3.65, 4.4)), (-4.9, 4.9))
    front = Face((0, -1), 4.62)
    h.porch(front, 0, 4.2, 1.7, 1.75, 4.25, .5)
    h.door(front, 0, 1.8, 1.3, 2.25, steps=False)
    h.chimney(1.2, -3.31, 5.2, 9.3, 1.5)  # Where the old one left a hole.


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [w for w in words if w != "paint"]
    for name in names or COPIES:
        t0 = time.time()
        COPIES[name]("paint" in words)
        print(f"  {time.time() - t0:.0f}s")
