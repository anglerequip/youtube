"""The Swimming Tongue: the 2D layer (cutaways, effects, camera hits, sound cues). Runs inside skits/v2/comp.py,
which provides K (its helpers), TL (the voice timeline) and A (anchor tracks from the 3D scene)."""
import math, os, random
import numpy as np
import skia
from PIL import Image

W, H = K.W, K.H
_L = {l['i']: l for l in TL['lines']}
def ts(i): return _L[i]['start']
def te(i): return _L[i]['start'] + _L[i]['dur']
def wt(i, word):
    for w in _L[i]['words']:
        if w['w'].strip('.,?!').lower().startswith(word.lower()): return _L[i]['start'] + w['s']
    return _L[i]['start']

# the same beats as skits/scenes/tongue.py
T_SWAP = ts(8) + 1.45; T_REL = te(9) + 0.62; T_PLOP = T_REL + 0.95; T_YANK = T_PLOP + 2.45
T_SKI0, T_SKI1 = ts(10) - 0.1, ts(10) + 1.9
T_SHINY = wt(1, 'SHINIEST'); T_MILE = wt(3, 'MILE'); T_SOUP = wt(6, 'SOUP'); T_SOCK = wt(8, 'SOCK'); T_IDEA = ts(8) + 1.3
SOUP = (wt(6, 'SOUP') + 0.15, ts(7) - 0.04)
CARD = (wt(7, 'AnglerMind') - 0.1, ts(8) - 0.2)
UW2 = (T_PLOP - 0.42, T_YANK - 0.02)
BOOT = (T_SWAP + 0.01, wt(8, 'My') - 0.03)            # the sock comes off: a drawn insert while he ducks out of frame
T_BUDS = wt(4, 'covered'); T_SKIN, T_FINS, T_TAIL = wt(4, 'Skin'), wt(4, 'fins'), wt(4, 'tail')
T_TONGUE = wt(5, 'tongue') + 0.05; T_LICK = T_TONGUE + 0.78
UW1 = (wt(4, 'A') - 0.08, T_LICK + 0.23)             # leaves on the lick, as a wipe
T_SNIFF = T_PLOP + 0.85; T_LOVE = T_PLOP + 1.25; T_CHOMP = T_PLOP + 2.05
T_URL = wt(11, 'anglermind')
EMPH = {'tongue', 'smelliest', 'anglermind.com', 'no', 'taste', 'buds'}

# ------------------------------------------------------------------------------------------------ underwater
def uw_bg(c, t, dark=0.0):
    sh = skia.GradientShader.MakeLinear(points=[(0, 0), (0, H)], colors=[0xFF3F8F8A, 0xFF2A6A70, 0xFF173F4A], positions=[0.0, 0.45, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
    for k in range(4):                                             # light shafts
        x = 120 + k * 270 + 60 * math.sin(t * 0.5 + k * 1.7)
        p = skia.Path(); p.moveTo(x, -20); p.lineTo(x + 150, -20); p.lineTo(x + 20 + 330, H * 0.8); p.lineTo(x - 180 + 330, H * 0.8); p.close()
        c.drawPath(p, K.fill(0xFFCFF5E4, 0.07 + 0.03 * math.sin(t * 0.9 + k), MaskFilter=K.blur(24)))
    R = random.Random(11)
    for k in range(46):                                            # drifting silt
        x = (R.random() * W + t * R.uniform(8, 30)) % W; y = (R.random() * H - t * R.uniform(4, 16)) % H
        c.drawCircle(x, y, R.uniform(2, 6), K.fill(0xFFD8F0E0, R.uniform(0.12, 0.4)))
    # the bottom: dark hills, rocks, weed
    p = skia.Path(); p.moveTo(0, H); p.lineTo(0, H * 0.86)
    p.cubicTo(W * 0.25, H * 0.80, W * 0.45, H * 0.9, W * 0.62, H * 0.86); p.cubicTo(W * 0.8, H * 0.82, W * 0.9, H * 0.87, W, H * 0.84); p.lineTo(W, H); p.close()
    c.drawPath(p, K.fill(0xFF0F2C36))
    for k in range(9):
        bx = 40 + k * 125 + R.uniform(-30, 30); hh = R.uniform(170, 330)
        q = skia.Path(); q.moveTo(bx, H * 0.9)
        for j in range(1, 9):
            v = j / 8.0
            q.lineTo(bx + math.sin(t * 1.3 + k + v * 3.0) * 34 * v, H * 0.9 - hh * v)
        c.drawPath(q, K.stroke(0xFF1C5A4A if k % 2 else 0xFF17493F, 26 - 2 * (k % 3)))
    for k in range(7):                                             # slow bubbles
        ph = (t * R.uniform(0.07, 0.13) + R.random()) % 1.0
        K.bubble(c, R.uniform(60, W - 60) + 20 * math.sin(t * 2 + k), H * (1.0 - ph), R.uniform(8, 20), a=0.8)
    if dark > 0: c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFF06141C, dark))


_BODY = [(-300, 12), (-292, -48), (-215, -98), (-60, -108), (110, -66), (250, -24),          # nose over the back to the tail wrist
         (336, -96), (304, 0), (336, 96),                                                 # forked tail
         (250, 24), (120, 72), (-60, 112), (-222, 98), (-292, 62)]                        # belly back to the chin
_R = random.Random(4)
_BUDS = []
while len(_BUDS) < 70:
    x, y = _R.uniform(-285, 320), _R.uniform(-100, 105)
    lim_t = -100 + 0.00115 * (x + 60) ** 2 * (1 if x > -60 else 0.35); lim_b = 108 - 0.0011 * (x + 60) ** 2 * (1 if x > -60 else 0.3)
    in_tail = x > 250 and abs(y) < (x - 240) * 1.0 + 18
    if (x <= 250 and lim_t + 14 < y < lim_b - 14) or in_tail: _BUDS.append((x, y, _R.uniform(7, 12)))
_BUDS.sort(key=lambda b: b[0])


