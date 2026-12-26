"""Depth for models we already have: bakes the bumps and the soft dark corners of the detailed Meshy original onto the game model's own picture layout.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/bake_depth.py -- NAME [CACHE_FOLDER]

Writes Game/Assets/Props/VillageArt/NAME_Normal.png and NAME_Dark.png. The game model itself is not touched.

Or makes the game model too, from a raw Meshy file. Give NAME an entry in new_models.py (its size in metres and what to change on it), and it is read from
SourceAssets/Props/Village/NAME_Meshy.glb. Writes NAME.glb, NAME_Color, NAME_Normal and NAME_Dark to Game/Assets/Props/VillageHouses, about two minutes.
Then give it one line in build_dressing.py: see new_house() there.
The originals and their build scripts are in SourceAssets/, which Git does not hold.
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:]
NAME, CACHE = ARGS[0], (ARGS[1:] or [""])[0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_models import MODELS, WARM, blur, step  # noqa: E402
MORE = MODELS.get(NAME)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Game/Assets/Props", "VillageHouses" if MORE else "VillageArt")
PLATFORM = os.path.exists(os.path.join(ROOT, f"SourceAssets/Props/Platforms/{NAME}_Meshy.glb"))
PIECE = NAME == "Wheelbarrow" or os.path.exists(os.path.join(ROOT, f"SourceAssets/Props/Pieces/{NAME}_Meshy.glb"))  # The barrow was cut from another original.
t0 = time.time()


def points(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def fresh():
    """A raw model from Meshy: turned, sized, and a light copy of it with a picture layout of its own."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, f"SourceAssets/Props/Village/{NAME}_Meshy.glb"))
    parts = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in parts:
        o.select_set(True)
    high = bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply()
    p = points(high)
    lo, hi = p.min(0), p.max(0)
    k = np.array(MORE["size"]) / (hi - lo)
    print("DEPTH", NAME, "scale", k.round(2), "uneven by", f"{(k.max() / k.min() - 1) * 100:.0f} %")
    p = (p - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    if "shape" in MORE:
        p = MORE["shape"](p)
    high.data.vertices.foreach_set("co", p.astype(np.float32).ravel())
    high.data.update()
    for m in high.data.materials:  # Its paint as plain light, so that it bakes true.
        T = m.node_tree
        b = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        e, out = T.nodes.new("ShaderNodeEmission"), next(n for n in T.nodes if n.type == "OUTPUT_MATERIAL")
        e.inputs[0].default_value = b.default_value
        if b.is_linked:
            T.links.new(b.links[0].from_socket, e.inputs[0])
        T.links.new(e.outputs[0], out.inputs["Surface"])

    def lighter(name, count):
        o = high.copy()
        o.data = high.data.copy()
        o.name = name
        bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-4)
        bpy.ops.object.mode_set(mode="OBJECT")
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = min(1, count / sum(len(p.vertices) - 2 for p in o.data.polygons))
        bpy.ops.object.modifier_apply(modifier="d")
        o.data.materials.clear()
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        return o
    more = [lighter("Solid-colonly", MORE["solid"])] if MORE["solid"] else []
    low = lighter(NAME, MORE["tris"])
    low.data.uv_layers.new(name="UV")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.003, area_weight=.3)
    bpy.ops.uv.pack_islands(margin=.003)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if "far" in MORE:  # The same picture and layout, far fewer triangles.
        far = low.copy()
        far.data = low.data.copy()
        far.name = NAME + "Far"
        bpy.context.scene.collection.objects.link(far)
        bpy.ops.object.select_all(action="DESELECT")
        far.select_set(True)
        bpy.context.view_layer.objects.active = far
        m = far.modifiers.new("d", "DECIMATE")
        m.ratio = MORE["far"] / MORE["tris"]
        bpy.ops.object.modifier_apply(modifier="d")
        more.append(far)
    return high, [low], more


