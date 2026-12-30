"""Rendert das Programmsymbol: die drei Völkerwappen auf dunklem Grund. Aufruf: Blender -b --factory-startup -P blender/appicon.py -- ausgabe.png"""
import sys, os, struct, bpy, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[sys.argv.index('--') + 1]; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name, loc, s):
    b = open(os.path.join(root, name + '.impm'), 'rb').read(); o = 12; n = struct.unpack_from('<I', b, 8)[0]
    for _ in range(n):
        l = b[o]; o += 1 + l + 12; nv, ni = struct.unpack_from('<II', b, o); o += 8; vs = [struct.unpack_from('<6f4B2f', b, o + 36 * i) for i in range(nv)]; o += 36 * nv; ix = struct.unpack_from(f'<{ni}H', b, o); o += 2 * ni
        me = bpy.data.meshes.new(name); me.from_pydata([(v[0], -v[2], v[1]) for v in vs], [], [ix[i:i + 3] for i in range(0, ni, 3)]); col = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
        for i, v in enumerate(vs): t = (.10, .22, .62) if v[11] > .5 else tuple((c / 255) ** 2.2 for c in v[6:9]); col.data[i].color = (*t, 1)
        ob = bpy.data.objects.new(name, me); ob.location = loc; ob.scale = (s,) * 3; bpy.context.scene.collection.objects.link(ob); me.materials.append(mat)
mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'; bs = nt.nodes['Principled BSDF']; nt.links.new(a.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .45
load('emblem_roman', (0, 0, .47), 1.0); load('emblem_viking', (-.53, .1, -.43), .95); load('emblem_japan', (.53, .1, -.43), .95)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, .5, 0)); q = bpy.context.object; q.scale = (2.3, .3, 2.3); bpy.ops.object.transform_apply(scale=True); bv = q.modifiers.new('b', 'BEVEL'); bv.width = .14; bv.segments = 16; bv.affect = 'EDGES'; bv.limit_method = 'ANGLE'
pm = bpy.data.materials.new('p'); pm.use_nodes = True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.05, .035, .025, 1); q.data.materials.append(pm)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.75; cam.location = (0, -6, 0); cam.rotation_euler = (math.pi / 2, 0, 0); sc = bpy.context.scene; sc.collection.objects.link(cam); sc.camera = cam
for loc, e, s in (((-3, -4, 4), 500, 2), ((4, -5, 1), 160, 3)): li = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); li.data.energy = e; li.data.size = s; li.location = loc; li.rotation_euler = (__import__('mathutils').Vector((0, 0, 0)) - __import__('mathutils').Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(li)
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
