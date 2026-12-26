"""Parts for props that stand beside the frog: carved wood, bent wood, rope, cord, iron, cloth and turned shapes, all in one mesh and one material.

Used by the files in Tools/art/props, one file for each prop, inside background Blender:

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedPot.py -- [folder for a test]

Metres. Blender's axes: x and y level, z up, the foot at z = 0. In Godot a prop's front (-y here) looks toward +z.
It only reads the houses' shared wood pictures. Never run house_wood.py for a prop: that moves every house's wood.
How to make one, with the numbers that worked: Docs/Art/PropRecipe.md.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "Tools/art"))
from house_wood import K, SIZE, PX, SPOT, light, mesh  # noqa: E402

PAINT_A, PAINT_B, PAINT_C, WOOD, ROPE, IRON, CLOTH, DARK, RUBBER, CLOTH_B, CLOTH_C, CLOTH_D = range(12)
MODELS, LOOKS = "Assets/Props/Carved/", "Assets/Materials/Carved/"
X, Y, Z = np.eye(3)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def curve(points, step=.05):
    """A soft line through these points, evenly cut."""
    p = np.array(points, float)
    q = np.concatenate([p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]])
    t = np.linspace(0, 1, 14, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return even(np.concatenate(out + [p[-1:]]), step)


def even(p, step):
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, far[-1], max(2, round(far[-1] / step) + 1))
    return np.stack([np.interp(t, far, p[:, k]) for k in range(p.shape[1])], 1)


def frames(C):
    """Along, and two directions across that do not twist."""
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.cross(T[0], (0, .1, 1) if abs(T[0][2]) < .9 else (1, 0, 0))
    A = np.zeros_like(C)
    for i in range(len(C)):
        a = a - T[i] * (a @ T[i])
        a /= np.linalg.norm(a)
        A[i] = a
    return T, A, np.cross(T, A)


class Prop:
    def __init__(s, name, seed, stands=True):
        """stands: on the ground, which then shades its foot. False for a thing that hangs."""
        s.name, s.stands, s.r = name, stands, np.random.default_rng(seed)
        s.P, s.Q, s.U, s.C, s.T, s.n, s.solids = [], [], [], [], [], 0, []

    def add(s, P, Q, tone, code, uv=None, label="", shade=1.):
        s.P.append(np.asarray(P, float))
        s.Q.append(np.asarray(Q) + s.n)
        s.U.append(np.full((len(Q), 4, 2), .97) if uv is None else uv)
        s.C.append(np.stack([np.broadcast_to(np.clip(tone, 0, 1), len(P)), np.full(len(P), (code + .5) / 16), np.broadcast_to(shade, len(P))], 1))
        s.T += [label] * len(Q)
        s.n += len(P)

    # ---- wood
    def piece(s, name, cut):
        """A carved piece from house_wood.py, cut across every so many metres. All its points at their true size."""
        if cut is None:
            P, Q, uv, N, P0, kinds = light(name)
            return P, Q, uv, N
        t = K[name]
        P, N, Q, kinds, U = t.grid((9, cut), 1)
        kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
        uv = np.zeros((len(Q), 4, 2))
        for k in dict.fromkeys(kinds):
            m = kinds == k
            x, y, lo, turn = SPOT[name, k]
            u = U[Q[m]] - lo
            uv[m] = (np.array([x, y]) + (u[..., ::-1] if turn else u) * PX) / SIZE
        return t.bend(P - N * .004), Q, uv, N

    def wood(s, name, at, along, out, size, code=WOOD, tone=None, cut=None, both=False, path=None, turn_over=None, upright=False):
        """size = (long, thick, wide) in metres. along = the grain, out = the carved side. at = the middle of its thickness.
        both: seen from behind too. path(t from 0 to 1) = (points, outs): the piece is bent along it, and at, along and out are left out.
        upright: a standing board, whose cracks run up it. Then the look's nails_at are heights and half_long is half its height."""
        t = K[name]
        P, Q, uv, N = s.piece(name, cut if path is None else (cut or .14) * t.L / size[0])
        P = P * (np.array(size) / (t.L, t.T, t.W))
        over = bool(s.r.integers(2)) if turn_over is None else turn_over
        if over:
            P = P * (-1, 1, 1)
            Q, uv = Q[:, ::-1], uv[:, ::-1]
        tone = s.r.uniform(.2, .8) if tone is None else tone
        if path is None:
            along, out = unit(along), unit(out)
            W = np.asarray(at, float) + P @ np.stack([along, out, np.cross(along, out)])
        else:
            u = np.clip(P[:, 0] / size[0] + .5, 0, 1)
            C, O = path(u)
            C1, _ = path(np.clip(u + .004, 0, 1))
            C0, _ = path(np.clip(u - .004, 0, 1))
            T = (C1 - C0) / np.linalg.norm(C1 - C0, axis=1, keepdims=True)
            W = C + O * P[:, 1:2] + np.cross(T, O) * P[:, 2:]
        across = path is not None or abs(along[0]) < .7
        s.add(W, Q, tone, code + (0 if upright else .25 if across else -.25), uv, "wood")  # The shader's old wood needs to know which way the grain runs.
        if both and path is None:
            s.wood(name, at, along, -np.asarray(out, float), size, code, tone, cut, upright=upright)
        elif both:
            s.wood(name, None, None, None, size, code, tone, cut, path=lambda u: (path(u)[0], -path(u)[1]))

    # ---- rope and cord
    def rope(s, path, thick=.07, pitch=None, sides=5, step=.05):
        """Three strands twisted along a path of points. thick = the whole rope."""
        C = curve(path, step)
        T, A, B = frames(C)
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        th = np.linspace(0, math.tau, sides, endpoint=False)
        n = len(C)
        for k in range(3):
            ph = math.tau * (far / (pitch or thick * 3.4) + k / 3)
            up = A * np.cos(ph)[:, None] + B * np.sin(ph)[:, None]
            side = np.cross(T, up)
            r = thick * .30 * np.r_[.4, np.ones(n - 2), .4]
            P = (C + up * thick * .25)[:, None] + r[:, None, None] * (up[:, None] * np.cos(th)[None, :, None] + side[:, None] * np.sin(th)[None, :, None])
            crest = np.tile(.5 + .5 * np.cos(th), n)
            s.add(P.reshape(-1, 3), s.tube_quads(n, sides), .1 + .75 * crest + .08 * k, ROPE, label="rope", shade=.45 + .55 * smooth(.05, .7, crest))

    def cord(s, path, thick=.03, sides=5, step=.16, code=ROPE, tone=.62):
        """One plain round line, for nets: too thin for strands to show."""
        C = curve(path, step)
        T, A, B = frames(C)
        th = np.linspace(0, math.tau, sides, endpoint=False)
        P = C[:, None] + thick / 2 * (A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None])
        s.add(P.reshape(-1, 3), s.tube_quads(len(C), sides), tone, code, label="cord")

    @staticmethod
    def tube_quads(n, m):
        i = np.arange(n * m).reshape(n, m)
        j = np.roll(i, -1, 1)
        return np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)

    # ---- iron, and turned or plain shapes
    def turned(s, at, axis, rings, sides=12, code=IRON, edge=None, tone=.2, label="turned"):
        """A round thing: rings = (radius, height along the axis), from its foot up. edge = which rings are rubbed bright."""
        axis = unit(axis)
        a = unit(np.cross(axis, Z if abs(axis[2]) < .9 else X))
        b = np.cross(axis, a)
        th = np.linspace(0, math.tau, sides, endpoint=False)
        P = np.concatenate([np.asarray(at, float) + axis * h + r * (a * np.cos(th)[:, None] + b * np.sin(th)[:, None]) for r, h in rings])
        lit = np.repeat([1. if edge and i in edge else tone for i in range(len(rings))], sides)
        s.add(P, s.tube_quads(len(rings), sides), lit, code, label=label)

    def nail(s, at, out, r=.026, sides=7):
        s.turned(at, out, [(r * 1.05, -.012), (r, .008), (r * .62, .018), (.002, .021)], sides, IRON, (1, 2), .5, "nail")

    def strap(s, points, outs, wide=.10, thick=.022):
        """A flat iron band along a path. Its long edges are rubbed bright."""
        C, O = np.asarray(points, float), np.asarray(outs, float)
        T, _, _ = frames(C)
        W = np.cross(T, O)
        r = thick * .6
        ring = [(-wide / 2, -.01, 0), (-wide / 2, thick - r, 1), (-wide / 2 + r, thick, .75), (wide / 2 - r, thick, .75), (wide / 2, thick - r, 1), (wide / 2, -.01, 0)]
        P = np.concatenate([(C + W * w + O * o)[:, None] for w, o, _ in ring], 1)
        m, n = len(ring), len(C)
        i = np.arange(n * m).reshape(n, m)
        Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        s.add(P.reshape(-1, 3), Q, np.tile([k for _, _, k in ring], n) * .8, IRON, label="iron")

    def sheet(s, grid, code=DARK, tone=.5, both=False, shade=1., label="sheet"):
        """label="cloth" for two thin layers close together: then nothing of it is left out.
        Any smooth sheet: a grid of points (rows, columns, 3). Cloth, a dark lining, the panel of a sail."""
        G = np.asarray(grid, float)
        n, m = G.shape[:2]
        i = np.arange(n * m).reshape(n, m)
        Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        s.add(G.reshape(-1, 3), Q, tone, code, label=label, shade=shade)
        if both:
            s.add(G.reshape(-1, 3), Q[:, ::-1], tone, code, label=label, shade=shade)

    def solid_box(s, middle, size):
        s.solids.append([tuple(np.array(middle) + np.array(size) / 2 * (a, b, c)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)])

    # ---- done
    def finish(s, crook=None, reach=.45, rays=48, darkest=.18):
        """crook(points) = the last bend of the whole thing. reach = how far a neighbour's shade carries.
        Leaves out what nobody can see, works out the soft shade, writes the model and prints what it weighs."""
        P, Q, U, C, T = np.concatenate(s.P), np.concatenate(s.Q), np.concatenate(s.U), np.concatenate(s.C), np.array(s.T)
        P = P if crook is None else crook(P)
        key, inv = np.unique(np.c_[np.round(P, 4), np.repeat(np.arange(len(s.P)), [len(q) for q in s.P])], axis=0, return_inverse=True)  # One point where a piece's own sides meet, so its edges look round.
        inv = inv.ravel()
        first = np.zeros(len(key), int)
        first[inv] = np.arange(len(P))
        P, C, Q = P[first], C[first], inv[Q]
        good = np.array([len(set(q)) > 2 for q in Q.tolist()])
        Q, U, T = Q[good], U[good], T[good]
        whole, faces = [Vector(p) for p in P], Q.tolist()
        if s.stands:
            n, big = len(whole), 6.
            whole += [Vector(p) for p in ((-big, -big, 0), (big, -big, 0), (big, big, 0), (-big, big, 0))]
            faces += [[n, n + 1, n + 2, n + 3]]
        tree = BVHTree.FromPolygons(whole, faces)
        F = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]])
        N = np.zeros_like(P)
        for k in range(4):
            np.add.at(N, Q[:, k], F)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-12
        i = np.arange(rays) + .5
        up, around = 1 - 2 * i / rays, math.pi * (1 + 5 ** .5) * i
        way = np.stack([np.sqrt(1 - up ** 2) * np.cos(around), np.sqrt(1 - up ** 2) * np.sin(around), up], 1)

        def shade(p, n, far):
            """How much of the sky round this point is free: 0 to 1."""
            o, free, all_ = Vector(p + n * .012), 0., 0.
            for w in way[way @ n > .08]:
                k = float(w @ n)
                hit = tree.ray_cast(o, Vector(w), far)
                all_ += k
                free += k * (1. if hit[0] is None else .55 * (hit[3] / far) ** 1.5)
            return free / max(all_, 1e-6)
        middle = P[Q].mean(1)
        keep = np.array([any(shade(k, f, .4) > .02 for k in (m, *(P[q] * .8 + m * .2))) for m, f, q in zip(middle, F, Q)])  # Its middle and near each corner: half a board may lie under a bow.
        keep |= T == "cloth"  # Two thin layers hide each other, and holes would show.
        Q, U, T = Q[keep], U[keep], T[keep]
        C[:, 2] *= [darkest + (1 - darkest) * min(1., shade(p, n, reach) * 1.12) for p, n in zip(P, N)]
        used, inv = np.unique(Q, return_inverse=True)
        P, C, Q = P[used], C[used], inv.reshape(-1, 4)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = mesh(s.name, P, Q, U, {"Color": C}, weld=False)
        o.data.materials.append(bpy.data.materials.new("CarvedProp"))
        out = [o]
        for k, pts in enumerate(s.solids):
            import bmesh
            b = bmesh.new()
            bmesh.ops.convex_hull(b, input=[b.verts.new(p) for p in pts])
            me = bpy.data.meshes.new(f"Solid{k}")
            b.to_mesh(me)
            q = bpy.data.objects.new(f"Solid{k}-convcolonly", me)
            bpy.context.scene.collection.objects.link(q)
            out.append(q)
        for q in out:
            q.select_set(True)
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new("t", "TRIANGULATE")
        m.keep_custom_normals = True
        test = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        folder = test[0] if test else os.path.join(ROOT, "Game", MODELS)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, s.name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=False, export_vertex_color="ACTIVE")
        size = [len(set(q)) - 2 for q in Q.tolist()]
        print("PROP", path, "triangles", sum(size), {k: int(np.array(size)[T == k].sum()) for k in dict.fromkeys(T)}, "from", P.min(0).round(3), "to", P.max(0).round(3), flush=True)


