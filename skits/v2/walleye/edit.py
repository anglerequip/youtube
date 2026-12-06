"""Walleye Chop: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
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

# the same beats as skits/scenes/walleye.py
T_CHOP0 = wt(8, 'OWN') + 0.3
T_SUNNY = wt(1, 'SUNNY'); T_FLAT = wt(1, 'Flat'); T_WORST = wt(2, 'Worst')
T_GATH = wt(4, 'gathers'); T_LOW = wt(4, 'Low'); T_ADV = wt(4, 'advantage')
T_BRIGHT = wt(5, 'Bright'); T_AWAY = wt(5, 'away'); T_SUNG = wt(6, 'SUNGLASSES')
T_CHOP = wt(7, 'chop'); T_NEVER = wt(7, 'Never'); T_URL = wt(9, 'anglermind')
EYE = (ts(4) - 0.08, te(4) + 0.1)
SUN = (ts(5) - 0.02, te(5) + 0.12)
CARD = (wt(7, 'AnglerMind') - 0.1, te(7) + 0.12)
EMPH = {'sunny', 'worst', 'eye', 'light', 'advantage', 'bright', 'sunglasses', 'chop', 'never', 'own', 'anglermind.com'}


def walleye2d(c, x, y, s, t, flip=False, rot=0.0, glow=0.0, squint=0.0, shades=0.0):
    """our own walleye, head to the left: long olive-gold body, spiny front dorsal, white tip on the tail, a big glassy eye"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s)
    wag = 12 * math.sin(t * 5)
    body = skia.Path(); body.moveTo(-300, 10); body.cubicTo(-260, -90, 120, -110, 260, -30); body.lineTo(300, wag * 0.3)
    body.lineTo(260, 34); body.cubicTo(120, 100, -250, 90, -300, 10); body.close()
    tail = skia.Path(); tail.moveTo(280, 0); tail.lineTo(390, -100 + wag); tail.quadTo(360, 0, 390, 100 + wag); tail.close()
    d1 = skia.Path(); d1.moveTo(-120, -80)
    for k in range(6): d1.lineTo(-100 + 32 * k, -175 + 8 * k); d1.lineTo(-86 + 32 * k, -96)
    d1.lineTo(80, -88); d1.close()
    d2 = skia.Path(); d2.moveTo(110, -76); d2.lineTo(170, -140); d2.lineTo(240, -50); d2.close()
    for p_ in (tail, d1, d2):
        c.drawPath(p_, K.stroke(K.INK, 10)); c.drawPath(p_, K.fill(0xFF8C8A4A))
    c.drawPath(skia.Path().moveTo(370, 70 + wag).lineTo(390, 100 + wag).lineTo(355, 80 + wag).close(), K.fill(K.WHITE))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(0xFFE3D9A0))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(-320, -170, 640, 220), K.fill(0xFF9C9452))
    for k in range(6): c.drawRoundRect(skia.Rect.MakeXYWH(-140 + 70 * k, -95, 30, 70), 14, 14, K.fill(0xFF5E5A2C, 0.55))
    c.restore()
    c.drawLine(-300, 12, -230, 24, K.stroke(K.INK, 7))
    ex, ey = -210, -20
    if glow > 0:
        sh = skia.GradientShader.MakeRadial((ex, ey), 140, [0xFFFFF6B0, 0x00FFF6B0], [0.0, 1.0])
        c.drawCircle(ex, ey, 140, skia.Paint(Shader=sh, Alphaf=glow))
    c.drawCircle(ex, ey, 40, K.fill(K.INK)); c.drawCircle(ex, ey, 33, K.fill(0xFFFFF2A0 if glow > 0.3 else 0xFFDCE6E0))
    c.drawCircle(ex - 6, ey + 2, 16, K.fill(K.INK)); c.drawCircle(ex - 12, ey - 6, 6, K.fill(K.WHITE))
    if squint > 0:
        c.drawRect(skia.Rect.MakeXYWH(ex - 40, ey - 40, 80, 40 * squint), K.fill(0xFF9C9452)); c.drawLine(ex - 40, ey - 40 + 40 * squint, ex + 40, ey - 40 + 40 * squint, K.stroke(K.INK, 7))
    if shades > 0:
        c.save(); c.translate(ex - 10, ey - 6); c.scale(shades, shades)
        for dx in (-30, 50):
            c.drawRoundRect(skia.Rect.MakeXYWH(dx - 40, -26, 80, 52), 18, 18, K.fill(0xFF1D1D24)); c.drawRoundRect(skia.Rect.MakeXYWH(dx - 40, -26, 80, 52), 18, 18, K.stroke(K.INK, 6))
            c.drawLine(dx - 20, -12, dx, -18, K.stroke(K.WHITE, 6, 0.7))
        c.drawLine(4, -8, 16, -8, K.stroke(K.INK, 8))
        c.drawLine(-70, -8, -110, -14, K.stroke(K.INK, 7)); c.restore()
    c.restore()


