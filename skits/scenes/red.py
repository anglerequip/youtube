# "Red": pike lure colour guide. Theo's lucky red lure at six metres; red is the first colour water swallows and reads dark grey a few metres down.
MOOD = dict(set='boat', fx=True, mug=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#2fa6dc')
NILS_SCREENS = [('../screens7/red_01.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/red_01.png', 0.0)]


def _prop():
    """a fat red crankbait along local +Z (0 .. 0.17 m): Theo grips the top, the treble hangs at the bottom"""
    g = empty('lure_g')
    red = dk.toon('lure_red', kit.hexc('#d8332f'), thr=-0.2); wh = dk.toon('lure_white', kit.hexc('#f2efe6'), thr=-0.2)
    dark = dk.toon('lure_dark', kit.hexc('#2a2d33'), thr=-0.2); metal = dk.toon('lure_metal', kit.hexc('#c9ced3'), thr=-0.2)
    body = _tube('lure_body', [Vector((0, 0, z)) for z in (0.03, 0.09, 0.15, 0.21, 0.255)], 0.034, red, tip=True, ring=16)
    body.parent = g; dk.hull(body, FX_INK, 0.0016)
    belly = sphere('lure_belly', 0.03, (0, -0.017, 0.13), wh, scale=(0.9, 0.6, 2.6), seg=16, rings=10, parent=g)
    for sx in (-1, 1):
        e = sphere(f'lure_eye{{sx}}', 0.013, (sx * 0.027, -0.006, 0.05), wh, seg=12, rings=8, parent=g)
        sphere(f'lure_pupil{{sx}}', 0.0065, (sx * 0.037, -0.008, 0.05), dark, seg=10, rings=6, parent=g)
    lip = kit.cyl('lure_lip', 0.024, 0.004, loc=(0, -0.026, 0.018), rot=(math.radians(60), 0, 0), seg=16, mat=wh, bev=0); lip.parent = g
    ring = torus('lure_ring', 0.008, 0.0016, metal, loc=(0, 0, 0.002), rot=(0, math.radians(90), 0), seg=12, tseg=6); ring.parent = g
    for k in range(3):
        a = 2 * math.pi * k / 3
        h = _tube(f'lure_hook{{k}}', [Vector((0, 0, -0.004)), Vector((0.012 * math.cos(a), 0.012 * math.sin(a), -0.02)),
                                      Vector((0.016 * math.cos(a), 0.016 * math.sin(a), -0.008))], 0.0018, metal, tip=False, ring=6)
        h.parent = g
    return g, 0.034


def act():
    global PROP, P_WRIST
    PROP, rr = _prop()
    _g, P_WRIST = cyl_grip('theo_propgrip', PROP, TSKIN, rr, 0.0145, 0.225)
    EXTRA_ANIM.append(PROP)
    SHOW = (-122.0, 62.0, -25.0); HOLD = (-50.0, 20.0, -40.0)
    TT['armR'].k(0.0, SHOW, 'io', 0.01).k(te(1) + 0.2, SHOW).k(ts(2) + 0.4, HOLD, 'io', 0.5)
    TT['armR'].k(ts(3), SHOW, 'back', 0.35).k(te(3) + 0.2, SHOW).k(te(3) + 0.7, HOLD, 'io', 0.5)
    TT['armR'].k(ts(6) - 0.1, SHOW, 'back', 0.35).k(te(6) + 0.1, SHOW).k(te(6) + 0.6, HOLD, 'io', 0.5)
    REST_L = (-8.0, 10.0, -14.0)
    # 1 Theo: the confident opener
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(wt(1, 'lucky') - 0.1, (-50.0, 18.0, -95.0), 'back', 0.3).k(ts(2) + 0.3, REST_L, 'io', 0.5)
    TT['smile'].k(0.1, 1.0); TT['brows'].k(0.1, 0.9)
    TT['bounce'].k(wt(1, 'lucky'), 0.035, 'back', 0.15).k(wt(1, 'lucky') + 0.3, 0.0, 'io', 0.25)
    # 2 Nils: the dry question
    NT['lid'].k(ts(2) - 0.2, 0.6, 'io', 0.3)
    NT['brows'].k(ts(2), 0.4, 'back', 0.25).k(te(2) + 0.4, 0.1, 'io', 0.4)
    # 3 Theo: doubles down, free hand out
    TT['armL'].k(ts(3), (-55.0, 22.0, -60.0), 'back', 0.3).k(te(3) + 0.4, REST_L, 'io', 0.5)
    TT['pitch'].k(ts(3), -6.0, 'io', 0.3).k(te(3) + 0.3, 0.0, 'io', 0.4)
    # 4-5 Nils: phone up, the AnglerMind fact
    T_PHONE = te(3) - 0.45
    NT['armL'].k(T_PHONE + 0.25, (-20.0, -18.0, -110.0), 'io', 0.35).k(T_PHONE + 0.75, (-42.0, -14.0, -72.0), 'back', 0.4)\
        .k(te(5) + 0.1, (-42.0, -14.0, -72.0)).k(te(5) + 0.6, (-6.0, 10.0, -14.0), 'io', 0.45)
    NT['phone'].k(T_PHONE + 0.25, 0.0, 'io', 0.01).k(T_PHONE + 0.3, 1.0, 'io', 0.05).k(te(5) + 0.6, 1.0).k(te(5) + 0.65, 0.0, 'io', 0.05)
    NT['pitch'].k(ts(4) - 0.2, -8.0, 'io', 0.4).k(te(4) + 0.2, -3.0, 'io', 0.4).k(te(5) + 0.3, 0.0, 'io', 0.4)
    NT['brows'].k(wt(4, 'swallows'), 0.45, 'back', 0.25).k(te(4) + 0.3, 0.1, 'io', 0.4)
    NT['brows'].k(wt(5, 'grey'), 0.45, 'back', 0.25).k(te(5) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(4), 7.0, 'io', 0.5).k(te(5), 7.0).k(te(5) + 0.4, 0.0, 'io', 0.4)
    TT['smile'].k(wt(5, 'grey'), -0.3, 'io', 0.4); TT['brows'].k(wt(5, 'grey'), 1.0, 'io', 0.3)
    # 6 Theo: "So..." the penny drops
    TT['brows'].k(ts(6), 0.9, 'io', 0.2); TT['tilt'].k(ts(6), 9.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    TT['pitch'].k(wt(6, 'grey'), 6.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    # 7 Nils: deadpan, a sip
    NT['armR'].k(0.0, (-30.0, 14.0, -70.0)).k(ts(7) - 0.5, (-30.0, 14.0, -70.0)).k(ts(7) - 0.1, (-62.0, 10.0, -118.0), 'io', 0.35)\
        .k(ts(7) + 0.2, (-62.0, 10.0, -118.0)).k(ts(7) + 0.55, (-30.0, 14.0, -70.0), 'io', 0.35)
    NT['mug'].k(0.0, 0.0).k(ts(7) - 0.15, 0.0).k(ts(7) + 0.05, -24.0, 'io', 0.2).k(ts(7) + 0.3, 0.0, 'io', 0.25)
    NT['lid'].k(ts(7), 0.5, 'io', 0.15).k(te(7) + 0.4, 0.7, 'io', 0.3)
    # 8 Theo: the punchline
    TT['smile'].k(ts(8), 0.5, 'io', 0.3); TT['browtilt'].k(ts(8), -0.6, 'io', 0.3).k(ts(9) + 0.5, 0.0, 'io', 0.4)
    TT['pitch'].k(ts(8), -8.0, 'io', 0.3).k(ts(9) + 0.5, 0.0, 'io', 0.4); TT['yaw'].k(ts(8), -14.0, 'io', 0.3).k(ts(9) + 0.5, 0.0, 'io', 0.4)
    # 9 CTA toast
    NT['armR'].k(ts(9) + 0.2, (-72.0, 18.0, -62.0), 'back', 0.4)
    NT['smile'].k(ts(9), 0.7, 'io', 0.3); NT['brows'].k(ts(9), 0.5, 'back', 0.3)
    globals()['T_PHONE'] = T_PHONE


def frame_hook(t):
    hz = THEO.root.rotation_euler.z
    sw = math.radians(6.0) * math.sin(2 * math.pi * 1.1 * t)
    place_held(PROP, P_WRIST, THEO.arm['R'][2], Euler((math.pi + sw, 0, hz + math.radians(90)), 'XYZ'), 1.0)
    hide_hand(THEO, 'R', True)


def nils_phone_cam():
    tA = ts(4) + 0.4
    sc.frame_set(F(tA)); bpy.context.view_layer.update()
    pm = PHONE.matrix_world; centre = pm.translation.copy()
    normal = (pm.to_3x3() @ Vector((0, -1, 0))).normalized(); up = (pm.to_3x3() @ Vector((0, 0, 1))).normalized()
    return centre + normal * 0.42 + up * 0.03, centre - up * 0.01


def shots():
    cut(0.0, 'theo_hook', HT0 + Vector((0.45, -1.45, -0.1)), HT0 + Vector((0.05, 0, -0.25)), 46, 4.0, 0.04, None)
    cut(ts(2) - 0.12, 'nils_a', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.03, None)
    cut(ts(3) - 0.12, 'theo_a', HT0 + Vector((0.4, -1.35, -0.05)), HT0 + Vector((0.02, 0, -0.18)), 62, 4.0, 0.03, None)
    cut(ts(4) + 0.1, 'phone', nils_phone_cam, None, 45, 4.5, 0.0, None)
    cut(ts(5) + 0.2, 'wide', MID + Vector((-0.2, -2.6, -0.1)), MID + Vector((-0.2, 0.2, -0.32)), 44, 6.0, 0.04, None)
    cut(ts(6) - 0.12, 'theo_b', HT0 + Vector((0.4, -1.3, -0.05)), HT0 + Vector((0.02, 0, -0.16)), 70, 4.0, 0.0, None)
    cut(ts(7) - 0.6, 'nils_c', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.0, None)
    cut(ts(8) - 0.12, 'theo_c', HT0 + Vector((0.45, -1.5, -0.1)), HT0 + Vector((0.05, 0, -0.25)), 44, 4.0, 0.03, None)
    cut(ts(9) - 0.2, 'end', MID + Vector((0.0, -2.8, -0.15)), MID + Vector((0.0, 0.2, -0.36)), 44, 8.0, 0.05, None)
