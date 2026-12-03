"""Soundtrack for "Four A.M.": the voice lines on their timeline starts, a few designed cues, the procedural
music bed and the quiet night ambience, mastered by factory.sound_design (all synthesised, no samples).

  python tools/blender/omega/fouram_mix.py <timeline.json> <out.wav>"""
import json, os, sys
import numpy as np, soundfile as sf
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
from factory import sound_design as sd

tl_path, out = sys.argv[1], Path(sys.argv[2])
TL = json.load(open(tl_path)); base = os.path.dirname(os.path.abspath(tl_path))
n = int(TL['total'] * sd.SR); v = np.zeros(n)
LINE_LUFS = -18.0
def line_lufs(y, sr):
    t = out.with_suffix('.line.wav'); sf.write(t, y.astype(np.float32), sr)
    return sd.measure(t)['lufs']
for L in TL['lines']:
    y, sr = sf.read(os.path.join(base, L['wav']), dtype='float64')
    if y.ndim > 1: y = y.mean(axis=1)
    if L['who'].lower() == 'nils':                         # lift the low voice's presence so it carries on phone speakers
        from scipy import signal as sg
        b, a = sg.iirpeak(3000 / (sr / 2), 0.9); y = y + 0.5 * sg.lfilter(b, a, y)
    y = y * 10 ** ((LINE_LUFS - line_lufs(y, sr)) / 20)   # every line at the same loudness
    a = int(L['start'] * sd.SR); v[a:a + len(y)] += y[:max(0, n - a)]
vw = out.with_suffix('.voice.wav'); sf.write(vw, v.astype(np.float32), sd.SR)
lines = {L['i']: L for L in TL['lines']}
def wt(i, w):
    for x in lines[i]['words']:
        if x['w'].strip('.,?!').lower().startswith(w.lower()): return lines[i]['start'] + x['s']
sip = lines[4]['start'] + lines[4]['dur'] + 0.45
events = [(wt(6, 'sun') - 0.25, 'swish', {'gain': 0.25}),               # whip-pan to the window
          (lines[6]['start'] + lines[6]['dur'] + 0.05, 'tink', {'gain': 0.15, 'pitch': 1.6}),  # barometer glass tap
          (wt(8, 'two') - 0.05, 'tink', {'gain': 0.15, 'pitch': 2.2}),     # the best hour lights up
          (lines[8]['start'] + lines[8]['dur'] + 0.1, 'tink', {'gain': 0.12, 'pitch': 3.0, 'ring': 0.3}),  # the clock
          (lines[10]['start'] + lines[10]['dur'] + 0.05, 'tink', {'gain': 0.12, 'pitch': 2.6, 'ring': 0.2}),  # mug clink after "For coffee."
          (TL['total'] - 1.6, 'ding', {'gain': 0.6})]
st = sd.build_mix(vw, events, out, duration=TL['total'], music={'bpm': 84, 'gain': 0.12}, sfx_gain=0.5, ambience='night')
print('WROTE', out, st)
