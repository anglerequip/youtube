"""Which seconds of a v2 sketch need 3D frames: everything outside the edit file's 2D cutaways (SEGS), plus a margin.
    python skits/v2/ranges3d.py <name> <tracks.json> [--job]   (--job writes skits/jobs_v2/<name>.json for the cloud)"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import comp
name, tracks = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(HERE, '..', 'voice', name, 'timeline.json')))
spec = importlib.util.spec_from_file_location('edit', os.path.join(HERE, name, 'edit.py')); E = importlib.util.module_from_spec(spec)
E.__dict__.update(K=comp, TL=TL, A=comp.Tracks(tracks)); spec.loader.exec_module(E)
segs = sorted((a, b) for a, b, _ in E.SEGS)
out, t = [], 0.0
for a, b in segs:
    if a - t > 0.02: out.append([round(max(0.0, t - 0.05), 2), round(a + 0.05, 2)])
    t = max(t, b)
if TL['total'] - t > 0.02: out.append([round(t - 0.05, 2), round(TL['total'] + 0.1, 2)])
print(','.join(f'{a}-{b}' for a, b in out), round(sum(b - a for a, b in out), 1), 's of 3D')
if '--job' in sys.argv:
    json.dump(dict(skit=name, fps=60, step=1, pct=75, samples=16, chunk=60, ranges=out), open(os.path.join(HERE, '..', 'jobs_v2', f'{name}.json'), 'w'))
