"""After a video is delivered: write down what happened and turn it into lessons (Reflexion's verbal memory).

  * every failed check counts against the lesson that names it, so a repeat climbs the next brief;
    a failing check with no lesson yet becomes a new active lesson (a measured failure needs no second opinion);
  * reviewer problems that repeat a known lesson count against it;
  * reviewer `new_lessons` become candidates and turn active once a second video shows the same problem;
  * one line per video goes to content/lessons/episodes.jsonl: the features the audience numbers are later
    compared against (fact, tool, hook line, length, title), plus its scores and failures.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import lessons as LS

EPISODES = LS.DIR / "episodes.jsonl"

CHECK_RULES = {      # rule text for a check that fails before any lesson names it
    "video.fps": ("render", "Render and encode every video at 60 fps."),
    "video.duration": ("script", "Keep every video between 15 and 60 seconds; the story sets the length."),
    "video.black": ("render", "No black frames inside the video; check the edit points."),
    "video.frozen": ("animation", "Never hold a still picture longer than 3 seconds."),
    "audio.clipping": ("mix", "The master must never clip."),
    "audio.true_peak": ("mix", "Limit the master to -1 dBTP."),
    "audio.loudness": ("mix", "Master to about -14 LUFS."),
    "audio.window_spike": ("mix", "No sudden loud moment above the speech level."),
    "audio.line_spike": ("mix", "No voice line more than 5 dB louder than the median line."),
    "audio.late_start": ("script", "The first line starts in the first frame."),
}


def episodes() -> list[dict]:
    if not EPISODES.exists():
        return []
    return [json.loads(x) for x in EPISODES.read_text(encoding="utf-8").splitlines() if x.strip()]


def reflect(slug: str, checks: dict | None = None, review: dict | None = None, features: dict | None = None,
            path: Path = LS.LESSONS) -> dict:
    ls = LS.load(path)
    touched, created = [], []
    for r in (checks or {}).get("results", []):
        if r["level"] != "fail":          # warnings can be false alarms (an sfx on a line start); only failures count
            continue
        x = LS.by_check(ls, r["id"])
        if x:
            LS.hit(x, slug, r["message"], by="check")
            touched.append(x["id"])
        elif r["level"] == "fail" and r["id"] in CHECK_RULES:
            st, rule = CHECK_RULES[r["id"]]
            x, new = LS.add(ls, rule, st, f"check {r['id']} failed on {slug}: {r['message']}", by="check",
                            slug=slug, checks=[r["id"]])
            (created if new else touched).append(x["id"])
    for p in (review or {}).get("problems", []):
        for lid in p.get("lesson_ids") or []:
            x = LS.find(ls, lid)
            if x:
                LS.hit(x, slug, p.get("problem", ""), by="reviewer")
                touched.append(lid)
    for nl in (review or {}).get("new_lessons", []):
        if not nl.get("rule") or nl.get("stage") not in LS.STAGES:
            continue
        x, new = LS.add(ls, nl["rule"], nl["stage"], nl.get("why", ""), by="reviewer", slug=slug)
        (created if new else touched).append(x["id"])
    LS.save(ls, path)
    rec = {"slug": slug, "at": LS.now(), **(features or {})}
    if checks:
        rec["checks"] = {"verdict": checks["verdict"], "fails": checks["fails"], "warns": checks["warns"],
                         **{k: checks["meta"].get(k) for k in ("duration_s", "fps", "lufs", "true_peak_db", "line_spread_db")}}
    if review:
        rec["review"] = {"round": review.get("round"), "overall": review.get("overall"), "scores": review.get("scores"),
                         "verdict": review.get("verdict")}
    if path == LS.LESSONS:
        EPISODES.parent.mkdir(parents=True, exist_ok=True)
        with EPISODES.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"lessons_hit": sorted(set(touched)), "lessons_created": created, "episode": rec}
