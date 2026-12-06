# "The Swimming Tongue": Theo shows off the shiniest lure money can buy; Nils explains that a catfish tastes with its
# whole body, so the smelliest bait wins. Theo's sock goes on the hook. First sketch on the v2 standard (see
# docs/styles/SKETCH_V2.md): accents on stressed words, root moves, glances, 2D cutaways and effects from the tracks.
MOOD = dict(set='lake', fx=True, mug=True, v2=True, sky='#8fd0f5', sky_emit=1.0, world='#8fd0f5', world_emit=1.0)
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}
LAND = Vector((2.6, 15.0, -0.3))          # where the sock lands
LURE_DOCK = Vector((0.15, -1.25, 0.03))   # where the shiny lure is left lying


def dress():
    pass


def _stretch(o, a, b, r):
    v = b - a
    if v.length < 1e-4:
        o.scale = (1e-4,) * 3; return
    o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (r, r, v.length)


def _lure():
    """a big chrome spoon with a red bead and a treble hook, hanging from its top (origin), along -Z"""
    g = empty('lure_g')
    T = lambda n, h, thr=-0.2: dk.toon(f'lure_{n}', kit.hexc(h), thr=thr)
    parts = [sphere('lure_spoon', 0.05, (0, 0, -0.085), T('chrome', '#fff3c4', -0.45), scale=(0.62, 0.34, 1.5), seg=24, rings=16),
             sphere('lure_bead', 0.016, (0, 0, -0.006), T('bead', '#d8442c'), seg=16, rings=10),
             sphere('lure_stripe', 0.03, (0, -0.012, -0.1), T('stripe', '#f0a52c'), scale=(0.5, 0.3, 1.2), seg=16, rings=10)]
    hook = T('hook', '#8e969c')
    for k in range(3):
        a = 2 * math.pi * k / 3
        pts = [Vector((0, 0, -0.16)), Vector((0, 0, -0.2)), Vector((0.022 * math.cos(a), 0.022 * math.sin(a), -0.215)),
               Vector((0.034 * math.cos(a), 0.034 * math.sin(a), -0.195))]
        parts.append(_tube(f'lure_hook{k}', pts, 0.0035, hook, tip=True, ring=8))
    for o in parts:
        o.parent = g; dk.hull(o, FX_INK, 0.0022)
    return g


def _sock():
    """a striped sock hanging from its cuff (origin) along -Z, the foot kicking out to +X"""
    g = empty('sock_g')
    path = [Vector((0, 0, 0.0)), Vector((0, 0, -0.06)), Vector((0.0, 0, -0.13)), Vector((0.01, 0, -0.19)), Vector((0.045, 0, -0.225)),
            Vector((0.095, 0, -0.235)), Vector((0.135, 0, -0.225))]
    body = _tube('sock_body', path, 0.036, dk.toon('sock_white', kit.hexc('#f1ead6'), thr=-0.2), tip=True, ring=14)
    parts = [body]
    red = dk.toon('sock_red', kit.hexc('#b6552a'), thr=-0.2)
    for k, (za, zb) in enumerate(((-0.004, -0.03), (-0.05, -0.066))):
        parts.append(_tube(f'sock_band{k}', [Vector((0, 0, za)), Vector((0, 0, zb))], 0.0385, red, tip=False, ring=14))
    parts.append(sphere('sock_toe', 0.039, (0.125, 0, -0.227), red, scale=(1.0, 0.95, 0.9), seg=16, rings=10))
    parts.append(sphere('sock_heel', 0.03, (0.012, 0, -0.205), red, scale=(1.0, 1.0, 1.0), seg=16, rings=10))
    for o in parts:
        o.parent = g; dk.hull(o, FX_INK, 0.0022)
    return g


