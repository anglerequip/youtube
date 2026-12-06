"""Skit engine additions, batch 2 (Caesar, 5 Dec 2026: "mouth and fingers looked weird").

Executed inside skit.py's namespace after both characters exist:
  * shaped mouths: one mesh per character with shape keys (rest, A, E, O, mid, smile, frown), its vertices projected
    onto the head so it hugs the face. A constant ink rim draws the closed mouth as a line; open shapes show a dark
    mouth with upper teeth and a tongue. Visemes come from the words in the timeline (letters -> mouth shape),
    scaled by the voice envelope, so M/B/P close, O/U round and E/I widen.
  * grip hands: a hand modelled around the thing it holds (fingers swept along the object's outline, palm hugging
    its back, thumb wrapping the other way), parented to the object. The character's own hand is hidden while it
    holds something, so nothing can pass through the object."""
import math, re
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


def _em(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; [n.remove(x) for x in list(n)]
    e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1.0); e.inputs['Strength'].default_value = 1.0
    o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


FX_INK = _em('fx_ink', (0.035, 0.022, 0.016))
FX_INK.use_backface_culling = True
try: FX_INK.use_backface_culling_shadow = True
except Exception: pass
FX_DARK = _em('fx_mouthdark', (0.11, 0.025, 0.03))
FX_TEETH = _em('fx_teeth', (0.93, 0.91, 0.86))
FX_TONGUE = _em('fx_tongue', (0.62, 0.22, 0.24))

# ------------------------------------------------------------------------------------------------ shaped mouths
NU, NV = 19, 6          # columns across, interior rows down
VIS = ('A', 'E', 'O', 'mid')


def _shape_params(kind, W0):
    """(half width, open height, profile exponent, share of the opening above the lip line)"""
    return {'rest': (W0, 0.0, 0.5, 0.35),
            'A': (W0 * 0.86, W0 * 0.95, 0.62, 0.28),
            'E': (W0 * 1.12, W0 * 0.36, 0.32, 0.42),
            'O': (W0 * 0.5, W0 * 0.78, 0.5, 0.45),
            'mid': (W0 * 0.95, W0 * 0.38, 0.5, 0.32)}[kind]


def build_mouth(c, head_obj, W0, b, xc, zc, lift=0.0016, corner_up=0.0):
    """A mouth mesh for character c on head_obj (both under c.headc)."""
    bm0 = bmesh.new(); bm0.from_mesh(head_obj.data); bm0.transform(head_obj.matrix_local)
    bm0.normal_update(); bvh = BVHTree.FromBMesh(bm0)

    def proj(x, z):
        hit, nor, _, _ = bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        if hit is None:
            return Vector((x, -0.1, z))
        return hit + nor * lift

    def grid(W, H, p, tf, smile=0.0):
        rows = []
        for r in range(NV + 2):
            row = []
            for i in range(NU):
                u = -1 + 2 * i / (NU - 1)
                f = max(0.0, 1 - u * u) ** p
                zl = corner_up * u * u + smile * u * u
                top = zl + H * tf * f; bot = zl - H * (1 - tf) * f
                if r == 0:
                    x, z = u * (W + b * 0.9), top + b
                elif r == NV + 1:
                    x, z = u * (W + b * 0.9), bot - b
                else:
                    v = (r - 1) / (NV - 1)
                    x, z = u * W, top + (bot - top) * v
                row.append(proj(xc + x, zc + z))
            rows.append(row)
        return [v for row in rows for v in row]

    me = bpy.data.meshes.new(f'{c.nm}_mouthfx')
    verts = grid(*_shape_params('rest', W0))
    faces, mats = [], []
    for r in range(NV + 1):
        for i in range(NU - 1):
            a = r * NU + i
            faces.append((a, a + NU, a + NU + 1, a + 1))
            if r == 0 or r == NV:
                mats.append(0)
            else:
                band = (r - 1) / max(1, NV - 2)
                mats.append(2 if r == 1 else (3 if r == NV - 1 else 1))
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in (FX_INK, FX_DARK, FX_TEETH, FX_TONGUE): me.materials.append(m)
    for p_, mi in zip(me.polygons, mats): p_.material_index = mi
    o = bpy.data.objects.new(f'{c.nm}_mouthfx', me); kit.link(o); o.parent = c.headc
    o.shape_key_add(name='Basis')
    keys = {}
    for kind in VIS:
        k = o.shape_key_add(name=kind); k.interpolation = 'KEY_LINEAR'
        for j, v in enumerate(grid(*_shape_params(kind, W0))): k.data[j].co = v
        keys[kind] = k
    for kind, s in (('smile', W0 * 0.32), ('frown', -W0 * 0.3)):
        k = o.shape_key_add(name=kind)
        for j, v in enumerate(grid(*_shape_params('rest', W0), smile=s)): k.data[j].co = v
        keys[kind] = k
    c.mfx, c.mfx_keys = o, keys
    for x in (c.mouth_line, c.mouth_o):
        x.hide_render = True; x.hide_viewport = True
    return o


