# "Looking Up": two hours jigging the bottom and nothing. Nils explains that a crappie's eyes sit high on its head and it
# feeds upward, so a jig below one is ignored all day: present above them, never below (the AnglerMind crappie guide).
# Theo lies down in the boat to see the world as a crappie does. v2 standard (docs/styles/SKETCH_V2.md).
MOOD = dict(set='boat', fx=True, mug=True, v2=True, sky='#8fd0f5', sky_emit=1.0, shadow=(0.76, 0.74, 0.88), water='#2fa6dc')
THEO_ITEM = None
EXTRA_ANIM = []
ANCHORS = {}


def dress():
    pass


def _stretch(o, a, b, r):
    v = b - a
    if v.length < 1e-4:
        o.scale = (1e-4,) * 3; return
    o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (r, r, v.length)


def act():
    global ROD2, R_WRIST, R_TIP, LINE, RODE, RODF, JIG, T_LIE0, T_LIE1
    exec(open(os.path.join(HERE, 'skit_fish.py'), encoding='utf-8').read(), globals())
    ROD2, R_WRIST, R_TIP = make_rod('trod', 1.25, '#24302a', TSKIN, FX_INK)
    LINE = _unit_cyl('fishline', FX_INK, seg=6)
    EXTRA_ANIM.extend([ROD2, LINE])
    RODE, RODF, JIG = Track(-28.0), Track(20.0), Track(0.0)
    T_LIE0 = ts(8) - 0.55; T_LIE1 = T_LIE0 + 0.5                 # Theo lies back in the bottom of the boat
    S = lambda i, w: wt(i, w)
    REST_L = (-6.0, 9.0, -12.0)
    NREST_R = (-30.0, 14.0, -70.0); SIP_R = (-50.0, -16.0, -130.0)
    # ---- 1 Theo: "Two hours on the BOTTOM and nothing!"  jigging hard straight down, then a slump
    TT['armR'].k(0.0, (-40.0, 14.0, -60.0), 'io', 0.01)
    for k in range(9):                                           # the jig: little twitches of the rod tip
        tk = 0.15 + 0.3 * k
        JIG.k(tk, 1.0, 'io', 0.08).k(tk + 0.15, 0.0, 'io', 0.12)
    RODE.k(S(1, 'BOTTOM') - 0.05, -28.0).k(S(1, 'BOTTOM') + 0.08, -50.0, 'back', 0.12).k(S(1, 'nothing'), -32.0, 'io', 0.3)
    TT['smile'].k(0.0, -0.6, 'io', 0.01); TT['browtilt'].k(0.0, -0.5, 'io', 0.01); TT['brows'].k(0.0, 0.3, 'io', 0.01)
    TT['lean'].k(0.0, 8.0, 'io', 0.01).k(S(1, 'BOTTOM'), 14.0, 'back', 0.15).k(S(1, 'nothing') + 0.2, 4.0, 'io', 0.3)
    TT['armL'].k(0.0, REST_L, 'io', 0.01).k(S(1, 'BOTTOM') - 0.05, REST_L).k(S(1, 'BOTTOM') + 0.1, (-60.0, 20.0, -110.0), 'back', 0.15)\
        .k(S(1, 'nothing') + 0.1, (-100.0, 75.0, -15.0), 'back', 0.2).k(te(1) + 0.4, (-100.0, 75.0, -15.0)).k(te(1) + 0.8, REST_L, 'io', 0.4)
    TT['bounce'].k(S(1, 'BOTTOM') + 0.02, -0.04, 'back', 0.12).k(S(1, 'BOTTOM') + 0.3, 0.0, 'io', 0.2)
    TT['pitch'].k(S(1, 'nothing') + 0.1, -10.0, 'io', 0.25).k(te(1) + 0.4, 0.0, 'io', 0.4)
    # ---- 2 Nils: "Crappie don't live on the bottom."  sip first, then the flat fact
    NT['armR'].k(0.0, NREST_R, 'io', 0.01).k(1.5, NREST_R).k(1.9, SIP_R, 'io', 0.35).k(2.6, SIP_R).k(3.0, NREST_R, 'io', 0.3)
    NT['mug'].k(0.0, 0.0, 'io', 0.01).k(1.85, 0.0).k(2.05, -26.0, 'io', 0.2).k(2.55, -26.0).k(2.85, 0.0, 'io', 0.2)
    NT['lid'].k(0.0, 0.75, 'io', 0.01)
    NT['brows'].k(S(2, 'live'), 0.5, 'back', 0.2).k(te(2) + 0.3, 0.1, 'io', 0.4)
    NT['pitch'].k(S(2, 'bottom') + 0.05, 8.0, 'io', 0.12).k(S(2, 'bottom') + 0.35, 0.0, 'io', 0.2)
    NT['yaw'].k(ts(2) - 0.2, 12.0, 'io', 0.3).k(te(3), 12.0).k(te(3) + 0.4, 0.0, 'io', 0.4)
    # ---- 3 Theo: "Then where?"  arms wide, looking round the lake
    TT['armL'].k(S(3, 'Then'), REST_L).k(S(3, 'where') + 0.08, (-80.0, 85.0, -25.0), 'back', 0.2).k(te(3) + 0.3, (-80.0, 85.0, -25.0)).k(te(3) + 0.7, REST_L, 'io', 0.4)
    TT['yaw'].k(S(3, 'Then'), -20.0, 'io', 0.25).k(S(3, 'where') + 0.1, 22.0, 'io', 0.3).k(te(3) + 0.5, 0.0, 'io', 0.4)
    TT['brows'].k(ts(3) - 0.1, 0.9, 'io', 0.2); TT['browtilt'].k(ts(3) - 0.1, 0.3, 'io', 0.2); TT['smile'].k(ts(3) - 0.1, -0.2, 'io', 0.2)
    RODE.k(ts(3), -20.0, 'io', 0.3)
    # ---- 4/5 the fact, under the cutaways
    NT['lid'].k(ts(4), 0.8, 'io', 0.2)
    # ---- 6 Theo: "So all day... he's been staring at the SKY?"  the gasp, slowly looking up, then at the lens
    TT['lid'].k(ts(6) - 0.1, 1.2, 'io', 0.1); TT['brows'].k(ts(6) - 0.1, 1.0, 'back', 0.15); TT['smile'].k(ts(6) - 0.1, -0.5, 'io', 0.2)
    TT['sq'].k(ts(6) + 0.05, -0.06, 'back', 0.12).k(ts(6) + 0.4, 0.0, 'io', 0.3)
    TT['armL'].k(ts(6) - 0.1, REST_L).k(ts(6) + 0.15, (-110.0, 20.0, -120.0), 'back', 0.2).k(S(6, 'he') + 0.1, (-110.0, 20.0, -120.0)).k(S(6, 'staring'), REST_L, 'io', 0.4)
    TT['pitch'].k(S(6, 'staring') - 0.2, 0.0).k(S(6, 'SKY'), 22.0, 'io', 0.5).k(te(6) + 0.2, 22.0).k(te(6) + 0.6, 0.0, 'io', 0.4)
    TT['eyex'].k(S(6, 'all'), -0.8, 'io', 0.2).k(S(6, 'he'), 0.0, 'io', 0.2)
    # ---- 7 Nils: "AnglerMind says: present above them. Never below."  (card)
    NT['lid'].k(ts(7) - 0.2, 0.9, 'io', 0.2)
    # ---- 8 Theo lies back in the bottom of the boat, arms out like fins, staring up
    TT['smile'].k(T_LIE0, 0.2, 'io', 0.3); TT['brows'].k(T_LIE0, 0.6, 'io', 0.3); TT['browtilt'].k(T_LIE0, 0.0, 'io', 0.3)
    TT['lean'].k(T_LIE0, 0.0, 'io', 0.01).k(T_LIE1, -84.0, 'io', 0.45).k(TL_END(), -84.0)
    TT['bounce'].k(T_LIE0, 0.0, 'io', 0.01).k(T_LIE1, 0.12, 'io', 0.45)
    TT['sq'].k(T_LIE1 + 0.02, 0.0).k(T_LIE1 + 0.12, 0.1, 'back', 0.1).k(T_LIE1 + 0.35, 0.0, 'io', 0.2)
    TT['pitch'].k(T_LIE0, 0.0, 'io', 0.01)
    for k in range(10):                                           # flapping fin-arms
        tk = T_LIE1 + 0.25 + 0.45 * k
        TT['armL'].k(tk, (-10.0, 70.0, -20.0), 'io', 0.2).k(tk + 0.22, (-10.0, 40.0, -20.0), 'io', 0.2)
    TT['eyex'].k(S(8, 'see') - 0.1, -0.6, 'io', 0.2).k(S(8, 'seagull'), 0.8, 'io', 0.4)
    TT['lid'].k(S(8, 'seagull'), 1.2, 'io', 0.1); TT['smile'].k(S(8, 'seagull'), 0.9, 'io', 0.2)
    RODE.k(T_LIE0, -20.0).k(T_LIE1, 70.0, 'io', 0.45)
    # ---- 9 Nils: "Fish ABOVE them, Theo."  looks down at him, deadpan, then to the lens
    NT['pitch'].k(ts(9) - 0.3, -24.0, 'io', 0.3).k(S(9, 'Theo') + 0.4, -24.0).k(S(9, 'anglermind') - 0.1, 0.0, 'io', 0.3)
    NT['yaw'].k(ts(9) - 0.3, 22.0, 'io', 0.3).k(S(9, 'Theo') + 0.4, 22.0).k(S(9, 'anglermind') - 0.1, 0.0, 'io', 0.3)
    NT['brows'].k(S(9, 'ABOVE'), 0.6, 'back', 0.2).k(S(9, 'Theo'), 0.2, 'io', 0.3).k(S(9, 'anglermind'), 0.7, 'back', 0.2)
    NT['smile'].k(S(9, 'anglermind'), 0.85, 'io', 0.3)
    NT['armR'].k(S(9, 'anglermind') + 0.25, (-72.0, 18.0, -62.0), 'back', 0.3)
    ANCHORS.update(
        theo_head=lambda: THEO.headc.matrix_world.translation, nils_head=lambda: NILS.headc.matrix_world.translation,
        theo_feet=lambda: THEO.root.matrix_world.translation, nils_feet=lambda: NILS.root.matrix_world.translation,
        rod_tip=lambda: ROD2.matrix_world @ R_TIP, mug=lambda: MUG_PIV.matrix_world.translation,
        water=lambda: (ROD2.matrix_world @ R_TIP) * Vector((1, 1, 0)) + Vector((0, 0, -0.05)))


