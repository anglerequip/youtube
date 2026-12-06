# "Let It Sink": Theo speed-fishes, cast-reel-cast-reel. Nils explains that for bottom techniques the bass strike
# overwhelmingly comes while the lure is sinking (the AnglerMind largemouth lures guide), so he keeps reeling it away
# before it lands. Theo, delighted to do nothing, lets it sink and gets bit on the way down. v2 standard.
MOOD = dict(set='beach', fx=True, mug=True, v2=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#36aee0')
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}
LAND = Vector((1.6, 7.5, -0.06))
WORM_L = 0.12


def dress():
    pass


def _stretch(o, a, b, r):
    v = b - a
    if v.length < 1e-4:
        o.scale = (1e-4,) * 3; return
    o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (r, r, v.length)


def _worm():
    """a soft plastic worm on a hook, hanging from its head (origin) along -Z"""
    g = empty('worm_g')
    pts = [Vector((0.012 * math.sin(k * 0.9), 0, -WORM_L * k / 8)) for k in range(9)]
    body = _tube('worm_body', pts, 0.011, dk.toon('worm_green', kit.hexc('#3f8f4a'), thr=-0.2), tip=True, ring=12)
    head = sphere('worm_head', 0.014, (0, 0, 0.002), dk.toon('worm_head', kit.hexc('#2c2f33'), thr=-0.2), seg=16, rings=10)
    for o in (body, head):
        o.parent = g; dk.hull(o, FX_INK, 0.0018)
    return g


# speed casts: (cast start, landing, reeled back in)
CYCLES = []


