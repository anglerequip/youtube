"""Vampire Catfish: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
which provides K (its helpers), TL (the voice timeline) and A (anchor tracks from the 3D scene)."""
import math, os, random
import skia

W, H = K.W, K.H
EDIT_DIR = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(EDIT_DIR, '..', 'shared2d.py'), encoding='utf-8').read(), globals())
_L = {l['i']: l for l in TL['lines']}
def ts(i): return _L[i]['start']
def te(i): return _L[i]['start'] + _L[i]['dur']
def wt(i, word):
    for w in _L[i]['words']:
        if w['w'].strip('.,?!').lower().startswith(word.lower()): return _L[i]['start'] + w['s']
    return _L[i]['start']

# the same beats as skits/scenes/flathead.py
T_SWAP = wt(7, 'AnglerMind'); T_NIGHT = te(8) + 0.05
T_REL = T_NIGHT + 0.48; T_PLOP = T_REL + 0.72; T_YANK = ts(9) - 0.3
T_FALL = T_YANK + 1.02; T_SPLASH = T_FALL + 0.32
T_SOCK = wt(1, 'SOCK'); T_LOVE = wt(1, 'LOVE'); T_VAMP = wt(6, 'VAMPIRE'); T_TONIGHT = wt(8, 'Tonight')
T_LIVE = wt(4, 'LIVE'); T_GULP = T_LIVE + 0.32; T_ELSE = wt(4, 'Almost'); T_FLAT = wt(4, 'flathead')
T_LOG = wt(5, 'log'); T_DARK = wt(5, 'after'); T_HUNT = wt(5, 'hunts')
CMP = (ts(4) - 0.08, ts(5) + 0.02)
JAM = (ts(5) + 0.02, te(5) + 0.22)
VAMP = (T_VAMP + 0.04, ts(7) - 0.04)
CARD = (wt(7, 'AnglerMind') - 0.1, ts(8) - 0.15)
UW2 = (T_SPLASH + 0.1, ts(10) - 0.04)
T_URL = wt(10, 'anglermind')
EMPH = {'sock', 'live', 'vampire', 'pulling', 'dark', 'anglermind.com', 'flathead'}


