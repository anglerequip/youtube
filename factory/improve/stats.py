"""Real audience numbers -> insights the next video reads (the "metric feedback" half of the loop).

Runs once a day in GitHub Actions (.github/workflows/learn.yml) with the read side of the YouTube token that
already posts our Shorts. Nothing here uploads or changes a video.

  fetch    every public Short on the channel: views, likes, comments (YouTube Data API), plus retention,
           engaged views and shares from the YouTube Analytics API when the token allows it (scope
           yt-analytics.readonly; without it those fields stay empty and the report says so)
  insights compares videos at least 3 days old: top and bottom performers, sketches vs older formats, length,
           title shape. Small samples are labelled as such. Findings go to content/lessons/insights.md, which
           every brief includes. A pattern becomes a lesson only with 5+ videos per side and a 2x gap.
"""
from __future__ import annotations

import json
import os
import re
import statistics as st
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import lessons as LS

PERF = LS.DIR / "performance.jsonl"
INSIGHTS = LS.DIR / "insights.md"
TOPICS = LS.ROOT / "content" / "ledger" / "topics.jsonl"
MATURE_H = 72
ANALYTICS = "views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained"


def _creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    raw = os.environ.get("YOUTUBE_TOKEN_JSON", "").lstrip("﻿").strip()
    if not raw:
        raise SystemExit("YOUTUBE_TOKEN_JSON is missing")
    creds = Credentials.from_authorized_user_info(json.loads(raw))     # keep whatever scopes the token was granted
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
    return creds


def iso_seconds(d: str) -> float:
    m = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0.0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def fetch(now: datetime | None = None) -> list[dict]:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    now = now or datetime.now(timezone.utc)
    creds = _creds()
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while len(ids) < 300:
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=tok).execute()
        ids += [x["contentDetails"]["videoId"] for x in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    rows = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i + 50])).execute()
        for v in r.get("items", []):
            if v["status"].get("privacyStatus") != "public":
                continue
            s = v.get("statistics", {})
            pub = v["snippet"]["publishedAt"]
            rows.append({"at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "platform": "youtube", "id": v["id"],
                         "title": v["snippet"]["title"], "published": pub,
                         "age_h": round((now - _ts(pub)).total_seconds() / 3600, 1),
                         "seconds": iso_seconds(v["contentDetails"].get("duration", "")),
                         "views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                         "comments": int(s.get("commentCount", 0))})
    try:
        ya = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
        start = min((r["published"][:10] for r in rows), default=now.strftime("%Y-%m-%d"))
        by_id = {r["id"]: r for r in rows}
        for i in range(0, len(rows), 100):
            chunk = [r["id"] for r in rows[i:i + 100]]
            rep = ya.reports().query(ids="channel==MINE", startDate=start, endDate=now.strftime("%Y-%m-%d"),
                                     metrics=ANALYTICS, dimensions="video", filters="video==" + ",".join(chunk),
                                     maxResults=200).execute()
            names = [h["name"] for h in rep.get("columnHeaders", [])]
            for row in rep.get("rows", []):
                d = dict(zip(names, row))
                tgt = by_id.get(d.pop("video", None))
                if tgt:
                    tgt.update({f"a_{k}": v for k, v in d.items()})
        print(f"analytics: retention and shares for {sum('a_views' in r for r in rows)} videos")
    except HttpError as e:
        print(f"analytics skipped (HTTP {e.resp.status}): the token has no yt-analytics.readonly scope yet; "
              "views, likes and comments still work")
    except Exception as e:      # the Data API numbers are still worth keeping
        print(f"analytics skipped: {type(e).__name__}")
    return rows


def save(rows: list[dict], path: Path = PERF) -> int:
    """One snapshot per video per day (a re-run the same day replaces it)."""
    old = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []
    keys = {(r["id"], r["at"][:10]) for r in rows}
    keep = [r for r in old if (r["id"], r["at"][:10]) not in keys]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep + rows), encoding="utf-8")
    return len(rows)


def latest(path: Path = PERF) -> dict[str, dict]:
    out = {}
    if path.exists():
        for x in path.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                if r["id"] not in out or r["at"] >= out[r["id"]]["at"]:
                    out[r["id"]] = r
    return out


