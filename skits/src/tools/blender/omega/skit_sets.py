"""Outdoor sets for the batch-2 skits (exec'd in skit.py's namespace): 'beach', 'boat', 'ice'.
Bright, sunny, simple: the characters stay at x = +-0.62, feet at z = 0, cameras unchanged."""
import random as _rd
import drawnkit as dk


def _hide_shed():
    hide = ('floor', 'lwall', 'rwall', 'ceiling', 'skirt', 'rug', 'wtop', 'wbot', 'wl', 'wr', 'wmv', 'wmh', 'bw_', 'skyplane',
            'rack', 'lamp_', 'bulb', 'clock_', 'baro_', 'needle', 'ground_out', 'moon', 'bat', 'beam', 'star', 'tree', 'tick', 'hand_',
            'bench', 'pot', 'tacklebox', 'tb_')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(hide):
            o.hide_render = True; o.hide_viewport = True


def _sky_and_shore(R, water_z, water_col, snow=False):
    water = mat('water', water_col, 0.6)
    rbox('lake_water', (120, 70, 0.02), (0, 30, water_z), water, bev=0)
    glint = mat('sky_glint', '#e9fbff', 1.0, emit=1.3)
    if not snow:
        for g in range(46):
            rbox(f'sky_glint{g}', (R.uniform(0.25, 0.7), 0.035, 0.004), (R.uniform(-9, 9), R.uniform(3.0, 20.0), water_z + 0.015), glint, bev=0)
    shore = mat('shore', '#f2f6fb' if snow else MOOD.get('shore', '#77c457'), 0.9)
    rbox('shore_strip', (140, 5, 0.5), (0, 26, -0.1), shore, bev=0.1)
    hills = ('#e9f0f8', '#f4f8fc', '#dde7f2') if snow else ('#5fae48', '#6dbb52', '#58a343')
    for h in range(7):
        sphere(f'hill{h}', 1.0, (-30 + h * 10 + R.uniform(-2, 2), 31 + R.uniform(0, 4), -1.0), mat(f'hill{h}', hills[h % 3], 0.9),
               scale=(R.uniform(7, 10), 4, R.uniform(4, 7)), seg=32, rings=16)
    pine = [mat('tree_pine_a', '#2f6e45' if snow else MOOD.get('tree', '#2f7d45'), 0.9), mat('tree_pine_b', '#3a7f4e' if snow else '#3a8f4e', 0.9)]
    capm = mat('sky_snowcap', '#ffffff', 1.0, emit=1.0) if snow else None
    for t_ in range(46):
        x = R.uniform(-26, 26); hh = R.uniform(2.0, 4.2); y = R.uniform(24.5, 27.5)
        kit.cyl(f'tree_p{t_}', hh * 0.28, hh, loc=(x, y, hh / 2 + 0.1), seg=8, mat=pine[t_ % 2], bev=0, r2=0.0)
        if snow:
            kit.cyl(f'tree_cap{t_}', hh * 0.12, hh * 0.32, loc=(x, y - 0.02, hh * 0.86 + 0.1), seg=8, mat=capm, bev=0, r2=0.0)
    cab = mat('cabin', '#d4523c', 0.7); roof = mat('cabin_roof', '#f4f8fc' if snow else '#4a3a36', 0.7)
    rbox('cabin', (2.0, 1.6, 1.4), (-7.5, 24.6, 0.85), cab, bev=0.05)
    rbox('cabin_roof', (2.3, 1.9, 0.18), (-7.5, 24.6, 1.62), roof, bev=0.05)
    rbox('cabin_win', (0.5, 0.05, 0.45), (-7.5, 23.78, 0.95), mat('cabin_win', '#ffe6a6', 0.5), bev=0.02)
    rbox('skyplane2', (240, 0.05, 120), (0, 55, 20), mat('sky_day', MOOD.get('sky', '#8fd0f5'), 1.0, emit=MOOD.get('sky_emit', 1.0)), bev=0)
    sphere('sky_sun', 2.2, (9, 54, 12), mat('sky_sun', '#fff1a8', 1.0, emit=3.0), seg=32, rings=16)
    cloud = mat('sky_cloud', '#ffffff', 1.0, emit=1.15)
    for c in range(9):
        cx, cz = R.uniform(-30, 30), R.uniform(5, 16)
        for b_ in range(4):
            sphere(f'sky_cloud{c}_{b_}', R.uniform(1.4, 2.4), (cx + b_ * 1.9 - 3, 53, cz + R.uniform(-0.4, 0.6)), cloud,
                   scale=(1.3, 0.3, 0.8), seg=20, rings=12)