def act():
    global ROD2, R_WRIST, R_TIP, WORM, LINE, RODE, RODF, T_LAZY, T_LREL, T_LLAND, T_BITE
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    ROD2, R_WRIST, R_TIP = make_rod('trod', 1.25, '#24302a', TSKIN, FX_INK)
    WORM = _worm()
    LINE = _unit_cyl('fishline', FX_INK, seg=6)
    EXTRA_ANIM.extend([ROD2, WORM, LINE])
    RODE, RODF = Track(40.0), Track(0.0)
    S = lambda i, w: wt(i, w)
    words1 = [w for w in lines[1]['words']]
    t_words = [ts(1) + w['s'] for w in words1]                   # Cast! Reel! Cast! Reel! SPEED fishing!
    CYCLES[:] = [(t_words[0] - 0.22, t_words[0] + 0.12, t_words[1] + 0.35), (t_words[2] - 0.22, t_words[2] + 0.12, t_words[3] + 0.35),
                 (t_words[4] - 0.22, t_words[4] + 0.12, t_words[5] + 0.5)]
    T_LAZY = ts(7) - 0.35; T_LREL = T_LAZY + 0.38; T_LLAND = T_LREL + 0.7
    T_BITE = ts(8) - 0.32
    REST_L = (-6.0, 9.0, -12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    # ---- 1 Theo, facing the water: cast-reel-cast-reel, faster and faster
    TT['ryaw'].k(0.0, 150.0, 'io', 0.01)
    TT['smile'].k(0.0, 1.0, 'io', 0.01); TT['brows'].k(0.0, 0.9, 'io', 0.01); TT['lid'].k(0.0, 1.1, 'io', 0.01)
    for (tc, tl, tr) in CYCLES:
        RODE.k(tc, 112.0, 'io', 0.14).k(tc + 0.14, 24.0, 'back', 0.1).k(tr, 40.0, 'io', 0.25)
        TT['armR'].k(tc, (-150.0, 20.0, -50.0), 'io', 0.14).k(tc + 0.14, (-70.0, 10.0, -8.0), 'back', 0.1).k(tr, (-50.0, 14.0, -50.0), 'io', 0.2)
        TT['lean'].k(tc, -10.0, 'io', 0.12).k(tc + 0.14, 12.0, 'back', 0.1).k(tr, 0.0, 'io', 0.2)
        for k in range(4):                                         # cranking: the left hand spins
            tk = tl + 0.08 + (tr - tl) * k / 4
            TT['armL'].k(tk, (-60.0, 35.0, -80.0), 'io', 0.06).k(tk + (tr - tl) / 8, (-40.0, 20.0, -110.0), 'io', 0.06)
        TT['bounce'].k(tc + 0.14, 0.04, 'back', 0.1).k(tc + 0.35, 0.0, 'io', 0.15)
    TT['armL'].k(CYCLES[-1][2] + 0.25, REST_L, 'io', 0.25)
    # ---- 2/3 he turns to Nils for "While it sinks?"
    TT['ryaw'].k(ts(2) + 0.2, 150.0).k(ts(3) - 0.05, 0.0, 'io', 0.4)
    RODF.k(ts(3) - 0.05, 25.0, 'io', 0.4); RODE.k(ts(3) - 0.05, 60.0, 'io', 0.4)
    TT['smile'].k(ts(2), 0.4, 'io', 0.3); TT['lid'].k(ts(2), 1.0, 'io', 0.3)
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(2.2, NREST_R).k(2.6, SIP_R, 'io', 0.35).k(3.3, SIP_R).k(3.7, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(2.55, 0.0).k(2.75, -26.0, 'io', 0.2).k(3.25, -26.0).k(3.55, 0.0, 'io', 0.2)
    NT['lid'].k(0.0, 0.75, 'io', 0.01)
    NT['brows'].k(S(2, 'SINKS'), 0.6, 'back', 0.2).k(te(2) + 0.3, 0.1, 'io', 0.4)
    NT['pitch'].k(S(2, 'SINKS') + 0.05, 9.0, 'io', 0.12).k(S(2, 'SINKS') + 0.35, 0.0, 'io', 0.2)
    TT['brows'].k(ts(3) - 0.1, 0.9, 'io', 0.2); TT['browtilt'].k(ts(3) - 0.1, 0.4, 'io', 0.2); TT['smile'].k(ts(3) - 0.1, -0.2, 'io', 0.2)
    TT['tilt'].k(S(3, 'sinks'), 12.0, 'io', 0.3).k(te(3) + 0.3, 12.0).k(te(3) + 0.7, 0.0, 'io', 0.4)
    TT['armL'].k(S(3, 'While'), REST_L).k(S(3, 'sinks') + 0.1, (-80.0, 75.0, -25.0), 'back', 0.2).k(te(3) + 0.5, REST_L, 'io', 0.4)
    # ---- 5 Theo: "So I just... do nothing?"  arms drop, shoulders slump
    TT['smile'].k(ts(5) - 0.1, -0.6, 'io', 0.25); TT['brows'].k(ts(5) - 0.1, 0.5, 'io', 0.25); TT['browtilt'].k(ts(5) - 0.1, 0.7, 'io', 0.25)
    TT['lean'].k(ts(5), 0.0).k(S(5, 'just'), 8.0, 'io', 0.4).k(S(5, 'nothing'), 4.0, 'io', 0.3)
    TT['bounce'].k(S(5, 'just'), -0.05, 'io', 0.4).k(te(5) + 0.4, 0.0, 'io', 0.4)
    TT['pitch'].k(S(5, 'just'), -12.0, 'io', 0.4).k(S(5, 'nothing'), 6.0, 'io', 0.3).k(te(5) + 0.4, 0.0, 'io', 0.3)
    TT['armL'].k(S(5, 'do'), REST_L).k(S(5, 'nothing') + 0.1, (-50.0, 60.0, -60.0), 'back', 0.2).k(te(5) + 0.5, REST_L, 'io', 0.4)
    NT['lid'].k(ts(6), 0.85, 'io', 0.2)
    # ---- 7 under the card he turns to the water; one lazy cast, then the smug yawn and stretch
    TT['browtilt'].k(T_LAZY - 0.5, 0.0, 'io', 0.3); TT['smile'].k(T_LAZY - 0.5, 0.7, 'io', 0.3); TT['brows'].k(T_LAZY - 0.5, 0.5, 'io', 0.3)
    TT['ryaw'].k(T_LAZY - 0.5, 0.0).k(T_LAZY - 0.05, 150.0, 'io', 0.4)
    RODF.k(T_LAZY - 0.05, 0.0, 'io', 0.4)
    RODE.k(T_LAZY + 0.25, 108.0, 'io', 0.3).k(T_LREL + 0.04, 26.0, 'back', 0.12).k(T_LLAND + 0.3, 34.0, 'io', 0.4)
    TT['armR'].k(T_LAZY + 0.25, (-150.0, 20.0, -50.0), 'io', 0.3).k(T_LREL + 0.04, (-70.0, 10.0, -8.0), 'back', 0.12).k(T_LLAND + 0.3, (-50.0, 14.0, -50.0), 'io', 0.3)
    TT['lean'].k(T_LLAND + 0.2, 0.0).k(S(7, 'nothing'), -10.0, 'io', 0.4).k(te(7) + 0.3, -10.0)
    TT['lid'].k(S(7, 'Doing'), 0.55, 'io', 0.3).k(S(7, 'GREAT') - 0.1, 0.4, 'io', 0.3)
    TT['armL'].k(S(7, 'Doing'), REST_L).k(S(7, 'nothing') + 0.2, (-170.0, 30.0, -60.0), 'io', 0.45).k(S(7, 'GREAT') + 0.4, (-170.0, 30.0, -60.0))\
        .k(te(7) + 0.4, (-120.0, 40.0, -150.0), 'io', 0.4)
    TT['pitch'].k(S(7, 'Doing'), 0.0).k(S(7, 'nothing'), 12.0, 'io', 0.4).k(S(7, 'GREAT'), 4.0, 'io', 0.3)
    TT['smile'].k(S(7, 'GREAT'), 1.0, 'io', 0.2)
    # ---- 8 the strike: the rod slams down, Theo jumps out of his skin
    RODE.k(T_BITE + 0.02, 34.0).k(T_BITE + 0.12, 4.0, 'io', 0.1).k(T_BITE + 0.5, 30.0, 'io', 0.3).k(te(8), 18.0, 'io', 0.5)
    TT['armL'].k(T_BITE + 0.12, (-88.0, 6.0, -4.0), 'io', 0.12)
    TT['armR'].k(T_BITE + 0.12, (-80.0, 6.0, -10.0), 'io', 0.12)
    TT['bounce'].k(T_BITE + 0.05, 0.0).k(T_BITE + 0.22, 0.32, 'io', 0.15).k(T_BITE + 0.45, 0.0, 'io', 0.2)
    TT['sq'].k(T_BITE + 0.04, -0.1, 'io', 0.06).k(T_BITE + 0.22, 0.18, 'io', 0.1).k(T_BITE + 0.5, 0.0, 'io', 0.2)
    TT['lean'].k(T_BITE + 0.12, -18.0, 'back', 0.12).k(te(8), -10.0, 'io', 0.5)
    TT['lid'].k(T_BITE + 0.04, 1.25, 'io', 0.05); TT['brows'].k(T_BITE + 0.04, 1.0, 'io', 0.05); TT['smile'].k(S(8, 'DOWN'), 1.0, 'io', 0.2)
    TT['pitch'].k(T_BITE + 0.1, 0.0, 'io', 0.1)
    # ---- 9 Nils: "Let it sink."  a sip, then the lens
    NT['armR'].k(ts(9) - 0.7, NREST_R).k(ts(9) - 0.4, SIP_R, 'io', 0.3).k(ts(9) - 0.1, SIP_R).k(ts(9) + 0.15, NREST_R, 'io', 0.25)
    NT['mug'].k(ts(9) - 0.55, 0.0).k(ts(9) - 0.35, -26.0, 'io', 0.2).k(ts(9) - 0.12, -26.0).k(ts(9) + 0.08, 0.0, 'io', 0.2)
    NT['brows'].k(S(9, 'sink'), 0.6, 'back', 0.2).k(S(9, 'anglermind') - 0.1, 0.2, 'io', 0.3).k(S(9, 'anglermind'), 0.7, 'back', 0.2)
    NT['pitch'].k(S(9, 'sink') + 0.05, 8.0, 'io', 0.12).k(S(9, 'sink') + 0.35, 0.0, 'io', 0.2)
    NT['smile'].k(S(9, 'anglermind'), 0.85, 'io', 0.3)
    NT['armR'].k(S(9, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        worm=lambda: WORM.matrix_world @ Vector((0, 0, -WORM_L * 0.5)), rod_tip=lambda: ROD2.matrix_world @ R_TIP, land=lambda: LAND)


def _arc(a, b, u, hgt):
    p = a.lerp(b, u); p.z += hgt * u * (1 - u); return p


def _worm_at(t, tip):
    """where the worm is: hanging, flying out, or being reeled back in"""
    for (tc, tl, tr) in CYCLES:
        if tc + 0.12 <= t < tl + 0.18:
            return _arc(tip, LAND, K_(t, tc + 0.12, tl + 0.18), 2.2)
        if tl + 0.18 <= t < tr:
            u = K_(t, tl + 0.18, tr); p = LAND.lerp(tip + Vector((0, 0, -0.2)), u * u); p.z = max(p.z, -0.06 + 0.0 * u); return p
    if T_LREL <= t < T_LLAND:
        return _arc(tip, LAND, K_(t, T_LREL, T_LLAND), 3.0)
    if t >= T_LLAND:
        return LAND
    return None


def K_(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def frame_hook(t):
    bit = t >= T_BITE
    aim_rod(ROD2, R_WRIST, THEO, fwd_deg=RODF(t), elev_deg=RODE(t), shake=(0.06 * math.sin(55 * t) if bit else 0.0))
    bpy.context.view_layer.update()
    tip = ROD2.matrix_world @ R_TIP
    p = _worm_at(t, tip)
    if p is None:                                                # hanging under the tip
        hook = tip + Vector((0, 0, -0.22))
        WORM.location = hook; WORM.rotation_euler = (0.2 * math.sin(t * 3), 0.2 * math.sin(t * 2.3), 0); WORM.scale = (1, 1, 1)
        _stretch(LINE, tip, hook, 0.0022)
    else:
        WORM.location = p; WORM.rotation_euler = (t * 14 % 6.28, 0, 0); WORM.scale = (1.3, 1.3, 1.3) if p.z > -0.05 else (1e-4,) * 3
        _stretch(LINE, tip, p, 0.0022 if not bit else 0.0045)


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'theo_speed', HT0 + Vector((1.75, 1.35, -0.15)), HT0 + Vector((0.1, 0.25, -0.35)), 26, 4.0, 0.06, None)
    cut(CYCLES[1][0] - 0.05, 'cast_back', HT0 + Vector((-0.7, -1.6, 0.2)), LAND.lerp(HT0, 0.75), 30, 8.0, 0.04, None)
    cut(S(1, 'SPEED') - 0.08, 'theo_speed2', HT0 + Vector((1.45, 1.1, -0.15)), HT0 + Vector((0.05, 0.2, -0.25)), 34, 4.0, 0.06, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 60, t0=ts(2) - 0.14, name='nils_a', creep=0.04)
    _cu(HT0, (0.4, -1.35, -0.05), 60, t0=ts(3) - 0.1, name='theo_q', creep=0.03)
    _cu(HT0, (0.38, -1.3, -0.03), 66, t0=ts(5) - 0.12, name='theo_nothing', creep=0.03, push=(S(5, 'nothing'), 1.2))
    cut(S(7, 'Doing') - 0.1, 'theo_smug', HT0 + Vector((1.1, 0.85, -0.2)), HT0 + Vector((0.0, 0.05, -0.25)), 38, 4.0, 0.04, None)
    cut(T_BITE - 0.02, 'strike', HT0 + Vector((-0.7, -1.6, 0.2)), LAND.lerp(HT0, 0.75), 30, 8.0, 0.0, None)
    cut(S(8, 'way') - 0.05, 'theo_down', HT0 + Vector((1.0, 0.8, -0.2)), HT0 + Vector((0.0, 0.05, -0.22)), 36, 4.0, 0.03, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(9) - 0.75, name='nils_cta', creep=0.05)
    cut(te(9) + 0.05, 'end_wide', HT0 + Vector((-0.7, -1.6, 0.2)), LAND.lerp(HT0, 0.75), 30, 8.0, 0.03, None)
