"""Drawing helpers shared by the v2 sketches' edit files. An edit file loads it with
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared2d.py')).read(), globals())
so K, W, H, TL and A are the edit's own."""
import math, os, random
import numpy as np
import skia
from PIL import Image

_BODY_FLAT = [(-318, 18), (-306, -40), (-215, -84), (-60, -100), (110, -66), (250, -30),        # broad flat head, square tail
              (330, -80), (346, 0), (330, 80),
              (250, 30), (120, 72), (-60, 108), (-222, 92), (-306, 56)]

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


def catfish(c, x, y, s, t, flip=False, lid=0.55, buds=0.0, tongue=0.0, hearts=0.0, mouth=0.0, wag=1.0, asleep=False, rot=0.0, pulse_part=None, squash=0.0,
            kind='channel', glow=0.0, cape=0.0):
    """our own catfish, head to the left. buds 0..1 = how many taste buds have popped; tongue 0..1 = it turns into one."""
    def dfm(px, py):
        k = max(0.0, (px + 120) / 440.0)
        return px, py + math.sin(t * 7.0 * wag - px * 0.012) * 26 * k * k * wag
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if flip else s, s); c.scale(1 + squash, 1 - squash)
    pts = [dfm(*p) for p in (_BODY_FLAT if kind == 'flathead' else _BODY)]
    body = skia.Path(); body.moveTo(*pts[0])
    body.cubicTo(*pts[1], *pts[2], *pts[3]); body.quadTo(*pts[4], *pts[5])
    body.lineTo(*pts[6]); body.quadTo(pts[7][0] - 20, pts[7][1], *pts[7]); body.lineTo(*pts[8]); body.lineTo(*pts[9])
    body.quadTo(*pts[10], *pts[11]); body.cubicTo(*pts[12], *pts[13], *pts[0]); body.close()
    def mixc(a, b, u):
        return 0xFF000000 | (int(K.lerp((a >> 16) & 255, (b >> 16) & 255, u)) << 16) | (int(K.lerp((a >> 8) & 255, (b >> 8) & 255, u)) << 8) | int(K.lerp(a & 255, b & 255, u))
    back_c = mixc(0xFF6F7F4C, 0xFFE7707F, tongue); belly_c = mixc(0xFFE9E0B8, 0xFFF4A3AC, tongue); fin_c = mixc(0xFF566238, 0xFFCF5567, tongue)
    if kind == 'flathead': back_c, belly_c, fin_c = 0xFF9A7A34, 0xFFEBD992, 0xFF74592A
    if cape > 0:                                                    # a vampire cape flapping behind it
        cp = skia.Path(); fl_ = 30 * math.sin(t * 9)
        cp.moveTo(-170, -95); cp.cubicTo(20, -330 - fl_, 260, -300 + fl_, 380, -150 - fl_ * 0.5); cp.lineTo(330, -60); cp.lineTo(260, -120); cp.lineTo(200, -40)
        cp.lineTo(120, -110); cp.lineTo(40, -30); cp.lineTo(-40, -100); cp.close()
        c.save(); c.scale(1.0, cape); c.drawPath(cp, K.stroke(K.INK, 11)); c.drawPath(cp, K.fill(0xFF2A1430)); c.restore()
    # fins behind the body
    fl = math.sin(t * 5.0) * 10
    for fin in ([(-70, -100), (0, -178 - fl * 0.4), (78, -84)], [(170, -50), (205, -82), (226, -34)], [(110, 66), (170, 122 + fl * 0.5), (212, 40)]):
        f = skia.Path(); f.moveTo(*dfm(*fin[0])); f.quadTo(*dfm(fin[1][0] - 20, fin[1][1]), *dfm(*fin[1])); f.lineTo(*dfm(*fin[2])); f.close()
        c.drawPath(f, K.stroke(K.INK, 10)); c.drawPath(f, K.fill(fin_c))
    c.drawPath(body, K.stroke(K.INK, 11)); c.drawPath(body, K.fill(back_c))
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(-360, 30, 640, 150), K.fill(belly_c))
    if kind == 'flathead':                                          # mottled blotches
        for bx_, by_, br_ in ((-160, -60, 34), (-40, -78, 40), (80, -50, 30), (190, -30, 26), (-90, -20, 22), (30, -10, 26), (150, 10, 18)):
            c.drawOval(skia.Rect.MakeXYWH(*dfm(bx_ - br_, by_ - br_ * 0.7), br_ * 2, br_ * 1.4), K.fill(0xFF5E4A22, 0.75))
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
    if kind == 'flathead':
        jw = skia.Path(); jw.moveTo(-318, 26); jw.quadTo(-300, 54, -230, 52); jw.lineTo(-226, 40); jw.close(); c.drawPath(jw, K.stroke(K.INK, 8)); c.drawPath(jw, K.fill(belly_c))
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
        if glow > 0: c.drawCircle(ex, ey, 70 * glow, K.fill(0xFFFFE27A, 0.5 * glow, MaskFilter=K.blur(20)))
        c.drawCircle(ex, ey, 25, K.fill(K.INK)); c.drawCircle(ex, ey, 19, K.fill(0xFFFFE27A if glow > 0.5 else K.WHITE))
        if asleep:
            c.drawCircle(ex, ey, 19, K.fill(back_c)); c.drawArc(skia.Rect.MakeXYWH(ex - 16, ey - 12, 32, 22), 20, 140, False, K.stroke(K.INK, 6))
        else:
            c.drawCircle(ex - 4, ey + 2, 9, K.fill(K.INK))
            if lid < 0.98:
                c.save(); c.clipRect(skia.Rect.MakeXYWH(ex - 30, ey - 30, 60, 60 * (1 - lid) * 0.9)); c.drawCircle(ex, ey, 20, K.fill(back_c)); c.restore()
                c.drawLine(ex - 22, ey - 24 + 54 * (1 - lid) * 0.9, ex + 22, ey - 24 + 54 * (1 - lid) * 0.9, K.stroke(K.INK, 6))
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




