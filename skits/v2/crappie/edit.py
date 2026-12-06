"""Looking Up: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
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

# the same beats as skits/scenes/crappie.py
T_LIE0 = ts(8) - 0.55; T_LIE1 = T_LIE0 + 0.5
T_BOTTOM = wt(1, 'BOTTOM'); T_EYES = wt(4, 'eyes'); T_TOP = wt(4, 'Way'); T_UP = ts(4) + _L[4]['words'][-1]['s']; T_JIG = wt(5, 'jig')
T_IGN = wt(5, 'ignored'); T_SKY = wt(6, 'SKY'); T_GULL = wt(8, 'seagull'); T_URL = wt(9, 'anglermind')
EYES = (ts(4) - 0.08, ts(5) - 0.02)
BELOW = (ts(5) - 0.02, te(5) + 0.12)
SKY = (T_SKY + 0.02, ts(7) - 0.02)
CARD = (ts(7) - 0.02, ts(8) - 0.2)
EMPH = {'bottom', 'up', 'eyes', 'sky', 'above', 'never', 'seagull', 'anglermind.com'}


def crappie(c, x, y, s, t, rot=0.0, look=0.0, bored=0.0, flip=False, eye_ring=0.0):
    """our own crappie, head to the left: deep, speckled, big mouth, the eye set high on the head"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s)
    wag = 10 * math.sin(t * 5)
    body = skia.Path(); body.moveTo(-250, 10); body.cubicTo(-200, -170, 80, -190, 200, -40); body.lineTo(260, -10 + wag * 0.3)
    body.lineTo(200, 40); body.cubicTo(80, 190, -200, 170, -250, 10); body.close()
    tail = skia.Path(); tail.moveTo(240, -10); tail.lineTo(340, -110 + wag); tail.quadTo(310, 0, 340, 110 + wag); tail.close()
    dors = skia.Path(); dors.moveTo(-60, -150)
    for k in range(7): dors.lineTo(-40 + 30 * k, -235 + 12 * (k % 2) + 6 * k); dors.lineTo(-25 + 30 * k, -170 + 4 * k)
    dors.lineTo(180, -60); dors.close()
    anal = skia.Path(); anal.moveTo(20, 140); anal.lineTo(90, 220); anal.lineTo(190, 70); anal.close()
    for p_ in (tail, dors, anal):
        c.drawPath(p_, K.stroke(K.INK, 10)); c.drawPath(p_, K.fill(0xFF7D8F6A))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(0xFFC9D2B8))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(-300, -260, 620, 260), K.fill(0xFF8FA07C))
    R = random.Random(8)
    for k in range(40): c.drawCircle(R.uniform(-200, 220), R.uniform(-150, 140), R.uniform(7, 15), K.fill(0xFF3C4A30, 0.8))
    c.restore()
    # the big upturned mouth
    mo = skia.Path(); mo.moveTo(-252, 6); mo.quadTo(-230, -26, -190, -30); mo.quadTo(-205, 10, -252, 6); mo.close()
    c.drawPath(mo, K.stroke(K.INK, 8)); c.drawPath(mo, K.fill(0xFF5A1E2A))
    c.drawLine(-190, -30, -150, -10, K.stroke(K.INK, 6))
    # the eye, high and big; the pupil looks up when look > 0
    ex, ey = -170, -88
    if eye_ring > 0: c.drawCircle(ex, ey, 52 + 40 * K.ease_out(eye_ring / 0.3), K.stroke(K.WHITE, 16 * max(0.0, 1 - eye_ring / 0.6), max(0.0, 1 - eye_ring / 0.7)))
    c.drawCircle(ex, ey, 40, K.fill(K.INK)); c.drawCircle(ex, ey, 33, K.fill(0xFFF4F1DE))
    c.drawCircle(ex - 4 + 4 * look, ey + 6 - 20 * look, 16, K.fill(K.INK)); c.drawCircle(ex - 9 + 4 * look, ey - 20 * look, 5, K.fill(K.WHITE))
    if bored > 0:
        c.drawRect(skia.Rect.MakeXYWH(ex - 36, ey - 36, 72, 36 * bored), K.fill(0xFF8FA07C)); c.drawLine(ex - 36, ey - 36 + 36 * bored, ex + 36, ey - 36 + 36 * bored, K.stroke(K.INK, 7))
    c.restore()


