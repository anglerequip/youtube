# Sketch standard v2 (2026-12-06)

Caesar, 2026-12-06: "super high standard ... what keeps the viewer entertained, what vfx, sfx and animations do
they use. How did they do it? Why did they do it? ... put the standard to the ceiling."

This is the standard every Nils and Theo sketch is built to from now on. It comes from measuring nine reference
skit ads against our first six sketches (private study: `D:\CounterPhysical\research\reference-obc\`, never
committed or re-published) and from building the first sketch on it, "The Swimming Tongue"
(`skits/scenes/tongue.py`, `skits/v2/tongue/`). The full audit and the reasons are in the project's Claude Doc
"AnglerMind sketches: audit and world-class plan". We study technique only: characters, scripts, sets and shots
stay our own.

## What the numbers said

| Measure | Reference ads | Our first six sketches |
|---|---|---|
| Picture change between frames (median) | 1.4 to 6.1 | 0.3 to 0.8 |
| Share of the time nothing moves | 0 to 19 % | 23 to 56 % |
| Runtime with nobody talking | 24 to 34 % | 17 to 19 % |
| Loudest sound in a pause, against the voice | -3 to +5 dB | -7 to -12 dB |
| Sound effects | a recorded one on nearly every action | about three synthetic cues |
| Longest shot | 3 to 5 s | the 6 to 7.5 s phone shot, every time |

Cut rate was never the gap (theirs 3.2 s a shot, ours 2.3 to 3.3). Ours were still pictures with talking on top.

## The rules

1. **Something moves in every half second.** A body accent on every stressed word (write it in CAPITALS in the
   script; the engine does the hit), a reaction from the listener, a glance, a prop swinging. No held pose over
   0.6 s unless the stillness is the joke.
2. **Bodies, not heads.** Use the root channels: step, turn, duck, jump, squash before a move and stretch through
   it. Anticipate every big action by 3 to 6 frames, overshoot it, settle.
3. **The camera takes part.** Open on the most interesting object, close. A new angle or a punch-in on every
   turn of the story. Low angles for bragging, tight for doubt, wide only when the action needs the room.
   Handheld drift on every 3D shot; a shake or a zoom hit on impacts.
4. **Show the fact, don't hold up a phone.** The fun fact is a drawn 2D cutaway with its own gags (labels that
   pop in on the words, the animal acting it out). The site appears as a card of the real page, the answer
   marked as it is spoken. Tool output on screen is always real output.
5. **Effects carry the feeling.** Sparkles, impact bursts, focus lines, smell lines, question marks, splashes,
   trails. They stick to the thing they belong to (anchor tracks from the 3D scene) and last 6 to 20 frames.
6. **Sound on every action, loud enough to hear.** Recorded effects, placed on the frame of the hit, peaking
   within 6 dB of the voice in the pauses. Music ducks under speech and stops dead before a punchline. Ambience
   changes with the place (lake, underwater).
7. **Leave room.** At least a fifth of the runtime has nobody talking: that is where the action and the sound
   effects live. Trim pauses inside lines, keep pauses that hold a look.
8. **Captions are part of the animation.** Two to three words at a time, each popping in as it is spoken, the
   stressed word on a rust pill. The address gets its own pill at the end.
9. **Sixty real frames a second.** The 3D is rendered on ones (`--step 1`), and the 2D layer draws every frame.
10. **End on the start.** The last picture leads back into the first (here: the abandoned shiny lure sparkles).

## How a v2 sketch is built

1. Script and voices: `skits/v2/<name>/script.json`, takes from the ElevenLabs connector, then
   `python3 skits/v2/build_timeline.py skits/v2/<name>/script.json` (tightens pauses, sets the tempo, writes
   `skits/voice/<name>/timeline.json`).
2. 3D scene: `skits/scenes/<name>.py` with `MOOD = dict(..., v2=True)`. New channels on both characters: `rx`,
   `ry` (root offset in metres), `ryaw` (degrees), `sq` (squash below zero, stretch above), `eyex` (glance).
   `ANCHORS` names the world points the 2D layer needs. Check poses with
   `skit.py -- --fps 12 --pct 25 --still-t 0.7,1.9,...`.
3. Anchor tracks: `skit.py -- --fps 60 ... --tracks tracks.json` (no render, under a minute).
4. Render only the 3D stretches: push `skits/jobs_v2/<name>.json` (ranges in seconds). The workflow
   `skit-render-v2` renders them in parallel and commits `skits/renders/<name>/3d.mp4` plus `frames.txt` to the
   branch. Unpack with `python3 skits/v2/unpack.py skits/renders/<name> <frames_dir>`.
5. 2D layer: `skits/v2/<name>/edit.py` (cutaways as `SEGS`, `cam`, `world`, `screen`, `sound`), drawn by
   `skits/v2/comp.py`. Check with `--stills`.
6. Mix: `python3 skits/v2/mix2.py <edit.py> <timeline.json> skits/sfx <out.wav>`. It prints the pause check.
7. Checks and review: `python -m factory.improve check` now measures motion, still share, longest shot, sound in
   the pauses and wordless share (`craft.*`), then the usual review rounds.

The site page for the card is captured with `node skits/v2/capture_local.js` from a local run of the site repo,
because the cloud sandbox cannot reach anglermind.com. It is the same page from the same code.

## Sound library

`skits/sfx/` holds the recorded effects (ElevenLabs sound effects, two takes each, `_a` and `_b`): sparkle,
slurp, whoosh, underwater, bubble, lick, crickets, impact, flies, cast, plop, splash, chomp, drag, choir, boing,
card, thump, skim, sting, scratch, bootpop, marimba, lake. Reuse them; add new ones the same way.
The underscore is still our own plucked bed (`comedy_bed` in `mix2.py`). Real music needs the full ElevenLabs
connector or a licensed library.
