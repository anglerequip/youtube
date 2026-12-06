"""AnglerMind sketch-ad engine (Dec 2026): the Four A.M. v4 shed, Nils Brack and Theo, the drawn pass and the acting
machinery, with everything specific to one skit moved into a scene file (skits/scenes/<name>.py).

  blender -b -P skit.py -- --scene <scene.py> --timeline <timeline.json> --out <dir> [--pct 50] [--samples 12]
        [--frames a,b] [--still f1,f2]

A scene file defines: MOOD (dict), dress(), act(), frame_hook(t), shots(); and optionally NILS_SCREENS, THEO_ITEM,
THEO_SCREENS (lists of (png, from_time)). It runs with this module's globals."""
import json, math, os, sys, wave
import bpy, bmesh
import numpy as np
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit
from kit import hexc

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d
OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)
FPS = int(arg('--fps', '24'))
sc = kit.reset()
kit.output(sc, pct=int(arg('--pct', '50')))
e = sc.eevee
e.taa_render_samples = int(arg('--samples', '16'))
for k, v in (('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 2), ('shadow_step_count', 6),
             ('use_fast_gi', False)):
    try: setattr(e, k, v)
    except Exception: pass
sc.render.filter_size = 1.5
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.0

SCENE = arg('--scene'); exec(open(SCENE, encoding='utf-8').read(), globals())
SCR_DIR = MOOD.get('screens', os.path.join(os.path.dirname(os.path.abspath(SCENE)), '..', 'screens'))
TL = json.load(open(arg('--timeline'))); TL_DIR = os.path.dirname(os.path.abspath(arg('--timeline')))
N = int(math.ceil(TL['total'] * FPS))
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
lines = {l['i']: l for l in TL['lines']}
def ts(i): return lines[i]['start']
def te(i): return lines[i]['start'] + lines[i]['dur']
def wt(i, word):
    for w in lines[i]['words']:
        if w['w'].strip('.,?!').lower().startswith(word.lower()): return lines[i]['start'] + w['s']
    return lines[i]['start']

# ------------------------------------------------------------------------------------------------ materials
def mat(name, col, rough=0.55, metal=0.0, emit=0.0, spec=0.35):
    m = kit.flat(name, col, rough=rough, metal=metal, emit=col if emit else None, emit_strength=emit)
    try: m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    return m
M = dict(
    wall=mat('wall', '#6e4c37', 0.8), batten=mat('batten', '#4a3326', 0.8), floor=mat('floor', '#3e2e24', 0.75),
    beam=mat('beam', '#33241b', 0.8), bench=mat('bench', '#6e4b31', 0.6), rug=mat('rug', '#3f6a6e', 0.9),
    frame=mat('frame', '#2c2019', 0.6), sky=mat('sky', MOOD.get('sky', '#1d2f52'), 1.0, emit=MOOD.get('sky_emit', 0.9)), moon=mat('moon', MOOD.get('moon_col', '#f4eed6'), 1.0, emit=6.0),
    star=mat('star', '#fff8e8', 1.0, emit=8.0), tree=mat('tree', MOOD.get('tree', '#0e1a1a'), 1.0), glass=mat('glass', '#9fb8d8', 0.05),
    clockface=mat('clockface', '#efe8d8', 0.6), ink=mat('ink', '#1e1c1a', 0.5), brass=mat('brass', '#c99a3e', 0.55),
    red=mat('red', '#b6552a', 0.5), shade=mat('shade', '#4c6b3a', 0.5), bulb=mat('bulb', '#ffd9a0', 0.3, emit=25.0),
    pot=mat('pot', '#2b2f33', 0.35, metal=0.4), card=mat('card', '#e2d9ba', 0.7), olive=mat('olive', '#748c3f', 0.6),
    skin_n=mat('skin_n', '#e7b08c', 0.5), skin_t=mat('skin_t', '#f0c39e', 0.5), cheek=mat('cheek', '#e8957f', 0.6),
    eye=mat('eye', '#141414', 0.15, spec=0.8), mouth=mat('mouth', '#5a2424', 0.6), tongue=mat('tongue', '#c86464', 0.6),
    beard=mat('beard', '#cfcac0', 0.85), brow_n=mat('brow_n', '#b8b2a6', 0.85),
    cap=mat('cap', '#d2622e', 0.85), shirt=mat('shirt', '#5e7896', 0.8), overall=mat('overall', '#6f7c3a', 0.8),
    strap=mat('strap', '#59642e', 0.8), boots_n=mat('boots_n', '#3a2a20', 0.6), mug=mat('mug', '#4f86b8', 0.35),
    coffee=mat('coffee', '#2a160c', 0.2),
    beanie=mat('beanie', '#2f9a8f', 0.85), jacket=mat('jacket', '#efc136', 0.5), zip=mat('zip', '#c99c22', 0.5),
    jeans=mat('jeans', '#34476a', 0.8), boots_t=mat('boots_t', '#3d6e3a', 0.55), hair_t=mat('hair_t', '#8a4f2a', 0.8),
    glasses=mat('glasses', '#1c1c1c', 0.3), rod=mat('rod', '#24302a', 0.35), cork=mat('cork', '#c7a172', 0.8),
    nose_t=mat('nose_t', '#e6a083', 0.5),
    reel=mat('reel', '#9aa2a8', 0.3, metal=0.8), phone=mat('phone', '#1b1d20', 0.3), mug2=mat('mug2', '#d9c7a0', 0.35),
)
def screen_mat(png, strength=1.15):
    m = bpy.data.materials.new('screen_' + os.path.basename(png)); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(png if os.path.isabs(png) else os.path.join(SCR_DIR, png))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m
M['screen'] = screen_mat(os.path.join(HERE, '..', '..', '..', 'assets', 'omega', 'solunar_screen.png'))
# ------------------------------------------------------------------------------------------------ shape helpers
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
def sphere(name, r, loc=(0, 0, 0), m=None, scale=(1, 1, 1), seg=48, rings=36, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); kit.link(o); smooth(o)
    if m: me.materials.append(m)
    o.scale = scale; o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def capsule(name, r, length, m, parent=None, loc=(0, 0, 0), r2=None, seg=32, down=True):
    """A rounded tube from its origin along -Z (down=True) for `length`; r2 tapers the far end."""
    r2 = r if r2 is None else r2
    prof = []
    for k in range(7):
        a = math.pi / 2 * k / 6
        prof.append((r2 * math.sin(a), -length - r2 * math.cos(a) + 0.0))
    for k in range(7):
        a = math.pi / 2 * (1 - k / 6)
        prof.append((r * math.sin(a), r * math.cos(a)))
    prof[0] = (0.0, prof[0][1]); prof[-1] = (0.0, prof[-1][1])
    prof = [(max(1e-4, x), z) for x, z in prof]
    o = kit.lathe(name, prof, seg=seg, mat=m, angle=180)
    if not down: o.rotation_euler = (math.pi, 0, 0)
    if parent: o.parent = parent
    o.location = loc
    return o
def lathe(name, prof, m, parent=None, loc=(0, 0, 0), seg=48, scale=(1, 1, 1)):
    o = kit.lathe(name, [(max(1e-4, r), z) for r, z in prof], seg=seg, mat=m, angle=180)
    o.parent = parent; o.location = loc; o.scale = scale
    return o
def rbox(name, size, loc, m, parent=None, bev=0.02, rot=(0, 0, 0)):
    o = kit.box(name, size, loc=loc, rot=rot, mat=m, bev=bev, segs=3)
    if parent: o.parent = parent
    return o
def torus(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, tseg=16):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(tseg):
            b = 2 * math.pi * j / tseg
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        verts.append(ring)
    for i in range(seg):
        for j in range(tseg):
            a, b = verts[i], verts[(i + 1) % seg]
            bm.faces.new((a[j], b[j], b[(j + 1) % tseg], a[(j + 1) % tseg]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); kit.link(o); smooth(o); me.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); kit.link(o); o.parent = parent; o.location = loc
    o.empty_display_size = 0.05
    return o
def face_dir(yaw, pitch):
    return Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
def on_face(o, r, yaw, pitch, k=1.0):
    """Sit a feature on the head sphere, its thin axis (Y) along the surface normal."""
    o.location = face_dir(yaw, pitch) * r * k
    o.rotation_euler = Euler((-pitch, 0, yaw), 'XYZ')
    return o

# ------------------------------------------------------------------------------------------------ the shed
WALL_Y, WALL_X, CEIL = 1.5, 2.1, 2.75
rbox('floor', (2 * WALL_X + 0.4, 4.2, 0.1), (0, -0.4, -0.05), M['floor'], bev=0.0)
rbox('backwall', (2 * WALL_X + 0.4, 0.1, CEIL + 0.2), (0, WALL_Y + 0.05, CEIL / 2), M['wall'], bev=0.0)
rbox('lwall', (0.1, 4.2, CEIL + 0.2), (-WALL_X - 0.05, -0.4, CEIL / 2), M['wall'], bev=0.0)
rbox('rwall', (0.1, 4.2, CEIL + 0.2), (WALL_X + 0.05, -0.4, CEIL / 2), M['wall'], bev=0.0)
rbox('ceiling', (2 * WALL_X + 0.4, 4.2, 0.1), (0, -0.4, CEIL + 0.05), M['beam'], bev=0.0)
for k in range(-6, 7):
    x = k * 0.32
    if not (-1.65 < x < -0.55):
        rbox(f'bat{k}', (0.05, 0.03, CEIL), (x, WALL_Y - 0.01, CEIL / 2), M['batten'], bev=0.006)
for k in range(4):
    rbox(f'beam{k}', (2 * WALL_X, 0.14, 0.16), (0, 1.2 - k * 0.9, CEIL - 0.08), M['beam'], bev=0.01)
rbox('skirt', (2 * WALL_X, 0.04, 0.12), (0, WALL_Y - 0.02, 0.06), M['beam'], bev=0.005)
lathe('rug', [(0.0, 0.0), (0.95, 0.0), (0.97, 0.008), (0.95, 0.016), (0.0, 0.016)], M['rug'], loc=(0.0, -0.1, 0.0), scale=(1.25, 0.8, 1))
# window behind Theo, with a night outside it
WX, WZ, WW, WH = -1.1, 1.55, 1.0, 0.9
for nm, sz, lc in (('wtop', (WW + 0.16, 0.12, 0.08), (WX, WALL_Y - 0.02, WZ + WH / 2 + 0.04)),
                   ('wbot', (WW + 0.26, 0.2, 0.07), (WX, WALL_Y - 0.06, WZ - WH / 2 - 0.035)),
                   ('wl', (0.08, 0.12, WH + 0.1), (WX - WW / 2 - 0.04, WALL_Y - 0.02, WZ)),
                   ('wr', (0.08, 0.12, WH + 0.1), (WX + WW / 2 + 0.04, WALL_Y - 0.02, WZ)),
                   ('wmv', (0.04, 0.06, WH), (WX, WALL_Y, WZ)), ('wmh', (WW, 0.06, 0.04), (WX, WALL_Y, WZ))):
    rbox(nm, sz, lc, M['frame'], bev=0.008)
# cut the hole: the wall behind the window is replaced by four wall pieces
bpy.data.objects.remove(bpy.data.objects['backwall'])
L_ = -WALL_X - 0.2; R_ = WALL_X + 0.2
rbox('bw_l', (WX - WW / 2 - L_, 0.1, CEIL + 0.2), ((L_ + WX - WW / 2) / 2, WALL_Y + 0.05, CEIL / 2), M['wall'], bev=0)
rbox('bw_r', (R_ - (WX + WW / 2), 0.1, CEIL + 0.2), ((R_ + WX + WW / 2) / 2, WALL_Y + 0.05, CEIL / 2), M['wall'], bev=0)
rbox('bw_t', (WW, 0.1, CEIL - (WZ + WH / 2)), (WX, WALL_Y + 0.05, (CEIL + WZ + WH / 2) / 2), M['wall'], bev=0)
rbox('bw_b', (WW, 0.1, WZ - WH / 2), (WX, WALL_Y + 0.05, (WZ - WH / 2) / 2), M['wall'], bev=0)
rbox('skyplane', (8.0, 0.05, 5.0), (WX, WALL_Y + 4.0, 1.5), M['sky'], bev=0)
if MOOD.get('moon', True):
    sphere('moon', 0.32, (WX + 0.9, WALL_Y + 3.9, 2.55), M['moon'], seg=32, rings=16)
import random
RR = random.Random(3)
for k in range(40 if MOOD.get('stars', True) else 0):
    sphere(f'star{k}', RR.uniform(0.012, 0.022), (WX + RR.uniform(-3, 3), WALL_Y + 3.95, RR.uniform(1.6, 3.6)), M['star'], seg=8, rings=6)
for k in range(9):
    x = WX + (k - 4) * 0.55 + RR.uniform(-0.15, 0.15); h = RR.uniform(1.4, 2.2)
    kit.cyl(f'tree{k}', 0.38, h, loc=(x, WALL_Y + 2.6 + RR.uniform(0, 0.6), h / 2 + 0.2), seg=7, mat=M['tree'], bev=0, r2=0.0)
rbox('ground_out', (8, 4, 0.1), (WX, WALL_Y + 2.0, 0.1), M['tree'], bev=0)
# bench along the back wall on Nils's side, with the coffee pot
BX = 1.2
rbox('bench_top', (1.5, 0.6, 0.06), (BX, WALL_Y - 0.32, 0.88), M['bench'], bev=0.012)
for dx in (-0.68, 0.68):
    for dy in (-0.25, 0.25):
        rbox(f'bench_leg{dx}{dy}', (0.06, 0.06, 0.85), (BX + dx, WALL_Y - 0.32 + dy, 0.425), M['bench'], bev=0.006)
rbox('bench_shelf', (1.42, 0.52, 0.04), (BX, WALL_Y - 0.32, 0.25), M['bench'], bev=0.008)
pot = lathe('pot', [(0.0, 0.0), (0.085, 0.0), (0.09, 0.02), (0.08, 0.14), (0.06, 0.2), (0.065, 0.22), (0.0, 0.23)], M['pot'],
            loc=(BX + 0.45, WALL_Y - 0.3, 0.91))
torus('pot_handle', 0.05, 0.012, M['pot'], loc=(BX + 0.55, WALL_Y - 0.3, 1.02), rot=(math.pi / 2, 0, 0))
rbox('tacklebox', (0.38, 0.22, 0.16), (BX - 0.35, WALL_Y - 0.28, 0.99), M['red'], bev=0.015)
rbox('tb_lid', (0.39, 0.23, 0.03), (BX - 0.35, WALL_Y - 0.28, 1.075), M['red'], bev=0.01)
rbox('tb_latch', (0.05, 0.01, 0.04), (BX - 0.35, WALL_Y - 0.395, 1.05), M['brass'], bev=0.003)
# wall clock between them (reads four o'clock, two minutes past by the end)
CLOCK = Vector((0.2, WALL_Y - 0.04, 2.05))
lathe('clock_body', [(0.0, -0.05), (0.2, -0.05), (0.215, -0.03), (0.215, 0.03), (0.2, 0.05), (0.0, 0.05)], M['frame'],
      loc=tuple(CLOCK)).rotation_euler = (math.pi / 2, 0, 0)
cf = kit.cyl('clock_face', 0.185, 0.02, loc=tuple(CLOCK + Vector((0, -0.045, 0))), rot=(math.pi / 2, 0, 0), seg=48, mat=M['clockface'], bev=0)
for k in range(12):
    a = 2 * math.pi * k / 12; L = 0.035 if k % 3 == 0 else 0.018
    rbox(f'tick{k}', (0.012 if k % 3 == 0 else 0.007, 0.006, L),
         tuple(CLOCK + Vector((0.15 * math.sin(a), -0.058, 0.15 * math.cos(a)))), M['ink'], bev=0.001, rot=(0, a, 0))
hands = {}
for nm, L, w in (('hour', 0.095, 0.018), ('minute', 0.14, 0.011)):
    piv = empty(f'h_{nm}', tuple(CLOCK + Vector((0, -0.062 - (0.004 if nm == 'minute' else 0), 0))))
    rbox(f'hand_{nm}', (w, 0.005, L), (0, 0, L / 2 - 0.015), M['ink'], parent=piv, bev=0.002)
    hands[nm] = piv
sphere('clock_pin', 0.012, tuple(CLOCK + Vector((0, -0.07, 0))), M['ink'], seg=16, rings=8)
# barometer above the bench: a clean cartoon dial on a wooden plaque (Caesar, 3 Dec: the brass and lettering version looked buggy)
BARO = Vector((1.55, WALL_Y - 0.04, 1.72))
rbox('baro_plaque', (0.4, 0.03, 0.4), tuple(BARO + Vector((0, 0.005, 0))), M['bench'], bev=0.05)
lathe('baro_rim', [(0.0, -0.02), (0.16, -0.02), (0.172, -0.008), (0.172, 0.008), (0.16, 0.02), (0.0, 0.02)], M['brass'],
      loc=tuple(BARO + Vector((0, -0.03, 0)))).rotation_euler = (math.pi / 2, 0, 0)
kit.cyl('baro_face', 0.142, 0.01, loc=tuple(BARO + Vector((0, -0.048, 0))), rot=(math.pi / 2, 0, 0), seg=64, mat=M['clockface'], bev=0)
FACE_Y = -0.054
for k in range(11):
    a_ = math.radians(-70 + 14 * k); big = k in (0, 5, 10)
    rbox(f'baro_tick{k}', (0.007 if big else 0.005, 0.003, 0.022 if big else 0.013),
         tuple(BARO + Vector((0.112 * math.sin(a_), FACE_Y, 0.112 * math.cos(a_)))), M['ink'], bev=0.001, rot=(0, a_, 0))
# rain on the left, sun on the right: icons instead of small words
r_ = math.radians(-48); c_ = BARO + Vector((0.072 * math.sin(r_), FACE_Y - 0.004, 0.072 * math.cos(r_)))
sphere('baro_drop', 0.016, tuple(c_ + Vector((0, 0, -0.004))), mat('drop', '#4c7680', 0.5), seg=24, rings=16, scale=(1, 0.4, 1))
kit.cyl('baro_drop_tip', 0.0155, 0.022, loc=tuple(c_ + Vector((0, 0, 0.012))), rot=(0, 0, 0), seg=24, mat=M.get('drop') or bpy.data.materials['drop'], bev=0, r2=0.0005).scale = (1, 0.4, 1)
r_ = math.radians(48); c_ = BARO + Vector((0.072 * math.sin(r_), FACE_Y - 0.004, 0.072 * math.cos(r_)))
sun_m = mat('sun', '#e2b23a', 0.5)
kit.cyl('baro_sun', 0.014, 0.004, loc=tuple(c_), rot=(math.pi / 2, 0, 0), seg=32, mat=sun_m, bev=0)
for k in range(8):
    a_ = 2 * math.pi * k / 8
    rbox(f'baro_ray{k}', (0.004, 0.003, 0.008), tuple(c_ + Vector((0.024 * math.sin(a_), 0, 0.024 * math.cos(a_)))), sun_m, bev=0.001, rot=(0, a_, 0))
needle = empty('baro_needle', tuple(BARO + Vector((0, FACE_Y - 0.01, 0))))
rbox('needle', (0.009, 0.004, 0.115), (0, 0, 0.035), M['red'], parent=needle, bev=0.002)
kit.cyl('needle_tip', 0.012, 0.022, loc=(0, 0, 0.1), rot=(0, 0, 0), seg=4, mat=M['red'], bev=0, r2=0.0005).parent = needle
bpy.data.objects['needle_tip'].scale = (1, 0.3, 1)
kit.cyl('baro_pin', 0.016, 0.012, loc=tuple(BARO + Vector((0, FACE_Y - 0.016, 0))), rot=(math.pi / 2, 0, 0), seg=32, mat=M['brass'], bev=0.002)
# a rod rack on the left wall and a pike-shaped sign: quiet set dressing
for k in range(3):
    kit.cyl(f'rack_rod{k}', 0.008, 1.9, loc=(-WALL_X + 0.08, 0.6 - k * 0.14, 1.05), rot=(0, 0.08, 0), seg=12, mat=M['rod'], bev=0)
rbox('rack', (0.06, 0.5, 0.05), (-WALL_X + 0.05, 0.46, 1.6), M['bench'], bev=0.008)
# the hanging lamp over the middle
LAMP = Vector((0.0, 0.35, 2.2))
kit.cyl('lamp_cord', 0.006, CEIL - LAMP.z - 0.1, loc=(LAMP.x, LAMP.y, (CEIL + LAMP.z + 0.1) / 2), seg=8, mat=M['ink'], bev=0)
lathe('lamp_shade', [(0.03, 0.12), (0.05, 0.11), (0.2, -0.02), (0.205, -0.03), (0.19, -0.03), (0.045, 0.1), (0.025, 0.1)],
      M['shade'], loc=tuple(LAMP))
sphere('bulb', 0.045, tuple(LAMP + Vector((0, 0, -0.02))), M['bulb'], seg=24, rings=12)

# ------------------------------------------------------------------------------------------------ outdoor set: a sunny lake
# (Caesar, 4 Dec: the shed felt depressing; the sketches move outside onto a dock on a bright lake)
LAKE = MOOD.get('set') in ('lake', 'beach', 'boat', 'ice')
def build_lake():
    import random as _rd
    R = _rd.Random(5)
    hide = ('floor', 'lwall', 'rwall', 'ceiling', 'skirt', 'rug', 'wtop', 'wbot', 'wl', 'wr', 'wmv', 'wmh', 'bw_', 'skyplane',
            'rack', 'lamp_', 'bulb', 'clock_', 'baro_', 'needle', 'ground_out', 'moon', 'bat', 'beam', 'star', 'tree', 'tick', 'hand_')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(hide):
            o.hide_render = True; o.hide_viewport = True
    # the dock: planks across the view, a back edge with posts, a life ring
    pl = [mat('plank_a', '#c08a55', 0.8), mat('plank_b', '#b07a48', 0.8)]
    k = 0; y = -3.0
    while y < 1.62:
        rbox(f'plank{k}', (4.8, 0.19, 0.07), (R.uniform(-0.04, 0.04), y, -0.035), pl[k % 2], bev=0.008); y += 0.2; k += 1
    post = mat('post', '#8a5a34', 0.8)
    for x in (-2.25, -0.75, 0.75, 2.25):
        kit.cyl(f'dpost{x}', 0.075, 0.95, loc=(x, 1.66, -0.12), seg=16, mat=post, bev=0.01)
    torus('lifering', 0.19, 0.055, mat('lifering', '#f2553c', 0.5), loc=(-1.95, 1.62, 0.2), rot=(math.radians(80), 0, 0), seg=40, tseg=14)
    for a in range(4):
        aa = math.radians(45 + 90 * a)
        rbox(f'lifering_w{a}', (0.07, 0.125, 0.125), (-1.95 + 0.19 * math.cos(aa), 1.62 - 0.035, 0.2 + 0.19 * math.sin(aa)),
             mat('lifering_wh', '#fbf6ea', 0.5), bev=0.02, rot=(math.radians(80), 0, 0))
    # the lake, a few sun glints, the far shore
    water = mat('water', MOOD.get('water', '#2fa6dc'), 0.6)
    rbox('lake_water', (120, 70, 0.02), (0, 30, -0.32), water, bev=0)
    glint = mat('sky_glint', '#e9fbff', 1.0, emit=1.3)
    for g in range(46):
        rbox(f'sky_glint{g}', (R.uniform(0.25, 0.7), 0.035, 0.004), (R.uniform(-9, 9), R.uniform(3.0, 20.0), -0.305), glint, bev=0)
    shore = mat('shore', MOOD.get('shore', '#77c457'), 0.9)
    rbox('shore_strip', (140, 5, 0.5), (0, 26, -0.1), shore, bev=0.1)
    for h in range(7):
        sphere(f'hill{h}', 1.0, (-30 + h * 10 + R.uniform(-2, 2), 31 + R.uniform(0, 4), -1.0), mat(f'hill{h}', ('#5fae48', '#6dbb52', '#58a343')[h % 3], 0.9),
               scale=(R.uniform(7, 10), 4, R.uniform(4, 7)), seg=32, rings=16)
    pine = [mat('tree_pine_a', MOOD.get('tree', '#2f7d45'), 0.9), mat('tree_pine_b', '#3a8f4e', 0.9)]
    for t_ in range(46):
        x = R.uniform(-26, 26); hh = R.uniform(2.0, 4.2)
        kit.cyl(f'tree_p{t_}', hh * 0.28, hh, loc=(x, R.uniform(24.5, 27.5), hh / 2 + 0.1), seg=8, mat=pine[t_ % 2], bev=0, r2=0.0)
    cab = mat('cabin', '#d4523c', 0.7); roof = mat('cabin_roof', '#4a3a36', 0.7)
    rbox('cabin', (2.0, 1.6, 1.4), (-7.5, 24.6, 0.85), cab, bev=0.05)
    rbox('cabin_roof', (2.3, 1.9, 0.18), (-7.5, 24.6, 1.62), roof, bev=0.05)
    rbox('cabin_win', (0.5, 0.05, 0.45), (-7.5, 23.78, 0.95), mat('cabin_win', '#ffe6a6', 0.5), bev=0.02)
    # sky, sun, clouds
    rbox('skyplane2', (240, 0.05, 120), (0, 55, 20), mat('sky_day', MOOD.get('sky', '#8fd0f5'), 1.0, emit=MOOD.get('sky_emit', 1.0)), bev=0)
    sphere('sky_sun', 2.2, (9, 54, 12), mat('sky_sun', '#fff1a8', 1.0, emit=3.0), seg=32, rings=16)
    cloud = mat('sky_cloud', '#ffffff', 1.0, emit=1.15)
    for c in range(9):
        cx, cz = R.uniform(-30, 30), R.uniform(5, 16)
        for b in range(4):
            sphere(f'sky_cloud{c}_{b}', R.uniform(1.4, 2.4), (cx + b * 1.9 - 3, 53, cz + R.uniform(-0.4, 0.6)), cloud, scale=(1.3, 0.3, 0.8), seg=20, rings=12)
if MOOD.get('set') == 'lake':
    build_lake()
elif LAKE:
    exec(open(os.path.join(HERE, 'skit_sets.py'), encoding='utf-8').read(), globals())

dress()
# ------------------------------------------------------------------------------------------------ lighting: lamp + moon
w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = hexc(MOOD.get('world', MOOD.get('sky', '#8fd0f5') if LAKE and MOOD.get('set') != 'lake' else '#141c2c'))
w.node_tree.nodes['Background'].inputs['Strength'].default_value = MOOD.get('world_emit', MOOD.get('sky_emit', 1.0) if LAKE and MOOD.get('set') != 'lake' else 0.6)
lamp = kit.point('lamp', tuple(LAMP + Vector((0, 0, -0.06))), color='#ffc68a', power=170.0, radius=0.06)
kit.area('moonlight', (WX + 0.4, WALL_Y + 1.2, 2.6), (WX + 0.6, -0.5, 0.9), color=MOOD.get('window_light', '#9db5ea'), power=MOOD.get('window_power', 260.0), size=1.0, shape='SQUARE')
FILL = kit.area('fill', (0.0, -3.2, 1.7), (0.0, 0.5, 1.3), color='#a9b9d9', power=170.0, size=2.5)
FILL.data.use_shadow = False   # faces read at phone brightness
kit.area('warm_bounce', (0.0, 0.3, 0.05), (0.0, 0.3, 1.2), color='#ff9f5a', power=15.0, size=1.5)
# ------------------------------------------------------------------------------------------------ characters
# Caesar's Nils Brack sheet and the matching Theo (approved turntables), wrapped in the pivots the acting below drives
import drawnkit as dk, nils_brack, theo_char
class Char:
    pass
def _repivot(obj, centre, parent, name):
    piv = empty(name, tuple(centre), parent)
    for o in (obj if isinstance(obj, (list, tuple)) else [obj]):
        o.parent = piv; o.location = o.location - Vector(centre)
    return piv
def _curve_pts(o):
    return [bp for sp in o.data.splines for bp in sp.bezier_points]
def wrap(P, nm, mouth_curve, brow_objs, eye_groups, mouth_c, open_w):
    c = Char(); c.nm = nm
    c.root, hips, c.chest, c.headc = P['root'], P['hips'], P['chest'], P['head']
    c.head = P['neck']
    # a waist pivot at the hip joint: legs stay planted on the hips, everything above bends with the lean
    c.spine = empty(f'{nm}_spine', (0, 0, 0), hips)
    bpy.context.view_layer.update()
    for o in list(hips.children):
        if o is c.spine: continue
        if o is c.chest:
            o.parent = c.spine; continue
        if o.type in ('MESH', 'CURVE'):
            bb = [Vector(v) for v in o.bound_box]
            zc = sum((o.matrix_local @ v).z for v in bb) / 8.0
            if zc > 0.05: o.parent = c.spine
    hp = P['head']
    c.browR, c.browL = [_repivot(b, b.location if b.type == 'MESH' else
                                 sum((Vector(p.co) for p in _curve_pts(b)), Vector()) / len(_curve_pts(b)), hp, f'{nm}_browpiv{k}')
                        for k, b in enumerate(brow_objs)]
    c.eyes = [_repivot(list(g), g[0].location.copy(), hp, f'{nm}_eyepiv{k}') for k, g in enumerate(eye_groups)]
    c.mouth_line = mouth_curve
    c.mouth_base = [Vector(p.co) for p in _curve_pts(mouth_curve)]
    c.mouth_zc = sum(v.z for v in c.mouth_base) / len(c.mouth_base)
    c.mouth_xc = sum(v.x for v in c.mouth_base) / len(c.mouth_base)
    mo = kit.cyl(f'{nm}_mouthopen', open_w, 0.004, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), seg=32, mat=M['mouth'], bev=0)
    mo.parent = hp; mo.location = mouth_c
    c.mouth_o = mo
    c.arm = {s: P['arm'][s] + ((-1 if s == 'R' else 1),) for s in ('R', 'L')}
    return c

