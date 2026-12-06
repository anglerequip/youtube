"""Sketch v2 compositor: the 2D layer over the 3D sketch frames (docs/styles/SKETCH_V2.md).

  python3 comp.py <edit.py> <frames_dir> <tracks.json> <timeline.json> <out.mp4> [--audio mix.wav] [--range a,b]
                  [--scale 0.5] [--stills t1,t2,... <dir>]

It draws every output frame at 60 fps: a 3D frame (or a fully drawn 2D cutaway), camera effects on top of it (punch-in,
shake, handheld drift, hit-stop), effects that stick to things in the 3D picture through the anchor tracks, then
screen-space effects and the captions. The edit file is plain Python and uses the helpers below.

An edit file defines:
  SEGS            [(t0, t1, fn(c, t, u))]      stretches drawn entirely in 2D (cutaways, the site card)
  cam(t)          -> dict(zoom, cx, cy, dx, dy, hold)   optional camera effect on the base picture
  world(c, t, A)  effects drawn in picture space (they move with punch-ins and shakes); A(name, t) -> (x, y, s)
  screen(c, t, A) effects drawn on top, in screen space
  EMPH            words that get the highlight pill in captions, besides the ones written in capitals
  cap_y(t)        caption height as a share of the frame (default 0.70); return None to hide them
"""
import bisect, glob, json, math, os, random, subprocess, sys
import numpy as np
import skia
from PIL import Image

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'fonts')
TF = {k: skia.Typeface.MakeFromFile(os.path.join(FONTS, f'Sora-{k}.ttf')) for k in ('ExtraBold', 'Bold', 'SemiBold')}
# brand colours (site tokens)
OLIVE, SAND, CREAM, INK, RUST, TEAL = 0xFF748C3F, 0xFFE2D9BA, 0xFFF2EDD9, 0xFF232B1C, 0xFFB6552A, 0xFF4C7680
WHITE = 0xFFFFFFFF


def rgba(col, a=1.0):
    return skia.Color((col >> 16) & 255, (col >> 8) & 255, col & 255, int(max(0.0, min(1.0, a)) * ((col >> 24) & 255)))


def fill(col, a=1.0, **kw):
    return skia.Paint(AntiAlias=True, Color=rgba(col, a), **kw)


def stroke(col, w, a=1.0, **kw):
    return skia.Paint(AntiAlias=True, Color=rgba(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **kw)


def blur(sigma):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma)


# ------------------------------------------------------------------------------------------------ easing
def clamp(u, a=0.0, b=1.0): return max(a, min(b, u))
def lerp(a, b, u): return a + (b - a) * u
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def ease_in(u): u = clamp(u); return u ** 3
def back(u, s=1.9):
    u = clamp(u) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def pulse(t, t0, attack=0.06, decay=0.3):
    """0 -> 1 fast at t0, then a soft fall"""
    u = t - t0
    if u < -attack or u > decay: return 0.0
    return (u + attack) / attack if u < 0 else (1 - u / decay) ** 2
def span(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def noise(t, seed=0.0):
    return (math.sin(t * 1.7 + seed) + 0.6 * math.sin(t * 3.1 + seed * 2.3) + 0.3 * math.sin(t * 7.3 + seed * 5.1)) / 1.9


# ------------------------------------------------------------------------------------------------ drawing helpers
def text(c, s, x, y, size, col=WHITE, face='ExtraBold', outline=None, ow=10, a=1.0, align='c', track=0.0):
    f = skia.Font(TF[face], size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == 'c' else (x - w if align == 'r' else x)
    if outline is not None:
        c.drawString(s, x0, y, f, stroke(outline, ow, a))
    c.drawString(s, x0, y, f, fill(col, a))
    return w


def text_w(s, size, face='ExtraBold'):
    return skia.Font(TF[face], size).measureText(s)


def pill(c, x, y, w, h, col, a=1.0, r=None, outline=None, ow=6):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), r or h / 2, r or h / 2)
    if outline is not None: c.drawRRect(rr, stroke(outline, ow, a))
    c.drawRRect(rr, fill(col, a))


