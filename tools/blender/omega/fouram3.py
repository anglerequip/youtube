"""'Four A.M.' v3: the hand-drawn look (Caesar, 3 Dec: "make it look like someone has drawn them").
Built on v2's models and acting, then a drawn pass: two-tone cel shading (Shader to RGB + constant ramp), inverted-hull
ink outlines, no cast shadows (a painted blob under each character instead), no depth of field, Standard colour so the
palette lands exactly, rendered on twos. Paper grain and a gentle line boil are added in post (drawn_post.py).

v2 notes kept below.
"""
_V2 = """'Four A.M.' v2: the clean rebuild (Caesar, 3 Dec: "simpler models and animations, while still keeping everything CLEAN").

Everything is built here from simple smooth shapes with flat colours: no textures, no sculpted faces, no mocap.
Nils is short and round (orange cap, grey beard, olive overalls, blue mug); Theo is young, tall and lanky
(teal beanie, round glasses, yellow rain jacket, rod). Faces are toy faces: dot eyes, brows, a mouth that opens
with the voice. All acting is hand-keyed (key poses, eased, with a little overshoot).

  python tools/blender/omega/fouram2.py -- --timeline assets/omega/fouram/timeline.json --out <dir>
        [--pct 50] [--samples 16] [--frames a,b] [--still f1,f2]"""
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
FPS = 24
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
    frame=mat('frame', '#2c2019', 0.6), sky=mat('sky', '#1d2f52', 1.0, emit=0.9), moon=mat('moon', '#f4eed6', 1.0, emit=6.0),
    star=mat('star', '#fff8e8', 1.0, emit=8.0), tree=mat('tree', '#0e1a1a', 1.0), glass=mat('glass', '#9fb8d8', 0.05),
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
def screen_mat():
    m = bpy.data.materials.new('screen'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(os.path.join(HERE, '..', '..', '..', 'assets', 'omega', 'solunar_screen.png'))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.15
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m
M['screen'] = screen_mat()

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
sphere('moon', 0.32, (WX + 0.9, WALL_Y + 3.9, 2.55), M['moon'], seg=32, rings=16)
import random
RR = random.Random(3)
for k in range(40):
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

# ------------------------------------------------------------------------------------------------ lighting: lamp + moon
w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = hexc('#141c2c')
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
lamp = kit.point('lamp', tuple(LAMP + Vector((0, 0, -0.06))), color='#ffc68a', power=170.0, radius=0.06)
kit.area('moonlight', (WX + 0.4, WALL_Y + 1.2, 2.6), (WX + 0.6, -0.5, 0.9), color='#9db5ea', power=260.0, size=1.0, shape='SQUARE')
FILL = kit.area('fill', (0.0, -3.2, 1.7), (0.0, 0.5, 1.3), color='#a9b9d9', power=170.0, size=2.5)
FILL.data.use_shadow = False   # faces read at phone brightness
kit.area('warm_bounce', (0.0, 0.3, 0.05), (0.0, 0.3, 1.2), color='#ff9f5a', power=15.0, size=1.5)

# ------------------------------------------------------------------------------------------------ characters
class Char:
    pass
def build_char(nm, P):
    c = Char(); c.nm = nm; c.P = P
    c.root = empty(f'{nm}_root', P['pos'])
    c.root.rotation_euler = (0, 0, math.radians(P['face']))
    hip = P['hip']
    c.spine = empty(f'{nm}_spine', (0, 0, hip), c.root)
    # legs and boots stay with the root (no walking in this skit)
    for s, x in (('R', -P['leg_x']), ('L', P['leg_x'])):
        capsule(f'{nm}_leg{s}', P['leg_r'], hip - 0.1, P['legs'], parent=c.root, loc=(x, 0, hip - 0.02), r2=P['leg_r'] * 0.9)
        b = rbox(f'{nm}_boot{s}', (P['leg_r'] * 2.3, P['leg_r'] * 3.4, 0.11), (x, -P['leg_r'] * 0.6, 0.055), P['boots'],
                 parent=c.root, bev=0.035)
    # torso
    lathe(f'{nm}_torso', P['torso'], P['body'], parent=c.spine, loc=(0, 0, 0), scale=(1, P['depth'], 1))
    c.chest = empty(f'{nm}_chest', (0, 0, P['sh_z'] - hip), c.spine)
    c.neck = empty(f'{nm}_neck', (0, 0, 0.02), c.chest)
    c.head = empty(f'{nm}_head', (0, 0, P['head_r'] * 0.85), c.neck)
    r = P['head_r']; c.r = r
    sphere(f'{nm}_skull', r, (0, 0, 0), P['skin'], scale=(1, 0.96, 1.0), seg=72, rings=54, parent=c.head)
    c.eyes, c.lids = [], []
    for s, yaw in (('R', -P['eye_yaw']), ('L', P['eye_yaw'])):
        ep = empty(f'{nm}_eyepiv{s}', parent=c.head); on_face(ep, r, yaw, P['eye_pitch'], 0.985)
        eo = sphere(f'{nm}_eye{s}', P['eye_r'], (0, 0, 0), M['eye'], scale=(0.8, 0.45, 1.0), seg=24, rings=16, parent=ep)
        hl = sphere(f'{nm}_eyehl{s}', P['eye_r'] * 0.28, (P['eye_r'] * 0.3, -P['eye_r'] * 0.4, P['eye_r'] * 0.38), M['bulb'],
                    seg=12, rings=8, parent=ep)
        c.eyes.append(ep)
        bp = empty(f'{nm}_browpiv{s}', parent=c.head); on_face(bp, r, yaw, P['eye_pitch'] + P['brow_up'], 1.0)
        bo = capsule(f'{nm}_brow{s}', P['brow_r'], P['brow_len'], P['brow'], parent=bp, loc=(P['brow_len'] / 2, 0, 0), seg=16)
        bo.rotation_euler = (0, math.pi / 2, 0)
        c.lids.append(bp)
    c.browR, c.browL = c.lids
    np_ = empty(f'{nm}_nosepiv', parent=c.head); on_face(np_, r, 0, P['nose_pitch'], 0.98)
    sphere(f'{nm}_nose', P['nose_r'], (0, 0, 0), P['nose_m'], scale=P['nose_s'], seg=32, rings=24, parent=np_)
    for s, yaw in (('R', -1.0), ('L', 1.0)):
        cp = empty(f'{nm}_cheekpiv{s}', parent=c.head); on_face(cp, r, yaw * 0.62, P['eye_pitch'] - 0.32, 0.975)
        sphere(f'{nm}_cheek{s}', r * 0.13, (0, 0, 0), M['cheek'], scale=(1, 0.25, 0.7), seg=16, rings=12, parent=cp)
        ep = empty(f'{nm}_earpiv{s}', parent=c.head); on_face(ep, r, yaw * 1.5, -0.05, 0.96)
        sphere(f'{nm}_ear{s}', r * 0.2, (0, 0, 0), P['skin'], scale=(0.75, 0.45, 1.0), seg=24, rings=16, parent=ep)
    c.mouth = empty(f'{nm}_mouthpiv', parent=c.head); on_face(c.mouth, r, 0, P['mouth_pitch'], P.get('mouth_k', 0.965))
    c.mouth_o = sphere(f'{nm}_mouth', P['mouth_w'], (0, 0, 0), M['mouth'], scale=(1, 0.4, 0.18), seg=32, rings=20, parent=c.mouth)
    # arms: shoulder -> elbow -> hand, each a pivot
    c.arm = {}
    for s, sx in (('R', -1), ('L', 1)):
        sh = empty(f'{nm}_sh{s}', (sx * P['sh_x'], 0, 0), c.chest)
        sphere(f'{nm}_shball{s}', P['arm_r'] * 1.08, (0, 0, 0), P['sleeve'], seg=32, rings=24, parent=sh)
        capsule(f'{nm}_upper{s}', P['arm_r'], P['upper'], P['sleeve'], parent=sh)
        el = empty(f'{nm}_el{s}', (0, 0, -P['upper']), sh)
        sphere(f'{nm}_elbow{s}', P['arm_r'], (0, 0, 0), P['sleeve'], seg=32, rings=24, parent=el)
        capsule(f'{nm}_fore{s}', P['arm_r'], P['fore'], P['sleeve'], parent=el, r2=P['arm_r'] * 0.85)
        ha = empty(f'{nm}_hand{s}', (0, 0, -P['fore'] - P['hand_r'] * 0.6), el)
        sphere(f'{nm}_palm{s}', P['hand_r'], (0, 0, 0), P['skin'], scale=(0.85, 0.75, 1.0), seg=32, rings=24, parent=ha)
        sphere(f'{nm}_thumb{s}', P['hand_r'] * 0.42, (-sx * P['hand_r'] * 0.15, -P['hand_r'] * 0.7, P['hand_r'] * 0.15),
               P['skin'], seg=16, rings=12, parent=ha)
        c.arm[s] = (sh, el, ha, sx)
    return c

NILS = build_char('nils', dict(
    pos=(0.62, 0.15, 0), face=-32, hip=0.42, leg_x=0.1, leg_r=0.075, legs=M['overall'], boots=M['boots_n'],
    torso=[(0.0, -0.06), (0.17, -0.05), (0.24, 0.05), (0.27, 0.2), (0.26, 0.34), (0.22, 0.46), (0.15, 0.53), (0.0, 0.55)],
    depth=0.9, body=M['shirt'], sh_z=0.9, head_r=0.215, skin=M['skin_n'],
    eye_yaw=0.37, eye_pitch=0.1, eye_r=0.03, brow_up=0.22, brow_r=0.017, brow_len=0.075, brow=M['brow_n'],
    nose_pitch=-0.06, nose_r=0.05, nose_m=M['skin_n'], nose_s=(1.0, 0.85, 0.85), mouth_pitch=-0.3, mouth_w=0.05, mouth_k=1.0,
    sh_x=0.24, arm_r=0.055, upper=0.2, fore=0.19, hand_r=0.062, sleeve=M['shirt']))
THEO = build_char('theo', dict(
    pos=(-0.62, 0.05, 0), face=30, hip=0.8, leg_x=0.085, leg_r=0.058, legs=M['jeans'], boots=M['boots_t'],
    torso=[(0.0, -0.08), (0.15, -0.07), (0.175, 0.05), (0.175, 0.3), (0.185, 0.45), (0.17, 0.52), (0.12, 0.56), (0.0, 0.58)],
    depth=0.82, body=M['jacket'], sh_z=1.32, head_r=0.19, skin=M['skin_t'],
    eye_yaw=0.32, eye_pitch=0.04, eye_r=0.034, brow_up=0.27, brow_r=0.012, brow_len=0.06, brow=M['hair_t'],
    nose_pitch=-0.12, nose_r=0.032, nose_m=M['nose_t'], nose_s=(1.0, 0.9, 0.9), mouth_pitch=-0.4, mouth_w=0.042,
    sh_x=0.2, arm_r=0.045, upper=0.28, fore=0.25, hand_r=0.052, sleeve=M['jacket']))

# Nils: overall bib and straps, grey beard and moustache, orange knit cap
n = NILS; r = n.r
lathe('nils_overall', [(0.0, -0.07), (0.18, -0.06), (0.255, 0.05), (0.282, 0.2), (0.27, 0.27), (0.0, 0.27)], M['overall'],
      parent=n.spine, scale=(1, 0.92, 1))
bib = rbox('nils_bib', (0.26, 0.06, 0.2), (0, -0.215, 0.33), M['overall'], parent=n.spine, bev=0.025)
bib.rotation_euler = (math.radians(-8), 0, 0)
rbox('nils_pocket', (0.11, 0.02, 0.07), (0.04, -0.247, 0.33), M['strap'], parent=n.spine, bev=0.01).rotation_euler = (math.radians(-8), 0, 0)
for s in (-1, 1):
    st = rbox(f'nils_strap{s}', (0.045, 0.02, 0.3), (s * 0.11, -0.19, 0.42), M['strap'], parent=n.spine, bev=0.008)
    st.rotation_euler = (math.radians(-28), 0, 0)
    sphere(f'nils_button{s}', 0.016, (s * 0.11, -0.25, 0.42), M['brass'], seg=16, rings=8, parent=n.spine)
bd = empty('nils_beardpiv', parent=n.head); on_face(bd, r, 0, -0.75, 0.74)
sphere('nils_beard', r * 0.62, (0, 0, 0), M['beard'], scale=(1.05, 0.75, 0.72), seg=48, rings=36, parent=bd)
for s in (-1, 1):
    mp = empty(f'nils_mpiv{s}', parent=n.head); on_face(mp, r, s * 0.13, -0.16, 1.0)
    mo = capsule(f'nils_mous{s}', 0.022, 0.07, M['beard'], parent=mp, loc=(0, 0, 0), r2=0.014, seg=16)
    mo.rotation_euler = (0, math.radians(-s * 70), 0)
capg = empty('nils_cap', (0, 0.0, 0), n.head); capg.rotation_euler = (math.radians(-22), 0, 0)
lathe('nils_capdome', [(r * 1.06 * math.cos(math.radians(a)), r * 1.06 * math.sin(math.radians(a))) for a in range(26, 91, 6)]
      + [(0.0, r * 1.06)], M['cap'], parent=capg, seg=48)
torus('nils_capbrim', r * 0.96, 0.045, M['cap'], parent=capg, loc=(0, 0, r * 0.45), seg=48, tseg=16)
sphere('nils_capknob', 0.03, (0, 0, r * 1.07), M['cap'], seg=16, rings=12, parent=capg)
# Theo: hair tufts, teal beanie with pompom, round glasses in front of the eyes
t = THEO; r = t.r
for s in (-1, 1):
    hp = empty(f'theo_hairpiv{s}', parent=t.head); on_face(hp, r, s * 1.15, 0.28, 0.93)
    sphere(f'theo_hair{s}', r * 0.3, (0, 0, 0), M['hair_t'], scale=(1.0, 0.5, 0.8), seg=24, rings=16, parent=hp)
fp = empty('theo_fringe', parent=t.head); on_face(fp, r, 0.18, 0.5, 0.92)
sphere('theo_fringe_m', r * 0.34, (0, 0, 0), M['hair_t'], scale=(1.3, 0.45, 0.55), seg=24, rings=16, parent=fp)
bg = empty('theo_beanie', (0, 0.0, 0), t.head); bg.rotation_euler = (math.radians(-14), 0, 0)
lathe('theo_beaniedome', [(r * 1.07 * math.cos(math.radians(a)), r * 1.07 * math.sin(math.radians(a)) * 1.12) for a in range(25, 91, 5)]
      + [(0.0, r * 1.2)], M['beanie'], parent=bg, seg=48)
torus('theo_beaniebrim', r * 1.0, 0.04, M['beanie'], parent=bg, loc=(0, 0, r * 0.45), seg=48, tseg=16)
sphere('theo_pompom', 0.055, (0, 0, r * 1.25), M['beanie'], seg=24, rings=16, parent=bg)
for k, (s, yaw) in enumerate(((-1, -t.P['eye_yaw']), (1, t.P['eye_yaw']))):
    gp = empty(f'theo_glpiv{s}', parent=t.head); on_face(gp, r, yaw, t.P['eye_pitch'], 1.13)
    torus(f'theo_lens{s}', 0.052, 0.007, M['glasses'], parent=gp, rot=(math.pi / 2, 0, 0), seg=40, tseg=10)
    # the temple arm runs back to the ear along the side of the head, always outside the skull
    a0 = face_dir(yaw + s * 0.32, t.P['eye_pitch']) * r * 1.1
    a1 = face_dir(s * 1.45, t.P['eye_pitch'] - 0.02) * r * 1.02
    d = a1 - a0
    arm_ = kit.cyl(f'theo_temple{s}', 0.006, d.length, seg=8, mat=M['glasses'], bev=0)
    arm_.parent = t.head; arm_.location = (a0 + a1) / 2
    arm_.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
br_a = face_dir(-0.1, t.P['eye_pitch']) * r * 1.11; br_b = face_dir(0.1, t.P['eye_pitch']) * r * 1.11
brg = kit.cyl('theo_bridge', 0.006, (br_b - br_a).length, seg=8, mat=M['glasses'], bev=0)
brg.parent = t.head; brg.location = (br_a + br_b) / 2; brg.rotation_euler = (br_b - br_a).to_track_quat('Z', 'Y').to_euler()
kit.cyl('theo_zip', 0.006, 0.5, loc=(0, -0.155, 0.27), seg=8, mat=M['zip'], bev=0).parent = t.spine
torus('theo_collar', 0.12, 0.035, M['jacket'], parent=t.chest, loc=(0, 0.0, 0.02), seg=40, tseg=12)
for s in (-1, 1):
    rbox(f'theo_pocket{s}', (0.1, 0.02, 0.08), (s * 0.09, -0.15, 0.12), M['zip'], parent=t.spine, bev=0.01)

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
MUG_PIV = empty('mug_piv')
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
SHADOW_TINT = (0.58, 0.55, 0.74)        # cool, slightly violet shade, like a painted night shadow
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

T_SIP = te(4) + 0.05
T_PHONE = ts(7) - 0.15
T_SLUMP = wt(9, 'for') - 0.15
T_TOAST = wt(10, 'coffee') - 0.1
T_END = ts(11) - 0.1

# Theo 1: bouncing in, rod pumped on "let's go", fist on "biting"
TT['bounce'].k(0.0, 0.0).k(0.25, 0.05, 'io', 0.25).k(0.5, 0.0, 'io', 0.25).k(0.75, 0.04, 'io', 0.25).k(1.0, 0.0, 'io', 0.25)
TT['armR'].k(wt(1, "let's") + 0.1, (-34.0, 18.0, -84.0), 'back', 0.35).k(wt(1, 'fish'), (-24.0, 14.0, -72.0), 'io', 0.4)
TT['armL'].k(wt(1, 'biting') + 0.05, (-60.0, 30.0, -120.0), 'back', 0.3).k(ts(2) + 0.2, (-6.0, 9.0, -12.0), 'io', 0.45)
TT['rod'].k(wt(1, "let's") + 0.1, -18.0, 'back', 0.35).k(wt(1, 'fish'), -6.0, 'io', 0.4)
TT['brows'].k(0.3, 0.9).k(ts(2) + 0.6, 0.45, 'io', 0.5)
TT['smile'].k(0.3, 0.95)
TT['pitch'].k(wt(1, 'biting'), 8.0, 'back', 0.25).k(ts(2), 0.0, 'io', 0.4)
# Nils 2: deadpan, heavy lids, one slow blink is done by the blink pass
NT['lid'].k(ts(2) - 0.1, 0.55, 'io', 0.4)
NT['brows'].k(wt(2, 'they'), 0.55, 'back', 0.25).k(ts(3) + 0.3, 0.1, 'io', 0.5)
NT['tilt'].k(wt(2, 'they'), -7.0, 'io', 0.35).k(ts(4), 0.0, 'io', 0.5)
NT['smile'].k(ts(2), 0.0, 'io', 0.3)
# Theo 3: chest out, thumb to his own chest, chin up
TT['lean'].k(wt(3, 'early') + 0.15, -7.0, 'back', 0.35).k(ts(4) + 0.4, 0.0, 'io', 0.5)
TT['armL'].k(wt(3, 'bird'), (-28.0, -30.0, -128.0), 'back', 0.35).k(ts(4) + 0.4, (-6.0, 9.0, -12.0), 'io', 0.5)
TT['pitch'].k(wt(3, 'pike'), 10.0, 'back', 0.3).k(ts(4) + 0.4, 0.0, 'io', 0.5)
TT['brows'].k(wt(3, 'early'), 0.85, 'back', 0.3)
# Nils 4: slow head shake, then a big sip
NT['yaw'].k(wt(4, 'never') + 0.1, -9.0, 'io', 0.3).k(wt(4, 'read') + 0.1, 7.0, 'io', 0.32).k(wt(4, 'that') + 0.2, -4.0, 'io', 0.3).k(wt(4, 'book') + 0.3, 0.0, 'io', 0.3)
NT['lid'].k(wt(4, 'pike'), 0.7, 'io', 0.3)
NT['armR'].k(T_SIP + 0.35, (-75.0, 4.0, -118.0), 'io', 0.45).k(T_SIP + 1.05, (-40.0, 10.0, -62.0), 'io', 0.45)
NT['mug'].k(T_SIP + 0.35, 28.0, 'io', 0.45).k(T_SIP + 1.05, 0.0, 'io', 0.45)
NT['pitch'].k(T_SIP + 0.4, 12.0, 'io', 0.4).k(T_SIP + 1.05, 0.0, 'io', 0.4)
NT['lid'].k(T_SIP + 0.4, 0.15, 'io', 0.25).k(T_SIP + 1.0, 0.75, 'io', 0.3)
TT['brows'].k(ts(4) + 0.6, 0.6).k(ts(5) - 0.1, 0.3)
TT['smile'].k(ts(4) + 0.8, 0.2, 'io', 0.5)
# Theo 5: a shrug, both palms up, head tilt
TT['armL'].k(wt(5, 'when') + 0.1, (-30.0, 42.0, -95.0), 'back', 0.35).k(ts(6) + 0.3, (-6.0, 9.0, -12.0), 'io', 0.5)
TT['side'].k(wt(5, 'when') + 0.1, 0.0)
TT['tilt'].k(wt(5, 'when') + 0.15, 12.0, 'back', 0.35).k(ts(6) + 0.4, 0.0, 'io', 0.5)
TT['browtilt'].k(wt(5, 'when'), 0.8, 'io', 0.3).k(ts(6) + 0.5, 0.2, 'io', 0.5)
TT['brows'].k(wt(5, 'when'), 0.8, 'io', 0.3)
TT['lean'].k(wt(5, 'bite'), 4.0, 'io', 0.4).k(ts(6) + 0.4, 0.0, 'io', 0.5)
# Nils 6: points out at the window ("the sun... the moon"), then taps the air toward the barometer
NT['armL'].k(wt(6, 'sun') - 0.05, (-80.0, 34.0, -18.0), 'back', 0.4).k(wt(6, 'and') - 0.1, (-70.0, -26.0, -30.0), 'io', 0.5)\
    .k(te(6) + 0.2, (-6.0, 10.0, -14.0), 'io', 0.45)
NT['yaw'].k(wt(6, 'sun'), 35.0, 'io', 0.4).k(wt(6, 'and') - 0.05, -30.0, 'io', 0.5).k(te(6) + 0.2, 0.0, 'io', 0.4)
NT['lid'].k(ts(6), 0.8, 'io', 0.3)
NT['brows'].k(wt(6, 'moon'), 0.45).k(te(6), 0.15)
TT['yaw'].k(wt(6, 'sun') + 0.1, -40.0, 'io', 0.45).k(wt(6, 'and') + 0.1, 15.0, 'io', 0.5).k(te(6) + 0.3, 0.0, 'io', 0.4)
# Nils 7: phone out of the bib pocket, held up between them
NT['armL'].k(T_PHONE + 0.25, (-20.0, -18.0, -120.0), 'io', 0.35).k(T_PHONE + 0.75, (-58.0, -8.0, -88.0), 'back', 0.4)\
    .k(te(8) + 0.25, (-58.0, -8.0, -88.0)).k(te(8) + 0.75, (-6.0, 10.0, -14.0), 'io', 0.45)
NT['phone'].k(T_PHONE + 0.25, 0.0, 'io', 0.01).k(T_PHONE + 0.3, 1.0, 'io', 0.05).k(te(8) + 0.75, 1.0).k(te(8) + 0.8, 0.0, 'io', 0.05)
NT['pitch'].k(wt(7, 'scores'), -8.0, 'io', 0.4).k(te(8) + 0.3, 0.0, 'io', 0.4)
NT['smile'].k(wt(8, 'two'), 0.45, 'io', 0.4)
TT['lean'].k(wt(7, 'scores'), 9.0, 'io', 0.5).k(te(8), 9.0).k(te(8) + 0.4, 0.0, 'io', 0.4)
TT['pitch'].k(wt(7, 'scores'), -12.0, 'io', 0.5).k(te(8) + 0.2, 0.0, 'io', 0.4)
TT['brows'].k(wt(8, 'two') + 0.1, 1.0, 'back', 0.3)
TT['smile'].k(wt(8, 'two') + 0.1, 0.0, 'io', 0.3)
TT['lid'].k(wt(8, 'two') + 0.1, 1.15, 'back', 0.25).k(ts(9) + 0.5, 1.0, 'io', 0.4)
# Theo 9: the whole body deflates on "for nothing?"
TT['lean'].k(T_SLUMP + 0.45, 14.0, 'io', 0.6)
TT['pitch'].k(T_SLUMP + 0.45, -16.0, 'io', 0.6).k(te(9) + 0.3, -6.0, 'io', 0.6)
TT['rod'].k(T_SLUMP + 0.7, 62.0, 'io', 0.9)
TT['armR'].k(T_SLUMP + 0.6, (-10.0, 12.0, -48.0), 'io', 0.7)
TT['browtilt'].k(T_SLUMP + 0.2, 1.0, 'io', 0.4)
TT['brows'].k(T_SLUMP + 0.2, 0.55, 'io', 0.4)
TT['lid'].k(T_SLUMP + 0.4, 0.6, 'io', 0.5)
TT['smile'].k(T_SLUMP, -0.6, 'io', 0.5)
TT['bounce'].k(T_SLUMP + 0.5, -0.04, 'io', 0.6)
# Nils 10: "For coffee." raises the mug like a toast, a small smile
NT['armR'].k(T_TOAST + 0.1, (-72.0, 18.0, -62.0), 'back', 0.4).k(T_END + 0.1, (-40.0, 10.0, -62.0), 'io', 0.5)
NT['brows'].k(T_TOAST, 0.5, 'back', 0.3)
NT['smile'].k(T_TOAST, 0.7, 'io', 0.3)
NT['lid'].k(T_TOAST, 0.85)
# ending (after a cut): Theo has his own mug and the rod leans on the wall; both raise their mugs together
END_RAISE = wt(11, 'dot')
TT['lean'].k(T_END, 0.0, 'io', 0.01); TT['pitch'].k(T_END, 0.0, 'io', 0.01); TT['bounce'].k(T_END, 0.0, 'io', 0.01)
TT['armR'].k(T_END, (-6.0, 9.0, -12.0), 'io', 0.01); TT['browtilt'].k(T_END, 0.0, 'io', 0.01)
TT['smile'].k(T_END, 0.9, 'io', 0.01); TT['lid'].k(T_END, 1.0, 'io', 0.01); TT['brows'].k(T_END, 0.5, 'io', 0.01)
TT['armL'].k(T_END, (-40.0, 10.0, -62.0), 'io', 0.01).k(END_RAISE, (-70.0, 16.0, -64.0), 'back', 0.4)
NT['armR'].k(END_RAISE, (-72.0, 18.0, -62.0), 'back', 0.4)
NT['smile'].k(END_RAISE, 0.8)

def look_target(who, t):
    """listeners watch the speaker; speakers favour the listener with a touch toward the lens"""
    return None
SPEAKER = []
for L in TL['lines']: SPEAKER.append((L['start'], L['start'] + L['dur'], L['who'].lower()))
def talking(who, t):
    return any(a - 0.05 <= t <= b for a, b, w_ in SPEAKER if w_ == who)

BLINKS = {'nils': [1.2, 4.95, 8.3, 12.2, 18.6, 24.0, 27.9], 'theo': [1.9, 4.6, 9.2, 13.4, 17.9, 22.6, 28.9]}
def blink(who, t):
    v = 1.0
    for b in BLINKS[who]:
        d = abs(t - b)
        if d < 0.09: v = min(v, d / 0.09)
    return v

def apply(c, T, f, t, who):
    s = math.sin
    env = ENV[who][f] if f < len(ENV[who]) else 0.0
    talk = talking(who, t)
    breath = 0.012 * s(2 * math.pi * t / (3.6 if who == 'nils' else 3.0))
    c.root.location.z = T['bounce'](t)
    if who == 'theo' and t < ts(2) - 0.1:                     # eager bouncing on his toes
        c.root.location.z = 0.03 * max(0.0, s(2 * math.pi * 2.2 * t))
    c.spine.rotation_euler = (math.radians(T['lean'](t)) + breath * 0.5, math.radians(T['side'](t)), 0)
    c.chest.scale = (1 + breath * 0.3, 1 + breath * 0.3, 1 + breath * 0.15)
    nod = 0.0
    if talk:
        nod = 3.5 * env * s(2 * math.pi * 1.6 * t)
    c.head.rotation_euler = Euler((math.radians(T['pitch'](t) + nod), math.radians(T['tilt'](t)),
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
    br = T['brows'](t); bt = T['browtilt'](t)
    for bp, sx in ((c.browR, -1), (c.browL, 1)):
        base = bp.get('base')
        if base is None:
            bp['base'] = tuple(bp.location); base = bp['base']
        bv = Vector(base)
        bp.location = bv + Vector((0, 0, 0.034 * br))
        rot = bp.get('rot0')
        if rot is None: bp['rot0'] = tuple(bp.rotation_euler); rot = bp['rot0']
        bp.rotation_euler = Euler((rot[0], rot[1] + sx * math.radians(26 * bt), rot[2]), 'XYZ')
    sm = T['smile'](t)
    op = min(1.0, env * 1.25) if talk else 0.0
    c.mouth_o.scale = (1.0 + 0.5 * sm - 0.2 * op, 0.4, 0.16 + 0.8 * op + max(0.0, -sm) * 0.08)
    c.mouth_o.location = (0, 0, 0.004 * sm)

def key_all(objs, f):
    for o in objs:
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)

def anim_objs(c):
    out = [c.root, c.spine, c.chest, c.head, c.mouth_o, c.browR, c.browL] + c.eyes
    for side in ('R', 'L'): out += list(c.arm[side][:3])
    return out
NOBJ, TOBJ = anim_objs(NILS), anim_objs(THEO)
PROPS = [ROD, MUG_PIV, PHONE, MUG2_PIV, needle, hands['hour'], hands['minute']]
ROD_HOME = None
for f in range(1, N + 1):
    t = (f - 1) / FPS
    apply(NILS, NT, f - 1, t, 'nils'); apply(THEO, TT, f - 1, t, 'theo')
    # rod: held in Theo's right hand until the ending, then it leans on the wall by the window
    if t < T_END:
        ROD.parent = THEO.arm['R'][2]
        ROD.location = (0, -0.01, 0.0)
        ROD.rotation_euler = (math.radians(TT['rod'](t)), 0, math.radians(-15))
        ROD.scale = (1, 1, 1)
    else:
        ROD.scale = (0.0001, 0.0001, 0.0001)
    bpy.context.view_layer.update()
    # props held in a mitten hand are placed in world space at the hand, upright, so they always read cleanly
    hz = NILS.root.rotation_euler.z
    fwd_n = Vector((math.sin(-hz) * -1, -math.cos(hz), 0)); side_n = Vector((math.cos(hz), math.sin(hz), 0))
    hR = NILS.arm['R'][2].matrix_world.translation
    MUG_PIV.location = hR + fwd_n * 0.045 + Vector((0, 0, 0.02))
    MUG_PIV.rotation_euler = (math.radians(NT['mug'](t)) * math.cos(hz), math.radians(NT['mug'](t)) * math.sin(hz), hz + math.radians(150))
    ph = NT['phone'](t)
    PHONE.scale = (ph, ph, ph) if ph > 0.01 else (0.0001, 0.0001, 0.0001)
    hL = NILS.arm['L'][2].matrix_world.translation
    face_to = hz + math.radians(-28)                       # screen turned toward Theo and the lens
    PHONE.location = hL + Vector((0, 0, 0.1)) + Vector((math.sin(-face_to) * -1, -math.cos(face_to), 0)) * 0.03
    PHONE.rotation_euler = (math.radians(-12), 0, face_to)
    m2 = 1.0 if t >= T_END else 0.0001
    MUG2_PIV.scale = (m2, m2, m2)
    hz2 = THEO.root.rotation_euler.z
    hL2 = THEO.arm['L'][2].matrix_world.translation
    MUG2_PIV.location = hL2 + Vector((math.sin(hz2), -math.cos(hz2), 0)) * 0.04 + Vector((0, 0, 0.02))
    MUG2_PIV.rotation_euler = (0, 0, hz2 + math.radians(30))
    tn = wt(6, 'weather') - 0.1
    ang = 32.0 if t < tn else 32.0 - 58.0 * (1 - (1 - min(1.0, (t - tn) / 0.9)) ** 3) + 4.0 * math.exp(-3 * max(0, t - tn - 0.9)) * math.sin(14 * max(0, t - tn - 0.9))
    needle.rotation_euler = (0, math.radians(ang), 0)
    t_tick = te(8) + 1.05                     # the minute hand clicks to 4:02 during the clock insert
    mins = 1.0 if t < t_tick else 2.0 + 0.35 * math.exp(-9 * (t - t_tick)) * math.cos(22 * (t - t_tick))
    hands['minute'].rotation_euler = (0, math.radians(6 * mins), 0)
    hands['hour'].rotation_euler = (0, math.radians(120 + 0.5 * mins), 0)
    key_all(NOBJ + TOBJ + PROPS, f)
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
for o in list(bpy.data.objects):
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
    return c.head.matrix_world.translation.copy()
def F(t): return int(round(t * FPS)) + 1
HN0 = head_world(NILS, 4.6); HT0 = head_world(THEO, 6.0)
MID = (HN0 + HT0) / 2
CUTS = []
def cut(t0, name, loc, tgt, lens, fstop=5.6, creep=0.04, push=None):
    CUTS.append((t0, name, Vector(loc) if loc is not None else None, Vector(tgt) if tgt is not None else None, lens, fstop, creep, push))
# Theo medium close-up, from Nils's side
cut(0.0, 'theo_a', HT0 + Vector((0.5, -1.4, -0.12)), HT0 + Vector((0.02, 0, -0.2)), 72, 4.0, 0.06, (wt(1, 'biting'), 1.15))
cut(ts(2) - 0.15, 'nils_a', HN0 + Vector((-0.42, -1.3, 0.0)), HN0 + Vector((0, 0, -0.18)), 64, 4.0, 0.03, (wt(2, 'they'), 1.18))
cut(ts(3) - 0.15, 'theo_b', HT0 + Vector((0.4, -1.35, -0.05)), HT0 + Vector((0.02, 0, -0.24)), 60, 4.0, 0.05, None)
cut(ts(4) - 0.15, 'two', MID + Vector((0.05, -2.75, -0.2)), MID + Vector((0.0, 0.2, -0.16)), 42, 8.0, 0.04, None)
cut(ts(5) - 0.15, 'theo_c', HT0 + Vector((0.6, -1.3, -0.08)), HT0 + Vector((0.02, 0, -0.2)), 60, 4.0, 0.03, (wt(5, 'when'), 1.15))
cut(ts(6) - 0.15, 'nils_b', HN0 + Vector((-0.6, -1.45, -0.05)), HN0 + Vector((0, 0, -0.24)), 52, 4.0, 0.03, None)
cut(wt(6, 'sun') - 0.15, 'window', Vector((WX - 0.45, 0.7, 1.4)), Vector((WX + 0.05, WALL_Y + 1, 1.8)), 30, 8.0, 0.06, None)
cut(wt(6, 'weather') - 0.12, 'baro', BARO + Vector((-0.12, -0.9, -0.05)), BARO + Vector((0, 0, -0.01)), 62, 2.8, 0.08, None)
cut(T_PHONE - 0.05, 'nils_c', HN0 + Vector((-0.65, -1.55, -0.15)), HN0 + Vector((0.02, 0, -0.32)), 48, 4.0, 0.04, None)
cut(ts(8) - 0.1, 'phone', None, None, 45, 4.5, 0.0, None)
cut(te(8) + 0.05, 'clock', CLOCK + Vector((-0.1, -0.95, -0.12)), CLOCK + Vector((0, 0, -0.02)), 60, 2.8, 0.05, None)
cut(wt(9, 'four') + 0.45, 'theo_d', HT0 + Vector((0.55, -1.5, -0.2)), HT0 + Vector((0.0, 0, -0.36)), 50, 4.0, 0.03, None)
cut(ts(10) - 0.15, 'nils_d', HN0 + Vector((-0.45, -1.35, 0.0)), HN0 + Vector((0, 0, -0.16)), 58, 4.0, 0.02, (T_TOAST, 1.12))
cut(T_END, 'end', MID + Vector((0.0, -2.75, -0.2)), MID + Vector((0.0, 0.2, -0.16)), 42, 8.0, 0.05, None)

def phone_cam():
    """an insert that follows the phone in Nils's hand, framed so the hand is in the picture"""
    tA = ts(8) + 0.4
    sc.frame_set(F(tA)); bpy.context.view_layer.update()
    pm = PHONE.matrix_world; centre = pm.translation.copy()
    normal = (pm.to_3x3() @ Vector((0, -1, 0))).normalized()
    up = (pm.to_3x3() @ Vector((0, 0, 1))).normalized()
    loc = centre + normal * 0.26 - up * 0.02
    return loc, centre - up * 0.025
cams = []
for k, (t0, name, loc, tgt, lens, fstop, creep, push) in enumerate(CUTS):
    t1 = CUTS[k + 1][0] if k + 1 < len(CUTS) else TL['total'] + 0.1
    if name == 'phone': loc, tgt = phone_cam()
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
sc.frame_step = int(arg('--step', '2'))   # animated on twos: odd frames are drawn, post holds each one for two

if arg('--frames'):
    a_, b_ = (int(x) for x in arg('--frames').split(','))
    sc.frame_start, sc.frame_end = a_, b_
fdir = os.path.join(OUT, 'frames'); os.makedirs(fdir, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'fouram3.blend'))
if arg('--still'):
    for s_f in arg('--still').split(','):
        sc.frame_set(int(s_f)); sc.render.filepath = os.path.join(OUT, f'still_{int(s_f):04d}.png'); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(fdir, 'f'); bpy.ops.render.render(animation=True)
print('FOURAM3', N, 'frames')