def seagull(c, x, y, s, t, flap=True, sit=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    f = 40 * math.sin(t * 14) if flap else 0
    if not sit:
        for sd in (-1, 1):
            w_ = skia.Path(); w_.moveTo(0, 0); w_.quadTo(sd * 70, -40 - f, sd * 150, -10 + f * 0.6); w_.quadTo(sd * 80, 10, 0, 14)
            c.drawPath(w_, K.stroke(K.INK, 8)); c.drawPath(w_, K.fill(0xFFF4F4F0))
    b = skia.Path(); b.addOval(skia.Rect.MakeXYWH(-60, -26, 120, 52))
    c.drawPath(b, K.stroke(K.INK, 8)); c.drawPath(b, K.fill(K.WHITE))
    if sit:
        w_ = skia.Path(); w_.moveTo(-30, -10); w_.quadTo(30, -30, 70, 0); w_.quadTo(20, 10, -30, 10); c.drawPath(w_, K.fill(0xFF9AA4AC)); c.drawPath(w_, K.stroke(K.INK, 6))
        for sd in (-1, 1): c.drawLine(sd * 14, 24, sd * 14, 60, K.stroke(0xFFE8A23A, 7))
    c.drawCircle(-58, -26, 26, K.fill(K.INK)); c.drawCircle(-58, -26, 21, K.fill(K.WHITE)); c.drawCircle(-64, -30, 5, K.fill(K.INK))
    bk = skia.Path(); bk.moveTo(-78, -22); bk.lineTo(-112, -16); bk.lineTo(-78, -12); bk.close(); c.drawPath(bk, K.fill(0xFFE8A23A)); c.drawPath(bk, K.stroke(K.INK, 4))
    c.restore()


def jig2d(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(0, 0, 22, K.fill(K.INK)); c.drawCircle(0, 0, 17, K.fill(0xFFE8506B))
    tl = skia.Path(); tl.moveTo(10, -10)
    for k in range(5): tl.lineTo(40 + 14 * k, -14 + 22 * math.sin(t * 12 + k));
    c.drawPath(tl, K.stroke(K.INK, 14)); c.drawPath(tl, K.stroke(0xFFF2C94C, 8))
    c.restore()


def water_column(c, t):
    sh = skia.GradientShader.MakeLinear(points=[(0, 0), (0, H)], colors=[0xFF5FB4C8, 0xFF2F7A86, 0xFF173F4A], positions=[0.0, 0.5, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    p = skia.Path(); p.moveTo(0, 240)
    for k in range(13): p.lineTo(k * 90, 240 + 12 * math.sin(t * 2 + k))
    p.lineTo(W, 0); p.lineTo(0, 0); p.close(); c.drawPath(p, K.fill(0xFFBFE6F5))
    c.drawRect(skia.Rect.MakeXYWH(0, H * 0.86, W, H * 0.14), K.fill(0xFF0F2C36))
    R = random.Random(2)
    for k in range(30):
        x = (R.random() * W + t * 14) % W; y = (R.random() * H + t * -8) % H
        c.drawCircle(x, y, R.uniform(2, 5), K.fill(0xFFD8F0E0, 0.3))


def seg_eyes(c, t, u):
    """'Look at the eyes. Way up on top. A crappie looks UP.'"""
    uw_bg(c, t)
    look = K.smooth((t - T_UP + 0.1) / 0.3)
    k = 1.0 + 0.1 * K.smooth((t - T_EYES) / 2.5)
    xin = K.lerp(W + 500, W * 0.52, K.ease_out(u / 0.7))
    cx, cy = xin, 980 + 14 * math.sin(t * 1.4)
    if look > 0:                                                    # its view: a cone straight up
        ex, ey = cx - 170 * 1.9 * k, cy - 88 * 1.9 * k
        cone = skia.Path(); cone.moveTo(ex, ey); cone.lineTo(ex - 420 * look, ey - 900); cone.lineTo(ex + 420 * look, ey - 900); cone.close()
        c.drawPath(cone, K.fill(0xFFFFF3B0, 0.28 * look))
    crappie(c, cx, cy, 1.9 * k, t, rot=-10 * look, look=look, eye_ring=(t - T_EYES) if t > T_EYES else 0.0)
    if T_TOP <= t:
        ex, ey = cx - 170 * 1.9 * k, cy - 88 * 1.9 * k
        g_ = K.ease_out((t - T_TOP) / 0.2)
        c.drawLine(ex + 30, ey - 330, ex + 30, K.lerp(ey - 330, ey - 110, g_), K.stroke(K.INK, 22)); c.drawLine(ex + 30, ey - 330, ex + 30, K.lerp(ey - 330, ey - 110, g_), K.stroke(K.CREAM, 12))
        K.label(c, 'UP TOP', ex + 300, ey - 300, t - T_TOP, size=64, rot=-5)
    if t >= T_UP: K.label(c, 'LOOKS UP', W * 0.62, 260, t - T_UP, size=80, bg=K.TEAL, rot=4)


def seg_below(c, t, u):
    """'A jig below a crappie... gets ignored all day.'"""
    water_column(c, t)
    for k in range(5):                                             # the school, suspended mid-water, all looking up
        x = 260 + 160 * k + 20 * math.sin(t * 1.3 + k); y = 760 + 70 * ((k * 3) % 4) + 10 * math.sin(t * 2 + k)
        crappie(c, x, y, 0.42, t + k, look=1.0, bored=K.smooth((t - T_IGN) / 0.3) * 0.6)
    hop = abs(math.sin(t * 5)) * 60
    jx = W * 0.5 + 40 * math.sin(t * 0.8); jy = H * 0.86 - 20 - hop
    c.drawLine(jx, jy, jx + 60, -10, K.stroke(0xFFE8F4F0, 3, 0.8))
    jig2d(c, jx, jy, 1.6, t)
    if t > T_JIG: K.label(c, 'JIG', jx + 170, jy - 190, t - T_JIG, size=60, rot=-6)
    if t > T_IGN:                                                  # a clock spinning through the day
        cx_, cy_ = W * 0.78, 420; a = (t - T_IGN) * 12
        c.drawCircle(cx_, cy_, 90, K.fill(K.CREAM)); c.drawCircle(cx_, cy_, 90, K.stroke(K.INK, 10))
        c.drawLine(cx_, cy_, cx_ + 60 * math.sin(a), cy_ - 60 * math.cos(a), K.stroke(K.INK, 10)); c.drawLine(cx_, cy_, cx_ + 40 * math.sin(a / 12), cy_ - 40 * math.cos(a / 12), K.stroke(K.RUST, 12))
        K.label(c, 'IGNORED', W * 0.32, 420, t - T_IGN, size=70, rot=-4)
        for k in range(3):
            K.text(c, '.', 260 + 160 * k + 70, 700 - 30 * ((t * 3 + k) % 1.0), 80, K.WHITE, outline=K.INK, ow=8, a=0.8)


def seg_sky(c, t, u):
    """one flash of the crappie's view: looking up through the water at the sky, Theo's boat overhead"""
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFF173F4A))
    r = 600 * (1 + 0.04 * K.ease_out(u / 0.6))
    c.save(); p = skia.Path(); p.addCircle(W / 2, H * 0.45, r); c.clipPath(p, doAntiAlias=True)
    sh = skia.GradientShader.MakeRadial((W / 2, H * 0.45), r, [0xFFD9F2FF, 0xFF8FD0F5], [0.0, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    c.drawCircle(W * 0.66, H * 0.3, 70, K.fill(0xFFFFF1A8))
    for k in range(3): c.drawOval(skia.Rect.MakeXYWH(150 + 260 * k + 30 * math.sin(t + k), H * 0.25 + 120 * k, 260, 90), K.fill(K.WHITE, 0.9))
    hx = K.lerp(W * 0.2, W * 0.55, K.ease_out(u / 0.8))           # the boat hull from below, Theo peering over the side
    c.drawOval(skia.Rect.MakeXYWH(hx - 320, H * 0.48, 640, 180), K.fill(0xFF2A3A40)); c.drawOval(skia.Rect.MakeXYWH(hx - 320, H * 0.48, 640, 180), K.stroke(K.INK, 10))
    c.drawCircle(hx + 340, H * 0.5, 70, K.fill(K.INK)); c.drawCircle(hx + 340, H * 0.5, 62, K.fill(0xFFE9B48A))
    c.drawRect(skia.Rect.MakeXYWH(hx + 280, H * 0.5 - 80, 120, 40), K.fill(0xFF2E8A86))
    for sd in (-1, 1): c.drawCircle(hx + 340 + 22 * sd, H * 0.5, 10, K.fill(K.INK))
    c.restore()
    for k in range(12):
        rr = random.Random(k); a = rr.uniform(0, 6.28); d = r + 30 + 40 * ((t * 0.8 + rr.random()) % 1.0)
        K.bubble(c, W / 2 + math.cos(a) * d, H * 0.45 + math.sin(a) * d, rr.uniform(8, 18), a=0.6)
    K.burst(c, W / 2, H * 0.45, u, r=760, n=16, col=0xFFD9F2FF, dur=0.3)


def seg_card(c, t, u):
    site_card(c, t, u, CARD[1] - CARD[0], 'crappie.png', 640, 1480, 'anglermind.com/guides/crappie-fishing',
              marks=[(wt(7, 'present'), (162, 1108, 707, 54)), (wt(7, 'Never'), (162, 879, 610, 54))],
              focus=[(wt(7, 'present'), 1135, 1.3), (wt(7, 'Never'), 990, 1.15)])


SEGS = [(EYES[0], EYES[1], seg_eyes), (BELOW[0], BELOW[1], seg_below), (SKY[0], SKY[1], seg_sky), (CARD[0], CARD[1], seg_card)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.86
    if BELOW[0] <= t < BELOW[1]: return 0.60
    if EYES[0] <= t < EYES[1]: return 0.84
    if SKY[0] <= t < SKY[1]: return 0.86
    if t >= T_URL - 0.05: return None
    return 0.70


HITS = [(T_BOTTOM, 0.10, 12), (wt(3, 'where'), 0.05, 0), (T_EYES, 0.06, 0), (T_UP, 0.10, 8), (T_IGN, 0.05, 0), (T_SKY, 0.14, 14),
        (T_LIE1, 0.06, 8), (T_GULL, 0.08, 6), (wt(9, 'ABOVE'), 0.06, 0), (te(9) + 0.3, 0.06, 0)]


def cam(t):
    in2d, out = hits_cam(t, SEGS, HITS)
    return out


def world(c, t, A):
    start, name = A.shot(t)
    if name == 'theo_low':
        x, y, s = A('water', t)
        for k in range(3):                                         # rings where the line goes in, every twitch
            ph = (t * 1.6 + k / 3.0) % 1.0
            c.drawOval(skia.Rect.MakeXYWH(x - 6 * s * ph, y - 1.5 * s * ph, 12 * s * ph, 3 * s * ph), K.stroke(K.WHITE, 0.3 * s, 0.8 * (1 - ph)))
        hx, hy, hs = A('theo_head', t)
        K.focus_lines(c, t, hx, hy, a=0.7 * K.pulse(t, T_BOTTOM, 0.04, 0.5), inner=6 * hs)
        if t > wt(1, 'nothing'):                                   # a little storm cloud over his head
            u = K.back((t - wt(1, 'nothing')) / 0.2)
            for k in range(3): c.drawCircle(hx + (-1.2 + 1.2 * k) * hs, hy - 3.2 * hs, 1.1 * hs * u, K.fill(0xFF6A7380))
    if name == 'theo_where':
        hx, hy, s = A('theo_head', t)
        if t > wt(3, 'where'): K.text(c, '?', hx + 2.6 * s, hy - 2.2 * s, 1.6 * s * K.back((t - wt(3, 'where')) / 0.14), K.CREAM, outline=K.INK, ow=14)
    if name == 'theo_sky':
        hx, hy, s = A('theo_head', t)
        K.focus_lines(c, t, hx, hy, a=0.8 * K.pulse(t, T_SKY, 0.04, 0.5), inner=5.0 * s)
    if name in ('theo_lie', 'end_lie'):
        hx, hy, s = A('theo_head', t)
        for sd in (-1, 1):                                         # fin flaps
            ph = (t * 2.2) % 1.0
            c.drawArc(skia.Rect.MakeXYWH(hx + sd * 4 * s - 1.5 * s, hy + 2 * s, 3 * s, 3 * s), 200 if sd < 0 else -20, 140, False, K.stroke(K.WHITE, 0.3 * s, 0.7 * (1 - ph)))
        if name == 'theo_lie' and t > T_GULL - 0.5:
            v = (t - T_GULL + 0.5) / 1.4
            seagull(c, K.lerp(-200, W + 200, v), K.lerp(500, 300, v), 1.4, t)
            fx_ = K.lerp(W * 0.3, hx, K.clamp((t - T_GULL) / 1.2)); fy_ = K.lerp(420, hy - 1.0 * s, K.clamp((t - T_GULL) / 1.2))
            if t > T_GULL:                                         # one feather drifts down onto his face
                c.save(); c.translate(fx_ + 30 * math.sin(t * 4), fy_); c.rotate(30 * math.sin(t * 4))
                c.drawOval(skia.Rect.MakeXYWH(-14, -50, 28, 100), K.fill(K.WHITE)); c.drawOval(skia.Rect.MakeXYWH(-14, -50, 28, 100), K.stroke(K.INK, 5))
                c.drawLine(0, -50, 0, 60, K.stroke(K.INK, 4)); c.restore()
        if name == 'end_lie':
            seagull(c, hx + 2.5 * s, hy + 3.5 * s, 1.2, t, flap=False, sit=True)


def screen(c, t, A):
    K.flash(c, 0.4 * K.pulse(t, T_BOTTOM, 0.02, 0.14)); K.flash(c, 0.45 * K.pulse(t, T_SKY, 0.02, 0.14), 0xFFD9F2FF)
    K.flash(c, 0.3 * K.pulse(t, te(9) + 0.3, 0.02, 0.3))
    url_pill(c, t, T_URL)


def sound():
    ev = [
        (0.1, 'bubble_b', -14, dict(rate=1.4)), (0.7, 'bubble_b', -15, dict(rate=1.6)), (T_BOTTOM - 0.02, 'thump_a', -6, {}),
        (wt(1, 'nothing') + 0.1, 'scratch_b', -12, {}),
        (ts(2) - 1.4, 'slurp_b', -6, dict(norm=True)), (wt(3, 'where'), 'boing_a', -13, {}),
        (EYES[0] - 0.06, 'whoosh_a', -9, {}), (EYES[0], 'underwater_b', -15, dict(dur=BELOW[1] - EYES[0], fade=0.25)),
        (T_EYES, 'sparkle_b', -9, {}), (T_TOP, 'whoosh_b', -11, {}), (T_UP, 'sting_a', -8, {}),
        (T_JIG, 'boing_b', -12, dict(dur=0.6)), (T_IGN, 'marimba_a', -12, dict(dur=1.2)),
        (T_SKY - 0.03, 'sting_b', -5, {}), (SKY[0], 'underwater_a', -14, dict(dur=SKY[1] - SKY[0], fade=0.1)),
        (CARD[0], 'card_a', -4, dict(norm=True)), (wt(7, 'present') - 0.1, 'marimba_b', -11, {}), (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (T_LIE0 + 0.1, 'whoosh_b', -10, {}), (T_LIE1, 'thump_b', -6, {}),
        (T_GULL - 0.5, 'whoosh_a', -12, {}), (T_GULL, 'boing_a', -14, {}),
        (ts(9) - 0.3, 'slurp_a', -8, dict(norm=True)),
        (T_URL, 'marimba_b', -9, {}), (te(9) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, EYES[0], 'lake_a', -21), (CARD[1], TL['total'], 'lake_a', -21)]
    music = dict(fx_gain=4.0, stops=[(T_SKY - 0.25, SKY[1]), (T_GULL - 0.6, T_GULL + 0.6)], duck=-8, voice_gain=[(ts(8), te(8), 4.0)])
    return ev, amb, music
