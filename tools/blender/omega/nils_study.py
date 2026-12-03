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
skin = dk.toon('skin', C('#d99a76'), thr=-0.35); skin_d = dk.toon('skin_d', C('#cf7556'), thr=-0.35)
grey = dk.toon('grey', C('#9a9690'), thr=-0.2); cap = dk.toon('cap', C('#b8532a'), thr=-0.2)
white = dk.toon('white', C('#ece6d8'), thr=-0.6); dark = dk._em_mat('dark', C('#1f1712'))
shirt = dk.toon('shirt', C('#34424f'), thr=-0.15); sweater = dk.toon('sweater', C('#6a4a34'), thr=-0.15)

R = 0.12
def head_fn(v):
    """Unit-sphere point -> Nils's head: long, flat-sided skull, sloped forehead, heavy brow ridge, deep eye sockets,
    high cheekbones, and a wide square jaw with a flat underside and a forward chin."""
    x, y, z = v.x / R, v.y / R, v.z / R
    front = max(0.0, -y)
    x *= 0.76; y *= 0.86; z *= 1.18 if z > 0 else 1.42
    a = math.atan2(y, x); rxy = math.hypot(x, y)
    sq = (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-0.2)
    rxy *= 1 + 0.7 * (sq - 1); x, y = rxy * math.cos(a), rxy * math.sin(a)
    if z < -0.15:                                      # jaw keeps its width and squares off underneath
        k = min(1.0, (-0.15 - z) / 0.9)
        x /= max(0.55, math.cos(math.asin(min(0.99, -v.z / R))) ** 0.0 * (1 - 0.35 * k)) if False else 1.0
        x *= 1 + 0.38 * k
        z = max(z, -1.2)
        y -= 0.2 * k * front
    if z > 0.3: y += 0.28 * (z - 0.3) * front           # forehead slopes back
    if 0.12 < z < 0.42: y -= 0.09 * front * math.sin((z - 0.12) / 0.3 * math.pi)   # brow ridge
    if -0.05 < z < 0.2 and abs(x) > 0.15 and abs(x) < 0.62: y += 0.07 * front * math.sin((z + 0.05) / 0.25 * math.pi)   # sockets
    if -0.35 < z < -0.05 and abs(x) > 0.4: y -= 0.06 * front                       # cheekbones
    return Vector((x * R, y * R, z * R))
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=R)
for v in bm.verts: v.co = head_fn(v.co.copy())
head = kit.from_bm('head', bm, skin, smooth_angle=28)
dk.hull(head, INK, 0.004)

def place(o, tip, toward, roll=0.0):
    d = (Vector(toward) - Vector(tip)).normalized()
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', roll)
    o.location = tip
# nose: a long faceted wedge from the brow ridge to a blunt, squared tip far in front of the face
nv = [(-0.017, -0.004, 0.045), (0.017, -0.004, 0.045), (0.015, 0.03, 0.03), (-0.015, 0.03, 0.03),      # bridge (top)
      (-0.03, -0.075, -0.05), (0.03, -0.075, -0.05), (0.032, -0.01, -0.06), (-0.032, -0.01, -0.06),     # tip front / underside
      (-0.036, -0.03, -0.072), (0.036, -0.03, -0.072)]
nf = [(0, 1, 5, 4), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7), (2, 3, 7, 6), (0, 3, 2, 1), (4, 5, 9, 8), (8, 9, 6, 7)]
bm = bmesh.new(); vs = [bm.verts.new(c) for c in nv]
for f in nf: bm.faces.new([vs[i] for i in f])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
nose = kit.from_bm('nose', bm, skin_d, smooth_angle=20)
nose.location = (0, -R * 0.83, 0.0)
bv = nose.modifiers.new('bev', 'BEVEL'); bv.width = 0.004; bv.segments = 2
dk.hull(nose, INK, 0.003)
# --- features sit ON the sculpted surface: each one is placed by casting a ray at the head from the front
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def surf(x, z, out=0.0):
    hit, loc, nor, _ = head.evaluated_get(dg).ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    if not hit: return Vector((x, -R * 0.9, z)), Vector((0, -1, 0))
    return loc + nor * out, nor
def line(name, pts, w=0.0016, out=0.0012):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, (x, z) in zip(sp.bezier_points, pts):
        p_, _ = surf(x, z, out); bp.co = p_; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(dark)
    return o
# brows: heavy grey tufts, thick at the nose and thinning to a raised point outside; his left one is cocked higher
def brow(name, sx, lift, angle):
    L = 0.085
    v = [(0, -0.018, -0.016), (0, 0.012, -0.016), (0, 0.012, 0.018), (0, -0.018, 0.018),
         (L * 0.55, -0.014, -0.01), (L * 0.55, 0.01, -0.01), (L * 0.55, 0.01, 0.02), (L * 0.55, -0.014, 0.02),
         (L, -0.004, 0.006 + lift), (L, 0.006, 0.006 + lift), (L * 1.02, 0.006, 0.014 + lift), (L * 1.02, -0.004, 0.014 + lift)]
    f = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)]
    bm = bmesh.new(); vs = [bm.verts.new(c) for c in v]
    for ff in f: bm.faces.new([vs[i] for i in ff])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = kit.from_bm(name, bm, grey, smooth_angle=25)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.003; bv.segments = 2
    o.scale = (sx, 1.1, 1.7)
    p0, _ = surf(sx * 0.012, 0.052, 0.006); o.location = p0
    o.rotation_euler = (0, math.radians(-angle) * sx, math.radians(-14) * sx)
    dk.hull(o, INK, 0.003)
    return o