def catfish(c, x, y, s, t, flip=False, lid=0.55, buds=0.0, tongue=0.0, hearts=0.0, mouth=0.0, wag=1.0, asleep=False, rot=0.0, pulse_part=None, squash=0.0):
    """our own catfish, head to the left. buds 0..1 = how many taste buds have popped; tongue 0..1 = it turns into one."""
    def dfm(px, py):
        k = max(0.0, (px + 120) / 440.0)
        return px, py + math.sin(t * 7.0 * wag - px * 0.012) * 26 * k * k * wag
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s); c.scale(1 + squash, 1 - squash)
    pts = [dfm(*p) for p in _BODY]
    body = skia.Path(); body.moveTo(*pts[0])
    body.cubicTo(*pts[1], *pts[2], *pts[3]); body.quadTo(*pts[4], *pts[5])
    body.lineTo(*pts[6]); body.quadTo(pts[7][0] - 20, pts[7][1], *pts[7]); body.lineTo(*pts[8]); body.lineTo(*pts[9])
    body.quadTo(*pts[10], *pts[11]); body.cubicTo(*pts[12], *pts[13], *pts[0]); body.close()
    def mixc(a, b, u):
        return 0xFF000000 | (int(K.lerp((a >> 16) & 255, (b >> 16) & 255, u)) << 16) | (int(K.lerp((a >> 8) & 255, (b >> 8) & 255, u)) << 8) | int(K.lerp(a & 255, b & 255, u))
    back_c = mixc(0xFF6F7F4C, 0xFFE7707F, tongue); belly_c = mixc(0xFFE9E0B8, 0xFFF4A3AC, tongue); fin_c = mixc(0xFF566238, 0xFFCF5567, tongue)
    # fins behind the body
    fl = math.sin(t * 5.0) * 10
    for fin in ([(-70, -100), (0, -178 - fl * 0.4), (78, -84)], [(170, -50), (205, -82), (226, -34)], [(110, 66), (170, 122 + fl * 0.5), (212, 40)]):
        f = skia.Path(); f.moveTo(*dfm(*fin[0])); f.quadTo(*dfm(fin[1][0] - 20, fin[1][1]), *dfm(*fin[1])); f.lineTo(*dfm(*fin[2])); f.close()
        c.drawPath(f, K.stroke(K.INK, 10)); c.drawPath(f, K.fill(fin_c))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(back_c))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(-360, 30, 640, 150), K.fill(belly_c))
    if tongue > 0.5:                                               # the groove down the middle of a tongue
        g = skia.Path(); g.moveTo(-250, 4); g.quadTo(-40, -14, *dfm(230, 0)); c.drawPath(g, K.stroke(0xFFC2495C, 9, tongue))
    c.restore()
    # pectoral fin, on top
    pf = skia.Path(); pf.moveTo(-150, 52); pf.quadTo(-120, 130 + fl, -60, 118 + fl); pf.quadTo(-90, 80, -108, 50); pf.close()
    c.drawPath(pf, K.stroke(K.INK, 9)); c.drawPath(pf, K.fill(fin_c))
    if pulse_part is not None:                                     # a white ring flashing over the part being named
        px, py, pr, pu = pulse_part
        c.drawCircle(*dfm(px, py), pr * (0.7 + 0.5 * K.ease_out(pu / 0.3)), K.stroke(K.WHITE, 20 * max(0.0, 1 - pu / 0.45), max(0.0, 1 - pu / 0.6)))
    # taste buds: pink dots popping from the head to the tail
    n_on = int(len(_BUDS) * K.clamp(buds))
    for k, (bx, by, br) in enumerate(_BUDS[:n_on]):
        age = (buds * len(_BUDS) - k) / 6.0
        kk = K.back(K.clamp(age)) * (1 + 0.12 * math.sin(t * 6 + k))
        px, py = dfm(bx, by)
        c.drawCircle(px, py, br * kk, K.fill(K.INK)); c.drawCircle(px, py, br * kk * 0.72, K.fill(0xFFFF8FA3)); c.drawCircle(px - br * 0.2, py - br * 0.2, br * 0.2 * kk, K.fill(K.WHITE))
    # barbels: the whiskers, always moving
    for k, (bx, by, ln, dr) in enumerate(((-292, 2, 190, -0.55), (-290, 16, 230, 0.2), (-272, 52, 120, 1.0), (-250, 62, 100, 1.25), (-262, -52, 70, -1.5))):
        w = skia.Path(); w.moveTo(bx, by)
        for j in range(1, 9):
            v = j / 8.0; a = dr + 0.35 * math.sin(t * 3.0 + k * 1.3 + v * 2.5) * v
            w.lineTo(bx - math.cos(a) * ln * v, by + math.sin(a) * ln * v + 18 * v * v)
        c.drawPath(w, K.stroke(K.INK, 12)); c.drawPath(w, K.stroke(back_c, 6))
    # mouth
    mo = skia.Path(); mo.moveTo(-302, 22); mo.quadTo(-262, 50 + 46 * mouth, -214, 40)
    if mouth > 0.15:
        mo.quadTo(-262, 30 - 20 * mouth, -302, 22); mo.close(); c.drawPath(mo, K.stroke(K.INK, 9)); c.drawPath(mo, K.fill(0xFF5A1E2A))
    else:
        c.drawPath(mo, K.stroke(K.INK, 8))
    # eye
    ex, ey = -232, -40
    if hearts > 0.02:
        c.restore(); c.save(); c.translate(x, y); c.rotate(rot)
        K.heart(c, (ex * (-s if flip else s)), ey * s, 34 * s * hearts * (1 + 0.15 * math.sin(t * 14)))
    else:
        c.drawCircle(ex, ey, 25, K.fill(K.INK)); c.drawCircle(ex, ey, 19, K.fill(K.WHITE))
        if asleep:
            c.drawCircle(ex, ey, 19, K.fill(back_c)); c.drawArc(skia.Rect.MakeXYWH(ex - 16, ey - 12, 32, 22), 20, 140, False, K.stroke(K.INK, 6))
        else:
            c.drawCircle(ex - 4, ey + 2, 9, K.fill(K.INK))
            if lid < 0.98:
                c.save(); c.clipRect(skia.Rect.MakeXYWH(ex - 30, ey - 30, 60, 60 * (1 - lid) * 0.9)); c.drawCircle(ex, ey, 20, K.fill(back_c)); c.restore()
                c.drawLine(ex - 22, ey - 24 + 54 * (1 - lid) * 0.9, ex + 22, ey - 24 + 54 * (1 - lid) * 0.9, K.stroke(K.INK, 6))
    c.restore()