CM = nils_brack.materials()
NP = nils_brack.build(CM, pos=(0.62, 0.15, 0), face=-32, name='nils')
def _o(n): return bpy.data.objects[n]
nm_eyes = [(_o(f'eye{s}'), _o(f'iris{s}'), _o(f'lid{s}')) for s in (-1, 1)]
nm_mouth = _o('mouth')
_mc = sum((Vector(p.co) for p in _curve_pts(nm_mouth)), Vector()) / len(_curve_pts(nm_mouth))
NILS = wrap(NP, 'nils', nm_mouth, [_o('browR'), _o('browL')], nm_eyes, _mc + Vector((0, 0.002, -0.004)), 0.02)
TP = theo_char.build(CM, pos=(-0.62, 0.05, 0), face=30, name='theo')
tm = _o('t_mouth')
_tc = sum((Vector(p.co) for p in _curve_pts(tm)), Vector()) / len(_curve_pts(tm))
THEO = wrap(TP, 'theo', tm, [_o('t_brow-1'), _o('t_brow1')],
            [(_o(f't_eye{s}'), _o(f't_iris{s}'), _o(f't_glint{s}')) for s in (-1, 1)], _tc + Vector((0, 0.003, -0.002)), 0.022)
HAND_S = {'nils': 2.0, 'theo': 1.7}
FX = MOOD.get('fx', False)
if FX:
    exec(open(os.path.join(HERE, 'skit_fx.py'), encoding='utf-8').read(), globals())


