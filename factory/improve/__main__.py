"""python -m factory.improve <command>   (docs/LEARNING_LOOP.md)

  brief   [--phase all|script|build|review|post] [--slug S]        lessons + audience findings to apply now
  check   VIDEO [--timeline T] [--package P] [--slug S]            objective checks; writes out/<slug>/improve/checks.json
  packet  SLUG VIDEO [--timeline T] [--package P] [--fact F] [--tool X]   review folder for the next round (max 2)
  review  SLUG [--round N]                                          validate the reviewer's review*.json, record the round
  reflect SLUG [--fact F] [--tool X] [--title T] [--hook H]         record the video, update lessons
  lesson  add --stage S --rule R --why W [--by caesar] [--slug S]   add a lesson (Caesar's feedback goes in here)
  lesson  list [--all]
  stats                                                             fetch YouTube numbers, write insights (Actions)
  insights                                                          rebuild insights.md from saved numbers
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import checks as C, lessons as LS, reflect as RF, review as RV, stats as ST
from .brief import brief


def _out(slug: str) -> Path:
    d = RV.OUT / slug / "improve"
    d.mkdir(parents=True, exist_ok=True)
    return d


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m factory.improve")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief"); b.add_argument("--phase", default="all"); b.add_argument("--slug", default="")
    c = sub.add_parser("check"); c.add_argument("video"); c.add_argument("--timeline"); c.add_argument("--package")
    c.add_argument("--slug")
    p = sub.add_parser("packet"); p.add_argument("slug"); p.add_argument("video"); p.add_argument("--timeline")
    p.add_argument("--package"); p.add_argument("--fact", default=""); p.add_argument("--tool", default="")
    r = sub.add_parser("review"); r.add_argument("slug"); r.add_argument("--round", type=int)
    f = sub.add_parser("reflect"); f.add_argument("slug")
    for k in ("fact", "tool", "title", "hook"):
        f.add_argument(f"--{k}", default="")
    le = sub.add_parser("lesson"); le.add_argument("action", choices=["add", "list"])
    le.add_argument("--stage"); le.add_argument("--rule"); le.add_argument("--why", default="")
    le.add_argument("--by", default="caesar"); le.add_argument("--slug", default=""); le.add_argument("--all", action="store_true")
    sub.add_parser("stats"); sub.add_parser("insights")
    a = ap.parse_args(argv)

    if a.cmd == "brief":
        print(brief(a.phase, a.slug))
    elif a.cmd == "check":
        res = C.run(Path(a.video), Path(a.timeline) if a.timeline else None, Path(a.package) if a.package else None)
        slug = a.slug or Path(a.video).parent.name
        (_out(slug) / "checks.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(C.report(res))
        return 1 if res["verdict"] == "fail" else 0
    elif a.cmd == "packet":
        res = RV.packet(a.slug, Path(a.video), Path(a.timeline) if a.timeline else None,
                        Path(a.package) if a.package else None, a.fact, a.tool)
        print(json.dumps(res, indent=2))
    elif a.cmd == "review":
        res = RV.validate(a.slug, a.round)
        (_out(a.slug) / f"review_round{res['round']}.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(json.dumps({k: res[k] for k in ("round", "overall", "scores", "verdict")}, indent=2))
    elif a.cmd == "reflect":
        d = _out(a.slug)
        chk = json.loads((d / "checks.json").read_text()) if (d / "checks.json").exists() else None
        revs = sorted(d.glob("review_round*.json"))
        rev = json.loads(revs[-1].read_text()) if revs else None
        feats = {k: getattr(a, k) for k in ("fact", "tool", "title", "hook") if getattr(a, k)}
        res = RF.reflect(a.slug, chk, rev, feats)
        print(json.dumps({k: res[k] for k in ("lessons_hit", "lessons_created")}, indent=2))
    elif a.cmd == "lesson":
        ls = LS.load()
        if a.action == "list":
            for x in LS.for_stages(ls, None, status=LS.STATUSES if a.all else ("active",)):
                print(f"{x['status']:9} {x['id']:44} hits {x.get('hits', 0):>2}  {x['rule']}")
        else:
            if not (a.stage and a.rule):
                ap.error("lesson add needs --stage and --rule")
            x, new = LS.add(ls, a.rule, a.stage, a.why, by=a.by, slug=a.slug)
            LS.save(ls)
            print(("added " if new else "counted a repeat of ") + x["id"])
    elif a.cmd == "stats":
        rows = ST.fetch()
        print(f"saved {ST.save(rows)} videos")
        print(ST.insights())
    elif a.cmd == "insights":
        print(ST.insights())
    return 0


if __name__ == "__main__":
    sys.exit(main())