def lure2d(c, x, y, s, t, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawLine(0, -900, 0, -70, K.stroke(0xFFE8F4F0, 3, 0.7))
    sp = skia.Path(); sp.addOval(skia.Rect.MakeXYWH(-30, -60, 60, 150))
    c.drawPath(sp, K.stroke(K.INK, 9)); c.drawPath(sp, K.fill(0xFFFFF3C4)); c.drawOval(skia.Rect.MakeXYWH(-13, -20, 26, 80), K.fill(0xFFF0A52C))
    c.drawCircle(0, -68, 15, K.fill(K.INK)); c.drawCircle(0, -68, 10, K.fill(0xFFD8442C))
    hk = skia.Path(); hk.moveTo(0, 90); hk.lineTo(0, 124); hk.quadTo(2, 150, 26, 140); hk.moveTo(0, 124); hk.quadTo(-2, 150, -26, 140)
    c.drawPath(hk, K.stroke(K.INK, 9)); c.drawPath(hk, K.stroke(0xFF9AA2A8, 4))
    c.restore()


def sock2d(c, x, y, s, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    p = skia.Path(); p.moveTo(-34, -120); p.lineTo(34, -120); p.lineTo(36, 30); p.quadTo(40, 62, 80, 62); p.quadTo(140, 62, 140, 100)
    p.quadTo(140, 134, 96, 134); p.lineTo(4, 134); p.quadTo(-38, 134, -38, 86); p.close()
    c.drawPath(p, K.stroke(K.INK, 11)); c.drawPath(p, K.fill(0xFFF1EAD6))
    c.save(); c.clipPath(p, doAntiAlias=True)
    for yy in (-108, -74): c.drawRect(skia.Rect.MakeXYWH(-50, yy, 100, 20), K.fill(K.RUST))
    c.drawCircle(120, 104, 44, K.fill(K.RUST)); c.drawCircle(-22, 112, 34, K.fill(K.RUST))
    c.restore(); c.drawPath(p, K.stroke(K.INK, 5))
    c.restore()


def seg_uw1(c, t, u):
    """'A catfish is covered in taste buds. Skin, fins, tail. The whole fish... is one big tongue.'"""
    uw_bg(c, t)
    # the shiniest lure money can buy hangs there and gets ignored
    lx = 200 + 26 * math.sin(t * 1.4); bump = K.pulse(t, UW1[0] + 0.95, 0.05, 0.6)
    lure2d(c, lx - 60 * bump, 560, 1.25, t, rot=8 * math.sin(t * 1.4) - 30 * bump)
    K.sparkles(c, lx - 60 * bump, 590, t, spread=80, n=4, size=30, seed=2)
    # the fish swims in from the right, bumps the lure aside without a look, settles in the middle
    xin = K.lerp(W + 520, W * 0.54, K.ease_out(u / 1.05))
    bob = 16 * math.sin(t * 1.6)
    tongue = K.smooth((t - T_TONGUE) / 0.14)
    pop = K.pulse(t, T_TONGUE, 0.06, 0.35)
    ant = K.pulse(t, T_TONGUE - 0.16, 0.12, 0.16)
    part = None
    for tp, (px, py, pr) in ((T_SKIN, (-80, -10, 120)), (T_FINS, (10, -150, 70)), (T_TAIL, (315, 0, 95))):
        if 0 <= t - tp < 0.6: part = (px, py, pr, t - tp)
    buds = K.clamp((t - T_BUDS) / 0.85)
    sc = 1.38 * (1 + 0.22 * pop - 0.1 * ant)
    catfish(c, xin, 930 + bob, sc, t, lid=0.5 if t < T_TONGUE else 1.0, buds=buds if tongue < 0.5 else 0.0, tongue=tongue,
            wag=K.lerp(1.6, 0.7, K.clamp(u / 1.2)) + 1.3 * tongue, pulse_part=part, squash=0.1 * ant - 0.06 * pop + 0.05 * tongue * math.sin(t * 16),
            rot=-3 + 2 * math.sin(t * 1.1) + 7 * tongue * math.sin(t * 9))
    K.burst(c, xin, 930, t - T_TONGUE, r=560, n=16, col=0xFFFFD0D8, dur=0.32)
    for k, (tp, s_, lx_, ly_, ax, ay) in enumerate(((T_SKIN, 'SKIN', 240, 1125, -150, 60), (T_FINS, 'FINS', 820, 610, 20, -150), (T_TAIL, 'TAIL', 930, 1125, 300, 40))):
        if tp <= t < T_TONGUE - 0.1:
            px, py = xin + ax * sc, 930 + bob + ay * sc; g_ = K.ease_out((t - tp) / 0.15)
            ex_, ey_ = K.lerp(lx_, px, g_), K.lerp(ly_ + bob * 0.5, py, g_)
            c.drawLine(lx_, ly_ + bob * 0.5, ex_, ey_, K.stroke(K.INK, 14)); c.drawLine(lx_, ly_ + bob * 0.5, ex_, ey_, K.stroke(K.CREAM, 6))
            c.drawCircle(ex_, ey_, 15, K.fill(K.INK)); c.drawCircle(ex_, ey_, 9, K.fill(K.CREAM))
            K.label(c, s_, lx_, ly_ + bob * 0.5, t - tp, size=72, rot=(-6, 5, -3)[k])
    # the lick: a huge tongue comes up the glass and leaves it wet
    ul = t - T_LICK
    if ul > 0:
        up = K.ease_out(ul / 0.2)
        if up > 0:
            top = H - up * H * 1.05
            tp_ = skia.Path(); tp_.addRoundRect(skia.Rect.MakeXYWH(40, top, W - 80, H * 1.4), 420, 420)
            c.drawPath(tp_, K.stroke(K.INK, 16)); c.drawPath(tp_, K.fill(0xFFEA7C8C))
            c.drawLine(W / 2, top + 160, W / 2, H, K.stroke(0xFFC2495C, 22))
            for k in range(26):
                rr = random.Random(k)
                c.drawCircle(rr.uniform(120, W - 120), top + rr.uniform(120, 1500), rr.uniform(8, 16), K.fill(0xFFF7A9B4, 0.7))
        wet = K.clamp(ul / 0.2) * (1 - 0.0 * ul)
        c.drawRect(skia.Rect.MakeWH(W, H), K.fill(0xFFDDF6FF, 0.16 * wet))
        for k in range(9):
            rr = random.Random(100 + k); x0 = rr.uniform(80, W - 80); y0 = rr.uniform(200, 1300) + 240 * max(0.0, ul - 0.2) * rr.uniform(0.4, 1.4)
            c.drawLine(x0, y0, x0 + 14, y0 + rr.uniform(60, 220), K.stroke(K.WHITE, rr.uniform(8, 20), 0.34 * wet))


def seg_soup(c, t, u):
    """one flash of what Theo is picturing: the lake as a bowl of soup, the catfish already tucking in"""
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(K.SAND))
    K.focus_lines(c, t, W / 2, 900, a=0.5, col=0xFFD3C79F, inner=640, n=40, seed=9)
    k = 1.0 + 0.06 * K.ease_out(u / 0.6) + 0.12 * K.pulse(u, 0.0, 0.01, 0.2)
    c.save(); c.translate(W / 2, 960); c.scale(k, k); c.rotate(-3)
    c.drawOval(skia.Rect.MakeXYWH(-470, 190, 940, 150), K.fill(0xFF000000, 0.14, MaskFilter=K.blur(18)))
    bowl = skia.Path(); bowl.moveTo(-450, -40); bowl.quadTo(-400, 300, 0, 300); bowl.quadTo(400, 300, 450, -40); bowl.close()
    c.drawPath(bowl, K.stroke(K.INK, 14)); c.drawPath(bowl, K.fill(K.CREAM))
    c.drawRect(skia.Rect.MakeXYWH(-330, 150, 660, 22), K.fill(K.RUST))
    rim = skia.Rect.MakeXYWH(-450, -150, 900, 220)
    c.drawOval(rim, K.stroke(K.INK, 14)); c.drawOval(rim, K.fill(K.CREAM))
    lake = skia.Rect.MakeXYWH(-400, -122, 800, 170)
    c.drawOval(lake, K.fill(0xFF2FA6DC)); c.drawOval(lake, K.stroke(K.INK, 7))
    for j in range(5): c.drawLine(-260 + j * 120, -40 + 18 * math.sin(j * 2.0), -200 + j * 120, -40 + 18 * math.sin(j * 2.0), K.stroke(0xFFE9FBFF, 8, 0.9))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(-500, -700, 1000, 668))
    catfish(c, 30, -40 + 26 * math.sin(u * 15), 0.95, t, lid=1.0, mouth=0.55 + 0.45 * math.sin(u * 15), wag=0.0, rot=64 + 5 * math.sin(u * 7.5))   # slurping
    c.restore()
    c.drawOval(skia.Rect.MakeXYWH(-80, -62, 250, 50), K.stroke(0xFFE9FBFF, 9, 0.9))
    # spoon
    c.save(); c.translate(330 + 26 * math.sin(u * 9), -210); c.rotate(24 + 9 * math.sin(u * 9))
    c.drawRoundRect(skia.Rect.MakeXYWH(-13, -20, 26, 330), 13, 13, K.stroke(K.INK, 12)); c.drawRoundRect(skia.Rect.MakeXYWH(-13, -20, 26, 330), 13, 13, K.fill(0xFFC9CED3))
    c.drawOval(skia.Rect.MakeXYWH(-48, -130, 96, 130), K.stroke(K.INK, 12)); c.drawOval(skia.Rect.MakeXYWH(-48, -130, 96, 130), K.fill(0xFFDDE2E6))
    c.restore()
    for j in range(3):                                             # steam
        st = skia.Path(); x0 = -300 + j * 150
        for q in range(10):
            v = q / 9.0; yy = -210 - v * 250; xx = x0 + math.sin(v * 6 + t * 5 + j) * 30
            st.moveTo(xx, yy) if q == 0 else st.lineTo(xx, yy)
        c.drawPath(st, K.stroke(K.WHITE, 16, 0.85))
    c.restore()
    for j in range(3): K.heart(c, W / 2 - 150 + 150 * j + 20 * math.sin(t * 5 + j), 470 - 260 * ((u * 0.9 + j * 0.33) % 1.0), 46, a=math.sin(math.pi * ((u * 0.9 + j * 0.33) % 1.0)))


