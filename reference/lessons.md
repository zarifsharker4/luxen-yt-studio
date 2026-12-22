# Lessons from the channel owner's feedback (LUXEN YT) - READ BEFORE EVERY VIDEO

Every time the owner points out something that was missing or wrong in a video, fix it, then ADD IT HERE
(and to SKILL.md if it is a rule) BEFORE re-rendering, so he never has to repeat it. Newest at the bottom.

## 1. Every shot needs a real background
- Never use a white "void" studio, an empty grass field, or a lone character on a flat colour.
- Use `set: "custom"` with a built town plaza (see `examples/fight_showdown.json` and `examples/luxen_nameplate_make.py`: `plaza()`, `HQ`, night variant with traffic light and crates). Rule of thumb: a townhouse straight behind the characters (x=0, z=-10.5), a fountain at z=-6, trees, lamps, a bench, plus two more houses at x=±6. The camera only sees ~6 units of width, so put a building BEHIND the actors, not off to the side.
- Vary the place and light across the story (day / sunset for sad Lux / warm hero HQ / night / `nightmare` red for the villain's attack). Baby scenes use the built-in `bedroom` set.

## 2. Nameplates live ON THE CHEST - nothing floats above heads
- Every person with a nameplate has `"plate": {"text": "AURORA", "color": [255,170,200]}` in their cast entry.
  It is printed on the chest (engine: `people.draw_plate`). Keep their `"graphic": "none"` so the chest is clear.
- Lux's plate is BROKEN on one side: `"plate": {"text": "LUX", "broken": true}` (jagged right edge, "EN" missing).
  When his real name is called: `wear` event -> `"plate": {"text": "LUXEN", "color": [255,236,140]}` (whole, golden).
- Take a plate away: an event `{"at": "ripped", "wear": {"plate": null}}`. Give it back: `"wear": {"plate": {...}}`.
- Stolen plates on a villain: `"plate": {"many": [[r,g,b], ...], "count": 6}`. Lower `count` one at a time on words.
- NEVER use `tag`, `pill`, `bubble`, `marks`, `head_prop` (crown/halo/flower) or any other overlay above a head for this channel. Words must never appear inside floating plates. Captions at the bottom are the only text.
- Show plates in `medium`, `two_shot` or `close` cameras (in `wide` they are only coloured rectangles). The plate sits on the upper chest so the captions do not cover it.

## 3. Length and pace
- Default LUXEN YT Short is about **50 seconds**: 110-140 words, 13-16 shots. (Only make 90-120 s videos when Zarif asks for a longer one; reach any length by WRITING A LONGER OR SHORTER SCRIPT, never by slowing the pace.)
- Aim for ~170-200 words per minute. With `voicegen.py` the default narrator (Roger, +18%) gives about 180 words/min. Check the printed `words/min`.

## 4. Villains look dark and cool, and can be defeated visually
- Villain (Nomen): pale violet skin `[205,195,215]`, near-black clothes, long black hair, `scale` 1.14, `angry`/`grin`.
- He wears a dark hoodie/jacket (`outfit: hoodie`) that hides the stolen plates. Tearing it off = a `wear` event `{"outfit": "tee", "plate": {"many": [...], "count": 6}}`.
- Fainting: event `{"pose": "crouch", "expr": "sleep"}` or `{"move": "fall"}`. Turning to dust: event `{"dust": true}`.
- Heroes fall with `{"pose": "crouch", "expr": "sad"}` or `{"move": "fall"}`, and lose their plate with `wear: {plate: null}`.

## 5. Cast facts
- Aurora is a GIRL (long golden hair). Use she/her. Ignis, Ventus, Terra are the other heroes; Nomen is the villain.
- Lux (Luxen) is the hero of EVERY video. The engine adds `lux` to the cast automatically, but he must also be IN the story: give him the key moments, the win and the final line.

## 6. Fighting scenes (owner feedback: "characters only stand still, no fighting scenes")
- Every action / villain story MUST have at least one real fight beat - standing still and talking is not enough.
- Use a shot `"fight": {"a": ..., "b": ..., "start": "<word>", "winner": ..., "winner_moves": [...], "loser_moves": [...], "finish": "fall"|"knockback"}` with `"camera": "fight"` and the `fight_left`/`fight_right` slots. Details: `reference/fights.md`.
- Show the loser go down (`finish: "fall"`), and show the hero standing over them in the next shot.
- Add a `flash` and/or `whip` on the biggest hit; let the camera shake, impact burst and speed lines do the rest (automatic).
- The fight must be timed to the narration: land hits on the action words ("punched", "kicked", "knocked").

## 7. Voice
- Generate the narration with `scripts/voicegen.py` (free, Edge voice, default `roger` +18%) unless Zarif supplies his own recording (`scripts/voice.py`). Never leave a LUXEN YT video without voice unless he asks for captions-only.
- After changing any `say` text, run `voicegen.py` again so `voice_timing.json` matches the new script.

## 8. Default flow: one line in, video out
- Zarif sends one line (e.g. "In this world, everyone is a hero"). Do NOT ask questions before rendering. Search the web for the style of top "In this world" Shorts, write ONE original hook line, then the script, voice, fight, preview, render and report - all in one go. Details: `reference/flow.md`.
- Use "In this world" in the first line, not "In this town".
- Ask questions only if the line cannot be used, or if Zarif asks for "ask me questions" mode.

## 9. Length, twist, voice check, series (final spec)
- Videos are 90-180 s (default 90-120 s). Set `"target_seconds"`; write enough words (see `reference/flow.md`). Never slow the voice.
- Every story has a twist: write `Premise: ...` and `Twist: ...` before the script (`reference/twists.md`, 18 patterns); `"twist"` in story.json; `Twist: ...` in the report. Lux wins in the twist.
- Run `scripts/voice_check.py story/story.json` after `voicegen.py` and before every render; it must print VOICE CHECK: PASS.
- Series: `reference/series.md`; new video types: `reference/types.md`.
- Full name: `"say_full_name": true|false` in story.json says whether the script uses "Luxen" (per video).
