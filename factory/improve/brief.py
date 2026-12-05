"""The pre-flight brief: what the next video must do differently, read before scripting and before building."""
from __future__ import annotations

from . import lessons as LS
from .reflect import episodes
from .stats import INSIGHTS

STAGE_GROUPS = {
    "script": ["topic", "script", "package"],
    "build": ["voice", "mix", "scene", "animation", "render"],
    "review": ["script", "voice", "mix", "scene", "animation", "render", "package"],
    "post": ["package", "post"],
}
PER_STAGE = 8       # keep the brief short enough to actually be read (memory bloat hurts agents, CineForge)


def brief(phase: str = "all", slug: str = "") -> str:
    stages = None if phase == "all" else STAGE_GROUPS.get(phase, [phase])
    ls = LS.for_stages(LS.load(), stages)
    out = [f"# Learning-loop brief{f' for {slug}' if slug else ''} ({phase})", "",
           "Mistakes and wins from earlier videos. Apply every line; if one does not fit this video, say why in the "
           "storyboard or package notes.", ""]
    by: dict[str, list[dict]] = {}
    for x in ls:
        by.setdefault(x["stage"], []).append(x)
    for stage, xs in by.items():
        out.append(f"## {stage}")
        for x in xs[:PER_STAGE]:
            rep = f" (seen {x['hits']}x, last {x['last_seen']})" if int(x.get("hits", 0)) > 1 else ""
            out.append(f"- **{x['rule']}**{rep}  \n  why: {x['why']}")
        out.append("")
    cands = LS.for_stages(LS.load(), stages, status=("candidate",))
    if cands:
        out += ["## Watch for (seen once by a reviewer, not yet a rule)"] + [f"- {x['rule']}" for x in cands[:6]] + [""]
    recent = episodes()[-5:]
    if recent:
        out += ["## Last videos"]
        for e in recent:
            c, r = e.get("checks") or {}, e.get("review") or {}
            out.append(f"- {e['slug']}: checks {c.get('verdict', '?')}"
                       + (f" (fails {', '.join(c['fails'])})" if c.get("fails") else "")
                       + (f", review {r.get('overall')} round {r.get('round')}" if r else ""))
        out.append("")
    if phase in ("all", "script") and INSIGHTS.exists():
        txt = INSIGHTS.read_text(encoding="utf-8")
        head = txt.split("## Top 3")[0].strip()
        out += [head.replace("# What the audience numbers say", "## What the audience numbers say"), ""]
    return "\n".join(out)