_CARD = {}
def _card_img():
    if not _CARD:
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'screens')
        im = Image.open(os.path.join(d, 'muddy.png')).convert('RGBA').crop((0, 100, 1170, 1270))
        _CARD['im'] = skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType)
        _CARD['wh'] = im.size
    return _CARD['im'], _CARD['wh']


def seg_card(c, t, u):
    """the real page (captured from the site), the answer row marked as Nils reads it"""
    im, (iw, ih) = _card_img()
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(K.SAND))
    for k in range(7):                                             # quiet olive rings, drifting
        c.drawCircle(W * (0.1 + 0.16 * k) + 30 * math.sin(t * 0.6 + k), H * (0.12 + 0.13 * ((k * 3) % 7)), 150 + 20 * (k % 3), K.stroke(K.OLIVE, 10, 0.1))
    cw = 930.0; s = cw / iw; ch = ih * s
    t_use = wt(7, 'use'); t_sm = wt(7, 'smelliest')
    zoom = 1.0 + 0.42 * K.smooth((t - t_use + 0.1) / 0.5)
    bx, by, bw, bh = 162 * s, (1097 - 100) * s, 479 * s, 54 * s    # the 'The smelliest you have' text box on the card
    fy = K.lerp(ch / 2, by + bh / 2, K.smooth((t - t_use + 0.1) / 0.5))       # what the zoom centres on
    yin = K.lerp(H + ch, 0.0, K.back(u / 0.38, 1.2)); yout = H * 1.2 * K.ease_in((u - (CARD[1] - CARD[0] - 0.22)) / 0.22)
    c.save(); c.translate(W / 2, 800 + yin + yout); c.rotate(-1.5 + 2.5 * (1 - K.clamp(u / 0.4))); c.scale(zoom, zoom); c.translate(-cw / 2, -fy)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, -86, cw, ch + 86), 34, 34)
    c.drawRRect(rr.makeOffset(0, 16), K.fill(0xFF000000, 0.22, MaskFilter=K.blur(22)))
    c.drawRRect(rr, K.fill(K.CREAM))
    c.save(); c.clipRRect(rr, doAntiAlias=True)
    c.drawImageRect(im, skia.Rect.MakeXYWH(0, 0, cw, ch), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.drawRect(skia.Rect.MakeXYWH(0, -86, cw, 86), K.fill(K.INK))
    c.drawCircle(46, -43, 13, K.fill(K.OLIVE)); K.text(c, 'anglermind.com/guides/channel-catfish-muddy-water', 74, -31, 30, K.CREAM, 'SemiBold', align='l')
    # the marker sweeps over the answer as he says it
    sw = K.smooth((t - t_sm + 0.12) / 0.4)
    if sw > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(bx - 10, by - 6, (bw + 20) * sw, bh + 12), 10, 10, skia.Paint(AntiAlias=True, Color=K.rgba(0xFFFFD84D), BlendMode=skia.BlendMode.kMultiply))
    c.restore(); c.drawRRect(rr, K.stroke(K.INK, 8))
    row = skia.Rect.MakeXYWH(110, by - 78, cw - 220, 176)
    kk = K.pulse(t, t_sm, 0.08, 0.5)
    if t > t_sm - 0.08: c.drawRoundRect(row.makeOutset(6 + 16 * kk, 6 + 16 * kk), 16, 16, K.stroke(K.RUST, 9))
    c.restore()


