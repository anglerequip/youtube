# "Salmon": Theo offers a salmon the juiciest worm in Sweden; salmon stop eating once they are back in fresh water.
MOOD = dict(set='lake', fx=True, mug=True, sky='#8fd0f5', sky_emit=1.0, world='#8fd0f5', world_emit=1.0)
NILS_SCREENS = [('../screens7/salmon_01_quick.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/salmon_01_quick.png', 0.0), ('../screens7/salmon_02_fat.png', ts(5) - 0.1)]


def _worm():
    """a comically big pink worm along local +Z (0 .. 0.3 m), gripped near the top end"""
    g = empty('worm_g')
    L = 0.4
    pts = [Vector((0.04 * math.sin(k * 0.9), 0.0, L * k / 14.0)) for k in range(15)]
    m = dk.toon('worm', kit.hexc('#e8838f'), thr=-0.2)
    body = _tube('worm_body', pts, 0.02, m, tip=True, ring=12)
    body.parent = g
    dk.hull(body, FX_INK, 0.002)
    band = _tube('worm_band', [Vector((0.04 * math.sin(k * 0.9), 0.0, L * k / 14.0)) for k in (4, 5)], 0.0225,
                 dk.toon('worm_band', kit.hexc('#c9606e'), thr=-0.2), tip=False, ring=12)
    band.parent = g
    return g


