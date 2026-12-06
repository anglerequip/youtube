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
        tskin=dk.toon('tskin', C('#e7b48f'), thr=-0.35), tnose=dk.toon('tnose', C('#e3ab88'), thr=-0.35), iris=dk._em_mat('iris', C('#4a3020')),
        hair=dk.toon('hair', C('#5a3220'), thr=-0.2), beanie=dk.toon('beanie', C('#2c8f86'), thr=-0.2),
        jacket=dk.toon('jacket', C('#e9b931'), thr=-0.1), jeans=dk.toon('jeans', C('#33466a'), thr=-0.1),
        welly=dk.toon('welly', C('#3f6e3a'), thr=-0.1), frame=dk._em_mat('frame', C('#1d1916')),
        freckle=dk._em_mat('freckle', C('#b9765a')), toggle=dk.toon('toggle', C('#f2ead8'), thr=-0.3))
    return M


def build_head(M):
    """Theo's head, v4 (Caesar, 4 Dec: 'the face clips through, and the hair and the hat'). Quality first:
    one dense, smooth head with the nose sculpted INTO it (no separate nose piece), and the cap, cuff, hair, eye
    whites, irises and catch lights all grown from that same surface: projected onto it and lifted a fixed distance
    along its normal, with closed rims down to the skin. Nothing is a separate shape pushed into the head, so
    nothing can poke through. Only the ears are separate, tucked under the hair."""
    from mathutils.bvhtree import BVHTree
    INK, dark = M['ink'], M['dark']
    before = set(bpy.data.objects)
    R = 0.112

    def nose_dy(x, z):
        """forward push of the nose at (x, z) in metres: a straight bridge to a small defined tip, tucked under"""
        if z > 0.04 or z < -0.03: return 0.0
        if z >= -0.012:
            t = (0.04 - z) / 0.052; prof = 0.024 * t ** 1.3
        else:
            t = (z + 0.03) / 0.018; prof = 0.024 * (math.sin(t * math.pi / 2) ** 0.8)
        w = 0.0075 + 0.0075 * max(0.0, min(1.0, (0.04 - z) / 0.052))
        tip = 0.0045 * math.exp(-((z + 0.009) / 0.008) ** 2 - (x / 0.012) ** 2)
        return prof * math.exp(-(x / w) ** 2) + tip

    def fn(v):
        x, y, z = v.x / R, v.y / R, v.z / R
        front = max(0.0, -y)
        x *= 0.8; y *= 0.88; z *= 1.08 if z > 0 else 1.0
        a = math.atan2(y, x); rxy = math.hypot(x, y)
        sq = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** (-0.25)
        rxy *= 1 + 0.3 * (sq - 1); x, y = rxy * math.cos(a), rxy * math.sin(a)
        def ss(e0, e1, t):
            t = max(0.0, min(1.0, (t - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
        k = ss(-0.1, -1.0, z)                        # a clean jaw narrowing to a defined chin (smooth weights only)
        x *= (1 - 0.2 * k * k)
        y -= 0.08 * k * front
        y += 0.12 * ss(0.3, 1.1, z) * front           # forehead slopes back
        y += 0.03 * front * math.exp(-((z - 0.09) / 0.1) ** 2) * math.exp(-((abs(x) - 0.33) / 0.16) ** 2)   # soft sockets
        X, Y, Z = x * R, y * R, z * R
        if front > 0.5: Y -= nose_dy(X, Z) * min(1.0, (front - 0.5) / 0.3)
        return Vector((X, Y, Z))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=120, radius=R)
    for v in bm.verts: v.co = fn(v.co.copy())
    for _ in range(6):                               # relax the surface so the painted light and shade edges stay clean
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    head_bm = bm.copy()
    head = kit.from_bm('t_head', bm, M['tskin'], smooth_angle=None)
    for p in head.data.polygons: p.use_smooth = True
    dk.hull(head, INK, 0.004)
    bvh = BVHTree.FromBMesh(head_bm)

    def ray_front(x, z):
        hit, nor, _, _ = bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return hit, nor
    def surf(x, z, out=0.0):
        hit, nor = ray_front(x, z)
        if hit is None: return Vector((x, -R * 0.84, z)), Vector((0, -1, 0))
        return hit + nor * out, nor
    def stroke(name, pts, w=0.0015, out=0.0012, mat=None):
        return line_world(name, [surf(x, z, out)[0] for x, z in pts], mat or dark, w)
    def lift(p, off):
        """the head surface point nearest p, pushed out along a smoothed normal"""
        loc, nor, _, _ = bvh.find_nearest(p)
        n2 = (nor + (loc / max(1e-6, loc.length)) * 0.6).normalized()
        return loc + n2 * off

    # ---- decals: a polar grid in the face plane, ray-projected onto the head; origin at the centre (eye pivots)
    def decal(name, cx, cz, shape, off, mat, rings=6, segs=40):
        cen, _ = surf(cx, cz, off)
        bm2 = bmesh.new(); grid = []
        c0 = bm2.verts.new((0, 0, 0))
        for r_ in range(1, rings + 1):
            row = []
            for s_ in range(segs):
                a = 2 * math.pi * s_ / segs
                dx, dz = shape(a, r_ / rings)
                p_, _ = surf(cx + dx, cz + dz, off)
                row.append(bm2.verts.new(p_ - cen))
            grid.append(row)
        for s_ in range(segs):
            bm2.faces.new((c0, grid[0][s_], grid[0][(s_ + 1) % segs]))
        for r_ in range(rings - 1):
            for s_ in range(segs):
                s1 = (s_ + 1) % segs
                bm2.faces.new((grid[r_][s_], grid[r_ + 1][s_], grid[r_ + 1][s1], grid[r_][s1]))
        bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
        o = kit.from_bm(name, bm2, mat, smooth_angle=None)
        for p in o.data.polygons: p.use_smooth = True
        if o.data.polygons[0].normal.y > 0:
            for p in o.data.polygons: p.flip()
        o.location = cen
        return o

    # ---- eyes: almond whites, irises clipped to the white, catch lights
    EX, EZ, ERX, ERZ = 0.033, 0.024, 0.0155, 0.0105
    def almond(a, r):
        c, s = math.cos(a), math.sin(a)
        zs = s * (0.82 if s > 0 else 0.92)
        return ERX * c * r, ERZ * zs * r * (1 - 0.18 * abs(c) ** 3)
    eyes = []
    for sx in (-1, 1):
        cx = sx * EX
        e = decal(f't_eye{sx}', cx, EZ, almond, 0.0009, M['white'])
        dk.hull(e, INK, 0.0012)
        icx, icz, ir = -sx * 0.0015, -0.001, 0.0082
        def iris_shape(a, r, icx=icx, icz=icz, ir=ir):
            dx, dz = ir * math.cos(a) * r + icx, ir * math.sin(a) * r + icz
            # keep it inside the almond: limit the height at this x to the white's edge
            u = max(-0.999, min(0.999, dx / ERX))
            top = ERZ * 0.82 * math.sqrt(1 - u * u) * (1 - 0.18 * abs(u) ** 3) * 0.97
            bot = ERZ * 0.92 * math.sqrt(1 - u * u) * (1 - 0.18 * abs(u) ** 3) * 0.97
            dx = max(-ERX * 0.97, min(ERX * 0.97, dx))
            return dx, max(-bot, min(top, dz))
        i = decal(f't_iris{sx}', cx, EZ, iris_shape, 0.0016, M['iris'], rings=4, segs=32)
        def glint_shape(a, r):
            return 0.0024 * math.cos(a) * r + 0.0032, 0.0024 * math.sin(a) * r + 0.0026
        g = decal(f't_glint{sx}', cx, EZ, glint_shape, 0.0022, M['white'], rings=2, segs=16)
        eyes.append((e, i, g))
        # upper lid line just above the white, a little heavier at the outer corner; a short crease above it
        stroke(f't_lid{sx}', [(cx - sx * ERX * 1.02, EZ + 0.001), (cx - sx * ERX * 0.45, EZ + ERZ * 0.82),
                              (cx + sx * ERX * 0.35, EZ + ERZ * 0.86), (cx + sx * ERX * 1.05, EZ + 0.0015)], w=0.0022, out=0.0024)
        stroke(f't_crease{sx}', [(cx - sx * ERX * 0.4, EZ + ERZ * 1.45), (cx + sx * ERX * 0.5, EZ + ERZ * 1.5)], w=0.0009, out=0.0012)
    # brows: straight, angled up a little at the outside; his left one a touch higher (the grin side)
    brows = []
    for sx, lift_ in ((-1, 0.0), (1, 0.003)):
        brows.append(stroke(f't_brow{sx}', [(sx * 0.013, 0.046), (sx * 0.031, 0.05 + lift_), (sx * 0.052, 0.051 + lift_)], w=0.0036, out=0.0042, mat=M['hair']))
    # nose: drawn nostril and a hint of the wing (the shape itself is part of the head)
    stroke('t_noseside', [(0.006, 0.032), (0.0095, 0.008), (0.012, -0.01), (0.009, -0.019)], w=0.0012, out=0.0012)
    stroke('t_nosetip', [(-0.008, -0.019), (-0.002, -0.022), (0.006, -0.021)], w=0.0011, out=0.0012)
    stroke('t_nostrilR', [(-0.009, -0.018), (-0.005, -0.021)], w=0.001, out=0.0012)
    stroke('t_nostrilL', [(0.009, -0.018), (0.005, -0.021)], w=0.001, out=0.0012)
    # mouth: a relaxed one-sided grin, a dimple and the chin line
    mouth = stroke('t_mouth', [(-0.02, -0.047), (-0.005, -0.05), (0.011, -0.048), (0.024, -0.04)], w=0.0022, out=0.0014)
    stroke('t_dimple', [(0.029, -0.036), (0.03, -0.043)], w=0.0011, out=0.0012)
    stroke('t_chin', [(-0.008, -0.094), (0.0, -0.096), (0.008, -0.094)], w=0.0011, out=0.0012)

    # ---- cap, cuff and hair: bands of the head surface, measured against a cap plane tilted back 18 degrees
    A = math.radians(18)
    NRM = Vector((0, math.sin(A), math.cos(A))); FWD = Vector((0, -math.cos(A), math.sin(A))); SIDE = Vector((1, 0, 0))
    HC = 0.056                                      # bottom edge of the cap's cuff, along NRM
    def phi(p): return math.atan2(p.dot(SIDE), p.dot(FWD))      # 0 = straight ahead, +-pi = the back
    def hairline(f):
        """lower edge of the hair along NRM: a swept, toothed fringe in front, short above the ears, nape at the back"""
        af = abs(f)
        if af < 1.05:
            u = (f + 1.05) / 2.1                      # 0 at his right temple .. 1 at his left temple
            teeth = 7
            saw = (u * teeth) % 1.0                   # sawtooth swept toward his right
            base = HC - 0.004 - 0.004 * math.cos(f * 1.5)
            return base - 0.008 * (1 - saw) ** 1.6
        if af < 1.95:                                 # clear above the ears, with a short sideburn point in front of them
            return HC - 0.009 - 0.02 * math.exp(-((af - 1.22) / 0.09) ** 2)
        k = min(1.0, (af - 1.95) / 0.6)               # back: down to the nape behind the ears, finished in short points
        k = k * k * (3 - 2 * k)
        pts = 0.006 * (1 - ((af * 9.0) % 1.0)) ** 1.5 * k
        return HC - 0.009 - 0.115 * k - pts
    def band(name, lo, hi, off, mat, thick=None):
        """the head's faces between lo(phi) and hi(phi), boundary snapped exactly onto the lines, lifted by off,
        with a solidify rim that closes the gap down to the skin"""
        bm2 = head_bm.copy()
        H = lambda p: p.dot(NRM)
        drop = [f for f in bm2.faces
                if not (lo(phi(f.calc_center_median())) <= H(f.calc_center_median()) <= hi(phi(f.calc_center_median())))]
        bmesh.ops.delete(bm2, geom=drop, context='FACES')
        bound = set(v for e in bm2.edges if e.is_boundary for v in e.verts)
        for v in bm2.verts:
            p = v.co.copy()
            if v in bound:
                f_ = phi(p); l_, h_ = lo(f_), hi(f_); hp = H(p)
                tgt = l_ if abs(hp - l_) < abs(hp - h_) else h_
                p = p + NRM * (tgt - hp)
            v.co = lift(p, off(phi(p), H(p)) if callable(off) else off)
        o = kit.from_bm(name, bm2, mat, smooth_angle=None)
        for p in o.data.polygons: p.use_smooth = True
        sol = o.modifiers.new('rim', 'SOLIDIFY'); sol.thickness = (thick or (off if not callable(off) else 0.012)) + 0.002
        sol.offset = -1.0; sol.use_rim = True; sol.use_even_offset = True
        return o
    TOP = 1.0
    hair = band('t_hair', hairline, lambda f: HC + 0.012, 0.0045, M['hair'], thick=0.006)
    dk.hull(hair, INK, 0.0025)
    cuff = band('t_bcuff', lambda f: HC, lambda f: HC + 0.03, 0.018, M['beanie'])
    dk.hull(cuff, INK, 0.0035)
    def cap_off(f, h):
        return 0.012 + 0.024 * max(0.0, min(1.0, (h - HC - 0.03) / 0.07)) ** 1.3
    cap = band('t_beanie', lambda f: HC + 0.026, lambda f: TOP, cap_off, M['beanie'], thick=0.012)
    dk.hull(cap, INK, 0.0035)
    # drawn knit ribs on the cuff: short vertical strokes that sit on its surface
    for k in range(26):
        f = -math.pi + 2 * math.pi * (k + 0.5) / 26
        pts = []
        for h in (HC + 0.004, HC + 0.015, HC + 0.026):
            d = (FWD * math.cos(f) + SIDE * math.sin(f)).normalized()
            hit, nor, _, _ = bvh.ray_cast(NRM * h + d * 1.0, -d)
            if hit is None: break
            pts.append(lift(hit, 0.0186))
        if len(pts) == 3: line_world(f't_rib{k}', pts, dark, 0.0008)
    # ears: neat, close to the head, their tops tucked under the hair
    for sx in (-1, 1):
        hit, nor, _, _ = bvh.ray_cast(Vector((sx * 1.0, 0.012, 0.0)), Vector((-sx, 0, 0)))
        ear = kit.cyl(f't_ear{sx}', 0.021, 0.01, loc=(hit.x + sx * 0.001, 0.014, 0.002), rot=(0, math.radians(90), 0), seg=32, mat=M['tskin'], bev=0.004)
        ear.scale = (1.0, 0.85, 1.25); ear.rotation_euler = (0, math.radians(90), sx * math.radians(-6)); dk.hull(ear, INK, 0.003)
        stroke_pts = [ear.location + Vector((sx * 0.006, -0.002, 0.012)), ear.location + Vector((sx * 0.007, -0.006, 0.0)), ear.location + Vector((sx * 0.006, -0.002, -0.012))]
        line_world(f't_earline{sx}', stroke_pts, dark, 0.0009)
    head_bm.free()
    objs = [o for o in bpy.data.objects if o not in before]
    return objs, dict(head=head, brows=brows, mouth=mouth, eyes=eyes)


def build(M, pos=(0, 0, 0), face=0.0, name='theo'):
    M = materials(M); INK = M['ink']
    head_objs, H = build_head(M)
    P = dict(H=H)
    root = empty(f'{name}_root', pos); root.rotation_euler = (0, 0, math.radians(face))
    hips = empty(f'{name}_hips', (0, 0, 0.86), root); chest = empty(f'{name}_chest', (0, 0, 0.25), hips)
    neck = empty(f'{name}_neck', (0, 0.0, 0.33), chest)
    headp = empty(f'{name}_head', (0, 0, 0.12), neck); headp.scale = (1.55, 1.55, 1.55)
    for o in head_objs:
        if o.parent is None: o.parent = headp
    P.update(root=root, hips=hips, chest=chest, neck=neck, head=headp)
    def own(o, par, w=0.007):
        o.parent = par; dk.hull(o, INK, w); return o
    nk = dk.prism(f'{name}_neckm', [(-0.08, 0.064), (0.06, 0.058)], sides=12, mat=M['tskin'], smooth_angle=60); own(nk, neck)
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