def build_beach():
    R = _rd.Random(8)
    _hide_shed()
    sand = mat('sand', '#ecd39a', 0.9); wet = mat('sand_wet', '#c9ad74', 0.9)
    rbox('beach_sand', (14, 5.0, 0.2), (0, -1.1, -0.1), sand, bev=0.0)
    rbox('beach_wet', (14, 0.7, 0.2), (0, 1.75, -0.13), wet, bev=0.04)
    _sky_and_shore(R, -0.06, MOOD.get('water', '#2fa6dc'))
    # foam line where the water meets the sand
    foam = mat('sky_foam', '#ffffff', 1.0, emit=1.1)
    for k in range(18):
        rbox(f'sky_foam{k}', (R.uniform(0.3, 0.8), 0.05, 0.01), (-4.2 + k * 0.48 + R.uniform(-0.1, 0.1), 2.12 + R.uniform(-0.04, 0.04), -0.04), foam, bev=0)
    # reeds in two clumps, a few rocks, a tackle bag and a bucket on the sand
    reed = [mat('reed_a', '#7fae4a', 0.8), mat('reed_b', '#a4b85a', 0.8)]; head_m = mat('reed_head', '#8a5a34', 0.8)
    for cx, cy, n in ((-2.0, 1.2, 14), (2.1, 1.1, 16), (-2.6, 0.4, 8)):
        for k in range(n):
            h = R.uniform(0.7, 1.3); x = cx + R.uniform(-0.35, 0.35); y = cy + R.uniform(-0.25, 0.25); tilt = R.uniform(-0.15, 0.15)
            kit.cyl(f'reed{cx}_{k}', 0.012, h, loc=(x, y, h / 2), rot=(tilt, R.uniform(-0.15, 0.15), 0), seg=6, mat=reed[k % 2], bev=0, r2=0.003)
            if k % 3 == 0:
                kit.cyl(f'reedhead{cx}_{k}', 0.022, 0.14, loc=(x + math.sin(tilt) * 0, y - math.sin(tilt) * h * 0.5, h * 0.98), rot=(tilt, 0, 0), seg=8, mat=head_m, bev=0.005)
    rock = mat('rock', '#9aa0a6', 0.8)
    for k, (x, y, s) in enumerate(((1.65, 0.9, 0.28), (1.95, 0.6, 0.18), (-1.5, -0.2, 0.16))):
        sphere(f'rock{k}', s, (x, y, s * 0.25), rock, scale=(1.3, 1.0, 0.7), seg=10, rings=7)
    bucket = mat('bucket', '#e9a23b', 0.5)
    lathe('bucket', [(0.0, 0.0), (0.12, 0.0), (0.15, 0.3), (0.0, 0.3)], bucket, loc=(1.75, 0.15, 0.0))
    rbox('tacklebag', (0.42, 0.26, 0.22), (-1.35, -0.3, 0.11), mat('tacklebag', '#3f6a4a', 0.8), bev=0.03)


def build_boat():
    R = _rd.Random(9)
    _hide_shed()
    _sky_and_shore(R, -0.05, MOOD.get('water', '#2fa6dc'))
    # the rowing boat around both characters: a pointed bowl, painted white outside, wood inside
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        z = min(z, 0.0)
        taper = 1 - 0.62 * abs(x) ** 2.2
        v.co = Vector((x * 1.8, y * 0.72 * taper, 0.43 + z * 0.62))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    top = [f for f in bm.faces if all(v.co.z > 0.429 for v in f.verts)]
    bmesh.ops.delete(bm, geom=top, context='FACES')
    me = bpy.data.meshes.new('boat_hull'); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    hull_o = bpy.data.objects.new('boat_hull', me); kit.link(hull_o)
    me.materials.append(mat('boat_out', '#f4f1e8', 0.6)); me.materials.append(mat('boat_in', '#b9834f', 0.7))
    s = hull_o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = 0.04; s.offset = -1.0; s.material_offset = 1; s.use_rim = True
    dk.hull(hull_o, INK_SET, 0.008)
    rbox('boat_stripe', (3.0, 0.02, 0.05), (0, -0.72 * 0.95, 0.36), mat('boat_stripe', '#2f6fb4', 0.6), bev=0.0).hide_render = True
    rbox('boat_floor', (2.6, 0.9, 0.04), (0, 0, -0.01), mat('boat_floorboards', '#a8743f', 0.8), bev=0.01)
    rbox('boat_seat', (0.32, 1.25, 0.05), (0, 0.0, 0.3), mat('boat_seat', '#8a5a34', 0.8), bev=0.01)
    oar = mat('oar', '#c9975e', 0.7)
    for sx in (-1, 1):
        o = kit.cyl(f'boat_oar{sx}', 0.02, 2.0, loc=(0.05, sx * 1.05, 0.33), rot=(math.radians(90 + sx * 14), 0, math.radians(sx * 6)), seg=10, mat=oar, bev=0)
        rbox(f'boat_blade{sx}', (0.16, 0.5, 0.02), (0.08, sx * 1.95, 0.12), oar, bev=0.01, rot=(math.radians(sx * 14), 0, 0))


