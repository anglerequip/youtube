"""Objective checks on a finished video and its package. No model judges these; they are measured.

Every check has an id. A lesson in lessons.yaml names the checks that catch it, so a failing check is
counted against that lesson by `reflect` (repeat failures float to the top of the next brief).

Works on any final MP4 (sketch ads or the three.js episodes). With the voice timeline.json it also checks
each spoken line against the others, which is what caught the "Budget?" blast.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np

SR = 48000

# limits (Caesar's rules and the platform targets they come from)
LUFS_TARGET, LUFS_TOL = -14.0, 2.0        # Shorts/TikTok normalise to about -14 LUFS
TRUE_PEAK_MAX = -1.0                      # dBTP, so platform re-encodes don't clip
LINE_SPIKE_DB = 5.0                       # a line this much louder than the median line is a blast
WINDOW_SPIKE_DB = 10.0                    # without a timeline: 400 ms window this far above the speech level
FPS = 60.0                                # Caesar, 2026-12-04: every video at 60 fps
MIN_S, MAX_S = 15.0, 60.0                 # Caesar, 2026-11-19: length follows the story, 15-60 s
HOOK_VOICE_S = 0.8                        # the first words start inside this (hook in under 3 s)
FREEZE_S = 3.0                            # no picture holds still longer (CLAUDE.md shot craft rule 5)
BLACK_S = 0.3


def R(cid: str, level: str, msg: str, value=None, limit=None) -> dict:
    return {"id": cid, "level": level, "message": msg, "value": value, "limit": limit}


def probe(video: Path) -> dict:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def _rate(s: str) -> float:
    a, _, b = (s or "0/1").partition("/")
    return float(a) / float(b or 1) if float(b or 1) else 0.0


def audio_samples(video: Path) -> np.ndarray:
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def loudness(video: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", txt)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", txt)
    return {"lufs": float(i.group(1)) if i else None,
            "true_peak_db": float(p.group(1)) if p and p.group(1) != "-inf" else None}


def db(x: float) -> float:
    return float(20 * np.log10(x + 1e-12))


def window_levels(m: np.ndarray, win: float = 0.4, hop: float = 0.1) -> tuple[np.ndarray, np.ndarray]:
    w, h = int(win * SR), int(hop * SR)
    if len(m) < w:
        return np.array([0.0]), np.array([db(np.sqrt(np.mean(m ** 2))) if len(m) else -120.0])
    starts = np.arange(0, len(m) - w + 1, h)
    sq = np.concatenate([[0.0], np.cumsum(m ** 2)])
    rms = np.sqrt((sq[starts + w] - sq[starts]) / w)
    return starts / SR, 20 * np.log10(rms + 1e-12)


def audio_checks(m: np.ndarray, timeline: dict | None = None) -> tuple[list[dict], dict]:
    out, meta = [], {}
    if not len(m):
        return [R("audio.missing", "fail", "the video has no audio track")], meta
    peak = db(np.abs(m).max())
    clipped = int(np.sum(np.abs(m) >= 0.999))
    meta["sample_peak_db"] = round(peak, 2)
    out.append(R("audio.clipping", "fail" if clipped > 3 else "pass",
                 f"{clipped} clipped samples" if clipped > 3 else "no clipping", clipped, 3))

    t, lv = window_levels(m)
    active = lv[lv > -45]
    speech = float(np.median(active)) if len(active) else -120.0
    meta["speech_level_db"] = round(speech, 1)
    first = float(t[np.argmax(lv > speech - 12)]) if len(active) else None
    meta["first_sound_s"] = first
    if first is not None:
        out.append(R("audio.late_start", "warn" if first > HOOK_VOICE_S else "pass",
                     f"first voice/sound at {first:.2f} s" + (" (the hook should start at once)" if first > HOOK_VOICE_S else ""),
                     round(first, 2), HOOK_VOICE_S))

    if timeline and timeline.get("lines"):
        lines = []
        for L in timeline["lines"]:
            a, b = int(L["start"] * SR), int((L["start"] + L["dur"]) * SR)
            seg = m[a:b]
            if len(seg):
                lines.append((L, db(np.sqrt(np.mean(seg ** 2))), db(np.abs(seg).max())))
        med = float(np.median([x[1] for x in lines]))
        hot = [(L, round(x - med, 1)) for L, x, _ in lines if x - med > LINE_SPIKE_DB]
        meta["line_spread_db"] = round(max(x for _, x, _ in lines) - med, 1)
        out.append(R("audio.line_spike", "fail" if hot else "pass",
                     ("lines much louder than the rest: " + ", ".join(
                         f"#{L.get('i')} {L.get('who', '')} \"{L.get('text', '')[:30]}\" +{d} dB at {L['start']:.1f}s"
                         for L, d in hot)) if hot else f"all lines within {LINE_SPIKE_DB:.0f} dB of the median line",
                     meta["line_spread_db"], LINE_SPIKE_DB))
        # a pop: the first 30 ms of a line peaking far above the line's own level (cut not at a zero crossing)
        pops = []
        for L, lvl, _ in lines:
            a = int(L["start"] * SR)
            head = m[max(0, a - int(0.01 * SR)):a + int(0.03 * SR)]
            if len(head) and db(np.abs(head).max()) - lvl > 18 and db(np.abs(head).max()) > -8:
                pops.append(f"#{L.get('i')} at {L['start']:.2f}s")
        out.append(R("audio.line_pop", "warn" if pops else "pass",
                     ("sharp click at the start of " + ", ".join(pops) + " (a cut off the zero crossing, or an sfx placed there)") if pops else "no clicks at line starts",
                     len(pops), 0))
    else:
        spikes = [round(float(x), 1) for x, v in zip(t, lv) if v - speech > WINDOW_SPIKE_DB]
        spikes = [s for i, s in enumerate(spikes) if not i or s - spikes[i - 1] > 0.5]
        out.append(R("audio.window_spike", "fail" if spikes else "pass",
                     f"sudden loud moments at {spikes[:8]} s" if spikes else "no sudden loud moments",
                     len(spikes), 0))
    return out, meta


def voice_checks(timeline: Path) -> list[dict]:
    """Before the mix: find voice lines a loudness normaliser cannot measure. EBU R128 gates in 400 ms blocks,
    so a one-word line ("Budget?", "No.") reads as -70 LUFS or -inf; a mixer that trusts that reading boosts
    it without limit and the limiter crushes it into a distorted blast (Half a Rod, 2026-12-05). The final
    master hides this (the limiter evens the levels), so it has to be caught here, on the lines."""
    tl = json.loads(Path(timeline).read_text(encoding="utf-8"))
    base, bad, short = Path(timeline).parent, [], []
    for L in tl.get("lines", []):
        wav = base / L["wav"]
        if not wav.exists():
            continue
        if L.get("dur", 1) < 0.4:
            short.append(f"#{L['i']} \"{L.get('text', '')}\" {L['dur']:.2f}s")
        lv = loudness(wav)["lufs"]
        if lv is None or lv <= -69:
            bad.append(f"#{L['i']} \"{L.get('text', '')}\"")
    out = [R("voice.unmeasurable_line", "warn" if bad else "pass",
             ("too short to measure (the mixer must not gain these from a LUFS reading): " + ", ".join(bad)) if bad
             else "every line has a measurable loudness", len(bad), 0)]
    if short:
        out.append(R("voice.short_lines", "warn", "lines under 0.4 s (check them by ear in the mix): " + ", ".join(short),
                     len(short), 0))
    return out


def video_checks(video: Path, info: dict) -> tuple[list[dict], dict]:
    out, meta = [], {}
    vs = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    if not vs:
        return [R("video.missing", "fail", "no video stream")], meta
    fps = _rate(vs.get("avg_frame_rate") or vs.get("r_frame_rate"))
    w, h = int(vs.get("width", 0)), int(vs.get("height", 0))
    dur = float(info["format"].get("duration", 0))
    meta.update(fps=round(fps, 2), width=w, height=h, duration_s=round(dur, 2))
    out.append(R("video.fps", "fail" if abs(fps - FPS) > 0.5 else "pass", f"{fps:.2f} fps", round(fps, 2), FPS))
    out.append(R("video.vertical", "warn" if (w, h) != (1080, 1920) else "pass", f"{w}x{h}", f"{w}x{h}", "1080x1920"))
    out.append(R("video.duration", "fail" if not MIN_S <= dur <= MAX_S else "pass", f"{dur:.1f} s",
                 round(dur, 1), f"{MIN_S:.0f}-{MAX_S:.0f}"))
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(video), "-an", "-vf",
                        f"scale=270:-2,blackdetect=d={BLACK_S}:pix_th=0.06,freezedetect=n=0.002:d={FREEZE_S}",
                        "-f", "null", "-"], capture_output=True, text=True)
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    blacks = [b for b in blacks if b[0] < dur - 1.0]           # a fade to black at the very end is fine
    out.append(R("video.black", "fail" if blacks else "pass",
                 f"black picture at {[round(a, 1) for a, _ in blacks]} s" if blacks else "no black gaps", len(blacks), 0))
    fz = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    fd = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r.stderr)]
    if len(fd) < len(fz):
        fd.append(dur - fz[-1])
    holds = [f"{a:.1f}s for {d:.1f}s" for a, d in zip(fz, fd)]
    out.append(R("video.frozen", "warn" if holds else "pass",
                 ("picture holds still: " + ", ".join(holds)) if holds else f"no still picture over {FREEZE_S:.0f} s",
                 len(holds), 0))
    return out, meta


# ---- craft: what the reference study measured (docs/styles/SKETCH_V2.md). Nine reference skit ads against our
# first six sketches, 2026-12-06: theirs move (median change 1.4-6.1 against our 0.3-0.8), almost never sit still
# (0-19 % of the time against 23-56 %), and fill the pauses with sound as loud as the voice (-3 to +5 dB against
# -7 to -12 dB). These are warnings: they point at a flat video, they don't prove one.
MOTION_MIN = 1.0                          # median picture change between frames 0.1 s apart (0-255 grey, cuts left out)
STILL_MAX = 0.20                          # share of 0.1 s steps where nothing moves
SHOT_MAX_S = 6.0                          # longest single shot
GAP_SOUND_MIN_DB = -6.0                   # median over the pauses: loudest moment in the pause against the voice level
WORDLESS_MIN = 0.20                       # share of the runtime with nobody talking (room for action and sound)


def motion_stats(fr: np.ndarray, fps: float = 10.0) -> dict:
    """fr: grey frames (n, h, w) sampled at `fps`. The bottom 32 % (captions) is left out."""
    n, h, _ = fr.shape
    top = fr[:, : int(h * 0.68), :].astype(np.float32)
    d = np.abs(np.diff(top, axis=0)).mean(axis=(1, 2))
    thr = max(12.0, float(np.median(d)) * 8)
    cuts = [i for i in range(len(d)) if d[i] > thr and (i == 0 or d[i - 1] <= thr)]
    shots = np.diff([0.0] + [(c + 1) / fps for c in cuts] + [n / fps])
    dn = d[d <= thr]
    return {"motion_med": round(float(np.median(dn)), 2), "still_share": round(float((dn < 0.35).mean()), 2),
            "cuts": len(cuts), "shot_mean_s": round(float(shots.mean()), 2), "shot_max_s": round(float(shots.max()), 1)}


def gap_sound(m: np.ndarray, timeline: dict) -> dict:
    """the loudest 50 ms in each pause between lines, relative to the level of the speech (90th percentile)"""
    w = int(0.05 * SR)
    lv = np.array([db(float(np.sqrt(np.mean(m[i:i + w] ** 2)))) for i in range(0, len(m) - w, w)])
    tt = np.arange(len(lv)) * 0.05
    talk = np.zeros(len(lv), bool)
    for L in timeline["lines"]:
        talk |= (tt >= L["start"]) & (tt < L["start"] + L["dur"])
    if not talk.any() or talk.all():
        return {"gaps": 0}
    voice = float(np.percentile(lv[talk], 90))
    gaps, i = [], 0
    while i < len(lv):
        if not talk[i]:
            j = i
            while j < len(lv) and not talk[j]:
                j += 1
            if (j - i) * 0.05 >= 0.4:
                gaps.append(float(lv[i:j].max()) - voice)
            i = j
        else:
            i += 1
    return {"gaps": len(gaps), "gap_sound_db": round(float(np.median(gaps)), 1) if gaps else None,
            "wordless_share": round(float((~talk).mean()), 2)}


def craft_checks(video: Path, m: np.ndarray | None, timeline: dict | None) -> tuple[list[dict], dict]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "fps=10,scale=96:170", "-pix_fmt", "gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)
    out, meta = [], {}
    if len(fr) >= 96 * 170 * 3:
        ms = motion_stats(fr[: len(fr) // (96 * 170) * 96 * 170].reshape(-1, 170, 96))
        meta.update(ms)
        out.append(R("craft.motion", "warn" if ms["motion_med"] < MOTION_MIN else "pass",
                     f"picture change {ms['motion_med']} (reference ads 1.4-6.1)", ms["motion_med"], MOTION_MIN))
        out.append(R("craft.still", "warn" if ms["still_share"] > STILL_MAX else "pass",
                     f"nothing moves {ms['still_share'] * 100:.0f} % of the time", ms["still_share"], STILL_MAX))
        out.append(R("craft.longest_shot", "warn" if ms["shot_max_s"] > SHOT_MAX_S else "pass",
                     f"longest shot {ms['shot_max_s']} s, average {ms['shot_mean_s']} s", ms["shot_max_s"], SHOT_MAX_S))
    if m is not None and timeline:
        gs = gap_sound(m, timeline)
        meta.update(gs)
        if gs.get("gap_sound_db") is not None:
            out.append(R("craft.gap_sound", "warn" if gs["gap_sound_db"] < GAP_SOUND_MIN_DB else "pass",
                         f"sound in the pauses {gs['gap_sound_db']:+.1f} dB against the voice (reference ads -3 to +5)",
                         gs["gap_sound_db"], GAP_SOUND_MIN_DB))
            out.append(R("craft.wordless", "warn" if gs["wordless_share"] < WORDLESS_MIN else "pass",
                         f"{gs['wordless_share'] * 100:.0f} % of the runtime has nobody talking (reference ads 24-34 %)",
                         gs["wordless_share"], WORDLESS_MIN))
    return out, meta


EM_DASH = "\u2014"


def package_checks(pkg: dict) -> list[dict]:
    out = []
    title, desc = pkg.get("title", ""), pkg.get("description", "")
    out.append(R("package.em_dash", "fail" if EM_DASH in title + desc + " ".join(pkg.get("tags", [])) else "pass",
                 "em dash in the copy (AnglerMind rule)" if EM_DASH in title + desc else "no em dash"))
    bare = re.sub(r"#\w+", "", title).strip()
    out.append(R("package.title_length", "warn" if not 25 <= len(bare) <= 70 else "pass",
                 f"title is {len(bare)} characters (aim 40-60)", len(bare), "40-60"))
    tags = [t.lower() for t in re.findall(r"#(\w+)", desc)]
    topical = [t for t in tags if t != "shorts"]
    out.append(R("package.hashtags", "warn" if not 3 <= len(topical) <= 5 else "pass",
                 f"{len(topical)} topical hashtags", len(topical), "3-5"))
    body = desc.split("\n\n")
    out.append(R("package.comment_question", "pass" if any("?" in p for p in body[1:4]) else "warn",
                 "a comment question near the top" if any("?" in p for p in body[1:4])
                 else "no one-line comment question after the hook"))
    out.append(R("package.site_link", "pass" if "anglermind.com" in desc else "fail",
                 "links anglermind.com" if "anglermind.com" in desc else "description never names anglermind.com"))
    amazon = re.search(r"amazon\.|amzn\.", desc, re.I)
    out.append(R("package.no_affiliate", "fail" if amazon else "pass",
                 "links straight to Amazon (must go to anglermind.com)" if amazon else "no direct affiliate links"))
    out.append(R("package.notes", "pass" if (pkg.get("packaging_notes") or "").strip() else "warn",
                 "packaging_notes explain the title and hashtag research" if pkg.get("packaging_notes")
                 else "no packaging_notes (title reasoning and hashtag research)"))
    return out


def run(video: Path, timeline: Path | None = None, package: Path | None = None) -> dict:
    info = probe(video)
    extra = voice_checks(timeline) if timeline else []
    tl = json.loads(Path(timeline).read_text(encoding="utf-8")) if timeline else None
    res, meta = video_checks(video, info)
    m = None
    if any(s.get("codec_type") == "audio" for s in info["streams"]):
        m = audio_samples(video)
        a, am = audio_checks(m, tl)
        res += a
        meta.update(am)
        ln = loudness(video)
        meta.update(ln)
        if ln["lufs"] is not None:
            off = abs(ln["lufs"] - LUFS_TARGET) > LUFS_TOL
            res.append(R("audio.loudness", "warn" if off else "pass", f"{ln['lufs']:.1f} LUFS", ln["lufs"],
                         f"{LUFS_TARGET:.0f} +-{LUFS_TOL:.0f}"))
        if ln["true_peak_db"] is not None:
            res.append(R("audio.true_peak", "fail" if ln["true_peak_db"] > TRUE_PEAK_MAX else "pass",
                         f"true peak {ln['true_peak_db']:.1f} dBTP", ln["true_peak_db"], TRUE_PEAK_MAX))
    else:
        res.append(R("audio.missing", "fail", "the video has no audio track"))
    res += extra
    c, cm = craft_checks(video, m, tl)
    res += c
    meta.update(cm)
    if package:
        res += package_checks(json.loads(Path(package).read_text(encoding="utf-8")))
    fails = [r["id"] for r in res if r["level"] == "fail"]
    warns = [r["id"] for r in res if r["level"] == "warn"]
    return {"video": str(video), "verdict": "fail" if fails else "pass", "fails": fails, "warns": warns,
            "meta": meta, "results": res}


def report(r: dict) -> str:
    icon = {"fail": "FAIL", "warn": "warn", "pass": " ok "}
    lines = [f"# Checks: {Path(r['video']).name}  ->  {r['verdict'].upper()}", ""]
    for x in sorted(r["results"], key=lambda x: ("fail", "warn", "pass").index(x["level"])):
        lines.append(f"[{icon[x['level']]}] {x['id']}: {x['message']}")
    return "\n".join(lines)
