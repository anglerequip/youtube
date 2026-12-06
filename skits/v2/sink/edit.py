"""Let It Sink: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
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

# the same beats as skits/scenes/sink.py
_tw = [ts(1) + w['s'] for w in _L[1]['words']]
CYCLES = [(_tw[0] - 0.22, _tw[0] + 0.12, _tw[1] + 0.35), (_tw[2] - 0.22, _tw[2] + 0.12, _tw[3] + 0.35), (_tw[4] - 0.22, _tw[4] + 0.12, _tw[5] + 0.5)]
T_LAZY = ts(7) - 0.35; T_LREL = T_LAZY + 0.38; T_LLAND = T_LREL + 0.7
T_BITE = ts(8) - 0.32
T_SINKS = wt(2, 'SINKS'); T_ALMOST = wt(4, 'Almost'); T_AWAY = wt(4, 'away'); T_YOU = wt(4, 'You'); T_NOTHING = wt(5, 'nothing')
T_STRIKE = wt(6, 'strike'); T_LET = wt(6, 'Let'); T_GREAT = wt(7, 'GREAT'); T_DOWN = wt(8, 'DOWN'); T_URL = wt(9, 'anglermind')
FALL = (ts(4) - 0.08, ts(5) - 0.05)
CARD = (wt(6, 'AnglerMind') - 0.1, ts(7) - 0.15)
SINK2 = (te(7) + 0.08, T_BITE + 0.14)
EMPH = {'speed', 'sinks', 'sinking', 'sink', 'nothing', 'great', 'down', 'anglermind.com'}


def bass(c, x, y, s, t, rot=0.0, mouth=0.0, flip=False, wag=1.0, sad=0.0, worm=False):
    """our own largemouth bass, head to the left: olive back, dark band, the jaw reaching past the eye"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s)
    wg = 14 * math.sin(t * 6 * wag)
    body = skia.Path(); body.moveTo(-270, 0); body.cubicTo(-220, -130, 60, -150, 210, -36); body.lineTo(250, -8 + wg * 0.3)
    body.lineTo(210, 36); body.cubicTo(60, 140, -220, 120, -270, 0); body.close()
    tail = skia.Path(); tail.moveTo(230, -6); tail.lineTo(330, -100 + wg); tail.quadTo(300, 0, 330, 100 + wg); tail.close()
    dors = skia.Path(); dors.moveTo(-90, -118)
    for k in range(6): dors.lineTo(-70 + 26 * k, -190 + 4 * k); dors.lineTo(-58 + 26 * k, -132)
    dors.lineTo(60, -128); dors.quadTo(120, -175, 180, -60); dors.close()
    for p_ in (tail, dors):
        c.drawPath(p_, K.stroke(K.INK, 10)); c.drawPath(p_, K.fill(0xFF5F7A3A))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(0xFFE6E3C4))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(-320, -240, 620, 250), K.fill(0xFF7E9A48))
    band = skia.Path(); band.moveTo(-200, -10)
    for k in range(12): band.lineTo(-180 + 36 * k, -10 + (14 if k % 2 else -14))
    c.drawPath(band, K.stroke(0xFF2E3F1E, 26)); c.restore()
    # the big mouth: the jaw line runs back past the eye
    gape = 60 * mouth
    jw = skia.Path(); jw.moveTo(-272, 4); jw.lineTo(-150, 18); jw.lineTo(-272, 14 + gape); jw.close()
    if mouth > 0.1:
        c.drawPath(jw, K.stroke(K.INK, 8)); c.drawPath(jw, K.fill(0xFF5A1E2A))
    c.drawLine(-272, 6, -140, 22, K.stroke(K.INK, 8))
    if worm:
        wp = skia.Path(); wp.moveTo(-250, 10)
        for k in range(1, 7): wp.lineTo(-250 - 22 * k, 10 + 20 * math.sin(t * 14 + k))
        c.drawPath(wp, K.stroke(K.INK, 22)); c.drawPath(wp, K.stroke(0xFF3F8F4A, 14))
    ex, ey = -195, -40
    c.drawCircle(ex, ey, 26, K.fill(K.INK)); c.drawCircle(ex, ey, 20, K.fill(0xFFF0C24A)); c.drawCircle(ex - 3, ey + 1, 10, K.fill(K.INK))
    if sad > 0: c.drawLine(ex - 26, ey - 30 + 10 * sad, ex + 24, ey - 22 - 6 * sad, K.stroke(K.INK, 8))
    c.restore()


