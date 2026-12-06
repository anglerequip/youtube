"""Cloud TikTok queue: schedules each new video on the AnglerMind TikTok through Buffer, with no PC.

Caesar (2026-12-04, thread "Set up AnglerMind TikTok account") picked Buffer over our own TikTok app:
TikTok's Content Sharing Guidelines refuse "a utility tool to help upload contents to the account(s) you
or your team manages", and an app that has not passed TikTok's audit can only post as "Only me" to a
private account. Buffer is an audited TikTok partner, so posts it publishes are public.

Rules:
  * every video the YouTube job schedules joins this queue too (cloud_post.py copies it here), and goes
    live on TikTok at the same time as on YouTube; a time already in the past becomes "in 15 minutes";
  * at most MAX_PENDING posts wait in Buffer at once (the free plan holds 10 per channel);
  * posts are at least MIN_GAP apart on TikTok, like the YouTube spacing rule;
  * never the same video twice (content/ledger/tiktok.jsonl records every TikTok scheduled).

Queue layout (one folder per video, earliest `publish_at` first):
  autopilot_queue_tiktok/<slug>/package.json  {"title", "caption", "publish_at" (RFC 3339 UTC),
                                                "queued_at", "is_ai_generated": false}
  autopilot_queue_tiktok/<slug>/video.mp4
After Buffer has the video and the post is scheduled, the folder is deleted (Caesar's clean-up rule).

Runs inside GitHub Actions (.github/workflows/publish.yml). Secret: BUFFER_API_KEY. Optional variable:
BUFFER_TIKTOK_CHANNEL_ID (else the organization's only TikTok channel). Nothing here prints a secret.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "autopilot_queue_tiktok"
LOG = ROOT / "content" / "ledger" / "tiktok.jsonl"
API = "https://api.buffer.com"
UPLOADS = "https://uploads.buffer.com/uploads"
MAX_PENDING = 10   # the Buffer free plan holds 10 per channel; 4 a day needs the full room (Caesar, 2026-12-05)
MIN_GAP = timedelta(hours=4)
LEAD = timedelta(minutes=15)
# Caesar, 2026-12-05 ("Do we really need the ai generated tags on tiktok? Can we remove that ... I dont mind risking
# the account"): TikTok posts no longer carry TikTok's AI-generated label. YouTube and Facebook keep theirs.
TIKTOK_AI_LABEL = False
RELABEL = QUEUE / "relabel_off.json"     # Buffer post ids already scheduled whose AI label should be switched off
CAPTION_MAX = 2200


def posted() -> dict[str, dict]:
    out: dict[str, dict] = {}
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[d["slug"]] = d
    return out


def log_post(slug: str, post_id: str, when: datetime) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"slug": slug, "buffer_post_id": post_id, "posted_at": _fmt(when),
                             "how": "cloud queue via Buffer"}) + "\n")


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _fmt(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def caption(title: str, description: str) -> str:
    """TikTok caption: the title, then the YouTube description without Shorts-only hashtags."""
    from .tagline import rebrand
    desc = rebrand(description or "")
    desc = re.sub(r"(?i)#shorts?\b\s*", "", desc).strip()
    title = re.sub(r"(?i)\s*#shorts?\b", "", title).strip()
    text = f"{title.strip()}\n\n{desc}".strip() if desc else title.strip()
    return text[:CAPTION_MAX]


def enqueue(src: Path, pkg: dict, publish_at: str | None = None, now: datetime | None = None) -> Path | None:
    """Copy a video the YouTube job just scheduled into the TikTok queue (the folder itself moves on to
    Facebook). Returns the new folder, or None when that video is already on TikTok or queued."""
    slug = src.name
    if slug in posted() or (QUEUE / slug).exists() or not (src / "video.mp4").exists():
        return None
    now = now or datetime.now(timezone.utc)
    dst = QUEUE / slug
    dst.mkdir(parents=True)
    shutil.copy2(src / "video.mp4", dst / "video.mp4")
    tk = {"title": re.sub(r"\s*#shorts", "", pkg["title"], flags=re.I).strip(), "caption": caption(pkg["title"], pkg.get("description", "")),
          "publish_at": publish_at or pkg.get("publish_at") or _fmt(now),
          "queued_at": _fmt(now), "is_ai_generated": TIKTOK_AI_LABEL,
          "publish_now": bool(pkg.get("publish_now", False))}
    for k in ("replaces_buffer", "replaces_slug"):       # a replacement video carries the post it replaces
        if pkg.get(k):
            tk[k] = pkg[k]
    (dst / "package.json").write_text(json.dumps(tk, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dst


def queue_folders() -> list[Path]:
    folders = [p for p in QUEUE.glob("*") if (p / "package.json").exists() and (p / "video.mp4").exists()]

    def key(p: Path):
        pkg = json.loads((p / "package.json").read_text(encoding="utf-8"))
        return (pkg.get("publish_at", "9999"), p.name)
    return sorted(folders, key=key)


def plan_time(wanted: datetime, now: datetime, log: dict[str, dict]) -> datetime:
    """The time this post goes live: its YouTube time, not in the past, MIN_GAP from other TikToks."""
    when = max(wanted, now + LEAD)
    taken = sorted(_ts(d["posted_at"]) for d in log.values() if d.get("posted_at"))
    moved = True
    while moved:
        moved = False
        for t in taken:
            if abs(when - t) < MIN_GAP:
                when, moved = t + MIN_GAP, True
    return when


def pending(log: dict[str, dict], now: datetime) -> int:
    return sum(1 for d in log.values() if d.get("posted_at") and _ts(d["posted_at"]) > now)


class Buffer:
    def __init__(self, key: str):
        import requests
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {key}"
        self._org = None

    def gql(self, query: str, variables: dict | None = None) -> dict:
        r = self.s.post(API, json={"query": query, "variables": variables or {}}, timeout=60)
        d = r.json() if r.content else {}
        if r.status_code >= 400 or d.get("errors"):
            msgs = [e.get("message", "") for e in d.get("errors", [])] or [r.text[:300]]
            raise RuntimeError(f"Buffer API: HTTP {r.status_code} {'; '.join(msgs)[:300]}")
        return d["data"]

    def org(self) -> str:
        if not self._org:
            orgs = self.gql("query { account { organizations { id name } } }")["account"]["organizations"]
            if not orgs:
                raise RuntimeError("Buffer account has no organization")
            self._org = orgs[0]["id"]
        return self._org

    def tiktok_channel(self) -> str:
        cid = os.environ.get("BUFFER_TIKTOK_CHANNEL_ID", "").strip()
        if cid:
            return cid
        q = "query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id service name } }"
        chans = [c for c in self.gql(q, {"o": self.org()})["channels"] if str(c["service"]).lower() == "tiktok"]
        if len(chans) != 1:
            raise RuntimeError(f"expected one TikTok channel in Buffer, found {len(chans)}")
        print(f"Buffer TikTok channel: {chans[0]['name']}")
        return chans[0]["id"]

    def upload(self, video: Path) -> str:
        """Single-request tus upload (Buffer's limit is 100 MB per request; our Shorts are far smaller)."""
        size = video.stat().st_size
        if size > 100 * 1024 * 1024:
            raise RuntimeError(f"{video} is {size} bytes; over the 100 MB single-upload limit")

        def b64(s: str) -> str:
            return base64.b64encode(s.encode()).decode()
        meta = f"filename {b64(video.parent.name + '.mp4')},organizationId {b64(self.org())}"
        with video.open("rb") as fh:
            r = self.s.post(UPLOADS, data=fh, timeout=900, headers={
                "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
                "Upload-Length": str(size), "Upload-Metadata": meta})
        if r.status_code >= 400:
            raise RuntimeError(f"Buffer upload: HTTP {r.status_code} {r.text[:300]}")
        asset = r.json()
        if asset.get("status") == "failed":
            raise RuntimeError(f"Buffer could not process {video.parent.name}")
        return asset["id"]

    def tiktok_meta_fields(self) -> set[str]:
        """Field names Buffer accepts for TikTok post metadata (read from the schema, so nothing is guessed)."""
        q = 'query { __type(name: "PostInputMetaData") { inputFields { name type { name ofType { name } } } } }'
        t = self.gql(q).get("__type") or {}
        for f in t.get("inputFields") or []:
            if f["name"].lower() == "tiktok":
                tname = f["type"].get("name") or (f["type"].get("ofType") or {}).get("name")
                sub = self.gql('query($n: String!) { __type(name: $n) { inputFields { name } } }', {"n": tname})
                return {x["name"] for x in (sub.get("__type") or {}).get("inputFields") or []}
        return set()

    def delete_post(self, post_id: str) -> None:
        """Delete a scheduled Buffer post (used when a video is replaced). The mutation and its input are read from
        the schema, so nothing about the API is guessed."""
        q = "query { __schema { mutationType { fields { name args { name type { name kind ofType { name kind } } } } } } }"
        fields = self.gql(q)["__schema"]["mutationType"]["fields"]
        f = next((x for x in fields if x["name"].lower() == "deletepost"), None)
        if not f:
            raise RuntimeError("Buffer API has no deletePost mutation")
        arg = f["args"][0]
        tname = arg["type"].get("name") or (arg["type"].get("ofType") or {}).get("name")
        sub = self.gql('query($n: String!) { __type(name: $n) { kind inputFields { name } } }', {"n": tname}).get("__type") or {}
        if sub.get("kind") == "INPUT_OBJECT":
            key = next(n["name"] for n in sub["inputFields"] if n["name"] in ("id", "postId"))
            var, val = f"{tname}!", {key: post_id}
        else:
            var, val = f"{tname}!", post_id
        res = self.gql(f"mutation($v: {var}) {{ {f['name']}({arg['name']}: $v) {{ __typename }} }}", {"v": val})
        print(f"deleted Buffer post {post_id}: {res[f['name']]}")

    def set_ai_label(self, post_id: str, ai: bool) -> str:
        """Switch the TikTok AI-generated label on a scheduled post. The edit mutation and its input are read from the
        schema; if Buffer offers no way to edit a post's TikTok metadata, this raises and says so."""
        q = "query { __schema { mutationType { fields { name args { name type { name kind ofType { name kind } } } } } } }"
        fields = self.gql(q)["__schema"]["mutationType"]["fields"]
        f = next((x for x in fields if x["name"].lower() in ("editpost", "updatepost")), None)
        if not f:
            raise RuntimeError("Buffer API has no editPost/updatePost mutation; mutations: "
                               + ", ".join(sorted(x["name"] for x in fields)))
        arg = f["args"][0]
        tname = arg["type"].get("name") or (arg["type"].get("ofType") or {}).get("name")
        sub = self.gql('query($n: String!) { __type(name: $n) { inputFields { name } } }', {"n": tname}).get("__type") or {}
        names = {n["name"] for n in sub.get("inputFields") or []}
        key = next((k for k in ("id", "postId") if k in names), None)
        if not key or "metadata" not in names:
            raise RuntimeError(f"{f['name']} input {tname} has no id/metadata fields: {sorted(names)}")
        val = {key: post_id, "metadata": {"tiktok": {"isAiGenerated": ai}}}
        res = self.gql(f"mutation($v: {tname}!) {{ {f['name']}({arg['name']}: $v) {{ __typename "
                       "... on MutationError { message } }} }}", {"v": val})
        return str(res[f["name"]])

    def schedule(self, channel: str, asset: str, text: str, when: datetime, title: str, ai: bool) -> str:
        inp = {"text": text, "channelId": channel, "schedulingType": "automatic", "mode": "customScheduled",
               "dueAt": _fmt(when), "assets": [{"video": {"id": asset}}]}
        fields = self.tiktok_meta_fields()
        meta = {}
        if "isAiGenerated" in fields:
            meta["isAiGenerated"] = ai
        if "title" in fields:
            meta["title"] = title[:90]
        if meta:
            inp["metadata"] = {"tiktok": meta}
        q = ("mutation($i: CreatePostInput!) { createPost(input: $i) { "
             "... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }")
        res = self.gql(q, {"i": inp})["createPost"]
        if not res.get("post"):
            raise RuntimeError(f"Buffer refused the post: {res.get('message')}")
        return res["post"]["id"]


def run(dry_run: bool = False, now: datetime | None = None) -> int:
    now = now or datetime.now(timezone.utc)
    log = posted()
    for f in queue_folders():
        if f.name in log:
            print(f"removing {f.name} from the TikTok queue: already scheduled on TikTok")
            if not dry_run:
                shutil.rmtree(f)
    folders = [f for f in queue_folders() if f.name not in log]
    # replacements first (Caesar, 2026-12-05: re-mixed audio): delete the old scheduled post, which also frees its
    # place in Buffer, then the new folder is scheduled below like any other
    for f in folders:
        pkg = json.loads((f / "package.json").read_text(encoding="utf-8"))
        old, old_slug = pkg.get("replaces_buffer"), pkg.get("replaces_slug")
        if not old or dry_run or (old_slug and not log.get(old_slug, {}).get("posted_at")):
            continue
        if old_slug and _ts(log[old_slug]["posted_at"]) <= now + LEAD:
            print(f"{f.name}: {old_slug} is already live or about to go out on TikTok; replacement skipped")
            shutil.rmtree(f)
            continue
        key = os.environ.get("BUFFER_API_KEY")
        if not key:
            break
        try:
            Buffer(key).delete_post(old)
        except Exception as e:   # noqa: BLE001  keep the folder; the next run retries
            print(f"FAILED to delete Buffer post {old} for {f.name}: {type(e).__name__}: {str(e)[:300]}")
            continue
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"slug": old_slug, "buffer_post_id": "", "posted_at": None,
                                 "how": f"replaced by {f.name} (deleted Buffer post {old})"}) + "\n")
        log = posted()
    # posts scheduled before 2026-12-05 carry the AI label; switch it off where Buffer allows an edit
    if RELABEL.exists() and not dry_run and os.environ.get("BUFFER_API_KEY"):
        left = []
        for pid in json.loads(RELABEL.read_text(encoding="utf-8")):
            try:
                print(f"AI label off on Buffer post {pid}: {Buffer(os.environ['BUFFER_API_KEY']).set_ai_label(pid, False)}")
            except Exception as e:   # noqa: BLE001  report it; the post itself is untouched
                print(f"FAILED to switch off the AI label on {pid}: {type(e).__name__}: {str(e)[:400]}")
                left.append(pid)
        RELABEL.unlink()          # one attempt: a failure is reported, not retried every hour
        if left:
            print(f"AI label still on for {len(left)} scheduled posts (edit them in Buffer): {', '.join(left)}")
    if not folders:
        print("TikTok queue is empty")
        return 0
    room = MAX_PENDING - pending(log, now)
    print(f"TikTok queue: {len(folders)} waiting, room for {max(room, 0)} in Buffer")
    if room <= 0 or dry_run:
        return 0
    key = os.environ.get("BUFFER_API_KEY")
    if not key:
        print("BUFFER_API_KEY secret is missing; nothing posted to TikTok")
        return 0          # not a failure until Caesar's Buffer account exists
    buf, failures = Buffer(key), 0
    channel = buf.tiktok_channel()
    for f in folders[:room]:
        pkg = json.loads((f / "package.json").read_text(encoding="utf-8"))
        when = now + LEAD if pkg.get("publish_now") else plan_time(_ts(pkg["publish_at"]), now, log)
        try:
            asset = buf.upload(f / "video.mp4")
            pid = buf.schedule(channel, asset, pkg["caption"], when, pkg["title"], pkg.get("is_ai_generated", TIKTOK_AI_LABEL))
        except Exception as e:   # noqa: BLE001  keep the folder so the next run retries it
            failures += 1
            print(f"FAILED {f.name}: {type(e).__name__}: {str(e)[:300]}")
            continue
        print(f"scheduled {f.name} on TikTok for {_fmt(when)} (Buffer post {pid})")
        log_post(f.name, pid, when)
        log = posted()
        shutil.rmtree(f)
    return 1 if failures else 0


if __name__ == "__main__":
    if "--whoami" in sys.argv:
        b = Buffer(os.environ["BUFFER_API_KEY"])
        print("TikTok channel id:", b.tiktok_channel(), "| metadata fields:", sorted(b.tiktok_meta_fields()))
        sys.exit(0)
    sys.exit(run(dry_run="--dry-run" in sys.argv))