def _word_visemes(word):
    """letters -> [(viseme, weight)] with rough English digraphs. 'M' is the closed mouth."""
    w = re.sub(r"[^a-z]", '', word.lower())
    if not w:
        return [('mid', 1.0)]
    if len(w) > 2 and w.endswith('e') and w[-2] not in 'aeiou':
        w = w[:-1]
    out, i = [], 0
    while i < len(w):
        d = w[i:i + 2]
        if d in ('oo', 'ou', 'ow', 'oa'):
            out.append(('O', 1.2)); i += 2; continue
        if d in ('ee', 'ea', 'ie', 'ey', 'ai', 'ay'):
            out.append(('E', 1.2)); i += 2; continue
        if d in ('th', 'sh', 'ch', 'ck', 'ng', 'gh'):
            out.append(('mid', 0.6)); i += 2; continue
        ch = w[i]
        if ch in 'mbp': out.append(('M', 0.7))
        elif ch in 'fv': out.append(('mid', 0.5))
        elif ch == 'a': out.append(('A', 1.0))
        elif ch in 'eiy': out.append(('E', 0.9))
        elif ch in 'ouw': out.append(('O', 1.0))
        elif ch in 'rl': out.append(('mid', 0.5))
        else: out.append(('mid', 0.45))
        i += 1
    return out


def viseme_track(who):
    """per-frame weights {A,E,O,mid} for one character, from the timeline words, smoothed."""
    W = {k: np.zeros(N + 2) for k in VIS}
    for L in TL['lines']:
        if L['who'].lower() != who: continue
        for wd in L['words']:
            t0, t1 = L['start'] + wd['s'], L['start'] + wd['e']
            seq = _word_visemes(wd['w']); tot = sum(x[1] for x in seq)
            acc = t0
            for vis, wgt in seq:
                d = (t1 - t0) * wgt / tot
                f0, f1 = int(round(acc * FPS)), int(round((acc + d) * FPS))
                if vis != 'M':
                    for f in range(max(0, f0), min(N + 2, max(f1, f0 + 1))):
                        W[vis][f] = 1.0
                acc += d
    ker = np.array([0.15, 0.7, 0.15]) if FPS <= 30 else np.array([0.08, 0.22, 0.4, 0.22, 0.08])
    for k in VIS:
        W[k] = np.convolve(W[k], ker, mode='same')
    return W


VTR = {'nils': viseme_track('nils'), 'theo': viseme_track('theo')}


def set_mouth(c, who, f, t, op, sm):
    """op: 0..1 voice level, sm: smile track (-1..1)"""
    keys = c.mfx_keys; V = VTR[who]
    g = min(1.0, 0.35 + 0.9 * op) if op > 0.02 else 0.0
    for k in VIS:
        keys[k].value = float(min(1.0, V[k][f] * g)) if f < len(V[k]) else 0.0
    base = 0.0 if who == 'theo' else 0.2           # Nils's resting smirk is in the shape
    s = (sm - base)
    keys['smile'].value = max(0.0, min(1.0, s)) * (0.6 if op > 0.05 else 1.0)
    keys['frown'].value = max(0.0, min(1.0, -s))


def key_mouth_fx(f):
    for c in (NILS, THEO):
        if hasattr(c, 'mfx_keys'):
            for k in c.mfx_keys.values(): k.keyframe_insert('value', frame=f)


