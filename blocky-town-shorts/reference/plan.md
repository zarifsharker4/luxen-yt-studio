# Story JSON plan (all fields)

One file, `story/story.json`, describes the whole video. Engine: `scripts/engine/story.py`. Length is set by the
narration: every shot lasts as long as its `say` line (exact times come from `voice_timing.json`).

## Length (90-180 s, default 90-120 s)
- `"target_seconds"`: 90, 120, 150 or 180 (any value 90-180). `voice_check.py` checks the voice length against it.
- Words at the default voice (Roger +18%, ~190 wpm): 90 s = 280-300, 120 s = 370-390, 150 s = 460-480,
  180 s = 550-580. To make it longer, add shots/words; never slow the voice.
- Shots: about one sentence (10-14 words) per shot -> 26-50 shots. More shots = more variety.
- Vary: place (`set_options` / light), camera, actor slots. Do not repeat the same camera + place + light
  in two shots in a row. Use `whip: true` on big cuts, `flash` on the twist or the finisher.
- `"quality"`: `standard` (720x1280, final) or `fast` (540x960, ~3x faster drafts); `hd` (1080x1920) is slow.

## Top-level fields
| field | meaning |
|---|---|
| `title` | video title (not burned in) |
| `target_seconds` | length target (90-180; default 120) |
| `voice_name` | Edge voice alias written by `voicegen.py` (e.g. `roger`) |
| `twist` | one line: `Twist: ...` (shown in the report; engine ignores it) |
| `say_full_name` | `true` = script says "Luxen"; `false` = only "Lux" (per-video choice) |
| `hero` | optional main character id to auto-add to cast (e.g. "lux"); default none |
| `video_type` | label of the video type; `roblox` (default, see `reference/types/roblox.md`) |
| `series` | optional: `{"title": "...", "episode": N, "of": 12}` |
| `music` | `lullaby` (default), `action`, `nightmare`, or the built-in options in `engine/audio.py` |
| `voice_only` | assemble.py always writes `voice_only.wav` (same voice, no music/SFX) |
| `hot_words` | words the captions highlight (the twist word, names) |
| `cast` | characters (see below); `lux` is added automatically if missing |
| `shots` | the shot list, in order |

## cast
`"<id>": {"outfit": "tee|hoodie|shirt|jacket", "graphic": "none|star|heart|stripe|bolt", "shirt": [r,g,b],
"pants": [r,g,b], "hair": [r,g,b], "style": "spiky|long|short|bun|cap", "skin": [r,g,b] (optional), "shoes": [r,g,b],
"scale": 1.0, "accent": [r,g,b] (optional), "plate": {"text": "NAME", "color": [r,g,b]} | {"text": "LUX", "broken": true} | null}`
- Nameplates sit on the chest only. Never `tag`, `pill`, `bubble`, `marks`, `head_prop` above a head (LUXEN YT rule).
- Use the exact Lux entry from `reference/lux-character.md` (he is added automatically anyway: `engine/people.py` `LUX`).
- Friends: Aurora (girl, long golden hair), Ignis, Ventus, Terra. Villain: Nomen (pale violet skin, dark hoodie,
  long black hair, scale 1.14). Add 1-3 unique side characters per story (distinct look + plate).
- A theft / reveal can change a plate at runtime: `"wear": {"plate": {"text": "LUXEN", "color": [255,236,140]}}`
  or `"wear": {"plate": null}` inside an event.

## shots
Each shot:
- `say`: the narration line (one sentence). All `say` texts in order = the whole script.
- `set`: `custom` (needs `set_options`), or built-in `bedroom`, `street`, `apartment`, `busstop`, `school`.
- `set_options`: `{"kind": "outdoor|indoor", "floor": [r,g,b], "wall": [r,g,b], "road": true, "crosswalk": true,
  "props": [{"type": "townhouse", "pos": [x,0,z], "color": [r,g,b], "yaw": 0.15}, ...]}`.
  Props: `townhouse`, `fountain`, `traffic_light`, `tree`, `lamp`, `bench`, `crate`, `plant`, plus indoor ones
  (`desk`, `chair`, `table`, `counter`, `shelf`, `locker`, `chalkboard`, `podium`, `door`, `window`, `tv`, ...).
  Copy the plaza from `examples/fight_showdown.json`. Put a big prop BEHIND the actors (the camera sees ~6 units).
- `light`: `day`, `dawn`, `sunset`, `night`, `warm`, `nightmare` (dark red villain), `void` (only for a dream/flashback).
- `camera`: `wide`, `medium`, `close`, `two_shot`, `fight`. `mood: "dark"`, `whip: true`, `flash: "white"|"red"`.
- `actors`: 1-5 entries `{"who": "<cast id>", "slot": "far_left|left|center|right|far_right|back|fight_left|fight_right",
  "expr": "...", "gesture": "...", "pose": "crouch|walk|jump|...", "events": [...]}`.
  Faces: `smile`, `happy`, `grin`, `smug`, `focus`, `angry`, `shock`, `scream`, `sad`, `worried`, `hurt`, `sleep`, `calm`.
  Gestures: `guard`, `windup`, `point`, `point_up`, `arms_up`, `arms_out`, `hands_up`, `hands_hips`, `push`, `shrug`,
  `wave`, `crossed`, `hold_phone`, `cover_mouth`, `panic`.
- `events`: `{"at": "<word>|seconds", "expr": "...", "gesture": "...", "pose": "...", "wear": {...},
  "move": "punch|kick|block|dodge|fall", "target": "<cast id>", "result": "hit|finisher|block"}`.
  `at` = the word (from this shot's `say`) where the change happens; word#2 for the second same word.
- `fight`: a `fight` block (see `reference/fights.md`) - the easy way to script a whole exchange.

## Word targets and twist
- The script's shape: rule -> you see -> examples -> me -> break -> worse -> fight -> twist -> last line.
- The twist shot is a normal shot: usually `close` or `wide`, `flash: "white"`, an event on the key word,
  and the clue for it planted in the first third of the shots. Lux wins in the twist.
