# The default flow: start -> video -> report

The skill is a guide. The agent does the work. Default: NO questions before rendering. Ask only if the
input cannot be used at all (for example it is empty or is not a story idea), or if the user asks for the
optional "ask me questions" mode.

## Start modes
- **Mode A - one line given.** Use it as the idea: "In this world, everyone has a nameplate".
  Write an original hook line from it (same rule, your own words), then the script.
- **Mode B - no line given.** First search the web for popular videos of this type (Roblox "In this world"
  story Shorts; top creators such as Blocko, ItsGuestCap, cannonanimates; lists like "best In This Town
  videos"). Study ONLY the style: how the first line works, the beats, how fast the twist comes, how long
  the fights are. Do not copy a video, a line, a title or a plot. Then invent your own original idea and
  one hook line.

Style facts from the top videos (measured on the most-viewed ones):
- First sentence = the rule, 8-15 words, flat and clear, easy to see in one picture.
- A cost with a number or a clock (what happens if you break the rule).
- "You see, ..." explains how the rule works. Life under the rule: 2-4 quick examples with named people.
- "Me? I'm ..." - the narrator is the odd one out, someone they love is at risk.
- The break (someone breaks the rule), it gets worse in steps, a fight, the twist near the end built from
  a clue planted early, one last line (new normal or a question to viewers).
- Fast and dense (~190 words per minute). Many short shots, a new picture every ~3 seconds.

## Step 1: length
Everything is 90-180 s. Default 90-120 s. Set `"target_seconds"` in story.json and write the script for it.
At the default speed (Roger +18%, ~190 wpm):

| target | words (aim) | shots (about) | render rounds on 2 cores (standard, budget 200) |
|---|---|---|---|
| 90 s  | 280-300 | 26-32 | 8-10 |
| 120 s | 370-390 | 34-40 | 10-14 |
| 150 s | 460-480 | 42-50 | 13-17 |
| 180 s | 550-580 | 50-58 | 16-20 |

To reach the length, write more or fewer words. Never slow the voice down (no low --rate).

## Step 2: premise and twist (mandatory)
Write two one-line notes before the script:
- `Premise: In this world, <rule>. Lux <what he wants> against <what stands in the way>.`
- `Twist: <the surprise>.` Pick a pattern in `reference/twists.md` (18 patterns) or invent one.
  The twist must be unexpected, fair (a clue is planted in the first third), shown on screen, and in it
  **Lux wins**. Plan the twist shot in the last 15-25% of the story, just after the fight.
Write `"twist": "Twist: ..."` in story.json. The report must show `Twist: ...` on its own line.

## Step 3: script
Write all `say` lines in shot order. The words in `say` are the whole narration (the voice reads them).
- First line is the hook. Use "In this world". Use "In this town" rarely, only if the story needs it.
- One sentence (or half a long one) per shot. 10-14 words per shot is a good average.
- Hot words in `"hot_words"`: the twist word, the names.
- Vary places and light across the story (day, sunset, night, nightmare for the villain, warm indoors, dawn).
- Vary cameras: wide -> two_shot -> close -> fight -> medium -> wide. No two shots in a row that look the
  same (do not repeat the same camera, place and light together).
- Put the fight at the climax (about 70-88% of the runtime), the twist right after it, the last shot on Lux.

## Step 4: story.json
Shape in SKILL.md; full field list in `reference/plan.md`; backgrounds from `examples/fight_showdown.json`;
fight blocks in `reference/fights.md`; Lux look in `reference/lux-character.md`.
Series: `reference/series.md` (12-episode plan first).

## Step 5: voice + voice self-check
```
python SKILL/scripts/voicegen.py story/story.json        # writes voice.wav + voice_timing.json
python SKILL/scripts/voice_check.py story/story.json     # must print VOICE CHECK: PASS
```
The check reads the length in seconds, compares it with the target range, checks every line is in
`voice_timing.json`, and checks the last word time matches the audio length. On FAIL: change the script
or the target, run `voicegen.py` again, run the check again. Do not render on FAIL.

## Step 6: preview, render in rounds, assemble
```
python SKILL/scripts/preview.py story/story.json        # look at story/render/preview.jpg
python SKILL/scripts/render.py story/story.json --budget 200   # repeat until DONE
python SKILL/scripts/assemble.py story/story.json       # story/final.mp4
```
Look at the preview: real background in every shot, faces and chest plates visible, the fight frames show
the hit, the twist shot reads clearly. Fix and preview again if needed (no user question needed).

## Step 7: report (simple English)
`Hook: ...` / `Twist: ...` / the script / the files (`story/final.mp4`, `story/render/preview.jpg`) / the
voice check result (seconds, words/min) / the fight (who fights whom, who wins). Short sentences.

## Optional "ask me questions" mode
Only when the user asks for it: show the hook and twist, list characters and places, ask 2-4 short questions
(twist, tone, voice, fight winner), wait for the answer, then render.

## Video types
The Roblox "In this world" type is `reference/types/roblox.md`. Other types are added later as extra files
(`reference/types.md`); the flow above stays the same.