# Nils: drawn line from x -0.026..0.028 at z -0.1; Theo: -0.02..0.024 at z -0.047 (head-local units)
build_mouth(NILS, bpy.data.objects['head'], 0.026, 0.0019, NILS.mouth_xc, NILS.mouth_zc + 0.001, corner_up=0.002)
build_mouth(THEO, bpy.data.objects['t_head'], 0.021, 0.0017, THEO.mouth_xc, THEO.mouth_zc + 0.001, corner_up=0.0015)


# ------------------------------------------------------------------------------------------------ grip hands
GRIPS = []     # (parent, wrist point, heel centre) in the parent's local space, for the wrist links
def _loop(a, b, r):
    """a rounded rectangle loop in XY: half extents a, b of the straight parts, corner radius r. Returns a function
    s (arc length, counter-clockwise from (+a+r, 0)) -> (point, outward normal) and the loop length."""
    segs = [('l', Vector((a + r, -b)), Vector((a + r, b))), ('c', Vector((a, b)), 0.0), ('l', Vector((a, b + r)), Vector((-a, b + r))),
            ('c', Vector((-a, b)), math.pi / 2), ('l', Vector((-a - r, b)), Vector((-a - r, -b))), ('c', Vector((-a, -b)), math.pi),
            ('l', Vector((-a, -b - r)), Vector((a, -b - r))), ('c', Vector((a, -b)), 1.5 * math.pi)]
    lens = []
    for sg in segs:
        lens.append((sg[2] - sg[1]).length if sg[0] == 'l' else r * math.pi / 2)
    total = sum(lens)

    def at(s):
        s = s % total
        # start the loop at the middle of the +X side
        s = (s + lens[0] / 2) % total
        for sg, L in zip(segs, lens):
            if s <= L or L == lens[-1] and sg is segs[-1]:
                if sg[0] == 'l':
                    d = (sg[2] - sg[1]).normalized() if L > 1e-9 else Vector((0, 1))
                    p = sg[1] + d * s; n = Vector((d.y, -d.x))
                else:
                    ang = sg[2] + (s / r if r > 1e-9 else 0)
                    n = Vector((math.cos(ang), math.sin(ang))); p = sg[1] + n * r
                return p, n
            s -= L
        return segs[0][1], Vector((1, 0))
    return at, total


