"""Soundtrack for the three skit ads: voice lines on the timeline, a few designed cues, the procedural music bed
and room tone, mastered by factory.sound_design (from D:\\CounterPhysical\\youtube, all synthesised).

  venv\\Scripts\\python.exe skits\\mix.py <skit> <out.wav>        (rod | lure | kevin | fit | banana | deep)"""
import json, os, sys
import numpy as np, soundfile as sf
from pathlib import Path
sys.path.insert(0, os.environ.get('FACTORY_ROOT', r'D:\CounterPhysical\youtube'))
from factory import sound_design as sd
from scipy import signal as sg

HERE = os.path.dirname(os.path.abspath(__file__))
name, out = sys.argv[1], Path(sys.argv[2])
tl_path = os.path.join(HERE, 'voice', name, 'timeline.json')
TL = json.load(open(tl_path)); base = os.path.dirname(tl_path)
n = int(TL['total'] * sd.SR); v = np.zeros(n)
LINE_LUFS = -18.0


def line_lufs(y, sr):
    """loudness of one voice line. EBU loudness needs 400 ms blocks, so a short line ("Budget?", "No.") measured as
    silence (-inf) and got an unlimited boost that the limiter crushed into distortion. Short lines are tiled to 1.2 s."""
    if len(y) < int(1.2 * sr): y = np.tile(y, int(np.ceil(1.2 * sr / max(1, len(y)))))
    t = out.with_suffix('.line.wav'); sf.write(t, y.astype(np.float32), sr)
    r = sd.measure(t)['lufs']; t.unlink(missing_ok=True); return r


RAW = []
for L in TL['lines']:
    y, sr = sf.read(os.path.join(base, L['wav']), dtype='float64')
    if y.ndim > 1: y = y.mean(axis=1)
    if sr != sd.SR:
        y = sg.resample_poly(y, sd.SR, sr); sr = sd.SR
    if L['who'] == 'nils':                                   # presence lift so the low voice carries on phone speakers
        b, a = sg.iirpeak(3000 / (sr / 2), 0.9); y = y + 0.5 * sg.lfilter(b, a, y)
    RAW.append((L, y, LINE_LUFS - line_lufs(y, sr)))
# each character's take is one ElevenLabs generation, so its lines should need about the same gain: clamp every line to
# its character's median gain +-3 dB, and never more than +20 dB
GAIN = {}
for who in {L['who'] for L, _, _ in RAW}:
    gs = [g for L, _, g in RAW if L['who'] == who and np.isfinite(g)]
    med = float(np.median(gs)) if gs else 0.0
    for L, _, g in RAW:
        if L['who'] == who:
            g2 = min(20.0, max(med - 3.0, min(med + 3.0, g if np.isfinite(g) else med)))
            if abs(g2 - g) > 0.05: print(f"  line {L['i']} ({L['who']}): gain {g:+.1f} dB clamped to {g2:+.1f} dB")
            GAIN[L['i']] = g2
for L, y, _ in RAW:
    y = y * 10 ** (GAIN[L['i']] / 20)
    assert np.all(np.isfinite(y)), f"line {L['i']} is not finite"
    a = int(L['start'] * sd.SR); v[a:a + len(y)] += y[:max(0, n - a)]
vw = out.with_suffix('.voice.wav'); sf.write(vw, v.astype(np.float32), sd.SR)
lines = {L['i']: L for L in TL['lines']}


def ts(i): return lines[i]['start']
def te(i): return lines[i]['start'] + lines[i]['dur']
def wt(i, w):
    for x in lines[i]['words']:
        if x['w'].strip('.,?!').lower().startswith(w.lower()): return lines[i]['start'] + x['s']
    return ts(i)


last = max(lines)
end = [(wt(last, 'anglermind') + 0.45, 'tink', {'gain': 0.14, 'pitch': 2.4, 'ring': 0.3}),   # mug toast clink
       (TL['total'] - 1.0, 'ding', {'gain': 0.5})]