# ------------------------------------------------------------------------------------------------ the fact
def seg_cmp(c, t, u):
    """'Not a flathead. A flathead eats LIVE fish. Almost nothing else.'"""
    uw_bg(c, t)
    # top: the channel cat that ate the sock, still blissed out
    ccx = 460 + 20 * math.sin(t * 1.3); ccy = 560 + 14 * math.sin(t * 1.7)
    sock2d(c, ccx - 290, ccy + 20, 0.55, rot=-30 + 6 * math.sin(t * 3))
    catfish(c, ccx, ccy, 0.62, t, lid=1.0, hearts=1.0, wag=0.6, rot=-4)
    K.label(c, 'CHANNEL CAT', ccx + 20, ccy - 170, u, size=46, bg=K.TEAL, rot=-3)
    # bottom: the flathead slides in at 'flathead'
    xin = K.lerp(W + 560, W * 0.56, K.ease_out((t - T_FLAT + 0.1) / 0.6))
    gulp = K.pulse(t, T_GULP, 0.06, 0.3); mo = K.clamp(1.0 - abs(t - T_GULP + 0.06) / 0.16)
    turn = K.smooth((t - T_ELSE - 0.15) / 0.3)
    fy = 1180 + 14 * math.sin(t * 1.5)
    catfish(c, xin, fy, 1.15 * (1 + 0.12 * gulp), t, kind='flathead', lid=0.75, mouth=mo, wag=1.0 + 1.2 * turn,
            rot=-2 + 3 * math.sin(t * 1.1) - 10 * turn, flip=False, squash=-0.06 * gulp)
    if t > T_FLAT: K.label(c, 'FLATHEAD', xin - 20, fy - 250, t - T_FLAT, size=60, rot=4)
    # a live minnow darts in and is gone
    if T_LIVE - 0.5 < t < T_GULP:
        v = K.ease_in((t - T_LIVE + 0.5) / 0.55)
        minnow(c, K.lerp(-120, xin - 1.15 * 330, v), K.lerp(1000, fy + 30, v), 1.3, t)
    K.burst(c, xin - 380, fy + 30, t - T_GULP, r=300, n=12, col=0xFFE9FBFF, dur=0.3)
    if 0 <= t - T_GULP < 0.5: K.label(c, 'GULP', xin - 330, fy - 120, t - T_GULP, size=96, rot=-8)
    # 'almost nothing else': a sock, a hot dog and a cheese cube sink past, refused
    if t > T_ELSE - 0.1:
        for k, (kind, x0) in enumerate((('sock', 250), ('dog', 470), ('cheese', 690))):
            tk = T_ELSE - 0.1 + 0.18 * k
            if t < tk: continue
            yy = K.lerp(-120, 760 + 30 * k, K.ease_out((t - tk) / 0.7)) + 10 * math.sin(t * 3 + k)
            if kind == 'sock': sock2d(c, x0, yy, 0.5, rot=20 * math.sin(t * 2 + k))
            elif kind == 'dog':
                c.drawRoundRect(skia.Rect.MakeXYWH(x0 - 80, yy - 24, 160, 48), 24, 24, K.stroke(K.INK, 8)); c.drawRoundRect(skia.Rect.MakeXYWH(x0 - 80, yy - 24, 160, 48), 24, 24, K.fill(0xFFE07A4A))
                c.drawRoundRect(skia.Rect.MakeXYWH(x0 - 92, yy - 6, 184, 34), 17, 17, K.fill(0xFFE9C27A))
            else:
                p = skia.Path(); p.moveTo(x0 - 50, yy + 40); p.lineTo(x0 + 50, yy + 40); p.lineTo(x0, yy - 50); p.close()
                c.drawPath(p, K.stroke(K.INK, 8)); c.drawPath(p, K.fill(0xFFF2C94C))
            xa = K.back((t - tk - 0.45) / 0.18)
            if xa > 0:                                               # a red X on each
                c.save(); c.translate(x0, yy); c.scale(xa, xa)
                for sd in (-1, 1): c.drawLine(-50 * sd, -50, 50 * sd, 50, K.stroke(K.INK, 26)); c.drawLine(-50 * sd, -50, 50 * sd, 50, K.stroke(0xFFD8442C, 14))
                c.restore()
        if t > T_ELSE + 0.5: K.label(c, 'NOPE', W * 0.5, 1700, t - T_ELSE - 0.5, size=80, rot=6)


def logs(c, t, a=1.0):
    """a log jam in the middle of the frame, drawn in front of whatever hides inside"""
    R = random.Random(7)
    for k in range(7):
        x0 = 140 + R.uniform(-60, 60) + k * 120; y0 = 980 + R.uniform(-160, 160); ang = R.uniform(-35, 35); L = R.uniform(420, 620)
        c.save(); c.translate(x0, y0); c.rotate(ang)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-L / 2, -38, L, 76), 38, 38)
        c.drawRRect(r, K.stroke(K.INK, 10, a)); c.drawRRect(r, K.fill(0xFF5B4128 if k % 2 else 0xFF6E4E2E, a))
        c.drawOval(skia.Rect.MakeXYWH(L / 2 - 30, -34, 56, 68), K.fill(0xFFC9A46C, a)); c.drawOval(skia.Rect.MakeXYWH(L / 2 - 18, -18, 30, 36), K.stroke(0xFF8A6A3C, 5, a))
        c.restore()