def act():
    global WORM, W_WRIST
    WORM = _worm()
    _g, W_WRIST = cyl_grip('theo_wormgrip', WORM, TSKIN, 0.02, 0.0145, 0.035)
    EXTRA_ANIM.append(WORM)
    SHOW = (-122.0, 62.0, -25.0); HOLD = (-50.0, 20.0, -40.0); REST_L = (-8.0, 10.0, -14.0)
    # 1 Theo: worm held high, proud
    TT['armR'].k(0.0, SHOW, 'io', 0.01).k(te(1) + 0.2, SHOW).k(ts(2) + 0.4, HOLD, 'io', 0.5)
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(wt(1, 'juiciest') - 0.1, (-40.0, 55.0, -60.0), 'back', 0.3).k(ts(2) + 0.3, REST_L, 'io', 0.5)
    TT['smile'].k(0.1, 1.0); TT['brows'].k(0.1, 1.0)
    TT['bounce'].k(wt(1, 'look'), 0.035, 'back', 0.15).k(wt(1, 'look') + 0.3, 0.0, 'io', 0.25)
    # 2 Nils
    NT['lid'].k(ts(2) - 0.2, 0.6, 'io', 0.3)
    NT['brows'].k(wt(2, 'salmon'), 0.4, 'back', 0.25).k(te(2) + 0.3, 0.1, 'io', 0.4)
    # 3 Theo: worm up again, who says no
    TT['armR'].k(ts(3), SHOW, 'back', 0.35).k(te(3) + 0.2, SHOW).k(te(3) + 0.7, HOLD, 'io', 0.5)
    TT['tilt'].k(wt(3, 'who'), 8.0, 'io', 0.3).k(te(3) + 0.3, 0.0, 'io', 0.4)
    # 4-5 Nils: phone, the fasting fact
    T_PHONE = te(3) - 0.45
    NT['armL'].k(T_PHONE + 0.25, (-20.0, -18.0, -110.0), 'io', 0.35).k(T_PHONE + 0.75, (-42.0, -14.0, -72.0), 'back', 0.4)\
        .k(te(5) + 0.1, (-42.0, -14.0, -72.0)).k(te(5) + 0.6, (-6.0, 10.0, -14.0), 'io', 0.45)
    NT['phone'].k(T_PHONE + 0.25, 0.0, 'io', 0.01).k(T_PHONE + 0.3, 1.0, 'io', 0.05).k(te(5) + 0.6, 1.0).k(te(5) + 0.65, 0.0, 'io', 0.05)
    NT['pitch'].k(ts(4) - 0.2, -8.0, 'io', 0.4).k(te(5) + 0.3, 0.0, 'io', 0.4)
    NT['brows'].k(wt(5, 'months'), 0.4, 'back', 0.25).k(te(5) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(4), 7.0, 'io', 0.5).k(te(5), 7.0).k(te(5) + 0.4, 0.0, 'io', 0.4)
    TT['smile'].k(wt(4, 'stop'), -0.4, 'io', 0.4)
    # 6 Theo: "So... they're fasting?"
    TT['brows'].k(ts(6), 0.9, 'io', 0.2); TT['tilt'].k(ts(6), 9.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    TT['pitch'].k(wt(6, 'fasting'), 6.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    # 7 Nils: sip, then the advice
    NT['armR'].k(0.0, (-30.0, 14.0, -70.0)).k(ts(7) - 0.5, (-30.0, 14.0, -70.0)).k(ts(7) - 0.1, (-62.0, 10.0, -118.0), 'io', 0.35)\
        .k(ts(7) + 0.2, (-62.0, 10.0, -118.0)).k(ts(7) + 0.55, (-30.0, 14.0, -70.0), 'io', 0.35)
    NT['mug'].k(0.0, 0.0).k(ts(7) - 0.15, 0.0).k(ts(7) + 0.05, -24.0, 'io', 0.2).k(ts(7) + 0.3, 0.0, 'io', 0.25)
    NT['brows'].k(wt(7, 'annoy'), 0.45, 'back', 0.25).k(te(7) + 0.3, 0.1, 'io', 0.4)
    # 8 Theo: very annoying, worm wiggled at the lake
    TT['smile'].k(ts(8), 1.0, 'io', 0.2); TT['brows'].k(ts(8), 1.0, 'io', 0.2); TT['browtilt'].k(ts(8), -0.5, 'io', 0.3).k(ts(9) + 0.4, 0.0, 'io', 0.4)
    TT['armR'].k(ts(8), SHOW, 'back', 0.3).k(te(8) + 0.3, SHOW).k(ts(10) + 0.3, HOLD, 'io', 0.5)
    TT['bounce'].k(wt(8, 'very'), 0.035, 'back', 0.15).k(wt(8, 'very') + 0.3, 0.0, 'io', 0.25)
    # 9 Nils: "I know."
    NT['lid'].k(ts(9), 0.45, 'io', 0.15).k(te(9) + 0.5, 0.7, 'io', 0.3)
    # 10 CTA toast
    NT['armR'].k(ts(10) + 0.2, (-72.0, 18.0, -62.0), 'back', 0.4)
    NT['smile'].k(ts(10), 0.7, 'io', 0.3); NT['brows'].k(ts(10), 0.5, 'back', 0.3)
    globals()['T_PHONE'] = T_PHONE


def frame_hook(t):
    hz = THEO.root.rotation_euler.z
    fast = ts(8) <= t < te(8) + 0.3
    sw = math.radians(14.0 if fast else 6.0) * math.sin(2 * math.pi * (3.0 if fast else 1.2) * t)
    place_held(WORM, W_WRIST, THEO.arm['R'][2], Euler((math.pi + sw, 0, hz + math.radians(90)), 'XYZ'), 1.0)
    hide_hand(THEO, 'R', True)


def nils_phone_cam():
    tA = ts(4) + 0.4
    sc.frame_set(F(tA)); bpy.context.view_layer.update()
    pm = PHONE.matrix_world; centre = pm.translation.copy()
    normal = (pm.to_3x3() @ Vector((0, -1, 0))).normalized(); up = (pm.to_3x3() @ Vector((0, 0, 1))).normalized()
    return centre + normal * 0.42 + up * 0.03, centre - up * 0.01


def shots():
    cut(0.0, 'theo_hook', HT0 + Vector((0.42, -1.4, -0.05)), HT0 + Vector((0.05, 0, -0.2)), 48, 4.0, 0.04, None)
    cut(ts(2) - 0.12, 'nils_a', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.03, None)
    cut(ts(3) - 0.12, 'wide', MID + Vector((-0.3, -2.7, -0.2)), MID + Vector((-0.35, 0.2, -0.36)), 44, 8.0, 0.05, None)
    cut(ts(4) + 0.1, 'phone', nils_phone_cam, None, 45, 4.5, 0.0, None)
    cut(ts(6) - 0.12, 'theo_b', HT0 + Vector((0.4, -1.3, -0.05)), HT0 + Vector((0.02, 0, -0.16)), 66, 4.0, 0.0, None)
    cut(ts(7) - 0.6, 'nils_c', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.0, None)
    cut(ts(8) - 0.12, 'theo_c', HT0 + Vector((0.42, -1.5, -0.05)), HT0 + Vector((0.02, 0, -0.18)), 48, 4.0, 0.03, None)
    cut(ts(9) - 0.1, 'nils_d', HN0 + Vector((-0.45, -1.35, 0.0)), HN0 + Vector((0, 0, -0.12)), 80, 4.0, 0.0, None)
    cut(ts(10) - 0.2, 'end', MID + Vector((0.0, -2.8, -0.15)), MID + Vector((0.0, 0.2, -0.36)), 44, 8.0, 0.05, None)
