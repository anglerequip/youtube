"""Hand-drawn finish for OMEGA v3 frames (system Python: numpy, scipy, PIL).

  python drawn_post.py <frames_dir> <out_dir> [--scale 2]

Frames are rendered on twos (odd numbers only); each drawing is held for two output frames. On top of the upscale:
- paper: one fixed, quiet fibre-and-tooth texture multiplied in (it never flickers),
- line boil: a gentle, smooth warp (under 1 px at 1080 wide) that changes per drawing, like redrawn ink,
- a soft warm vignette. No bloom, no grain flicker between held frames."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
BOIL = float(sys.argv[sys.argv.index('--boil') + 1]) if '--boil' in sys.argv else 0.0   # Caesar, 4 Dec: the boil read as shake; off by default
SCALE = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 2.0
os.makedirs(dst, exist_ok=True)


def paper(h, w, seed):
    r = np.random.default_rng(seed)
    tooth = ndimage.gaussian_filter(r.standard_normal((h, w)), 0.8)
    fibre = ndimage.gaussian_filter(r.standard_normal((h // 4, w // 4)), (1.0, 6.0))
    fibre = np.asarray(Image.fromarray(fibre.astype(np.float32)).resize((w, h), Image.BILINEAR))
    blot = ndimage.gaussian_filter(r.standard_normal((h // 16, w // 16)), 2.0)
    blot = np.asarray(Image.fromarray(blot.astype(np.float32)).resize((w, h), Image.BILINEAR))
    p = 1.0 + 0.010 * tooth / tooth.std() + 0.010 * fibre / fibre.std() + 0.012 * blot / blot.std()
    return p.astype(np.float32)


def warp_field(h, w, seed, amp):
    r = np.random.default_rng(1000 + seed)
    dx = ndimage.gaussian_filter(r.standard_normal((h // 8, w // 8)), 3.0)
    dy = ndimage.gaussian_filter(r.standard_normal((h // 8, w // 8)), 3.0)
    up = lambda a: np.asarray(Image.fromarray((a / a.std() * amp).astype(np.float32)).resize((w, h), Image.BICUBIC))
    return up(dx), up(dy)


frames = sorted(glob.glob(os.path.join(src, '*.png')))
cache = {}
for k, f in enumerate(frames):
    im = Image.open(f).convert('RGB')
    im = im.resize((int(im.width * SCALE), int(im.height * SCALE)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    v = k % 3                                       # line boil varies per drawing; the paper itself stays put
    if v not in cache:
        cache[v] = (paper(h, w, 0), *warp_field(h, w, v, BOIL * w / 1080))
    P, dx, dy = cache[v]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if BOIL > 0:
        a = np.stack([ndimage.map_coordinates(a[..., c], [yy + dy, xx + dx], order=1, mode='nearest') for c in range(3)], -1)
    a = a * P[..., None]
    r_ = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    a *= (1 - 0.18 * np.clip(r_ - 0.4, 0, 1) ** 1.5 / 0.6 ** 1.5)[..., None]
    out = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    n = int(os.path.basename(f)[1:5])               # f0001 -> output frames 1 and 2
    for o in (n, n + 1):
        out.save(os.path.join(dst, f'f{o:04d}.png'))
print('drawn post', len(frames), 'drawings')
