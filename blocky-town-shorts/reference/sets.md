# World sets and set library

A story picks ONE world type and stays in it. Each world has 8-10 distinct sets. Sets are data: easy to add.

## World types (pick one per video)
- city_town (set: city)
- village (set: village)
- india_town (set: india_town)
- india_festival (set: india_festival)
- market (set: market)
- rooftop (set: rooftop)
- school (set: school)
- forest (set: forest)
- temple (set: temple)
- stadium (set: stadium)
- night_rainy_street (set: night_rainy_street)

## Rules
- Real built world in every shot. No empty or flat sets.
- Wide establishing shots, crowds, weather (rain, fog, night, day, sunset), vehicles, trees, lamps.
- Use several sets from the chosen world across the story.
- Weather: shot "weather": "rain" or "storm"; "freeze": true for time-freeze.

## Adding a new set
Add a function in scripts/engine/sets.py, register it in BUILD, SLOTS, CAMERAS, DEFAULT_LIGHT. Keep slots and cameras consistent.
