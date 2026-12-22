# Series mode: one premise, 12 episodes

Use series mode when Zarif wants a series (for example "make 12 episodes about nameplates").
Each episode is a normal story: same flow, same engine, the same Lux. What makes it a series is a
**series plan** that keeps the arc, the hooks and the twists from fighting each other.

## Files
- `story_series/series_plan.json` - the plan for all 12 episodes (one file, written FIRST; no rendering yet).
- `story_series/ep01/story.json`, `ep02/story.json` ... `ep12/story.json` - one normal story per episode.
  Each episode gets its own `voice.wav`, `voice_timing.json`, `final.mp4` (the scripts use the folder of `story.json`).
- Template with the exact fields: `examples/series_plan_template.json`.
- Filled example (12 titles, hooks, twists only): `examples/series_plan_example.json`.

## series_plan.json shape
```json
{
  "series_title": "...",
  "video_type": "roblox",
  "episodes_total": 12,
  "target_seconds": 120,
  "premise": "In this world, <one rule>.",
  "arc": "<2-3 sentences: how the world changes from episode 1 to episode 12>",
  "characters": {"lux": "...", "nomen": "...", "aurora": "..."},
  "continuity": {
    "powers": {"lux": "...", "nomen": "..."},
    "who_knows": {"lux": ["..."], "nomen": ["..."], "town": ["..."]},
    "objects": {"lux_plate": "...", "stolen_plates": "..."},
    "rules_so_far": ["..."]
  },
  "episodes": [
    {"n": 1, "title": "...", "hook": "In this world, ...", "twist": "Twist: ...",
     "new_in_this_episode": "...", "ends_with": "..."}
  ]
}
```
Rules for the plan:
- 12 episodes, each with its own ORIGINAL hook line (never copy a real video) and ONE twist.
- Each episode repeats the world rule in its own words but adds one new thing. A new viewer must
  understand episode 7 without seeing 1-6.
- The arc: episodes 1-3 set the rule and the villain, 4-8 raise the stakes and take pieces from Lux,
  9-10 the low point, 11 the big fight, 12 the payoff where Lux (Luxen) wins for good.
- `continuity` is the memory: who has which power, who knows which secret, which objects changed hands,
  which rule lines were already said. Update it after every episode you write.
- Every episode still: Lux is the hero, at least one fight, one twist in the last 20-25%, 90-180 s
  (default 120 s = about 330-390 words).

## Making one episode
1. Read `series_plan.json` (the episode row + continuity).
2. Write `story_series/epNN/story.json` with `"series": {"title": "...", "episode": N, "of": 12}`,
   `"target_seconds": 120`, `"twist": "Twist: ..."`, the cast and 25-40 shots. Use `examples/fight_showdown.json`
   for the background/plaza shapes and `reference/fights.md` for the fight block.
3. Generate the voice, run `voice_check.py` (must print PASS), preview, render in rounds, assemble.
4. After the episode is done, update `continuity` in `series_plan.json` (what changed in this episode).
5. Report in simple English: `Episode N of 12: <title>`, `Hook: ...`, `Twist: ...`, file path.

## Notes
- One episode per render. Do not build all 12 at once; build the plan first and show it to Zarif.
- If the length is 120 s, rendering takes about 3-4x the time of a 50 s video; use `--quality fast`
  for drafts and `standard` for the final.
- Full name: decide per episode whether the script says "Luxen" (`"say_full_name": true`) or only "Lux".
