"""Plan the cloud render of the skit ads: one matrix entry per (skit, frame chunk). Prints for $GITHUB_OUTPUT."""
import glob, json, math, os, subprocess
R = os.path.dirname(os.path.abspath(__file__))
jobs = sorted(glob.glob(os.path.join(R, 'jobs', '*.json')),
              key=lambda f: int(subprocess.run(['git', 'log', '-1', '--format=%ct', '--', f], capture_output=True, text=True, cwd=R).stdout.strip() or 0))
J = json.load(open(jobs[-1]))
chunks = []
for s in J['skits']:
    total = json.load(open(os.path.join(R, 'voice', s, 'timeline.json')))['total']
    n = int(math.ceil(total * J['fps']))
    for a in range(1, n + 1, J['chunk']):          # chunk is even, so every chunk starts on an odd (drawn) frame
        chunks.append({'skit': s, 'a': a, 'b': min(n, a + J['chunk'] - 1)})
print('chunks=' + json.dumps(chunks))
print('skits=' + json.dumps(J['skits']))
print('fps=' + str(J['fps'])); print('pct=' + str(J['pct']))