def worm2d(c, x, y, s, t, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, 0)
    for k in range(1, 9): p.lineTo(16 * math.sin(t * 6 + k * 0.8) * (k / 8), 24 * k)
    c.drawPath(p, K.stroke(K.INK, 24)); c.drawPath(p, K.stroke(0xFF3F8F4A, 15))
    c.drawCircle(0, 0, 16, K.fill(K.INK)); c.drawCircle(0, 0, 11, K.fill(0xFF2C2F33))
    c.drawLine(0, 0, 0, -1400, K.stroke(0xFFE8F4F0, 3, 0.7))
    c.restore()


def seg_fall(c, t, u):
    """'Almost always. You reel it away before it lands.'"""
    uw_bg(c, t)
    if t < T_YOU - 0.12:                                           # the bite on the fall
        v = (t - FALL[0]) / (T_YOU - 0.12 - FALL[0])
        wy = K.lerp(-60, 900, K.smooth(v * 1.15))
        chomp = T_ALMOST + 0.55
        bx = W * 0.58; by = K.lerp(1500, wy + 60, K.smooth((t - FALL[0]) / (chomp - FALL[0])))
        if t < chomp: worm2d(c, W * 0.4, wy, 1.1, t, rot=6 * math.sin(t * 2))
        bass(c, bx, by, 1.05, t, rot=-24 if t < chomp else -10, mouth=K.clamp((t - chomp + 0.25) / 0.2) if t < chomp else 0.0, worm=t >= chomp)
        K.burst(c, W * 0.4, wy, t - chomp, r=380, n=14, col=0xFFE9FBFF, dur=0.3)
        if t > chomp: K.label(c, 'ON THE FALL', W / 2, 330, t - chomp, size=80, bg=K.TEAL, rot=-4)
        K.text(c, 'SINKING', W * 0.4 + 170, wy - 40, 46, K.CREAM, outline=K.INK, ow=8, a=0.9 * (t < chomp))
    else:                                                          # rewind: the same fall, reeled away before it lands
        rw = t - (T_YOU - 0.12)
        if rw < 0.22:
            c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFF000000, 0.35))
            for k in range(8): c.drawRect(skia.Rect.MakeXYWH(0, (k * 260 + rw * 4000) % H, W, 18), K.fill(K.WHITE, 0.25))
            K.text(c, '<< REWIND', W / 2, 400, 90, K.WHITE, outline=K.INK, ow=10)
        yank = K.ease_in((t - T_AWAY) / 0.25)
        wy = K.lerp(-60, 700, K.smooth((t - T_YOU + 0.1) / 0.9)) - 900 * yank
        wx = W * 0.4 - 1400 * yank
        bx = W * 0.58; by = K.lerp(1500, 900, K.smooth((t - T_YOU) / 1.0))
        worm2d(c, wx, wy, 1.1, t, rot=6 * math.sin(t * 2) + 60 * yank)
        if yank > 0: K.trail(c, [(wx + 120 * k, wy + 70 * k) for k in range(6)], w0=40, a=0.6)
        snap = T_AWAY + 0.32
        bass(c, bx, by, 1.05, t, rot=-20, mouth=K.clamp(1 - abs(t - snap) / 0.15), sad=K.clamp((t - snap - 0.1) / 0.2))
        if t > snap: K.label(c, 'MISSED', W / 2, 330, t - snap, size=80, rot=5)


def seg_card(c, t, u):
    site_card(c, t, u, CARD[1] - CARD[0], 'sink.png', 1260, 2100, 'anglermind.com/guides/best-lures-largemouth-bass',
              marks=[(CARD[0] + 0.3, (99, 1422, 700, 54), (14, 14)), (T_STRIKE, (48, 1512, 929, 232), (16, 14))],
              focus=[(T_STRIKE, 1700, 1.2)])
    if t > T_LET:                                                  # the rule, stamped on
        k = K.back((t - T_LET) / 0.16)
        c.save(); c.translate(W / 2, 560); c.rotate(-8); c.scale(1.6 - 0.6 * k, 1.6 - 0.6 * k)
        a = K.clamp((t - T_LET) / 0.08)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -90, 660, 180), 26, 26)
        c.drawRRect(r, K.fill(K.CREAM, a)); c.drawRRect(r, K.stroke(K.RUST, 16, a)); K.text(c, 'LET IT SINK', 0, 30, 92, K.RUST, a=a)
        c.restore()