def known():
    # The original, turned and sized as the build script did it.
    script = os.path.join(ROOT, "SourceAssets/Props", "Pieces/scripts/build_piece.py" if PIECE else "Platforms/scripts/build_platform.py" if PLATFORM else "Wharf/scripts/build_prop.py")
    text = open(script, encoding="utf-8").read()
    text = text[:text.index("# --- Light version" if PIECE else "while low.data.uv_layers")]
    sys.argv = ["x", "--", NAME, "unused"] + ([CACHE] if PIECE and CACHE else [])
    scope = {"__file__": script, "__name__": "x"}
    exec(compile(text, script, "exec"), scope)
    high = scope["high"]
    if PLATFORM:  # What build_platform.py does to the game model at its end.
        bottom = min(v.co.z for v in scope["low"].data.vertices)
        if NAME == "Woodpile":
            for v in high.data.vertices:
                v.co.z += (.29 - v.co.y) * .37 * min(1, max(0, (v.co.z - .60) / .10))
        high.data.transform(Matrix.Diagonal((*scope["SCALE"], 1)) @ Matrix.Translation((0, 0, -bottom)))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, f"Game/Assets/Props/{'Pieces' if PIECE else 'Platforms' if PLATFORM else 'Wharf'}/{NAME}.glb"))
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH" and "convcol" not in o.name and not o.name.startswith("Solid") and o.data.uv_layers]
    for o in new:
        world = o.matrix_world.copy()
        o.parent = None
        o.data.transform(world)
        o.matrix_world = Matrix()
    if not PIECE and not PLATFORM:  # Game props are squeezed into a box or scaled: undo that, so both lie on each other.
        rough = points(scope["low"])
        lo, hi = rough.min(0), rough.max(0)
        mine = np.concatenate([points(o) for o in new])
        a, b = mine.min(0), mine.max(0)
        k = (hi - lo) / (b - a)
        for o in new:
            o.data.transform(Matrix.Translation(lo.tolist()) @ Matrix.Diagonal((*k.tolist(), 1)) @ Matrix.Translation((-a).tolist()))
    return high, new, []


high, new, more = fresh() if MORE else known()
H, L = points(high), np.concatenate([points(o) for o in new])
print("DEPTH", NAME, "original", H.min(0).round(2), H.max(0).round(2), "game", L.min(0).round(2), L.max(0).round(2))
for o in list(bpy.data.objects):
    if o not in new and o != high and o not in more:
        bpy.data.objects.remove(o)