def _tube(name, pts, rad, mat, tip=True, ring=12):
    bm = bmesh.new()
    rings = []
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        x = d.cross(up).normalized(); y = d.cross(x).normalized()
        rr = rad * (1.0 if k < len(pts) - 2 else 0.94)
        rings.append([bm.verts.new(p + (x * math.cos(2 * math.pi * j / ring) + y * math.sin(2 * math.pi * j / ring)) * rr) for j in range(ring)])
    for k in range(len(rings) - 1):
        for j in range(ring):
            bm.faces.new((rings[k][j], rings[k][(j + 1) % ring], rings[k + 1][(j + 1) % ring], rings[k + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    if tip:   # a rounded fingertip: a hemisphere cap
        d = (pts[-1] - pts[-2]).normalized(); c0 = pts[-1]
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        x = d.cross(up).normalized(); y = d.cross(x).normalized()
        prev = rings[-1]; rr = rad * 0.94
        for q in range(1, 4):
            a_ = (math.pi / 2) * q / 4
            cur = [bm.verts.new(c0 + d * math.sin(a_) * rr + (x * math.cos(2 * math.pi * j / ring) + y * math.sin(2 * math.pi * j / ring)) * rr * math.cos(a_)) for j in range(ring)]
            for j in range(ring):
                bm.faces.new((prev[j], prev[(j + 1) % ring], cur[(j + 1) % ring], cur[j]))
            prev = cur
        apex = bm.verts.new(c0 + d * rr)
        for j in range(ring):
            bm.faces.new((prev[j], prev[(j + 1) % ring], apex))
    else:
        bm.faces.new(rings[-1])
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); kit.link(o); me.materials.append(mat)
    return o


def grip_hand(name, parent, skin, a, b, r, fr, s_knuckle, finger_len, palm_len, z_fingers, z_thumb, thumb_len,
              palm_t=None, palm_h=None, ink_w=0.0016, direction=1, wrist_out=0.03, wrist_dz=-0.03, heel_r=None):
    """Build a hand gripping an object whose cross-section (XY, object-local) is the rounded rectangle (a, b, r) and whose
    axis is Z. Fingers start at arc length s_knuckle and wrap `direction` (+1 counter-clockwise) for finger_len; the palm
    hugs the outline back from the knuckles for palm_len; the thumb wraps the other way from the palm's end.
    All sizes are in the object's local units. Returns (objects, wrist point in object-local coords)."""
    at, total = _loop(a, b, r)
    objs = []
    off = fr * 1.04
    def path(s0, length, z, rad, n=14):
        out = []
        for k in range(n + 1):
            p, nn = at(s0 + direction * length * k / n)
            q = p + nn * (rad * 1.04)
            out.append(Vector((q.x, q.y, z)))
        return out
    lengths = [0.92, 1.0, 0.96, 0.8]           # index, middle, ring, little
    for k, z in enumerate(z_fingers):
        rad = fr * (1.0 if k < 3 else 0.88)
        pts = path(s_knuckle - direction * fr * 0.6, finger_len * lengths[k % 4], z, rad)
        objs.append(_tube(f'{name}_f{k}', pts, rad, skin))
    # palm: a slab that follows the outline back from the knuckles
    palm_t = palm_t or fr * 1.5; palm_h = palm_h or (max(z_fingers) - min(z_fingers) + 2.1 * fr)
    zc = (max(z_fingers) + min(z_fingers)) / 2
    bm = bmesh.new(); cols = []
    n = 10
    for k in range(n + 1):
        s = s_knuckle - direction * palm_len * k / n
        p, nn = at(s)
        base = p + nn * 0.0008
        col = []
        for (dt, dz) in ((0, -1), (1, -1), (1, 1), (0, 1)):
            q = base + nn * (palm_t * dt)
            col.append(bm.verts.new((q.x, q.y, zc + dz * palm_h / 2 * (1 - 0.12 * k / n))))
        cols.append(col)
    for k in range(n):
        for j in range(4):
            bm.faces.new((cols[k][j], cols[k][(j + 1) % 4], cols[k + 1][(j + 1) % 4], cols[k + 1][j]))
    bm.faces.new(cols[0]); bm.faces.new(list(reversed(cols[-1])))
    # heel of the hand: extend toward the wrist
    p_end, n_end = at(s_knuckle - direction * palm_len)
    tang = (at(s_knuckle - direction * palm_len - direction * 0.002)[0] - p_end).normalized()
    wrist = Vector((p_end.x, p_end.y, zc + wrist_dz)) + Vector((n_end.x, n_end.y, 0)) * (palm_t * 0.5 + wrist_out) + Vector((tang.x, tang.y, 0)) * 0.01
    me = bpy.data.meshes.new(f'{name}_palm'); bm.normal_update(); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = False
    palm = bpy.data.objects.new(f'{name}_palm', me); kit.link(palm); me.materials.append(skin)
    sub = palm.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    objs.append(palm)
    # the heel: a short tapered link from the palm's end to the wrist
    mid = Vector((p_end.x, p_end.y, zc)) + Vector((n_end.x, n_end.y, 0)) * palm_t * 0.5
    objs.append(_tube(f'{name}_heel', [mid, mid.lerp(wrist, 0.5), wrist], heel_r or palm_h * 0.33, skin, tip=True))
    # thumb: from the palm's end, wrapping the other way
    pts = []
    for k in range(10):
        p, nn = at(s_knuckle - direction * (palm_len - fr * 0.4) - direction * thumb_len * k / 9)
        q = p + nn * (fr * 1.12 * 1.04)
        pts.append(Vector((q.x, q.y, z_thumb + (zc - z_thumb) * 0.0)))
    objs.append(_tube(f'{name}_thumb', pts, fr * 1.12, skin))
    for o in objs:
        o.parent = parent
        dk.hull(o, FX_INK, ink_w)
    GRIPS.append((parent, wrist.copy(), mid.copy()))
    return objs, wrist


NSKIN = bpy.data.objects['nils_handR_palm'].data.materials[0]
TSKIN = bpy.data.objects['theo_handR_palm'].data.materials[0]


def hide_hand(c, side, hidden):
    ha = c.arm[side][2]
    s = ha.get('s0')
    if s is None:
        ha['s0'] = tuple(ha.scale); s = ha['s0']
    ha.scale = (1e-4,) * 3 if hidden else tuple(s)


# wrist links (reviewer 2026-12-05, Salmon: "hands floating loose from sleeves"). A grip hand is placed by its wrist
# point on the hidden hand's pivot, but the sleeves are wide and the grip turns with the object, not the forearm, so the
# hand could read as detached. A skin-coloured wrist now runs from inside the cuff to the heel of whichever grip hand
# sits on that pivot, every frame.
def _unit_cyl(name, mat, seg=16):
    bm = bmesh.new()
    lo = [bm.verts.new((math.cos(2 * math.pi * j / seg), math.sin(2 * math.pi * j / seg), 0.0)) for j in range(seg)]
    hi = [bm.verts.new((math.cos(2 * math.pi * j / seg), math.sin(2 * math.pi * j / seg), 1.0)) for j in range(seg)]
    for j in range(seg):
        bm.faces.new((lo[j], lo[(j + 1) % seg], hi[(j + 1) % seg], hi[j]))
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi); bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); kit.link(o); me.materials.append(mat)
    s_ = dk.hull(o, FX_INK, 0.05); s_.thickness = 0.05      # local units: radius 1 -> about 1.6 mm of ink at r 0.033
    o.scale = (1e-4,) * 3
    return o