def _norm_title(t: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", re.sub(r"#\w+", "", t.lower())))


def kinds() -> dict[str, str]:
    """title -> 'sketch' or 'science', from the topic ledger (sketch ads have ids starting sketch-)."""
    out = {}
    if TOPICS.exists():
        for x in TOPICS.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                if r.get("title"):
                    out[_norm_title(r["title"])] = "sketch" if str(r.get("id", "")).startswith("sketch") else "science"
    return out


def features(r: dict, kind_map: dict[str, str]) -> dict:
    t = re.sub(r"#\w+", "", r["title"]).strip()
    kind = kind_map.get(_norm_title(t))
    if kind is None:
        kind = "sketch" if r["published"] >= "2026-12-04" else "science"
    return {"kind": kind, "length": "short (<25 s)" if r["seconds"] < 25 else "mid (25-40 s)" if r["seconds"] <= 40 else "long (>40 s)",
            "title_ends": "?" if t.endswith("?") else "!" if t.endswith("!") or t.endswith("?!") else "statement"}


def _pct(a: float, b: float) -> float:
    return round(100 * a / b, 2) if b else 0.0


def insights(path: Path = PERF, out: Path = INSIGHTS, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    vids = list(latest(path).values())
    km = kinds()
    mature = [v for v in vids if v["age_h"] >= MATURE_H]
    L = ["# What the audience numbers say", "",
         f"Updated {now.strftime('%Y-%m-%d %H:%M')} UTC by `python -m factory.improve stats` (daily, GitHub Actions). "
         f"{len(vids)} public Shorts, {len(mature)} at least 3 days old (only those are compared).", ""]
    if not mature:
        L.append("Not enough mature videos yet.")
        out.write_text("\n".join(L) + "\n", encoding="utf-8")
        return "\n".join(L)
    for v in mature:
        v["f"] = features(v, km)
        v["like_pct"] = _pct(v["likes"], v["views"])
    has_ret = any("a_averageViewPercentage" in v for v in mature)
    by_views = sorted(mature, key=lambda v: -v["views"])
    L += ["## Headlines", ""]
    med = st.median(v["views"] for v in mature)
    L.append(f"- Median views per mature Short: **{med:.0f}**. Best: \"{by_views[0]['title']}\" ({by_views[0]['views']}); "
             f"weakest: \"{by_views[-1]['title']}\" ({by_views[-1]['views']}).")
    findings = []
    for feat in ("kind", "length", "title_ends"):
        groups: dict[str, list[dict]] = {}
        for v in mature:
            groups.setdefault(v["f"][feat], []).append(v)
        if len(groups) < 2:
            continue
        parts = []
        for g, vs in sorted(groups.items(), key=lambda kv: -st.median(x["views"] for x in kv[1])):
            m = st.median(x["views"] for x in vs)
            lk = st.median(x["like_pct"] for x in vs)
            ret = [x["a_averageViewPercentage"] for x in vs if "a_averageViewPercentage" in x]
            parts.append(f"{g}: {m:.0f} views, {lk:.1f}% likes" + (f", {st.median(ret):.0f}% watched" if ret else "") +
                         f" (n={len(vs)})")
            findings.append((feat, g, len(vs), m))
        small = min(len(vs) for vs in groups.values()) < 5
        L.append(f"- By {feat.replace('_', ' ')}: " + "; ".join(parts) + (" *(small sample, treat as a hint)*" if small else ""))
    if not has_ret:
        L.append("- Retention (how much of each Short people watch) is not available yet: the YouTube token needs the "
                 "read-only analytics permission. Views and likes are used meanwhile.")
    else:
        best_ret = sorted([v for v in mature if "a_averageViewPercentage" in v], key=lambda v: -v["a_averageViewPercentage"])
        L.append(f"- Best kept attention: \"{best_ret[0]['title']}\" ({best_ret[0]['a_averageViewPercentage']:.0f}% watched); "
                 f"least: \"{best_ret[-1]['title']}\" ({best_ret[-1]['a_averageViewPercentage']:.0f}%).")
    L += ["", "## Top 3 and bottom 3 (study their hook and first two seconds)", ""]
    for tag, vs in (("top", by_views[:3]), ("bottom", by_views[-3:])):
        for v in vs:
            L.append(f"- {tag}: \"{v['title']}\" {v['views']} views, {v['like_pct']:.1f}% likes, {v['comments']} comments, "
                     f"{v['seconds']:.0f} s, {v['f']['kind']}")
    L += ["", "## All mature Shorts", "", "| title | days | views | like % | comments | watched % |", "|---|---|---|---|---|---|"]
    for v in by_views:
        ret = v.get("a_averageViewPercentage")
        L.append(f"| {v['title'][:60]} | {v['age_h'] / 24:.0f} | {v['views']} | {v['like_pct']:.1f} | {v['comments']} | "
                 f"{'' if ret is None else f'{ret:.0f}'} |")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    _promote(findings, mature)
    return "\n".join(L)


def _promote(findings, mature) -> None:
    """A clear, well-sampled gap becomes a lesson (source: stats). Conservative on purpose."""
    by_feat: dict[str, list] = {}
    for feat, g, n, m in findings:
        by_feat.setdefault(feat, []).append((g, n, m))
    ls = LS.load()
    changed = False
    for feat, gs in by_feat.items():
        gs = [x for x in gs if x[1] >= 5]
        if len(gs) < 2:
            continue
        gs.sort(key=lambda x: -x[2])
        hi, lo = gs[0], gs[-1]
        if lo[2] > 0 and hi[2] >= 2 * lo[2]:
            lid = f"stats.{feat}"
            rule = f"Audience data: {feat.replace('_', ' ')} '{hi[0]}' gets about {hi[2] / lo[2]:.1f}x the views of '{lo[0]}'; prefer it."
            why = f"median views {hi[2]:.0f} (n={hi[1]}) vs {lo[2]:.0f} (n={lo[1]}), Shorts 3+ days old"
            x = LS.find(ls, lid)
            if x:
                x.update(rule=rule, why=why, last_seen=LS.now()[:10])
            else:
                stage = "topic" if feat == "kind" else "script" if feat == "length" else "package"
                LS.add(ls, rule, stage, why, by="stats", lid=lid)
            changed = True
    if changed:
        LS.save(ls)
