"""Lesson memory: what earlier videos taught us, read before every new one.

content/lessons/lessons.yaml holds one entry per lesson. A lesson is a short rule a writer or builder can act
on, the evidence behind it, the stage it applies to and, where possible, the automatic check that catches it.

Status:
  active     read in every brief
  candidate  seen once by a reviewer; promoted to active when a second video shows the same problem
             (CineForge's rule: a pattern needs repeat occurrences before it changes the process)
  retired    no longer applies; kept so it is not re-learned

A lesson from Caesar is active at once: his judgement outranks the AI reviewers.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "content" / "lessons"
LESSONS = DIR / "lessons.yaml"

STAGES = ("topic", "script", "voice", "mix", "scene", "animation", "render", "review", "package", "post")
STATUSES = ("active", "candidate", "retired")
PROMOTE_AT = 2          # distinct videos before a reviewer's candidate becomes active
SIMILAR_AT = 0.62       # rule texts this similar are the same lesson


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _norm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, _norm(a), _norm(b)).ratio()


def load(path: Path = LESSONS) -> list[dict]:
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return list(data.get("lessons") or [])


HEADER = """# Lesson memory for the AnglerMind video loop (factory/improve, docs/LEARNING_LOOP.md).
# Read by `python -m factory.improve brief` before every video. Written by `reflect` and `lesson add`.
# Edit by hand freely; keep each rule one actionable line and each lesson tied to evidence.
"""


def save(lessons: list[dict], path: Path = LESSONS) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = yaml.safe_dump({"lessons": lessons}, sort_keys=False, allow_unicode=True, width=110)
    path.write_text(HEADER + body, encoding="utf-8")


def find(lessons: list[dict], lid: str) -> dict | None:
    return next((x for x in lessons if x.get("id") == lid), None)


def by_check(lessons: list[dict], check_id: str) -> dict | None:
    return next((x for x in lessons if check_id in (x.get("checks") or [])), None)


def _slugify(text: str) -> str:
    return "-".join(_norm(text).split()[:6]) or "lesson"


def add(lessons: list[dict], rule: str, stage: str, why: str, *, by: str = "reviewer", slug: str = "",
        checks: list[str] | None = None, lid: str | None = None) -> tuple[dict, bool]:
    """Add a lesson, or count a repeat if the same rule is already known. Returns (lesson, created)."""
    if stage not in STAGES:
        raise ValueError(f"stage must be one of {STAGES}")
    for x in lessons:
        if x.get("status") != "retired" and x.get("stage") == stage and similar(x["rule"], rule) >= SIMILAR_AT:
            hit(x, slug, why, by=by)
            return x, False
    base = lid or f"{stage}.{_slugify(rule)}"
    lid, n = base, 2
    while find(lessons, lid):
        lid, n = f"{base}-{n}", n + 1
    human = by not in ("reviewer", "check")
    x = {"id": lid, "stage": stage, "rule": rule.strip(), "why": why.strip(),
         "status": "active" if human or by == "check" else "candidate",
         "source": by, "checks": list(checks or []), "first_seen": now()[:10], "last_seen": now()[:10],
         "seen_in": [slug] if slug else [], "hits": 1}
    lessons.append(x)
    return x, True


def hit(x: dict, slug: str = "", note: str = "", by: str = "check") -> None:
    """The problem a lesson describes showed up again."""
    x["hits"] = int(x.get("hits", 0)) + 1
    x["last_seen"] = now()[:10]
    if slug and slug not in x.setdefault("seen_in", []):
        x["seen_in"].append(slug)
        x["seen_in"] = x["seen_in"][-12:]
    if note:
        x.setdefault("notes", []).append(f"{now()[:10]} {slug}: {note}"[:240])
        x["notes"] = x["notes"][-5:]
    if by not in ("reviewer", "check"):
        x["status"] = "active"
    elif x.get("status") == "candidate" and len(x.get("seen_in") or []) >= PROMOTE_AT:
        x["status"] = "active"


def for_stages(lessons: list[dict], stages: list[str] | None = None, status=("active",)) -> list[dict]:
    order = {s: i for i, s in enumerate(STAGES)}
    out = [x for x in lessons if x.get("status") in status and (not stages or x.get("stage") in stages)]
    return sorted(out, key=lambda x: (order.get(x.get("stage"), 99), -int(x.get("hits", 0)), x["id"]))
