"""Independent AI review of a finished sketch ad, at most two rounds (Caesar, 2026-11-19), then deliver.

The generator never grades its own work. `packet` puts the real output (phone-size contact sheet, blind frames,
the spoken lines, the package) in a folder with the rubric and the lessons a reviewer must look for. A fresh
model context (a subagent with none of the maker's notes) or a person writes review.json there; `validate`
checks it reviews exactly this video. Research behind the shape (docs/LEARNING_LOOP.md): targeted questions
beat one global score (VQQA), and the critic names the earliest stage that caused each problem so the fix
and the lesson land in the right place (CineForge).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from . import lessons as LS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out"
MAX_ROUNDS = 2

CATEGORIES = {
    "hook": "first 2 s: already in motion, a clear problem or surprise, a face large in frame",
    "fact": "the fun fact is true, said plainly, and lands; nothing overstated",
    "comedy": "the joke builds and the punchline lands on time; characters stay in character",
    "tool": "the real AnglerMind screen is shown, readable at phone size, and is the reason the problem is solved",
    "acting": "mouths move only on their own lines and close in silence; eyes, gestures and hands read; no hand over a face",
    "staging": "framing, no clipping through bodies or props, props big enough to read, no camera or line shake",
    "audio": "voices even and clear, no blasts, pops or distortion, music under the voices",
    "pacing": "no dead air, no shot held still over 3 s, tight ending, the last beat leads back to the hook",
}

SCHEMA = {
    "video_sha256": "copy from packet.json",
    "reviewer": "fresh model context, or a person",
    "blind_read": "before reading intent.md: what is going on in blind_*.jpg, what is confusing, what looks broken",
    "scores": {k: "0-5" for k in CATEGORIES},
    "top_problems": [{"problem": "", "t": 0.0, "severity": "0 blocker, 1 major, 2 minor, 3 polish",
                      "stage": "|".join(LS.STAGES), "lesson_ids": ["ids from lessons_to_check.md this repeats"],
                      "repair": ""}],
    "new_lessons": [{"stage": "|".join(LS.STAGES), "rule": "one actionable line for future videos", "why": ""}],
    "main_strength": "",
    "release": "approve | reject",
}

BRIEF = """# Review brief: AnglerMind sketch ad

You are an independent, demanding creative director. You did not make this video and you owe it nothing.
Judge only what you can see and hear. No generic praise, no invented problems, no inflated scores.

1. **Blind read first.** Open only `blind_*.jpg` and write `blind_read`: what is happening, where the eye goes,
   what is confusing, what looks broken (hands, mouths, clipping, unreadable screens).
2. **Then the intent.** Read `intent.md` (lines, fact, tool, package) and study `sheet.jpg` (one frame every
   second at phone size, time stamps) and the video if you can play it.
3. **Check every lesson** in `lessons_to_check.md`. These are mistakes we have made before. If this video repeats
   one, list it in `top_problems` with its id in `lesson_ids`.
4. **Score** each category 0-5 (5 = as good as the best Shorts in the niche, 3 = fine, 1 = hurts the video):
{cats}
5. For each problem name the **earliest stage** that caused it (a muddy joke is a `script` problem even if it
   shows up in the edit). Add `new_lessons` only for problems a future video could avoid with one clear rule.
6. `release`: reject only for a blocker (wrong fact, broken audio, a visible glitch a viewer would notice).

Write `review.json` in this folder, following this shape:

