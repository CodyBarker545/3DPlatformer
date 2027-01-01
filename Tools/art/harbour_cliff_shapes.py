"""Three big shapes for the harbour's west cliff, as grey wedges that can be moved by hand. Blender side.

    blender -b --factory-startup -P Tools/art/harbour_cliff_shapes.py -- start            Makes HarbourCliff_v04.blend once. Stops if it exists.
    blender -b HarbourCliff_v04.blend -P Tools/art/harbour_cliff_shapes.py -- read A      Reads one option as it stands now. Never saves.
    blender -b HarbourCliff_v04.blend -P Tools/art/harbour_cliff_shapes.py -- show        Once, by the maker: adds the broken rock to look at and the climb markers.

The build melts the wedges of an option together and breaks the whole lump along one pile of tilted beds, so wedges stay simple to move. Axes: x east, y north, z up.
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/'Tools/art')); import harbour_cliff_mass as M
BLEND = ROOT/'SourceAssets/Levels/Village/HarbourCliff_v04.blend'; WORK = Path('F:/PlatformerScratch/cliff')
# Wedges: x, y of the middle, wide, deep, foot, top, turn, how far the top is set back, how much narrower the top is.
# Clefts: wide, then points x, y and the height of the floor. They are cut through rock and hill, toward the Start and Road cameras.
OPTIONS = {
 'A': dict(title='A - Sea cliff', hill=.72, host='A1 Great mass, front', sections={'Tall': (-31.5, 50.6, 8), 'Shoulder': (-38.2, 52.4, -9)},
  wedges={'A1 Great mass, front': (-38.5, 63, 25, 27, 2, 31.5, 4, 4, .9), 'A2 Great mass, top': (-44, 71, 22, 22, 14, 37.5, -8, 4, .84), 'A3 West mass': (-65, 61, 23, 25, -2, 26.5, 12, 5, .9), 'A4 West mass, shoulder': (-75, 62, 12, 17, -3, 15, 20, 4, .8),
   'A5 East mass': (-16.5, 69, 15.5, 26, 4, 21.5, -6, 4, .88), 'A6 East mass, back': (-22, 81, 18, 18, 6, 25.5, 6, 4, .84), 'A7 Fallen slab, west': (-58, 47.5, 9, 6, 2, 10.5, 15, 2, .7), 'A8 Fallen slab, middle': (-44, 48.0, 7, 5, 4, 13.5, -18, 1.6, .7), 'A9 Fallen slab, east': (-22.5, 51.2, 5, 4, 6, 13.2, 25, 1, .7)},
  clefts={'Cleft 1, right through': (3.9, [(-22.5, 46, 11), (-25, 56, 11.5), (-30.5, 74, 13.5), (-35, 90, 15), (-42, 112, 8)]), 'Cleft 2, west': (4.4, [(-46.5, 44, 10), (-51.5, 54, 11), (-59, 66, 13), (-72, 82, 12), (-84, 96, 3)])}),
 'B': dict(title='B - Headland', hill=.92, host='B1 Leading buttress', sections={'Tall': (-25.0, 48.6, 8), 'Shoulder': (-31.7, 50.2, -9)},
  wedges={'B1 Leading buttress': (-29.5, 60.4, 18.5, 28, 3, 32.5, 4, 5, .9), 'B2 Buttress, crown': (-31.5, 69, 18, 21, 14, 40, -8, 4.5, .84), 'B3 Shoulder, high': (-56.5, 61, 22, 25, 0, 26, 10, 5.5, .88), 'B4 Shoulder, low': (-68, 59, 17, 20, -2, 17.5, 16, 5, .84),
   'B5 Toe by the sea': (-76, 54, 12, 14, -4, 9.5, 24, 4, .8), 'B6 East slope': (-15.5, 76, 15, 24, 5, 20.5, -6, 9, .74), 'B7 Fallen slab, buttress': (-36.2, 46.2, 6, 5, 4, 12.8, -14, 1.5, .7), 'B8 Fallen slab, west': (-60, 48, 8, 5.5, 2, 10, 20, 2, .7)},
  clefts={'Cleft, buttress from shoulder': (5.2, [(-38, 42, 10), (-41.5, 51, 11), (-47, 62, 12.5), (-54, 76, 14), (-66, 94, 5)])}),
 'C': dict(title='C - Battery hill', hill=.6, host='C1 Crown', lift=7.5, sections={'Tall': (-41, 67.2, 8), 'Shoulder': (-47.7, 68.8, -9)},
  wedges={'C1 Crown': (-47, 79, 33, 24, 10, 40.5, 4, 4, .88), 'C2 Crown, east': (-26.5, 79, 16, 20, 8, 28.5, -10, 4, .86), 'C3 Crown, west': (-67, 74, 15, 20, 4, 25, 14, 5, .84), 'C4 Upper shelf': (-52, 64, 36, 19, 2, 22, 5, 1.6, .97), 'C5 Upper shelf, east': (-20.5, 68, 20, 17, 4, 20.5, -6, 1.6, .96),
   'C6 Lower shelf, west': (-55, 54, 34, 14, 0, 15.8, 7, 1.4, .97), 'C7 Lower shelf, east': (-20, 58.5, 17, 13, 4, 15.4, -4, 1.4, .96), 'C8 Fallen slab, west': (-64, 45.6, 9, 6, 1, 8.5, 16, 2, .7), 'C9 Fallen slab, middle': (-44, 45.6, 7.5, 5, 4, 12.4, -14, 1.5, .7)},
  clefts={'Cleft, through the shelves': (4.4, [(-27.5, 46, 11), (-31, 56, 11.8), (-33.5, 67, 14), (-35, 76, 18), (-37.5, 90, 18), (-43, 106, 8)])})}

def line(name, wide, pts, col):
    m = bpy.data.meshes.new(name); m.from_pydata(pts, [(i, i+1) for i in range(len(pts)-1)], []); o = bpy.data.objects.new(name, m); o['wide'] = wide; col.objects.link(o); o.show_in_front = True; return o
def start():
    assert not BLEND.exists(), f'{BLEND.name} exists. Move wedges there by hand, or save a new number.'
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'Harbour cliff'; ref = bpy.data.collections.new('For reference - leave alone'); s.collection.children.link(ref)
    def grey(name, v): m = bpy.data.materials.new(name); m.diffuse_color = (*v, 1); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*v, 1); return m
    rock, land, wood, cut = grey('Wedge grey', (.5, .5, .49)), grey('Land', (.36, .38, .33)), grey('House', (.45, .36, .28)), grey('Iron Cove section', (.55, .38, .34)); grey('Broken rock', (.56, .55, .53)); grey('Climb marker', (1, .78, .1))
    for k, (key, v) in enumerate(OPTIONS.items()):
        col = bpy.data.collections.new(v['title']); s.collection.children.link(col)
        for i, (name, w) in enumerate(v['wedges'].items()): o = M.wedge(name, *w, 90+k*20+i); o.data.materials.append(rock); col.objects.link(o)
        bpy.context.view_layer.update(); host = bpy.data.objects[v['host']]
        for name, (wide, pts) in v['clefts'].items(): line(f'{key} {name}', wide, pts, col)
        for name, (x, y, turn) in v['sections'].items():      # Light copies of the two rock sections. They go wherever their wedge goes.
            d = np.load(WORK/f'{name}.npz')['v2'].astype(float); hold = {'Tall': (4, -7), 'Shoulder': (-3, -7)}[name]; p = (d-np.array((*hold, 0)))*1.15; m = bpy.data.meshes.new(f'{key} section {name}'); m.from_pydata(p.tolist(), [], np.arange(len(p)).reshape(-1, 3).tolist())
            o = bpy.data.objects.new(f'{key} section {name}', m); m.materials.append(cut); col.objects.link(o); o.location = (x, y, 12.5+v.get('lift', 0)); o.rotation_euler = (0, 0, np.radians(turn)); bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = host; o.matrix_parent_inverse = host.matrix_world.inverted(); o.matrix_world = w
        col['hill'] = v['hill']; col['lift'] = v.get('lift', 0.)
    z = np.load(M.LAND)['z'].astype(float); g = bpy.data.objects.new('Ground and road in front', M.grid_mesh('Front', np.arange(-84, 12.1, .5), np.arange(24, 48.1, .5), z[192:289:2, :385:2])); houses = []
    for n, x, y, h, w, d in (('House, red long', -1, 44, 10, 8, 4), ('House, teal', -31, 28, 8.3, 7, 4)): bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, h+3)); o = bpy.context.object; o.name = n; o.scale = (w, d, 3); houses.append(o)
    bpy.ops.mesh.primitive_cylinder_add(radius=.45, depth=1.5, location=(-18.5, 45.5, 11.9)); o = bpy.context.object; o.name = 'Frog, 1.5 m, at the foot of the climb'; houses.append(o)
    for o in [g]+houses:
        for c in list(o.users_collection): c.objects.unlink(o)
        ref.objects.link(o); o.data.materials.append(wood if o in houses else land); o.hide_select = True
    for name, at, to, lens in (('Whole cliff', (-12, 8, 25), (-39, 60, 20), 26), ('Start', (-14.9, -1.7, 7.35), (-14.9, 8, 4.76), 17.1), ('Road', (-10.4, 27.2, 13), (-14.5, 36, 10.4), 17.1)): c = bpy.data.objects.new('View: '+name, bpy.data.cameras.new(name)); c.location = at; c.rotation_euler = (Vector(to)-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 500; ref.objects.link(c); s.camera = s.camera or c
    sun = bpy.data.objects.new('Sun as in the game', bpy.data.lights.new('Sun', 'SUN')); sun.rotation_euler = Vector((.787, -.418, .454)).to_track_quat('Z', 'Y').to_euler(); sun.data.energy = 3; ref.objects.link(sun)
    bpy.data.texts.new('READ ME').write('Three cliffs in three collections: A, B and C. The eye in the list on the right shows or hides one.\nClick a grey wedge. G moves it, R then Z turns it, S sizes it. The red rock sections follow their wedge; they can also be moved alone.\nThe thin lines are the clefts: move one, or in Edit Mode move its points. Ctrl+S saves. Keep the names.\nThen run in the project folder: python Tools/art/build_harbour_cliff.py B   (or A, or C)\nand reload HarbourStudyCliff.tscn. "Broken rock" shows how it looked when this file was made; only the build makes it anew.\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True); print('saved', BLEND)
def read(key):
    col = next(c for c in bpy.data.collections if c.name.startswith(key+' - ')); out = {'option': key, 'title': col.name, 'hill': col['hill'], 'lift': col['lift'], 'wedges': [], 'clefts': [], 'sections': {}}; dg = bpy.context.evaluated_depsgraph_get()
    for o in sorted(col.objects, key=lambda o: o.name):
        W = o.matrix_world
        if 'section' in o.name: out['sections'][o.name.split()[-1]] = [*W.translation[:2], float(np.degrees(W.to_euler().z))]
        elif 'wide' in o: out['clefts'].append([o.name, o['wide'], [list(W@v.co) for v in o.data.vertices]])
        elif o.type == 'MESH': out['wedges'].append([o.name, [list(W@v.co) for v in o.data.vertices]])
    (WORK/f'shape_{key}.json').write_text(json.dumps(out)); print('READ', col.name, len(out['wedges']), 'wedges', len(out['clefts']), 'clefts')
def show():
    for name, tint in (('Broken rock', (.62, .58, .54, 1)), ('Climb marker', (1, .75, .05, 1)), ('Land', (.5, .48, .42, 1))):      # A file drops materials nothing used yet.
        if name not in bpy.data.materials: bpy.data.materials.new(name).diffuse_color = tint
    for key, v in OPTIONS.items():
        col = bpy.data.collections[v['title']]; sub = bpy.data.collections.new(key+' - to look at, made by the build'); col.children.link(sub); d = np.load(WORK/f'rock_{key}.npz')
        m = bpy.data.meshes.new('rock'); m.from_pydata(d['v'].tolist(), [], d['q'].tolist()); o = bpy.data.objects.new(key+' Broken rock', m); m.materials.append(bpy.data.materials['Broken rock']); sub.objects.link(o); bpy.context.view_layer.objects.active = o; t = o.modifiers.new('thin', 'DECIMATE'); t.ratio = .12
        o.select_set(True); bpy.ops.object.modifier_apply(modifier='thin'); o.hide_select = True; g = bpy.data.objects.new(key+' Ground behind', M.grid_mesh('Ground', d['ax'], d['ay'], d['z'])); g.data.materials.append(bpy.data.materials['Land']); g.hide_select = True; sub.objects.link(g)
        for i, p in enumerate(d['climb']):
            bpy.ops.mesh.primitive_cylinder_add(radius=1.3, depth=.3, location=p-np.array((0, 0, .15))); c = bpy.context.object; c.name = f'{key} climb {i+1}, top at {p[2]:.1f} m'; c.data.materials.append(bpy.data.materials['Climb marker'])
            for q in list(c.users_collection): q.objects.unlink(c)
            sub.objects.link(c)
    for key in 'AC': bpy.context.view_layer.layer_collection.children[OPTIONS[key]['title']].hide_viewport = True
    bpy.ops.wm.save_mainfile(compress=True); print('SHOWN')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; start() if a[0] == 'start' else show() if a[0] == 'show' else [read(k) for k in a[1:]]
