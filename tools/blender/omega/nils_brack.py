"""Nils Brack, built from Caesar's model sheet (content/characters/nils-brack/model_sheet.png) in the drawn look:
squared skull and jaw, long wedge nose, heavy asymmetric brows, half-lidded eyes, squared grey sideburns, rib-knit
rust cap; charcoal-blue work shirt, olive bib overalls with a broad pocket, brown straps with brass buckles, a red
and ivory float on his left strap, big hands, chunky boots. Garments are faceted like the sheet's folds.

    import nils_brack; N = nils_brack.build(mats)   # returns the pivots for animation
"""
import math
import bpy, bmesh
from mathutils import Vector, Euler
import kit, drawnkit as dk


def materials():
    C = kit.hexc
    return dict(
        skin=dk.toon('skin', C('#d99a76'), thr=-0.35), skin_d=dk.toon('skin_d', C('#cf7556'), thr=-0.35),
        grey=dk.toon('grey', C('#9a9690'), thr=-0.2), cap=dk.toon('cap', C('#b8532a'), thr=-0.2),
        white=dk.toon('white', C('#ece6d8'), thr=-0.6), dark=dk._em_mat('dark', C('#1f1712')),
        shirt=dk.toon('shirt', C('#34424f'), thr=-0.1), sweater=dk.toon('sweater', C('#6a4a34'), thr=-0.15),
        olive=dk.toon('olive', C('#6b7136'), thr=-0.1), strap=dk.toon('strap', C('#5a3a24'), thr=-0.15),
        brass=dk.toon('brass', C('#c49a45'), thr=-0.2), boot=dk.toon('boot', C('#3e3a36'), thr=-0.1),
        sole=dk.toon('sole', C('#211d1a'), thr=-0.1), red=dk.toon('red', C('#b8362c'), thr=-0.2),
        ivory=dk.toon('ivory', C('#e6dcc4'), thr=-0.3), ink=dk.ink_material())


def build_head(M):
    """Built at the world origin (skull centre), facing -Y. Returns (objects, handles)."""
    skin, skin_d, grey, cap, white, dark, INK = M['skin'], M['skin_d'], M['grey'], M['cap'], M['white'], M['dark'], M['ink']
    before = set(bpy.data.objects)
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
    # drawn knit ribs on the cap and the cuff
    bpy.context.view_layer.update()
    for k in range(22):
        a = 2 * math.pi * k / 22
        ca, sa = math.cos(a), math.sin(a)
        pts = [(0.1312, 0.065), (0.1302, 0.1), (0.1245, 0.128), (0.1105, 0.148)]
        line_world(f'rib{k}', [capm.matrix_world @ Vector((r * ca, r * sa, z)) for r, z in pts], dark, 0.0011)
        line_world(f'crib{k}', [cuff.matrix_world @ Vector((r * ca, r * sa, z)) for r, z in ((0.1445, 0.008), (0.1462, 0.026), (0.1445, 0.046))], dark, 0.001)
    objs = [o for o in bpy.data.objects if o not in before]
    return objs, dict(head=head)