def seg_sink2(c, t, u):
    """the lazy cast, under the water: the worm sinks, and something big is watching it"""
    uw_bg(c, t, dark=0.1)
    wy = K.lerp(-60, 860, K.smooth(u / (SINK2[1] - SINK2[0] + 0.2)))
    worm2d(c, W * 0.42, wy, 1.0, t, rot=8 * math.sin(t * 2))
    by = K.lerp(1700, wy + 110, K.ease_in(K.clamp((t - SINK2[0]) / (T_BITE - SINK2[0]))))
    bass(c, W * 0.62, by, 1.15, t, rot=-30, mouth=K.clamp((t - T_BITE + 0.2) / 0.15))
    for k in range(3):                                             # Theo's snore drifting down from the top
        ph = (t * 0.7 + k * 0.33) % 1.0
        K.text(c, 'z', W * 0.78 + 50 * ph, 180 + 120 * ph, 50 + 30 * ph, K.WHITE, a=math.sin(math.pi * ph), outline=K.INK, ow=8)
    K.burst(c, W * 0.42, wy, t - T_BITE, r=420, n=16, col=0xFFE9FBFF, dur=0.3)
    if 0 <= t - T_BITE < 0.4: K.label(c, 'CHOMP', W / 2, 520, t - T_BITE, size=150, rot=-7)


