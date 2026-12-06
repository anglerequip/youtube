# "Vampire Catfish": Theo is back with the lucky sock from The Swimming Tongue. Nils explains that a flathead is not
# that kind of catfish: it eats live fish almost exclusively, hides in a log jam all day and hunts after dark (the
# AnglerMind flathead guide). Theo tries it that night and the flathead pulls him off the dock. v2 standard
# (docs/styles/SKETCH_V2.md): accents on stressed words, root moves, glances, 2D cutaways and effects from the tracks.
MOOD = dict(set='lake', fx=True, mug=True, v2=True, sky='#8fd0f5', sky_emit=1.0, world='#8fd0f5', world_emit=1.0)
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}
LAND = Vector((2.4, 12.0, -0.3))          # where the bait lands
SOCK_DOCK = Vector((0.2, -1.2, 0.03))     # where the sock is left lying once the live bait goes on


def dress():
    pass


def _stretch(o, a, b, r):
    v = b - a
    if v.length < 1e-4:
        o.scale = (1e-4,) * 3; return
    o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (r, r, v.length)


def _sock():
    """the striped lucky sock, hanging from its cuff (origin) along -Z, the foot kicking out to +X"""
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


BAIT_L = 0.17


def act():
    global ROD2, R_WRIST, R_TIP, SOCK, BAIT, LINE, RODE, RODF, SWING, LINEL, T_SWAP, T_NIGHT, T_REL, T_PLOP, T_YANK, T_FALL, T_SPLASH
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    ROD2, R_WRIST, R_TIP = make_rod('trod', 1.25, '#24302a', TSKIN, FX_INK)
    SOCK = _sock()
    BAIT, _ = make_fish('bait', BAIT_L, 'perch', FX_INK)
    LINE = _unit_cyl('fishline', FX_INK, seg=6)
    EXTRA_ANIM.extend([ROD2, SOCK, BAIT, LINE])
    RODE, RODF, SWING, LINEL = Track(60.0), Track(25.0), Track(5.0), Track(0.42)
    T_SWAP = wt(7, 'AnglerMind')                      # under the card: the sock comes off, the live bait goes on
    T_NIGHT = te(8) + 0.05                            # hard cut to that night
    T_REL = T_NIGHT + 0.48; T_PLOP = T_REL + 0.72; T_YANK = ts(9) - 0.3
    T_FALL = T_YANK + 1.02; T_SPLASH = T_FALL + 0.32
    S = lambda i, w: wt(i, w)
    REST_R = (-28.0, 12.0, -78.0); REST_L = (-6.0, 9.0, -12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    # ---- 1 Theo: "The lucky SOCK is back! Catfish LOVE it!"  rod up, the sock swinging, very proud
    TT['armR'].k(0.0, REST_R, 'io', 0.01)
    RODE.k(0.0, 62.0, 'io', 0.01).k(S(1, 'SOCK') - 0.05, 62.0).k(S(1, 'SOCK') + 0.1, 72.0, 'back', 0.14).k(S(1, 'Catfish'), 60.0, 'io', 0.4)\
        .k(S(1, 'LOVE') - 0.05, 60.0).k(S(1, 'LOVE') + 0.1, 70.0, 'back', 0.14).k(te(1) + 0.4, 60.0, 'io', 0.5)
    SWING.k(0.0, 9.0, 'io', 0.01).k(S(1, 'SOCK') + 0.1, 14.0, 'back', 0.12).k(S(1, 'Catfish'), 6.0, 'io', 0.6).k(S(1, 'LOVE') + 0.1, 13.0, 'back', 0.12)\
        .k(te(1) + 0.6, 5.0, 'io', 0.8)
    TT['armL'].k(0.0, (-52.0, 30.0, -70.0), 'io', 0.01).k(S(1, 'SOCK') - 0.05, (-52.0, 30.0, -70.0))\
        .k(S(1, 'SOCK') + 0.12, (-95.0, 62.0, -20.0), 'back', 0.16).k(S(1, 'Catfish') - 0.1, (-70.0, 40.0, -50.0), 'io', 0.3)\
        .k(S(1, 'LOVE') + 0.1, (-100.0, 70.0, -12.0), 'back', 0.18).k(ts(2) + 0.3, REST_L, 'io', 0.45)
    TT['smile'].k(0.0, 1.0, 'io', 0.01); TT['brows'].k(0.0, 1.0, 'io', 0.01)
    TT['bounce'].k(0.0, 0.0, 'io', 0.01).k(0.16, 0.05, 'back', 0.14).k(0.42, 0.0, 'io', 0.22)\
        .k(S(1, 'LOVE') + 0.02, 0.04, 'back', 0.12).k(S(1, 'LOVE') + 0.3, 0.0, 'io', 0.2)
    TT['sq'].k(0.02, -0.07, 'io', 0.02).k(0.16, 0.08, 'back', 0.12).k(0.45, 0.0, 'io', 0.25)
    TT['lean'].k(0.0, -6.0, 'io', 0.01).k(S(1, 'SOCK'), -10.0, 'back', 0.2).k(te(1) + 0.3, 0.0, 'io', 0.4)
    NT['eyex'].k(1.0, -0.8, 'io', 0.15).k(te(1), -0.8).k(ts(2) - 0.1, 0.0, 'io', 0.15)
    NT['lid'].k(0.0, 0.9, 'io', 0.01).k(2.2, 0.72, 'io', 0.4)
    # ---- 2 Nils: "That was a channel cat."  one flat look, a slow blink
    NT['brows'].k(S(2, 'channel'), 0.5, 'back', 0.2).k(te(2) + 0.35, 0.1, 'io', 0.4)
    NT['tilt'].k(S(2, 'channel'), -6.0, 'io', 0.25).k(ts(4) - 0.3, 0.0, 'io', 0.5)
    NT['yaw'].k(ts(2) - 0.15, 14.0, 'io', 0.3).k(ts(4) - 0.2, 14.0).k(ts(4) + 0.2, 0.0, 'io', 0.4)
    NT['pitch'].k(S(2, 'cat') + 0.04, 7.0, 'io', 0.1).k(S(2, 'cat') + 0.32, 0.0, 'io', 0.2)
    # ---- 3 Theo: "A catfish is a catfish."  the big shrug, palm up, rod sagging
    TT['smile'].k(ts(3) - 0.2, 0.4, 'io', 0.3); TT['brows'].k(ts(3) - 0.2, 0.9, 'io', 0.3)
    TT['armL'].k(S(3, 'catfish') - 0.1, REST_L).k(S(3, 'catfish') + 0.12, (-70.0, 60.0, -95.0), 'back', 0.2)\
        .k(S(3, 'is') + 0.1, (-70.0, 60.0, -95.0)).k(te(3) - 0.6, (-88.0, 80.0, -110.0), 'back', 0.2)\
        .k(te(3) + 0.5, REST_L, 'io', 0.4)
    TT['tilt'].k(S(3, 'catfish'), 9.0, 'io', 0.25).k(te(3) + 0.3, 9.0).k(te(3) + 0.7, 0.0, 'io', 0.4)
    TT['sq'].k(S(3, 'catfish') + 0.05, 0.07, 'back', 0.15).k(S(3, 'catfish') + 0.4, 0.0, 'io', 0.25)
    TT['ryaw'].k(ts(3), 0.0).k(S(3, 'catfish') + 0.15, 10.0, 'back', 0.2).k(te(3) + 0.6, 0.0, 'io', 0.4)
    RODE.k(ts(3), 60.0).k(S(3, 'catfish') + 0.1, 48.0, 'io', 0.3).k(te(3) + 0.6, 58.0, 'io', 0.5)
    SWING.k(S(3, 'catfish') + 0.1, 11.0, 'back', 0.12).k(te(3) + 0.6, 5.0, 'io', 0.8)
    # Nils sips through the end of it: the pause is his answer
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(S(3, 'is') - 0.1, NREST_R).k(S(3, 'is') + 0.3, SIP_R, 'io', 0.35)\
        .k(te(3) + 0.05, SIP_R).k(ts(4) + 0.05, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(S(3, 'is') + 0.25, 0.0).k(S(3, 'is') + 0.45, -26.0, 'io', 0.2).k(te(3), -26.0)\
        .k(ts(4), 0.0, 'io', 0.2)
    NT['pitch'].k(S(3, 'is') + 0.4, -6.0, 'io', 0.2).k(ts(4), 0.0, 'io', 0.2)
    # ---- 4/5 the fact, under the 2D cutaways
    NT['lid'].k(ts(4), 0.8, 'io', 0.2)
    TT['smile'].k(ts(4) + 0.3, 0.0, 'io', 0.3); TT['brows'].k(ts(4) + 0.3, 0.4, 'io', 0.3)
    # ---- 6 Theo: "So he's a... VAMPIRE?"  leans in to whisper, eyes wide, both hands up at VAMPIRE
    TT['lean'].k(ts(6) - 0.3, 0.0).k(S(6, 'So'), 10.0, 'io', 0.3).k(S(6, 'VAMPIRE') - 0.05, 12.0).k(S(6, 'VAMPIRE') + 0.08, 16.0, 'back', 0.15)\
        .k(te(6) + 0.4, 2.0, 'io', 0.4)
    TT['lid'].k(ts(6) - 0.2, 1.05, 'io', 0.2).k(S(6, 'VAMPIRE'), 1.25, 'io', 0.08).k(te(6) + 0.5, 0.9, 'io', 0.3)
    TT['brows'].k(ts(6) - 0.2, 0.8, 'io', 0.2).k(S(6, 'VAMPIRE'), 1.0, 'back', 0.1); TT['browtilt'].k(ts(6) - 0.2, 0.5, 'io', 0.3)
    TT['smile'].k(ts(6) - 0.2, -0.3, 'io', 0.3)
    TT['eyex'].k(S(6, 'he'), -0.9, 'io', 0.12).k(S(6, 'a') + 0.2, 0.9, 'io', 0.15).k(S(6, 'VAMPIRE') - 0.05, 0.0, 'io', 0.1)
    TT['armL'].k(S(6, 'a'), REST_L).k(S(6, 'VAMPIRE') + 0.1, (-95.0, 75.0, -15.0), 'back', 0.18).k(te(6) + 0.2, (-95.0, 75.0, -15.0))\
        .k(te(6) + 0.7, REST_L, 'io', 0.4)
    TT['sq'].k(S(6, 'VAMPIRE'), 0.0).k(S(6, 'VAMPIRE') + 0.1, -0.08, 'back', 0.12).k(S(6, 'VAMPIRE') + 0.4, 0.0, 'io', 0.25)
    # ---- 7 Nils: "Pretty much. AnglerMind says..."  a slow nod, then the card
    NT['lid'].k(ts(7) - 0.2, 0.9, 'io', 0.2)
    NT['pitch'].k(S(7, 'Pretty') + 0.05, 8.0, 'io', 0.14).k(S(7, 'much') + 0.1, -2.0, 'io', 0.2).k(S(7, 'much') + 0.4, 0.0, 'io', 0.2)
    NT['smile'].k(S(7, 'Pretty'), 0.3, 'io', 0.2)
    TT['browtilt'].k(te(6) + 0.6, 0.0, 'io', 0.4); TT['lean'].k(te(6) + 0.6, 0.0, 'io', 0.4)
    # ---- 8 Theo: "Okay. Live bait. Tonight."  the live bait on the hook now, eyes darting, a nervous whisper
    TT['lid'].k(ts(8) - 0.2, 1.05, 'io', 0.2); TT['brows'].k(ts(8) - 0.2, 0.7, 'io', 0.2); TT['smile'].k(ts(8) - 0.2, -0.2, 'io', 0.2)
    TT['eyex'].k(S(8, 'Okay'), -1.0, 'io', 0.1).k(S(8, 'Live'), 1.0, 'io', 0.1).k(S(8, 'bait') + 0.2, -1.0, 'io', 0.1)\
        .k(S(8, 'Tonight') - 0.05, 0.0, 'io', 0.1)
    TT['lean'].k(ts(8), 0.0).k(S(8, 'Tonight'), 8.0, 'io', 0.3)
    TT['bounce'].k(S(8, 'Tonight') - 0.02, 0.0).k(S(8, 'Tonight') + 0.08, -0.03, 'io', 0.08).k(S(8, 'Tonight') + 0.3, 0.0, 'io', 0.2)
    TT['armL'].k(ts(8) - 0.1, REST_L).k(S(8, 'Live') + 0.1, (-80.0, 30.0, -60.0), 'back', 0.2).k(te(8), (-80.0, 30.0, -60.0))\
        .k(T_NIGHT, REST_L, 'io', 0.2)
    RODE.k(ts(8) - 0.1, 50.0, 'io', 0.2)
    SWING.k(ts(8) - 0.1, 4.0, 'io', 0.2)
    # ---- that night: turn to the water, wind up, cast
    tc = T_NIGHT
    TT['eyex'].k(tc, 0.0, 'io', 0.01); TT['lid'].k(tc, 1.0, 'io', 0.01); TT['smile'].k(tc, 0.3, 'io', 0.01)
    TT['ryaw'].k(tc - 0.01, 168.0, 'io', 0.01)
    RODF.k(tc - 0.01, 0.0, 'io', 0.01)
    TT['armR'].k(tc + 0.26, (-150.0, 20.0, -50.0), 'io', 0.24).k(T_REL + 0.04, (-70.0, 10.0, -8.0), 'back', 0.1).k(T_YANK - 0.1, (-62.0, 10.0, -20.0), 'io', 0.5)
    RODE.k(tc, 60.0, 'io', 0.01).k(tc + 0.26, 118.0, 'io', 0.24).k(T_REL + 0.04, 22.0, 'back', 0.1).k(T_YANK - 0.1, 30.0, 'io', 0.6)
    TT['lean'].k(tc + 0.26, -14.0, 'io', 0.2).k(T_REL + 0.04, 16.0, 'back', 0.1).k(T_REL + 0.6, 2.0, 'io', 0.4)
    TT['sq'].k(tc + 0.26, -0.06, 'io', 0.2).k(T_REL + 0.04, 0.1, 'back', 0.1).k(T_REL + 0.4, 0.0, 'io', 0.3)
    # ---- 9 the take: the rod doubles, Theo digs in, gets dragged to the edge and goes in head first
    TT['sq'].k(T_YANK - 0.02, 0.0).k(T_YANK + 0.1, -0.12, 'io', 0.1).k(T_YANK + 0.22, 0.25, 'io', 0.1).k(T_YANK + 0.5, 0.0, 'io', 0.2)
    RODE.k(T_YANK + 0.1, 2.0, 'io', 0.08)
    TT['armR'].k(T_YANK + 0.1, (-88.0, 6.0, -4.0), 'io', 0.08); TT['armL'].k(T_YANK + 0.1, (-88.0, 6.0, -4.0), 'io', 0.08)
    TT['lid'].k(T_YANK + 0.05, 1.25, 'io', 0.05); TT['brows'].k(T_YANK + 0.05, 1.0, 'io', 0.05); TT['smile'].k(T_YANK + 0.05, -0.8, 'io', 0.05)
    TT['lean'].k(T_YANK + 0.1, 26.0, 'io', 0.08).k(T_YANK + 0.35, -18.0, 'back', 0.2).k(T_FALL - 0.1, -12.0, 'io', 0.5)\
        .k(T_FALL + 0.18, 70.0, 'io', 0.26)
    # dragged: small skids toward the edge of the dock, heels dug in
    TT['ry'].k(T_YANK + 0.1, 0.0).k(T_YANK + 0.32, 0.38, 'io', 0.2).k(T_YANK + 0.55, 0.42, 'io', 0.1).k(T_YANK + 0.78, 0.9, 'io', 0.2)\
        .k(T_FALL, 1.25, 'io', 0.2).k(T_FALL + 0.3, 2.4, 'io', 0.3).k(T_SPLASH + 3.0, 2.4)
    TT['bounce'].k(T_YANK + 0.1, 0.0).k(T_YANK + 0.3, -0.08, 'io', 0.1).k(T_FALL, -0.06, 'io', 0.3).k(T_FALL + 0.12, 0.12, 'io', 0.12)\
        .k(T_SPLASH, -0.9, 'io', 0.2).k(T_SPLASH + 0.25, -2.4, 'io', 0.25)
    TT['rx'].k(T_YANK + 0.3, 0.0).k(T_YANK + 0.55, 0.06, 'io', 0.1).k(T_YANK + 0.78, -0.05, 'io', 0.1).k(T_FALL, 0.0, 'io', 0.1)
    # ---- 10 Nils, at night: unmoved; sips, then the advice to the lens
    NT['eyex'].k(T_FALL - 0.3, 0.0).k(T_FALL, 1.0, 'io', 0.15).k(ts(10) - 0.3, 1.0).k(ts(10) - 0.1, 0.0, 'io', 0.2)
    NT['armR'].k(ts(10) - 0.75, NREST_R).k(ts(10) - 0.45, SIP_R, 'io', 0.3).k(ts(10) - 0.15, SIP_R).k(ts(10) + 0.12, NREST_R, 'io', 0.25)
    NT['mug'].k(ts(10) - 0.6, 0.0).k(ts(10) - 0.4, -26.0, 'io', 0.2).k(ts(10) - 0.15, -26.0).k(ts(10) + 0.05, 0.0, 'io', 0.2)
    NT['brows'].k(S(10, 'Live'), 0.6, 'back', 0.2).k(S(10, 'After') - 0.1, 0.2, 'io', 0.3).k(S(10, 'After'), 0.6, 'back', 0.2)\
        .k(S(10, 'anglermind') - 0.1, 0.2, 'io', 0.3).k(S(10, 'anglermind'), 0.7, 'back', 0.2)
    NT['pitch'].k(S(10, 'fish') + 0.05, 7.0, 'io', 0.12).k(S(10, 'fish') + 0.35, 0.0, 'io', 0.2)\
        .k(S(10, 'dark') + 0.05, 7.0, 'io', 0.12).k(S(10, 'dark') + 0.35, 0.0, 'io', 0.2)
    NT['smile'].k(ts(10), 0.4, 'io', 0.3).k(S(10, 'anglermind'), 0.85, 'io', 0.3)
    NT['lid'].k(ts(10), 0.85, 'io', 0.2)
    NT['armR'].k(S(10, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        sock=lambda: SOCK.matrix_world @ Vector((0.04, 0, -0.14)), bait=lambda: BAIT.matrix_world @ Vector((0, 0, BAIT_L * 0.5)),
        rod_tip=lambda: ROD2.matrix_world @ R_TIP, land=lambda: LAND, mug=lambda: MUG_PIV.matrix_world.translation,
        splash=lambda: THEO.root.matrix_world.translation * Vector((1, 1, 0)) + Vector((0, 0.5, -0.3)))


def _hang(obj, tip, t, amp, f=1.15, ph=0.0, yaw=0.0, L=0.42, wig=0.0):
    a = math.radians(amp) * math.sin(2 * math.pi * f * t + ph)
    obj.location = tip + Vector((math.sin(a) * L * math.cos(yaw), math.sin(a) * L * math.sin(yaw), -math.cos(a) * L))
    obj.rotation_euler = (0, -a * 1.6, yaw + 0.5 * math.sin(2 * math.pi * 0.6 * t) + wig)
    obj.scale = (1, 1, 1)


def _hang_bait(tip, t, amp, yaw, L):
    """the live bait hangs nose-up from the hook and never stops wriggling"""
    a = math.radians(amp) * math.sin(2 * math.pi * 1.1 * t)
    hook = tip + Vector((math.sin(a) * L * math.cos(yaw), math.sin(a) * L * math.sin(yaw), -math.cos(a) * L))
    BAIT.location = hook - Vector((0, 0, BAIT_L))
    BAIT.rotation_euler = (0.25 * math.sin(t * 13.0), 0.18 * math.sin(t * 9.0 + 1.0), yaw + 0.6 * math.sin(t * 7.0))
    BAIT.scale = (1, 1, 1)
    return hook


def frame_hook(t):
    yanked = t >= T_YANK
    aim_rod(ROD2, R_WRIST, THEO, fwd_deg=RODF(t), elev_deg=RODE(t), shake=(0.07 * math.sin(55 * t) if yanked else 0.0))
    bpy.context.view_layer.update()
    tip = ROD2.matrix_world @ R_TIP
    hz = THEO.root.rotation_euler.z
    hidden = (1e-4,) * 3
    if t < T_SWAP:
        _hang(SOCK, tip, t, SWING(t), f=0.95, yaw=hz, L=LINEL(t)); BAIT.scale = hidden
        _stretch(LINE, tip, SOCK.location.copy(), 0.0022)
        return
    SOCK.location = SOCK_DOCK; SOCK.rotation_euler = (math.radians(90), 0, math.radians(-30)); SOCK.scale = (1, 1, 1)
    if t < T_REL:
        hook = _hang_bait(tip, t, SWING(t), hz, LINEL(t))
        _stretch(LINE, tip, hook, 0.0022)
    elif t < T_PLOP:
        u = (t - T_REL) / (T_PLOP - T_REL)
        p = tip.lerp(LAND, u); p.z += 4.4 * u * (1 - u)
        BAIT.location = p; BAIT.rotation_euler = (8.0 * u, 3.0 * u, 2.0 * u); BAIT.scale = (1.4, 1.4, 1.4)
        _stretch(LINE, tip, p, 0.0022)
    else:
        BAIT.scale = hidden
        _stretch(LINE, tip, LAND, 0.0022 if not yanked else 0.0045)


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def _sock_cam():
    sc.frame_set(F(0.7)); bpy.context.view_layer.update()
    lp = SOCK.matrix_world @ Vector((0.05, 0, -0.14)); hd = THEO.headc.matrix_world.translation.copy()
    d = (lp - hd); d.z = 0; d.normalize()
    side = Vector((d.y, -d.x, 0))
    return lp + d * 0.62 + side * 0.22 + Vector((0, 0, -0.05)), lp.lerp(hd, 0.5)


def _bait_cam():
    sc.frame_set(F(ts(8) + 0.4)); bpy.context.view_layer.update()
    bp = BAIT.matrix_world @ Vector((0, 0, BAIT_L * 0.5)); hd = THEO.headc.matrix_world.translation.copy()
    d = (bp - hd); d.z = 0; d.normalize(); side = Vector((d.y, -d.x, 0))
    return bp + d * 0.42 + side * -0.16 + Vector((0, 0, -0.08)), bp.lerp(hd, 0.45)


def _end_cam():
    return SOCK_DOCK + Vector((-0.2, -0.42, 0.1)), SOCK_DOCK.lerp(HN0, 0.28)


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'sock_ecu', _sock_cam, None, 46, 4.0, 0.06, None)
    cut(S(1, 'Catfish') - 0.06, 'theo_low', HT0 + Vector((0.42, -1.3, -0.72)), HT0 + Vector((0.06, -0.3, -0.02)), 26, 4.0, 0.06, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 60, t0=ts(2) - 0.14, name='nils_a', creep=0.04)
    cut(ts(3) - 0.08, 'two_a', MID + Vector((-0.2, -2.55, 0.0)), MID + Vector((-0.1, 0.2, -0.3)), 40, 8.0, 0.05, None)
    _cu(HT0, (0.36, -1.3, -0.02), 74, t0=te(5) + 0.1, name='theo_vamp', creep=0.03, push=(S(6, 'VAMPIRE'), 1.3))
    _cu(HN0, (-0.55, -1.45, -0.05), 66, t0=ts(7) - 0.12, name='nils_b', creep=0.05)
    cut(ts(8) - 0.15, 'bait_ecu', _bait_cam, None, 40, 4.0, 0.05, None)
    _cu(HT0, (0.42, -1.4, -0.05), 70, t0=S(8, 'Tonight') - 0.12, name='theo_tonight', creep=0.03, push=(S(8, 'Tonight') + 0.1, 1.2))
    cut(T_NIGHT, 'cast_wide', Vector((-1.45, -1.75, 1.6)), Vector((0.4, 3.0, 1.2)), 32, 8.0, 0.03, None)
    cut(T_YANK - 0.02, 'yank', HT0 + Vector((-2.1, -1.3, -0.5)), HT0 + Vector((0.15, 1.0, -0.65)), 34, 8.0, 0.02, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(10) - 0.85, name='nils_cta', creep=0.05)
    cut(te(10) + 0.05, 'end_sock', _end_cam, None, 32, 4.0, 0.05, None)
