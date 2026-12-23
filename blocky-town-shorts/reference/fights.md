# Fighting scenes

The engine can act out fights. A fight is timed to the narration: hits land on the words, the camera shakes, an impact burst and speed lines flash, the loser is knocked back and falls, and the sound effects fire automatically.

## The easy way: a `fight` block in the shot

```json
{"say": "Lux punched back, kicked, and knocked Nomen across the plaza.",
 "set": "custom", "set_options": PLAZA_NIGHT, "light": "night", "camera": "fight",
 "actors": [
   {"who": "lux",   "slot": "fight_left",  "expr": "focus", "gesture": "guard"},
   {"who": "nomen", "slot": "fight_right", "expr": "angry", "gesture": "guard"}],
 "fight": {"a": "lux", "b": "nomen", "start": "punched", "winner": "lux",
           "finish": "fall", "beat": 0.62,
           "winner_moves": ["punch", "kick", "punch"],
           "loser_moves":  ["block", "punch", "dodge"]}}
```

| key | meaning |
|---|---|
| `a`, `b` | the two fighters (cast ids). `a` stands on `fight_left`, `b` on `fight_right`. |
| `start` | word (or seconds) where the fight begins. Default: start of the shot. |
| `end` | optional word/seconds where it must stop. Default: end of the shot minus 0.25 s. |
| `winner` | who wins. The winner's side lands the hits. |
| `beat` | seconds between moves. Default 0.55. Lower = faster flurry. |
| `winner_moves` | attacks by the winner: punch, kick, swing, throw, jump, grab, knockback. |
| `loser_moves` | the loser's moves between them: block, dodge, punch, kick, jump. |
| `finish` | what the last winner move does: knockback, fall, none. |

## Move list
- punch: wind-up, right arm punches forward, step toward target.
- kick: leg swings forward, body leans back, step toward target.
- block: both arms up in guard, small crouch.
- dodge: hops back and sideways, leans away.
- fall: body tips over backward and lies on the ground.
- jump: jump toward target, both legs push, arms tucked.
- grab: reach out and hold the target close.
- throw: swing and release, target knocked back and falls.
- swing: wide arm arc (weapon or heavy hit).
- knockback: push target back without fall.
- wall_hit: target hits a wall (impact, dust).
- ground_hit: target hits the ground.

## Combos
- ["punch","punch","kick"] basic flurry.
- ["grab","throw"] grab and throw.
- ["jump","kick"] jumping kick.
- ["swing","knockback"] heavy hit then push.
- ["punch","dodge","punch"] feint.

## The precise way: `move` events on one actor

Use these when you want one specific moment (an ambush, a single kick):

```json
{"who": "nomen", "slot": "fight_left", "events": [
  {"at": "punch", "move": "punch", "target": "aurora", "result": "hit"}]}
{"who": "aurora", "slot": "fight_right", "events": [
  {"at": "punch", "expr": "hurt"},
  {"at": "heavy", "move": "fall"},
  {"at": "heavy", "wear": {"plate": null}}]}
```

| `move` | actor | effect |
|---|---|---|
| `punch` | attacker | wind-up, right arm punches forward, small step toward `target` |
| `kick` | attacker | leg swings forward, body leans back, step toward `target` |
| `block` | defender | both arms up in a guard, small crouch |
| `dodge` | defender | hops back and sideways, leans away |
| `fall` | anyone | the body tips over backward and lies on the ground (`expr` becomes `hurt`, then `sleep`) |
| `jump` | attacker | jumps toward target |
| `grab` | attacker | reaches out and holds target |
| `throw` | attacker | swings and releases, target knocked back |
| `swing` | attacker | wide arm arc |
| `knockback` | target | pushed back, stays up |
| `wall_hit` | target | hits a wall, dust |
| `ground_hit` | target | hits the ground |

- `result`: `hit` makes the target take the hit (hit reaction, knockback, hurt face).
- `finisher` adds big burst, long speed lines and knock-down.
- `block` shows target blocking (no damage).
- `knockback` pushes target back without fall.
- No `result` = miss (whoosh sound only).

## Moves from Python / extra details
- `GESTURES['guard']` and `GESTURES['windup']` are fight stances; `gesture: guard` keeps a fighter ready.
- New face expression: `hurt` (squeezed eyes, open mouth).
- Fight sound effects: whoosh, punch, kick, block, smash, fall.
- Camera: use `camera: fight` for a wide side view of both fighters (custom and school sets).
- Shot rules still apply: real background behind them, nameplates on chests only, no floating text above heads.
- Winning hero shot after the fight: `expr: smug` or `happy`.

## Slow motion and impact
- Use `freeze: true` on rain for time-freeze shots.
- Use `flash` on the biggest hit.
- Use `whip: true` on big cuts.
- Camera shake is automatic on every landed hit (big on finisher).
