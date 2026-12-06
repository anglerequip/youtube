"""The learning loop: lesson memory, checks, review rounds, reflection and insights."""
import json
import subprocess
from datetime import datetime, timezone

import numpy as np
import pytest
import soundfile as sf

from factory.improve import checks as C, lessons as LS, reflect as RF, review as RV, stats as ST


def test_reviewer_lesson_is_candidate_until_a_second_video(tmp_path):
    p = tmp_path / "l.yaml"
    ls = []
    x, new = LS.add(ls, "Hands must touch the sleeves in every shot.", "animation", "gap at 2 s", slug="a")
    assert new and x["status"] == "candidate"
    y, new2 = LS.add(ls, "Hands must touch the sleeve in every shot", "animation", "gap again", slug="b")
    assert not new2 and y is x and x["status"] == "active" and x["hits"] == 2
    LS.save(ls, p)
    assert LS.load(p)[0]["seen_in"] == ["a", "b"]


def test_caesar_lesson_is_active_at_once():
    x, _ = LS.add([], "No line wobble.", "render", "Caesar: weird shake", by="caesar")
    assert x["status"] == "active"


def test_seeded_lessons_cover_the_known_failures():
    ids = {x["id"] for x in LS.load()}
    assert {"mix.short-line-gain", "mix.line-edge-pop", "animation.hands-and-props", "animation.mouths",
            "render.no-line-shake", "render.sixty-fps"} <= ids
    for x in LS.load():
        assert x["stage"] in LS.STAGES and x["rule"] and x["why"]
        assert "\u2014" not in x["rule"] + x["why"]


def test_short_line_is_flagged_as_unmeasurable(tmp_path):
    """The Budget? bug: a 0.3 s line reads -70 LUFS, so a mixer that trusts it boosts it without limit."""
    sr = 44100
    t = np.arange(int(0.3 * sr)) / sr
    sf.write(tmp_path / "l01.wav", 0.3 * np.sin(2 * np.pi * 220 * t), sr)
    t2 = np.arange(int(1.5 * sr)) / sr
    sf.write(tmp_path / "l02.wav", 0.3 * np.sin(2 * np.pi * 220 * t2), sr)
    tl = {"total": 3, "lines": [{"i": 1, "who": "nils", "text": "Budget?", "wav": "l01.wav", "start": 0.1, "dur": 0.3},
                                {"i": 2, "who": "theo", "text": "Not a lot.", "wav": "l02.wav", "start": 0.8, "dur": 1.5}]}
    (tmp_path / "timeline.json").write_text(json.dumps(tl))
    res = {r["id"]: r for r in C.voice_checks(tmp_path / "timeline.json")}
    assert res["voice.unmeasurable_line"]["level"] == "warn" and "Budget?" in res["voice.unmeasurable_line"]["message"]
    assert res["voice.short_lines"]["value"] == 1


def test_line_spike_against_the_timeline():
    sr = C.SR
    m = np.zeros(4 * sr)
    t = np.arange(sr) / sr
    m[0:sr] = 0.05 * np.sin(2 * np.pi * 200 * t)
    m[sr:2 * sr] = 0.05 * np.sin(2 * np.pi * 200 * t)
    m[2 * sr:3 * sr] = 0.4 * np.sin(2 * np.pi * 200 * t)          # one line far hotter than the others
    tl = {"lines": [{"i": i + 1, "who": "x", "text": f"line {i}", "start": float(i), "dur": 1.0} for i in range(3)]}
    res = {r["id"]: r for r in C.audio_checks(m, tl)[0]}
    assert res["audio.line_spike"]["level"] == "fail"
    assert "#3" in res["audio.line_spike"]["message"]


def test_package_checks():
    pkg = {"title": "He Brought Lunch To A Fasting Fish #shorts",
           "description": "Hook line?\n\nDid you know? Yes or no.\n\nTry it free at anglermind.com.\n\n#shorts #fishing #salmon #salmonfishing",
           "packaging_notes": "researched"}
    res = {r["id"]: r["level"] for r in C.package_checks(pkg)}
    assert res["package.em_dash"] == res["package.site_link"] == res["package.no_affiliate"] == "pass"
    assert res["package.hashtags"] == "pass" and res["package.comment_question"] == "pass"
    bad = dict(pkg, description=pkg["description"] + " \u2014 buy at amazon.com/dp/X")
    res = {r["id"]: r["level"] for r in C.package_checks(bad)}
    assert res["package.em_dash"] == "fail" and res["package.no_affiliate"] == "fail"


@pytest.fixture
def tiny_video(tmp_path):
    v = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=108x192:rate=60:duration=16",
                    "-f", "lavfi", "-i", "sine=frequency=300:duration=16", "-shortest", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", str(v)], check=True)
    return v


def test_checks_on_a_real_file(tiny_video):
    r = C.run(tiny_video)
    ids = {x["id"]: x for x in r["results"]}
    assert ids["video.fps"]["level"] == "pass" and ids["video.duration"]["level"] == "pass"
    assert ids["video.vertical"]["level"] == "warn"           # 108x192 is 9:16 but not 1080x1920


