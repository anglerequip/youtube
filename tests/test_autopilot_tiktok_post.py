import json
from datetime import datetime, timezone

import pytest

from factory.autopilot import tiktok_post as tk


@pytest.fixture
def q(tmp_path, monkeypatch):
    monkeypatch.setattr(tk, "QUEUE", tmp_path / "q")
    monkeypatch.setattr(tk, "LOG", tmp_path / "tiktok.jsonl")
    (tmp_path / "q").mkdir()
    return tmp_path


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def test_enqueue_copies_video_and_writes_caption(q, tmp_path):
    src = tmp_path / "src" / "pike-dawn"
    src.mkdir(parents=True)
    (src / "video.mp4").write_bytes(b"x")
    pkg = {"title": "Why Pike Bite at Dawn", "description": "Light matters.\n#shorts #fishing",
           "publish_at": "2026-12-05T07:00:00Z"}
    dst = tk.enqueue(src, pkg)
    assert (src / "video.mp4").exists() and (dst / "video.mp4").exists()
    out = json.loads((dst / "package.json").read_text())
    assert out["publish_at"] == "2026-12-05T07:00:00Z"
    assert out["caption"].startswith("Why Pike Bite at Dawn\n\nLight matters.")
    assert "#shorts" not in out["caption"] and "#fishing" in out["caption"]
    assert tk.enqueue(src, pkg) is None                       # already queued


def test_plan_time_keeps_gap_and_never_in_past(q):
    now = utc("2026-12-05T10:00:00")
    assert tk.plan_time(utc("2026-12-05T08:00:00"), now, {}) == utc("2026-12-05T10:15:00")
    tk.log_post("a", "1", utc("2026-12-05T12:00:00"))
    assert tk.plan_time(utc("2026-12-05T13:00:00"), now, tk.posted()) == utc("2026-12-05T16:00:00")


def test_no_key_posts_nothing_and_keeps_folder(q, monkeypatch):
    d = q / "q" / "a"
    d.mkdir()
    (d / "video.mp4").write_bytes(b"x")
    (d / "package.json").write_text(json.dumps({"title": "a", "caption": "a", "publish_at": "2026-12-05T08:00:00Z"}))
    monkeypatch.delenv("BUFFER_API_KEY", raising=False)
    assert tk.run(now=utc("2026-12-05T06:00:00")) == 0
    assert d.exists()


def test_scheduled_run_logs_and_cleans_up(q, monkeypatch):
    d = q / "q" / "a"
    d.mkdir()
    (d / "video.mp4").write_bytes(b"x")
    (d / "package.json").write_text(json.dumps({"title": "a", "caption": "cap", "publish_at": "2026-12-05T08:00:00Z"}))
    monkeypatch.setenv("BUFFER_API_KEY", "k")
    calls = []

    class Fake:
        def __init__(self, key): pass
        def tiktok_channel(self): return "c"
        def upload(self, v): return "asset"
        def schedule(self, ch, asset, text, when, title, ai):
            calls.append((ch, asset, text, when)); return "p1"
    monkeypatch.setattr(tk, "Buffer", Fake)
    assert tk.run(now=utc("2026-12-05T06:00:00")) == 0
    assert calls == [("c", "asset", "cap", utc("2026-12-05T08:00:00"))]
    assert not d.exists() and "a" in tk.posted()