def act():
    global ROD2, R_WRIST, R_TIP, LURE, SOCK, LINE, RODE, RODF, SWING, LINEL, T_SWAP, T_REL, T_PLOP, T_YANK, T_SKI0, T_SKI1
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    ROD2, R_WRIST, R_TIP = make_rod('trod', 1.25, '#24302a', TSKIN, FX_INK)
    LURE = _lure(); SOCK = _sock()
    LINE = _unit_cyl('fishline', FX_INK, seg=6)
    EXTRA_ANIM.extend([ROD2, LURE, SOCK, LINE])
    RODE, RODF, SWING, LINEL = Track(60.0), Track(25.0), Track(5.0), Track(0.5)
    T_SWAP = ts(8) + 1.45; T_REL = te(9) + 0.62; T_PLOP = T_REL + 0.95; T_YANK = T_PLOP + 2.45
    T_SKI0, T_SKI1 = ts(10) - 0.1, ts(10) + 1.9
    S = lambda i, w: wt(i, w)
    REST_R = (-28.0, 12.0, -78.0); HIGH_R = (-118.0, 30.0, -30.0); REST_L = (-6.0, 9.0, -12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    # ---- 1 Theo: "Behold! The SHINIEST lure money can buy!"  rod up high, lure swinging in front of his face
    TT['armR'].k(0.0, REST_R, 'io', 0.01)
    RODE.k(0.0, 60.0, 'io', 0.01).k(S(1, 'SHINIEST') - 0.05, 60.0).k(S(1, 'SHINIEST') + 0.1, 68.0, 'back', 0.14).k(te(1) + 0.4, 60.0, 'io', 0.5)
    SWING.k(0.0, 7.0, 'io', 0.01).k(1.2, 4.0, 'io', 1.0).k(S(1, 'SHINIEST') + 0.1, 10.0, 'back', 0.12).k(te(1), 5.0, 'io', 1.0)
    TT['armL'].k(0.0, (-52.0, 30.0, -70.0), 'io', 0.01).k(S(1, 'SHINIEST') - 0.05, (-52.0, 30.0, -70.0))\
        .k(S(1, 'SHINIEST') + 0.12, (-95.0, 62.0, -20.0), 'back', 0.16).k(S(1, 'money'), (-70.0, 40.0, -50.0), 'io', 0.3)\
        .k(S(1, 'buy') + 0.1, (-100.0, 70.0, -12.0), 'back', 0.18).k(ts(2) + 0.3, REST_L, 'io', 0.45)
    TT['smile'].k(0.0, 1.0, 'io', 0.01); TT['brows'].k(0.0, 1.0, 'io', 0.01)
    TT['bounce'].k(0.0, 0.0, 'io', 0.01).k(0.16, 0.05, 'back', 0.14).k(0.42, 0.0, 'io', 0.22)
    TT['sq'].k(0.02, -0.07, 'io', 0.02).k(0.16, 0.08, 'back', 0.12).k(0.45, 0.0, 'io', 0.25)
    TT['lean'].k(0.0, -6.0, 'io', 0.01).k(S(1, 'SHINIEST'), -10.0, 'back', 0.2).k(te(1) + 0.3, 0.0, 'io', 0.4)
    NT['eyex'].k(1.0, -0.8, 'io', 0.15).k(te(1), -0.8).k(ts(2) - 0.1, 0.0, 'io', 0.15)
    NT['lid'].k(0.0, 0.9, 'io', 0.01).k(2.2, 0.72, 'io', 0.4)
    # ---- 2 Nils: "For catfish?"  one flat look
    NT['brows'].k(S(2, 'catfish'), 0.55, 'back', 0.2).k(te(2) + 0.35, 0.1, 'io', 0.4)
    NT['tilt'].k(S(2, 'catfish'), -7.0, 'io', 0.25).k(ts(4) - 0.3, 0.0, 'io', 0.5)
    NT['yaw'].k(ts(2) - 0.15, 14.0, 'io', 0.3).k(ts(4) + 1.0, 14.0).k(ts(4) + 1.4, 0.0, 'io', 0.4)
    # ---- 3 Theo: "He'll see it from a MILE away!"  big sweep at the horizon
    TT['armL'].k(S(3, 'see'), (-60.0, 20.0, -80.0), 'io', 0.25).k(S(3, 'MILE') - 0.1, (-40.0, -10.0, -100.0), 'io', 0.2)\
        .k(S(3, 'MILE') + 0.14, (-92.0, 88.0, -4.0), 'back', 0.2).k(te(3) + 0.35, (-92.0, 88.0, -4.0)).k(te(3) + 0.8, REST_L, 'io', 0.4)
    TT['ryaw'].k(S(3, 'MILE') - 0.1, 0.0).k(S(3, 'MILE') + 0.15, -24.0, 'back', 0.22).k(te(3) + 0.4, -24.0).k(te(3) + 0.85, 0.0, 'io', 0.4)
    TT['yaw'].k(S(3, 'MILE') + 0.15, -20.0, 'io', 0.2).k(te(3) + 0.2, 16.0, 'io', 0.25).k(ts(4) + 0.8, 16.0).k(ts(4) + 1.2, 0.0, 'io', 0.4)
    TT['smile'].k(te(3), 1.0)
    SWING.k(S(3, 'MILE') + 0.15, 14.0, 'back', 0.15).k(te(3) + 0.8, 5.0, 'io', 0.8)
    # Nils sips through the end of it: the pause is his answer
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(S(3, 'away') - 0.1, NREST_R).k(S(3, 'away') + 0.3, SIP_R, 'io', 0.35)\
        .k(te(3) + 0.12, SIP_R).k(ts(4) + 0.1, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(S(3, 'away') + 0.25, 0.0).k(S(3, 'away') + 0.45, -26.0, 'io', 0.2).k(te(3) + 0.1, -26.0)\
        .k(ts(4) + 0.05, 0.0, 'io', 0.2)
    NT['pitch'].k(S(3, 'away') + 0.4, -6.0, 'io', 0.2).k(ts(4) + 0.05, 0.0, 'io', 0.2)
    # ---- 4/5 Nils: the fact (mostly under the 2D cutaway)
    NT['lid'].k(ts(4), 0.8, 'io', 0.2)
    NT['brows'].k(S(4, 'not'), 0.4, 'back', 0.2).k(S(4, 'looking') + 0.5, 0.1, 'io', 0.3)
    TT['smile'].k(S(4, 'not') + 0.2, 0.1, 'io', 0.3); TT['brows'].k(S(4, 'not') + 0.2, 0.3, 'io', 0.3)
    # ---- 6 Theo: "So the lake is just... SOUP to him?"  dawning horror, looks out at the water and back
    TT['smile'].k(ts(6) - 0.4, -0.5, 'io', 0.3); TT['brows'].k(ts(6) - 0.4, 0.9, 'io', 0.3); TT['browtilt'].k(ts(6) - 0.4, 0.4, 'io', 0.3)
    TT['yaw'].k(ts(6) - 0.5, 0.0, 'io', 0.01).k(S(6, 'lake'), -30.0, 'io', 0.22).k(S(6, 'just') + 0.35, -30.0).k(S(6, 'SOUP') - 0.05, 4.0, 'back', 0.2)
    TT['eyex'].k(S(6, 'lake'), -1.0, 'io', 0.15).k(S(6, 'just') + 0.4, -1.0).k(S(6, 'SOUP') - 0.05, 0.0, 'io', 0.12)
    TT['lean'].k(S(6, 'SOUP') - 0.1, 0.0).k(S(6, 'SOUP') + 0.08, 12.0, 'back', 0.16).k(te(6) + 0.4, 4.0, 'io', 0.4)
    TT['lid'].k(S(6, 'SOUP'), 1.2, 'io', 0.1)
    TT['armL'].k(S(6, 'SOUP') - 0.1, REST_L).k(S(6, 'SOUP') + 0.1, (-70.0, 50.0, -95.0), 'back', 0.2).k(te(6) + 0.5, REST_L, 'io', 0.4)
    # ---- 7 Nils: "Yep. AnglerMind says: use the smelliest bait you have."
    NT['lid'].k(ts(7) - 0.2, 0.9, 'io', 0.2)
    NT['pitch'].k(S(7, 'Yep') + 0.05, 9.0, 'io', 0.12).k(S(7, 'Yep') + 0.3, 0.0, 'io', 0.2)
    NT['smile'].k(S(7, 'Yep'), 0.5, 'io', 0.2)
    # ---- 8 Theo: "Smelliest... My SOCK!"  thinks, ducks out of frame, comes up with it on the hook
    TT['browtilt'].k(ts(8) - 0.2, 0.0, 'io', 0.3); TT['smile'].k(ts(8) - 0.2, 0.0, 'io', 0.3); TT['lean'].k(ts(8) - 0.2, 0.0, 'io', 0.3)
    TT['lid'].k(ts(8), 0.8, 'io', 0.2); TT['brows'].k(ts(8), 0.2, 'io', 0.3)
    TT['armL'].k(ts(8) + 0.1, (-48.0, -22.0, -138.0), 'io', 0.35).k(ts(8) + 1.2, (-48.0, -22.0, -138.0)).k(ts(8) + 1.5, REST_L, 'io', 0.25)
    TT['tilt'].k(ts(8) + 0.3, 10.0, 'io', 0.3).k(ts(8) + 1.25, 10.0).k(ts(8) + 1.45, 0.0, 'io', 0.15)
    TT['eyex'].k(ts(8) + 0.35, 1.0, 'io', 0.12).k(ts(8) + 0.75, -1.0, 'io', 0.12).k(ts(8) + 1.1, 1.0, 'io', 0.12).k(ts(8) + 1.3, 0.0, 'io', 0.1)
    td = ts(8) + 1.3                                          # the idea lands: brows shoot up, he ducks
    TT['brows'].k(td, 1.0, 'back', 0.12); TT['smile'].k(td, 1.0, 'io', 0.15); TT['lid'].k(td, 1.15, 'io', 0.1)
    TT['bounce'].k(td + 0.05, 0.03, 'back', 0.1).k(td + 0.32, -0.62, 'io', 0.24).k(T_SWAP + 0.12, -0.62).k(T_SWAP + 0.32, 0.06, 'back', 0.2).k(T_SWAP + 0.55, 0.0, 'io', 0.2)
    TT['lean'].k(td + 0.32, 38.0, 'io', 0.24).k(T_SWAP + 0.12, 38.0).k(T_SWAP + 0.32, -10.0, 'back', 0.2).k(te(8) + 0.5, -4.0, 'io', 0.4)
    TT['sq'].k(T_SWAP + 0.14, 0.0).k(T_SWAP + 0.3, 0.12, 'back', 0.14).k(T_SWAP + 0.55, 0.0, 'io', 0.22)
    RODE.k(td, 60.0).k(td + 0.3, 40.0, 'io', 0.25).k(T_SWAP + 0.12, 40.0).k(T_SWAP + 0.3, 70.0, 'back', 0.2).k(te(8) + 0.5, 60.0, 'io', 0.5)
    LINEL.k(T_SWAP - 0.1, 0.5).k(T_SWAP, 0.46, 'io', 0.05)
    SWING.k(T_SWAP + 0.3, 12.0, 'back', 0.1).k(te(8) + 0.6, 8.0, 'io', 0.8)
    TT['armL'].k(T_SWAP + 0.15, REST_L).k(T_SWAP + 0.34, (-100.0, 70.0, -12.0), 'back', 0.2).k(te(8) + 0.3, (-100.0, 70.0, -12.0)).k(te(8) + 0.8, REST_L, 'io', 0.4)
    # ---- 9 Nils: "Theo. No."  leans away from the smell
    NT['lean'].k(ts(9) - 0.45, -9.0, 'back', 0.3).k(te(9) + 0.4, -9.0).k(te(9) + 1.2, 0.0, 'io', 0.5)
    NT['side'].k(ts(9) - 0.45, 7.0, 'back', 0.3).k(te(9) + 0.4, 7.0).k(te(9) + 1.2, 0.0, 'io', 0.5)
    NT['browtilt'].k(ts(9) - 0.45, 0.9, 'io', 0.25).k(te(9) + 1.0, 0.0, 'io', 0.5)
    NT['brows'].k(ts(9) - 0.45, 0.7, 'io', 0.25).k(te(9) + 1.0, 0.1, 'io', 0.5)
    NT['smile'].k(ts(9) - 0.45, -0.6, 'io', 0.25).k(te(9) + 1.5, 0.15, 'io', 0.5)
    NT['lid'].k(ts(9) - 0.45, 1.1, 'io', 0.2).k(te(9) + 1.0, 0.85, 'io', 0.4)
    NT['yaw'].k(ts(9) - 0.45, 22.0, 'io', 0.3).k(te(9) + 0.3, 22.0).k(te(9) + 0.8, 0.0, 'io', 0.4)
    NT['pitch'].k(S(9, 'No') + 0.04, 8.0, 'io', 0.1).k(S(9, 'No') + 0.3, 0.0, 'io', 0.2)
    # ---- the cast: wind up, whip, release
    tc = te(9) + 0.1
    TT['ryaw'].k(tc, 0.0).k(tc + 0.3, 168.0, 'io', 0.28)          # turns to face the lake
    TT['armR'].k(tc + 0.38, (-150.0, 20.0, -50.0), 'io', 0.2).k(T_REL + 0.04, (-70.0, 10.0, -8.0), 'back', 0.1).k(T_YANK - 0.1, (-62.0, 10.0, -20.0), 'io', 0.5)
    RODE.k(tc + 0.38, 118.0, 'io', 0.22).k(T_REL + 0.04, 22.0, 'back', 0.1).k(T_YANK - 0.1, 34.0, 'io', 0.6)
    RODF.k(tc, 25.0).k(tc + 0.3, 0.0, 'io', 0.25)
    TT['lean'].k(tc + 0.38, -14.0, 'io', 0.2).k(T_REL + 0.04, 16.0, 'back', 0.1).k(T_REL + 0.6, 4.0, 'io', 0.4)
    TT['sq'].k(tc + 0.38, -0.06, 'io', 0.2).k(T_REL + 0.04, 0.1, 'back', 0.1).k(T_REL + 0.4, 0.0, 'io', 0.3)
    # ---- the take: the rod doubles, Theo leaves the dock, skis past behind Nils
    TT['sq'].k(T_YANK - 0.02, 0.0).k(T_YANK + 0.1, -0.12, 'io', 0.1).k(T_YANK + 0.22, 0.3, 'io', 0.1).k(T_YANK + 0.5, 0.0, 'io', 0.2)
    TT['ry'].k(T_YANK + 0.1, 0.0).k(T_YANK + 0.38, 7.0, 'io', 0.26)
    TT['bounce'].k(T_YANK + 0.1, 0.0).k(T_YANK + 0.26, 0.5, 'io', 0.14).k(T_YANK + 0.4, -0.2, 'io', 0.14)
    TT['lean'].k(T_YANK + 0.1, 30.0, 'io', 0.08)
    RODE.k(T_YANK + 0.1, 4.0, 'io', 0.08)
    TT['armR'].k(T_YANK + 0.1, (-88.0, 6.0, -4.0), 'io', 0.08); TT['armL'].k(T_YANK + 0.1, (-88.0, 6.0, -4.0), 'io', 0.08)
    TT['lid'].k(T_YANK + 0.05, 1.25, 'io', 0.05); TT['brows'].k(T_YANK + 0.05, 1.0, 'io', 0.05); TT['smile'].k(T_YANK + 0.05, 1.0, 'io', 0.05)
    # skiing: a straight run left to right across the lake behind Nils (root offsets from his dock mark)
    TT['ry'].k(T_SKI0 - 0.02, 3.6, 'io', 0.01).k(T_SKI1 + 2.0, 3.6)
    TT['rx'].k(T_SKI0 - 0.02, -5.5, 'io', 0.01).k(T_SKI1, 6.5, 'io', T_SKI1 - T_SKI0 + 0.02).k(T_SKI1 + 0.05, 60.0, 'io', 0.04)
    TT['ryaw'].k(T_SKI0 - 0.02, 60.0, 'io', 0.01)
    TT['lean'].k(T_SKI0 - 0.02, -22.0, 'io', 0.01)
    TT['bounce'].k(T_SKI0 - 0.02, -0.32, 'io', 0.01)
    RODE.k(T_SKI0 - 0.02, 8.0, 'io', 0.01)
    # Nils: watches him go with his eyes only, sips, then the advice to the lens
    NT['eyex'].k(T_SKI0 + 0.25, -1.0, 'io', 0.15).k(T_SKI1 - 0.15, 1.0, 'io', T_SKI1 - T_SKI0 - 0.5).k(ts(11) - 0.25, 0.0, 'io', 0.2)
    NT['armR'].k(T_SKI1 - 0.5, NREST_R).k(T_SKI1 - 0.1, SIP_R, 'io', 0.35).k(T_SKI1 + 0.35, SIP_R).k(ts(11) - 0.05, NREST_R, 'io', 0.3)
    NT['yaw'].k(T_SKI1 - 0.3, 0.0).k(T_SKI1 - 0.05, 24.0, 'io', 0.25).k(T_SKI1 + 0.3, 24.0).k(ts(11) - 0.1, 0.0, 'io', 0.2)
    NT['mug'].k(T_SKI1 - 0.2, 0.0).k(T_SKI1, -26.0, 'io', 0.2).k(T_SKI1 + 0.3, -26.0).k(ts(11) - 0.1, 0.0, 'io', 0.2)
    NT['brows'].k(S(11, 'Smelliest'), 0.6, 'back', 0.2).k(S(11, 'have') + 0.3, 0.2, 'io', 0.3).k(S(11, 'anglermind'), 0.7, 'back', 0.2)
    NT['smile'].k(ts(11), 0.6, 'io', 0.3).k(S(11, 'anglermind'), 0.9, 'io', 0.3)
    NT['lid'].k(ts(11), 0.85, 'io', 0.2)
    NT['armR'].k(S(11, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    NT['pitch'].k(S(11, 'have') + 0.05, 7.0, 'io', 0.12).k(S(11, 'have') + 0.35, 0.0, 'io', 0.2)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        lure=lambda: LURE.matrix_world @ Vector((0, 0, -0.09)), sock=lambda: SOCK.matrix_world @ Vector((0.04, 0, -0.14)),
        rod_tip=lambda: ROD2.matrix_world @ R_TIP, land=lambda: LAND, mug=lambda: MUG_PIV.matrix_world.translation,
        ski=lambda: THEO.root.matrix_world.translation + Vector((0, 0, 0.3)))


def _hang(obj, tip, t, amp, f=1.15, ph=0.0, yaw=0.0, L=0.42):
    a = math.radians(amp) * math.sin(2 * math.pi * f * t + ph)
    obj.location = tip + Vector((math.sin(a) * L * math.cos(yaw), math.sin(a) * L * math.sin(yaw), -math.cos(a) * L))
    obj.rotation_euler = (0, -a * 1.6, yaw + 0.5 * math.sin(2 * math.pi * 0.6 * t))
    obj.scale = (1, 1, 1)


def frame_hook(t):
    skiing = t >= T_SKI0 - 0.02
    aim_rod(ROD2, R_WRIST, THEO, fwd_deg=RODF(t), elev_deg=RODE(t), shake=(0.05 * math.sin(60 * t) if skiing else 0.0))
    bpy.context.view_layer.update()
    tip = ROD2.matrix_world @ R_TIP
    hz = THEO.root.rotation_euler.z
    hidden = (1e-4,) * 3
    if t < T_SWAP:
        _hang(LURE, tip, t, SWING(t), yaw=hz, L=LINEL(t)); SOCK.scale = hidden
        _stretch(LINE, tip, LURE.location.copy(), 0.0022)
    else:
        LURE.location = LURE_DOCK; LURE.rotation_euler = (math.radians(84), 0, math.radians(35)); LURE.scale = (1, 1, 1)
        if t < T_REL:
            _hang(SOCK, tip, t, SWING(t), f=0.95, yaw=hz, L=LINEL(t))
            _stretch(LINE, tip, SOCK.location.copy(), 0.0022)
        elif t < T_PLOP:
            u = (t - T_REL) / (T_PLOP - T_REL)
            p0 = tip.copy(); p = p0.lerp(LAND, u); p.z += 5.2 * u * (1 - u)
            SOCK.location = p; SOCK.rotation_euler = (9.0 * u, 14.0 * u, 3.0 * u); SOCK.scale = (1.6, 1.6, 1.6)
            _stretch(LINE, tip, p, 0.0022)
        else:
            SOCK.scale = hidden
            if skiing:
                d = Vector((math.sin(hz), -math.cos(hz), 0))
                _stretch(LINE, tip, THEO.root.matrix_world.translation + d * 6.0 + Vector((0, 0, -0.1)), 0.004)
            else:
                _stretch(LINE, tip, LAND, 0.0022 if t < T_YANK else 0.004)


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def _lure_cam():
    sc.frame_set(F(0.7)); bpy.context.view_layer.update()
    lp = LURE.matrix_world @ Vector((0, 0, -0.1)); hd = THEO.headc.matrix_world.translation.copy()
    d = (lp - hd); d.z = 0; d.normalize()
    side = Vector((d.y, -d.x, 0))
    return lp + d * 0.5 + side * 0.2 + Vector((0, 0, -0.06)), lp.lerp(hd, 0.55) + Vector((0, 0, 0.0))


def _ski_cam():
    """in front of the run, low over the water: he comes at the lens"""
    sc.frame_set(F(T_SKI0 + 0.1)); bpy.context.view_layer.update(); p0 = THEO.root.matrix_world.translation.copy()
    sc.frame_set(F(T_SKI0 + 1.3)); bpy.context.view_layer.update(); p1 = THEO.root.matrix_world.translation.copy()
    d = (p1 - p0); d.z = 0; d.normalize(); side = Vector((d.y, -d.x, 0))
    print('SKI', tuple(round(v, 2) for v in p0), tuple(round(v, 2) for v in p1))
    return p1 + d * 3.5 + side * 0.15 + Vector((0, 0, 0.95)), p0.lerp(p1, 0.7) + Vector((0, 0, 0.8))


def _end_cam():
    return LURE_DOCK + Vector((-0.16, -0.36, 0.07)), LURE_DOCK.lerp(HN0, 0.3)


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'lure_ecu', _lure_cam, None, 48, 4.0, 0.06, None)
    cut(S(1, 'money') - 0.06, 'theo_low', HT0 + Vector((0.42, -1.3, -0.72)), HT0 + Vector((0.06, -0.3, -0.02)), 26, 4.0, 0.06, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 58, t0=ts(2) - 0.14, name='nils_a')
    cut(ts(3) - 0.08, 'two_a', MID + Vector((-0.2, -2.55, 0.0)), MID + Vector((-0.1, 0.2, -0.3)), 40, 8.0, 0.05, None)
    _cu(HN0, (-0.5, -1.4, -0.02), 72, t0=ts(4) - 0.13, name='nils_b', creep=0.05)
    _cu(HT0, (0.36, -1.3, -0.02), 78, t0=te(5) + 0.1, name='theo_soup', creep=0.03, push=(S(6, 'SOUP'), 1.28))
    _cu(HN0, (-0.55, -1.45, -0.05), 62, t0=ts(7) - 0.12, name='nils_c')
    _cu(HT0, (0.42, -1.45, -0.05), 50, t0=ts(8) - 0.2, name='theo_think', creep=0.05)
    cut(T_SWAP + 0.1, 'theo_sock', HT0 + Vector((0.42, -1.3, -0.72)), HT0 + Vector((0.06, -0.3, -0.02)), 26, 4.0, 0.06, None)
    _cu(HN0, (-0.45, -1.4, 0.0), 74, t0=ts(9) - 0.16, name='nils_no', creep=0.04)
    cut(te(9) + 0.06, 'cast_wide', Vector((-1.45, -1.75, 1.6)), Vector((0.4, 3.0, 1.2)), 32, 8.0, 0.03, None)
    cut(T_YANK - 0.02, 'yank', Vector((-1.45, -1.75, 1.6)), Vector((0.4, 3.0, 1.2)), 32, 8.0, 0.0, None)
    cut(T_SKI0 - 0.04, 'ski_follow', _ski_cam, None, 85, 8.0, 0.0, None)
    cut(T_SKI0 + 1.3, 'nils_ski', HN0 + Vector((-0.95, -1.75, -0.2)), HN0 + Vector((-0.62, 0, 0.0)), 36, 4.0, 0.03, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(11) - 0.12, name='nils_cta', creep=0.06)
    cut(te(11) + 0.05, 'end_lure', _end_cam, None, 32, 4.0, 0.05, None)