def seg_jam(c, t, u):
    """'It hides in a log jam all day... and hunts after dark.'"""
    dark = K.smooth((t - T_DARK + 0.2) / 0.5)
    uw_bg(c, t)
    if dark > 0: c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFF0A1530, 0.62 * dark))
    # the sun at the top, then the moon
    sx, sy = W * 0.78, 300 - 120 * dark
    c.drawCircle(sx, sy, 90, K.fill(0xFFFFE27A, 1 - dark)); c.drawCircle(sx, sy, 140, K.fill(0xFFFFE27A, 0.25 * (1 - dark), MaskFilter=K.blur(30)))
    my = K.lerp(-120, 300, K.ease_out((t - T_DARK) / 0.5))
    if dark > 0:
        c.drawCircle(W * 0.22, my, 160, K.fill(0xFFE9F0FF, 0.22 * dark, MaskFilter=K.blur(40))); c.drawCircle(W * 0.22, my, 80, K.fill(0xFFF4F1DE, dark))
    out = K.smooth((t - T_HUNT - 0.05) / 1.5)
    fx = K.lerp(W * 0.52, W * 0.42, out); fy = K.lerp(1000, 1330, out) + 30 * math.sin(t * 1.2)
    if out < 0.35: catfish(c, fx, fy, 0.95, t, kind='flathead', asleep=t < T_DARK, lid=1.0, glow=dark, wag=0.2 + 2.0 * out, rot=out * 6)
    logs(c, t)
    if out >= 0.35: catfish(c, fx, fy, 0.95, t, kind='flathead', lid=1.0, glow=dark, wag=0.2 + 2.0 * out, rot=-6 + 4 * math.sin(t * 2))
    if t < T_DARK:
        for k in range(3):
            ph = (t * 0.6 + k * 0.33) % 1.0
            K.text(c, 'z', W * 0.6 + 60 * ph, 760 - 190 * ph, 50 + 44 * ph, K.WHITE, a=math.sin(math.pi * ph), outline=K.INK, ow=10)
        if t > T_LOG: K.label(c, 'ALL DAY', W * 0.5, 560, t - T_LOG, size=70, rot=-4)
    else:
        if dark > 0.5 and out < 0.2:
            for sd in (-1, 1): K.star4(c, fx - 0.95 * 232 + 20 * sd, fy - 38 - 20, 26 * K.pulse(t, T_DARK + 0.3, 0.05, 0.5), rot=30)
        K.label(c, 'AFTER DARK', W * 0.5, 560, t - T_DARK, size=70, bg=K.TEAL, rot=4)


def seg_vamp(c, t, u):
    """one flash of what Theo is picturing: a flathead in a cape, fangs out, against the moon"""
    night_bg(c, t)
    c.drawCircle(W / 2, 760, 330, K.fill(0xFFF4F1DE)); c.drawCircle(W / 2, 760, 420, K.fill(0xFFE9F0FF, 0.18, MaskFilter=K.blur(50)))
    for k in range(3):                                             # bats
        bx = (k * 330 + t * 260) % (W + 200) - 100; by = 300 + 90 * k + 30 * math.sin(t * 8 + k)
        fl = 26 * math.sin(t * 22 + k)
        p = skia.Path(); p.moveTo(bx, by); p.quadTo(bx - 40, by - 30 - fl, bx - 80, by + fl * 0.3); p.quadTo(bx - 40, by - 4, bx, by + 10)
        p.quadTo(bx + 40, by - 4, bx + 80, by + fl * 0.3); p.quadTo(bx + 40, by - 30 - fl, bx, by); c.drawPath(p, K.fill(0xFF1A1424))
    k_ = 1.0 + 0.08 * K.ease_out(u / 0.5) + 0.12 * K.pulse(u, 0.0, 0.01, 0.2)
    c.save(); c.translate(W / 2, 1000); c.scale(k_, k_)
    catfish(c, 0, 0, 1.05, t, kind='flathead', lid=1.0, glow=1.0, cape=K.back(u / 0.25), wag=0.8, rot=-6 + 3 * math.sin(t * 3), mouth=0.5)
    for sd in (0, 1):                                              # fangs
        fx_ = -1.05 * (290 - 40 * sd); fy_ = 1.05 * 46
        p = skia.Path(); p.moveTo(fx_ - 12, fy_); p.lineTo(fx_ + 12, fy_); p.lineTo(fx_, fy_ + 40); p.close()
        c.drawPath(p, K.stroke(K.INK, 6)); c.drawPath(p, K.fill(K.WHITE))
    c.restore()
    K.burst(c, W / 2, 1000, u, r=640, n=16, col=0xFFE9F0FF, dur=0.3)