def test_review_rounds_stop_at_two(tiny_video, tmp_path, monkeypatch):
    monkeypatch.setattr(RV, "OUT", tmp_path / "out")
    for n in (1, 2):
        meta = RV.packet("demo", tiny_video)
        assert meta["round"] == n
        rev = {"video_sha256": meta["video_sha256"], "scores": {k: 2.0 for k in RV.CATEGORIES}, "release": "reject",
               "top_problems": [], "new_lessons": []}
        (tmp_path / "out" / "demo" / "improve" / f"round{n}" / "review.json").write_text(json.dumps(rev))
        res = RV.validate("demo")
        assert res["verdict"] == ("revise" if n == 1 else "deliver")
    assert RV.packet("demo", tiny_video)["verdict"] == "deliver"


def test_review_must_match_the_video(tiny_video, tmp_path, monkeypatch):
    monkeypatch.setattr(RV, "OUT", tmp_path / "out")
    RV.packet("demo", tiny_video)
    (tmp_path / "out" / "demo" / "improve" / "round1" / "review.json").write_text(
        json.dumps({"video_sha256": "nope", "scores": {k: 4 for k in RV.CATEGORIES}}))
    with pytest.raises(SystemExit):
        RV.validate("demo")


def test_reflect_counts_failures_and_adds_candidates(tmp_path):
    p = tmp_path / "l.yaml"
    LS.save([{"id": "render.sixty-fps", "stage": "render", "rule": "60 fps", "why": "Caesar", "status": "active",
              "checks": ["video.fps"], "hits": 1, "seen_in": []}], p)
    chk = {"verdict": "fail", "fails": ["video.fps", "video.black"], "warns": ["audio.line_pop"], "meta": {},
           "results": [{"id": "video.fps", "level": "fail", "message": "24 fps"},
                       {"id": "video.black", "level": "fail", "message": "black at 3 s"},
                       {"id": "audio.line_pop", "level": "warn", "message": "maybe an sfx"}]}
    rev = {"problems": [{"problem": "x", "lesson_ids": ["render.sixty-fps"]}],
           "new_lessons": [{"stage": "scene", "rule": "Keep the phone screen readable.", "why": "blur"}]}
    out = RF.reflect("ep1", chk, rev, path=p)
    ls = {x["id"]: x for x in LS.load(p)}
    assert ls["render.sixty-fps"]["hits"] == 3
    assert any(x["checks"] == ["video.black"] and x["status"] == "active" for x in ls.values())
    assert any(x["status"] == "candidate" and x["stage"] == "scene" for x in ls.values())
    assert out["lessons_created"]


def test_insights_compare_mature_videos_only(tmp_path, monkeypatch):
    perf, ins = tmp_path / "p.jsonl", tmp_path / "i.md"
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    rows = []
    for i in range(6):
        rows.append({"at": "2026-12-20T05:00:00Z", "platform": "youtube", "id": f"s{i}", "title": f"Sketch {i}?",
                     "published": "2026-12-10T11:00:00Z", "age_h": 240, "seconds": 22, "views": 3000 + i,
                     "likes": 90, "comments": 3})
        rows.append({"at": "2026-12-20T05:00:00Z", "platform": "youtube", "id": f"o{i}", "title": f"Old science {i}",
                     "published": "2026-11-20T11:00:00Z", "age_h": 700, "seconds": 45, "views": 800 + i,
                     "likes": 10, "comments": 0})
    rows.append({"at": "2026-12-20T05:00:00Z", "platform": "youtube", "id": "new", "title": "Brand new",
                 "published": "2026-12-19T11:00:00Z", "age_h": 18, "seconds": 22, "views": 5, "likes": 0, "comments": 0})
    ST.save(rows, perf)
    monkeypatch.setattr(ST, "kinds", lambda: {})
    saved = []
    monkeypatch.setattr(LS, "save", lambda ls, path=None: saved.append(ls))
    monkeypatch.setattr(LS, "load", lambda path=None: [])
    txt = ST.insights(perf, ins, now)
    assert "12 at least 3 days old" in txt and "Brand new" not in txt
    assert "sketch: 3002 views" in txt
    assert saved and any(x["id"] == "stats.kind" for x in saved[-1])


def test_iso_duration():
    assert ST.iso_seconds("PT27S") == 27 and ST.iso_seconds("PT1M2S") == 62


def test_motion_stats_tell_a_still_video_from_a_moving_one():
    rng = np.random.default_rng(0)
    base = rng.integers(0, 255, (170, 96)).astype(np.uint8)
    still = np.stack([base] * 40)
    moving = np.stack([np.roll(base, 3 * k, axis=1) for k in range(40)])
    assert C.motion_stats(still)["still_share"] == 1.0
    m = C.motion_stats(moving)
    assert m["still_share"] == 0.0 and m["motion_med"] > C.MOTION_MIN


def test_gap_sound_measures_the_pauses_against_the_voice():
    sr = C.SR
    tl = {"lines": [{"start": 0.0, "dur": 1.0}, {"start": 2.0, "dur": 1.0}]}
    t = np.arange(3 * sr) / sr
    voice = np.where((t < 1.0) | (t >= 2.0), 0.3 * np.sin(2 * np.pi * 220 * t), 0.0)
    quiet = C.gap_sound(voice, tl)
    loud = C.gap_sound(voice + np.where((t >= 1.4) & (t < 1.6), 0.3 * np.sin(2 * np.pi * 900 * t), 0.0), tl)
    assert quiet["gap_sound_db"] < -40 and abs(loud["gap_sound_db"]) < 1.5
    assert abs(loud["wordless_share"] - 0.33) < 0.03
