"""Sketch v2 sound mix (docs/styles/SKETCH_V2.md): voices, recorded sound effects placed on the picture's hits,
place ambience, and a light comedy underscore that ducks under speech and stops dead before a punchline.

  python3 mix2.py <edit.py> <timeline.json> <sfx_dir> <out.wav> [--no-music]

The edit file's sound() returns (events, ambience, music). An event is (time, clip, dB, options): the clip is
peak-normalised and then set `dB` below the voice peak, so levels in the edit mean the same thing for every clip.
Options: dur (cut with a fade), fade (seconds), rate (pitch/speed), pan (-1..1).
Prints the gap check the audit uses: the loudest effect in each pause, relative to the voice."""
import importlib.util, json, math, os, subprocess, sys, types
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
from factory import sound_design as sd

SR = sd.SR


def load(path, rate=1.0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(int(SR / rate)), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def fade_io(y, fi=0.004, fo=0.06):
    n = len(y); a = np.ones(n)
    ni, no = min(n, int(fi * SR)), min(n, int(fo * SR))
    if ni: a[:ni] = np.linspace(0, 1, ni)
    if no: a[-no:] *= np.linspace(1, 0, no)
    return y * a[:, None]


def place(buf, t, y, gain=1.0, pan=0.0):
    i = int(max(0.0, t) * SR); j = min(len(buf), i + len(y))
    if j <= i: return
    g = np.array([min(1.0, 1 - pan), min(1.0, 1 + pan)]) * gain
    buf[i:j] += y[: j - i] * g


def comedy_bed(duration, bpm=104, seed=5):
    """a light sneaky underscore, all plucked: bass on the beat, a chord stab off it, a wood tick; original"""
    n = int((duration + 1) * SR); out = np.zeros((n, 2)); beat = 60.0 / bpm
    prog = [('C', ('E', 'G', 'C')), ('A', ('E', 'A', 'C')), ('D', ('F', 'A', 'D')), ('G', ('F', 'B', 'D'))]
    walk = {'C': ('C', 'E', 'G', 'A#'), 'A': ('A', 'C', 'E', 'G#'), 'D': ('D', 'F', 'A', 'C#'), 'G': ('G', 'B', 'D', 'B')}
    rng = np.random.default_rng(seed)
    nb = int(duration / beat) + 2
    for b in range(nb):
        root, chord = prog[(b // 4) % 4]; t0 = b * beat
        bass = sd._pluck(sd._hz(walk[root][b % 4], 2), beat * 0.9, seed + b) * 0.9
        place(out, t0, np.stack([bass, bass], 1), 0.5)
        for k, tn in enumerate(chord):                             # the off-beat stab
            pl = sd._pluck(sd._hz(tn, 4), beat * 0.45, seed + 100 + b * 3 + k) * 0.35
            place(out, t0 + beat / 2, np.stack([pl, pl], 1), 0.5, pan=(-0.3, 0.0, 0.3)[k])
        m = int(0.05 * SR)
        tick = sd._bp(rng.standard_normal(m), 1800, 3200) * sd._env(m, 0.001, 0.012) * 0.5
        place(out, t0 + (beat / 2 if b % 2 else 0), np.stack([tick, tick], 1), 0.35, pan=0.4)
        if b % 8 == 7:                                             # a little turn-around run
            for q, tn in enumerate(('G', 'A', 'B')):
                pl = sd._pluck(sd._hz(tn, 4), beat * 0.3, seed + 900 + b + q) * 0.4
                place(out, t0 + beat * (0.5 + q / 6.0), np.stack([pl, pl], 1), 0.5, pan=-0.2)
    return out[: int(duration * SR)]


def main():
    args = sys.argv[1:]
    edit_py, tl_json, sfx_dir, out = args[:4]
    TL = json.load(open(tl_json)); tl_dir = os.path.dirname(os.path.abspath(tl_json))
    dur = TL['total']; n = int(dur * SR)
    # the edit file only needs the timeline for its sound cues
    E = types.ModuleType('edit'); E.__file__ = os.path.abspath(edit_py)
    class _K:                                                      # the drawing helpers are not needed here
        W, H = 1080, 1920
        def __getattr__(self, k): return lambda *a, **kw: 0
    E.__dict__.update(TL=TL, A=None, K=_K())
    exec(compile(open(edit_py, encoding='utf-8').read(), edit_py, 'exec'), E.__dict__)
    events, amb, music = E.sound()

    voice = np.zeros((n, 2)); talk = np.zeros(n, bool)
    for L in TL['lines']:
        y = load(os.path.join(tl_dir, L['wav']))
        y = np.stack([sd._voice_chain(y[:, 0])] * 2, 1)
        place(voice, L['start'], y)
        talk[int(L['start'] * SR): int((L['start'] + L['dur']) * SR)] = True
    for a, b, db in music.get('voice_gain', []):                   # lift a soft word or line to its speaker's level
        tt_ = np.arange(n) / SR
        env = np.clip(np.minimum((tt_ - a) / 0.04, (b - tt_) / 0.04), 0, 1)
        voice *= (10 ** (db * env / 20.0))[:, None]
    vpk = np.percentile(np.abs(voice[talk]), 99.9)

    fx = np.zeros((n, 2)); report = []
    for t, name, db, o in events:
        y = load(os.path.join(sfx_dir, name + '.mp3'), o.get('rate', 1.0))
        if o.get('dur'): y = y[: int(o['dur'] * SR)]
        y = fade_io(y, 0.003, o.get('fade', 0.08))
        pk = np.abs(y).max() or 1.0
        place(fx, t, y, vpk / pk * 10 ** ((db + music.get('fx_gain', 0.0)) / 20.0), o.get('pan', 0.0))
        report.append((t, name, db))
    bed = np.zeros((n, 2))
    for a, b, name, db in amb:
        y = load(os.path.join(sfx_dir, name + '.mp3'))
        reps = int((b - a) * SR / len(y)) + 1
        y = fade_io(np.concatenate([y] * reps)[: int((b - a) * SR)], 0.25, 0.25)
        place(bed, a, y, vpk / (np.abs(y).max() or 1.0) * 10 ** (db / 20.0))

    mus = np.zeros((n, 2))
    if '--no-music' not in args:
        m = comedy_bed(dur)
        m = m / (np.abs(m).max() or 1.0) * vpk * 10 ** (music.get('level', -15) / 20.0)
        # duck under speech (a smoothed follower of the talk mask), stop for the listed windows
        tt = np.arange(n) / SR
        k = int(0.12 * SR); foll = np.convolve(talk.astype(float), np.ones(k) / k, mode='same')
        g = 10 ** ((music.get('duck', -8) * foll) / 20.0)
        for a, b in music.get('stops', []):
            g *= 1 - np.clip(np.minimum((tt - a) / 0.05, (b - tt) / 0.12), 0, 1)
        g *= np.clip((dur - tt) / 0.3, 0, 1)
        mus = m * g[:, None]

    mix = voice + fx + bed + mus
    tmp = out + '.pre.wav'
    import soundfile as sf
    sf.write(tmp, np.clip(mix * (0.5 / max(1e-9, vpk)), -1, 1), SR, subtype='PCM_24')
    stats = sd.master(tmp, out, I=-14.0, TP=-1.0, LRA=11.0); os.remove(tmp)
    # gap check: in each pause between lines, how loud is the loudest moment next to the voice?
    def rms_db(x):
        return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2)))))
    w = int(0.05 * SR); nonv = (fx + bed + mus).mean(1); v = voice.mean(1)
    v_level = np.percentile([rms_db(v[i:i + w]) for i in range(0, n - w, w) if talk[i:i + w].all()], 90)
    gaps = []; i = 0
    while i < n:
        if not talk[i]:
            j = i
            while j < n and not talk[j]: j += 1
            if j - i > 0.25 * SR:
                pk = max(rms_db(nonv[k:k + w]) for k in range(i, j - w, w))
                gaps.append((i / SR, j / SR, pk - v_level))
            i = j
        else: i += 1
    share = sum(b - a for a, b, _ in gaps) / dur
    print(json.dumps(dict(master=stats, events=len(events), wordless_share=round(share, 3),
                          gap_peak_vs_voice_db=[round(g[2], 1) for g in gaps],
                          gaps=[(round(a, 2), round(b, 2)) for a, b, _ in gaps]), indent=1))


if __name__ == '__main__':
    main()
