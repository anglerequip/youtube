"""Voice timeline for a v2 sketch: takes -> tightened lines -> timeline.json (the format skit.py and the mix read).

  python skits/v2/build_timeline.py skits/v2/<name>/script.json

script.json: {"name": "tongue", "takes_dir": "...", "tail": 1.0, "lines": [
   {"i": 1, "who": "theo", "take": "l01_a.mp3", "text": "Behold! ...", "at": 0.1 | "gap": 0.3, "max_pause": 0.25}, ...]}
`tempo` (per line, or {"tempo": {"nils": 1.15}}) speeds a take up without changing its pitch. `gap` is the silence after the previous line (negative overlaps it); `at` pins an absolute start. Pauses inside a line
longer than max_pause are shortened to it (the performance keeps its rhythm, the dead air goes), and the word timings
that came with the take (takes.json, from the voice model) are remapped through the cuts."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000
spec_path = sys.argv[1]
S = json.load(open(spec_path))
root = os.path.dirname(os.path.abspath(spec_path))
takes_dir = S['takes_dir'] if os.path.isabs(S['takes_dir']) else os.path.join(root, S['takes_dir'])
META = json.load(open(os.path.join(takes_dir, 'takes.json')))
out_dir = os.path.join(root, '..', '..', 'voice', S['name']); os.makedirs(out_dir, exist_ok=True)


def load(fn, tempo=1.0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(takes_dir, fn), '-filter:a', f'atempo={tempo}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def tighten(y, max_pause, floor_db=-38.0):
    """returns (y2, tmap) where tmap(t_old) -> t_new"""
    w = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(y[k:k + w] ** 2) + 1e-12) for k in range(0, len(y) - w, w)])
    thr = env.max() * 10 ** (floor_db / 20)
    quiet = env < thr
    runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]: j += 1
            runs.append((k * w, j * w)); k = j
        else:
            k += 1
    cuts = []                                           # (a, b) sample ranges removed
    for a, b in runs:
        lead = a == 0; tail = b >= len(y) - 2 * w
        keep = 0.03 if (lead or tail) else max_pause
        if (b - a) / SR > keep + 0.02:
            if lead: cuts.append((0, b - int(keep * SR)))
            elif tail: cuts.append((a + int(keep * SR), len(y)))
            else:
                mid = (a + b) // 2; h = int(keep * SR / 2); cuts.append((a + h, b - h))
    f = int(0.006 * SR); parts, pos = [], 0
    for a, b in cuts:
        seg = y[pos:a].copy()
        if len(seg) > f: seg[-f:] *= np.linspace(1, 0, f)
        parts.append(seg); pos = b
    seg = y[pos:].copy(); parts.append(seg)
    for p in parts[1:]:
        if len(p) > f: p[:f] *= np.linspace(0, 1, f)
    y2 = np.concatenate(parts) if parts else y

    def tmap(t):
        s = t * SR; removed = 0
        for a, b in cuts:
            if s >= b: removed += b - a
            elif s > a: removed += s - a
        return (s - removed) / SR
    return y2, tmap


lines, t, prev_end = [], 0.0, 0.0
for L in S['lines']:
    tempo = L.get('tempo', S.get('tempo', {}).get(L['who'], 1.0))
    y = load(L['take'], tempo)
    y2, tmap = tighten(y, L.get('max_pause', S.get('max_pause', 0.28)))
    pk = np.abs(y2).max()
    if pk > 0: y2 = y2 / pk * 0.89
    f = int(0.005 * SR); y2[:f] *= np.linspace(0, 1, f); y2[-f:] *= np.linspace(1, 0, f)
    dur = len(y2) / SR
    start = L['at'] if 'at' in L else prev_end + L.get('gap', 0.25)
    words = []
    in_tag = False
    for wd in META[L['take']]['words']:
        tx = wd['text']
        if tx.startswith('[') or in_tag:                # a multi-word tag such as [muffled, lying down] spans tokens
            in_tag = not tx.endswith(']'); continue
        words.append({'w': wd['text'], 's': round(max(0.0, tmap(wd['start'] / tempo)), 3), 'e': round(min(dur, tmap(wd['end'] / tempo)), 3)})
    wav = f"l{L['i']:02d}_{L['who']}.wav"
    sf.write(os.path.join(out_dir, wav), y2.astype(np.float32), SR)
    lines.append({'i': L['i'], 'who': L['who'], 'text': L['text'], 'wav': wav, 'dur': round(dur, 3), 'start': round(start, 3), 'words': words})
    prev_end = start + dur
    print(f"{L['i']:2d} {L['who']:5s} {start:6.2f} -> {prev_end:6.2f}  ({len(y) / SR:.2f}s -> {dur:.2f}s)  {L['text']}")
total = round(prev_end + S.get('tail', 1.0), 3)
json.dump({'lines': lines, 'total': total}, open(os.path.join(out_dir, 'timeline.json'), 'w'), indent=1)
speech = sum(l['dur'] for l in lines)
print(f'total {total:.2f}s, speech {speech:.2f}s ({100 * speech / total:.0f} %), wordless {100 - 100 * speech / total:.0f} %')