S = bpy.context.scene
S.render.engine = "CYCLES"
S.cycles.device = "CPU"
S.render.threads_mode = "FIXED"
S.render.threads = int(os.environ.get("BAKE_THREADS", 6))  # Fewer when two run side by side.
B = S.render.bake
B.use_selected_to_active = True
size = float((L.max(0) - L.min(0)).max())
B.cage_extrusion = max(0.02, size * 0.008) if PIECE or PLATFORM or MORE else 0.025
B.max_ray_distance = B.cage_extrusion * 2.6
B.margin = 10
PIXELS = 2048 if PIECE or MORE or NAME == "Boat" else 1024
mat = bpy.data.materials.new("Target")
mat.use_nodes = True
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
mat.node_tree.nodes.active = node
ao = bpy.data.materials.new("Dark")
ao.use_nodes = True
T = ao.node_tree
T.nodes.clear()
n, e, u = (T.nodes.new(x) for x in ("ShaderNodeAmbientOcclusion", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
n.inputs["Distance"].default_value = size * 0.045
n.samples = 8
n.only_local = True  # Or the game model and the solid shape, which lie on the original, throw black blots on it.
T.links.new(n.outputs["AO"], e.inputs[0])
T.links.new(e.outputs[0], u.inputs[0])
if MORE:  # Where on the house each dot of the picture lies: for changing its paint.
    at = bpy.data.materials.new("Place")
    at.use_nodes = True
    N = at.node_tree
    N.nodes.clear()
    geo, light, end, spot = (N.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeTexImage"))
    N.links.new(light.outputs[0], end.inputs[0])
    N.nodes.active = spot
    new[0].data.materials.clear()
    new[0].data.materials.append(at)
    B.use_selected_to_active = False
    S.cycles.samples = 1
    bpy.ops.object.select_all(action="DESELECT")
    new[0].select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    where = []
    for output in ("Position", "Normal"):
        image = bpy.data.images.new(output, PIXELS, PIXELS, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        spot.image = image
        N.links.new(geo.outputs[output], light.inputs[0])
        bpy.ops.object.bake(type="EMIT")
        q = np.empty(PIXELS * PIXELS * 4, np.float32)
        image.pixels.foreach_get(q)
        where.append(q.reshape(PIXELS, PIXELS, 4)[..., :3])
    B.use_selected_to_active = True


def picture(image, new=None):
    """The dots of an image, or new ones into it."""
    if new is not None:
        return image.pixels.foreach_set(np.clip(new, 0, 1).astype(np.float32).ravel())
    q = np.empty(PIXELS * PIXELS * 4, np.float32)
    image.pixels.foreach_get(q)
    return q.reshape(PIXELS, PIXELS, 4)


def repaint(image):
    """Lamps behind the panes, where the picture then is see-through, and the model's own changes."""
    q, (p, n) = picture(image), where
    c = q[..., :3]
    if "tint" in MORE:
        c = MORE["tint"](c, p, n)
    lit = np.zeros(c.shape[:2])
    if "lamp" in MORE:
        want = np.array([int(MORE["lamp"][i:i + 2], 16) / 255 for i in (0, 2, 4)])
        lit = np.clip((.36 - np.linalg.norm(c - want, axis=-1)) / .14, 0, 1)
    if "panes" in MORE:
        warm = np.array([int(WARM[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        for low, high_ in MORE["panes"]:
            here = np.all((p > np.array(low)) & (p < np.array(high_)), -1) & (np.abs(n[..., 2]) < .5) & MORE["pane"](c)
            low_z, high_z = low[2], high_[2]
            glow = warm * (1.05 - .35 * step(low_z, high_z, p[..., 2]))[..., None]
            c = np.where(here[..., None], glow, c)
            lit = np.maximum(lit, here)
    image.alpha_mode = "CHANNEL_PACKED"
    picture(image, np.concatenate([c, (1 - .7 * lit)[..., None]], -1))
    print("DEPTH", NAME, "lit", f"{lit.mean() * 100:.2f} % of the picture")
    return c


def cut(image, colour):
    """Lines painted on a flat wall become grooves: the picture's dark lines, as a height, laid into the bumps."""
    me = new[0].data
    me.calc_loop_triangles()
    uv = np.array([[me.uv_layers[0].data[i].uv[:] for i in t.loops] for t in me.loop_triangles])
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    dots = PIXELS * math.sqrt((np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2) / sum(t.area for t in me.loop_triangles))  # To a metre.
    light = blur(colour.mean(-1), .8)
    line = np.clip((blur(light, 7) - light) / .05, 0, 1)
    high_ = -blur(line, 1.3) * MORE["grooves"] * dots
    q = picture(image)
    v, u = np.gradient(high_)
    m = q[..., :3] * 2 - 1
    m[..., 0] -= u
    m[..., 1] -= v
    m /= np.linalg.norm(m, axis=-1, keepdims=True)
    picture(image, np.concatenate([m * .5 + .5, q[..., 3:]], -1))
    print("DEPTH", NAME, "dots to a metre", round(dots), "cut", f"{(line > .3).mean() * 100:.1f} %")


for kind, samples in ((("Color", 1),) if MORE else ()) + (("Normal", 1), ("Dark", 6)):
    if kind == "Dark":
        high.data.materials.clear()
        high.data.materials.append(ao)
        for p in high.data.polygons:
            p.material_index = 0
    image = bpy.data.images.new(kind, PIXELS, PIXELS, alpha=kind == "Color")
    if kind != "Color":
        image.colorspace_settings.name = "Non-Color"
    node.image = image
    S.cycles.samples = samples
    for i, o in enumerate(new):
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.material_index = 0
        B.use_clear = i == 0
        bpy.ops.object.select_all(action="DESELECT")
        high.select_set(True)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type="NORMAL" if kind == "Normal" else "EMIT")
    if kind == "Color":
        colour = repaint(image)
    if kind == "Normal" and MORE and "grooves" in MORE:
        cut(image, colour)
    image.filepath_raw = os.path.join(OUT, f"{NAME}_{kind}.png")
    image.file_format = "PNG"
    image.save()
if MORE:
    bpy.data.objects.remove(high)
    for o in bpy.data.objects:
        o.select_set(True)
    new[0].data.materials.clear()
    new[0].data.materials.append(bpy.data.materials.new(NAME))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"), export_format="GLB", use_selection=True, export_animations=False)
    print("HOUSE", NAME, "triangles", sum(len(p.vertices) - 2 for p in new[0].data.polygons), "metres", (L.max(0) - L.min(0)).round(2))
print("DEPTH done", NAME, f"{time.time() - t0:.0f}s")
