"""Chunked cloud render of an OMEGA skit (GitHub Actions, see .github/workflows/omega-render.yml).

  python render_job.py plan                 -> prints chunks=[...] and job=<name> for $GITHUB_OUTPUT
  python render_job.py render <a-b> <out>   -> renders frames a..b of the newest job file into <out>/frames

A job file (render-jobs/<name>.json) names the script, its timeline and quality, the frame range and the chunk size.
Rendering only; nothing here uploads or publishes."""
import glob, json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
def _commit_time(f):
    # file mtimes are all equal on a fresh checkout, so order job files by their last commit instead
    t = subprocess.run(['git', '-C', R, 'log', '-1', '--format=%ct', '--', f], capture_output=True, text=True).stdout.strip()
    return (int(t) if t else 0, os.path.getmtime(f))
jobs = sorted((f for f in glob.glob(os.path.join(R, 'render-jobs', '*.json')) if not f.endswith('collect.json')), key=_commit_time)
J = json.load(open(jobs[-1])); name = os.path.splitext(os.path.basename(jobs[-1]))[0]
if J.get('name'): name = J['name']
if sys.argv[1] == 'plan':
    a, b, c = J['first'], J['last'], J['chunk']
    chunks = [f'{s}-{min(b, s + c - 1)}' for s in range(a, b + 1, c)]
    print('chunks=' + json.dumps(chunks)); print('job=' + name)
else:
    a, b = sys.argv[2].split('-'); out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    env = dict(os.environ, OMEGA_ROOT=os.path.join(R, 'assets', 'omega'))
    om = env['OMEGA_ROOT']
    cmd = [sys.executable, os.path.join(R, J['script']), '--', '--nils', f'{om}/nils_rig.blend', '--theo', f'{om}/theo_rig.blend',
           '--timeline', os.path.join(R, J['timeline']), '--out', out, '--pct', str(J.get('pct', 50)),
           '--samples', str(J.get('samples', 16)), '--frames', f'{a},{b}'] + J.get('extra', ['--mocap', '--sheetface'])
    print(' '.join(cmd), flush=True)
    subprocess.run(cmd, env=env, check=True)
