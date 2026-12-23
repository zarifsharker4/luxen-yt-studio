# World sets and set library

A story picks ONE world type and stays in it. Each world has 8-10 distinct sets/places. Sets are data: easy to add.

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
- night_rainy_street (set: night_rainy_street, or city with light night + weather rain)

## Places to use inside a world (use at least 8 different ones per video)
main street, market, alley, rooftop, plaza, riverside, park, bridge, bus stop, shop front, school gate, door step, night street with rain and lamps.

Use the built-in sets for these where possible (city, market, rooftop, school, busstop, street). For places without a dedicated set, build them with `set: custom` plus props (alley, plaza, riverside, park, bridge, shop front, school gate, door step). Use props like townhouse, door, window, plant, tree, lamp, fountain, counter, bakery_case, register, bench, crate, pillar, traffic_light.

## Rules
- Real built world in every shot. No empty or flat sets.
- A shot with a blank sky or an empty background is a bug and must be fixed before render.
- Wide establishing shots, crowds, weather (rain, fog, night, day, sunset), vehicles, trees, lamps.
- Use several sets/places from the chosen world across the story.
- Weather: shot "weather": "rain" or "storm"; "freeze": true for time-freeze.
- Vary cameras: wide -> two_shot -> close -> fight -> medium -> wide. No two shots in a row that look the same.

## Adding a new set
Add a function in scripts/engine/sets.py, register it in BUILD, SLOTS, CAMERAS, DEFAULT_LIGHT. Keep slots and cameras consistent.
