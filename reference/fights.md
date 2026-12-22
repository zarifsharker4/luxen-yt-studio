# Fighting scenes

The engine can act out fights. A fight is timed to the narration: hits land on the words, the camera shakes, an
impact burst and speed lines flash, the loser is knocked back and falls, and the sound effects fire automatically.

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
| `a`, `b` | the two fighters (cast ids). `a` stands on `fight_left`, `b` on `fight_right` (custom and school sets). |
| `start` | word (or seconds) where the fight begins. Default: start of the shot. |
| `end` | optional word/seconds where it must stop. Default: end of the shot minus 0.25 s. |
| `winner` | who wins. The winner's side lands the hits. |
| `beat` | seconds between moves. Default 0.55. Lower = faster flurry. |
| `winner_moves` | attacks by the winner: `punch`, `kick`. Default `["punch","punch","kick","punch"]`. |
| `loser_moves` | the loser's moves between them: `block`, `dodge`, `punch`, `kick`. Default `["block","punch","dodge","punch"]`. |
| `finish` | what the last winner move does: `knockback` (knocked back, stays up), `fall` (knocked down, lies on the ground), `none`. |

How it plays: moves alternate - winner attack, loser move, winner attack, ... The winner's attacks land
(hit reaction + knockback + impact burst + speed lines + camera shake + punch/kick sound). The loser's `block`
raises both arms, `dodge` hops back and leans away. The last winner attack is the finisher: big burst, longer speed
lines, camera shake, `smash` + `fall` sounds, and (with `"finish": "fall"`) the loser tips over and lies down.

The shot just after the fight can show the loser on the ground: add
`{"who": "nomen", "slot": "right", "expr": "sleep", "events": [{"at": 0.02, "move": "fall"}]}`.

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

- `"result": "hit"` on an attack makes the `target` take the hit (hit reaction, knockback, `hurt` face).
- `"result": "finisher"` adds the big burst, long speed lines and the knock-down.
- `"result": "block"` shows the target blocking (no damage).
- No `result` = a miss (whoosh sound only).
- Manual events and a `fight` block can be used together in one shot.

## Moves from Python / extra details
- `GESTURES['guard']` and `GESTURES['windup']` are fight stances; `"gesture": "guard"` in a shot keeps a fighter ready
  between moves.
- New face expression: `"hurt"` (squeezed eyes, open mouth).
- Fight sound effects (automatic from the beats): `whoosh`, `punch`, `kick`, `block`, `smash`, `fall`.
- Camera: use `"camera": "fight"` for a wide side view of both fighters (`custom` and `school` sets).
- Shot rules still apply: real background behind them, nameplates on chests only, no floating text above heads.
- Winning hero shot after the fight: `"expr": "smug"` or `"happy"` (Lux stays the hero).
