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
for L in TL['lines']:
    y, sr = sf.read(os.path.join(base, L['wav']), dtype='float64')
    if y.ndim > 1: y = y.mean(axis=1)
    a = int(L['start'] * sd.SR); v[a:a + len(y)] += y[:max(0, n - a)]
vw = out.with_suffix('.voice.wav'); sf.write(vw, v.astype(np.float32), sd.SR)
lines = {L['i']: L for L in TL['lines']}
def wt(i, w):
    for x in lines[i]['words']:
        if x['w'].strip('.,?!').lower().startswith(w.lower()): return lines[i]['start'] + x['s']
sip = lines[4]['start'] + lines[4]['dur'] + 0.45
events = [(wt(6, 'sun') - 0.25, 'swish', {'gain': 0.5}),               # whip-pan to the window
          (wt(6, 'weather') - 0.1, 'tink', {'gain': 0.25, 'pitch': 1.6}),  # barometer glass tap
          (wt(8, 'two') - 0.05, 'tink', {'gain': 0.3, 'pitch': 2.2}),     # the best hour lights up
          (lines[8]['start'] + lines[8]['dur'] + 0.1, 'tink', {'gain': 0.18, 'pitch': 3.0, 'ring': 0.3}),  # the clock
          (TL['total'] - 1.6, 'ding', {'gain': 0.6})]
st = sd.build_mix(vw, events, out, duration=TL['total'], music={'bpm': 84, 'gain': 0.12}, sfx_gain=0.5, ambience='night')
print('WROTE', out, st)