def build_ice():
    R = _rd.Random(10)
    _hide_shed()
    snow = mat('snow', '#f1f6fc', 0.9)
    rbox('ice_snow', (80, 40, 0.2), (0, 12, -0.1), snow, bev=0.0)
    _sky_and_shore(R, -0.5, '#cfe3f2', snow=True)
    # pale blue ice patches swept clear of snow, snow drifts, the hole in front of Theo and two old holes
    icem = mat('icepatch', '#cfe6f6', 0.4)
    for k in range(6):
        sphere(f'icepatch{k}', 1.0, (R.uniform(-5, 5), R.uniform(1.5, 9), 0.001), icem, scale=(R.uniform(0.6, 1.6), R.uniform(0.3, 0.8), 0.004), seg=24, rings=8)
    drift = mat('drift', '#e6eef8', 0.9)
    for k in range(9):
        sphere(f'drift{k}', 1.0, (R.uniform(-4.5, 4.5), R.uniform(0.8, 6), 0.0), drift, scale=(R.uniform(0.4, 1.0), R.uniform(0.25, 0.5), R.uniform(0.06, 0.14)), seg=16, rings=8)
    hole_m = mat('icehole', '#1d3550', 0.2)
    slush = mat('slush', '#dfe9f2', 0.8)
    global HOLE
    HOLE = Vector(MOOD.get('hole', (-0.32, -0.32)))
    for k, (x, y, r) in enumerate(((HOLE.x, HOLE.y, 0.12), (1.4, 0.9, 0.1), (-1.6, 1.3, 0.1))):
        kit.cyl(f'icehole{k}', r, 0.01, loc=(x, y, 0.004), seg=32, mat=hole_m, bev=0)
        torus(f'iceslush{k}', r + 0.04, 0.035, slush, loc=(x, y, 0.012), seg=32, tseg=10).scale = (1, 1, 0.45)
    # an ice drill stuck in the snow, a red sled with a bucket on it
    rbox('sled', (0.9, 0.45, 0.06), (1.55, -0.2, 0.08), mat('sled', '#d8443a', 0.6), bev=0.03)
    for sy in (-1, 1):
        rbox(f'sled_run{sy}', (1.0, 0.03, 0.03), (1.55, -0.2 + sy * 0.2, 0.02), mat('sled_run', '#5a5f66', 0.4, metal=0.5), bev=0.01)
    lathe('ice_bucket', [(0.0, 0.0), (0.13, 0.0), (0.16, 0.32), (0.0, 0.32)], mat('ice_bucket', '#f2c13a', 0.5), loc=(1.45, -0.2, 0.11))
    drill = mat('drill', '#3f6fb5', 0.5)
    kit.cyl('drill_shaft', 0.025, 1.1, loc=(-2.0, 1.3, 0.5), rot=(0.12, -0.1, 0), seg=10, mat=mat('drill_steel', '#9aa2a8', 0.3, metal=0.7), bev=0)
    rbox('drill_handle', (0.5, 0.04, 0.04), (-1.93, 1.37, 1.05), drill, bev=0.01, rot=(0.12, -0.1, 0))


INK_SET = bpy.data.materials.new('ink_set'); INK_SET.use_nodes = True
_nn = INK_SET.node_tree.nodes; [_nn.remove(x) for x in list(_nn)]
_ee = _nn.new('ShaderNodeEmission'); _ee.inputs['Color'].default_value = (0.035, 0.022, 0.016, 1)
_oo = _nn.new('ShaderNodeOutputMaterial'); INK_SET.node_tree.links.new(_ee.outputs[0], _oo.inputs[0])
INK_SET.use_backface_culling = True
{'beach': build_beach, 'boat': build_boat, 'ice': build_ice}[MOOD['set']]()