SEGS = [(FALL[0], FALL[1], seg_fall), (CARD[0], CARD[1], seg_card), (SINK2[0], SINK2[1], seg_sink2)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.86
    if FALL[0] <= t < FALL[1]: return 0.84
    if t >= T_URL - 0.05: return None
    return 0.70


HITS = [(c_[0] + 0.14, 0.05, 8) for c_ in CYCLES] + [(wt(1, 'SPEED'), 0.10, 10), (T_SINKS, 0.06, 0), (T_ALMOST + 0.55, 0.12, 14), (T_AWAY, 0.06, 8),
        (T_NOTHING, 0.06, 0), (T_STRIKE, 0.05, 0), (T_LET, 0.10, 10), (T_GREAT, 0.05, 0), (T_BITE, 0.14, 20), (T_DOWN, 0.08, 10), (te(9) + 0.3, 0.06, 0)]


def cam(t):
    in2d, out = hits_cam(t, SEGS, HITS)
    return out


def bass_jump(c, t, t0, x, y, s):
    """a bass clears the water with the worm in its mouth"""
    u = (t - t0) / 0.9
    if not 0 <= u <= 1: return
    hy = y - math.sin(math.pi * u) * 9 * s
    bass(c, x + 2 * s * (u - 0.5), hy, s / 34.0, t, rot=-50 + 100 * u, mouth=0.4, worm=True, wag=2.5)
    K.splash(c, x, y, t - t0, s=s / 12.0); K.splash(c, x + 2 * s, y, t - t0 - 0.9, s=s / 14.0)


def world(c, t, A):
    start, name = A.shot(t)
    if name.startswith('theo_speed'):
        x, y, s = A('rod_tip', t)
        for k, (tc, tl, tr) in enumerate(CYCLES):
            if tc <= t < tr + 0.1:
                K.label(c, f'x{k + 1}', W * 0.78, 340, t - tc, size=90 + 20 * k, rot=6 - 4 * k)
            K.burst(c, x, y, t - (tc + 0.14), r=4 * s, n=10, dur=0.25)
        hx, hy, hs = A('theo_head', t)
        for k in range(2):                                          # sweat flying off
            ph = (t * 3 + k * 0.5) % 1.0
            c.drawCircle(hx + (1.6 + 2 * ph) * hs * (1 if k else -1), hy - (1.4 - 1.2 * ph) * hs, 0.3 * hs * (1 - ph), K.fill(0xFFBFE8FF))
    if name in ('cast_back', 'strike', 'end_wide'):
        lx, ly, ls = A('land', t)
        for (tc, tl, tr) in CYCLES:
            if tc + 0.12 < t < tl + 0.18: K.trail(c, [A('worm', t - k / 60.0)[:2] for k in range(0, 7)], w0=14, a=0.8)
            K.splash(c, lx, ly, t - (tl + 0.18), s=max(0.5, ls / 16.0))
        if name == 'strike':
            x, y, s = A('rod_tip', t)
            K.burst(c, x, y, t - T_BITE, r=5 * s, n=12, dur=0.3)
            bass_jump(c, t, T_BITE + 0.3, lx, ly, max(ls, 8.0))
        if name == 'end_wide': bass_jump(c, t, te(9) + 0.1, lx, ly, max(ls, 8.0))
    if name == 'theo_smug':
        lx, ly, ls = A('land', t)
        if T_LREL < t < T_LLAND + 0.2: K.trail(c, [A('worm', t - k / 60.0)[:2] for k in range(0, 7)], w0=12, a=0.7)
        hx, hy, s = A('theo_head', t)
        if t > T_GREAT: K.sparkles(c, hx, hy - 1.0 * s, t, spread=3 * s, n=4, size=0.7 * s, seed=2)
    if name == 'theo_down':
        hx, hy, s = A('theo_head', t)
        K.focus_lines(c, t, hx, hy, a=0.8 * K.pulse(t, T_DOWN, 0.04, 0.5), inner=5 * s)
        if t > T_DOWN: K.text(c, '!', hx + 2.4 * s, hy - 2.2 * s, 2.4 * s * K.back((t - T_DOWN) / 0.14), 0xFFFFD84D, outline=K.INK, ow=14)
    if name == 'theo_nothing':
        hx, hy, s = A('theo_head', t)
        if t > T_NOTHING:                                           # a tiny rain cloud
            u = K.back((t - T_NOTHING) / 0.2)
            for k in range(3): c.drawCircle(hx + (-1.2 + 1.2 * k) * s, hy - 3.2 * s, 1.1 * s * u, K.fill(0xFF6A7380))
            for k in range(4):
                ph = (t * 2 + k / 4) % 1.0
                c.drawLine(hx + (-1.5 + k) * s, hy - 2.4 * s + 2.5 * s * ph, hx + (-1.5 + k) * s, hy - 2.0 * s + 2.5 * s * ph, K.stroke(0xFF8FC7E8, 0.25 * s))


def screen(c, t, A):
    K.flash(c, 0.4 * K.pulse(t, wt(1, 'SPEED'), 0.02, 0.14)); K.flash(c, 0.5 * K.pulse(t, T_BITE, 0.02, 0.16))
    K.flash(c, 0.3 * K.pulse(t, te(9) + 0.3, 0.02, 0.3))
    url_pill(c, t, T_URL)


def sound():
    ev = []
    for (tc, tl, tr) in CYCLES:
        ev += [(tc + 0.08, 'cast_a', -6, dict(norm=True, dur=0.5)), (tl + 0.18, 'plop_b', -8, {}), (tl + 0.25, 'drag_b', -12, dict(dur=tr - tl - 0.1, fade=0.1))]
    ev += [
        (wt(1, 'SPEED'), 'impact_a', -9, dict(dur=0.9)),
        (ts(2) - 0.2, 'whoosh_a', -14, {}), (T_SINKS, 'bubble_a', -10, {}),
        (FALL[0] - 0.06, 'whoosh_a', -9, {}), (FALL[0], 'underwater_b', -15, dict(dur=FALL[1] - FALL[0], fade=0.25)),
        (T_ALMOST + 0.53, 'chomp_b', -3, {}), (T_YOU - 0.12, 'scratch_b', -6, {}), (T_AWAY, 'whoosh_b', -6, {}), (T_AWAY + 0.32, 'chomp_a', -6, {}),
        (T_NOTHING, 'sting_a', -12, {}),
        (CARD[0], 'card_a', -4, dict(norm=True)), (T_STRIKE - 0.1, 'marimba_a', -11, dict(dur=1.4)), (T_LET, 'thump_a', -5, {}), (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (T_LREL - 0.05, 'cast_b', -5, dict(norm=True)), (T_LLAND, 'plop_a', -5, dict(norm=True)), (T_GREAT, 'sparkle_a', -12, {}),
        (SINK2[0], 'underwater_a', -13, dict(dur=SINK2[1] - SINK2[0], fade=0.2)), (T_BITE - 0.02, 'chomp_b', -1, {}),
        (T_BITE + 0.05, 'drag_a', -3, dict(norm=True, dur=2.0, fade=0.4)), (T_BITE + 0.3, 'splash_b', -4, dict(norm=True)),
        (ts(9) - 0.5, 'slurp_a', -7, dict(norm=True)),
        (T_URL, 'marimba_b', -9, {}), (te(9) + 0.1, 'splash_a', -8, dict(norm=True)), (te(9) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, FALL[0], 'lake_a', -21), (FALL[1], CARD[0], 'lake_a', -21), (CARD[1], SINK2[0], 'lake_a', -21), (SINK2[1], TL['total'], 'lake_a', -21)]
    music = dict(fx_gain=4.0, stops=[(T_AWAY - 0.1, FALL[1]), (SINK2[0] - 0.1, T_BITE + 0.4)], duck=-8, voice_gain=[(ts(8), te(8), 2.0)])
    return ev, amb, music
