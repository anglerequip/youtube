"""Theo, the eager young angler, designed to stand next to Caesar's Nils Brack in the same drawn style:
tall and lanky against Nils's stout block, a friendly open face with a soft jaw, a small button nose, warm brown
eyes and a few freckles, a brown fringe poking out of a teal knit beanie with a pompom, a yellow rain jacket that flares
at the hem, skinny jeans and big green wellies.   import theo_char; T = theo_char.build(M)"""
import math
import bpy, bmesh
from mathutils import Vector, Euler
import kit, drawnkit as dk
from nils_brack import empty, hand, seg_box, line_world


def materials(M):
    C = kit.hexc
    M.update(
        tskin=dk.toon('tskin', C('#efc2a0'), thr=-0.35), tnose=dk.toon('tnose', C('#eebb99'), thr=-0.35), iris=dk._em_mat('iris', C('#4a3020')),
        hair=dk.toon('hair', C('#7a4526'), thr=-0.2), beanie=dk.toon('beanie', C('#2c8f86'), thr=-0.2),
        jacket=dk.toon('jacket', C('#e9b931'), thr=-0.1), jeans=dk.toon('jeans', C('#33466a'), thr=-0.1),
        welly=dk.toon('welly', C('#3f6e3a'), thr=-0.1), frame=dk._em_mat('frame', C('#1d1916')),
        freckle=dk._em_mat('freckle', C('#b9765a')), toggle=dk.toon('toggle', C('#f2ead8'), thr=-0.3))
    return M