def seg_card(c, t, u):
    """the real flathead page: bait, where, when, marked as Nils reads them"""
    site_card(c, t, u, CARD[1] - CARD[0], 'flathead.png', 880, 1720, 'anglermind.com/guides/flathead-catfish-fishing',
              marks=[(wt(7, 'live'), (162, 1098, 585, 54)), (wt(7, 'heavy'), (162, 1325, 397, 54)), (wt(7, 'after'), (162, 1551, 486, 54))],
              focus=[(wt(7, 'live'), 1125, 1.25), (wt(7, 'heavy'), 1352, 1.25), (wt(7, 'after'), 1578, 1.25)])


def seg_uw2(c, t, u):
    """under the water, at night: the flathead tows Theo away by his own rod"""
    uw_bg(c, t, dark=0.5)
    sp = K.ease_in(u / 1.3)
    fx = K.lerp(W * 0.5, -500, sp); fy = 760 + 40 * math.sin(t * 3)
    catfish(c, fx, fy, 0.9, t, kind='flathead', lid=1.0, glow=1.0, wag=2.6, rot=-4)
    tx = fx + 520; ty = fy + 330 + 30 * math.sin(t * 5)
    c.drawLine(fx - 0.9 * 300, fy + 20, tx - 60, ty - 70, K.stroke(0xFFE8F4F0, 4, 0.9))
    c.save(); c.translate(tx - 60, ty - 70); c.rotate(-28)
    c.drawLine(0, 0, 220, 0, K.stroke(K.INK, 16)); c.drawLine(0, 0, 220, 0, K.stroke(0xFF24302A, 9)); c.restore()
    theo2d(c, tx + 80, ty, 0.95, t, rot=-70 + 10 * math.sin(t * 9))
    R = random.Random(3)
    for k in range(18):
        ph = (t * R.uniform(0.8, 1.4) + R.random()) % 1.0
        K.bubble(c, tx + 80 + R.uniform(-120, 120), ty - 200 - 700 * ph, R.uniform(8, 22), a=1 - ph)
    K.trail(c, [(fx + 300 + 60 * k, fy + 10 * math.sin(k)) for k in range(6)], w0=40, a=0.4)