```json
{schema}
```
"""


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rounds_file(slug: str) -> Path:
    return OUT / slug / "improve" / "rounds.json"


def rounds(slug: str) -> list[dict]:
    f = rounds_file(slug)
    return json.loads(f.read_text()) if f.exists() else []


def _frames(video: Path, folder: Path, duration: float) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                    "fps=1,scale=216:-2,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.5,"
                    f"tile=6x{max(1, int(duration // 6) + 1)}", "-frames:v", "1", str(folder / "sheet.jpg")],
                   check=False)
    if not (folder / "sheet.jpg").exists():          # ffmpeg without drawtext fonts
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                        f"fps=1,scale=216:-2,tile=6x{max(1, int(duration // 6) + 1)}", "-frames:v", "1",
                        str(folder / "sheet.jpg")], check=True)
    for k, f in enumerate((0.04, 0.25, 0.5, 0.72, 0.93), 1):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{duration * f:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=540:-2", str(folder / f"blind_{k:02d}.jpg")], check=True)


def packet(slug: str, video: Path, timeline: Path | None = None, package: Path | None = None,
           fact: str = "", tool: str = "") -> dict:
    """Make the review folder for the next round. Refuses a third round: after round two the video goes to Caesar."""
    done = rounds(slug)
    n = len(done) + 1
    if n > MAX_ROUNDS:
        return {"verdict": "deliver", "round": len(done),
                "message": f"{slug} has had {MAX_ROUNDS} review rounds: deliver it to Caesar with its score and notes."}
    folder = OUT / slug / "improve" / f"round{n}"
    folder.mkdir(parents=True, exist_ok=True)
    from .checks import probe
    dur = float(probe(video)["format"]["duration"])
    _frames(video, folder, dur)
    intent = [f"# {slug}", "", f"Fun fact: {fact or '(see the lines)'}", f"AnglerMind tool shown: {tool or '(see the lines)'}",
              f"Length: {dur:.1f} s", ""]
    if timeline:
        tl = json.loads(Path(timeline).read_text(encoding="utf-8"))
        intent += ["## Lines", "", "| t | who | line |", "|---|---|---|"]
        intent += [f"| {L['start']:.1f} | {L.get('who', '')} | {L.get('text', '')} |" for L in tl.get("lines", [])]
    if package:
        p = json.loads(Path(package).read_text(encoding="utf-8"))
        intent += ["", "## Package", "", f"Title: {p.get('title', '')}", "", p.get("description", "")]
    (folder / "intent.md").write_text("\n".join(intent) + "\n", encoding="utf-8")
    stages = ["script", "voice", "mix", "scene", "animation", "render", "package"]
    ls = LS.for_stages(LS.load(), stages)
    (folder / "lessons_to_check.md").write_text(
        "# Mistakes we have made before: check this video for each\n\n" +
        "\n".join(f"- `{x['id']}` ({x['stage']}): {x['rule']}" for x in ls) + "\n", encoding="utf-8")
    cats = "\n".join(f"   - `{k}`: {v}" for k, v in CATEGORIES.items())
    (folder / "BRIEF.md").write_text(BRIEF.format(cats=cats, schema=json.dumps(SCHEMA, indent=2)), encoding="utf-8")
    meta = {"slug": slug, "round": n, "video": str(video), "video_sha256": sha256(video), "folder": str(folder)}
    (folder / "packet.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {"verdict": "review", **meta}


def validate(slug: str, n: int | None = None) -> dict:
    """Read the reviewer's review.json for a round, check it, and record the round."""
    n = n or len(rounds(slug)) + 1
    folder = OUT / slug / "improve" / f"round{n}"
    meta = json.loads((folder / "packet.json").read_text())
    reviews = sorted(folder.glob("review*.json"))
    if not reviews:
        raise SystemExit(f"no review*.json in {folder}: a fresh reviewer must write it (never the maker)")
    parsed, errors = [], []
    for f in reviews:
        r = json.loads(f.read_text(encoding="utf-8"))
        if r.get("video_sha256") != meta["video_sha256"]:
            errors.append(f"{f.name} reviews a different video (sha256 mismatch)")
        sc = r.get("scores") or {}
        missing = [k for k in CATEGORIES if not isinstance(sc.get(k), (int, float))]
        if missing:
            errors.append(f"{f.name} has no score for {missing}")
        parsed.append(r)
    if errors:
        raise SystemExit("; ".join(errors))
    avg = {k: round(sum(r["scores"][k] for r in parsed) / len(parsed), 2) for k in CATEGORIES}
    overall = round(sum(avg.values()) / len(avg), 2)
    rejected = all(r.get("release") == "reject" for r in parsed)
    verdict = "deliver" if n >= MAX_ROUNDS else ("revise" if rejected or overall < 3.0 else "approve")
    rec = {"round": n, "overall": overall, "scores": avg, "verdict": verdict, "reviews": [f.name for f in reviews],
           "video_sha256": meta["video_sha256"]}
    done = [x for x in rounds(slug) if x["round"] != n] + [rec]
    rounds_file(slug).write_text(json.dumps(done, indent=2), encoding="utf-8")
    return {**rec, "problems": [p for r in parsed for p in r.get("top_problems") or []],
            "new_lessons": [x for r in parsed for x in r.get("new_lessons") or []]}
