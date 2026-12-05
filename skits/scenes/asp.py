# "Asp": on the beach Theo reels "nice and slow, like a gentleman"; an asp is a carp turned predator, and a slow lure
# gets a long look and is refused. So he reels like a madman.
MOOD = dict(set='beach', fx=True, mug=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#36aee0')
NILS_SCREENS = [('../screens7/asp_01_carp.png', 0.0)]
THEO_ITEM = None
EXTRA_ANIM = []


def dress():
    global NILS_SCREENS
    NILS_SCREENS = [('../screens7/asp_01_carp.png', 0.0), ('../screens7/asp_02_slow.png', ts(6) - 0.1)]


def act():
    global TROD, T_WRIST, CRANK
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    TROD, T_WRIST, _tip = make_rod('t_rod', 1.5, '#2c3a52', TSKIN, FX_INK, spool_hex='#3f6fb5')
    # a crank that turns: hide the static crank, add a pivot with an arm and a knob on the reel's side
    for o in TROD.children_recursive:
        if o.name.endswith('_crank'): o.hide_render = True
    reelm = dk.toon('asp_crank', kit.hexc('#c9ced3'), thr=-0.2); knobm = dk.toon('asp_knob', kit.hexc('#2a2d33'), thr=-0.2)
    CRANK = empty('t_crank_piv', (-0.075, -0.045, -0.005), TROD)
    arm = kit.cyl('t_crankarm', 0.005, 0.06, loc=(0, 0, 0.03), seg=8, mat=reelm, bev=0); arm.parent = CRANK
    knob = sphere('t_crankknob', 0.011, (0, -0.012, 0.06), knobm, scale=(1.0, 1.4, 1.0), seg=16, rings=10, parent=CRANK)
    EXTRA_ANIM.extend([TROD, CRANK])
    REST_L = (-8.0, 10.0, -14.0); REEL_L = (-38.0, -28.0, -25.0)
    TT['armR'].k(0.0, (-36.0, 18.0, -50.0), 'io', 0.01)
    # 1 Theo: reeling slowly, smug
    TT['armL'].k(0.0, REEL_L, 'io', 0.01).k(te(1) + 0.3, REEL_L).k(ts(2) + 0.5, REST_L, 'io', 0.5)
    TT['smile'].k(0.1, 0.8); TT['brows'].k(0.1, 0.6);
    TT['pitch'].k(0.1, -5.0).k(ts(2) + 0.3, 0.0, 'io', 0.4)
    # 2 Nils
    NT['lid'].k(ts(2) - 0.2, 0.6, 'io', 0.3)
    NT['brows'].k(wt(2, 'fishing'), 0.4, 'back', 0.25).k(te(2) + 0.3, 0.1, 'io', 0.4)
    # 3 Theo: "Asp!"
    TT['smile'].k(ts(3), 1.0, 'io', 0.2); TT['brows'].k(ts(3), 1.0, 'io', 0.2)
    TT['bounce'].k(ts(3), 0.03, 'back', 0.15).k(ts(3) + 0.3, 0.0, 'io', 0.25)
    # 4-6 Nils: phone, the asp facts
    T_PHONE = te(3) - 0.45
    NT['armL'].k(T_PHONE + 0.25, (-20.0, -18.0, -110.0), 'io', 0.35).k(T_PHONE + 0.75, (-42.0, -14.0, -72.0), 'back', 0.4)\
        .k(te(6) + 0.1, (-42.0, -14.0, -72.0)).k(te(6) + 0.6, (-6.0, 10.0, -14.0), 'io', 0.45)
    NT['phone'].k(T_PHONE + 0.25, 0.0, 'io', 0.01).k(T_PHONE + 0.3, 1.0, 'io', 0.05).k(te(6) + 0.6, 1.0).k(te(6) + 0.65, 0.0, 'io', 0.05)
    NT['pitch'].k(ts(4) - 0.2, -8.0, 'io', 0.4).k(te(5) + 0.2, -3.0, 'io', 0.4).k(te(6) + 0.3, 0.0, 'io', 0.4)
    NT['brows'].k(wt(4, 'fastest'), 0.45, 'back', 0.25).k(te(4) + 0.3, 0.1, 'io', 0.4)
    NT['brows'].k(wt(6, 'refused'), 0.45, 'back', 0.25).k(te(6) + 0.3, 0.1, 'io', 0.4)
    TT['lean'].k(ts(4), 7.0, 'io', 0.5).k(te(6), 7.0).k(te(6) + 0.4, 0.0, 'io', 0.4)
    TT['smile'].k(wt(5, 'slaps'), -0.3, 'io', 0.4); TT['brows'].k(wt(5, 'slaps'), 1.0, 'io', 0.3)
    TT['smile'].k(wt(6, 'refused'), -0.7, 'io', 0.3)
    # 7 Theo: "So... faster?"
    TT['tilt'].k(ts(7), 9.0, 'io', 0.3).k(te(7) + 0.3, 0.0, 'io', 0.4); TT['brows'].k(ts(7), 0.9, 'io', 0.2)
    # 8 Nils: "Much faster." sip
    NT['armR'].k(0.0, (-30.0, 14.0, -70.0)).k(ts(8) - 0.5, (-30.0, 14.0, -70.0)).k(ts(8) - 0.1, (-62.0, 10.0, -118.0), 'io', 0.35)\
        .k(ts(8) + 0.2, (-62.0, 10.0, -118.0)).k(ts(8) + 0.55, (-30.0, 14.0, -70.0), 'io', 0.35)
    NT['mug'].k(0.0, 0.0).k(ts(8) - 0.15, 0.0).k(ts(8) + 0.05, -24.0, 'io', 0.2).k(ts(8) + 0.3, 0.0, 'io', 0.25)
    NT['lid'].k(ts(8), 0.5, 'io', 0.15)
    # 9 Theo: frantic reeling, yelling
    TT['armL'].k(ts(9) - 0.2, REEL_L, 'io', 0.2).k(te(9) + 0.6, REEL_L).k(ts(10) + 0.6, REST_L, 'io', 0.5)
    TT['smile'].k(ts(9), -0.8, 'io', 0.15); TT['brows'].k(ts(9), 1.0, 'io', 0.15); TT['browtilt'].k(ts(9), 0.9, 'io', 0.2).k(ts(10) + 0.6, 0.0, 'io', 0.4)
    TT['lean'].k(ts(9), -6.0, 'io', 0.2).k(te(9) + 0.5, -6.0).k(ts(10) + 0.6, 0.0, 'io', 0.4)
    # 10 CTA toast
    NT['armR'].k(ts(10) + 0.2, (-72.0, 18.0, -62.0), 'back', 0.4)
    NT['smile'].k(ts(10), 0.7, 'io', 0.3); NT['brows'].k(ts(10), 0.5, 'back', 0.3)
    globals()['T_PHONE'] = T_PHONE


def _crank_angle(t):
    """turns: slow and smug in line 1, a blur in line 9"""
    a1, b1 = 0.0, te(1) + 0.3
    a9, b9 = ts(9) - 0.1, te(9) + 0.6
    ang = 2 * math.pi * 0.7 * (min(t, b1) - a1)
    if t > a9: ang += 2 * math.pi * 4.5 * (min(t, b9) - a9)
    return ang


def frame_hook(t):
    frantic = ts(9) - 0.1 <= t < te(9) + 0.6
    shake = math.radians(3.5) * math.sin(2 * math.pi * 9 * t) if frantic else 0.0
    aim_rod(TROD, T_WRIST, THEO, fwd_deg=40.0, elev_deg=30.0, shake=shake)
    CRANK.rotation_euler = (0.0, _crank_angle(t), 0.0)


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
    cut(ts(6) - 0.05, 'phone2', nils_phone_cam, None, 52, 4.5, 0.0, None)   # the second screen, and no 8 s still wide (review 2026-12-05)
    cut(ts(7) - 0.12, 'theo_b', HT0 + Vector((0.4, -1.3, -0.05)), HT0 + Vector((0.02, 0, -0.16)), 70, 4.0, 0.0, None)
    cut(ts(8) - 0.6, 'nils_c', HN0 + Vector((-0.55, -1.45, -0.05)), HN0 + Vector((0, 0, -0.2)), 58, 4.0, 0.0, None)
    cut(ts(9) - 0.12, 'theo_c', HT0 + Vector((0.45, -1.5, -0.1)), HT0 + Vector((0.05, 0, -0.25)), 44, 4.0, 0.03, None)
    cut(ts(10) - 0.2, 'end', MID + Vector((0.0, -2.8, -0.15)), MID + Vector((0.0, 0.2, -0.36)), 44, 8.0, 0.05, None)
