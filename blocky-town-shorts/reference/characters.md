# Characters

No fixed hero. The AI agent sets the main character and side characters per video. Describe them in story.json cast.

## Rules
- 2-8 characters per video.
- Each has a distinct body, hair, clothes, colours and voice.
- Cast entry fields: outfit, graphic, shirt, pants, hair, style, skin, shoes, scale, accent, plate.
- Nameplates on chests only.

## Example cast entry
"hero": {"outfit": "jacket", "graphic": "bolt", "shirt": [40,60,90], "pants": [30,30,40], "hair": [20,20,30], "style": "spiky", "shoes": [30,30,34], "scale": 1.0, "plate": {"text": "HERO", "color": [255,214,90]}}

## Voices
Use per-shot "voice", "rate", "pitch". Built-in aliases: narrator, lux, aurora, pip, bruno, kora, dax, roger, guy, ana, andrew, brian, ryan, emma. Save custom voices with --save-voice.