# props: Theo's rod (right hand), Nils's mug (right hand) and phone (left hand), Theo's own mug for the ending
def make_rod():
    piv = empty('rod_piv', parent=THEO.arm['R'][2])
    g = empty('rod_g', parent=piv)
    kit.cyl('rod_cork', 0.016, 0.26, loc=(0, -0.03, 0), rot=(math.pi / 2, 0, 0), seg=16, mat=M['cork'], bev=0.003).parent = g
    blank = kit.cyl('rod_blank', 0.009, 1.55, loc=(0, -0.92, 0), rot=(math.pi / 2, 0, 0), seg=12, mat=M['rod'], bev=0, r2=0.003)
    blank.parent = g
    reel = empty('reel_g', (0, 0.06, 0.035), g)
    kit.cyl('reel_spool', 0.035, 0.03, loc=(0, 0, 0.0), rot=(0, math.pi / 2, 0), seg=24, mat=M['reel'], bev=0.003).parent = reel
    kit.cyl('reel_foot', 0.006, 0.03, loc=(0, 0, -0.022), seg=8, mat=M['reel'], bev=0).parent = reel
    sphere('lure', 0.018, (0, -1.68, 0.0), M['red'], scale=(0.6, 1.8, 0.6), seg=16, rings=10, parent=g)
    return piv
