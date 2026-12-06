"""Plan a v2 sketch render: only the stretches that are 3D, cut into chunks for parallel runners.
Reads the newest skits/jobs_v2/*.json: {"skit", "fps", "step", "pct", "samples", "chunk", "ranges": [[t0, t1], ...]}.
Prints for $GITHUB_OUTPUT."""
import glob, json, math, os, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
jobs = sorted(glob.glob(os.path.join(R, 'jobs_v2', '*.json')),
              key=lambda f: int(subprocess.run(['git', 'log', '-1', '--format=%ct', '--', f], capture_output=True, text=True, cwd=R).stdout.strip() or 0))
J = json.load(open(jobs[-1]))
total = json.load(open(os.path.join(R, 'voice', J['skit'], 'timeline.json')))['total']
n = int(math.ceil(total * J['fps']))
chunks = []
for t0, t1 in J['ranges']:
    a = int(round(t0 * J['fps'])) + 1; b = min(n, int(round(t1 * J['fps'])) + 1)
    a += (-(a - 1)) % J['step']
    while a <= b:
        e = min(b, a + J['chunk'] - 1)
        chunks.append({'a': a, 'b': e}); a = e + 1
        a += (-(a - 1)) % J['step']
print('chunks=' + json.dumps(chunks))
for k in ('skit', 'fps', 'step', 'pct', 'samples'): print(f'{k}={J[k]}')