def baitfish(c, x, y, s, t, a=1.0):
    minnow(c, x, y, s, t, a=a)


def murk(c, t, k):
    sh = skia.GradientShader.MakeLinear(points=[(0, 0), (0, H)], colors=[0xFF3E6B60, 0xFF1F3A34, 0xFF0E1E1C], positions=[0.0, 0.5, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    if k > 0: c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFF050A10, 0.55 * k))
    R = random.Random(4)
    for n in range(40):
        x = (R.random() * W + t * 10) % W; y = (R.random() * H - t * 6) % H
        c.drawCircle(x, y, R.uniform(2, 6), K.fill(0xFFB8C8A0, 0.25))
    c.drawRect(skia.Rect.MakeXYWH(0, H * 0.84, W, H * 0.16), K.fill(0xFF101814))
    for k_ in range(5): c.drawOval(skia.Rect.MakeXYWH(-60 + 260 * k_, H * 0.81, 300, 140), K.fill(0xFF3A3C38)); c.drawOval(skia.Rect.MakeXYWH(-60 + 260 * k_, H * 0.81, 300, 140), K.stroke(K.INK, 8))


def seg_eye(c, t, u):
    """'A walleye's eye gathers light. Low light is its advantage.'"""
    dark = K.smooth((t - T_LOW) / 0.5)
    murk(c, t, dark)
    xin = K.lerp(-500, W * 0.56, K.ease_out(u / 0.6)); cx, cy = xin, 900 + 12 * math.sin(t * 1.3)
    sc_ = 1.3 * (1 + 0.1 * K.smooth((t - T_GATH) / 1.2))
    ex, ey = cx - 210 * sc_, cy - 20 * sc_
    if t > T_GATH:                                                  # light rays funnel into the eye
        g = K.clamp((t - T_GATH) / 0.6)
        for k in range(7):
            a = -1.2 + 0.4 * k; L_ = 700 * (1 - g * 0.3)
            x0, y0 = ex + math.cos(a) * L_, ey - 600 + math.sin(a) * 120
            c.drawLine(x0, y0, K.lerp(x0, ex, g), K.lerp(y0, ey, g), K.stroke(0xFFFFF3B0, 14, 0.5 * (1 - dark * 0.5)))
    walleye2d(c, cx, cy, sc_, t, glow=K.clamp((t - T_GATH) / 0.6) * (0.6 + 0.4 * dark))
    if t > T_LOW:                                                   # unaware baitfish drift past in the dark
        for k in range(4):
            bx = (W + 200) - ((t - T_LOW) * 260 + k * 240) % (W + 400); by = 1300 + 60 * math.sin(t * 2 + k)
            baitfish(c, bx, by, 1.1, t + k, a=0.8)
    if t > T_GATH: K.label(c, 'GATHERS LIGHT', W * 0.5, 300, t - T_GATH, size=60, rot=-4)
    if t > T_ADV: K.label(c, 'SEES IN THE DIM', W * 0.5, 430, t - T_ADV, size=58, bg=K.TEAL, rot=3)


def seg_sun(c, t, u):
    """'Bright sun... takes that away.'"""
    murk(c, t, 0.0)
    b = K.smooth((t - T_BRIGHT) / 0.35)
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFFFFF7D6, 0.55 * b))
    sx, sy = W * 0.5, -60
    for k in range(14):                                             # hard sunbeams straight down through flat water
        a = math.radians(70 + 40 * k / 13)
        c.drawLine(sx, sy, sx + math.cos(a) * 2400, sy + math.sin(a) * 2400, K.stroke(0xFFFFFBE0, 46, 0.35 * b))
    c.drawCircle(sx, sy, 170 * (0.6 + 0.4 * b), K.fill(0xFFFFE27A)); c.drawCircle(sx, sy, 170 * (0.6 + 0.4 * b), K.stroke(K.INK, 10))
    hide = K.smooth((t - T_AWAY + 0.1) / 0.6)
    cx = K.lerp(W * 0.55, W * 0.64, hide); cy = K.lerp(880, 1450, hide)
    walleye2d(c, cx, cy, 1.25 * (1 - 0.25 * hide), t, rot=10 * hide, squint=K.clamp((t - T_BRIGHT - 0.1) / 0.25) * 0.85)
    c.drawOval(skia.Rect.MakeXYWH(W * 0.45, H * 0.76, 520, 220), K.fill(0xFF3A3C38)); c.drawOval(skia.Rect.MakeXYWH(W * 0.45, H * 0.76, 520, 220), K.stroke(K.INK, 10))
    if t > T_BRIGHT + 0.2: K.label(c, 'TOO BRIGHT', W * 0.3, 520, t - T_BRIGHT - 0.2, size=70, rot=-5)


