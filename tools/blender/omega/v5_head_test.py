"""Head look test for the v5 style: a faceted head (planar decimation of the model-sheet sculpt) with flat painted
facets, under one strong 45-degree key + rim (HOST_RENDER_RULES 7.12).  blender -b -P v5_head_test.py -- --blend <f> --out <dir>"""
import math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
argv = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
bpy.ops.wm.open_mainfile(filepath=arg('--blend')); OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except TypeError: pass
kit.eevee_quality(sc, 32); kit.output(sc, 1080, 1350, 60)
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
ob = bpy.data.objects['nils_tsg']
for p in ob.data.polygons: p.use_smooth = (arg('--smooth', '0') == '1')
m = ob.data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Roughness'].default_value = 0.72
try: b.inputs['Specular IOR Level'].default_value = 0.25
except Exception: pass
# per-face flat colour: the attribute is point-domain; Eevee interpolates it, so bake the face mean into a face attribute
import numpy as np
me = ob.data; ca = me.color_attributes['paint']
pc = np.zeros(len(me.vertices) * 4, np.float32); ca.data.foreach_get('color', pc); pc = pc.reshape(-1, 4)
fa = me.color_attributes.new('flat', 'FLOAT_COLOR', 'CORNER')
cols = []
for p in me.polygons:
    c = pc[list(p.vertices)].mean(0); cols += [c] * p.loop_total
fa.data.foreach_set('color', np.array(cols, np.float32).ravel())
at = [n for n in nt.nodes if n.type == 'ATTRIBUTE'][0]; at.attribute_name = 'flat'
hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.15; hs.inputs['Value'].default_value = 1.1
nt.links.new(at.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = kit.hexc('#3a3530'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.5
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]; C = sum(bb, Vector()) / 8; H = max(v.z for v in bb) - min(v.z for v in bb)
kit.area('key', tuple(C + Vector((-0.6, -0.7, 0.55))), tuple(C), color='#ffe2c0', power=60, size=0.25)
kit.area('rim', tuple(C + Vector((0.6, 0.6, 0.3))), tuple(C), color='#a8d8f0', power=45, size=0.2)
kit.area('fill', tuple(C + Vector((0.5, -0.8, 0.0))), tuple(C), color='#ffffff', power=10, size=0.6)
for k, yaw in enumerate((0, 35, 80)):
    a = math.radians(yaw); d = 1.25 * H / 0.34
    cam = kit.camera(f'c{k}', tuple(C + Vector((d * math.sin(a), -d * math.cos(a), 0.0))), tuple(C), lens=85)
    sc.camera = cam; sc.render.filepath = os.path.join(OUT, f'head_{k}.png'); bpy.ops.render.render(write_still=True)
