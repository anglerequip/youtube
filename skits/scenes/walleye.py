# "Walleye Chop": Theo loves the flat calm, sunny day. Nils says it's the worst day for walleye: their eyes gather
# light, low light is their advantage, and bright sun takes it away, so AnglerMind's cloudy-weather walleye guide says
# chop onto rock, never flat and bright. Theo decides to make his own chop. v2 standard.
MOOD = dict(set='boat', fx=True, mug=True, v2=True, sky='#9fd8fb', sky_emit=1.15, shadow=(0.74, 0.72, 0.86), water='#3aaee0')
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}


def dress():
    pass


def act():
    global T_CHOP0, T_CHOP1, BOAT_PARTS
    T_CHOP0 = wt(8, 'OWN') + 0.3; T_CHOP1 = TL_END()
    BOAT_PARTS = [o for o in bpy.data.objects if o.name.startswith('boat_')]
    for o in BOAT_PARTS: o['_r0'] = tuple(o.rotation_euler); o['_l0'] = tuple(o.location)
    S = lambda i, w: wt(i, w)
    REST_L = (-6.0, 9.0, -12.0); REST_R = (-6.0, -9.0, 12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    WIDE_L, WIDE_R = (-100.0, 80.0, -10.0), (-100.0, -80.0, 10.0)
    # ---- 1 Theo: "Perfect day! Flat calm and SUNNY!"  arms flung wide, face up to the sun, eyes shut
    TT['smile'].k(0.0, 1.0, 'io', 0.01); TT['brows'].k(0.0, 0.8, 'io', 0.01); TT['lid'].k(0.0, 0.3, 'io', 0.01)
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(0.25, WIDE_L, 'back', 0.25).k(te(1) + 0.1, WIDE_L).k(te(1) + 0.5, REST_L, 'io', 0.4)
    TT['armR'].k(0.0, REST_R, 'io', 0.01).k(0.25, WIDE_R, 'back', 0.25).k(te(1) + 0.1, WIDE_R).k(te(1) + 0.5, REST_R, 'io', 0.4)
    TT['pitch'].k(0.0, 0.0, 'io', 0.01).k(0.3, 22.0, 'io', 0.3).k(S(1, 'SUNNY'), 26.0).k(te(1) + 0.4, 0.0, 'io', 0.4)
    TT['lean'].k(0.0, 0.0, 'io', 0.01).k(0.3, -8.0, 'io', 0.3).k(te(1) + 0.4, 0.0, 'io', 0.4)
    TT['bounce'].k(S(1, 'SUNNY'), 0.0).k(S(1, 'SUNNY') + 0.15, 0.07, 'back', 0.12).k(S(1, 'SUNNY') + 0.45, 0.0, 'io', 0.2)
    TT['lid'].k(te(1) + 0.1, 0.3).k(te(1) + 0.4, 1.0, 'io', 0.2)
    # ---- 2 Nils: "Worst day for walleye."  flat, after a sip
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(1.4, NREST_R).k(1.8, SIP_R, 'io', 0.35).k(2.6, SIP_R).k(3.0, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(1.75, 0.0).k(1.95, -26.0, 'io', 0.2).k(2.55, -26.0).k(2.85, 0.0, 'io', 0.2)
    NT['lid'].k(0.0, 0.7, 'io', 0.01)
    NT['brows'].k(S(2, 'Worst'), 0.6, 'back', 0.2).k(te(2) + 0.3, 0.1, 'io', 0.4)
    NT['pitch'].k(S(2, 'walleye') + 0.05, 8.0, 'io', 0.12).k(S(2, 'walleye') + 0.35, 0.0, 'io', 0.2)
    # ---- 3 Theo: "Why?"  deflates
    TT['smile'].k(ts(3) - 0.15, -0.5, 'io', 0.2); TT['brows'].k(ts(3) - 0.15, 0.9, 'io', 0.2); TT['browtilt'].k(ts(3) - 0.15, 0.7, 'io', 0.2)
    TT['armL'].k(ts(3) - 0.1, REST_L).k(ts(3) + 0.15, (-80.0, 75.0, -25.0), 'back', 0.2).k(te(3) + 0.4, (-80.0, 75.0, -25.0)).k(te(3) + 0.8, REST_L, 'io', 0.4)
    TT['tilt'].k(ts(3), 0.0).k(ts(3) + 0.2, 14.0, 'io', 0.2).k(te(3) + 0.6, 0.0, 'io', 0.4)
    # ---- 4/5 the fact (cutaways); Nils in between
    NT['lid'].k(ts(4), 0.8, 'io', 0.2)
    NT['yaw'].k(ts(5) - 0.3, 0.0).k(ts(5), 10.0, 'io', 0.3).k(te(5) + 0.3, 0.0, 'io', 0.4)
    # ---- 6 Theo: "So the wind is their... SUNGLASSES?"  the slow realisation, then the big gasp
    TT['browtilt'].k(ts(6) - 0.2, 0.0, 'io', 0.2); TT['smile'].k(ts(6) - 0.2, 0.0, 'io', 0.2)
    TT['eyex'].k(S(6, 'wind'), -0.8, 'io', 0.3).k(S(6, 'their'), 0.6, 'io', 0.3).k(S(6, 'SUNGLASSES'), 0.0, 'io', 0.15)
    TT['lid'].k(S(6, 'SUNGLASSES') - 0.1, 1.0).k(S(6, 'SUNGLASSES'), 1.3, 'io', 0.08); TT['brows'].k(S(6, 'SUNGLASSES'), 1.0, 'back', 0.12)
    TT['smile'].k(S(6, 'SUNGLASSES'), 0.8, 'io', 0.15)
    TT['armL'].k(S(6, 'SUNGLASSES') - 0.15, REST_L).k(S(6, 'SUNGLASSES') + 0.05, (-150.0, 30.0, -130.0), 'back', 0.15).k(te(6) + 0.3, (-150.0, 30.0, -130.0)).k(te(6) + 0.7, REST_L, 'io', 0.4)
    TT['sq'].k(S(6, 'SUNGLASSES'), -0.06, 'back', 0.1).k(S(6, 'SUNGLASSES') + 0.35, 0.0, 'io', 0.2)
    # ---- 7 Nils: "Pretty much." then AnglerMind says (card)
    NT['pitch'].k(S(7, 'Pretty') + 0.05, 8.0, 'io', 0.12).k(S(7, 'much') + 0.2, 0.0, 'io', 0.2)
    # ---- 8 Theo: "Fine. I'll make my OWN chop!"  kneels at the side and thrashes the water with both arms
    TT['browtilt'].k(ts(8) - 0.2, -0.6, 'io', 0.2); TT['smile'].k(ts(8) - 0.2, 0.2, 'io', 0.2); TT['brows'].k(ts(8) - 0.2, 0.3, 'io', 0.2)
    TT['pitch'].k(S(8, 'Fine') - 0.05, 0.0).k(S(8, 'Fine') + 0.12, 12.0, 'back', 0.1).k(S(8, 'make'), 0.0, 'io', 0.2)
    TT['lean'].k(S(8, 'OWN') - 0.1, 0.0).k(T_CHOP0 + 0.1, 62.0, 'io', 0.4)
    TT['bounce'].k(S(8, 'OWN') - 0.1, 0.0).k(T_CHOP0 + 0.1, -0.32, 'io', 0.4)
    t = T_CHOP0 + 0.1; k = 0
    while t < T_CHOP1:                                             # windmill splashing, arms alternating
        a, b = ((-60.0, 10.0, -20.0), (-130.0, 10.0, -20.0)) if k % 2 else ((-130.0, 10.0, -20.0), (-60.0, 10.0, -20.0))
        TT['armL'].k(t, a, 'io', 0.12); TT['armR'].k(t, (b[0], -b[1], -b[2]), 'io', 0.12)
        TT['sq'].k(t, 0.04 if k % 2 else -0.03, 'io', 0.12)
        t += 0.24; k += 1
    TT['smile'].k(T_CHOP0, 1.0, 'io', 0.2); TT['lid'].k(T_CHOP0, 1.2, 'io', 0.2)
    # ---- 9 Nils, dripping: "Chop on the rocks."  wipes his face, deadpan to the lens
    NT['lid'].k(ts(9) - 0.5, 0.45, 'io', 0.2).k(S(9, 'rocks'), 0.75, 'io', 0.3)
    NT['armR'].k(ts(9) - 0.6, NREST_R).k(ts(9) - 0.3, (-120.0, 10.0, -120.0), 'io', 0.25).k(ts(9) + 0.1, (-120.0, 10.0, -120.0)).k(ts(9) + 0.4, NREST_R, 'io', 0.3)
    NT['brows'].k(S(9, 'Chop'), 0.6, 'back', 0.2).k(S(9, 'anglermind') - 0.1, 0.2, 'io', 0.3).k(S(9, 'anglermind'), 0.7, 'back', 0.2)
    NT['smile'].k(S(9, 'anglermind'), 0.85, 'io', 0.3)
    NT['armR'].k(S(9, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        theo_hand=lambda: THEO.root.matrix_world.translation + Vector((0.0, -0.95, 0.05)))


def TL_END():
    return lines[max(lines)]['start'] + lines[max(lines)]['dur'] + 2.0


def frame_hook(t):
    rock = 0.0
    if t > T_CHOP0:
        rock = math.radians(5.0) * math.sin((t - T_CHOP0) * 6.5) * min(1.0, (t - T_CHOP0) / 0.6)
    for o in BOAT_PARTS:
        r0 = o['_r0']; o.rotation_euler = (r0[0] + rock, r0[1], r0[2])
        l0 = Vector(o['_l0']); o.location = Vector((l0.x, l0.y * math.cos(rock) - l0.z * math.sin(rock), l0.y * math.sin(rock) + l0.z * math.cos(rock)))


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'theo_sun', HT0 + Vector((0.45, -1.3, -0.75)), HT0 + Vector((0.08, -0.25, -0.1)), 26, 4.0, 0.05, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 60, t0=ts(2) - 0.14, name='nils_a', creep=0.04)
    _cu(HT0, (0.4, -1.35, -0.05), 60, t0=ts(3) - 0.1, name='theo_why', creep=0.03, push=(S(3, 'Why'), 1.15))
    _cu(HN0, (-0.5, -1.4, -0.03), 64, t0=te(4) + 0.1, name='nils_b', creep=0.04)
    _cu(HT0, (0.38, -1.3, -0.03), 66, t0=ts(6) - 0.12, name='theo_sung', creep=0.03, push=(S(6, 'SUNGLASSES'), 1.25))
    _cu(HT0, (0.4, -1.35, -0.05), 58, t0=ts(8) - 0.12, name='theo_fine', creep=0.03, push=(S(8, 'OWN'), 1.2))
    cut(T_CHOP0 - 0.1, 'chop_wide', MID + Vector((-0.25, -2.9, 0.15)), MID + Vector((-0.15, 0.2, -0.45)), 32, 8.0, 0.04, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(9) - 0.12, name='nils_cta', creep=0.05)
    cut(te(9) + 0.05, 'end_chop', MID + Vector((-0.25, -2.9, 0.15)), MID + Vector((-0.15, 0.2, -0.45)), 30, 8.0, 0.04, None)
