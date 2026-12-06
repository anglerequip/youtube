# "Ten Thousand Casts": Theo is on cast nine thousand nine hundred and ninety-nine. Nils explains that muskie follow
# lures to the boat far more often than they strike, so AnglerMind's muskie guide makes the figure-eight at the boat
# non-negotiable, every cast. Theo does his first figure-eight and a muskie surfaces right beside him. v2 standard.
MOOD = dict(set='boat', fx=True, mug=True, v2=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#2f9fd0')
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}
LURE_L = 0.16


def dress():
    pass


def _stretch(o, a, b, r):
    v = b - a
    if v.length < 1e-4:
        o.scale = (1e-4,) * 3; return
    o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (r, r, v.length)


def _lure():
    """a big bucktail jerkbait, nose at the origin, body along -Z"""
    g = empty('lure_g')
    body = sphere('lure_body', 1.0, (0, 0, -LURE_L * 0.35), dk.toon('lure_body', kit.hexc('#f2c94c'), thr=-0.2), seg=24, rings=16)
    body.scale = (0.022, 0.016, LURE_L * 0.38)
    tail = sphere('lure_tail', 1.0, (0, 0, -LURE_L * 0.85), dk.toon('lure_tail', kit.hexc('#d9573a'), thr=-0.2), seg=16, rings=10)
    tail.scale = (0.03, 0.012, LURE_L * 0.2)
    for o in (body, tail):
        o.parent = g; dk.hull(o, FX_INK, 0.0018)
    return g


CASTS = []        # (wind-up, release, landed, reeled back)
LANDS = {}