def build_head(M):
    INK, dark = M['ink'], M['dark']
    before = set(bpy.data.objects)
    R = 0.115
    def fn(v):
        x, y, z = v.x / R, v.y / R, v.z / R
        front = max(0.0, -y)
        x *= 0.82; y *= 0.86; z *= 1.1 if z > 0 else 1.04
        if z < 0:                                   # a soft, gently tapered jaw with a rounded chin
            k = min(1.0, -z / 1.04)
            x *= 1 - 0.3 * k ** 1.6
            y *= 1 - 0.1 * k
            y -= 0.05 * k * front
        if z > 0.35: x *= 1 + 0.05 * (z - 0.35)      # a big rounded forehead
        if -0.1 < z < 0.2 and 0.15 < abs(x) < 0.6: y += 0.04 * front
        return Vector((x * R, y * R, z * R))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=R)
    for v in bm.verts: v.co = fn(v.co.copy())
    head = kit.from_bm('t_head', bm, M['tskin'], smooth_angle=35)
    dk.hull(head, INK, 0.004)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    def surf(x, z, out=0.0):
        hit, loc, nor, _ = head.evaluated_get(dg).ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return (loc + nor * out, nor) if hit else (Vector((x, -R * 0.84, z)), Vector((0, -1, 0)))
    def stroke(name, pts, w=0.0015, out=0.0012, mat=None):
        return line_world(name, [surf(x, z, out)[0] for x, z in pts], mat or dark, w)
    # nose: small, upturned
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    for v in bm.verts:
        c = v.co; v.co = Vector((c.x * 0.013, c.y * 0.015 - 0.003 * max(0.0, -c.z), c.z * 0.012))
    nose = kit.from_bm('t_nose', bm, M['tnose'], smooth_angle=80)
    p_, _ = surf(0, -0.008, -0.004); nose.location = p_ + Vector((0, -0.002, 0)); dk.hull(nose, INK, 0.002)
    # eyes: warm almond eyes with brown irises and a catch light, an upper lid line; no glasses (Caesar, 4 Dec: too dorky)
    eyes = []
    for sx in (-1, 1):
        c, _ = surf(sx * 0.038, 0.024, 0.0)
        e = kit.cyl(f't_eye{sx}', 0.0152, 0.005, loc=tuple(c), rot=(math.radians(90), 0, 0), seg=32, mat=M['white'], bev=0)
        e.scale = (1.1, 0.9, 1.0)
        i = kit.cyl(f't_iris{sx}', 0.0108, 0.004, loc=tuple(c + Vector((0, -0.0035, -0.0006))), rot=(math.radians(90), 0, 0), seg=24, mat=M['iris'], bev=0)
        g = kit.cyl(f't_glint{sx}', 0.0028, 0.002, loc=tuple(c + Vector((0.0032, -0.006, 0.0034))), rot=(math.radians(90), 0, 0), seg=12, mat=M['white'], bev=0)
        eyes.append((e, i, g))
        stroke(f't_lid{sx}', [(sx * 0.024, 0.027), (sx * 0.031, 0.035), (sx * 0.044, 0.036), (sx * 0.054, 0.029)], w=0.0028, out=0.0025)
    # brows, smile, a few freckles
    brows = []
    for sx in (-1, 1):
        brows.append(stroke(f't_brow{sx}', [(sx * 0.02, 0.058), (sx * 0.036, 0.066), (sx * 0.054, 0.063)], w=0.0032, out=0.004, mat=M['hair']))
    mouth = stroke('t_mouth', [(-0.026, -0.05), (-0.01, -0.06), (0.01, -0.06), (0.026, -0.05)], w=0.0022)
    stroke('t_dimple', [(0.03, -0.044), (0.033, -0.05)], w=0.0011)
    for k, (x, z) in enumerate(((-0.046, -0.004), (-0.054, -0.012), (0.046, -0.004), (0.054, -0.012))):
        c, _ = surf(x, z, 0.0008)
        kit.cyl(f't_freckle{k}', 0.0022, 0.001, loc=tuple(c), rot=(math.radians(90), 0, 0), seg=10, mat=M['freckle'], bev=0)
    # ears: big
    for sx in (-1, 1):
        hit, loc, nor, _ = head.evaluated_get(dg).ray_cast(Vector((sx, 0.01, 0.0)), Vector((-sx, 0, 0)))
        ear = kit.cyl(f't_ear{sx}', 0.024, 0.011, loc=(loc.x + sx * 0.004, 0.012, 0.0), rot=(0, math.radians(90), 0), seg=32, mat=M['tskin'], bev=0.004)
        ear.scale = (1.0, 0.85, 1.25); ear.rotation_euler = (0, math.radians(90), sx * math.radians(-8)); dk.hull(ear, INK, 0.003)
    # fringe: a few chunky locks poking out under the beanie
    for k, (x, ang) in enumerate(((-0.06, 25), (-0.035, 8), (-0.008, -12), (0.02, 14), (0.05, -6))):
        lk = dk.tapered_box(f't_lock{k}', 0.034, 0.016, 0.006, 0.008, 0.024, M['hair'], subsurf=0)
        p_, _ = surf(x, 0.1, 0.0); lk.location = p_ + Vector((0, -0.02, -0.006))
        lk.rotation_euler = (math.radians(180 - 12), math.radians(ang), 0); dk.hull(lk, INK, 0.0025)
    # side hair behind the ears and at the nape
    for k, (sx, y, z, rz) in enumerate(((-1, 0.03, 0.07, -10), (-1, 0.07, 0.065, 15), (1, 0.03, 0.07, 10), (1, 0.07, 0.065, -15), (-1, 0.11, 0.06, 0), (1, 0.11, 0.06, 0))):
        loc, nor = Vector((sx * (0.084 - 0.14 * max(0.0, y - 0.03)), y, z - 0.012)), Vector((sx, 0, 0))
        sh = dk.tapered_box(f't_side{k}', 0.03, 0.022, 0.008, 0.01, 0.05, M['hair'], subsurf=0)
        sh.location = loc + nor * 0.004 + Vector((0, 0, 0.012)); sh.rotation_euler = (math.radians(180), math.radians(sx * 10), math.radians(rz)); dk.hull(sh, INK, 0.0025)
    # beanie: teal knit with a cuff and a pompom
    bn = kit.lathe('t_beanie', [(0.0, 0.2), (0.06, 0.195), (0.1, 0.17), (0.12, 0.13), (0.124, 0.075)], seg=64, mat=M['beanie'], angle=180)
    bn.location = (0, 0.008, 0.03); bn.rotation_euler = (math.radians(-12), 0, math.radians(4)); bn.scale = (0.8, 0.82, 0.88)
    cf = kit.lathe('t_bcuff', [(0.122, 0.0), (0.136, 0.012), (0.138, 0.036), (0.126, 0.05)], seg=64, mat=M['beanie'], angle=180)
    cf.location = (0, 0.008, 0.058); cf.rotation_euler = bn.rotation_euler; cf.scale = (0.8, 0.82, 0.9)
    pp = dk.prism('t_pompom', [(-0.03, 0.001), (-0.025, 0.022), (0.0, 0.034), (0.025, 0.022), (0.03, 0.001)], sides=12, mat=M['beanie'], jitter=0.12, seed=4)
    for o in (bn, cf, pp): dk.hull(o, INK, 0.004)
    bpy.context.view_layer.update()
    pp.location = bn.matrix_world @ Vector((0, 0, 0.225))
    for k in range(20):
        a = 2 * math.pi * k / 20; ca, sa = math.cos(a), math.sin(a)
        line_world(f't_rib{k}', [bn.matrix_world @ Vector((r * ca, r * sa, z)) for r, z in ((0.1252, 0.078), (0.1212, 0.13), (0.101, 0.17))], dark, 0.001)
    objs = [o for o in bpy.data.objects if o not in before]
    return objs, dict(head=head, brows=brows, mouth=mouth, eyes=eyes)


