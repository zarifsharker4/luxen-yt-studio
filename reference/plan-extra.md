# Plan extras: world sets, weather, per-line face and per-character voices

These fields are optional. Old story.json files still work.

## Shot fields
- `"set": "city" | "rooftop" | "market"` - big world sets. Slots: `center, left, right, far_left, far_right, back, hero, walk, fight_left, fight_right`.
  Cameras: `wide, medium, close, two_shot, fight, low, aerial`. Light: `day, sunset, dawn, night` (`rooftop` defaults to night, `city`/`market` to day).
- `"weather": "rain" | "storm"` - rain streaks. `"freeze": true` - rain hangs still (use it for time-freeze shots).
- `"who": "lux", "expr": "angry"` - per-line face: the actor named in `who` holds `expr` for the whole shot (until an actor-level event changes it).
  Expressions: smile, happy, neutral, worried, sad, angry, scream, shock, grin, smug, focused, hurt, sleep, sleepy, whisper.
- `"sfx": [["crack", "cracked"], ["magic", 0.3]]` - play a sound effect at a word (or seconds) in the line.
  Sounds: pop, whoomp, boing, click, bell, sting, hush, whoosh, punch, kick, block, smash, fall, step, crack, poof, magic, thunder, crowd, rain.

## Per-character voices
A shot can carry `"voice": "aurora"` (alias or Edge voice name) and optionally `"rate"` / `"pitch"`.
Built-in aliases: `narrator` (roger), `lux`, `aurora`, `pip`, `bruno`, `kora`, `dax` (plus the older roger/guy/ana/andrew/brian/ryan/emma).
`voicegen.py` switches voice on that line; shots without `voice` use the narrator.

## Music
Top-level `"music"`: `lullaby` (default), `tense`, `epic` (driving pulse for hero / action stories).

## Quality
Top-level or `--quality`: `fast` (540x960), `clean` (720x1280 native, about 2x faster than standard), `standard` (720x1280 supersampled, default), `hd` (1080x1920).
Use the SAME `--quality` value for `render.py` and `assemble.py`.