def TL_END():
    return lines[max(lines)]['start'] + lines[max(lines)]['dur'] + 2.0


def frame_hook(t):
    aim_rod(ROD2, R_WRIST, THEO, fwd_deg=RODF(t), elev_deg=RODE(t) + 4.0 * JIG(t))
    bpy.context.view_layer.update()
    tip = ROD2.matrix_world @ R_TIP
    if t < T_LIE0:
        _stretch(LINE, tip, Vector((tip.x, tip.y, -0.05)), 0.0022); ROD2.scale = (1, 1, 1)
    else:
        LINE.scale = (1e-4,) * 3
        if t >= T_LIE0 + 0.2:                                     # the rod goes down in the boat while he lies back
            ROD2.scale = (1e-4,) * 3; hide_hand(THEO, 'R', False)


def _cu(head, off, lens, dz=0.15, k=1.3, tgt=(0, 0, -0.18), creep=0.03, push=None, t0=None, name='cu'):
    tg = head + Vector(tgt) + Vector((0, 0, dz)); lo = tg + (Vector(off) - Vector(tgt)) * k
    cut(t0, name, lo, tg, lens, 4.0, creep, push)


def _lie_cam():
    """straight down over Theo's face as he lies in the boat"""
    sc.frame_set(F(T_LIE1 + 0.6)); bpy.context.view_layer.update()
    hd = THEO.headc.matrix_world.translation.copy(); ft = THEO.root.matrix_world.translation.copy()
    mid = hd.lerp(ft, 0.25)
    return mid + Vector((0.05, -0.25, 1.9)), mid


