# Carrier

A four-part true crime series about Mary Mallon ("Typhoid Mary"), told as a mystery. Made for the Progressivism unit and for Chunk History.

## Status

| Ep | Title | Script | Audio |
|---|---|---|---|
| 1 | The Summer House | final | `audio/final/Carrier_Ep1_The_Summer_House.mp3` (7:34) |
| 2 | Every Suspect Has an Alibi | final (Dec 16) | `audio/final/Carrier_Ep2_Every_Suspect_Has_an_Alibi.mp3` (9:01) |
| 3 | The Woman in the Kitchen | v1 delivered Dec 16, awaiting Ellis | `audio/final/Carrier_Ep3_The_Woman_in_the_Kitchen.mp3` (11:54) |
| 4 | Typhoid Mary | v1 delivered Dec 17, awaiting Ellis | `audio/final/Carrier_Ep4_Typhoid_Mary.mp3` (7:16) |

The series plan (`scripts/series_plan.md`) still describes a three-episode Case File; it predates the four-episode version.

## Show rules

- **Host:** Claire Pike, voice Cassidy on ElevenLabs v4. Warm, curious, a little wry.
- **Mystery order:** Episodes 1 and 2 never say "typhoid." Poison is everyone's first guess, but the script never states anything false.
  - Word rule for Eps 1-2: only "the fever," "it," "whatever this was" and "sick." Never "disease," "sickness," "caught," "contagious," "germ," "epidemic," "outbreak" or "antibiotics."
  - The doctors' diagnosis is "the word on their reports" (named in Ep 1, called back in Ep 2).
  - Ep 3 twist, right after the carving-fork scene: "This was never poison. It was alive." Then "Typhoid fever." "Healthy carrier" lands at the end of Ep 3.
- **Real people:** Soper and Baker speak only their own 1939 words. The carving-fork line couldn't be verified, so the host paraphrases it.
- **Era content:** short host asides only (Sherman Act, The Jungle, the Poison Squad, Riis, Kellor, the Children's Bureau, Jacobson v. Massachusetts, the Panic of 1907).
- **Ending:** every episode ends with the Chunk History plug.

## Publishing copy

**Show name:** Carrier
**Tagline:** Six fell sick. Nobody saw it coming.
**Category:** History (second choice: True Crime)

**Show description:**
> Oyster Bay, New York, 1906. A mansion by the water. Eleven people under one roof, and in a single week, six of them go down with a fever that climbs and won't break. No weapon. No break-in. No suspect. Just a question nobody can answer: how did it get inside the house?
>
> Carrier is a four-part true crime series from Chunk History. Host Claire Pike follows the investigator who turned a summer house into a crime scene, lined up every suspect, and crossed them off one by one, until only one was left. A true story of fear, science and power in Progressive Era New York, and of a question that still hasn't gone away: how far should anyone go to stop a danger they can't see?

**Episode 1: The Summer House**
> Late summer, 1906. A banker's family rents a big yellow house on the water in Oyster Bay, New York, a short drive from President Theodore Roosevelt's summer home. Then, in a single week, six of the eleven people in the house go down with a fever that climbs and climbs and won't break. No weapon. No break-in. No suspect. In a year when America was terrified of what was on its plate, everyone had the same first thought: poison. But somebody was going to have to find out what really happened inside that house.
>
> Carrier is a true crime series from Chunk History, hosted by Claire Pike.

**Episode 2: Every Suspect Has an Alibi**
> Nobody will rent the fever house until someone proves what happened inside it. So the owner hires George Soper, a sanitary engineer who walks into the yellow house in Oyster Bay the way a detective walks into a crime scene. The water. The drains. The milk. The clams. One by one, every suspect has an alibi. Then Soper stops asking what was in the house and starts asking who. And he finds a quiet stranger who came to work in the kitchen three weeks before the fever, and was gone three weeks after.
>
> Carrier is a true crime series from Chunk History, hosted by Claire Pike.

**Episode 3: The Woman in the Kitchen**
> Seven of eight families. For ten years, the same fever followed one cook from house to house, and nobody noticed. Now George Soper has her name, and when the fever reaches a mansion on Park Avenue, he walks down to the kitchen to confront her face to face. A carving fork. A chase through a house. A doctor who will not leave without her. And the truth about what was really happening in those kitchens, stranger than any poison.
>
> Carrier is a true crime series from Chunk History, hosted by Claire Pike.

**Episode 4: Typhoid Mary**
> June 1909. A Sunday paper prints a drawing of a cook cracking skulls into a frying pan, and Mary Mallon gets the name the world still knows her by. But this time, Mary writes back. In the final episode of Carrier, hear her own words from her letter to the editor, then follow her lawsuit, her release, her disappearance, the hospital kitchen where the fever came back, and the twenty-three years she spent on North Brother Island. New York found hundreds of people just like her. Only one was held the way she was. Villain, victim, or both?
>
> Carrier is a true crime series from Chunk History, hosted by Claire Pike.

## Folders

- `scripts/`: episode scripts (with music cue prompts and sources) and the series plan.
- `tts/`: the exact text sent to ElevenLabs (Ep 1, and Ep 2 in two host halves plus Soper's lines).
- `audio/final/`: finished episodes. `audio/voice/`: Ep 1 voice takes used by the mix (`partA2` = cold open to "In one week", `voiceB` = the middle, `patchB`/`patchC` = re-recorded lines, `plug` = outro). Ep 2: `ep2_hostA`, `ep2_hostB`, `ep2_patch_end` (Claire, Cassidy; the patch is the rewritten laundress-to-name ending) and `ep2_soper` (Soper, voice Denis John `LJnjBDvpLTTrqLL2JPX2`). Ep 3: `ep3_hostA/B/C` and `ep3_soper` (Soper is the only voice besides Claire; Claire quotes Baker). Mixed by `tools/mix_ep3.py`. Ep 4: `ep4_hostA/B` and `ep4_mary` (Mary, Ellis's designed voice "Typhoid Mary" `PrrpeABvinO2e8l7Zbgb`, reading five verbatim lines from her June 1909 letter to the New York American). Mixed by `tools/mix_ep4.py`, which reuses cues from Eps 1-3 (no new Suno cues).
- `music/`: the six Ep 1 Suno cues (cue 2 is the main theme, reused in every episode) the seven Ep 2 cues (`e2cue*`, prompts in `music/ep2_cue_prompts.md`) and the Ep 3 cues (`e3cue01`-`e3cue10`, prompts in `music/ep3_cue_prompts.md`; Cue 11 was not downloaded, so Ep 2's Trail cue plays under the Panic of 1907).
- `sfx/`: ambience beds and one-shots.
- `cover-art/`: covers A (Kitchen), B (Hallway) and C (Case File) with the Chunk History logo, 3000 px and 1400 px, plus the Flow source images and the HTML used to set the type. No cover has been picked yet.
- `tools/mix_ep1.py`, `tools/mix_ep2.py`: rebuild Episodes 1 and 2 from the files above (`python3 tools/mix_ep2.py out.mp3`).

## Open questions

- Which cover to use.
- Soper's voice in Ep 2 is Denis John, an older voice (the 1939 writer). Swap it if a younger voice fits better.
- How old Soper's voice should sound (the 1939 writer, or the 36-year-old in the story). Same question for Baker.
