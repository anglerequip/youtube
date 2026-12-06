"""Download ElevenLabs takes from a flow status dump into <sketch>/takes/.

Usage: python skits/v2/fetch_takes.py <status.json> <sketch_dir> [first_line]
Media come in line order, two takes per line (a, b)."""
import json, subprocess, sys
from pathlib import Path

status, out = Path(sys.argv[1]), Path(sys.argv[2]) / "takes"
first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
out.mkdir(parents=True, exist_ok=True)
meta_p = out / "takes.json"
meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
media = json.loads(status.read_text())["media"]
for n, m in enumerate(media):
    name = f"l{first + n // 2:02d}_{'ab'[n % 2]}.mp3"
    subprocess.run(["curl", "-sfL", "-o", str(out / name), m["url"]], check=True)
    meta[name] = {"prompt": m["prompt"], "dur": float(m["duration_secs"]),
                  "words": m.get("words", []), "gen": m["generation_id"]}
    print(name, m["duration_secs"], m["prompt"][:50])
meta_p.write_text(json.dumps(meta, indent=1))
