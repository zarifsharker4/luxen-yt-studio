# Twist helper: 18 twist patterns (pick ONE for every story)

A twist is MANDATORY. Before writing the script:
1. Write the premise in ONE line: `Premise: In this world, <rule>. Lux <what he wants> against <who or what>.`
2. Pick ONE twist pattern below (or invent your own) and write it as ONE line:
   `Twist: <the surprise>.` The twist must be UNEXPECTED, must come from a small detail planted early
   (a word, an object, a habit), and in the twist **Lux wins**.
3. Put it in the story file: `"twist": "<one line>"`. Put it in your report as its own line: `Twist: ...`.
4. Plant the clue early, pay it off in the last 20% of the video. The fight is the peak; the twist is the landing.

## Patterns (rule -> how the twist flips it -> example line)

1. **The rule was half true.** The rule has a second half nobody says.
   - Rule: every lie lifts you. Twist: the truth is the heaviest thing of all - and it hits the villain first.
   - Example: "Because in this world, the truth is the heaviest thing of all."
2. **The weakness is the power.** What looks like a flaw is exactly what wins.
   - Rule: the plate gives a power. Twist: Lux's plate is cracked, so his light comes out at half - half is enough.
3. **The villain wears a copy.** A stolen thing is a fake, and the fake gives him away.
   - Example: the plate on Nomen's chest glows "LUX" - he is wearing a copy, not the real name.
4. **The rule turns on the villain.** Same rule, same words, but now they apply to him.
   - Rule: lies lift you. Twist: Lux tells the truth, so Lux gets heavy - and Nomen, who lied, falls.
5. **The small detail was the answer.** A thing said in the first 10 seconds becomes the weapon at the end.
   - Example: a word on a sign in shot 2 is the name of the villain's weak spot.
6. **The helpers were the power.** The friends everyone called weak act as one at the key moment.
   - Example: Lux cannot lift the plates alone; four friends hold his back and the stolen names fly home.
7. **The mirror.** The hero does what the villain did, but for the opposite reason.
   - Example: Nomen stole names to be strong; Lux gives his own name away to make everyone else strong.
8. **The countdown turns into a gift.** The thing that runs out (time, days, tries) is spent on purpose.
   - Example: Lux lets his last light burn out on purpose; the flash blinds Nomen and the town sees the truth.
9. **The place is alive.** The setting itself takes Lux's side because of a deed from earlier in the story.
   - Example: every lamp Lux fixed in the morning turns on him and lights the fight.
10. **The narrator was the exception.** The "me" line says why the rule never worked on the hero.
    - Example: "Me? I'm Lux. And my name never fit on the plate - it was too long for it."
11. **The villain's own rule catches him.** He said the rule himself earlier and forgot it.
    - Example: Nomen bragged that liars float highest; then the whole town lied about him and he flew away.
12. **The stolen thing wants to go home.** A stolen object helps the hero.
    - Example: stolen plates still whisper - and they point straight to Nomen's hiding place.
13. **The trap was the plan.** Lux loses a round on purpose so the villain shows his hand.
    - Example: Lux gives up his plate; Nomen steps close to take it, and the broken edge cuts the stolen plates free.
14. **Two rules collide.** A rule from the start meets another small rule and the villain cannot obey both.
    - Example: powers stop when the owner sleeps; Nomen stole so many that he cannot keep them all awake.
15. **The name is the answer.** Lux's full name (LUXEN) is the key, and saying it out loud is the twist.
    - Example: "Lux" was only half his name. "LUXEN" is the whole light.
16. **The weakest is the bravest.** The smallest or quietest character makes the winning move.
    - Example: the kid everyone laughed at holds the villain's leg just long enough.
17. **Nobody did it.** The rumor that started the problem was a lie from the start - and the liar is the villain.
    - Example: the town believed Nomen's story; Lux shows one small proof and the rule reverses on him.
18. **The new rule.** The hero wins and the last line sets a NEW rule for next time (good for series).
    - Example: "Now, in this world, every nameplate heals a little every time someone tells the truth."

## Twist checks (all must be true)
- [ ] One line: `Twist: ...` - a viewer can repeat it in one sentence.
- [ ] Unexpected: the rule at the start did NOT make it obvious.
- [ ] Fair: a small clue for it is in the first third of the script.
- [ ] Lux wins: he is the one who uses the twist (or the one who is right about it).
- [ ] Shown, not told: the twist gets a shot of its own (flash, close-up, camera "close"/"wide").
- [ ] Fits the length: the twist lands in the last 15-25% of the video, the fight just before it.

## Twist shots in story.json
The twist shot is a normal shot. Make it stand out:
- `"camera": "close"` or `"wide"`, `"flash": "white"` (or `"red"` for a dark moment), `"whip": true` on the cut before it.
- An actor event on the key word: `{"at": "<word>", "expr": "shock"}` or `{"at": "<word>", "gesture": "point_up"}`.
- The last shot shows the result on Lux (`"expr": "smug"` or `"happy"`) and, in a series, the new rule.
- The twist line is also the best place for a `hot_words` entry (`"twist"`) so the caption stands out.
