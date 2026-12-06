"""Toon fish props for the batch-3 skits (exec'd from a scene's act()). A fish lies along its local +Z: the tail fin
sits below z = 0, the narrow tail wrist (where a hand grips) at z ~ 0.06 L, the head at z = L. Sides face +-X."""


def _fish_mesh(name, L, depth, width, mats, bars=0):
    """body: a lofted ellipse, tall (Y) and thin (X); mats = (back, belly, bar)"""
    bm = bmesh.new(); n_r = 28; ring = 16; rings = []
    for k in range(n_r + 1):
        s = k / n_r; z = 0.04 * L + s * 0.96 * L
        # profile: thin tail wrist, deepest at ~55%, rounded snout
        prof = (0.16 + 0.84 * math.sin(math.pi * min(1.0, (s * 0.92) ** 0.8))) * (1.0 - 0.6 * max(0.0, s - 0.88) / 0.12)
        prof = max(prof, 0.04)
        rings.append([bm.verts.new(Vector((math.cos(2 * math.pi * j / ring) * width * prof * 0.5,
                                           math.sin(2 * math.pi * j / ring) * depth * prof * 0.5, z))) for j in range(ring)])
    faces = []
    for k in range(n_r):
        for j in range(ring):
            faces.append((bm.faces.new((rings[k][j], rings[k][(j + 1) % ring], rings[k + 1][(j + 1) % ring], rings[k + 1][j])), k, j))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    for f, k, j in faces:
        cy = sum(v.co.y for v in f.verts) / 4
        f.material_index = 1 if cy < -depth * 0.08 else 0
        if bars and f.material_index == 0 and 0.25 < k / n_r < 0.85 and int((k / n_r - 0.25) * bars / 0.6) % 2 == 0:
            f.material_index = 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); kit.link(o)
    for m in mats: me.materials.append(m)
    return o