brow('browR', -1, 0.004, -12)      # his right: low and hard
brow('browL', 1, 0.016, -4)        # his left: cocked up
# eyes: small, deep, half-lidded; the iris sits low and looks a little sideways
for sx in (-1, 1):
    c, nor = surf(sx * 0.043, 0.028, -0.004)
    e = kit.cyl(f'eye{sx}', 0.0135, 0.008, loc=tuple(c), rot=(math.radians(90), 0, 0), seg=32, mat=white, bev=0); e.scale = (1.15, 1, 0.8)
    i = kit.cyl(f'iris{sx}', 0.0062, 0.004, loc=tuple(c + Vector((0.004, -0.006, -0.002))), rot=(math.radians(90), 0, 0), seg=24, mat=dark, bev=0)
    lid = dk.tapered_box(f'lid{sx}', 0.036, 0.016, 0.034, 0.014, 0.014, skin, subsurf=1)
    lid.rotation_euler = (math.radians(90), 0, math.radians(sx * 6)); lid.location = tuple(c + Vector((0, -0.004, 0.0035)))
    dk.hull(lid, INK, 0.0018)
    line(f'bag{sx}', [(sx * 0.03, 0.011), (sx * 0.043, 0.007), (sx * 0.056, 0.012)], w=0.001)
# mouth: a firm line, one corner tucked up (the sheet's smirk), plus the drawn folds that give him his age
line('mouth', [(-0.026, -0.098), (-0.008, -0.1), (0.012, -0.099), (0.028, -0.092)], w=0.0021)
line('foldR', [(-0.036, -0.03), (-0.044, -0.062), (-0.036, -0.094)], w=0.0013)
line('foldL', [(0.036, -0.03), (0.046, -0.062), (0.04, -0.09)], w=0.0013)
line('chin', [(-0.012, -0.142), (0.0, -0.146), (0.012, -0.142)], w=0.0012)
line('brow_crease', [(-0.004, 0.064), (-0.002, 0.078)], w=0.001)
# sideburns: long squared grey blocks from under the cap to the jaw line; ears behind them
for sx in (-1, 1):
    hit, loc, nor, _ = head.evaluated_get(dg).ray_cast(Vector((sx * 1.0, -0.035, -0.02)), Vector((-sx, 0, 0)))
    sb = dk.tapered_box(f'burn{sx}', 0.012, 0.022, 0.012, 0.034, 0.085, grey, subsurf=0, shear=(0, 0.004))
    bv = sb.modifiers.new('bev', 'BEVEL'); bv.width = 0.003
    sb.location = (loc.x - sx * 0.002, -0.035, -0.068); sb.rotation_euler = (0, 0, sx * math.radians(-10)); dk.hull(sb, INK, 0.0025)
    hit, loc, nor, _ = head.evaluated_get(dg).ray_cast(Vector((sx * 1.0, 0.012, 0.0)), Vector((-sx, 0, 0)))
    ear = kit.cyl(f'ear{sx}', 0.026, 0.012, loc=(loc.x + sx * 0.004, 0.014, 0.0), rot=(0, math.radians(90), 0), seg=32, mat=skin, bev=0.004)
    ear.scale = (1.0, 0.8, 1.3); dk.hull(ear, INK, 0.003)
# cap: rib-knit beanie with a rolled cuff, set back on the head
capm = kit.lathe('cap', [(0.0, 0.17), (0.07, 0.165), (0.11, 0.14), (0.128, 0.1), (0.13, 0.06)], seg=64, mat=cap, angle=180)
capm.location = (0, 0.008, 0.035); capm.rotation_euler = (math.radians(-8), 0, 0)
cuff = kit.lathe('cuff', [(0.128, 0.0), (0.142, 0.012), (0.144, 0.04), (0.132, 0.055)], seg=64, mat=cap, angle=180)
cuff.location = (0, 0.008, 0.06); cuff.rotation_euler = (math.radians(-8), 0, 0)
for o in (capm, cuff): dk.hull(o, INK, 0.004)
# neck, sweater and shirt collar
neck = kit.cyl('neck', 0.082, 0.1, loc=(0, 0.015, -0.17), seg=48, mat=skin, bev=0); dk.hull(neck, INK, 0.004)
sw = kit.cyl('sweater', 0.085, 0.04, loc=(0, 0.01, -0.2), seg=48, mat=sweater, bev=0.006); dk.hull(sw, INK, 0.004)
body = kit.lathe('torso', [(0.0, -0.6), (0.3, -0.6), (0.32, -0.4), (0.3, -0.27), (0.2, -0.21), (0.0, -0.2)], seg=64, mat=shirt, angle=180)
dk.hull(body, INK, 0.006)

yaw = math.radians(float(arg('--yaw', '22')))
cam_t = Vector((0, 0, -0.03)); d = 0.95
cl = cam_t + Vector((math.sin(yaw) * d, -math.cos(yaw) * d, float(arg('--up', '-0.08'))))
kit.camera('cam', tuple(cl), tuple(cam_t), lens=70)
sc.render.filepath = os.path.join(OUT, f"nils_study_{arg('--yaw', '22')}.png"); bpy.ops.render.render(write_still=True)
