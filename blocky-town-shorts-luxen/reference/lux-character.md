# Main character: Lux (full name LUXEN) - LUXEN YT channel

Lux is ALWAYS the main character (hero) of every video for the "LUXEN YT" channel, unless the user says
otherwise. His full name is **Luxen** ("Lux" = Latin for light; his name is the Latin version of the channel
owner's name). Everyone calls him "Lux" in stories; "Luxen" is the real, full name.

**Default loading:** `engine/story.py` adds `"lux"` to `cast` automatically (from `engine/people.py`, `LUX`), so
Zarif does not have to add him by hand. He still has to be used in the shots (`"who": "lux"`), as the hero.

Look, copied from the channel's reference photo (Roblox-style avatar): messy black hair with a fringe,
brown eyes, light peach skin, calm half-smile (smirk), open black zip-up hoodie/jacket with RED zips over a
black tee, black cargo pants, black sneakers with white soles. Scenes: dark brick streets, rain, red street light.

Use this exact cast entry (every key is one the engine reads):
```json
"lux": {"outfit": "jacket", "graphic": "redzip", "shirt": [26, 26, 30], "accent": [20, 20, 24],
        "pants": [24, 24, 28], "hair": [18, 16, 16], "style": "spiky", "shoes": [30, 30, 34], "scale": 1.0,
        "plate": {"text": "LUX", "broken": true, "color": [255, 214, 90]}}
```
(`plate` = his cracked chest nameplate, only "LUX" is left; when his name is called, `wear` it to `"LUXEN"`.) (`outfit: jacket` + `graphic: redzip` = open black jacket with red zips; `accent` is the black tee underneath.)

Notes:
- Default face: `smug` (the smirk). Use `focus` when serious, `shock`/`scream` for scares, `happy` for wins.
- Keep this look identical in every shot and every video.
- His power theme is **light**: favor light/shadow beats (white flash, bright vs dark lighting, a name reveal).
- Default narration hook for this channel: "In this world, ..." premise videos, about 50 seconds, 9:16.
- Default mood/places: dark city street at night, rain, red lamp light (use `set: "custom"` outdoor, `light: "night"`).
- Fighting: Lux is the hero who fights back and wins. Use `"gesture": "guard"`, `"expr": "focus"`, then a `fight`
  block with `"winner": "lux"` (see `reference/fights.md`).
- Voice-over: generate it with `scripts/voicegen.py` (free Edge narrator, default `roger` +18%), or use a file Zarif
  provides with `scripts/voice.py`. Never spell "LUX" in the spoken text; `voicegen.py` says "Lux".

## Photo reference
The user will send a photo of Lux later. Put it in `reference/lux-photo.jpg`. The cast look must match it.

## Full name per video
- `story.json` -> `"say_full_name": true` means the narration says his full name "Luxen" (for example in the twist / last line); `false` (default) means only "Lux" is said. The look never changes. In `say` text write "Lux" or "Luxen" as normal words (voicegen speaks them correctly).
