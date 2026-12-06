# AnglerMind Shorts factory

Read `docs/ARCHITECTURE.md` first. This file is the guide for a Claude session writing new episodes.
**Every visual must follow the Visual Blueprint below.** It is Caesar's chosen art style.

## AnglerMind (rebrand, Caesar 2026-11-26)

The channel was Counterphysical (counterintuitive physics). It is now **AnglerMind**: YouTube Shorts and TikTok
marketing for [anglermind.com](https://anglermind.com). Repo `anglerequip/youtube`; the folder on Caesar's PC stays
`D:\CounterPhysical\` (renaming it would break paths, scheduled tasks and the venv).

- **What AnglerMind is** (read from the site, 2026-11-26): a free web toolkit for anglers, in beta. Omni Map
  (measured-depth lake maps that rank spots for today), Plan My Trip, Lure Finder, Gear Finder, Solunar score,
  species guide, catch log, Ask AI. English and Swedish, Swedish lake data. Free, no sign-up, no card; it earns
  affiliate commission on some gear links. Taglines on the site: "Know the water before the first cast." and
  "Read the water. Gear up right." Re-check the site before quoting a feature or a number: it is still changing.
- **Two video types:**
  1. **Ads** (planned storyboard field `format: ad`, not wired into the factory yet): an original AnglerMind host sells one feature or one angler pain in 20-45 s, in the
     style module `docs/styles/HOST.md`. Here a call to action is allowed and required: one CTA line at the end
     ("link in bio" / "anglermind.com"), same wording every video. This overrides "no call to action" in step 4
     below for ads only.
  2. **Fishing explainers** (the existing pipeline): counterintuitive fishing science (fish vision, line physics,
     water temperature) with the same research and honesty rules as before, ending decisively with no CTA.
- **Honesty is stricter for ads, not looser.** Every feature, number and price said or shown must be true on
  anglermind.com that day and listed in `claims:` with the page as evidence. No fake testimonials, no invented
  user counts, no "best in the world", no attacks on named competitors or brands.
- **Characters are ours.** The host and every side character are original designs. Never parody or imitate an
  existing character, celebrity, show, film, game or meme character, even renamed. No profanity, no edgy
  references.
- The YouTube/TikTok/Facebook account names, handles and avatars are changed by Caesar in each app; code reads
  the name from `CHANNEL_NAME` (default `AnglerMind`).

## Writing a new episode

1. Pick a topic that is genuinely counterintuitive *and* simulatable with real physics or maths.
   Check `content/episodes/` so you don't repeat one. Never copy another channel's scripts,
   footage, branding or exact video concepts.
2. Research it. Put real, checkable sources and honest caveats in the storyboard. Never invent data
   or overstate a result to make it more dramatic.
3. Decide the story's natural length *before* writing it. **Content decides duration; duration never
   decides content.** There is no target length and no beat count. Answer these in the storyboard's
   `story:` block, then write exactly that story and stop at its payoff:
   1. How much explanation is actually required? (`steps:` the viewer genuinely needs, 0-6)
   2. How quickly can the viewer get the central idea? (`core_idea:` in one sentence)
   3. What makes this topic fascinating? (`fascination:`)
   4. Which details create suspense, surprise or curiosity? (keep them; they are the beats)
   5. Which details are unnecessary? (`cut:` list them with why, so nobody adds them back)
   6. How much build-up does the payoff need? (`buildup: low | medium | high`; `extras:` only for a
      history, twist or scale layer that earns its place)
   7. Where would continuing make it less entertaining? (`payoff:` the beat id; end within a sentence or two)

   ```yaml
   story:
     core_idea: "The bottom of a dropped slinky hovers until the collapse reaches it."
     fascination: "the bottom visibly defies gravity for a moment"
     steps: 2            # forces balance; the news travels down the spring
     buildup: low
     extras: []
     payoff: land
     cut: ["centre-of-mass maths: true but a second video", "steel-bar analogy: slows the ending"]
   end_hold_s: 1.0       # optional: how long the last picture holds after the last word
   ```
   Run `python -m factory length <slug>` before any voice or render: it turns the answers into a
   natural length and word budget and flags padding. As a guide, not a rule (reference hits ran
   23-39 s): a single surprising event usually lands in about 18-25 s, most explainers in 25-35 s, a
   multi-step story with a twist in 35-45 s, and only a genuinely rich topic needs 45-60 s. A video can
   finish at 21.4 or 41.8 s. Never add sentences to reach a length, never cut an explanation until it
   confuses, and fix a long script by cutting beats, not by speeding up the voice.
   QC hard limits are 10-90 s (`MIN_SECONDS`, `MAX_SECONDS`: technical guards, not targets); typically 18-45 s, up to 60 s only when the story earns it.
   TikTok Creator Rewards (pays only for videos longer than one minute) is opt-in per episode: `platforms: {tiktok: {creator_rewards: true}}`.
   It only reports whether the video qualifies; extend only with real content, never filler.
4. Create `content/episodes/<slug>/storyboard.yaml` (copy the structure of `falling-slinky`):
   - **Hook (first 1-2 s):** open on the surprising thing itself, already in motion. No "Did you
     know", "Have you ever wondered", "In this video".
   - **Development:** every sentence advances the explanation, raises curiosity, adds a striking
     detail or sets up the payoff. No recap of what was just said, no "so basically" transitions.
   - **Payoff:** the answer, twist or satisfying image. Then **end decisively**: no summary of the
     video, no generic conclusion ("and that's why..."), no artificial cliffhanger, no call to action.
   - Short spoken sentences; spell numbers the way they should be read.
   - `on_screen` for an occasional key phrase or equation, `sfx` (whoosh, thud, pop, tick, rise, ding).
   - Write for the voice (factory/voice_engine/expressive.py turns this into delivery, free):
     vary sentence length and keep it sounding like a person, not a summary; `*word*` stresses one key
     word (at most one or two per beat); `...` is a deliberate pause before a reveal; `!` only for real
     surprise; questions end in `?` (they get a longer pause). Captions drop the stars automatically.
5. Create `sim.py` with `class Sim(Scene)`. Sync to beats with `self.tl.start("<beat id>")`.
   Keep visuals between y=0.25 and y=0.90 of the frame (captions sit at about y=0.30).
   Add `self_checks()` comparing the simulation to theory, and `sfx_events()` for physical moments.
   Time every shot and animation from the narration (`tl.start`/`tl.end` of its beat): a shot lasts as
   long as it is visually relevant, never holds a finished animation, and is never rushed to save time.
   The video ends `end_hold_s` after the last word; never pad, loop or slow footage to fill time.
6. Fill in the single source of truth (docs/QA.md): `claims:` for every number spoken or shown (value or
   `sim:` from plan facts, scope, evidence), `absolute_ok:` for absolute words, `entities:` with risk
   category and visual contract, `hero:`. Export `facts` (and `events` + `observe()`) from plan.py and
   `probes()` from the scene.
7. Run `python -m factory produce <slug> --previews`. The pre-render gate blocks before the long render
   on any blocker; read `out/<slug>/qa/report.md` and fix the cause, not the symptom. After the render,
   independent reviewers (fresh context, never the generator) write `out/<slug>/qa/review/critique.json` and `critique_2.json` (two picture reviewers, averaged) and `out/<slug>/qa/review_audio/critique_audio.json` (sound);
   then `python -m factory qa-gate <slug>`. Never write or edit a critique yourself.
   At most two review rounds per video (Caesar): after round 2 the verdict is `deliver`, and the video goes to
   Caesar with its score and the reviewers' notes, whatever it scored. Caesar decides; don't start round 3.
   Fix anything QC flags. Commit the episode folder only (never `out/`, `data/`, `.env`).
7. Write the `publish:` block in storyboard.yaml (docs/PUBLISHING.md): a cover frame (`cover_at_s`), a
   cover headline of 3-5 words, the one key number for the cover card, 3-5 topical hashtags, and
   hand-written YouTube / TikTok / Facebook copy. Every number in it must also be a `claims:` entry.
   Once QA passes, the package (out/<slug>/publish/) is built automatically; check `review.md` and
   `cover.jpg`. Never approve or post on Caesar's behalf.

## Rules

- Nothing is ever published without Caesar's approval, per platform, for the exact package hash
  (factory/publishing). Approval is Caesar tapping **Post** on a Post/Skip card in the project chat
  that shows the platform's text and hash (or the optional Telegram button). Only after that tap run
  `python -m factory post <slug> <platform> --hash <hash> --by "Caesar via project chat"`.
  Do not add code paths that upload from the production workflow.
- AI labels stay on (YouTube synthetic media, TikTok is_aigc, Facebook AI info) unless Caesar says otherwise.
- Secrets only in `.env` / environment variables.
- Run `python -m pytest -q` before committing.

## Voices (Caesar, 2026-11-20)

- **Narrator** (solo episodes): ElevenLabs `TWutjvRaJqAX89preB4e` (`TTS_PROVIDER=elevenlabs`, `ELEVENLABS_VOICE_ID`).
  It replaces Kokoro `af_bella`, which stays as the free fallback (`TTS_PROVIDER=kokoro`).
- **Presenters** (two-character DUO episodes, `docs/styles/DUO.md`): man `3iY0r3RaYmOh6WfIwMIH` ("Matt", Caesar, 2026-11-21), woman `vChnJZ1Cu89g2XXumPfT` ("Lara", Caesar, 2026-11-21)
  (`ELEVENLABS_VOICE_MAN`, `ELEVENLABS_VOICE_WOMAN`).
- Don't re-voice an episode that is already published or scheduled.


---

# VISUAL BLUEPRINT (the house art style)

Source: frame-by-frame study of the reference Short youtube.com/shorts/jBTahEPAr-I (60.6 s,
608x1080 source), sampled every 2.5-3 s on 2026-11-19, with pixel colours read from the frames.
This describes the *style only*. We build every asset ourselves (procedural geometry, our own
colours tuned from these measurements, our own label and caption designs, our own branding).
Never reuse their footage, models, logo, wording or exact shots.

## 1. Overall look in one sentence
A **stylised low-poly 3D miniature world**, rendered like a real-time game engine (Blender Eevee /
three.js look): soft, warm, slightly desaturated daylight, hard sun shadows, gentle atmospheric haze,
and simple chunky vehicles that read instantly at phone size. It feels like a calm, tidy toy-model
diorama filmed by a drone, not a diagram and not photorealism.

## 2. Rendering
- Real 3D with perspective cameras. Flat-shaded or very lightly smoothed geometry, at the **higher
  polygon budget in section 11** (Caesar, 2026-11-20): the faceted look stays, but facets are fine, not chunky.
- One strong directional "sun" light + soft sky fill. **Hard-edged cast shadows** (cars, trees,
  posts) that are long and diagonal (low sun, roughly 25-35 deg elevation).
- Subtle ambient occlusion where objects meet the ground (cars sit "in" the world).
- **Bloom on emissive lights only** (brake lights, headlights, street lamps). Brake lights spill a red
  glow onto the asphalt behind the car. This glow is the main storytelling signal.
- Mild filmic tone mapping (ACES/AgX-like): no pure white, no pure black, soft highlight roll-off.
- Distance haze / fog that fades to a pale sky colour at the horizon (strong on long highway shots).
- Slight grain/texture on grass; everything else is clean, untextured colour.

## 3. Palette
Ground, road, sky, night and label values were read from frame pixels. Tree and car colours are
estimated by eye from the frames (marked *est.*), so tune them on our own renders.
| Element | Day | Notes |
|---|---|---|
| Grass, main | `#5a5725` `#64662d` `#676b32` | olive / khaki green, mottled with darker `#1c2912` patches |
| Grass, sunlit highway verges | `#848a4c` `#8c9355` | lighter, yellower |
| Asphalt, overhead shots | `#352b22` `#2d241b` `#495254` | **warm** very dark brown-grey, not blue-black |
| Asphalt, highway daylight | `#5a544a` `#534d44` | warm mid grey |
| Kerbs / shoulders / concrete | `#a89684` `#beb7a4` `#c7c7c7` | sandy light grey |
| Road markings | near-white `#e8e6df` | solid edge lines, dashed lane lines |
| Sky (day) | `#c7c8c7` → `#b8bdc3` | hazy pale grey-blue, almost no saturation |
| Low-poly trees (*est.*) | lime `#a7b84a`, olive `#7d8c35`, dark conifer `#3f5a2a` | faceted spheres and cones |
| Night base | `#121622` `#0d131a` `#080b16` | deep navy-black; grass `#1b271b` |
| Sunset highway | asphalt `#0d0e13`, warm shadow bands `#291c1b`, low orange sun | long tree-shadow stripes across lanes |
| Brake light / alert red | `#c92a2e` (glow `#ff3b30` at bloom) | used for "braking" and for label text |
| Label card | off-white `#e5e2d6` | |

Car body colours (*est.*) are muted pastels: cream `#d9c7a0`, off-white `#e6e3dc`, silver `#b9bdc2`,
powder blue `#8fa6c8`, lavender `#a99bc4`, butter yellow `#e2c45a`, teal `#2e8f86`, sand `#c9a77c`.
Never neon, never fully saturated. Mix colours randomly but evenly.

## 4. Objects
- **Cars:** chunky 1990s-style boxy hatchbacks, estates and sedans (one or two box bodies, a cabin box,
  dark tinted windows `#2b3038`, four dark wheels, rectangular red tail lights, small light plate).
  Some have roof racks. About 1.5-2 car lengths apart at rest. Same scale everywhere.
- **Roads:** clean asphalt, white edge lines, light concrete shoulder/kerb strip on both sides.
  Ring roads are perfect circles; highways are dead straight to a vanishing point.
- **Scenery:** faceted low-poly round trees and cone conifers, scattered, casting long shadows;
  wooden fence posts along highways; occasional tiny props (traffic cone, small white tent/shed,
  street lamps at night). Rolling low hills on the horizon. Sparse: scenery frames the action, never
  competes with it.

## 5. Camera
Five recurring shots, cut between every **2.5-4 s** (hard cuts, no wipes):
1. **Chase cam** low behind a car (about 1.5 m high, 6 m back), looking along the road. Used for the
   opening frame: motion and a car filling the lower third straight away.
2. **Overhead 3/4 aerial**, tilted 50-70 deg down, slowly drifting/orbiting.
3. **Straight top-down** "map" view of the whole system (e.g. the whole circuit), slowly rotating.
4. **Highway centreline** shot: camera above the lanes looking straight down the road, symmetric,
   strong vanishing point, cars receding into haze. Used for the causal chain beats.
5. **Big-picture pull-out**: very high, many lanes / long queue, shows scale.
Every shot moves a little: slow dolly, drift or orbit, eased. No shaky cam, no fast zooms.
Subject stays inside the vertical middle 60% of frame; captions own the band at about 72-75% height.

## 6. Captions (burned in)
- 1-3 words at a time, synced to the voice, **centred at about 73% of frame height**
  (about 27% up from the bottom).
- **White, no box, soft dark drop shadow** (blurred, low-opacity black), not a thick outline.
- Font: clean geometric sans, semi-bold/bold, sentence case as spoken (mostly lowercase; capital only
  at a sentence start, e.g. "So when a jam"). Cap height about 3% of frame height.
- No colour highlighting, no emoji, no pop-in bounce. Calm and readable.

## 7. Labels and annotations (sparingly)
- Small **off-white rounded card** with a soft shadow, red bold text for the key number, a smaller red
  word beneath. Example layout: big line "≈ 20 km/h", small line "backward".
- Appears near the top third, close to the thing it describes, only for the one number that matters.
- Ground-level highlight: a thin white ring/ellipse drawn on the road around the car in question.
- No arrows-everywhere, no HUD clutter, no graphs on top of the 3D world.

## 8. Transitions and pacing
- Hard cuts between camera angles; each new beat of narration usually gets a new angle.
- Time of day can change between scenes for variety (day → night → sunset), same world.
- Opening frame is already in motion (no title card, no logo sting). Ending loops visually.

## 9. Mood
Calm, curious, quietly cinematic. A clean model world where one simple rule produces a surprising
result. Warm daylight, muted colours, soft haze; the only saturated thing on screen is usually the red
that signals the phenomenon.

## 10. Our branding inside this style
- Small "ANGLERMIND" wordmark is optional and must stay out of the caption band.
- Our label cards may use our accent colours, but keep the off-white card + one strong colour rule.

## 11. Polygon budget (Caesar, 2026-11-20: "increase the poly in the videos")
Every new or edited model uses at least these segment counts. Prefer more on anything the camera gets close to.
| Geometry | Hero / close-up (presenters, the phenomenon object) | Background props (trees, cars, fences) |
|---|---|---|
| Sphere (width x height segments) | 48 x 36 or more | 24 x 16 or more |
| Cylinder / capsule radial segments | 24 or more (capsule cap segments 6) | 16 or more |
| Icosahedron detail (faceted crowns, hair locks) | 2 | 1 |
| Torus (tube x radial) | 12 x 32 | 8 x 20 |
| Lathe (segments x profile points) | 24 x 24 | 16 x 12 |
- Props and scenery may stay flat-shaded (stylised diorama). Presenters and other close-up characters are smooth-shaded
  high-poly: continuous lathe/tube bodies (40+ radial segments), heads 72 x 54, hair and beards built from tapered strands.
- Presenters come from `renderer/characters.js` (`man()` = the wizard, `woman()` = the young woman), already at this budget. Use them in place of
  the old wooden toy figure. They are Blender models: v7 (default, 2026-11-21) is built by `tools/blender/presenters_v7.py`
  (playful wizard, stylish art-student woman, about 3x the triangles of v6) and exported to
  `assets/characters/{wizard,woman}.glb`, run with the pip `bpy` module; the v6 pair (`tools/blender/presenters.py`) stays in
  `assets/characters/v6/` and a plan can ask for it with `"presenters": "v6"`; `renderer/boot.js` preloads them, so scene `build()` may stay
  synchronous and just call `man()`/`woman()`. Pose API: `p.pose({talk, blink, wave, point, headYaw, headPitch, headTilt, walk, t})`.
  Edit the Blender script and re-export rather than editing the GLBs. They are original designs: never restyle them, or any other model, to look like an
  existing character, celebrity or actor.
- Check render time after raising detail: a full 3D render must still finish in a reasonable time on Caesar's PC.


## 12. Optional style modules (Caesar, 2026-11-20)
Extra looks studied from TikToks Caesar shared. Use either one whole when the topic fits, or borrow single blocks
(an overlay, the weather, a caption style) into a normal episode. Both sit on top of sections 1-11 and the honesty rules.
- **DUO** (`docs/styles/DUO.md`): our two presenters as skeptic + explainer, fast alternating short lines, punch-in
  reaction close-ups, speaker-coloured captions (`caption_style: duo`, beat field `speaker: man|woman`), lighting `clear`.
- **HOST** (`docs/styles/HOST.md`, 2026-11-26): the ad format. One recurring original host in a new atmospheric
  set each video, speech on frame 0, product shown in hand and in POV inserts, plain white captions, fixed CTA.
- **BUILD** (`docs/styles/BUILD.md`): one hero object transforms step by step ("But X... so you Y"), callout labels,
  pill badges, gauges, shrink/grow arrows, dimension brackets, snow/blizzard, freeze and shatter, one-word ALL-CAPS
  captions (`caption_style: build`), lighting `blizzard`.
- Building blocks: `renderer/overlays.js` (2D, plan `overlays:`), `renderer/effects3d.js` (3D), presets in `renderer/world.js`.
- Copy techniques only. Never copy a reference's characters, creatures, models, scripts, screens or exact shots.

## Autopilot efficiency (Caesar, 2026-11-20, via the project coordinator)

These rules keep the hands-free pipeline cheap. They don't override the rules above.

1. **Reusable scene sets.** Build a small library (bedroom, street/traffic, kitchen, lab, outdoors) and
   have each new episode swap props and camera rather than model from scratch. A new set is added only
   when no existing one fits.
2. **One AI review round by default.** A second round runs only if round one scores under 3.0. The
   two-round maximum still applies, and after round two the verdict is `deliver`.
3. **Model per step.** Use the strongest model for scripts, fact checks and scene building. Use a
   cheaper model (Sonnet or Haiku) for routine work: packaging, topic-ledger checks, QA summaries.
4. **Fewer chat messages.** Post to the project chat only for a result, a blocker or a question that
   needs Caesar. Routine progress goes on the checklist.

## YouTube packaging (audit 2026-11-21)

Evidence: our first 11 Shorts (public counts 21 Nov). Like ratio was best on animal "how/why" topics with
slow motion (falling cat 3.5%, dog drinking 2.2%, cat stare 2.0%) and worst on gadget facts (touchscreen 0.6%).
Four Shorts made public within 7 h on 20 Nov (two in the same minute) got almost no views; the next three,
4-5 h apart, each reached 700-1,100. Sources: YouTube Help "Disclosing use of altered or synthetic content"
(answer 14328491), vidIQ "How does the YouTube Shorts algorithm work in 2026".

- **Spacing:** the cloud job (`factory/autopilot/cloud_post.py`) moves any publish time that is within 4 h of
  another Short on the channel. Plan at most 2-3 Shorts a day while the channel is new.
- **Title:** about 40-60 characters, the plain thing people search for plus the surprise ("Why Your Cat
  Stares While You Eat"). It must be true to the video; no bait the video doesn't pay off.
- **Description:** first line restates the hook as a question, then the answer in one or two sentences,
  sources, the how-it's-made line, the tagline, then 3-5 topical hashtags. More than 15 hashtags and YouTube
  ignores all of them (the job trims to 5). Tags are minor; the job dedupes them and keeps them under 500 chars.
- **Settings:** category 28 (Science & Technology), not made for kids, language en. Keep
  `contains_synthetic_media: true` because the voices are AI; YouTube says the label alone does not limit reach.
- **Comments:** the last beat may end on one specific question a viewer can answer in a word or two, drawn
  from the video ("Would you have guessed the dog or the cat?"). Never "like and subscribe". It counts inside
  the normal beat budget, not as extra length.
- **Loop:** the final shot and line should lead back into the hook frame so a replay feels seamless.
- **Playlists:** the job adds every Short to a series playlist picked from its tags (`tagline.playlist`), or
  `playlist` in the package.
- **Studio only (no API):** the Shorts "related video" link and pinning a comment. Do these in Studio when a
  signed-in browser is available; link each Short to the best-performing Short in the same series.

## 13. Look v3 and shot craft (quality overhaul, Caesar 2026-11-21: "make the quality 5x better")
Every 3D render now goes through `renderer/look.js` automatically (opt out per plan with `look: legacy`):
- **Sky-matched lighting:** an environment map built from the shot's lighting preset (sky, horizon, ground, sun),
  so materials get soft fill and real reflections. Soft procedural clouds in the sky dome (`clouds` per preset).
- **Ambient occlusion** (half-res GTAO, solid surfaces only): contact shading under feet, props and furniture.
- **Depth of field** with auto-focus on what the camera aims at. Strength follows optics: close-ups get soft
  backgrounds, wide shots stay sharp. Steer it with `scene.focus(i, t, shot)`, `shot.focus` ([x,y,z] or metres),
  `shot.dof` (0 = off for this shot, 1.5 = stronger) or plan `dof:` (number or false).
- **Grade:** gentle filmic contrast, warm highlights / cool shadows, slight saturation, sharpening, vignette, fine
  grain (plan `grade:` overrides or false).
- **Camera float:** every shot drifts very slightly like an operated camera (plan `drift: 0` or `shot.drift: 0`
  for a locked-off view).
- **Surface variation:** large matte surfaces get subtle world-space colour variation, so walls and floors
  don't read as flat CG fills (`material.userData.noVariation = true` to opt one out).
- **Ground cover:** grass tufts, wild flowers and pebbles grow on `world.ground()` meshes around where the shots
  look, never on top of roads, paths, decks or floors. Plan `ground_cover: false`, or `{density, radius, height}`.
- **Ambience:** set `ambience:` in storyboard.yaml (`lake`, `outdoor`, `room`, `night`, `underwater`) for a quiet
  place-specific bed under voice and music.

Shot craft (what reviewers marked us down for, rounds 1-2 of the last batch):
1. The subject fills 30-60 % of the frame height in a close or medium shot. A ball or fish that is a dot in a
   big empty lawn is a wide shot: hold it at most 2 s, then cut closer.
2. Never crop a head at the top edge or cut a character at the neck, elbows or knees. A presenter close-up shows
   head and shoulders with a little headroom; a two-shot shows both faces.
3. Three depth layers in most shots: something near the lens (grass, a post, a reed, a shoulder), the subject,
   and a background. Depth of field and ground cover now make this read.
4. Things touch the world: feet on the ground, objects in hands, props sitting on surfaces (AO shows it now;
   a floating object looks worse than before).
5. Show the event, don't hold a static frame while the narration explains it: each beat gets motion on the
   subject or a new angle, and no shot holds still for more than about 3 s.
6. The hook frame (0-2 s) is the most interesting picture in the video, already in motion, subject large.
7. Night and underwater shots: lift exposure so faces and the hero object read at phone brightness.
