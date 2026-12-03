"""Nils head study in the drawn look, from Caesar's Nils Brack model sheet (content/characters/nils-brack/model_sheet.png):
squared skull and jaw, long wedge nose, heavy asymmetric grey brows, half-lidded eyes, squared grey sideburns,
rib-knit rust cap, charcoal-blue collar. Designed shapes from cages and a sculpted sphere, not plain primitives.
  python nils_study.py -- --out DIR [--yaw 20]"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(__file__))
import kit, drawnkit as dk

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d
OUT = arg('--out', '/tmp/nils_study'); os.makedirs(OUT, exist_ok=True)
sc = kit.reset(); kit.output(sc, 1080, 1350, 50)
sc.eevee.taa_render_samples = 8; sc.render.filter_size = 1.5
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = kit.hexc('#6b5a52')
INK = dk.ink_material()
C = lambda h: kit.hexc(h)
skin = dk.toon('skin', C('#d99a76'), thr=-0.35); skin_d = dk.toon('skin_d', C('#c9805f'), thr=-0.35)
grey = dk.toon('grey', C('#9a9690'), thr=-0.2); cap = dk.toon('cap', C('#b8532a'), thr=-0.2)
white = dk.toon('white', C('#ece6d8'), thr=-0.6); dark = dk._em_mat('dark', C('#1f1712'))
shirt = dk.toon('shirt', C('#34424f'), thr=-0.15); sweater = dk.toon('sweater', C('#6a4a34'), thr=-0.15)

R = 0.12
def head_fn(v):
    x, y, z = v.x / R, v.y / R, v.z / R
    a = math.atan2(y, x); rxy = math.hypot(x, y)
    sq = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** (-0.25)
    rxy *= 1 + 0.8 * (sq - 1)
    x, y = rxy * math.cos(a), rxy * math.sin(a)
    if z < 0.15:
        k = 0.15 - z
        x *= 1 + 0.45 * k
        if y < 0: y -= 0.35 * k * (-y)
    x *= 1 - 0.12 * max(0.0, z)
    if y < 0 and z > 0.2: y *= 1 - 0.1 * (z - 0.2)      # sloped brow line
    return Vector((x * R * 0.9, y * R * 0.9, z * R * 1.32))
head = dk.sculpt_sphere('head', R, head_fn, skin)
dk.hull(head, INK, 0.004)

def place(o, tip, toward, roll=0.0):
    d = (Vector(toward) - Vector(tip)).normalized()
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', roll)
    o.location = tip
# nose: long wedge, tip down and forward, wide at the tip, narrow at the bridge
nose = dk.tapered_box('nose', 0.03, 0.026, 0.066, 0.05, 0.1, skin_d, subsurf=1, shear=(0, 0.0))
nose.modifiers.new('bev', 'BEVEL').width = 0.006
place(nose, (0.0, -R * 0.86, 0.04), (0.0, -R * 1.3, -0.04))
dk.hull(nose, INK, 0.003)
# brows: thick grey slabs, the right one lower and angrier (asymmetric, as on the sheet)
for s, tilt, up in ((-1, -14, 0.0), (1, 9, 0.008)):
    b = dk.tapered_box(f'brow{s}', 0.09, 0.045, 0.075, 0.03, 0.032, grey, subsurf=0, shear=(s * 0.012, -0.006))
    bv = b.modifiers.new('bev', 'BEVEL'); bv.width = 0.005; bv.segments = 2
    b.rotation_euler = Euler((math.radians(90), math.radians(tilt * s), math.radians(s * 12)), 'XYZ')
    b.location = (s * 0.047, -R * 0.93, 0.055 + up)
    dk.hull(b, INK, 0.003)
# eyes: half-lidded, small dark iris low in the white
for s in (-1, 1):
    e = kit.cyl(f'eye{s}', 0.016, 0.006, loc=(s * 0.045, -R * 0.96, 0.03), rot=(math.radians(90), 0, 0), seg=32, mat=white, bev=0)
    i = kit.cyl(f'iris{s}', 0.0075, 0.004, loc=(s * 0.043, -R * 0.99, 0.026), rot=(math.radians(90), 0, 0), seg=24, mat=dark, bev=0)
    lid = dk.tapered_box(f'lid{s}', 0.038, 0.012, 0.036, 0.012, 0.018, skin, subsurf=1)
    lid.rotation_euler = (math.radians(90), 0, math.radians(s * 8)); lid.location = (s * 0.045, -R * 0.965, 0.034)
    dk.hull(lid, INK, 0.002)
# mouth: a firm flat line with a slight smirk on one side
m = dk.tapered_box('mouth', 0.05, 0.004, 0.05, 0.004, 0.004, dark, subsurf=0)
m.rotation_euler = (math.radians(90), math.radians(-7), 0); m.location = (0.006, -R * 1.08, -0.07)
# sideburns and ears
for s in (-1, 1):
    sb = dk.tapered_box(f'burn{s}', 0.02, 0.05, 0.016, 0.045, 0.075, grey, subsurf=1)
    sb.location = (s * R * 0.93, -0.01, -0.02); dk.hull(sb, INK, 0.003)
    ear = kit.cyl(f'ear{s}', 0.028, 0.014, loc=(s * R * 1.0, 0.012, 0.01), rot=(0, math.radians(90), 0), seg=32, mat=skin, bev=0.004)
    ear.scale = (1.0, 0.8, 1.25); dk.hull(ear, INK, 0.003)
# cap: rib-knit beanie with a rolled cuff, set back on the head
capm = kit.lathe('cap', [(0.0, 0.17), (0.07, 0.165), (0.11, 0.14), (0.128, 0.1), (0.13, 0.06)], seg=64, mat=cap, angle=180)
capm.location = (0, 0.008, 0.035); capm.rotation_euler = (math.radians(-8), 0, 0)
cuff = kit.lathe('cuff', [(0.128, 0.0), (0.142, 0.012), (0.144, 0.04), (0.132, 0.055)], seg=64, mat=cap, angle=180)
cuff.location = (0, 0.008, 0.06); cuff.rotation_euler = (math.radians(-8), 0, 0)
for o in (capm, cuff): dk.hull(o, INK, 0.004)
# neck, sweater and shirt collar
neck = kit.cyl('neck', 0.075, 0.12, loc=(0, 0.01, -0.15), seg=48, mat=skin, bev=0); dk.hull(neck, INK, 0.004)
sw = kit.cyl('sweater', 0.085, 0.04, loc=(0, 0.01, -0.2), seg=48, mat=sweater, bev=0.006); dk.hull(sw, INK, 0.004)
body = kit.lathe('torso', [(0.0, -0.6), (0.3, -0.6), (0.32, -0.4), (0.3, -0.27), (0.2, -0.21), (0.0, -0.2)], seg=64, mat=shirt, angle=180)
dk.hull(body, INK, 0.006)

yaw = math.radians(float(arg('--yaw', '22')))
cam_t = Vector((0, 0, -0.02)); d = 0.95
cl = cam_t + Vector((math.sin(yaw) * d, -math.cos(yaw) * d, 0.05))
kit.camera('cam', tuple(cl), tuple(cam_t), lens=70)
sc.render.filepath = os.path.join(OUT, f'nils_study_{int(math.degrees(yaw))}.png'); bpy.ops.render.render(write_still=True)