def seg_uw2(c, t, u):
    """the sock arrives; it is love at first smell"""
    uw_bg(c, t, dark=0.12)
    love = K.clamp((t - T_LOVE) / 0.2); ch = t - T_CHOMP
    # the sock sinks, swaying, trailing its smell
    sy = K.lerp(-200, 760, K.ease_out(u / 1.5)); sx = 330 + 50 * math.sin(t * 2.2)
    fx0, fy0 = 610, 1390
    if ch < 0:
        K.stink(c, sx + 40, sy - 110, t, s=1.3, col=0xFFB7D34A, n=3)
        for k in range(5): K.bubble(c, sx + 60 * math.sin(k * 2.2 + t * 3), sy - 150 - ((t * 240 + k * 90) % 420), 9 + 3 * k, a=0.8)
        c.drawLine(sx, sy - 150, sx - 30, -20, K.stroke(0xFFE8F4F0, 3, 0.7))
        sock2d(c, sx, sy, 1.15, rot=12 * math.sin(t * 2.2))
    # the catfish dozing on the bottom, then very much awake
    if t < T_SNIFF:
        catfish(c, fx0, fy0 + 6 * math.sin(t * 2), 1.0, t, asleep=True, wag=0.15, rot=4)
        for k in range(3):
            ph = (t * 0.6 + k * 0.33) % 1.0
            K.text(c, 'z', fx0 - 300 - 60 * ph, fy0 - 120 - 190 * ph, 50 + 44 * ph, K.WHITE, a=math.sin(math.pi * ph), outline=K.INK, ow=10)
    elif ch < -0.42:
        up = K.back((t - T_SNIFF) / 0.2)
        catfish(c, fx0, fy0 - 60 * up, 1.0 + 0.1 * love, t, lid=1.0, hearts=love, wag=0.5 + 1.5 * love, rot=4 + 24 * up, squash=-0.05 * up)
        if t < T_LOVE:
            for k in range(3): c.drawArc(skia.Rect.MakeXYWH(fx0 - 400 - k * 34, fy0 - 190 - k * 20, 90, 70), 150, 100, False, K.stroke(K.WHITE, 9, 0.9 * K.pulse(t, T_SNIFF + 0.1 * k, 0.05, 0.3)))
        for k in range(6):
            hu = t - T_LOVE - 0.07 * k
            if hu > 0: K.heart(c, fx0 - 260 + 90 * math.sin(k * 2.4) + 30 * math.sin(t * 5 + k), fy0 - 230 - 420 * hu, 30 + 8 * (k % 3), a=K.clamp(1.6 - hu * 1.5), rot=14 * math.sin(t * 6 + k))
    else:
        # wind-up (squash back), then the rush to the sock and the chomp
        v = K.clamp((ch + 0.42) / 0.26); w_ = K.ease_in(K.clamp((ch + 0.16) / 0.16))
        px = K.lerp(fx0 + 70 * K.smooth(v), sx + 150, w_); py = K.lerp(fy0 - 60 + 30 * K.smooth(v), sy + 10, w_)
        if ch < 0:
            K.trail(c, [(K.lerp(px, fx0, k / 6.0), K.lerp(py, fy0 - 60, k / 6.0)) for k in range(7)] if w_ > 0.05 else [], w0=70, a=0.5)
            catfish(c, px, py, 1.12, t, lid=1.0, hearts=1.0, mouth=K.clamp(w_ * 1.3), wag=2.4, rot=K.lerp(28, 52, w_), squash=0.16 * K.smooth(v) * (1 - w_) - 0.14 * w_)
        else:
            ex = K.ease_in(ch / 0.32)
            catfish(c, px + 1500 * ex, py - 240 * ex, 1.2, t, lid=0.2, hearts=0.0, mouth=0.0, wag=3.0, rot=-8, squash=-0.12)
            c.drawLine(px + 1500 * ex - 330, py - 240 * ex + 30, -40, py - 600, K.stroke(K.WHITE, 5, 0.9))
            K.burst(c, sx + 60, sy, ch, r=420, n=16, dur=0.3)
            for k in range(12):
                rr = random.Random(k); K.bubble(c, sx + rr.uniform(-240, 240) + 300 * ch * rr.uniform(-1, 1), sy + rr.uniform(-200, 200) - 500 * ch, rr.uniform(10, 30), a=K.clamp(1 - ch * 2.2))
            if 0.0 <= ch < 0.3: K.label(c, 'CHOMP', W / 2, 520, ch, size=170, rot=-7)


