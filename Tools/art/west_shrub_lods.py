"""Bake one closed convex foliage volume per spray, retaining the original stems."""
from pathlib import Path
import json
import struct
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from west_clean_shrubs import make, OUT


def export_lod(name):
    source = make(name)
    vertices = []
    faces = []
    paint = []
    colors = source.color_attributes["Paint"].data
    # The ten limbs each carry five sprays of four leaves.
    assert len(source.vertices) == 10 * 312
    for limb in range(10):
        base = limb * 312
        start = len(vertices)
        for i in range(base, base + 12):
            vertices.append(source.vertices[i].co.copy())
            paint.append(tuple(colors[i].color))
        for polygon in source.polygons[limb * 260:limb * 260 + 10]:
            faces.append(tuple(start + i - base for i in polygon.vertices))
        for spray in range(5):
            offset = base + 12 + 60 * spray
            cluster = [source.vertices[i].co.copy() for i in range(offset, offset + 60)]
            origin = sum(cluster[:4], Vector()) / 4
            end = sum(cluster[8:12], Vector()) / 4
            axis = (end - origin).normalized()
            u = axis.cross(Vector((0, 0, 1))).normalized()
            v = axis.cross(u)
            center = sum(cluster, Vector()) / len(cluster)
            # Keep extremal leaves on six sides. Split into near and far halves
            # to retain asymmetry and a full silhouette along the branch.
            rings = []
            along = [(p-center).dot(axis) for p in cluster]
            for half in (False, True):
                ring = []
                for side in (u, v, -u, -v):
                    indices = [i for i, t in enumerate(along) if (t > 0) == half]
                    index = max(indices, key=lambda i: (cluster[i]-center).dot(side))
                    ring.append(len(vertices))
                    extent = max(.016, (cluster[index]-center).dot(side))
                    vertices.append(center + axis * (.53 * (max(along) if half else min(along))) + side * extent)
                    paint.append(tuple(colors[offset + index].color))
                rings.append(ring)
            for which, ring in enumerate(rings):
                index = min(range(60), key=along.__getitem__) if which==0 else max(range(60), key=along.__getitem__)
                apex = len(vertices)
                vertices.append(cluster[index])
                paint.append(tuple(colors[offset + index].color))
                for j in range(4):
                    a,b = ring[j],ring[(j+1)%4]
                    faces.append((apex,b,a) if which==0 else (apex,a,b))
            for j in range(4):
                k=(j+1)%4
                faces.append((rings[0][j],rings[0][k],rings[1][k],rings[1][j]))
    lod = bpy.data.meshes.new(name + '_LOD1')
    lod.from_pydata(vertices, [], faces)
    lod.update()
    assert not lod.validate()
    lod.calc_loop_triangles()
    assert 850 <= len(lod.loop_triangles) <= 1400
    attr = lod.color_attributes.new(name='Paint', type='FLOAT_COLOR', domain='POINT')
    attr.data.foreach_set('color', [channel for rgba in paint for channel in rgba])
    lod.materials.append(source.materials[0])
    for face in lod.polygons:
        face.use_smooth = True
    obj = bpy.data.objects.new(lod.name, lod)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    path = OUT / (obj.name + '.glb')
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format='GLB')
    raw = path.read_bytes()
    gltf = json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    prim, = gltf['meshes'][0]['primitives']
    assert {'COLOR_0','POSITION','NORMAL'} <= prim['attributes'].keys()
    print(name, len(lod.loop_triangles), gltf['accessors'][prim['attributes']['POSITION']]['min'], flush=True)

for species in ('Crowberry','Juniper'):
    export_lod(species)