def build(M, pos=(0, 0, 0), face=0.0, name='theo'):
    M = materials(M); INK = M['ink']
    head_objs, H = build_head(M)
    P = dict(H=H)
    root = empty(f'{name}_root', pos); root.rotation_euler = (0, 0, math.radians(face))
    hips = empty(f'{name}_hips', (0, 0, 0.86), root); chest = empty(f'{name}_chest', (0, 0, 0.25), hips)
    neck = empty(f'{name}_neck', (0, 0.0, 0.33), chest)
    headp = empty(f'{name}_head', (0, 0, 0.17), neck); headp.scale = (1.55, 1.55, 1.55)
    for o in head_objs:
        if o.parent is None: o.parent = headp
    P.update(root=root, hips=hips, chest=chest, neck=neck, head=headp)
    def own(o, par, w=0.007):
        o.parent = par; dk.hull(o, INK, w); return o
    nk = dk.prism(f'{name}_neckm', [(-0.08, 0.052), (0.08, 0.047)], sides=12, mat=M['tskin'], smooth_angle=60); own(nk, neck)
    # wellies
    for sx in (-1, 1):
        b = dk.prism(f'{name}_welly{sx}', [(0.0, 0.1, 0.17, 0, -0.05), (0.07, 0.1, 0.16, 0, -0.04), (0.14, 0.085, 0.1, 0, -0.01),
                                           (0.38, 0.095, 0.095), (0.4, 0.1, 0.1)], sides=10, mat=M['welly'], jitter=0.05, seed=7 + sx)
        b.location = (sx * 0.1, 0, 0); own(b, root)
        so = dk.prism(f'{name}_wsole{sx}', [(0.0, 0.105, 0.178, 0, -0.05), (0.028, 0.105, 0.178, 0, -0.05)], sides=10, mat=M['sole'], jitter=0.0)
        so.location = (sx * 0.1, 0, 0); own(so, root, 0.003)
    # skinny jeans
    for sx in (-1, 1):
        lg = dk.prism(f'{name}_leg{sx}', [(-0.5, 0.066), (-0.3, 0.07), (-0.1, 0.08), (0.02, 0.09)], sides=9, mat=M['jeans'], jitter=0.06, seed=17 + sx)
        lg.location = (sx * 0.1, 0, 0); own(lg, hips)
    # rain jacket: flares to the hem, hood bunched at the back of the neck, toggles and pocket flaps
    jk = dk.prism(f'{name}_jacket', [(-0.2, 0.26, 0.2), (-0.05, 0.23, 0.18), (0.15, 0.21, 0.16), (0.32, 0.22, 0.16), (0.42, 0.17, 0.13), (0.47, 0.08, 0.07)],
                  sides=11, mat=M['jacket'], jitter=0.08, seed=9)
    own(jk, hips)
    hood = dk.prism(f'{name}_hood', [(0.4, 0.13, 0.08, 0, 0.07), (0.48, 0.15, 0.09, 0, 0.08), (0.55, 0.1, 0.06, 0, 0.07)], sides=10, mat=M['jacket'], jitter=0.1, seed=12)
    own(hood, hips)
    line_world(f'{name}_zip', [Vector((0, -0.1, 0.45)), Vector((0, -0.165, 0.3)), Vector((0, -0.168, 0.15)), Vector((0, -0.186, -0.05)), Vector((0, -0.205, -0.2))], M['dark'], 0.002, hips)
    for k in range(3):
        tg = dk.tapered_box(f'{name}_toggle{k}', 0.03, 0.012, 0.03, 0.012, 0.012, M['toggle'], subsurf=1)
        tg.location = (0.03, -0.166 - k * 0.006, 0.3 - k * 0.15); own(tg, hips, 0.002)
    for sx in (-1, 1):
        fp = dk.tapered_box(f'{name}_flap{sx}', 0.13, 0.012, 0.12, 0.012, 0.05, M['jacket'], subsurf=0)
        fp.location = (sx * 0.12, -0.166, -0.08); fp.rotation_euler = (math.radians(-10), 0, 0); own(fp, hips, 0.003)
    # arms: long sleeves, a little wide at the cuff
    P['arm'] = {}
    for sx, side in ((-1, 'R'), (1, 'L')):
        sh = empty(f'{name}_sh{side}', (sx * 0.215, 0, 0.17), chest)
        own(dk.prism(f'{name}_upper{side}', [(0.05, 0.045), (0.02, 0.07), (-0.16, 0.068), (-0.31, 0.064)], sides=9, mat=M['jacket'], jitter=0.08, seed=23 + sx), sh)
        el = empty(f'{name}_el{side}', (0, 0, -0.31), sh)
        own(dk.prism(f'{name}_fore{side}', [(0.03, 0.064), (-0.15, 0.066), (-0.27, 0.074)], sides=9, mat=M['jacket'], jitter=0.08, seed=33 + sx), el)
        ha = empty(f'{name}_hand{side}', (0, 0, -0.29), el)
        hand(f'{name}_hand{side}', M, sx, ha); ha.scale = (1.7, 1.7, 1.7)
        sh.rotation_euler = (0, sx * math.radians(-8), 0); el.rotation_euler = (math.radians(10), 0, 0)
        P['arm'][side] = (sh, el, ha)
    return P
