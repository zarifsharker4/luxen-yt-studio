# Main character: Lux (full name LUXEN) - LUXEN YT channel

Lux is ALWAYS the main character (hero) of every video for the "LUXEN YT" channel, unless the user says
otherwise. His full name is **Luxen** ("Lux" = Latin for light). Everyone calls him "Lux" in stories;
"Luxen" is the real, full name.

## LOCKED LOOK (never change, in every shot of every video)

Lux is a Roblox blocky boy. He is never a random character in a blue hoodie. Use this exact look:

- Build: Roblox blocky character, average height, straight upright posture, slight lean forward when alert.
- Hair: messy black hair with a fringe, short spiky style, color black (RGB 18,16,16).
- Eyes: dark brown eyes.
- Face: light peach skin, calm half-smile (smirk). Default face `smug`. Use `focus` when serious, `shock`/`scream` for scares, `happy` for wins.
- Hoodie: BLACK hoodie with the hood UP. Never blue, never grey.
- Jacket: OPEN black jacket over the hoodie, with RED zips. Jacket stays open.
- T-shirt: black t-shirt under the jacket (the `accent` color).
- Pants: black cargo pants.
- Sneakers: black sneakers with white soles.
- Chest plate: cracked nameplate, only "LUX" left (yellow). When his name is called, wear "LUXEN".
- Home set mood: dark brick streets, rain, red street lamp.

## CAST ENTRY (use exactly)

```json
"lux": {"outfit": "jacket", "graphic": "redzip", "shirt": [26, 26, 30], "accent": [20, 20, 24],
        "pants": [24, 24, 28], "hair": [18, 16, 16], "style": "spiky", "shoes": [30, 30, 34], "scale": 1.0,
        "plate": {"text": "LUX", "broken": true, "color": [255, 214, 90]}}
```

(`outfit: jacket` + `graphic: redzip` = open black jacket with red zips; `accent` is the black tee underneath.)

## RULES

- The renderer must use this sheet every time. The detail pass must check Lux's outfit in every shot.
- A shot where Lux wears a blue hoodie or any other outfit is a bug and must be fixed before render.
- Keep this look identical in every shot and every video.
- His power theme is light: favor light/shadow beats (white flash, bright vs dark lighting, a name reveal).
- Default narration hook for this channel: "In this world, ..." premise videos.
- Default places: dark city street at night, rain, red lamp light (use set "city" or "custom" outdoor, light "night").
- Fighting: Lux is the hero who fights back and wins. Use `gesture: guard`, `expr: focus`, then a `fight` block with `winner: lux`.
- Voice: use the locked voice cast (see reference/voice.md). Never spell "LUX" in spoken text.

## FULL NAME PER VIDEO

- `story.json` -> `"say_full_name": true` means narration says full name "Luxen" (for example in the twist / last line); `false` (default) means only "Lux".
- In `say` text write "Lux" or "Luxen" as normal words.

## PHOTO REFERENCE

The user may send a photo of Lux. Put it in `reference/lux-photo.jpg`. The cast look must match it.