def theo2d(c, x, y, s, t, rot=0.0, scream=1.0):
    """our Theo, drawn: yellow raincoat, teal beanie, mouth open"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for sd in (-1, 1):                                             # flailing arms
        a = math.radians(-120 * sd + 25 * math.sin(t * 14 + sd))
        c.drawLine(sd * 40, -10, sd * 40 + 120 * math.sin(a), -10 - 120 * math.cos(a), K.stroke(K.INK, 40)); c.drawLine(sd * 40, -10, sd * 40 + 120 * math.sin(a), -10 - 120 * math.cos(a), K.stroke(0xFFE7B62C, 28))
    for sd in (-1, 1):
        lg = 20 * math.sin(t * 16 + sd)
        c.drawLine(sd * 26, 120, sd * 40 + lg, 230, K.stroke(K.INK, 38)); c.drawLine(sd * 26, 120, sd * 40 + lg, 230, K.stroke(0xFF2B3D6B, 26))
        c.drawCircle(sd * 40 + lg, 236, 24, K.fill(0xFF3E7A3A))
    body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -40, 140, 180), 50, 50)
    c.drawRRect(body, K.stroke(K.INK, 12)); c.drawRRect(body, K.fill(0xFFE7B62C))
    c.drawCircle(0, -110, 78, K.fill(K.INK)); c.drawCircle(0, -110, 70, K.fill(0xFFE9B48A))
    hat = skia.Path(); hat.moveTo(-74, -126); hat.quadTo(0, -230, 74, -126); hat.close()
    c.drawPath(hat, K.stroke(K.INK, 10)); c.drawPath(hat, K.fill(0xFF2E8A86)); c.drawRect(skia.Rect.MakeXYWH(-76, -136, 152, 22), K.fill(0xFF23706D))
    for sd in (-1, 1): c.drawCircle(sd * 26, -112, 15, K.fill(K.WHITE)); c.drawCircle(sd * 26, -112, 7, K.fill(K.INK))
    c.drawOval(skia.Rect.MakeXYWH(-20, -88, 40, 30 + 22 * scream), K.fill(0xFF5A1E2A)); c.drawOval(skia.Rect.MakeXYWH(-20, -88, 40, 30 + 22 * scream), K.stroke(K.INK, 6))
    c.restore()


def minnow(c, x, y, s, t, flip=False, a=1.0):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    wag = 14 * math.sin(t * 22)
    p = skia.Path(); p.moveTo(-60, 0); p.quadTo(-20, -26, 40, -6); p.lineTo(70, -24 + wag * 0.4); p.lineTo(64, 0); p.lineTo(70, 24 + wag * 0.4); p.lineTo(40, 6); p.quadTo(-20, 26, -60, 0); p.close()
    c.drawPath(p, K.stroke(K.INK, 7, a)); c.drawPath(p, K.fill(0xFFB9C4C8, a))
    c.drawLine(-40, 4, 40, 2, K.stroke(0xFF7A8C92, 5, a)); c.drawCircle(-38, -4, 6, K.fill(K.INK, a))
    c.restore()


def night_bg(c, t, k=1.0):
    """a moonlit sky gradient with stars; k fades it in over a day sky already drawn"""
    sh = skia.GradientShader.MakeLinear(points=[(0, 0), (0, H)], colors=[0xFF101A3A, 0xFF23365E, 0xFF2F4B6E], positions=[0.0, 0.6, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh, Alphaf=k))
    R = random.Random(21)
    for j in range(40):
        c.drawCircle(R.uniform(0, W), R.uniform(0, H * 0.55), R.uniform(2, 5), K.fill(K.WHITE, k * (0.5 + 0.5 * math.sin(t * 3 + j))))


def night_grade(c, t, k=1.0, moon=(170, 300)):
    """turn a lit 3D day frame into night: a navy multiply, a cool lift, the moon"""
    if k <= 0: return
    big = skia.Rect.MakeXYWH(-W, -H, 3 * W, 3 * H)
    c.drawRect(big, skia.Paint(AntiAlias=True, Color=K.rgba(0xFF4A5C94, k), BlendMode=skia.BlendMode.kMultiply))
    c.drawRect(big, skia.Paint(AntiAlias=True, Color=K.rgba(0xFF0E1A3C, 0.18 * k), BlendMode=skia.BlendMode.kScreen))
    if moon:
        c.drawCircle(moon[0], moon[1], 150, K.fill(0xFFE9F0FF, 0.25 * k, MaskFilter=K.blur(40)))
        c.drawCircle(moon[0], moon[1], 70, K.fill(0xFFF4F1DE, k))


def lantern_glow(c, x, y, r, k=1.0):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=K.rgba(0xFFFFB45A, 0.35 * k), MaskFilter=K.blur(r * 0.4), BlendMode=skia.BlendMode.kScreen))


_CARDS = {}
def card_img(name, y0, y1):
    key = (name, y0, y1)
    if key not in _CARDS:
        d = os.path.join(EDIT_DIR, 'screens')
        im = Image.open(os.path.join(d, name)).convert('RGBA').crop((0, y0, 1170, y1))
        _CARDS[key] = (skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType), im.size)
    return _CARDS[key]


def site_card(c, t, u, dur, png, y0, y1, url, marks, focus=None):
    """the real page as a card. marks: [(t_on, (x, y, w, h) in screenshot px)] get a highlighter sweep and a rust ring.
    focus: [(t, y in screenshot px, zoom)] keys the zoom target."""
    im, (iw, ih) = card_img(png, y0, y1)
    c.drawRect(skia.Rect.MakeWH(W, H), K.fill(K.SAND))
    for k in range(7):
        c.drawCircle(W * (0.1 + 0.16 * k) + 30 * math.sin(t * 0.6 + k), H * (0.12 + 0.13 * ((k * 3) % 7)), 150 + 20 * (k % 3), K.stroke(K.OLIVE, 10, 0.1))
    cw = 930.0; s = cw / iw; ch = ih * s
    fy, zoom = ch / 2, 1.0
    for tk, yk, zk in (focus or []):
        g = K.smooth((t - tk + 0.1) / 0.5)
        fy = K.lerp(fy, (yk - y0) * s, g); zoom = K.lerp(zoom, zk, g)
    yin = K.lerp(H + ch, 0.0, K.back(u / 0.38, 1.2)); yout = H * 1.2 * K.ease_in((u - (dur - 0.22)) / 0.22)
    c.save(); c.translate(W / 2, 800 + yin + yout); c.rotate(-1.5 + 2.5 * (1 - K.clamp(u / 0.4))); c.scale(zoom, zoom); c.translate(-cw / 2, -fy)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, -86, cw, ch + 86), 34, 34)
    c.drawRRect(rr.makeOffset(0, 16), K.fill(0xFF000000, 0.22, MaskFilter=K.blur(22)))
    c.drawRRect(rr, K.fill(K.CREAM))
    c.save(); c.clipRRect(rr, doAntiAlias=True)
    c.drawImageRect(im, skia.Rect.MakeXYWH(0, 0, cw, ch), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.drawRect(skia.Rect.MakeXYWH(0, -86, cw, 86), K.fill(K.INK))
    c.drawCircle(46, -43, 13, K.fill(K.OLIVE)); K.text(c, url, 74, -31, 30 if len(url) < 52 else 26, K.CREAM, 'SemiBold', align='l')
    for m in marks:
        tm, (bx, by, bw, bh) = m[0], m[1]
        sw = K.smooth((t - tm + 0.12) / 0.4)
        if sw > 0:
            c.drawRoundRect(skia.Rect.MakeXYWH(bx * s - 10, (by - y0) * s - 6, (bw * s + 20) * sw, bh * s + 12), 10, 10,
                            skia.Paint(AntiAlias=True, Color=K.rgba(0xFFFFD84D), BlendMode=skia.BlendMode.kMultiply))
    c.restore(); c.drawRRect(rr, K.stroke(K.INK, 8))
    for m in marks:
        tm, (bx, by, bw, bh) = m[0], m[1]
        pt, pb = m[2] if len(m) > 2 else (60, 50)                 # ring padding above and below the marked text
        if t > tm - 0.08:
            kk = K.pulse(t, tm, 0.08, 0.5)
            row = skia.Rect.MakeXYWH(max(14.0, bx * s - 40), (by - y0) * s - pt, cw - 2 * max(14.0, bx * s - 40), bh * s + pt + pb)
            c.drawRoundRect(row.makeOutset(6 + 16 * kk, 6 + 16 * kk), 16, 16, K.stroke(K.RUST, 9))
    c.restore()


def url_pill(c, t, t0):
    if t < t0: return
    u = t - t0; k = K.back(u / 0.2)
    c.save(); c.translate(W / 2, H * 0.245); c.scale(k, k); c.rotate(-2 + 1.0 * math.sin(t * 2.2))
    w = K.text_w('anglermind.com', 92) + 90
    K.pill(c, 0, 0, w, 150, K.OLIVE, outline=K.INK, ow=10); K.text(c, 'anglermind.com', 0, 32, 92, K.CREAM)
    c.restore()
    K.label(c, 'free', W / 2 + w / 2 - 40, H * 0.245 - 86, u - 0.25, size=48, rot=9)


def hits_cam(t, segs, hits, extra=None):
    in2d = any(a <= t < b for a, b, _ in segs)
    z = 1.0 if in2d else 1.035
    dx = dy = 0.0
    if not in2d:
        dx, dy = 7.0 * K.noise(t * 1.1, 1.0), 6.0 * K.noise(t * 0.9, 4.0)
    for th, zk, sh in hits:
        p = K.pulse(t, th, 0.04, 0.34)
        if p > 0:
            z += zk * p
            if sh:
                R = random.Random(int(t * 60) * 7 + int(th * 10))
                dx += R.uniform(-1, 1) * sh * p; dy += R.uniform(-1, 1) * sh * p
    out = dict(zoom=z, dx=dx, dy=dy)
    if not in2d:
        name = A.shot(t)[1]
        if name.startswith('theo'):
            hx, hy, _ = A('theo_head', t); out.update(cx=hx, cy=hy)
        elif name.startswith('nils'):
            hx, hy, _ = A('nils_head', t); out.update(cx=hx, cy=hy)
    return in2d, out