SEGS = [(CMP[0], CMP[1], seg_cmp), (JAM[0], JAM[1], seg_jam), (VAMP[0], VAMP[1], seg_vamp), (CARD[0], CARD[1], seg_card), (UW2[0], UW2[1], seg_uw2)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.86
    if CMP[0] <= t < JAM[1]: return 0.80
    if VAMP[0] <= t < VAMP[1]: return 0.82
    if t >= T_URL - 0.05: return None
    if T_YANK <= t < UW2[1]: return 0.2
    return 0.70


HITS = [(T_SOCK, 0.10, 10), (T_LOVE, 0.06, 6), (T_FLAT, 0.05, 0), (T_GULP, 0.12, 14), (T_DARK, 0.06, 0), (T_VAMP, 0.14, 14),
        (T_TONIGHT, 0.06, 4), (T_NIGHT, 0.05, 0), (T_REL, 0.05, 8), (T_YANK + 0.1, 0.12, 18), (T_SPLASH, 0.12, 18), (te(10) + 0.3, 0.06, 0)]


def cam(t):
    in2d, out = hits_cam(t, SEGS, HITS)
    if not in2d and A.shot(t)[1] == 'yank':                         # punch in on Theo, follow him to the edge
        fx, fy, s = A('theo_feet', min(t, T_SPLASH)); out.update(zoom=out['zoom'] * 1.55, cx=fx, cy=fy - 4 * s)
    return out


def night(t):
    return t >= T_NIGHT and not any(a <= t < b for a, b, _ in SEGS)


# ------------------------------------------------------------------------------------------------ effects on the 3D shots
def world(c, t, A):
    start, name = A.shot(t)
    if name in ('sock_ecu', 'theo_low', 'two_a') and t < T_SWAP:
        x, y, s = A('sock', t)
        K.stink(c, x, y - 0.8 * s, t, s=s / 55.0); K.flies(c, x, y, t, s=s / 60.0)
        K.burst(c, x, y, t - T_SOCK, r=3.6 * s, n=12, col=0xFFE9F5B8, dur=0.3)
        if name == 'theo_low': K.focus_lines(c, t, x, y, a=0.7 * K.pulse(t, T_LOVE, 0.04, 0.5), inner=5.0 * s)
    if name == 'theo_vamp':
        hx, hy, s = A('theo_head', t)
        for k, tq in enumerate((wt(6, 'he') + 0.1, wt(6, 'a') + 0.15)):
            if tq < t < T_VAMP: K.text(c, '?', hx + (2.4 + 0.9 * k) * s, hy - (1.9 + 0.5 * k) * s, 1.4 * s * K.back((t - tq) / 0.14), K.CREAM, outline=K.INK, ow=14)
    if name == 'bait_ecu':
        x, y, s = A('bait', t)
        for k in range(3):
            a_ = t * 9 + k * 2.1
            c.drawLine(x + math.cos(a_) * 2.2 * s, y + math.sin(a_) * 1.2 * s, x + math.cos(a_) * 3.0 * s, y + math.sin(a_) * 1.6 * s, K.stroke(K.WHITE, 0.25 * s, 0.8))
    if name == 'theo_tonight':
        hx, hy, s = A('theo_head', t)
        d = K.ease_in((t - T_TONIGHT) / 0.6)                        # one bead of sweat rolls down
        c.drawCircle(hx + 1.6 * s, hy - 1.2 * s + 1.4 * s * d, 0.32 * s, K.fill(0xFFBFE8FF)); c.drawCircle(hx + 1.6 * s, hy - 1.2 * s + 1.4 * s * d, 0.32 * s, K.stroke(K.INK, 0.08 * s))
        K.focus_lines(c, t, hx, hy, a=0.6 * K.pulse(t, T_TONIGHT, 0.04, 0.5), inner=5.0 * s)
    if night(t):
        night_grade(c, t, 1.0, moon=(170, 300) if name != 'nils_cta' else (880, 260))
        if name == 'cast_wide':
            if T_REL < t < T_PLOP:
                K.trail(c, [A('bait', t - k / 60.0)[:2] for k in range(0, 9)], w0=18, a=0.8)
            lx, ly, ls = A('land', t); K.splash(c, lx, ly, t - T_PLOP, s=max(0.5, ls / 14.0))
            if t - T_NIGHT < 1.1: K.label(c, 'THAT NIGHT', W / 2, 330, t - T_NIGHT, size=74, bg=K.TEAL, rot=-3)
        if name == 'yank':
            fx, fy, s = A('theo_feet', min(t, T_SPLASH))
            K.burst(c, fx, fy - 4 * s, t - (T_YANK + 0.1), r=5.0 * s, n=12, dur=0.3)
            if T_YANK < t < T_FALL: K.focus_lines(c, t, fx, fy - 4 * s, a=0.7, inner=8 * s)
            sx, sy, ss = A('splash', T_SPLASH); K.splash(c, sx, sy, t - T_SPLASH, s=max(0.8, ss / 10.0), n=18)
        if name == 'nils_cta':
            hx, hy, s = A('nils_head', t); lantern_glow(c, hx - 3.5 * s, hy + 3 * s, 6 * s)
        if name == 'end_sock':
            x, y, s = A('sock', t); K.flies(c, x, y - 0.4 * s, t, s=s / 50.0)


def screen(c, t, A):
    K.flash(c, 0.45 * K.pulse(t, T_SOCK, 0.02, 0.14)); K.flash(c, 0.5 * K.pulse(t, T_VAMP, 0.02, 0.14), 0xFFE9F0FF)
    K.flash(c, 0.5 * K.pulse(t, T_SPLASH, 0.02, 0.16)); K.flash(c, 0.3 * K.pulse(t, te(10) + 0.3, 0.02, 0.3))
    url_pill(c, t, T_URL)


# ------------------------------------------------------------------------------------------------ sound cues (skits/v2/mix2.py)
def sound():
    ev = [
        (0.0, 'flies_a', -12, dict(dur=T_SOCK + 0.6, fade=0.2)), (T_SOCK - 0.02, 'impact_a', -8, dict(dur=1.0)), (T_SOCK, 'sparkle_b', -8, {}),
        (T_LOVE, 'boing_a', -12, {}),
        (ts(2) - 0.2, 'whoosh_a', -14, {}),
        (wt(3, 'is') + 0.45, 'slurp_b', -5, dict(norm=True)),
        (CMP[0] - 0.06, 'whoosh_a', -9, {}), (CMP[0], 'underwater_b', -15, dict(dur=JAM[1] - CMP[0], fade=0.25)),
        (T_FLAT - 0.1, 'whoosh_b', -10, {}), (T_GULP - 0.05, 'chomp_b', -3, {}), (T_GULP, 'bubble_a', -8, {}),
        (T_ELSE, 'boing_b', -12, dict(dur=0.6)), (T_ELSE + 0.45, 'scratch_a', -10, {}),
        (JAM[0] - 0.04, 'whoosh_b', -11, {}), (T_DARK - 0.1, 'sting_a', -8, {}), (T_DARK, 'crickets_a', -16, dict(dur=JAM[1] - T_DARK, fade=0.2)),
        (T_HUNT + 0.1, 'whoosh_a', -9, {}),
        (T_VAMP - 0.03, 'sting_b', -5, {}), (VAMP[0], 'impact_b', -8, dict(dur=1.0)),
        (CARD[0], 'card_a', -4, dict(norm=True)), (wt(7, 'live') - 0.1, 'marimba_a', -11, dict(dur=1.4)), (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (ts(8) - 0.15, 'bubble_b', -12, dict(rate=1.4)), (T_TONIGHT, 'sting_a', -12, {}),
        (T_NIGHT, 'crickets_b', -14, dict(dur=TL['total'] - T_NIGHT, fade=0.3)),
        (T_NIGHT + 0.25, 'cast_b', -4, dict(norm=True)), (T_PLOP, 'plop_a', -3, dict(norm=True)),
        (T_YANK - 0.05, 'drag_a', -3, dict(norm=True, dur=2.2, fade=0.4)), (T_YANK + 0.1, 'thump_a', -5, {}),
        (T_FALL, 'whoosh_b', -6, {}), (T_SPLASH - 0.02, 'splash_a', -1, dict(norm=True)),
        (UW2[0], 'underwater_a', -12, dict(dur=UW2[1] - UW2[0], fade=0.2)), (UW2[0] + 0.1, 'bubble_a', -8, {}),
        (ts(10) - 0.5, 'slurp_a', -6, dict(norm=True)),
        (T_URL, 'marimba_b', -9, {}), (te(10) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, CMP[0], 'lake_a', -21), (JAM[1], CARD[0], 'lake_a', -21), (CARD[1], T_NIGHT, 'lake_a', -21)]
    music = dict(fx_gain=4.0, stops=[(T_VAMP - 0.25, VAMP[1]), (T_TONIGHT - 0.2, T_NIGHT + 0.1), (T_YANK - 0.2, UW2[1])], duck=-8,
                 voice_gain=[(ts(8) - 0.05, te(8), 5.0)])
    return ev, amb, music
