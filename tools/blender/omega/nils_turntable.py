"""Nils Brack turntable in the drawn look: python nils_turntable.py -- --out DIR [--still 1,19,37] [--frames 72]"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
import kit, drawnkit as dk, nils_brack, theo_char

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d
OUT = arg('--out', '/tmp/nils_tt'); os.makedirs(OUT, exist_ok=True)
sc = kit.reset(); kit.output(sc, 1080, 1920, int(arg('--pct', '50')))
sc.eevee.taa_render_samples = 8; sc.render.filter_size = 1.5
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = kit.hexc('#6b5a52')
M = nils_brack.materials()
WHO = arg('--who', 'nils')
N = nils_brack.build(M) if WHO in ('nils', 'both') else None
if WHO in ('theo', 'both'):
    T = theo_char.build(M, pos=(0.75 if WHO == 'both' else 0, 0, 0))
    if N is None: N = T
ROOTS = [N['root']]
if WHO == 'both': N['root'].location.x = -0.5; T['root'].location.x = 0.5; ROOTS = [N['root'], T['root']]
floor = kit.cyl('floor', 1.15 if WHO == 'both' else 0.55, 0.01, loc=(0, 0, -0.005), seg=64, mat=dk.toon('floorm', kit.hexc('#5a4a42'), thr=-1), bev=0)
F = int(arg('--frames', '72')); sc.frame_start, sc.frame_end = 1, F
for f in range(1, F + 1, 2):                      # on twos
    for r_ in ROOTS:
        r_.rotation_euler = (0, 0, math.radians(-30 + 360 * (f - 1) / F)); r_.keyframe_insert('rotation_euler', frame=f)
for r_ in ROOTS:
    for fc in r_.animation_data.action.fcurves if hasattr(r_.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if WHO == 'both': kit.output(sc, 1920, 1080, int(arg('--pct', '50'))); kit.camera('cam', (0.0, -6.4, 1.05), (0, 0, 0.92), lens=50)
elif arg('--close'): kit.output(sc, 1080, 1080, int(arg('--pct', '100'))); kit.camera('cam', (0.0, -4.4, float(arg('--close'))), (0, 0, float(arg('--close'))), lens=260)
else: kit.camera('cam', (0.0, -4.4, 0.95), (0, 0, 0.98), lens=80)
if arg('--still'):
    for s_ in arg('--still').split(','):
        sc.frame_set(int(s_)); sc.render.filepath = os.path.join(OUT, f'tt_{int(s_):03d}.png'); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(OUT, 'f'); sc.frame_step = 2; bpy.ops.render.render(animation=True)
