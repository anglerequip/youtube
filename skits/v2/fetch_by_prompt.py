"""Download ElevenLabs takes for one or more sketches from a flow status dump, matching each
take to its script line by prompt (so order and missing takes don't matter).

Usage: python skits/v2/fetch_by_prompt.py <status.json> <sketch_dir> [<sketch_dir> ...]"""
import json, subprocess, sys
from pathlib import Path

media = json.loads(Path(sys.argv[1]).read_text())["media"]
for sk in sys.argv[2:]:
    sk = Path(sk)
    script = json.loads((sk / "script.json").read_text())
    out = sk / "takes"
    out.mkdir(parents=True, exist_ok=True)
    meta_p = out / "takes.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    for L in script["lines"]:
        hits = [m for m in media if m["prompt"] == L["prompt"]]
        if not hits:
            print(sk.name, L["i"], "MISSING"); continue
        for n, m in enumerate(hits[:2]):
            name = f"l{L['i']:02d}_{'ab'[n]}.mp3"
            if not (out / name).exists():
                subprocess.run(["curl", "-sfL", "-o", str(out / name), m["url"]], check=True)
            meta[name] = {"prompt": m["prompt"], "dur": float(m["duration_secs"]),
                          "words": m.get("words", []), "gen": m["generation_id"]}
        print(sk.name, L["i"], len(hits), "takes")
    meta_p.write_text(json.dumps(meta, indent=1))