def look(name, folder=None, **numbers):
    """Writes the prop's material. Colours as "rrggbb", three numbers as "v1, 2, 3", numbers as they are; the rest is the shader's own."""
    folder = folder or (sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else os.path.join(ROOT, "Game", LOOKS))
    colour = lambda c: "Color(" + ", ".join(f"{int(c[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4)) + ", 1)"
    value = lambda v: str(v).lower() if isinstance(v, bool) else f"Vector3({v[1:]})" if isinstance(v, str) and v[0] == "v" else colour(v) if isinstance(v, str) else v
    lines = [f"shader_parameter/{k} = {value(v)}" for k, v in numbers.items()]
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".tres"), "w", encoding="utf-8", newline="\n") as f:
        f.write('[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="res://Assets/Materials/Carved/CarvedProp.gdshader" id="1"]\n'
                '[ext_resource type="Texture2D" path="res://Assets/Props/VillageHouses/HouseWood_Normal.png" id="2"]\n[ext_resource type="Texture2D" path="res://Assets/Props/VillageHouses/HouseWood_Surface.png" id="3"]\n\n'
                '[resource]\nshader = ExtResource("1")\nshader_parameter/normal_map = ExtResource("2")\nshader_parameter/surface = ExtResource("3")\n' + "\n".join(lines) + "\n")
