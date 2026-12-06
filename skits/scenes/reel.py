# "Reel": spinning reel sizes guide. Theo bought the same "3000"; nobody governs reel sizing, so one brand's 3000 holds what another calls a 2500.
MOOD = dict(set='boat', fx=True, mug=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#2fa6dc')
NILS_SCREENS = [('../screens7/reel_01.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/reel_01.png', 0.0)]
    NILS_SCREENS = [('../screens7/reel_01.png', 0.0), ('../screens7/reel_02.png', ts(5) - 0.1)]


def act():
    global TROD, T_WRIST
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    TROD, T_WRIST, _tip = make_rod('t_rod', 1.3, '#3a4f2c', TSKIN, FX_INK, spool_hex='#e8b23a')
    EXTRA_ANIM.append(TROD)
    TT['armR'].k(0.0, (-36.0, 18.0, -50.0), 'io', 0.01)
    REST_L = (-8.0, 10.0, -14.0)
    # 1 Theo: the confident opener
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(wt(1, 'same') - 0.1, (-50.0, 18.0, -95.0), 'back', 0.3).k(ts(2) + 0.3, REST_L, 'io', 0.5)
    TT['smile'].k(0.1, 1.0); TT['brows'].k(0.1, 1.0)
    TT['bounce'].k(wt(1, 'same'), 0.035, 'back', 0.15).k(wt(1, 'same') + 0.3, 0.0, 'io', 0.25)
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
    NT['brows'].k(wt(4, 'governs'), 0.45, 'back', 0.25).k(te(4) + 0.3, 0.1, 'io', 0.4)
    NT['brows'].k(wt(5, 'twenty'), 0.45, 'back', 0.25).k(te(5) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(4), 7.0, 'io', 0.5).k(te(5), 7.0).k(te(5) + 0.4, 0.0, 'io', 0.4)
    TT['smile'].k(wt(5, 'twenty'), -0.3, 'io', 0.4); TT['brows'].k(wt(5, 'twenty'), 1.0, 'io', 0.3)
    # 6 Theo: "So..." the penny drops
    TT['brows'].k(ts(6), 0.9, 'io', 0.2); TT['tilt'].k(ts(6), 9.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    TT['pitch'].k(wt(6, 'made'), 6.0, 'io', 0.3).k(te(6) + 0.3, 0.0, 'io', 0.4)
    # 7 Nils: deadpan, a sip
    NT['armR'].k(0.0, (-30.0, 14.0, -70.0)).k(ts(7) - 0.5, (-30.0, 14.0, -70.0)).k(ts(7) - 0.1, (-62.0, 10.0, -118.0), 'io', 0.35)\
        .k(ts(7) + 0.2, (-62.0, 10.0, -118.0)).k(ts(7) + 0.55, (-30.0, 14.0, -70.0), 'io', 0.35)
    NT['mug'].k(0.0, 0.0).k(ts(7) - 0.15, 0.0).k(ts(7) + 0.05, -24.0, 'io', 0.2).k(ts(7) + 0.3, 0.0, 'io', 0.25)
    NT['lid'].k(ts(7), 0.5, 'io', 0.15).k(te(7) + 0.4, 0.7, 'io', 0.3)
    # 8 Theo: the punchline
    TT['smile'].k(ts(8), 1.0, 'io', 0.2); TT['browtilt'].k(ts(8), -0.5, 'io', 0.3).k(ts(9) + 0.5, 0.0, 'io', 0.4)
    TT['lid'].k(ts(8), 0.6, 'io', 0.2).k(ts(9) + 0.4, 1.0, 'io', 0.3); TT['tilt'].k(ts(8), -7.0, 'io', 0.3).k(ts(9) + 0.5, 0.0, 'io', 0.4)
    # 9 CTA toast
    NT['armR'].k(ts(9) + 0.2, (-72.0, 18.0, -62.0), 'back', 0.4)
    NT['smile'].k(ts(9), 0.7, 'io', 0.3); NT['brows'].k(ts(9), 0.5, 'back', 0.3)
    globals()['T_PHONE'] = T_PHONE


def frame_hook(t):
    lift = max(0.0, min(1.0, (t - ts(1)) / 0.3, (te(1) + 0.4 - t) / 0.3)) + max(0.0, min(1.0, (t - ts(3)) / 0.3, (te(3) + 0.3 - t) / 0.3))
    aim_rod(TROD, T_WRIST, THEO, fwd_deg=55.0, elev_deg=30.0 + 28.0 * lift)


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
