# The learning loop: every video makes the next one better

Caesar (2026-12-05): "for each video you are making, create a self improving program, research online how people do
it for ai agents for video generation, and then apply it to yourself." Code: `factory/improve/`. Memory:
`content/lessons/`.

## What the research says, and what we took from it

| Source | Idea | How we use it |
|---|---|---|
| Reflexion (Shinn et al., NeurIPS 2023, arXiv 2303.11366) | After each attempt the agent writes a short verbal lesson into memory and reads it before the next attempt. No retraining. | `lessons.yaml` is that memory; `brief` puts it in front of the next video before scripting and before building. |
| CineForge (arXiv 2608.29621) | Separate critics review each finished production, trace each failure to the earliest stage that caused it, and a pattern only changes the process after it recurs across several stories. Replay gates stop a fix from breaking something else. The scoring rubric stays separate from the loop. | Reviewers name the stage of every problem. A reviewer's new lesson is a *candidate* until a second video shows it. The objective checks are the regression gate. |
| VQQA (arXiv 2603.12310) | Targeted questions with per-question scores beat one global score; gains come in the first few rounds and then plateau; feeding the global score back hurt. | Eight scored categories plus "check each known lesson" questions; at most two rounds (Caesar's rule fits the plateau). |
| SPIRAL (arXiv 2603.08403) | Think, act, reflect: a critic scores each segment and a failed step is regenerated or replanned. | Same shape, with the human as the final judge: we fix and re-render, never ship round 3. |
| YouTube Analytics API (developers.google.com/youtube/analytics/metrics) | `views`, `engagedViews`, `averageViewPercentage`, `averageViewDuration`, `likes`, `comments`, `shares`, `subscribersGained` per video. | The daily `stats` job; real numbers outrank reviewer opinion. |

## The loop for one video

1. **Brief, before writing.** `python -m factory.improve brief --phase script --slug <slug>` prints the lessons for
   topic, script and packaging plus what the audience numbers say. Apply every line or write down why not.
2. **Brief, before building.** `brief --phase build` for voice, mix, scene, animation and render.
3. **Voice check, before the mix.** `check` with `--timeline` flags lines too short for a loudness meter
   (the "Budget?" bug), so the mixer never boosts from a bad reading.
4. **Checks, after the render.** `python -m factory.improve check <video.mp4> --timeline <timeline.json> --package
   <package.json> --slug <slug>`: 60 fps, 9:16, 15-60 s, no black gaps or frozen picture over 3 s, no clipping,
   -14 LUFS and -1 dBTP, every line within 5 dB of the others, clicks at line starts, the hook starts at once,
   title length, 3-5 hashtags, comment question, no em dash, links anglermind.com and never Amazon. A fail
   (exit code 1) is fixed before the video is queued; a warn is listened to or looked at.
5. **Independent review, at most two rounds.** `packet <slug> <video> --timeline ... --package ... --fact ... --tool ...`
   writes `out/<slug>/improve/roundN/` (phone-size contact sheet, blind frames, lines, lessons to check, brief).
   A fresh model context that never saw the maker's notes writes `review.json` there; `review <slug>` validates it
   (it must match the video's sha256) and records the round. Round two only if round one is under 3.0 or a
   reviewer rejects; after round two the verdict is `deliver` and Caesar decides.
6. **Reflect, after delivery.** `reflect <slug> --title ... --fact ... --tool ... --hook ...` writes the episode to
   `episodes.jsonl` and updates the lessons: failed checks count against their lesson (or create one), reviewer
   problems that repeat a lesson count against it, new reviewer lessons become candidates.
7. **Caesar's feedback is a lesson at once.** `lesson add --stage <stage> --rule "<one line>" --why "<what he said, date>"`.
8. **The audience answers.** `.github/workflows/learn.yml` runs `stats` every morning: every public Short's views,
   likes and comments (and retention, engaged views and shares once the token has the analytics permission) go to
   `performance.jsonl`; `insights.md` compares Shorts at least 3 days old (top and bottom three, sketches vs older
   formats, length, title shape). With 5+ videos a side and a 2x gap, the finding becomes an active lesson.

## Files

| File | What it is |
|---|---|
| `content/lessons/lessons.yaml` | Lesson memory. Edit by hand freely. `status: retired` keeps a lesson from being re-learned. |
| `content/lessons/episodes.jsonl` | One line per video: features (fact, tool, hook, title), check results, review scores. |
| `content/lessons/performance.jsonl` | Daily audience snapshots, one line per Short per day. |
| `content/lessons/insights.md` | What the numbers say; included in every script brief. |
| `out/<slug>/improve/` | Per-video checks, review rounds (not committed). |

## Known limits

- The finished master hides a short-line blast (the limiter evens the levels), so that bug is caught on the voice
  lines before the mix (`voice.unmeasurable_line`) and by the mixer's own check in `skits/mix.py`.
- `audio.line_pop` can be set off by a sound effect placed on a line start, so it is a warning.
- Retention needs the YouTube token to include `yt-analytics.readonly`. Until Caesar re-signs the token with it,
  insights use views, likes and comments.
- TikTok numbers are not read yet. Buffer schedules our TikToks, and reading statistics back through it has not
  been built or tested; until then TikTok results are added by hand when Caesar shares them.