EVENTS = {
    'rod': lambda: [(ts(8) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),                 # phone out
            (te(10) + 0.25, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],    # beat before "No."
    'lure': lambda: [(wt(1, 'for') - 0.15, 'swish', {'gain': 0.22}),                     # cut to the tray
             (ts(7) - 0.15, 'swish', {'gain': 0.2}),                             # whip to the rainy window
             (ts(8) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2})],
    'kevin': lambda: [(wt(1, 'look') - 0.15, 'swish', {'gain': 0.22}),                   # push in on the photo
              (ts(4) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),
              (ts(8) - 0.2, 'blip', {'gain': 0.15, 'pitch': 1.3})],
    'fit': lambda: [(ts(5) - 0.15, 'swish', {'gain': 0.2}),                             # cut to the giant reel
            (ts(6) - 0.1, 'blip', {'gain': 0.18, 'pitch': 1.2}),                 # phone out
            (te(10) + 0.15, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],
    'banana': lambda: [(ts(2) - 0.12, 'tink', {'gain': 0.12, 'pitch': 0.8, 'ring': 0.3}),   # banana reveal
               (ts(4) - 0.05, 'blip', {'gain': 0.18, 'pitch': 1.2}),
               (te(9) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],
    'deep': lambda: [(0.05, 'coil', {'gain': 0.3}),                                      # line running off the reel
             (ts(4) - 0.4, 'blip', {'gain': 0.18, 'pitch': 1.2}),
             (te(6) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],
    'zander': lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),          # phone out
               (te(7) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],     # beat after "nap?"
    'ladder': lambda: [(ts(2) - 0.1, 'swish', {'gain': 0.2}),                         # cut to the little perch
               (ts(4) + 0.15, 'blip', {'gain': 0.18, 'pitch': 1.2}),
               (te(5) + 0.1, 'tink', {'gain': 0.12, 'pitch': 0.8, 'ring': 0.3}),     # the scores land
               (te(8) + 0.15, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],    # beat before "No."
    'edge': lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),
             (ts(7) - 0.15, 'swish', {'gain': 0.2})],                                # whip to the anchor rope
    'thyme': lambda: [(ts(3) - 0.25, 'blip', {'gain': 0.18, 'pitch': 1.2}),
              (te(7) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],
    'pack': lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),
             (ts(8) - 0.3, 'swish', {'gain': 0.18})],                                # down to the hole
    'salmon': lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),
               (te(6) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2}),    # beat after "fasting?"
               (te(8) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],   # beat before "I know."
    'clonk': lambda: [(ts(4) - 0.1, 'swish', {'gain': 0.18}),                         # clonk comes up
              (wt(5, 'hollow'), 'thud', {'gain': 0.5, 'slow': 1.6}),                 # the clonk on the water
              (ts(5) - 0.2, 'blip', {'gain': 0.16, 'pitch': 1.2}),
              (te(9) + 0.15, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})],     # beat after "It's December."
    'asp': lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),
            (wt(5, 'slaps'), 'swish', {'gain': 0.2}),
            (ts(9) - 0.1, 'swish', {'gain': 0.22})],                                 # frantic reeling
}
for _n in ('red', 'teeth', 'reel', 'brown', 'muddy', 'small', 'cloudy', 'cod', 'seatrout'):   # batch 5: same beat structure
    EVENTS[_n] = lambda: [(te(3) - 0.2, 'blip', {'gain': 0.18, 'pitch': 1.2}),                    # phone out
                          (ts(6) - 0.1, 'swish', {'gain': 0.16}),                                 # cut to Theo
                          (te(7) + 0.1, 'tink', {'gain': 0.1, 'pitch': 1.4, 'ring': 0.2})]        # beat before the punchline
AMB = {'fit': 'lake', 'banana': 'lake', 'deep': 'outdoor', 'zander': 'lake', 'ladder': 'lake',
       'edge': 'lake', 'thyme': 'lake', 'pack': 'outdoor', 'salmon': 'lake', 'clonk': 'lake', 'asp': 'lake', 'red': 'lake', 'teeth': 'lake', 'reel': 'lake', 'brown': 'lake',
       'muddy': 'lake', 'small': 'lake', 'cloudy': 'outdoor', 'cod': 'outdoor', 'seatrout': 'lake'}
if name in ('banana', 'ladder', 'clonk'): end = end[1:]          # no mug, no clink
events = EVENTS[name]() + end
st = sd.build_mix(vw, events, out, duration=TL['total'], music={'bpm': 84, 'gain': 0.12}, sfx_gain=0.5, ambience=AMB.get(name, 'room'))
vw.unlink(missing_ok=True)
# automatic spike check: every voice line in the final mix must sit within 5 dB of the median line level, and the
# master must not touch 0 dBFS. A failing mix exits non-zero so a bad video is never built from it.
m, msr = sf.read(out, dtype='float64'); m = m if m.ndim == 1 else m.mean(axis=1)
lv = {L['i']: 20 * np.log10(np.sqrt(np.mean(m[int(L['start'] * msr):int((L['start'] + L['dur']) * msr)] ** 2)) + 1e-9) for L in TL['lines']}
med = float(np.median(list(lv.values()))); hot = {i: round(x - med, 1) for i, x in lv.items() if x - med > 5.0}
pk = 20 * np.log10(np.abs(m).max() + 1e-12)
w = int(0.05 * msr); pops = []                       # clicks and pops: a 50 ms window whose peak jumps far above its own level
for a in range(0, len(m) - w, w // 2):
    s_ = m[a:a + w]; r_ = np.sqrt(np.mean(s_ ** 2)) + 1e-9; p_ = np.abs(s_).max()
    if 20 * np.log10(p_) > -6.0 and 20 * np.log10(p_ / r_) > 17.0: pops.append(round(a / msr, 2))
if pops: print('  note: sharp transients (sfx or plosives) at', pops)
print('WROTE', out, st, f'line spread max +{max(x - med for x in lv.values()):.1f} dB, peak {pk:.1f} dBFS')
if hot or pk > -1.0:
    out.unlink(missing_ok=True); sys.exit(f'MIX CHECK FAILED: hot lines {hot}, peak {pk:.1f} dBFS')
