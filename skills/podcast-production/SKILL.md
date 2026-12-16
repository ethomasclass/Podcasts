---
name: podcast-production
description: Use when Ellis asks to write, voice, score, mix, fix or publish an episode of a Chunk History podcast such as Carrier.
---
# Podcast production (Chunk History)

The source of truth is the `ethomasclass/podcasts` repo. Read `PRODUCTION_GUIDE.md` and the show's `README.md` before starting.

## Steps
1. **Script** as a Claude Doc. About 1,300 words for 8 to 9 minutes, host asides for history, verbatim quotes only for real people, and a sources section. Get Ellis's OK before recording.
2. **Voice**: Cassidy `56AoDkrOh6qfVPDXZ7Pt`, eleven_v4, the episode split under 5,000 characters. Never use [whispers], [serious], [slowly] or [gently]. Download through `fallback_download_url`.
3. **Music**: Suno cues sized to the words they sit under plus about 5 s. Write the prompts in the script doc. Make them in Ellis's Suno and download them in the browser.
4. **Sound**: reuse `shows/carrier/sfx/` first, then make any new beds with ElevenLabs SFX v3.
5. **Mix**: copy `shows/carrier/tools/mix_ep1.py`. Use a voice chunk list, an anchor map, ducked music and ambience buses, and -16 LUFS.
6. **Check**: run `tools/asr_check.py` over every changed stretch and compare it with the script. Fix it before sending.
7. **Plug**: end with the Chunk History outro (`audio/voice/plug.mp3`).
8. **Deliver**: put the MP3 in `/mnt/project-files/` and in the repo's `audio/final/`. Update the show's README (status and publishing copy) and commit.

## Show rules
Follow the show's README (mystery order, word rules, host name). Keep the audio pure entertainment, with no classroom talk.