def line_world(name, pts, mat, w=0.0015, parent=None):
    """A drawn ink stroke through world points."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 1
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p_ in zip(sp.bezier_points, pts):
        bp.co = p_; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat)
    o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.empty_display_size = 0.05
    return o


def parent_local(objs, piv):
    """Objects built around the origin become children of piv with the same coordinates, now relative to it."""
    for o in objs:
        if o.parent is None: o.parent = piv


def seg_box(name, p0, p1, w, t, mat):
    """A flat strip from p0 to p1 (strap pieces)."""
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length
    o = dk.tapered_box(name, w, t, w, t, L, mat, subsurf=0)
    o.location = p0; o.rotation_euler = (p1 - p0).normalized().to_track_quat('Z', 'Y').to_euler()
    return o


def hand(name, M, sx, parent):
    """A big working hand: a squarish palm, four thick fingers in a relaxed curl, a thumb. Hangs down from the wrist."""
    objs = []
    palm = dk.tapered_box(f'{name}_palm', 0.07, 0.04, 0.078, 0.036, 0.085, M['skin'], subsurf=1)
    palm.rotation_euler = (math.pi, 0, 0); palm.location = (0, 0, 0.0); objs.append(palm)
    for k in range(4):
        fx = (-0.027 + k * 0.018)
        L = 0.055 - abs(k - 1.3) * 0.006
        f1 = dk.prism(f'{name}_f{k}', [(0, 0.0095), (-L * 0.55, 0.0095), (-L, 0.0082)], sides=8, mat=M['skin'], smooth_angle=60)
        f1.location = (fx, -0.004, -0.072); f1.rotation_euler = (math.radians(-28 - 6 * k), 0, 0); objs.append(f1)
    th = dk.prism(f'{name}_thumb', [(0, 0.011), (-0.03, 0.011), (-0.05, 0.0095)], sides=8, mat=M['skin'], smooth_angle=60)
    th.location = (sx * -0.036, -0.014, -0.03); th.rotation_euler = (math.radians(-35), sx * math.radians(-28), 0); objs.append(th)
    for o in objs:
        o.parent = parent; dk.hull(o, M['ink'], 0.0025)
    return objs


def build(M=None, pos=(0, 0, 0), face=0.0, name='nils'):
    M = M or materials(); INK = M['ink']
    head_objs, H = build_head(M)
    P = {}
    root = empty(f'{name}_root', pos); root.rotation_euler = (0, 0, math.radians(face))
    hips = empty(f'{name}_hips', (0, 0, 0.74), root); chest = empty(f'{name}_chest', (0, 0, 0.22), hips)
    neck = empty(f'{name}_neck', (0, 0.01, 0.36), chest)
    headp = empty(f'{name}_head', (0, 0, 0.2), neck); headp.scale = (1.6, 1.6, 1.6)   # a big stylised head, as on the sheet
    parent_local(head_objs, headp)
    P.update(root=root, hips=hips, chest=chest, neck=neck, head=headp)
    def own(o, par, w=0.008):
        o.parent = par; dk.hull(o, INK, w); return o
    nk = kit.cyl(f'{name}_neckm', 0.085, 0.15, loc=(0, 0, -0.01), seg=32, mat=M['skin'], bev=0); own(nk, neck)
    sw = kit.cyl(f'{name}_sweater', 0.095, 0.05, loc=(0, 0, -0.06), seg=32, mat=M['sweater'], bev=0.008); own(sw, neck)
    # boots: chunky, squared toes, thick soles
    for sx in (-1, 1):
        b = dk.prism(f'{name}_boot{sx}', [(0.0, 0.125, 0.21, 0, -0.06), (0.06, 0.13, 0.215, 0, -0.065), (0.13, 0.125, 0.18, 0, -0.045),
                                          (0.2, 0.11, 0.11, 0, 0.0), (0.33, 0.112, 0.112)], sides=8, mat=M['boot'], jitter=0.05, seed=3 + sx)
        b.location = (sx * 0.14, 0, 0); own(b, root)
        toe = dk.tapered_box(f'{name}_toe{sx}', 0.25, 0.17, 0.2, 0.12, 0.11, M['boot'], subsurf=0)
        tb = toe.modifiers.new('bev', 'BEVEL'); tb.width = 0.03; tb.segments = 2
        toe.location = (sx * 0.13, -0.19, 0.035); own(toe, root)
        for t_ in range(5):
            tr = dk.tapered_box(f'{name}_tread{sx}_{t_}', 0.27, 0.035, 0.27, 0.035, 0.02, M['sole'], subsurf=0)
            tr.location = (sx * 0.13, -0.24 + t_ * 0.085, -0.012); own(tr, root, 0.002)
        so = dk.tapered_box(f'{name}_sole{sx}', 0.26, 0.44, 0.26, 0.44, 0.04, M['sole'], subsurf=0)
        so.location = (sx * 0.13, -0.06, 0.0); own(so, root, 0.003)
    # overall legs: baggy faceted tubes down to the boot tops
    for sx in (-1, 1):
        lg = dk.prism(f'{name}_leg{sx}', [(-0.43, 0.1), (-0.36, 0.14), (-0.24, 0.148), (-0.1, 0.15), (0.0, 0.15)],
                      sides=10, mat=M['olive'], jitter=0.14, seed=11 + sx)
        lg.location = (sx * 0.14, 0, 0); own(lg, hips)
    for sx in (-1, 1):
        for k, (z0, z1, dx) in enumerate(((-0.12, -0.2, 0.05), (-0.26, -0.33, -0.04), (-0.05, -0.1, -0.06))):
            line_world(f'{name}_fold{sx}_{k}', [Vector((sx * 0.14 + dx, -0.16, z0)), Vector((sx * 0.14 + dx * 0.3, -0.165, (z0 + z1) / 2)), Vector((sx * 0.14 - dx * 0.4, -0.16, z1))], M['dark'], 0.0022, hips)
    seat = dk.prism(f'{name}_seat', [(-0.12, 0.25, 0.19), (0.0, 0.27, 0.2), (0.14, 0.27, 0.2)], sides=10, mat=M['olive'], jitter=0.06, seed=5)
    own(seat, hips)
    # shirt torso: a barrel chest
    tor = dk.prism(f'{name}_torso', [(0.06, 0.27, 0.2), (0.22, 0.3, 0.22), (0.38, 0.3, 0.21), (0.5, 0.26, 0.18), (0.58, 0.14, 0.11), (0.6, 0.09, 0.08)],
                   sides=10, mat=M['shirt'], jitter=0.07, seed=7)
    own(tor, hips)
    # bib: the broad front panel with its pocket, sitting on the chest
    bib = dk.tapered_box(f'{name}_bib', 0.42, 0.04, 0.36, 0.03, 0.34, M['olive'], subsurf=0)
    bib.location = (0, -0.205, 0.1); bib.rotation_euler = (math.radians(-6), 0, 0); own(bib, hips)
    pk = dk.tapered_box(f'{name}_pocket', 0.22, 0.012, 0.22, 0.012, 0.13, M['olive'], subsurf=0)
    pk.location = (0, -0.232, 0.26); pk.rotation_euler = (math.radians(-6), 0, 0); own(pk, hips, 0.003)
    # straps over the shoulders, brass buckles at the bib, and the float on his left strap
    for sx in (-1, 1):
        for k, (a_, b_) in enumerate((((sx * 0.14, -0.215, 0.43), (sx * 0.17, -0.19, 0.5)), ((sx * 0.17, -0.19, 0.5), (sx * 0.19, -0.07, 0.585)),
                                       ((sx * 0.19, -0.07, 0.585), (sx * 0.18, 0.12, 0.55)), ((sx * 0.18, 0.12, 0.55), (sx * 0.12, 0.2, 0.2)))):
            own(seg_box(f'{name}_strap{sx}_{k}', a_, b_, 0.05, 0.014, M['strap']), hips, 0.003)
        bk = dk.tapered_box(f'{name}_buckle{sx}', 0.055, 0.014, 0.055, 0.014, 0.04, M['brass'], subsurf=0)
        bk.location = (sx * 0.14, -0.232, 0.425); own(bk, hips, 0.0025)
    fl = kit.cyl(f'{name}_float_red', 0.026, 0.035, loc=(0.135, -0.245, 0.33), seg=24, mat=M['red'], bev=0.012, r2=0.012); own(fl, hips, 0.003)
    fi = kit.cyl(f'{name}_float_ivory', 0.027, 0.03, loc=(0.135, -0.245, 0.297), seg=24, mat=M['ivory'], bev=0.01, r2=0.026); own(fi, hips, 0.003)
    fs = kit.cyl(f'{name}_float_stick', 0.004, 0.05, loc=(0.135, -0.245, 0.26), seg=8, mat=M['ivory'], bev=0); own(fs, hips, 0.002)
    # collar points and the sweater at the neck
    for sx in (-1, 1):
        co = dk.tapered_box(f'{name}_collar{sx}', 0.1, 0.02, 0.03, 0.02, 0.06, M['shirt'], subsurf=0)
        co.location = (sx * 0.07, -0.08, 0.57); co.rotation_euler = (math.radians(-55), sx * math.radians(20), 0); own(co, hips, 0.003)
    # arms: shoulder -> elbow -> hand pivots, faceted sleeves with a rolled cuff
    P['arm'] = {}
    for sx, side in ((-1, 'R'), (1, 'L')):
        sh = empty(f'{name}_sh{side}', (sx * 0.31, 0, 0.27), chest)
        up = dk.prism(f'{name}_upper{side}', [(0.07, 0.05), (0.03, 0.09), (-0.14, 0.092), (-0.28, 0.082)], sides=9, mat=M['shirt'], jitter=0.08, seed=21 + sx)
        own(up, sh)
        el = empty(f'{name}_el{side}', (0, 0, -0.28), sh)
        fo = dk.prism(f'{name}_fore{side}', [(0.03, 0.08), (-0.12, 0.082), (-0.22, 0.074)], sides=9, mat=M['shirt'], jitter=0.1, seed=31 + sx)
        own(fo, el)
        cuff = dk.prism(f'{name}_cuff{side}', [(-0.2, 0.09), (-0.255, 0.09)], sides=9, mat=M['shirt'], jitter=0.04, seed=41 + sx)
        own(cuff, el, 0.003)
        ha = empty(f'{name}_hand{side}', (0, 0, -0.26), el)
        hand(f'{name}_hand{side}', M, sx, ha); ha.scale = (2.0, 2.0, 2.0)
        sh.rotation_euler = (0, sx * math.radians(-11), 0); el.rotation_euler = (math.radians(12), 0, 0)
        P['arm'][side] = (sh, el, ha)
    P['M'] = M
    return P