ROD = make_rod()
def make_mug(nm, m, parent):
    g = empty(f'{nm}_g', parent=parent)
    body = lathe(f'{nm}_body', [(0.0, 0.0), (0.05, 0.0), (0.055, 0.01), (0.055, 0.11), (0.048, 0.11), (0.046, 0.02), (0.0, 0.02)],
                 m, parent=g, loc=(0, 0, 0))
    lathe(f'{nm}_coffee', [(0.0, 0.0), (0.047, 0.0), (0.0, 0.0005)], M['coffee'], parent=g, loc=(0, 0, 0.095))
    torus(f'{nm}_handle', 0.032, 0.011, m, parent=g, loc=(0.062, 0, 0.055), rot=(math.pi / 2, 0, 0), seg=24, tseg=10)
    return g
MUG_PIV = empty('mug_piv'); MUG_PIV.scale = (1.3, 1.3, 1.3)
MUG = make_mug('mug', M['mug'], MUG_PIV)
MUG.location = (0, 0, -0.05)
PHONE = empty('phone_g')
rbox('phone_body', (0.075, 0.009, 0.15), (0, 0, 0), M['phone'], parent=PHONE, bev=0.008)
scr = bpy.data.meshes.new('screen'); scr.from_pydata([(-0.033, 0, -0.066), (0.033, 0, -0.066), (0.033, 0, 0.066), (-0.033, 0, 0.066)], [], [(0, 1, 2, 3)])
scr.uv_layers.new(); uv = scr.uv_layers[0].data
for k, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[k].uv = (u, v)
SCR = bpy.data.objects.new('screen', scr); kit.link(SCR); scr.materials.append(M['screen']); SCR.parent = PHONE; SCR.location = (0, -0.0052, 0)
MUG2_PIV = empty('mug2_piv')
MUG2 = make_mug('mug2', M['mug2'], MUG2_PIV)
MUG2.location = (0, 0, -0.05)

