# Style module: HOST (one recurring host sells one thing, the AnglerMind ad format)

Use it for every AnglerMind ad. It sits on top of the house Visual Blueprint (CLAUDE.md sections 1-13) and the
AnglerMind honesty rules (CLAUDE.md "AnglerMind"). Only the host, the set dressing, the pacing, the captions and the
ending change.

Source: a study on 2026-11-26 of 9 TikTok ads Caesar shared from one creator (4:3, 26-79 s, 30 fps), read from
frames every 0.5 s, scene cuts, pixel colours, word-timed Whisper transcripts and loudness. The private study and the
copies stay on Caesar's PC in `D:\CounterPhysical\research\reference-obc\` (never commit or re-publish them). This file
describes technique only. We never copy that creator's host, side characters, product, scripts, sets or shots, and we
never use parodies of other people's characters, which is a big part of how the reference gets its reach.

## 1. What the reference does (measured)

| Thing | Measured | What we take |
|---|---|---|
| Host | one stylised semi-realistic host in about 83 % of the runtime, recognisable from one frame by an eyewear accessory and a costume silhouette | our own host with one iconic accessory (see section 2) |
| Opening | speech on frame 0 in 8 of 9; first cut at 1.0-3.6 s (median 2.6 s) | first word within 0.3 s, no logo, no title |
| Cutting | 3.2 s average shot (median 3.0 s); 38 % medium, 26 % close-up, 21 % wide, 14 % product inserts/POV | same rhythm and mix |
| Sets | a new, specific, atmospheric location every video; warm key, cool fill in 7 of 9; volumetric light, mist, particles | one new fishing-world set per ad (dawn lake, foggy pier, ice hole, storm coast, boathouse) |
| Offer | first number by about 12 s; each item gets its own caption and its own insert of a hand touching it | each AnglerMind feature gets its own shot of the tool working |
| Ending | the same CTA line in every video with a pointing-down gesture, then the video ends within 0.6 s | our fixed CTA line, same gesture, hard end |
| Captions | white, medium-weight grotesque, lowercase sentence text, thin grey outline + soft shadow, 4-5 words, 1-2 lines, centred low, no highlight, no animation | `caption_style: host` (to build): same rules, centred at 62-66 % of 9:16 height, cap height 3-4 % |
| Voice | about 170 wpm overall, articulation about 220 wpm, energetic, music under every line | brisk but clear; long pauses only for a reaction beat |
| Engagement | the story/skit ads earned about 3x the likes per view of the straight deal ads | every ad has a small story or running joke, not only a feature list |

## 2. The host (to design with Caesar)

The character is Caesar's to approve; this is the brief it must meet:
- One iconic accessory over or around the eyes (e.g. polarised wraparound glasses or a distinctive cap brim) that
  reads at 100 px tall and throws a highlight.
- A costume that says "angler" at a glance, with one long or loose element that moves (open shell jacket, waders).
- Three value levels plus one warm/cool split in the costume, in our own colours.
- Semi-realistic stylised proportions (about 6.5-7 heads), hands slightly oversized for pointing and presenting.
- A face rig with big mouth shapes and brow poses, because the eyewear hides the eyes.
- Persona: a confident, slightly grandiose fishing expert who is on the viewer's side. Never mean, never crude.

## 3. Script pattern (20-45 s)

1. **Hook** (0-3 s): a confession, a complaint or a bold claim about a real angler pain, spoken on frame 0.
2. **Problem** (3-10 s): the pain shown happening (skunked again, wrong lure, wrong spot).
3. **The tool** (10-25 s): one AnglerMind feature at a time, each shown working on a screen or prop in his hands,
   one number per caption (only true numbers from the site).
4. **Comic turn**: one beat from the host's character or a running joke. No borrowed characters or memes.
5. **Reassurance**: free, no sign-up (only while the site says so).
6. **CTA** (last 2-4 s): the fixed line, finger pointing down, hard end.

## 4. Checklist

The 18-rule side-by-side checklist is in the private study (`STYLE.md`, section 12). Score every ad against it next
to `obc_compare_frames.jpg` before it goes to Caesar.