def act():
    global ROD2, R_WRIST, R_TIP, LURE, LINE, MUSKY, RODE, RODF, F8, T_F80, T_F81, T_POP, T_DOWN
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    ROD2, R_WRIST, R_TIP = make_rod('trod', 1.35, '#24302a', TSKIN, FX_INK)
    LURE = _lure()
    LINE = _unit_cyl('fishline', FX_INK, seg=6)
    MUSKY, _ = make_fish('musky', 0.95, 'pike', FX_INK, pal=('#8e9864', '#ece6cc', '#3f4a2c', '#9a6a3a', 9))
    MUSKY.scale = (1e-4,) * 3
    EXTRA_ANIM.extend([ROD2, LURE, LINE, MUSKY])
    RODE, RODF, F8 = Track(40.0), Track(0.0), Track(0.0)
    S = lambda i, w: wt(i, w)
    t_one = S(3, 'ONE')
    CASTS[:] = [(0.12, 0.62, 1.45, ts(2) + 1.4), (te(3) - 0.1, te(3) + 0.35, te(3) + 1.15, te(6) - 0.2)]
    T_F80 = te(7) - 0.05; T_F81 = ts(8) - 0.25
    T_POP = ts(8) - 0.32; T_DOWN = te(8) + 0.9
    REST_L = (-6.0, 9.0, -12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    CAST_UP, CAST_FWD, HOLD = (-150.0, 20.0, -50.0), (-70.0, 10.0, -8.0), (-50.0, 14.0, -50.0)
    # ---- 1 Theo, facing the water, counting: the big cast, then cranking it back
    TT['ryaw'].k(0.0, 150.0, 'io', 0.01)
    TT['smile'].k(0.0, 0.9, 'io', 0.01); TT['brows'].k(0.0, 0.8, 'io', 0.01); TT['lid'].k(0.0, 1.05, 'io', 0.01)
    for n, (tw, tr, tl, tb) in enumerate(CASTS):
        RODE.k(tw, 40.0).k(tr - 0.05, 112.0, 'io', tr - tw - 0.05).k(tr + 0.12, 22.0, 'back', 0.12).k(tl + 0.2, 30.0, 'io', 0.3)
        TT['armR'].k(tw, HOLD).k(tr - 0.05, CAST_UP, 'io', tr - tw - 0.05).k(tr + 0.12, CAST_FWD, 'back', 0.12).k(tl + 0.3, HOLD, 'io', 0.3)
        TT['lean'].k(tw, 0.0).k(tr - 0.05, -12.0, 'io', 0.3).k(tr + 0.12, 14.0, 'back', 0.12).k(tl + 0.3, 2.0, 'io', 0.3)
        TT['bounce'].k(tr + 0.1, 0.05, 'back', 0.1).k(tr + 0.4, 0.0, 'io', 0.2)
        k_n = int((tb - tl) / 0.42)
        for k in range(k_n):                                       # cranking: the left hand turns the handle
            tk = tl + 0.1 + 0.42 * k
            TT['armL'].k(tk, (-60.0, 35.0, -80.0), 'io', 0.15).k(tk + 0.21, (-40.0, 20.0, -110.0), 'io', 0.15)
        TT['armL'].k(tb + 0.1, REST_L, 'io', 0.3)
    TT['pitch'].k(S(1, 'ninety') - 0.1, 0.0).k(S(1, 'ninety') + 0.15, 10.0, 'back', 0.15).k(te(1) + 0.3, 0.0, 'io', 0.3)
    # ---- 2 Nils, sip, then the legend
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(ts(2) - 1.6, NREST_R).k(ts(2) - 1.2, SIP_R, 'io', 0.35).k(ts(2) - 0.5, SIP_R).k(ts(2) - 0.1, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(ts(2) - 1.25, 0.0).k(ts(2) - 1.05, -26.0, 'io', 0.2).k(ts(2) - 0.55, -26.0).k(ts(2) - 0.25, 0.0, 'io', 0.2)
    NT['lid'].k(0.0, 0.75, 'io', 0.01)
    NT['brows'].k(S(2, 'ten'), 0.6, 'back', 0.2).k(te(2) + 0.3, 0.1, 'io', 0.4)
    NT['pitch'].k(S(2, 'casts') + 0.05, 8.0, 'io', 0.12).k(S(2, 'casts') + 0.35, 0.0, 'io', 0.2)
    NT['armR'].k(S(2, 'ten') - 0.2, NREST_R).k(S(2, 'ten') + 0.1, (-75.0, 30.0, -40.0), 'back', 0.2).k(te(2) + 0.2, (-75.0, 30.0, -40.0)).k(te(2) + 0.6, NREST_R, 'io', 0.4)
    # ---- 3 Theo spins round: "So ONE more!", the fist pump, then the second cast
    TT['ryaw'].k(ts(3) - 0.35, 150.0).k(ts(3) + 0.05, 20.0, 'io', 0.35).k(te(3) - 0.4, 20.0).k(te(3) - 0.1, 150.0, 'io', 0.3)
    TT['smile'].k(ts(3) - 0.2, 1.0, 'io', 0.2); TT['lid'].k(ts(3) - 0.2, 1.2, 'io', 0.15); TT['brows'].k(ts(3) - 0.2, 1.0, 'back', 0.15)
    TT['armL'].k(ts(3) - 0.1, REST_L).k(ts(3) + 0.15, (-160.0, 20.0, -40.0), 'back', 0.2).k(te(3) - 0.3, (-160.0, 20.0, -40.0)).k(te(3) + 0.1, REST_L, 'io', 0.3)
    TT['bounce'].k(ts(3) + 0.1, 0.08, 'back', 0.15).k(ts(3) + 0.45, 0.0, 'io', 0.2)
    # ---- 4 the fact (cutaway); Theo keeps reeling in the background
    NT['lid'].k(ts(4), 0.8, 'io', 0.2)
    # ---- 5 Theo: "Then what do I do?"  turns to Nils, rod still in hand
    TT['ryaw'].k(ts(5) - 0.4, 150.0).k(ts(5) - 0.05, 30.0, 'io', 0.35)
    TT['brows'].k(ts(5) - 0.1, 0.9, 'io', 0.2); TT['browtilt'].k(ts(5) - 0.1, 0.5, 'io', 0.2); TT['smile'].k(ts(5) - 0.1, -0.3, 'io', 0.2)
    TT['tilt'].k(S(5, 'what'), 12.0, 'io', 0.3).k(te(5) + 0.3, 12.0).k(te(5) + 0.7, 0.0, 'io', 0.4)
    TT['armL'].k(S(5, 'what'), REST_L).k(S(5, 'do') + 0.05, (-80.0, 75.0, -25.0), 'back', 0.2).k(te(5) + 0.5, REST_L, 'io', 0.4)
    RODF.k(ts(5) - 0.05, 20.0, 'io', 0.35)
    # ---- 6 Nils: AnglerMind says (card)
    NT['lid'].k(ts(6) - 0.2, 0.9, 'io', 0.2)
    # ---- 7 Theo: "Figure-eight. Got it."  the firm nod, turns to the side of the boat, rod tip into the water
    TT['ryaw'].k(ts(7) - 0.3, 30.0).k(ts(7) + 0.05, 30.0)
    TT['browtilt'].k(ts(7) - 0.2, -0.5, 'io', 0.2); TT['smile'].k(ts(7) - 0.2, 0.3, 'io', 0.2); TT['brows'].k(ts(7) - 0.2, 0.2, 'io', 0.2)
    TT['pitch'].k(S(7, 'Got') - 0.05, 0.0).k(S(7, 'Got') + 0.1, 14.0, 'back', 0.1).k(S(7, 'it'), -4.0, 'io', 0.15).k(te(7), 0.0, 'io', 0.2)
    TT['ryaw'].k(te(7) - 0.25, 30.0).k(T_F80 + 0.15, 160.0, 'io', 0.4)
    RODF.k(te(7) - 0.25, 20.0).k(T_F80 + 0.15, 0.0, 'io', 0.4)
    RODE.k(te(7) - 0.25, 30.0).k(T_F80 + 0.2, -38.0, 'io', 0.45)
    TT['lean'].k(te(7) - 0.25, 0.0).k(T_F80 + 0.3, 16.0, 'io', 0.45)
    TT['armR'].k(te(7) - 0.25, HOLD).k(T_F80 + 0.3, (-25.0, 14.0, -30.0), 'io', 0.45)
    TT['pitch'].k(T_F80, 0.0).k(T_F80 + 0.3, -16.0, 'io', 0.3)
    F8.k(T_F80 + 0.15, 0.0).k(T_F81 + 0.4, 1.0, 'io', 0.2)
    # ---- 8 the muskie surfaces right at the rod tip: Theo screams and leaps back
    TT['lid'].k(T_POP, 1.0).k(T_POP + 0.08, 1.3, 'io', 0.05); TT['brows'].k(T_POP + 0.04, 1.0, 'io', 0.05); TT['smile'].k(T_POP + 0.04, -0.8, 'io', 0.1)
    TT['bounce'].k(T_POP + 0.05, 0.0).k(T_POP + 0.25, 0.3, 'io', 0.15).k(T_POP + 0.5, 0.0, 'io', 0.2)
    TT['sq'].k(T_POP + 0.04, -0.1, 'io', 0.06).k(T_POP + 0.25, 0.18, 'io', 0.1).k(T_POP + 0.5, 0.0, 'io', 0.2)
    TT['lean'].k(T_POP + 0.02, 16.0).k(T_POP + 0.2, -22.0, 'back', 0.15).k(te(8) + 0.6, -10.0, 'io', 0.4)
    TT['pitch'].k(T_POP + 0.02, -16.0).k(T_POP + 0.2, 8.0, 'io', 0.12)
    TT['armL'].k(T_POP, REST_L).k(T_POP + 0.15, (-150.0, 60.0, -20.0), 'back', 0.12).k(te(8) + 0.5, (-150.0, 60.0, -20.0)).k(te(8) + 0.9, REST_L, 'io', 0.4)
    RODE.k(T_POP + 0.02, -38.0).k(T_POP + 0.2, 55.0, 'back', 0.15).k(te(8) + 0.8, 40.0, 'io', 0.4)
    TT['armR'].k(T_POP + 0.02, (-25.0, 14.0, -30.0)).k(T_POP + 0.2, (-120.0, 20.0, -40.0), 'back', 0.15).k(te(8) + 0.8, HOLD, 'io', 0.4)
    # ---- 9 Nils: "Every cast, Theo."  barely looks up, then to the lens
    NT['yaw'].k(ts(9) - 0.4, 0.0).k(ts(9) - 0.1, 20.0, 'io', 0.3).k(S(9, 'anglermind') - 0.1, 0.0, 'io', 0.3)
    NT['brows'].k(S(9, 'Every'), 0.6, 'back', 0.2).k(S(9, 'Theo'), 0.2, 'io', 0.3).k(S(9, 'anglermind'), 0.7, 'back', 0.2)
    NT['pitch'].k(S(9, 'cast') + 0.05, 8.0, 'io', 0.12).k(S(9, 'cast') + 0.35, 0.0, 'io', 0.2)
    NT['smile'].k(S(9, 'anglermind'), 0.85, 'io', 0.3)
    NT['armR'].k(S(9, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    TT['smile'].k(te(8) + 0.8, 0.6, 'io', 0.4); TT['lid'].k(te(8) + 0.8, 1.0, 'io', 0.3)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        rod_tip=lambda: ROD2.matrix_world @ R_TIP, lure=lambda: LURE.matrix_world.translation,
        musky=lambda: MUSKY.matrix_world @ Vector((0, 0, 0.85)))


def K_(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def _arc(a, b, u, hgt):
    p = a.lerp(b, u); p.z += hgt * u * (1 - u); return p


def _land(n, tip, wrist):
    if n not in LANDS:
        d = tip - wrist; d.z = 0
        LANDS[n] = tip + d.normalized() * 5.5 + Vector((0, 0, 0)); LANDS[n].z = -0.05
    return LANDS[n]


def _lure_at(t, tip, wrist):
    for n, (tw, tr, tl, tb) in enumerate(CASTS):
        if tr <= t < tl:
            if t < tr + 0.05: LANDS.pop(n, None)
            return _arc(tip, _land(n, tip, wrist), K_(t, tr, tl), 2.4), True
        if tl <= t < tb:
            land = _land(n, tip, wrist); u = K_(t, tl, tb)
            home = Vector((tip.x, tip.y, -0.05))
            p = land.lerp(home, u); p.z = -0.05 + 0.03 * math.sin(t * 9); return p, False
    return None, False


def frame_hook(t):
    f8 = F8(t)
    fwd = RODF(t) + 34.0 * math.sin((t - T_F80) * 5.2) * f8
    elev = RODE(t) + 9.0 * math.sin((t - T_F80) * 10.4) * f8
    aim_rod(ROD2, R_WRIST, THEO, fwd_deg=fwd, elev_deg=elev)
    bpy.context.view_layer.update()
    tip = ROD2.matrix_world @ R_TIP; wrist = ROD2.matrix_world @ R_WRIST
    p, flying = _lure_at(t, tip, wrist)
    if p is None:                                                # hanging under the tip, in the water during the figure-eight
        p = tip + Vector((0, 0, -0.3)); p.z = max(p.z, -0.06) if f8 > 0.05 else p.z
        LURE.rotation_euler = (0.25 * math.sin(t * 3), 0.2 * math.sin(t * 2.3), 0)
    else:
        LURE.rotation_euler = ((t * 14) % 6.28, 0, 0) if flying else (math.pi / 2, 0, 0)
    LURE.location = p
    _stretch(LINE, tip, p, 0.0022)
    # the muskie: trails the lure through the figure-eight just under the surface, then its head breaks out at T_POP
    if T_F80 + 0.4 <= t < T_DOWN:
        lag = tip + Vector((0, 0, -0.3)); lag.z = -0.3
        if t < T_POP:
            u = K_(t, T_F80 + 0.4, T_POP)
            pos = lag + Vector((0.25 * math.sin(t * 3.0), 0.25 * math.cos(t * 2.0), -0.15 * (1 - u)))
            d = Vector((math.cos(t * 3.0), -math.sin(t * 2.0), 0.0)).normalized()
        else:
            u = K_(t, T_POP, T_POP + 0.25); dn = K_(t, T_DOWN - 0.5, T_DOWN)
            pos = lag + Vector((0, 0, 0.12 * u - 0.6 * dn)); d = Vector((0.6, 0.0, 0.8 * (1 - dn) - 0.3 * dn)).normalized()
        MUSKY.location = pos - d * 1.1; MUSKY.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); MUSKY.scale = (2.0, 2.0, 2.0)
    else:
        MUSKY.scale = (1e-4,) * 3


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def _side_cam():
    """out over the water off the side of the boat, low, looking back at Theo leaning over the figure-eight"""
    return Vector((HT0.x - 0.95, 2.3, 1.05)), Vector((HT0.x + 0.05, 0.8, 0.85))


def _cast_cam():
    sc.frame_set(F(CASTS[0][2])); bpy.context.view_layer.update()
    land = LANDS.get(0) or (ROD2.matrix_world @ R_TIP)
    return HT0 + Vector((-0.6, -1.5, 0.25)), land.lerp(HT0, 0.7)


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'theo_cast', HT0 + Vector((-1.0, 2.5, -0.4)), HT0 + Vector((0.05, 0.0, 0.2)), 32, 4.0, 0.06, None)
    cut(CASTS[0][1] + 0.1, 'cast_out', _cast_cam, None, 28, 8.0, 0.04, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 60, t0=ts(2) - 0.14, name='nils_a', creep=0.04)
    _cu(HT0, (0.4, -1.35, -0.05), 58, t0=ts(3) - 0.1, name='theo_one', creep=0.03, push=(S(3, 'ONE'), 1.2))
    cut(te(3) - 0.12, 'cast_two', HT0 + Vector((-0.6, -1.5, 0.25)), HT0 + Vector((0.3, 2.5, -0.6)), 28, 8.0, 0.04, None)
    _cu(HT0, (0.4, -1.35, -0.05), 60, t0=ts(5) - 0.1, name='theo_q', creep=0.03)
    _cu(HT0, (0.38, -1.3, -0.03), 56, t0=ts(7) - 0.1, name='theo_got', creep=0.03)
    cut(te(7) - 0.1, 'f8', _side_cam, None, 34, 4.0, 0.03, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(9) - 0.12, name='nils_cta', creep=0.05)
    cut(te(9) + 0.05, 'end_f8', _side_cam, None, 32, 4.0, 0.04, None)

