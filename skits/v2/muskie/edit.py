"""Ten Thousand Casts: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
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

# the same beats as skits/scenes/muskie.py
CASTS = [(0.12, 0.62, 1.45), (te(3) - 0.1, te(3) + 0.35, te(3) + 1.15)]
T_F80 = te(7) - 0.05; T_POP = ts(8) - 0.32
T_TEN = wt(2, 'ten'); T_ONE = wt(3, 'ONE'); T_FOL = wt(4, 'follow'); T_BOAT = wt(4, 'boat'); T_STRIKE = wt(4, 'strike')
T_FIG = wt(6, 'figure'); T_EVERY = wt(6, 'Every'); T_URL = wt(9, 'anglermind')
FOLLOW = (T_FOL - 0.12, te(4) + 0.12)
CARD = (ts(6) - 0.02, te(6) + 0.15)
EMPH = {'ten', 'one', 'follow', 'boat', 'strike', 'figure-eight', 'every', 'followed', 'anglermind.com'}


def musky2d(c, x, y, s, t, flip=False, rot=0.0, mouth=0.0, eye=1.0):
    """our own muskie, head to the left: long, light olive with dark bars, a duck-bill jaw and the fins set far back"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s)
    wag = 14 * math.sin(t * 6)
    body = skia.Path(); body.moveTo(-330, 0); body.cubicTo(-300, -70, 150, -90, 300, -30); body.lineTo(330, wag * 0.3)
    body.lineTo(300, 30); body.cubicTo(150, 85, -300, 70, -330, 0); body.close()
    tail = skia.Path(); tail.moveTo(310, 0); tail.lineTo(420, -90 + wag); tail.quadTo(390, 0, 420, 90 + wag); tail.close()
    dors = skia.Path(); dors.moveTo(150, -62); dors.lineTo(220, -130); dors.lineTo(270, -40); dors.close()
    anal = skia.Path(); anal.moveTo(150, 60); anal.lineTo(220, 125); anal.lineTo(270, 36); anal.close()
    for p_ in (tail, dors, anal):
        c.drawPath(p_, K.stroke(K.INK, 10)); c.drawPath(p_, K.fill(0xFF9A6A3A))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(0xFFDCD8B0))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(-340, -100, 700, 70), K.fill(0xFF8E9864))
    for k in range(9):                                            # the dark bars
        bx = -180 + 52 * k
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, -80, 20, 150), 10, 10, K.fill(0xFF3F4A2C, 0.85))
    c.restore()
    jaw = skia.Path(); jaw.moveTo(-330, 4); jaw.lineTo(-250, 10 + 30 * mouth); jaw.lineTo(-200, 14); c.drawPath(jaw, K.stroke(K.INK, 7))
    for k in range(6):
        c.drawLine(-320 + 18 * k, 4, -316 + 18 * k, 14 + 22 * mouth, K.stroke(K.WHITE, 4))
    ex, ey = -240, -26
    c.drawCircle(ex, ey, 26, K.fill(K.INK)); c.drawCircle(ex, ey, 20, K.fill(0xFFF4F1DE))
    c.drawCircle(ex - 6 * eye, ey + 2, 10, K.fill(K.INK)); c.drawCircle(ex - 9, ey - 3, 3, K.fill(K.WHITE))
    c.restore()