# ------------------------------------------------------------------------------------------------ the drawn pass
def _hex_lin(c):
    return tuple(c[:3])
SHADOW_TINT = MOOD.get('shadow', (0.58, 0.55, 0.74))        # cool, slightly violet shade, like a painted night shadow
INK = bpy.data.materials.new('ink_line'); INK.use_nodes = True
_n = INK.node_tree.nodes; [_n.remove(x) for x in list(_n)]
_e = _n.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (0.035, 0.022, 0.016, 1); _e.inputs['Strength'].default_value = 1.0
_o = _n.new('ShaderNodeOutputMaterial'); INK.node_tree.links.new(_e.outputs[0], _o.inputs[0])
INK.use_backface_culling = True
try: INK.use_backface_culling_shadow = True
except Exception: pass
def toonify(m):
    if m is INK or not m.use_nodes: return
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if b is None: return
    base = tuple(b.inputs['Base Color'].default_value)
    emit = b.inputs['Emission Strength'].default_value if 'Emission Strength' in b.inputs else 0.0
    for x in list(nt.nodes): nt.nodes.remove(x)
    N_, L_ = nt.nodes, nt.links
    out = N_.new('ShaderNodeOutputMaterial'); em = N_.new('ShaderNodeEmission'); L_.new(em.outputs[0], out.inputs[0])
    if emit and emit > 0.5:
        em.inputs['Color'].default_value = base; em.inputs['Strength'].default_value = min(emit, 3.0); return
    # one painted key direction instead of the scene lights: clean, deterministic shadow shapes, no sampling noise
    geo = N_.new('ShaderNodeNewGeometry')
    dot = N_.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = KEY
    L_.new(geo.outputs['Normal'], dot.inputs[0])
    ramp = N_.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0, 0, 0, 1)
    thr = FACE_T if m.name.startswith(FACE_MATS) else TOON_T
    E[1].position = 0.5 + thr * 0.5; E[1].color = (1, 1, 1, 1)
    mr = N_.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L_.new(dot.outputs['Value'], mr.inputs['Value']); L_.new(mr.outputs['Result'], ramp.inputs[0])
    mix = N_.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (base[0] * SHADOW_TINT[0], base[1] * SHADOW_TINT[1], base[2] * SHADOW_TINT[2], 1)
    mix.inputs['B'].default_value = base
    L_.new(ramp.outputs['Color'], mix.inputs['Factor']); L_.new(mix.outputs['Result'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
FACE_MATS = ('skin', 'cheek', 'beard', 'brow', 'nose', 'mouth', 'hair')
FACE_T = -0.75
TOON_T = float(arg('--toon', '-0.15'))   # dot(normal, key) below this is shade
KEY = tuple(Vector((-0.45, -0.55, 0.7)).normalized())   # from the lamp side, toward the lens, from above
for m in list(bpy.data.materials): toonify(m)
for l in bpy.data.lights: l.use_shadow = False
def line_w(o):
    n = o.name
    if n.startswith(('nils_', 'theo_')): return 0.008
    if n.startswith(('wall', 'floor', 'ceil', 'beam', 'bat', 'win', 'rug')): return 0.012
    return 0.006
SKIP = ('eye', 'pupil', 'glint', 'hl', 'glass', 'lens', 'mouth', 'tongue', 'cheek', 'brow', 'star', 'sky', 'moon', 'tree',
        'tick', 'hand_', 'needle', 'baro_t', 'baro_ray', 'baro_drop', 'baro_sun', 'screen', 'phone_scr', 'bulb', 'cord', 'zip', 'button')
for o in list(bpy.data.objects):
    if o.type != 'MESH' or any(k in o.name.lower() for k in SKIP): continue
    if any(md.type == 'SOLIDIFY' for md in o.modifiers) or o.name.startswith(('nils', 'theo', 't_')): continue
    dim = max(o.dimensions) if o.dimensions else 0
    if dim < 0.035: continue
    me = o.data
    if INK.name not in [mm.name for mm in me.materials if mm]: me.materials.append(INK)
    sol = o.modifiers.new('ink', 'SOLIDIFY')
    sol.thickness = line_w(o) / max(1e-4, max(o.scale)); sol.offset = 1.0; sol.use_flip_normals = True; sol.use_rim = False
    sol.material_offset = len(me.materials) - 1; sol.use_quality_normals = True
# a painted contact shadow under each character instead of a cast shadow
BLOB = bpy.data.materials.new('blob'); BLOB.use_nodes = True
_n = BLOB.node_tree.nodes; [_n.remove(x) for x in list(_n)]
_e = _n.new('ShaderNodeEmission'); _e.inputs['Color'].default_value = (0.012, 0.010, 0.014, 1)
_t = _n.new('ShaderNodeBsdfTransparent'); _mx = _n.new('ShaderNodeMixShader'); _mx.inputs[0].default_value = 0.55
_o = _n.new('ShaderNodeOutputMaterial')
BLOB.node_tree.links.new(_t.outputs[0], _mx.inputs[1]); BLOB.node_tree.links.new(_e.outputs[0], _mx.inputs[2]); BLOB.node_tree.links.new(_mx.outputs[0], _o.inputs[0])
try: BLOB.surface_render_method = 'BLENDED'
except Exception: BLOB.blend_method = 'BLEND'
for ch in (NILS, THEO):
    bo = kit.cyl(f'{ch.root.name}_blob', 0.24, 0.002, loc=(0, 0, 0.004), seg=48, mat=BLOB, bev=0)
    bo.parent = ch.root; bo.scale = (1.0, 0.75, 1.0)
# ------------------------------------------------------------------------------------------------ voice envelopes
def envelope(who):
    env = np.zeros(N + 2)
    for L in TL['lines']:
        if L['who'].lower() != who: continue
        wv = wave.open(os.path.join(TL_DIR, L['wav'])); sr = wv.getframerate()
        y = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        hop = sr // FPS
        for k in range(len(y) // hop):
            f = int(round(L['start'] * FPS)) + k
            if f < len(env): env[f] = max(env[f], float(np.sqrt(np.mean(y[k * hop:(k + 1) * hop] ** 2))))
    env = env / (np.percentile(env[env > 0], 95) if np.any(env > 0) else 1)
    sm = np.convolve(env, [0.25, 0.5, 0.25], mode='same')
    return np.clip(sm, 0, 1.2)
ENV = {'nils': envelope('nils'), 'theo': envelope('theo')}

# ------------------------------------------------------------------------------------------------ key-pose acting
def smoother(u): u = min(1.0, max(0.0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def back(u, s=1.6):
    u = min(1.0, max(0.0, u)) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
class Track:
    def __init__(self, v0): self.keys = [(-10.0, v0, 'io', 0.3)]
    def k(self, t, v, ease='io', dur=0.3):
        """reach value v at time t, the move taking `dur` seconds before it"""
        self.keys.append((t, v, ease, dur)); self.keys.sort(key=lambda x: x[0]); return self
    def __call__(self, t):
        v = self.keys[0][1]
        for (tk, vk, ease, dur) in self.keys[1:]:
            if t >= tk - dur:
                u = (t - (tk - dur)) / dur if dur > 0 else 1.0
                f = back(u) if ease == 'back' else smoother(u)
                v = tuple(a + (b - a) * f for a, b in zip(v, vk)) if isinstance(v, tuple) else v + (vk - v) * f
        return v
def pose_tracks(defaults):
    return {k: Track(v) for k, v in defaults.items()}
# channels: lean (fwd deg), side (deg), yaw/pitch/tilt (head deg), armR/armL (fwd, out, elbow), prop (deg),
# brows (raise 0..1), browtilt (worried + / angry -), lid (1 open .. 0 shut), bounce (m), smile (0..1)
NT = pose_tracks(dict(lean=0.0, side=0.0, yaw=0.0, pitch=0.0, tilt=0.0, armR=(-40.0, 10.0, -62.0), armL=(-6.0, 10.0, -14.0),
                      mug=0.0, brows=0.0, browtilt=0.0, lid=0.85, bounce=0.0, smile=0.15, phone=0.0))
TT = pose_tracks(dict(lean=0.0, side=0.0, yaw=0.0, pitch=0.0, tilt=0.0, armR=(-22.0, 14.0, -70.0), armL=(-6.0, 9.0, -12.0),
                      rod=-6.0, brows=0.4, browtilt=0.0, lid=1.0, bounce=0.0, smile=0.6, mug2=0.0))
def look_target(who, t):
    """listeners watch the speaker; speakers favour the listener with a touch toward the lens"""
    return None
SPEAKER = []
for L in TL['lines']: SPEAKER.append((L['start'], L['start'] + L['dur'], L['who'].lower()))
def talking(who, t):
    return any(a - 0.05 <= t <= b for a, b, w_ in SPEAKER if w_ == who)

BLINKS = MOOD.get('blinks') or {'nils': [1.2 + 3.7 * k for k in range(14)], 'theo': [1.9 + 3.3 * k for k in range(16)]}
def blink(who, t):
    v = 1.0
    for b in BLINKS[who]:
        d = abs(t - b)
        if d < 0.09: v = min(v, d / 0.09)
    return v

V2 = bool(MOOD.get('v2'))
# stressed words (written in capitals in the script) get a body accent: a fast hit on the word, a soft settle after it
ACCENTS = {'nils': [], 'theo': []}
for _L in TL['lines']:
    for _w in _L['words']:
        _raw = _w['w'].strip('.,?!:;')
        if len(_raw) >= 2 and _raw.isupper(): ACCENTS[_L['who'].lower()].append(_L['start'] + _w['s'] + 0.06)
def accent(who, t):
    v = 0.0
    for tw in ACCENTS[who]:
        u = t - tw
        if -0.09 < u < 0: v = max(v, (u + 0.09) / 0.09)
        elif 0 <= u < 0.45: v = max(v, (1 - u / 0.45) ** 2)
    return v
def apply(c, T, f, t, who):
    s = math.sin
    env = ENV[who][f] if f < len(ENV[who]) else 0.0
    talk = talking(who, t)
    breath = 0.012 * s(2 * math.pi * t / (3.6 if who == 'nils' else 3.0))
    c.root.location.z = T['bounce'](t)
    acc = 0.0
    if V2:
        acc = accent(who, t)
        if not hasattr(c, 'root0'): c.root0 = (tuple(c.root.location), c.root.rotation_euler.z)
        q = T['sq'](t) + 0.06 * acc - 0.5 * breath * 0
        c.root.location = (c.root0[0][0] + T['rx'](t), c.root0[0][1] + T['ry'](t), T['bounce'](t) + 0.02 * acc)
        c.root.rotation_euler.z = c.root0[1] + math.radians(T['ryaw'](t))
        c.root.scale = (1 / math.sqrt(1 + q), 1 / math.sqrt(1 + q), 1 + q)
    elif who == 'theo' and t < ts(2) - 0.1:                     # eager bouncing on his toes
        c.root.location.z = 0.03 * max(0.0, s(2 * math.pi * 2.2 * t))
    idle = 0.0 if (talk or not V2) else 1.0
    c.spine.rotation_euler = (math.radians(T['lean'](t) + 3.5 * acc) + breath * 0.5,
                              math.radians(T['side'](t) + idle * 1.1 * s(0.9 * t + (0.7 if who == 'nils' else 2.9))), 0)
    c.chest.scale = (1 + breath * 0.3, 1 + breath * 0.3, 1 + breath * 0.15)
    nod = 0.0
    if talk:
        nod = 3.5 * env * s(2 * math.pi * 1.6 * t)
    c.head.rotation_euler = Euler((math.radians(T['pitch'](t) + nod + 7.0 * acc), math.radians(T['tilt'](t) + idle * 1.3 * s(1.3 * t + (1.1 if who == 'nils' else 0.2))),
                                   math.radians(T['yaw'](t) + 1.5 * s(0.7 * t + (0 if who == 'nils' else 2)))), 'XZY')
    for side in ('R', 'L'):
        fwd, out, elb = T['arm' + side](t)
        sh, el, ha, sx = c.arm[side]
        sh.rotation_euler = (math.radians(fwd), math.radians(out) * (-sx), 0)
        el.rotation_euler = (math.radians(elb), 0, 0)
        ha.rotation_euler = (math.radians(-elb * 0.15), 0, 0)
    # eyes: lids are vertical scale of the dot eyes, blinks multiply in
    lid = max(0.06, min(1.2, T['lid'](t) * blink(who, t)))
    for ep in c.eyes: ep.scale = (1.0, 1.0, lid)
    if V2:
        ex = T['eyex'](t)
        for ep in c.eyes:
            if ep.get('x0') is None: ep['x0'] = ep.location.x
            ep.location.x = ep['x0'] + 0.009 * ex
    br = T['brows'](t) + 0.6 * acc; bt = T['browtilt'](t)
    for bp, sx in ((c.browR, -1), (c.browL, 1)):
        base = bp.get('base')
        if base is None:
            bp['base'] = tuple(bp.location); base = bp['base']
        bv = Vector(base)
        bp.location = bv + Vector((0, 0, (0.034 if who == 'nils' else 0.011) * br))
        rot = bp.get('rot0')
        if rot is None: bp['rot0'] = tuple(bp.rotation_euler); rot = bp['rot0']
        bp.rotation_euler = Euler((rot[0], rot[1] + sx * math.radians(26 * bt), rot[2]), 'XYZ')
    sm = T['smile'](t)
    op = min(1.0, env * 1.25) if talk else 0.0
    # the drawn mouth line bends: smile lifts the corners, a negative smile turns them down; talking opens a dark shape under it
    curv = (0.35 + 1.1 * sm) if who == 'nils' else (sm / 0.6)
    wid = 1.0 + 0.18 * sm - 0.12 * op
    for bp_, b0 in zip(_curve_pts(c.mouth_line), c.mouth_base):
        bp_.co = Vector((c.mouth_xc + (b0.x - c.mouth_xc) * wid, b0.y, c.mouth_zc + (b0.z - c.mouth_zc) * curv - 0.006 * op))
    o_ = max(0.0001, op)
    c.mouth_o.scale = (wid * (0.75 + 0.25 * o_), 0.95 * o_, 1.0)
    if hasattr(c, 'mfx'):
        set_mouth(c, who, f, t, op, sm)

def key_mouths(f):
    for c in (NILS, THEO):
        for bp_ in _curve_pts(c.mouth_line):
            bp_.keyframe_insert('co', frame=f); bp_.keyframe_insert('handle_left', frame=f); bp_.keyframe_insert('handle_right', frame=f)
def key_all(objs, f):
    for o in objs:
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)

def anim_objs(c):
    out = [c.root, c.spine, c.chest, c.head, c.mouth_o, c.browR, c.browL] + c.eyes
    for side in ('R', 'L'): out += list(c.arm[side][:3])
    return out
NOBJ, TOBJ = anim_objs(NILS), anim_objs(THEO)
PROPS = [ROD, MUG_PIV, PHONE, MUG2_PIV, needle, hands['hour'], hands['minute']]
# ---- Theo's left-hand item (phone or box) and the screens on both phones
def screen_planes(parent, items, w=0.066, h=0.132, y=-0.0052):
    out = []
    for png, t0 in items:
        me = bpy.data.meshes.new('scr'); me.from_pydata([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(); uv = me.uv_layers[0].data
        for k, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[k].uv = (u, v)
        o = bpy.data.objects.new('scr_' + os.path.basename(png), me); kit.link(o); me.materials.append(screen_mat(png)); o.parent = parent; o.location = (0, y, 0)
        out.append((o, t0))
    return out
bpy.data.objects.remove(SCR)
N_SCR = screen_planes(PHONE, globals().get('NILS_SCREENS', [(os.path.join(HERE, '..', '..', '..', 'assets', 'omega', 'solunar_screen.png'), 0.0)]))
THEO_ITEM = globals().get('THEO_ITEM')
TITEM = empty('theo_item')
T_SCR = []
if THEO_ITEM == 'phone':
    rbox('tphone_body', (0.075, 0.009, 0.15), (0, 0, 0), M['phone'], parent=TITEM, bev=0.008)
    T_SCR = screen_planes(TITEM, THEO_SCREENS)
elif THEO_ITEM == 'box':
    gm = mat('gift', '#b8312f', 0.6); rb = mat('ribbon', '#e8c25a', 0.5)
    rbox('gift_box', (0.2, 0.2, 0.16), (0, 0, 0.08), gm, parent=TITEM, bev=0.006)
    rbox('gift_rib1', (0.204, 0.035, 0.164), (0, 0, 0.08), rb, parent=TITEM, bev=0.002)
    rbox('gift_rib2', (0.035, 0.204, 0.164), (0, 0, 0.08), rb, parent=TITEM, bev=0.002)
    sphere('gift_bow', 0.03, (0, 0, 0.17), rb, scale=(1.4, 0.7, 0.6), seg=24, rings=12, parent=TITEM)
TT['item'] = Track(0.0)
# v2 channels (MOOD v2=True): rx/ry (root offset, m), ryaw (deg), sq (squash - / stretch +), eyex (glance -1..1)
for _T in (NT, TT):
    for _k in ('rx', 'ry', 'ryaw', 'sq', 'eyex'): _T[_k] = Track(0.0)
for o in list(bpy.data.objects):
    if o.parent is TITEM and o.type == 'MESH' and not o.name.startswith('scr_'):
        me = o.data
        if INK.name not in [mm.name for mm in me.materials if mm]: me.materials.append(INK)
        sol = o.modifiers.new('ink', 'SOLIDIFY'); sol.thickness = 0.006; sol.offset = 1.0; sol.use_flip_normals = True
        sol.use_rim = False; sol.material_offset = len(me.materials) - 1
for m in list(bpy.data.materials):
    if m.name in ('gift', 'ribbon'): toonify(m)
if FX:
    exec(open(os.path.join(HERE, 'skit_grips.py'), encoding='utf-8').read(), globals())
act()
PROPS = [ROD, MUG_PIV, PHONE, MUG2_PIV, TITEM, hands['hour'], hands['minute']] + [o for o, _ in N_SCR + T_SCR] + list(globals().get('EXTRA_ANIM', [])) + ([w_[2] for w_ in WRIST_LINKS.values()] if FX else [])
def show_screens(lst, t):
    cur = None
    for o, t0 in lst:
        if t >= t0: cur = o
    for o, _ in lst: o.scale = (1, 1, 1) if o is cur else (0.0001, 0.0001, 0.0001)
for f in range(1, N + 1):
    t = (f - 1) / FPS
    apply(NILS, NT, f - 1, t, 'nils'); apply(THEO, TT, f - 1, t, 'theo')
    ROD.scale = (0.0001, 0.0001, 0.0001)
    bpy.context.view_layer.update()
    hz = NILS.root.rotation_euler.z
    fwd_n = Vector((math.sin(-hz) * -1, -math.cos(hz), 0)); side_n = Vector((math.cos(hz), math.sin(hz), 0))
    if FX:
        place_nils_props(t)
    else:
        hR = NILS.arm['R'][2].matrix_world @ Vector((0.0, -0.045, -0.065))
        MUG_PIV.location = hR + fwd_n * 0.03
        sipw = smoother(NT['mug'](t) / 28.0)
        if sipw > 0.001:
            lips = NILS.mouth_o.matrix_world.translation + fwd_n * 0.09 + Vector((0, 0, -0.07))
            MUG_PIV.location = MUG_PIV.location.lerp(lips.lerp(MUG_PIV.location, 0.3), sipw)
        MUG_PIV.rotation_euler = (math.radians(NT['mug'](t)) * math.cos(hz), math.radians(NT['mug'](t)) * math.sin(hz), hz + math.radians(150))
        ph = NT['phone'](t)
        PHONE.scale = (ph * 1.4,) * 3 if ph > 0.01 else (0.0001, 0.0001, 0.0001)
        hL = NILS.arm['L'][2].matrix_world @ Vector((0.0, -0.03, -0.02))
        face_to = hz + math.radians(-28)
        PHONE.location = hL + Vector((0, 0, 0.135)) + Vector((math.sin(-face_to) * -1, -math.cos(face_to), 0)) * 0.085
        PHONE.rotation_euler = (math.radians(-12), 0, face_to)
    show_screens(N_SCR, t)
    MUG2_PIV.scale = (0.0001, 0.0001, 0.0001)
    hz2 = THEO.root.rotation_euler.z
    it = TT['item'](t)
    if THEO_ITEM and it > 0.01:
        hL2 = THEO.arm['L'][2].matrix_world @ Vector((0.0, -0.03, -0.02))
        f2 = hz2 + math.radians(globals().get('THEO_ITEM_YAW', 20))
        fwd2 = Vector((math.sin(f2), -math.cos(f2), 0))
        if THEO_ITEM == 'phone':
            TITEM.scale = (it * 1.4,) * 3
            TITEM.location = hL2 + Vector((0, 0, 0.125)) + fwd2 * 0.035
            TITEM.rotation_euler = (math.radians(-12), 0, f2)
        else:
            TITEM.scale = (it * 0.85,) * 3
            TITEM.location = hL2 + Vector((0, 0, 0.035)) + fwd2 * 0.03
            TITEM.rotation_euler = (0, 0, f2)
    else:
        TITEM.scale = (0.0001, 0.0001, 0.0001)
    show_screens(T_SCR, t)
    hands['minute'].rotation_euler = (0, math.radians(6 * MOOD.get('clock_min', 10)), 0)
    hands['hour'].rotation_euler = (0, math.radians(30 * MOOD.get('clock_hour', 4) + 0.5 * MOOD.get('clock_min', 10)), 0)
    frame_hook(t)
    if FX: update_wrist_links()
    key_all(NOBJ + TOBJ + PROPS, f); key_mouths(f)
    if FX: key_mouth_fx(f)
for o in NOBJ + TOBJ + PROPS:
    ad = o.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# the leaning rod for the ending (a second, static copy)
lean = bpy.data.objects.new('rod_lean', None); kit.link(lean)
lean.location = (-1.82, 1.25, 0.02); lean.rotation_euler = (math.radians(-80), 0, math.radians(15))
for o in (list(bpy.data.objects) if not LAKE else []):
    if o.parent and o.parent.name == 'rod_g':
        cp = o.copy(); cp.data = o.data; kit.link(cp); cp.parent = lean
        cp.matrix_parent_inverse = Matrix.Identity(4)
        cp.location = o.location; cp.rotation_euler = o.rotation_euler
        for ch in o.children:
            c2 = ch.copy(); kit.link(c2); c2.parent = cp
# ------------------------------------------------------------------------------------------------ cameras and cuts
sc.frame_set(1)
bpy.context.view_layer.update()
def head_world(c, t):
    sc.frame_set(int(round(t * FPS)) + 1); bpy.context.view_layer.update()
    return c.headc.matrix_world.translation.copy()
def F(t): return int(round(t * FPS)) + 1
HN0 = head_world(NILS, 4.6); HT0 = head_world(THEO, 6.0)
MID = (HN0 + HT0) / 2
CUTS = []
def cut(t0, name, loc, tgt, lens, fstop=5.6, creep=0.04, push=None):
    CUTS.append((t0, name, loc if (loc is None or callable(loc)) else Vector(loc), Vector(tgt) if tgt is not None else None, lens, fstop, creep, push))
shots()
# the new heads are bigger and taller than the old toy heads: frame the close-ups wider and a little higher
for k_, cu_ in enumerate(CUTS):
    t0_, nm_, lo_, tg_ = cu_[:4]
    if V2 or callable(lo_): continue
    if nm_.startswith(('theo_', 'nils_')):
        tg2 = tg_ + Vector((0, 0, 0.18 if nm_.startswith('nils') else 0.13)); lo2 = tg2 + (lo_ - tg_) * 1.32
        CUTS[k_] = (t0_, nm_, lo2, tg2) + tuple(cu_[4:])
    elif nm_.startswith(('two', 'end')):
        tg2 = tg_ + Vector((0, 0, 0.2)); lo2 = tg2 + (lo_ - tg_) * 0.9 + Vector((0, 0, 0.06))
        CUTS[k_] = (t0_, nm_, lo2, tg2) + tuple(cu_[4:])
# reviewer 2026-12-05 (Salmon): small face in the hook and a 6 s static phone shot. The opening close-up is framed
# tighter, and every phone shot pushes in on the marked sentence (screens7 centre it) instead of holding still.
for k_, cu_ in enumerate(CUTS):
    t0_, nm_ = cu_[:2]
    if V2: continue
    if k_ == 0 and nm_.startswith(('theo_', 'nils_')):
        CUTS[k_] = cu_[:4] + (cu_[4] * float(MOOD.get('hook_zoom', 1.6)),) + tuple(cu_[5:])
    elif 'phone' in nm_:
        CUTS[k_] = cu_[:6] + (max(cu_[6], float(MOOD.get('phone_push', 0.45))),) + tuple(cu_[7:])
cams = []
for k, (t0, name, loc, tgt, lens, fstop, creep, push) in enumerate(CUTS):
    t1 = CUTS[k + 1][0] if k + 1 < len(CUTS) else TL['total'] + 0.1
    if callable(loc): loc, tgt = loc()
    c = kit.camera(f'cam{k:02d}_{name}', tuple(loc), tuple(tgt), lens=lens, fstop=fstop, focus=(tgt - loc).length)
    f0, f1 = F(t0), F(t1)
    d = (tgt - loc) * creep
    c.location = loc; c.keyframe_insert('location', frame=f0)
    c.location = loc + d; c.keyframe_insert('location', frame=f1)
    c.data.lens = lens; c.data.keyframe_insert('lens', frame=f0)
    if push:
        tp, fac = push
        c.data.keyframe_insert('lens', frame=F(tp - 0.05))
        c.data.lens = lens * fac; c.data.keyframe_insert('lens', frame=F(tp + 0.3))
        c.data.keyframe_insert('lens', frame=f1)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = c
    cams.append(c)
sc.camera = cams[0]
for c in cams: c.data.dof.use_dof = False
sc.frame_step = int(arg('--step', '2'))
# v2: screen positions of named world points per frame, for the 2D layer (effects that stick to hands, heads, props)
if arg('--tracks'):
    from bpy_extras.object_utils import world_to_camera_view
    AN = globals().get('ANCHORS', {})
    marks = sorted(((m.frame, m.camera, m.name) for m in sc.timeline_markers), key=lambda x: x[0])
    out_tr = {'fps': FPS, 'n': N, 'cuts': [[(f0 - 1) / FPS, nm] for f0, _c, nm in marks], 'anchors': {k: [] for k in AN}}
    st_ = int(arg('--tracks-step', '1'))
    for f in range(1, N + 1, st_):
        sc.frame_set(f); bpy.context.view_layer.update()
        cam = [c_ for f0, c_, nm in marks if f0 <= f][-1]
        for k, fn in AN.items():
            p = fn() if callable(fn) else fn.matrix_world.translation
            v = world_to_camera_view(sc, cam, Vector(p)); v2 = world_to_camera_view(sc, cam, Vector(p) + Vector((0, 0, 0.1)))
            out_tr['anchors'][k].append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 3), round(abs(v2.y - v.y), 4)])
    out_tr['step'] = st_
    json.dump(out_tr, open(arg('--tracks'), 'w'))
    print('TRACKS', arg('--tracks')); sys.exit(0)   # animated on twos: odd frames are drawn, post holds each one for two

if arg('--frames'):
    a_, b_ = (int(x) for x in arg('--frames').split(','))
    sc.frame_start, sc.frame_end = a_, b_
fdir = os.path.join(OUT, 'frames'); os.makedirs(fdir, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'skit.blend'))
if arg('--still-t'):
    for s_t in arg('--still-t').split(','):
        sc.frame_set(F(float(s_t))); sc.render.filepath = os.path.join(OUT, f'still_{float(s_t):06.2f}.png'); bpy.ops.render.render(write_still=True)
elif arg('--still'):
    for s_f in arg('--still').split(','):
        sc.frame_set(int(s_f)); sc.render.filepath = os.path.join(OUT, f'still_{int(s_f):04d}.png'); bpy.ops.render.render(write_still=True)
elif arg('--ranges-t'):
    # v2: only these stretches are 3D (the rest of the video is drawn by the 2D layer); seconds, 'a-b,c-d'
    lo_f, hi_f = sc.frame_start, sc.frame_end; st_ = sc.frame_step
    for r_ in arg('--ranges-t').split(','):
        ra, rb = (float(x) for x in r_.split('-'))
        fa = max(lo_f, F(ra)); fa += (-(fa - 1)) % st_; fb = min(hi_f, F(rb))
        if fa > fb: continue
        sc.frame_start, sc.frame_end = fa, fb
        sc.render.filepath = os.path.join(fdir, 'f'); bpy.ops.render.render(animation=True)
else:
    sc.render.filepath = os.path.join(fdir, 'f'); bpy.ops.render.render(animation=True)
print('SKIT', N, 'frames')