WRIST_LINKS = {}
for _c, _skin in ((NILS, NSKIN), (THEO, TSKIN)):
    for _sd in ('R', 'L'):
        WRIST_LINKS[(_c.nm, _sd)] = (_c, _sd, _unit_cyl(f'{_c.nm}_wrist{_sd}', _skin))

# free hands: the sculpted hand sits 1-2 cm below a wide cuff, so it read as floating (reviewers 2026-12-05, batch 6).
# A static skin wrist runs from inside the sleeve into the palm, on the elbow pivot so it follows the forearm.
for _c, _skin in ((NILS, NSKIN), (THEO, TSKIN)):
    for _sd in ('R', 'L'):
        _el, _ha = _c.arm[_sd][1], _c.arm[_sd][2]
        _w = _unit_cyl(f'{_c.nm}_freewrist{_sd}', _skin)
        _w.parent = _el
        _z0 = _ha.location.z - 0.035; _z1 = _ha.location.z + 0.05
        _r = 0.05 if _c is NILS else 0.042
        _w.location = (0.0, 0.0, _z0); _w.rotation_euler = (0, 0, 0); _w.scale = (_r, _r, _z1 - _z0)


def update_wrist_links():
    if os.environ.get('NO_WRIST'): return
    bpy.context.view_layer.update()
    for (nm, sd), (c, sd_, o) in WRIST_LINKS.items():
        sh, el, ha = c.arm[sd][:3]
        best = None
        if ha.scale.x < 0.01:
            hp = ha.matrix_world.translation
            for par, wr, mid in GRIPS:
                mw = par.matrix_world
                if mw.to_scale().x < 0.05:
                    continue
                d = ((mw @ wr) - hp).length
                if d < 0.06 and (best is None or d < best[0]):
                    best = (d, mw @ mid, mw.to_scale().x)
        if best is None:
            o.scale = (1e-4,) * 3
            continue
        a = el.matrix_world @ (ha.location + Vector((0.0, 0.0, 0.06)))     # 6 cm up inside the sleeve
        b = best[1]
        v = b - a
        if v.length < 1e-4:
            o.scale = (1e-4,) * 3
            continue
        o.location = a
        o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        r = 0.026 * min(1.5, max(0.8, best[2]))
        o.scale = (r, r, v.length)


def place_held(obj, wrist_local, hand_piv, rot_euler, scale):
    """put obj (scale, rotation) so that its local wrist point lands on the character's wrist (hand pivot)"""
    obj.rotation_euler = rot_euler; obj.scale = (scale,) * 3
    R = rot_euler.to_matrix()
    hp = hand_piv.matrix_world.translation
    obj.location = hp - R @ (Vector(wrist_local) * scale)