def lure2d(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = skia.Path(); b.addOval(skia.Rect.MakeXYWH(-60, -18, 120, 36))
    c.drawPath(b, K.stroke(K.INK, 8)); c.drawPath(b, K.fill(0xFFF2C94C))
    for k in range(5):
        a = 0.4 * math.sin(t * 10 + k)
        c.drawLine(55, 0, 120 + 10 * k, -30 + 15 * k + 12 * a, K.stroke(0xFFD9573A, 9))
    c.drawCircle(-40, -4, 6, K.fill(K.INK))
    c.restore()


def tally(c, x, y, word, n, col, t0, t):
    K.text(c, word, x, y, 58, K.CREAM, outline=K.INK, ow=10, align='l')
    for k in range(n):
        u = K.back((t - t0 - 0.12 * k) / 0.14)
        if u <= 0: continue
        bx = x + 330 + 34 * k + (20 if k >= 5 else 0)
        c.drawLine(bx, y - 52 * u, bx, y + 6, K.stroke(K.INK, 16)); c.drawLine(bx, y - 52 * u, bx, y + 6, K.stroke(col, 9))


def seg_follow(c, t, u):
    """'And they follow lures to the boat far more often than they strike.'"""
    uw_bg(c, t)
    hull = skia.Path(); hull.moveTo(-40, 160); hull.lineTo(380, 160); hull.quadTo(330, 330, 120, 360); hull.lineTo(-40, 360); hull.close()
    c.drawPath(hull, K.fill(0xFFF0EDE4)); c.drawPath(hull, K.stroke(K.INK, 12))
    c.drawRect(skia.Rect.MakeXYWH(-40, 140, W + 80, 24), K.fill(0xFFBFE6F5, 0.6))
    v = K.span(t, FOLLOW[0], T_BOAT + 0.1)
    lx = K.lerp(W + 150, 360, K.smooth(v)); ly = K.lerp(1050, 430, K.smooth(v)) + 10 * math.sin(t * 7)
    c.drawLine(lx - 60, ly, 330, 170, K.stroke(0xFFE8F4F0, 3, 0.8))
    lure2d(c, lx, ly, 1.3, t)
    turn = K.smooth((t - T_BOAT - 0.15) / 0.5)
    mx = lx + 400 + 140 * turn; my = ly + 40 + 200 * turn
    musky2d(c, mx, my, 0.95, t, flip=turn > 0.5, rot=-12 * (1 - turn) + 20 * turn, mouth=0.0)
    if T_BOAT <= t < T_BOAT + 1.0:
        K.label(c, 'AT THE BOAT', 560, 300, t - T_BOAT, size=60, rot=-4)
    if t > T_FOL:
        c.drawRoundRect(skia.Rect.MakeXYWH(90, 1360, 900, 280), 26, 26, K.fill(K.CREAM, 0.94)); c.drawRoundRect(skia.Rect.MakeXYWH(90, 1360, 900, 280), 26, 26, K.stroke(K.INK, 8))
        tally(c, 140, 1470, 'FOLLOWS', 9, K.TEAL, T_FOL + 0.2, t)
        if t > T_STRIKE - 0.1: tally(c, 140, 1590, 'STRIKES', 1, K.RUST, T_STRIKE, t)


def seg_card(c, t, u):
    site_card(c, t, u, CARD[1] - CARD[0], 'muskie.png', 640, 1480, 'anglermind.com/guides/muskellunge-fishing',
              marks=[(T_FIG, (162, 1098, 506, 54)), (T_EVERY, (162, 1037, 284, 42))],
              focus=[(T_FIG, 1110, 1.3)])
    if t > T_EVERY + 0.15: K.label(c, 'EVERY CAST', W * 0.62, 470, t - T_EVERY - 0.15, size=66, bg=K.TEAL, rot=5)


SEGS = [(FOLLOW[0], FOLLOW[1], seg_follow), (CARD[0], CARD[1], seg_card)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.86
    if FOLLOW[0] <= t < FOLLOW[1]: return 0.58
    if t >= T_URL - 0.05: return None
    return 0.70


HITS = [(CASTS[0][1], 0.08, 6), (T_TEN, 0.06, 0), (T_ONE, 0.12, 10), (CASTS[1][1], 0.06, 0), (wt(5, 'do'), 0.05, 0),
        (wt(7, 'Got'), 0.06, 0), (T_POP, 0.16, 16), (wt(9, 'Every'), 0.05, 0), (te(9) + 0.3, 0.06, 0)]


def cam(t):
    in2d, out = hits_cam(t, SEGS, HITS)
    return out


def counter(c, t, n, t0, y=230):
    s = f'CAST #{n:,}'
    K.pill(c, W / 2, y, K.text_w(s, 64) + 70, 104, K.CREAM, outline=K.INK, ow=8)
    K.text(c, s, W / 2, y + 22, 64 * (1 + 0.15 * K.pulse(t, t0, 0.03, 0.2)), K.INK)


def world(c, t, A):
    start, name = A.shot(t)
    if name in ('theo_cast', 'cast_out'):
        words = [ts(1) + w['s'] for w in _L[1]['words']]
        k = sum(1 for wt_ in words if t >= wt_)
        counter(c, t, 9990 + min(9, k + (1 if t > te(1) - 0.3 else 0)), max([w for w in words if t >= w] or [0.0]))
        if name == 'cast_out':
            x, y, s = A('lure', t)
            if CASTS[0][1] < t < CASTS[0][2]: K.trail(c, [(x + 40 * k_, y + 14 * k_) for k_ in range(4)], w0=10, a=0.6)
            if t > CASTS[0][2]: K.splash(c, x, y, (t - CASTS[0][2]) / 0.6, s=0.6)
    if name == 'theo_one':
        hx, hy, s = A('theo_head', t)
        counter(c, t, 9999, T_ONE, y=230)
        K.focus_lines(c, t, hx, hy, a=0.8 * K.pulse(t, T_ONE, 0.04, 0.5), inner=5.0 * s)
        if t > T_ONE: K.sparkles(c, hx, hy - 2.5 * s, t, spread=3.5 * s, n=6, a=K.clamp((t - T_ONE) / 0.2))
    if name == 'cast_two':
        counter(c, t, 9999, CASTS[1][1])
        x, y, s = A('lure', t)
        if t > CASTS[1][2]: K.splash(c, x, y, (t - CASTS[1][2]) / 0.6, s=0.6)
    if name == 'theo_q':
        hx, hy, s = A('theo_head', t)
        if t > wt(5, 'do'): K.text(c, '?', hx + 2.6 * s, hy - 2.2 * s, 1.6 * s * K.back((t - wt(5, 'do')) / 0.14), K.CREAM, outline=K.INK, ow=14)
    if name in ('f8', 'end_f8'):
        x, y, s = A('lure', t)
        if name == 'f8' and T_F80 + 0.2 < t < T_POP + 0.1:          # the figure-eight drawn on the water
            pts = []
            for k in range(24):
                a = (t - k * 0.03) * 5.2
                pts.append((x + 1.2 * s * (math.sin(a) - math.sin(t * 5.2)), y + 0.35 * s * (math.sin(2 * a) - math.sin(2 * t * 5.2))))
            K.trail(c, pts, w0=0.25 * s, a=0.7)
            K.label(c, 'FIGURE-EIGHT', W * 0.5, 260, t - T_F80 - 0.2, size=60, bg=K.TEAL, rot=-3)
        if name == 'f8' and t >= T_POP:
            mx, my, ms = A('musky', t)
            K.splash(c, mx, my, (t - T_POP) / 0.7, s=1.4)
            hx, hy, hs = A('theo_head', t)
            K.focus_lines(c, t, mx, my, a=0.9 * K.pulse(t, T_POP, 0.03, 0.6), inner=5.0 * hs)
            K.text(c, '!', hx + 2.4 * hs, hy - 2.6 * hs, 2.2 * hs * K.back((t - T_POP) / 0.12), K.CREAM, outline=K.INK, ow=16)
        if name == 'end_f8':
            counter(c, t, 10000, te(9) + 0.05)
    if name == 'nils_cta':
        hx, hy, s = A('nils_head', t)
        K.focus_lines(c, t, hx, hy, a=0.5 * K.pulse(t, wt(9, 'Every'), 0.04, 0.4), inner=5.5 * s)


def screen(c, t, A):
    K.flash(c, 0.45 * K.pulse(t, T_POP, 0.02, 0.16))
    K.flash(c, 0.3 * K.pulse(t, te(9) + 0.3, 0.02, 0.3))
    url_pill(c, t, T_URL)


def sound():
    ev = [
        (CASTS[0][1] - 0.05, 'cast_a', -6, {}), (CASTS[0][2], 'plop_a', -9, {}), (CASTS[0][2] + 0.2, 'skim_a', -15, dict(dur=1.6, fade=0.3)),
        (wt(1, 'ninety') + 0.1, 'sparkle_b', -12, {}),
        (ts(2) - 1.2, 'slurp_b', -6, dict(norm=True)), (T_TEN, 'thump_a', -9, {}),
        (T_ONE, 'sting_a', -7, {}), (CASTS[1][1] - 0.05, 'cast_b', -7, {}), (CASTS[1][2], 'plop_b', -10, {}),
        (FOLLOW[0] - 0.06, 'whoosh_a', -9, {}), (FOLLOW[0], 'underwater_b', -15, dict(dur=FOLLOW[1] - FOLLOW[0], fade=0.25)),
        (T_FOL + 0.2, 'marimba_a', -13, dict(dur=1.2)), (T_BOAT, 'boing_b', -12, {}), (T_STRIKE, 'thump_b', -9, {}),
        (wt(5, 'do'), 'boing_a', -13, {}),
        (CARD[0], 'card_a', -4, dict(norm=True)), (T_FIG - 0.1, 'marimba_b', -11, {}), (T_EVERY, 'sparkle_a', -10, {}), (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (wt(7, 'Got'), 'thump_a', -12, {}), (T_F80 + 0.2, 'skim_b', -12, dict(dur=1.4, fade=0.3)),
        (T_POP - 0.05, 'splash_a', -3, dict(norm=True)), (T_POP, 'sting_b', -5, {}), (T_POP + 0.1, 'impact_a', -9, {}),
        (te(8) + 0.6, 'plop_a', -12, {}),
        (T_URL, 'marimba_b', -9, {}), (te(9) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, FOLLOW[0], 'lake_a', -21), (FOLLOW[1], CARD[0], 'lake_a', -21), (CARD[1], TL['total'], 'lake_a', -21)]
    music = dict(fx_gain=4.0, stops=[(T_POP - 0.4, te(8) + 0.4)], duck=-8)
    return ev, amb, music