def label(c, s, x, y, u, size=58, bg=RUST, fg=CREAM, rot=-4.0):
    """a pop-in tag: u = seconds since it appeared"""
    if u < 0: return
    k = back(u / 0.16)
    c.save(); c.translate(x, y); c.rotate(rot + 3.0 * math.sin(u * 5.0) * max(0.0, 1 - u)); c.scale(k, k)
    w = text_w(s, size) + size * 0.9
    pill(c, 0, 0, w, size * 1.5, bg, outline=INK, ow=7)
    text(c, s, 0, size * 0.36, size, fg)
    c.restore()


def star4(c, x, y, r, rot=0.0, col=WHITE, a=1.0, rim=0xFFFFE27A):
    p = skia.Path()
    for k in range(8):
        ang = math.radians(rot) + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        px, py = x + rr * math.cos(ang), y + rr * math.sin(ang)
        p.moveTo(px, py) if k == 0 else p.lineTo(px, py)
    p.close()
    c.drawPath(p, fill(rim, a * 0.55, MaskFilter=blur(r * 0.22)))
    c.drawPath(p, fill(col, a))


def sparkles(c, x, y, t, spread=90.0, n=5, size=34.0, seed=1, a=1.0):
    """twinkles around a point: each one swells and dies on its own clock"""
    R = random.Random(seed)
    for k in range(n):
        ph, per = R.random(), 0.45 + 0.4 * R.random()
        ox, oy = R.uniform(-1, 1) * spread, R.uniform(-1, 1) * spread
        u = ((t / per) + ph) % 1.0
        s = math.sin(math.pi * u) ** 2
        if s > 0.02: star4(c, x + ox, y + oy, size * (0.5 + R.random()) * s, rot=45 * u, a=a)


def burst(c, x, y, u, r=220.0, n=12, col=WHITE, dur=0.28, seed=3, inner=0.35):
    """impact burst: tapered spikes fly out and thin"""
    if u < 0 or u > dur: return
    k = u / dur; R = random.Random(seed)
    for i in range(n):
        ang = 2 * math.pi * (i + R.uniform(-0.25, 0.25)) / n
        r0 = r * (inner + 0.55 * ease_out(k)) * R.uniform(0.85, 1.15); r1 = r * (0.6 + 0.75 * ease_out(k)) * R.uniform(0.85, 1.2)
        wd = r * 0.07 * (1 - k)
        nx, ny = -math.sin(ang), math.cos(ang)
        p = skia.Path(); p.moveTo(x + r0 * math.cos(ang) + nx * wd, y + r0 * math.sin(ang) + ny * wd)
        p.lineTo(x + r1 * math.cos(ang), y + r1 * math.sin(ang)); p.lineTo(x + r0 * math.cos(ang) - nx * wd, y + r0 * math.sin(ang) - ny * wd); p.close()
        c.drawPath(p, fill(col, 1 - k * k))


def focus_lines(c, t, cx, cy, a=1.0, col=WHITE, inner=420.0, n=46, seed=0):
    """manga focus lines from the frame edge toward a point; they redraw every two frames"""
    if a <= 0.01: return
    R = random.Random(seed + int(t * 30))
    far = 2400.0
    for i in range(n):
        ang = 2 * math.pi * (i + R.random() * 0.8) / n
        r0 = inner * R.uniform(0.9, 1.5); wd = R.uniform(8, 30)
        nx, ny = -math.sin(ang), math.cos(ang)
        p = skia.Path(); p.moveTo(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))
        p.lineTo(cx + far * math.cos(ang) + nx * wd, cy + far * math.sin(ang) + ny * wd)
        p.lineTo(cx + far * math.cos(ang) - nx * wd, cy + far * math.sin(ang) - ny * wd); p.close()
        c.drawPath(p, fill(col, a * R.uniform(0.5, 0.95)))