def seg_card(c, t, u):
    site_card(c, t, u, CARD[1] - CARD[0], 'walleye.png', 880, 1720, 'anglermind.com/guides/walleye-fishing-cloudy-weather',
              marks=[(T_CHOP, (162, 1101, 542, 54)), (T_NEVER, (162, 1555, 424, 54))],
              focus=[(T_CHOP, 1130, 1.25), (T_NEVER, 1560, 1.25)])


SEGS = [(EYE[0], EYE[1], seg_eye), (SUN[0], SUN[1], seg_sun), (CARD[0], CARD[1], seg_card)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.86
    if EYE[0] <= t < SUN[1]: return 0.62
    if t >= T_URL - 0.05: return None
    return 0.70


HITS = [(T_SUNNY, 0.10, 8), (T_WORST, 0.08, 0), (wt(3, 'Why'), 0.06, 0), (T_GATH, 0.05, 0), (T_BRIGHT, 0.12, 10), (T_SUNG, 0.14, 14),
        (wt(8, 'OWN'), 0.10, 8), (T_CHOP0, 0.06, 0), (te(9) + 0.3, 0.06, 0)]


def cam(t):
    in2d, out = hits_cam(t, SEGS, HITS)
    return out


def sun_corner(c, t, a=1.0):
    x, y = W * 0.82, 230
    for k in range(12):
        ang = t * 0.6 + k * math.pi / 6
        c.drawLine(x + math.cos(ang) * 130, y + math.sin(ang) * 130, x + math.cos(ang) * 210, y + math.sin(ang) * 210, K.stroke(0xFFFFE27A, 18, a))
    c.drawCircle(x, y, 110, K.fill(0xFFFFE27A, a)); c.drawCircle(x, y, 110, K.stroke(K.INK, 9, a))


def world(c, t, A):
    start, name = A.shot(t)
    if name == 'theo_sun':
        sun_corner(c, t)
        hx, hy, s = A('theo_head', t)
        K.sparkles(c, W * 0.5, H * 0.62, t, spread=380, n=7, size=30)
        if t > T_FLAT: K.label(c, 'FLAT CALM', W * 0.3, 360, t - T_FLAT, size=60, bg=K.TEAL, rot=-5)
        if t > T_SUNNY: K.label(c, 'SUNNY', W * 0.36, 480, t - T_SUNNY, size=72, rot=4)
    if name == 'nils_a':
        hx, hy, s = A('nils_head', t)
        K.focus_lines(c, t, hx, hy, a=0.5 * K.pulse(t, T_WORST, 0.04, 0.4), inner=5.5 * s)
    if name == 'theo_why':
        hx, hy, s = A('theo_head', t)
        tw = wt(3, 'Why')
        if t > tw: K.text(c, '?', hx + 2.6 * s, hy - 2.2 * s, 1.6 * s * K.back((t - tw) / 0.14), K.CREAM, outline=K.INK, ow=14)
        for k in range(3):                                          # a cloud rolls in over his head
            u_ = K.back((t - tw - 0.1) / 0.25)
            if u_ > 0: c.drawCircle(hx + (-1.2 + 1.2 * k) * s, hy - 3.4 * s, 1.1 * s * u_, K.fill(0xFF8C96A0))
    if name == 'theo_sung':
        hx, hy, s = A('theo_head', t)
        K.focus_lines(c, t, hx, hy, a=0.8 * K.pulse(t, T_SUNG, 0.04, 0.5), inner=5.0 * s)
        if t > T_SUNG:                                              # a sticker of a walleye in sunglasses pops in
            u_ = K.back((t - T_SUNG) / 0.2)
            c.save(); c.translate(W * 0.7, 360); c.rotate(-8); c.scale(u_, u_)
            c.drawRoundRect(skia.Rect.MakeXYWH(-250, -150, 500, 300), 40, 40, K.fill(K.CREAM)); c.drawRoundRect(skia.Rect.MakeXYWH(-250, -150, 500, 300), 40, 40, K.stroke(K.INK, 10))
            walleye2d(c, 30, 20, 0.62, t, shades=1.0)
            c.restore()
    if name in ('chop_wide', 'end_chop'):
        x, y, s = A('theo_hand', t)
        if t > T_CHOP0:
            for k in range(3):
                ph = ((t - T_CHOP0) * 2.1 + k / 3.0) % 1.0
                K.splash(c, x + (k - 1) * 1.2 * s, y, ph, s=0.03 * s, n=10, seed=k)
            if name == 'chop_wide':
                K.label(c, 'DIY CHOP', W * 0.5, 330, t - T_CHOP0 - 0.3, size=66, rot=-4)
        nx, ny, ns = A('nils_head', t)
        if t > T_CHOP0 + 0.6:
            R = random.Random(int(t * 8))
            for k in range(5): c.drawCircle(nx + R.uniform(-2, 2) * ns, ny + R.uniform(-1.5, 2) * ns, 0.12 * ns, K.fill(0xFFBFE6F5, 0.9))
    if name == 'nils_cta':
        hx, hy, s = A('nils_head', t)
        for k in range(6):                                          # dripping wet
            ph = (t * 1.3 + k / 6.0) % 1.0
            dx = (-2.0 + 0.8 * k) * s
            c.drawOval(skia.Rect.MakeXYWH(hx + dx, hy - 2.2 * s + 5 * s * ph, 0.18 * s, 0.28 * s), K.fill(0xFFBFE6F5, 0.9 * (1 - ph)))


def screen(c, t, A):
    K.flash(c, 0.35 * K.pulse(t, T_SUNNY, 0.02, 0.2), 0xFFFFF4C8); K.flash(c, 0.5 * K.pulse(t, T_BRIGHT, 0.02, 0.25), 0xFFFFF7D6)
    K.flash(c, 0.3 * K.pulse(t, te(9) + 0.3, 0.02, 0.3))
    url_pill(c, t, T_URL)


def sound():
    ev = [
        (0.15, 'choir_a', -12, dict(dur=2.0, fade=0.4)), (T_SUNNY, 'sparkle_b', -8, {}),
        (ts(2) - 1.5, 'slurp_b', -6, dict(norm=True)), (T_WORST, 'thump_a', -8, {}), (wt(3, 'Why') + 0.1, 'boing_a', -13, {}),
        (EYE[0] - 0.06, 'whoosh_a', -9, {}), (EYE[0], 'underwater_b', -15, dict(dur=SUN[1] - EYE[0], fade=0.25)),
        (T_GATH, 'sparkle_a', -9, {}), (T_LOW, 'marimba_a', -13, dict(dur=1.0)),
        (T_BRIGHT, 'sting_a', -6, {}), (T_AWAY, 'whoosh_b', -11, {}),
        (T_SUNG, 'sting_b', -6, {}), (T_SUNG + 0.1, 'bootpop_a', -9, {}),
        (CARD[0], 'card_a', -4, dict(norm=True)), (T_CHOP - 0.1, 'marimba_b', -11, {}), (T_NEVER, 'thump_b', -10, {}), (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (wt(8, 'OWN'), 'impact_a', -9, {}),
        (T_CHOP0, 'splash_a', -5, dict(norm=True)), (T_CHOP0 + 0.6, 'splash_b', -7, {}), (T_CHOP0 + 1.3, 'splash_a', -7, {}),
        (T_CHOP0 + 2.0, 'splash_b', -8, {}), (T_CHOP0 + 2.7, 'splash_a', -9, {}),
        (ts(9) - 0.2, 'plop_b', -12, {}),
        (T_URL, 'marimba_b', -9, {}), (te(9) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, EYE[0], 'lake_a', -21), (SUN[1], CARD[0], 'lake_a', -21), (CARD[1], TL['total'], 'lake_a', -21)]
    music = dict(fx_gain=4.0, stops=[(T_BRIGHT - 0.2, T_BRIGHT + 0.6), (T_SUNG - 0.25, T_SUNG + 0.5)], duck=-8)
    return ev, amb, music
