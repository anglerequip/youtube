# "Small": perch depth guide. Theo is a legend with forty small perch; bigger perch sit deeper, so a run of small ones means the wrong depth.
MOOD = dict(set='lake', fx=True, mug=True, sky='#8fd0f5', sky_emit=1.0, world='#8fd0f5', world_emit=1.0)
NILS_SCREENS = [('../screens7/small_01.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/small_01.png', 0.0)]
    NILS_SCREENS = [('../screens7/small_01.png', 0.0), ('../screens7/small_02.png', ts(5) - 0.1)]


def _prop():
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    return make_fish('perch', 0.24, 'perch', FX_INK)


def act():
    global PROP, P_WRIST
    PROP, rr = _prop()
    _g, P_WRIST = cyl_grip('theo_propgrip', PROP, TSKIN, rr, 0.0145, 0.06 * 0.24)
    EXTRA_ANIM.append(PROP)
    SHOW = (-122.0, 62.0, -25.0); HOLD = (-50.0, 20.0, -40.0)
    TT['armR'].k(0.0, SHOW, 'io', 0.01).k(te(1) + 0.2, SHOW).k(ts(2) + 0.4, HOLD, 'io', 0.5)
    TT['armR'].k(ts(3), SHOW, 'back', 0.35).k(te(3) + 0.2, SHOW).k(te(3) + 0.7, HOLD, 'io', 0.5)
    TT['armR'].k(ts(6) - 0.1, SHOW, 'back', 0.35).k(te(6) + 0.1, SHOW).k(te(6) + 0.6, HOLD, 'io', 0.5)
    REST_L = (-8.0, 10.0, -14.0)
    # 1 Theo: the confident opener
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(wt(1, 'legend') - 0.1, (-50.0, 18.0, -95.0), 'back', 0.3).k(ts(2) + 0.3, REST_L, 'io', 0.5)
    TT['smile'].k(0.1, 1.0); TT['brows'].k(0.1, 1.0)
    TT['bounce'].k(wt(1, 'legend'), 0.035, 'back', 0.15).k(wt(1, 'legend') + 0.3, 0.0, 'io', 0.25)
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
    NT['brows'].k(wt(4, 'deeper'), 0.45, 'back', 0.25).k(te(4) + 0.3, 0.1, 'io', 0.4)
    NT['brows'].k(wt(5, 'depth'), 0.45, 'back', 0.25).k(te(5) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(4), 7.0, 'io', 0.5).k(te(5), 7.0).k(te(5) + 0.4, 0.0, 'io', 0.4)
    TT['smile'].k(wt(5, 'depth'), -0.3, 'io', 0.4); TT['brows'].k(wt(5, 'depth'), 1.0, 'io', 0.3)
    # 6 Theo: "So..." the penny drops
    TT['brows'].k(ts(6), 0.9, 'io', 0.2); TT['tilt'].k(ts(6), 9.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    TT['pitch'].k(wt(6, 'legend'), 6.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    # 7 Nils: deadpan, a sip
    NT['armR'].k(0.0, (-30.0, 14.0, -70.0)).k(ts(7) - 0.5, (-30.0, 14.0, -70.0)).k(ts(7) - 0.1, (-62.0, 10.0, -118.0), 'io', 0.35)\
        .k(ts(7) + 0.2, (-62.0, 10.0, -118.0)).k(ts(7) + 0.55, (-30.0, 14.0, -70.0), 'io', 0.35)
    NT['mug'].k(0.0, 0.0).k(ts(7) - 0.15, 0.0).k(ts(7) + 0.05, -24.0, 'io', 0.2).k(ts(7) + 0.3, 0.0, 'io', 0.25)
    NT['lid'].k(ts(7), 0.5, 'io', 0.15).k(te(7) + 0.4, 0.7, 'io', 0.3)
    # 8 Theo: the punchline
    TT['smile'].k(ts(8), 1.0, 'io', 0.2); TT['brows'].k(ts(8), 1.0, 'io', 0.2)
    TT['bounce'].k(ts(8) + 0.05, 0.04, 'back', 0.15).k(ts(8) + 0.4, 0.0, 'io', 0.25)
    TT['armL'].k(ts(8) - 0.1, (-70.0, 80.0, -20.0), 'back', 0.3).k(te(8) + 0.5, (-8.0, 10.0, -14.0), 'io', 0.5)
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
    cut(0.0, 'theo_hook', HT0 + Vector((0.42, -1.4, -0.05)), HT0 + Vector((0.05, 0, -0.2)), 48, 4.0, 0.04, None)
    cut(ts(2) - 0.12, 'nils_a', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.03, None)
    cut(ts(3) - 0.12, 'wide', MID + Vector((-0.3, -2.7, -0.2)), MID + Vector((-0.35, 0.2, -0.36)), 44, 8.0, 0.05, None)
    cut(ts(4) + 0.1, 'phone', nils_phone_cam, None, 45, 4.5, 0.0, None)
    cut(ts(6) - 0.12, 'theo_b', HT0 + Vector((0.4, -1.3, -0.05)), HT0 + Vector((0.02, 0, -0.16)), 66, 4.0, 0.0, None)
    cut(ts(7) - 0.6, 'nils_c', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.0, None)
    cut(ts(8) - 0.12, 'theo_c', HT0 + Vector((0.42, -1.5, -0.05)), HT0 + Vector((0.02, 0, -0.18)), 52, 4.0, 0.03, None)
    cut(ts(9) - 0.2, 'end', MID + Vector((0.0, -2.8, -0.15)), MID + Vector((0.0, 0.2, -0.36)), 44, 8.0, 0.05, None)
