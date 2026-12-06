# "Clonk": on the boat Theo calls "here fishy fishy"; Nils shows him a clonk, the wooden tool that calls wels catfish up
# from the bottom with a deep hollow sound. It works in warm water. It is December.
MOOD = dict(set='boat', fx=True, mug=False, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#2fa6dc')
NILS_SCREENS = [('../screens7/clonk_01_what.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/clonk_01_what.png', 0.0), ('../screens7/clonk_02_warm.png', ts(8) - 0.1)]


def _clonk():
    """a wooden clonk along local +Z: handle 0 .. 0.4 m, a cupped head on top"""
    g = empty('clonk_g')
    wood = dk.toon('clonk_wood', kit.hexc('#b07a45'), thr=-0.2)
    dark = dk.toon('clonk_dark', kit.hexc('#7a4f2a'), thr=-0.2)
    h = _tube('clonk_handle', [Vector((0, 0, z)) for z in (0.0, 0.1, 0.2, 0.3, 0.4)], 0.014, wood, tip=False, ring=16)
    h.parent = g; dk.hull(h, FX_INK, 0.0015)
    head = sphere('clonk_head', 0.068, (0, 0, 0.43), wood, scale=(1.0, 1.0, 0.55), seg=32, rings=20, parent=g)
    dk.hull(head, FX_INK, 0.0015)
    cup = sphere('clonk_cup', 0.05, (0, -0.042, 0.43), dark, scale=(1.0, 0.45, 0.42), seg=24, rings=16, parent=g)
    knob = sphere('clonk_knob', 0.019, (0, 0, -0.01), dark, seg=16, rings=10, parent=g)
    return g


def act():
    global TROD, T_WRIST, CLONK, C_WRIST
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    TROD, T_WRIST, _tip = make_rod('t_rod', 1.4, '#2c3a52', TSKIN, FX_INK, spool_hex='#e2553a')
    CLONK = _clonk()
    _g, C_WRIST = cyl_grip('nils_clonkgrip', CLONK, NSKIN, 0.014, 0.0117, 0.07)
    EXTRA_ANIM.extend([TROD, CLONK])
    REST_L = (-8.0, 10.0, -14.0)
    REST_N = (-30.0, 14.0, -70.0); SHOW_N = (-82.0, 16.0, -55.0); STRIKE_UP = (-120.0, 30.0, -40.0); STRIKE_DN = (-45.0, 10.0, -35.0)
    TT['armR'].k(0.0, (-36.0, 18.0, -50.0), 'io', 0.01)
    NT['armR'].k(0.0, REST_N, 'io', 0.01)
    # 1 Theo: free arm up high, waving over the water (a hand at the mouth covered his face)
    TT['armL'].k(0.0, (-135.0, -45.0, -20.0), 'io', 0.01).k(te(1) + 0.1, (-135.0, -45.0, -20.0)).k(ts(2) + 0.3, REST_L, 'io', 0.5)
    TT['yaw'].k(0.0, -20.0, 'io', 0.01).k(te(1), -20.0).k(ts(2) + 0.2, 0.0, 'io', 0.4)
    TT['smile'].k(0.1, 0.8); TT['brows'].k(0.1, 1.0)
    TT['bounce'].k(wt(1, 'fishy'), 0.025, 'back', 0.15).k(wt(1, 'fishy') + 0.3, 0.0, 'io', 0.25)
    # 2 Nils
    NT['lid'].k(ts(2) - 0.2, 0.6, 'io', 0.3)
    NT['brows'].k(wt(2, 'doing'), 0.4, 'back', 0.25).k(te(2) + 0.3, 0.1, 'io', 0.4)
    # 3 Theo: proud
    TT['smile'].k(ts(3), 1.0, 'io', 0.2); TT['pitch'].k(ts(3), -5.0, 'io', 0.3).k(te(3) + 0.3, 0.0, 'io', 0.4)
    TT['armL'].k(wt(3, 'catfish') - 0.1, (-50.0, 46.0, -60.0), 'back', 0.3).k(te(3) + 0.4, REST_L, 'io', 0.5)
    # 4 Nils: "Wrong instrument." lifts the clonk
    NT['armR'].k(ts(4) - 0.1, SHOW_N, 'back', 0.35)
    NT['lid'].k(ts(4), 0.5, 'io', 0.2)
    TT['brows'].k(ts(4) + 0.2, 0.8, 'io', 0.3); TT['smile'].k(ts(4) + 0.2, 0.0, 'io', 0.3)
    # 5-6 Nils: phone up, one strike of the clonk on "hollow", then the wels fact
    T_PHONE = ts(5) - 0.4
    NT['armL'].k(T_PHONE + 0.25, (-20.0, -18.0, -110.0), 'io', 0.35).k(T_PHONE + 0.75, (-42.0, -14.0, -72.0), 'back', 0.4)\
        .k(te(8) + 0.1, (-42.0, -14.0, -72.0)).k(te(8) + 0.6, (-6.0, 10.0, -14.0), 'io', 0.45)
    NT['phone'].k(T_PHONE + 0.25, 0.0, 'io', 0.01).k(T_PHONE + 0.3, 1.0, 'io', 0.05).k(te(8) + 0.6, 1.0).k(te(8) + 0.65, 0.0, 'io', 0.05)
    NT['pitch'].k(ts(5) - 0.2, -8.0, 'io', 0.4).k(te(6) + 0.2, -3.0, 'io', 0.4).k(te(8) + 0.3, 0.0, 'io', 0.4)
    hw = wt(5, 'hollow')
    NT['armR'].k(hw - 0.35, STRIKE_UP, 'io', 0.3).k(hw, STRIKE_DN, 'io', 0.12).k(hw + 0.5, STRIKE_DN).k(te(6), REST_N, 'io', 0.5)
    NT['brows'].k(wt(6, 'exceptionally'), 0.45, 'back', 0.25).k(te(6) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(5), 7.0, 'io', 0.5).k(te(6), 7.0).k(te(6) + 0.4, 0.0, 'io', 0.4)
    TT['brows'].k(wt(6, 'bottom'), 1.0, 'io', 0.3)
    # 7 Theo: amazed
    TT['smile'].k(ts(7), 1.0, 'io', 0.2); TT['tilt'].k(ts(7), 8.0, 'io', 0.3).k(te(7) + 0.3, 0.0, 'io', 0.4)
    TT['bounce'].k(wt(7, 'knock'), 0.03, 'back', 0.15).k(wt(7, 'knock') + 0.3, 0.0, 'io', 0.25)
    # 8 Nils: the catch, warm water only
    NT['brows'].k(wt(8, 'cold'), 0.45, 'back', 0.25).k(te(8) + 0.3, 0.1, 'io', 0.4)
    TT['smile'].k(wt(8, 'cold'), 0.2, 'io', 0.4)
    # 9 Theo: "It's December." deflated
    TT['smile'].k(ts(9), -0.7, 'io', 0.3); TT['brows'].k(ts(9), 0.2, 'io', 0.3); TT['pitch'].k(ts(9), 6.0, 'io', 0.4).k(ts(10) + 0.4, 0.0, 'io', 0.4)
    TT['browtilt'].k(ts(9), 0.8, 'io', 0.3).k(ts(11), 0.0, 'io', 0.4)
    # 10 Nils: "Then we wait." settles in
    NT['lid'].k(ts(10), 0.75, 'io', 0.3)
    # 11 CTA: clonk raised like a toast
    NT['armR'].k(ts(11) + 0.15, SHOW_N, 'back', 0.4)
    NT['smile'].k(ts(11), 0.7, 'io', 0.3); NT['brows'].k(ts(11), 0.5, 'back', 0.3)
    globals()['T_PHONE'] = T_PHONE


def frame_hook(t):
    aim_rod(TROD, T_WRIST, THEO, fwd_deg=75.0, elev_deg=30.0)
    hz = NILS.root.rotation_euler.z
    # the clonk stands up out of the fist, leaning forward a little; on the strike it tips toward the water
    a = NT['armR'](t)[0]
    tip = max(0.0, min(1.0, (a + 45.0) / -75.0))          # 0 at the strike, 1 with the arm raised
    lean = math.radians(15.0 + 55.0 * (1.0 - tip)) if a > -60.0 else math.radians(15.0)
    place_held(CLONK, C_WRIST, NILS.arm['R'][2], Euler((lean, 0, hz), 'XYZ'), 1.0)
    hide_hand(NILS, 'R', True)


def nils_phone_cam():
    tA = ts(6) + 0.4
    sc.frame_set(F(tA)); bpy.context.view_layer.update()
    pm = PHONE.matrix_world; centre = pm.translation.copy()
    normal = (pm.to_3x3() @ Vector((0, -1, 0))).normalized(); up = (pm.to_3x3() @ Vector((0, 0, 1))).normalized()
    return centre + normal * 0.42 + up * 0.03, centre - up * 0.01


def shots():
    cut(0.0, 'theo_hook', HT0 + Vector((0.45, -1.45, -0.1)), HT0 + Vector((0.05, 0, -0.25)), 46, 4.0, 0.04, None)
    cut(ts(2) - 0.12, 'nils_a', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.03, None)
    cut(ts(3) - 0.12, 'theo_a', HT0 + Vector((0.42, -1.4, -0.05)), HT0 + Vector((0.02, 0, -0.2)), 52, 4.0, 0.03, None)
    cut(ts(4) - 0.15, 'nils_b', HN0 + Vector((-0.65, -1.55, -0.15)), HN0 + Vector((0.02, 0, -0.3)), 46, 4.0, 0.04, None)
    cut(ts(6) + 0.05, 'phone', nils_phone_cam, None, 45, 4.5, 0.0, None)
    cut(ts(7) - 0.12, 'theo_b', HT0 + Vector((0.4, -1.3, -0.05)), HT0 + Vector((0.02, 0, -0.16)), 66, 4.0, 0.0, None)
    cut(ts(8) - 0.12, 'wide', MID + Vector((-0.02, -2.65, -0.05)), MID + Vector((-0.05, 0.2, -0.5)), 44, 8.0, 0.05, None)
    cut(ts(9) - 0.1, 'theo_c', HT0 + Vector((0.35, -1.25, 0.0)), HT0 + Vector((0.02, 0, -0.12)), 72, 4.0, 0.0, None)
    cut(ts(10) - 0.1, 'nils_c', HN0 + Vector((-0.45, -1.35, 0.0)), HN0 + Vector((0, 0, -0.12)), 80, 4.0, 0.0, None)
    cut(ts(11) - 0.2, 'end', MID + Vector((0.0, -2.8, -0.15)), MID + Vector((0.0, 0.2, -0.36)), 44, 8.0, 0.05, None)