def seg_boot(c, t, u):
    """the idea: one boot comes off with a pop and the sock under it is alive with smell"""
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(K.SAND))
    K.focus_lines(c, t, W / 2, 1000, a=0.55, col=0xFFD3C79F, inner=560, n=40, seed=4)
    pop = K.ease_out((u - 0.1) / 0.22) if u > 0.1 else 0.0
    wig = math.sin(u * 30) * 10 * (1 - pop) * K.clamp(u / 0.1)            # the tug before it lets go
    # the foot in its sock, toes wiggling, under where the boot was
    c.save(); c.translate(W / 2 - 70, 1130); c.scale(2.3, 2.3); c.rotate(-8 + 5 * math.sin(u * 22) * pop)
    c.drawRect(skia.Rect.MakeXYWH(-40, -420, 80, 310), K.fill(0xFF27375E)); c.drawRect(skia.Rect.MakeXYWH(-40, -420, 80, 310), K.stroke(K.INK, 5))
    c.restore()
    sock2d(c, W / 2 - 70, 1130, 2.3, rot=-8 + 5 * math.sin(u * 22) * pop)
    if pop > 0.3:
        K.stink(c, W / 2 + 40, 1010, t, s=2.6, col=0xFF8FA83A, n=4)
        K.flies(c, W / 2 + 60, 1150, t, s=2.4)
    # the boot flying off, up and to the right
    bx = W / 2 - 70 + 20 + pop * 330 + wig; by_ = 1150 - pop * 640; br = pop * 38
    c.save(); c.translate(bx, by_); c.rotate(br); c.scale(2.3 * (1 + 0.1 * K.pulse(u, 0.1, 0.03, 0.2)), 2.3)
    b = skia.Path(); b.moveTo(-52, -210); b.lineTo(52, -210); b.lineTo(54, 40); b.quadTo(60, 70, 110, 72); b.quadTo(178, 76, 178, 122)
    b.lineTo(178, 150); b.lineTo(-58, 150); b.close()
    if pop < 1.0 or True:
        c.drawPath(b, K.stroke(K.INK, 9)); c.drawPath(b, K.fill(0xFF3E7A3A))
        c.drawRect(skia.Rect.MakeXYWH(-58, 128, 236, 22), K.fill(0xFF27482A)); c.drawRect(skia.Rect.MakeXYWH(-52, -210, 104, 30), K.fill(0xFF2F5F2E))
        c.drawPath(b, K.stroke(K.INK, 4))
    c.restore()
    if u > 0.1:
        K.burst(c, W / 2 - 40, 900, u - 0.1, r=520, n=16, col=K.WHITE, dur=0.3)
        K.label(c, 'POP!', W / 2 - 200, 560, u - 0.1, size=150, rot=-9)


SEGS = [(UW1[0], UW1[1], seg_uw1), (SOUP[0], SOUP[1], seg_soup), (CARD[0], CARD[1], seg_card), (BOOT[0], BOOT[1], seg_boot), (UW2[0], UW2[1], seg_uw2)]


def cap_y(t):
    if CARD[0] <= t < CARD[1]: return 0.845
    if te(8) - 1.75 <= t < BOOT[1]: return None                       # off his face while he ducks for the boot
    if SOUP[0] <= t < SOUP[1]: return 0.80
    if t >= T_URL - 0.05: return None                              # the address is on its own pill
    if T_SKI0 - 0.1 <= t < ts(11) - 0.15: return 0.2               # the ski run owns the middle of the frame
    return 0.70


# ------------------------------------------------------------------------------------------------ camera hits
HITS = [(T_SHINY, 0.10, 10), (T_MILE + 0.05, 0.07, 6), (T_SOUP, 0.14, 14), (T_IDEA, 0.06, 0), (BOOT[0] + 0.12, 0.08, 12), (BOOT[1] + 0.04, 0.12, 12), (T_TONGUE, 0.08, 10),
        (T_LICK + 0.05, 0.0, 12), (wt(9, 'No'), 0.06, 0), (T_REL, 0.05, 8), (T_PLOP, 0.03, 5), (T_CHOMP, 0.12, 16), (T_YANK + 0.12, 0.10, 16), (te(11) + 0.3, 0.06, 0)]


def cam(t):
    in2d = any(a <= t < b for a, b, _ in SEGS)
    z = 1.0 if in2d else 1.035
    dx = dy = 0.0
    if UW1[0] <= t < UW1[1]: z += 0.14 * K.smooth((t - ts(5)) / 2.6)        # a slow push on 'the whole fish'
    if not in2d:                                                   # handheld: the 3D shots breathe a little
        dx, dy = 7.0 * K.noise(t * 1.1, 1.0), 6.0 * K.noise(t * 0.9, 4.0)
    for th, zk, sh in HITS:
        p = K.pulse(t, th, 0.04, 0.34)
        if p > 0:
            z += zk * p
            if sh:
                R = random.Random(int(t * 60) * 7 + int(th * 10))
                dx += R.uniform(-1, 1) * sh * p; dy += R.uniform(-1, 1) * sh * p
    out = dict(zoom=z, dx=dx, dy=dy)
    if UW1[0] <= t < UW1[1]: out.update(cx=W * 0.54, cy=930)
    name = A.shot(t)[1]
    if not in2d and name == 'ski_follow':                          # start punched in on him, ease out as he comes at the lens
        sx_, sy_, ss_ = A('ski', t); out.update(zoom=z * K.lerp(2.1, 1.0, K.smooth((t - A.shot(t)[0]) / 1.0)), cx=sx_, cy=sy_ - 2 * ss_)
    if not in2d and name.startswith('theo'):
        hx, hy, _ = A('theo_head', t); out.update(cx=hx, cy=hy)
    elif not in2d and name.startswith('nils'):
        hx, hy, _ = A('nils_head', t); out.update(cx=hx, cy=hy)
    return out