def stink(c, x, y, t, s=1.0, col=0xFF9BB23C, n=3, a=1.0):
    """wavy lines rising off something that smells"""
    for k in range(n):
        ph = (t * 0.55 + k / n) % 1.0
        ox = (k - (n - 1) / 2) * 46 * s
        p = skia.Path()
        for j in range(13):
            v = j / 12.0
            yy = y - (ph * 150 + v * 110) * s
            xx = x + ox + math.sin(v * 2 * math.pi * 1.2 + t * 4 + k) * 16 * s
            p.moveTo(xx, yy) if j == 0 else p.lineTo(xx, yy)
        al = a * math.sin(math.pi * ph)
        c.drawPath(p, stroke(INK, 15 * s, al * 0.9)); c.drawPath(p, stroke(col, 8 * s, al))


def flies(c, x, y, t, s=1.0, n=3, a=1.0):
    for k in range(n):
        fx = x + math.sin(t * (5.1 + k) + k * 2.1) * 90 * s + math.sin(t * 13 + k) * 8
        fy = y + math.sin(t * (6.7 - k) + k * 1.3) * 60 * s - 30 * s
        c.drawCircle(fx, fy, 7 * s, fill(INK, a))
        wob = math.sin(t * 90 + k)
        for sx in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(fx + sx * 8 * s - 6 * s, fy - 12 * s - 3 * s * wob, 12 * s, 8 * s), fill(WHITE, 0.8 * a))


def splash(c, x, y, u, s=1.0, col=WHITE, n=14, seed=5, dur=0.7):
    if u < 0 or u > dur: return
    R = random.Random(seed); k = u / dur
    c.drawOval(skia.Rect.MakeXYWH(x - 120 * s * ease_out(k), y - 20 * s * ease_out(k), 240 * s * ease_out(k), 40 * s * ease_out(k)), stroke(col, 7 * s * (1 - k), 1 - k))
    for i in range(n):
        vx = R.uniform(-1, 1) * 260 * s; vy = -R.uniform(380, 820) * s
        px = x + vx * u; py = y + vy * u + 1500 * s * u * u
        if py < y + 6: c.drawCircle(px, py, R.uniform(6, 15) * s * (1 - 0.6 * k), fill(col, 1 - k * k))


def trail(c, pts, w0=26.0, col=WHITE, a=0.9):
    """a tapered streak through recent positions (newest first)"""
    for i in range(len(pts) - 1):
        k = i / max(1, len(pts) - 1)
        c.drawLine(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], stroke(col, max(1.0, w0 * (1 - k)), a * (1 - k)))


def heart(c, x, y, r, col=0xFFE8506B, a=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    p = skia.Path(); p.moveTo(0, r * 0.9)
    p.cubicTo(-r * 1.5, -r * 0.2, -r * 0.7, -r * 1.25, 0, -r * 0.45)
    p.cubicTo(r * 0.7, -r * 1.25, r * 1.5, -r * 0.2, 0, r * 0.9); p.close()
    c.drawPath(p, stroke(INK, r * 0.22, a)); c.drawPath(p, fill(col, a))
    c.drawCircle(-r * 0.45, -r * 0.45, r * 0.16, fill(WHITE, 0.8 * a))
    c.restore()


def bubble(c, x, y, r, a=1.0):
    c.drawCircle(x, y, r, fill(0xFFBFE9F2, 0.22 * a)); c.drawCircle(x, y, r, stroke(0xFFE6FAFF, max(2.0, r * 0.16), 0.8 * a))
    c.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.18, fill(WHITE, 0.9 * a))


def flash(c, a, col=WHITE):
    if a > 0.01: c.drawRect(skia.Rect.MakeWH(W, H), fill(col, a))


# ------------------------------------------------------------------------------------------------ inputs
class Frames:
    def __init__(self, d):
        self.files = {int(os.path.basename(f)[1:5]): f for f in glob.glob(os.path.join(d, 'f*.png'))}
        self.keys = sorted(self.files); self.cache = (None, None)
    def get(self, f):
        i = bisect.bisect_right(self.keys, f) - 1
        if i < 0: return None
        k = self.keys[i]
        if self.cache[0] != k:
            im = Image.open(self.files[k]).convert('RGBA')
            self.cache = (k, skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType))
        return self.cache[1]


