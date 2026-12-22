# Adding a new video type later (not now)

The skill ships with ONE video type: the Roblox "In this world ..." story Short (`reference/types/roblox.md`).
Other types (for example "Minecraft-style", "dog stories", "football facts") can be added later as **extra
reference files only**. The engine, the JSON format, the voice, the flow and SKILL.md do not change.

## How to add a type (later, when Zarif asks)
1. Copy `reference/types/_template.md` to `reference/types/<type>.md` (lowercase, no spaces).
2. Fill in the type file:
   - **What it is**: one sentence.
   - **Hook style**: how the first line is written (for Roblox: one rule, "In this world, ...").
   - **Beats**: the story shape (for Roblox: rule -> you see -> examples -> me -> break -> worse -> twist).
   - **Look**: cast look, sets, lighting, camera choices, music.
   - **Rules**: what the type never does.
   - **Example hook + twist**.
   - **Cast notes**: which characters appear (Lux stays the hero unless the user says otherwise).
3. Tell Zarif the new type exists by name. A story picks its type with `"video_type": "<type>"` in story.json
   (it is a label for the reader; the engine ignores it).
4. Nothing else changes: the same `voicegen.py`, `voice_check.py`, `preview.py`, `render.py`, `assemble.py`
   and the same `twist` and `series` fields work for every type.

## Current types
- `roblox` (default): `reference/types/roblox.md` - the "In this world ..." blocky story Short.
- `_template.md`: blank file to copy.

## Type file template
```markdown
# Video type: <name>
What it is: ...
Hook style: ...
Beats: ...
Look (cast / sets / light / camera / music): ...
Rules: ...
Example hook: ...
Example twist: ...
Cast notes: ...
```