# ------------------------------------------------------------------------------------------------ effects on the 3D shots
def world(c, t, A):
    start, name = A.shot(t)
    if name in ('lure_ecu', 'theo_low'):
        x, y, s = A('lure', t)
        K.sparkles(c, x, y, t, spread=1.1 * s, n=6, size=0.5 * s, seed=1)
        g = K.pulse(t, T_SHINY, 0.05, 0.5)
        if g > 0: K.star4(c, x, y, 5.5 * s * g, rot=40 * g)
        K.burst(c, x, y, t - T_SHINY, r=3.6 * s, n=14, col=0xFFFFF3B0, dur=0.3)
        if name == 'theo_low': K.focus_lines(c, t, x, y, a=0.8 * (1 - K.clamp((t - T_SHINY) / 0.55)), inner=5.0 * s)
    if name == 'two_a':
        x, y, s = A('lure', t); K.sparkles(c, x, y, t, spread=1.0 * s, n=4, size=0.55 * s, seed=1)
    if name == 'theo_soup':
        hx, hy, s = A('theo_head', t)
        K.focus_lines(c, t, hx, hy + 0.5 * s, a=0.85 * K.pulse(t, T_SOUP, 0.04, 0.5), inner=5.2 * s, col=0xFFFFFFFF)
        for k, tq in enumerate((wt(6, 'lake') + 0.1, wt(6, 'just') + 0.1)):
            K.text(c, '?', hx + (2.4 + 0.9 * k) * s, hy - (1.9 + 0.5 * k) * s, 1.5 * s * K.back((t - tq) / 0.14) if t > tq else 0.1, K.CREAM,
                   outline=K.INK, ow=14, a=1.0 if tq < t < T_SOUP else 0.0)
    if name == 'theo_think':
        hx, hy, s = A('theo_head', t)
        for k, tq in enumerate((ts(8) + 0.35, ts(8) + 0.75, ts(8) + 1.1)):
            if tq < t < T_IDEA:
                K.text(c, '?', hx + (-2.6 + 2.6 * k) * s, hy - (2.4 + 0.5 * (k % 2)) * s, 1.3 * s * K.back((t - tq) / 0.14), K.CREAM, outline=K.INK, ow=14)
        if t >= T_IDEA:
            K.burst(c, hx, hy - 2.6 * s, t - T_IDEA, r=2.6 * s, n=10, col=0xFFFFE27A, dur=0.3)
            if t - T_IDEA < 0.45: K.text(c, '!', hx, hy - 2.0 * s - 0.6 * s * K.back((t - T_IDEA) / 0.14), 2.6 * s, 0xFFFFD84D, outline=K.INK, ow=16)
    if name == 'theo_sock':
        x, y, s = A('sock', t)
        K.focus_lines(c, t, x, y, a=0.8 * (1 - K.clamp((t - BOOT[1] - 0.15) / 0.5)), inner=4.6 * s, col=0xFFE9F5B8)
        K.stink(c, x, y - 0.8 * s, t, s=s / 55.0); K.flies(c, x, y, t, s=s / 60.0)
        K.burst(c, x, y, t - (BOOT[1] + 0.02), r=3.4 * s, n=12, col=0xFFDDEB8A, dur=0.3)
    if name == 'cast_wide':
        if T_REL < t < T_PLOP:
            pts = [A('sock', t - k / 60.0)[:2] for k in range(0, 9)]
            K.trail(c, pts, w0=20, a=0.85)
        lx, ly, ls = A('land', t)
        K.splash(c, lx, ly, t - T_PLOP, s=max(0.5, ls / 14.0))
    if name == 'yank':
        fx, fy, s = A('theo_feet', T_YANK + 0.1)
        K.burst(c, fx, fy - 1.0 * s, t - (T_YANK + 0.12), r=4.0 * s, n=12, dur=0.3)
        if t > T_YANK + 0.12: K.focus_lines(c, t, fx, fy - 6 * s, a=0.7 * (1 - K.clamp((t - T_YANK - 0.12) / 0.4)), inner=9 * s)
    if name == 'ski_follow':
        x, y, s = A('ski', t); fy = y + 3.2 * s                    # boots on the water
        K.focus_lines(c, t, x, y - 4 * s, a=0.45, inner=13 * s)
        R = random.Random(5)
        for k in range(60):                                        # two fans of spray off the boots, and the wake behind
            ph = (t * R.uniform(2.2, 3.4) + R.random()) % 1.0; sd_ = -1 if k % 2 else 1
            px = x + sd_ * (1.0 + 6.5 * ph) * s * R.uniform(0.6, 1.2); py = fy - math.sin(math.pi * ph) * R.uniform(1.5, 5.5) * s + 0.6 * s
            c.drawCircle(px, py, s * R.uniform(0.25, 0.7) * (1 - ph * 0.7), K.fill(K.WHITE, 0.95 * (1 - ph)))
        for sd_ in (-1, 1):
            w_ = skia.Path(); w_.moveTo(x + sd_ * 0.8 * s, fy); w_.quadTo(x + sd_ * 5 * s, fy - 1.2 * s, x + sd_ * 13 * s, fy - 2.2 * s + 0.5 * s * math.sin(t * 20))
            c.drawPath(w_, K.stroke(K.WHITE, 0.55 * s, 0.9))
        c.drawOval(skia.Rect.MakeXYWH(x - 2.6 * s, fy - 0.5 * s, 5.2 * s, 1.3 * s), K.fill(K.WHITE, 0.95))
    if name == 'end_lure':
        x, y, s = A('lure', t)
        s = min(s, 34.0)
        K.sparkles(c, x, y, t, spread=2.6 * s, n=5, size=0.8 * s, seed=3)
        g = K.pulse(t, te(11) + 0.3, 0.06, 0.6)
        if g > 0: K.star4(c, x, y - 1.5 * s, 4.0 * s * g, rot=40 * g)