class Tracks:
    def __init__(self, path):
        d = json.load(open(path)); self.fps = d['fps']; self.step = d.get('step', 1); self.a = d['anchors']; self.cuts = d['cuts']
    def __call__(self, name, t):
        arr = self.a[name]; i = int(clamp(round(t * self.fps / self.step), 0, len(arr) - 1))
        x, y, z, s = arr[i]
        return x * W, y * H, s * H          # s: pixels per 10 cm at that depth
    def shot(self, t):
        cur = self.cuts[0]
        for c_ in self.cuts:
            if c_[0] <= t + 1e-6: cur = c_
        return cur                          # [start time, name]


# ------------------------------------------------------------------------------------------------ captions
def caption_groups(TL, max_chars=15, max_words=3, bounds=()):
    groups = []
    for L in TL['lines']:
        cur = []
        for k, w in enumerate(L['words']):
            raw = w['w']; cur.append((raw, L['start'] + w['s']))
            n_chars = sum(len(x[0]) for x in cur) + len(cur) - 1
            nxt = L['words'][k + 1]['w'] if k + 1 < len(L['words']) else None
            if nxt is None or raw[-1] in '.,?!:;' or len(cur) >= max_words or n_chars + 1 + len(nxt) > max_chars:
                groups.append(dict(words=cur, t0=cur[0][1], t1=None, line_end=L['start'] + L['dur'], who=L['who'])); cur = []
    for i, g in enumerate(groups):
        nx = groups[i + 1]['t0'] if i + 1 < len(groups) else 1e9
        g['t1'] = min(nx, g['line_end'] + 0.35)
        for b in bounds:                                           # a caption never trails onto the next shot
            if g['line_end'] - 0.15 < b < g['t1'] and b > g['t0'] + 0.2: g['t1'] = b; break
    return groups


def draw_caption(c, g, t, y_share, emph=()):
    size = 84
    shown = [(w.rstrip('.,:;'), tw) for w, tw in g['words']]
    shown = [(w[:-2] if w.endswith('..') else w, tw) for w, tw in shown]
    f = skia.Font(TF['ExtraBold'], size); gap = size * 0.44
    ws = [f.measureText(w) for w, _ in shown]
    total = sum(ws) + gap * (len(ws) - 1)
    k_all = min(1.0, 0.9 + 0.1 * back((t - g['t0']) / 0.12))
    c.save(); c.translate(W / 2, H * y_share); c.scale(k_all, k_all)
    x = -total / 2
    for (w, tw), ww in zip(shown, ws):
        u = t - tw
        if u >= -0.02:
            strong = (len(w.strip('?!')) >= 2 and w.strip('?!').isupper()) or w.strip('?!').lower() in emph
            k = back((u + 0.02) / 0.13) if u < 0.2 else 1.0
            c.save(); c.translate(x + ww / 2, 0); c.scale(k, k)
            if strong:
                c.rotate(-2.0)
                pill(c, 0, -size * 0.34, ww + size * 0.5, size * 1.28, RUST, outline=INK, ow=10, r=size * 0.3)
                c.drawString(w, -ww / 2, 0, f, fill(CREAM))
            else:
                c.drawString(w, -ww / 2, 0, f, stroke(INK, 18)); c.drawString(w, -ww / 2, 0, f, fill(WHITE))
            c.restore()
        x += ww + gap
    c.restore()