def _fin(name, pts, mat, thick=0.004):
    """a flat fin in the YZ plane from a 2D outline [(y, z), ...]"""
    bm = bmesh.new()
    vs = [bm.verts.new(Vector((-thick / 2, y, z))) for y, z in pts] + [bm.verts.new(Vector((thick / 2, y, z))) for y, z in pts]
    n = len(pts)
    bm.faces.new(vs[:n][::-1]); bm.faces.new(vs[n:])
    for i in range(n):
        bm.faces.new((vs[i], vs[(i + 1) % n], vs[n + (i + 1) % n], vs[n + i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); kit.link(o); me.materials.append(mat)
    return o


def make_fish(name, L, kind, ink, pal=None):
    """kind: 'pike' | 'perch' | 'grayling' (body shape). pal = (back, belly, bar, fin, n_bars) recolours it for another
    species of the same build (muskie on the pike body, smallmouth on the perch body...). Returns (group, tail-wrist radius)."""
    T = lambda n, h: dk.toon(f'{name}_{n}', kit.hexc(h), thr=-0.2)
    if kind == 'pike':
        depth, width = 0.19 * L, 0.1 * L
        mats = (T('back', '#5f7a3a'), T('belly', '#e6dfb8'), T('spot', '#5f7a3a')); fin = T('fin', '#8a7a3a'); bars = 0
    elif kind == 'perch':
        depth, width = 0.30 * L, 0.13 * L
        mats = (T('back', '#7f8f3a'), T('belly', '#efe6c2'), T('bar', '#3c4a22')); fin = T('fin', '#d9573a'); bars = 6
    else:
        depth, width = 0.22 * L, 0.11 * L
        mats = (T('back', '#7c8794'), T('belly', '#e3e6ea'), T('bar', '#7c8794')); fin = T('fin', '#8a4f8f'); bars = 0
    if pal:
        mats = (T('back', pal[0]), T('belly', pal[1]), T('bar', pal[2])); fin = T('fin', pal[3]); bars = pal[4]
    g = empty(f'{name}_g')
    parts = [_fish_mesh(f'{name}_body', L, depth, width, mats, bars)]
    # tail fin below z = 0.05 L, a forked V
    tf = 0.24 * depth / 0.16 if kind == 'pike' else depth * 0.9
    parts.append(_fin(f'{name}_tail', [(0, 0.06 * L), (tf * 0.75, -0.1 * L), (0.0, -0.03 * L), (-tf * 0.75, -0.1 * L)], fin))
    if kind == 'grayling':        # the big sail dorsal
        parts.append(_fin(f'{name}_dorsal', [(depth * 0.4, 0.42 * L), (depth * 1.05, 0.36 * L), (depth * 1.0, 0.62 * L), (depth * 0.42, 0.72 * L)], fin))
    elif kind == 'perch':         # spiky front dorsal
        parts.append(_fin(f'{name}_dorsal', [(depth * 0.45, 0.42 * L), (depth * 0.8, 0.5 * L), (depth * 0.72, 0.6 * L), (depth * 0.82, 0.68 * L), (depth * 0.45, 0.76 * L)], fin))
    else:                         # pike: dorsal set far back near the tail
        parts.append(_fin(f'{name}_dorsal', [(depth * 0.3, 0.12 * L), (depth * 0.75, 0.2 * L), (depth * 0.38, 0.3 * L)], fin))
    parts.append(_fin(f'{name}_anal', [(-depth * 0.3, 0.14 * L), (-depth * 0.65, 0.2 * L), (-depth * 0.32, 0.28 * L)], fin))
    eye_w = dk.toon(f'{name}_eyew', kit.hexc('#f4f1e2'), thr=-0.2); eye_b = dk.toon(f'{name}_eyeb', kit.hexc('#1d1d1d'), thr=-0.2)
    for sx in (-1, 1):
        e = sphere(f'{name}_eye{sx}', (0.1 if kind == 'pike' else 0.12) * depth, (sx * width * 0.36, depth * 0.12, 0.9 * L), eye_w, seg=14, rings=8)
        p = sphere(f'{name}_pupil{sx}', e.dimensions.x * 0.28, (sx * (width * 0.36 + e.dimensions.x * 0.36), depth * 0.12, 0.9 * L), eye_b, seg=10, rings=6)
        parts += [e, p]
    for o in parts:
        o.parent = g; dk.hull(o, ink, 0.0016)
    return g, 0.16 * 0.5 * depth * 1.1


def make_rod(name, L, blank_hex, skin, ink, reel_hex='#c9ced3', spool_hex='#3f6fb5'):
    """a straight spinning rod along local +Z (cork from -0.1 to 0.2, blank to 0.2 + L), small reel hanging on -X.
    Returns (group, wrist_local, tip_local)."""
    T = lambda n, h: dk.toon(f'{name}_{n}', kit.hexc(h), thr=-0.2)
    g = empty(f'{name}_g'); parts = []
    parts.append(_tube(f'{name}_cork', [Vector((0, 0, -0.12)), Vector((0, 0, 0.05)), Vector((0, 0, 0.2))], 0.015, T('cork', '#c7a172'), tip=False))
    parts.append(_tube(f'{name}_blank', [Vector((0, 0, 0.2 + L * k / 12)) for k in range(13)], 0.0075, T('blank', blank_hex), tip=True, ring=8))
    dark = T('dark', '#2a2d33')
    for k, f in enumerate((0.18, 0.4, 0.62, 0.8, 0.95)):
        parts.append(torus(f'{name}_guide{k}', 0.016 - 0.002 * k, 0.0022, dark, loc=(-0.016, 0, 0.2 + L * f), rot=(0, math.radians(90), 0), seg=14, tseg=6))
    reelm = T('reel', reel_hex)
    parts.append(kit.cyl(f'{name}_stem', 0.009, 0.06, loc=(-0.03, 0, 0.0), rot=(0, math.radians(90), 0), seg=10, mat=reelm, bev=0))
    parts.append(sphere(f'{name}_body', 0.034, (-0.075, 0, -0.005), reelm, scale=(1.0, 0.8, 1.15), seg=18, rings=12))
    parts.append(kit.cyl(f'{name}_spool', 0.032, 0.04, loc=(-0.075, 0, 0.045), seg=24, mat=T('spool', spool_hex), bev=0.004))
    parts.append(kit.cyl(f'{name}_crank', 0.005, 0.07, loc=(-0.075, -0.05, -0.005), rot=(math.radians(90), 0, 0), seg=8, mat=reelm, bev=0))
    for o in parts:
        o.parent = g; dk.hull(o, ink, 0.0022)
    _g, wrist = cyl_grip(f'{name}_grip', g, skin, 0.015, 0.0145, 0.07)
    return g, wrist, Vector((0, 0, 0.2 + L))


def aim_rod(rod, wrist, char, fwd_deg=0.0, elev_deg=30.0, side=1.0, shake=0.0):
    """hold a straight rod in the character's right hand, pointing out in front (fwd_deg turns it to the character's
    right), elev_deg above horizontal, reel hanging under the rod."""
    hz = char.root.rotation_euler.z + math.radians(-fwd_deg)
    fwd = Vector((math.sin(hz), -math.cos(hz), 0))
    d = (fwd * math.cos(math.radians(elev_deg)) + Vector((0, 0, math.sin(math.radians(elev_deg))))).normalized()
    down = Vector((0, 0, -1)); xa = (down - d * down.dot(d)).normalized()
    X = -xa; Z = d; Y = Z.cross(X)
    rot = Matrix((X, Y, Z)).transposed().to_euler('XYZ'); rot.z += shake
    place_held(rod, wrist, char.arm['R'][2], rot, 1.0)
    hide_hand(char, 'R', True)