def screen(c, t, A):
    K.flash(c, 0.5 * K.pulse(t, T_SHINY, 0.02, 0.14)); K.flash(c, 0.55 * K.pulse(t, T_CHOMP, 0.02, 0.14)); K.flash(c, 0.4 * K.pulse(t, T_TONGUE, 0.02, 0.12), 0xFFFFD0D8)
    K.flash(c, 0.35 * K.pulse(t, te(11) + 0.3, 0.02, 0.3))
    if t >= T_URL:                                                 # where to go, said and shown
        u = t - T_URL; k = K.back(u / 0.2)
        c.save(); c.translate(W / 2, H * 0.245); c.scale(k, k); c.rotate(-2 + 1.0 * math.sin(t * 2.2))
        w = K.text_w('anglermind.com', 92) + 90
        K.pill(c, 0, 0, w, 150, K.OLIVE, outline=K.INK, ow=10); K.text(c, 'anglermind.com', 0, 32, 92, K.CREAM)
        c.restore()
        K.label(c, 'free', W / 2 + w / 2 - 40, H * 0.245 - 86, u - 0.25, size=48, rot=9)


# ------------------------------------------------------------------------------------------------ sound cues (skits/v2/mix2.py)
def sound():
    """(time, clip, level dB relative to the voice peak, options)"""
    ev = [
        (0.0, 'sparkle_a', -9, {}), (T_SHINY - 0.02, 'impact_a', -8, dict(dur=1.2)), (T_SHINY, 'sparkle_b', -5, {}),
        (wt(1, 'buy'), 'boing_a', -14, {}),
        (ts(2) - 0.2, 'whoosh_a', -14, {}),
        (T_MILE, 'whoosh_b', -8, {}),
        (wt(3, 'away') + 0.45, 'slurp_b', -5, dict(norm=True)),
        (UW1[0] - 0.06, 'whoosh_a', -9, {}), (UW1[0], 'underwater_b', -15, dict(dur=UW1[1] - UW1[0], fade=0.25)),
        (UW1[0] + 0.95, 'boing_b', -12, dict(dur=0.7)),
        (T_SKIN, 'bubble_a', -6, {}), (T_FINS, 'bubble_b', -6, {}), (T_TAIL, 'bubble_a', -5, dict(rate=0.85)),
        (T_TONGUE - 0.02, 'impact_b', -7, dict(dur=1.4)), (T_LICK - 0.02, 'lick_b', -2, dict(norm=True)),
        (UW1[1] - 0.05, 'whoosh_b', -10, {}),
        (T_SOUP - 0.03, 'sting_a', -6, {}), (SOUP[0], 'impact_a', -9, dict(dur=1.0)),
        (CARD[0], 'card_a', -4, dict(norm=True)), (wt(7, 'smelliest') - 0.1, 'marimba_a', -11, dict(dur=1.6)),
        (CARD[1] - 0.2, 'whoosh_a', -12, {}),
        (ts(8) + 0.35, 'bubble_b', -12, dict(rate=1.3)), (ts(8) + 0.75, 'bubble_b', -12, dict(rate=1.5)), (ts(8) + 1.1, 'bubble_b', -12, dict(rate=1.7)),
        (T_IDEA, 'sparkle_b', -8, dict(dur=0.8)), (T_IDEA + 0.3, 'whoosh_b', -11, {}),
        (BOOT[0] + 0.1, 'bootpop_a', -3, dict(dur=1.2, tail=True)),
        (BOOT[1], 'sting_b', -5, {}), (BOOT[0] + 0.2, 'flies_a', -11, dict(dur=te(9) - BOOT[0], fade=0.3)),
        (ts(9) - 0.5, 'scratch_a', -9, {}),
        (te(9) + 0.3, 'cast_b', -4, dict(norm=True)), (T_PLOP, 'plop_a', -3, dict(norm=True)),
        (UW2[0], 'underwater_a', -13, dict(dur=UW2[1] - UW2[0], fade=0.2)), (T_SNIFF, 'bubble_a', -9, dict(rate=0.7)),
        (T_LOVE - 0.05, 'choir_a', -6, dict(dur=0.95, fade=0.15)), (T_CHOMP - 0.16, 'whoosh_b', -7, {}), (T_CHOMP - 0.02, 'chomp_b', -1, {}),
        (T_YANK - 0.05, 'drag_a', -3, dict(norm=True, dur=2.6, fade=0.4)), (T_YANK + 0.1, 'thump_a', -5, {}), (T_YANK + 0.14, 'whoosh_a', -5, {}),
        (T_SKI0, 'skim_a', -6, dict(dur=2.6, fade=0.5)),
        (T_SKI1 - 0.05, 'slurp_a', -6, dict(norm=True)),
        (T_URL, 'marimba_b', -9, {}), (te(11) + 0.28, 'sparkle_a', -6, {}),
    ]
    amb = [(0.0, UW1[0], 'lake_a', -21), (UW1[1], UW2[0], 'lake_a', -21), (UW2[1], TL['total'], 'lake_a', -21)]
    # music: where the bed plays; it drops out for the fact cutaways' hits and before the punchlines
    music = dict(fx_gain=4.0, stops=[(T_SOUP - 0.25, SOUP[1]), (ts(9) - 0.5, te(9) + 0.25), (UW2[0], T_CHOMP)], duck=-8,
                 voice_gain=[(wt(8, 'Smelliest') - 0.05, wt(8, 'My') - 0.25, 6.0), (ts(11) - 0.05, wt(11, 'anglermind') - 0.1, 3.0)])
    return ev, amb, music