def shots():
    S = lambda i, w: wt(i, w)
    cut(0.0, 'theo_low', HT0 + Vector((0.5, -1.35, -0.7)), HT0 + Vector((0.12, -0.3, -0.3)), 28, 4.0, 0.05, None)
    _cu(HN0, (-0.55, -1.45, -0.05), 60, t0=ts(2) - 0.14, name='nils_a', creep=0.04)
    _cu(HT0, (0.4, -1.35, -0.05), 56, t0=ts(3) - 0.1, name='theo_where', creep=0.03)
    _cu(HT0, (0.36, -1.3, -0.02), 72, t0=te(5) + 0.06, name='theo_sky', creep=0.03, push=(S(6, 'SKY'), 1.25))
    cut(T_LIE0 - 0.05, 'two_lie', MID + Vector((-0.2, -2.7, 0.05)), MID + Vector((-0.1, 0.2, -0.4)), 38, 8.0, 0.04, None)
    cut(ts(8) + 0.9, 'theo_lie', _lie_cam, None, 34, 4.0, 0.04, None)
    _cu(HN0, (-0.5, -1.45, -0.03), 60, t0=ts(9) - 0.12, name='nils_cta', creep=0.05)
    cut(te(9) + 0.05, 'end_lie', _lie_cam, None, 26, 4.0, 0.05, None)