# ------------------------------------------------------------------------------------------------ finish
def make_finish():
    """one fixed paper grain and a soft vignette, the same on 3D and 2D pictures so they belong together"""
    r = np.random.default_rng(7)
    g = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = (g - g.min()) / (g.max() - g.min())
    a = np.zeros((H // 2, W // 2, 4), np.uint8); a[..., 3] = (g * 22).astype(np.uint8)
    grain = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    vig = skia.GradientShader.MakeRadial(center=(W / 2, H / 2), radius=math.hypot(W, H) / 2,
                                         colors=[0x00000000, 0x00000000, 0x3A1A1408], positions=[0.0, 0.55, 1.0])
    return grain, skia.Paint(Shader=vig)


def main():
    import importlib.util
    args = sys.argv[1:]
    def opt(n, d=None): return args[args.index(n) + 1] if n in args else d
    edit_py, frames_dir, tracks_json, tl_json, out = args[:5]
    spec = importlib.util.spec_from_file_location('edit', edit_py); E = importlib.util.module_from_spec(spec)
    sys.path.insert(0, HERE); E.__dict__['K'] = sys.modules[__name__]
    TL = json.load(open(tl_json)); A = Tracks(tracks_json); FR = Frames(frames_dir)
    E.__dict__.update(TL=TL, A=A); spec.loader.exec_module(E)
    FPS = 60; N = int(math.ceil(TL['total'] * FPS))
    emph = set(getattr(E, 'EMPH', ()))
    grain, vig = make_finish()
    surf = skia.Surface(W, H); c = surf.getCanvas()
    samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    segs = getattr(E, 'SEGS', [])
    groups = caption_groups(TL, bounds=sorted([c_[0] for c_ in A.cuts] + [s[0] for s in segs] + [s[1] for s in segs]))

    def render(t):
        c.clear(0xFF000000)
        cam = E.cam(t) if hasattr(E, 'cam') else {}
        tb = cam.get('hold', t)                                   # hit-stop: the picture holds while effects go on
        seg = next((s for s in segs if s[0] <= t < s[1]), None)
        z = cam.get('zoom', 1.0); cx, cy = cam.get('cx', W / 2), cam.get('cy', H / 2)
        c.save()
        c.translate(cam.get('dx', 0.0), cam.get('dy', 0.0)); c.translate(cx, cy); c.scale(z, z); c.rotate(cam.get('rot', 0.0)); c.translate(-cx, -cy)
        if seg is not None:
            seg[2](c, t, t - seg[0])
        else:
            im = FR.get(int(round(tb * FPS)) + 1)
            if im is not None: c.drawImageRect(im, skia.Rect.MakeWH(W, H), samp)
            if hasattr(E, 'world'): E.world(c, t, A)
        c.restore()
        if hasattr(E, 'screen'): E.screen(c, t, A)
        ys = E.cap_y(t) if hasattr(E, 'cap_y') else 0.70
        if ys is not None:
            for g in groups:
                if g['t0'] - 0.02 <= t < g['t1']: draw_caption(c, g, t, ys, emph)
        if hasattr(E, 'top'): E.top(c, t, A)
        c.drawImageRect(grain, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kNearest), skia.Paint(BlendMode=skia.BlendMode.kMultiply))
        c.drawRect(skia.Rect.MakeWH(W, H), vig)
        return surf.toarray(colorType=skia.kRGBA_8888_ColorType)

    if opt('--stills'):
        i = args.index('--stills'); d = args[i + 2]; os.makedirs(d, exist_ok=True)
        for s_ in args[i + 1].split(','):
            Image.fromarray(render(float(s_))).convert('RGB').save(os.path.join(d, f'c_{float(s_):06.2f}.jpg'), quality=88)
        return
    a_, b_ = (float(x) for x in opt('--range', f'0,{TL["total"]}').split(','))
    sc_ = float(opt('--scale', '1'))
    vf = ['-vf', f'scale={int(W * sc_)}:{int(H * sc_)}:flags=lanczos'] if sc_ != 1 else []
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if opt('--audio'): cmd += ['-ss', str(a_), '-t', str(b_ - a_), '-i', opt('--audio')]
    cmd += vf + ['-c:v', 'libx264', '-preset', opt('--preset', 'medium'), '-crf', opt('--crf', '16'), '-pix_fmt', 'yuv420p', '-r', str(FPS)]
    if opt('--audio'): cmd += ['-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(round(a_ * FPS)), min(N, int(round(b_ * FPS)))):
        p.stdin.write(render(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('comp', out)


if __name__ == '__main__':
    main()
