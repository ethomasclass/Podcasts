# Production guide

How a Chunk History podcast episode is made. Times and settings are what worked on *Carrier* Episode 1 (December 2026).

## 1. Script

- Write the script as a Claude Doc first, so it can be reviewed and commented on. Export it to Markdown in `shows/<show>/scripts/` once it is approved.
- Target 8 to 9 minutes: about 1,300 spoken words at the host's pace (about 150 words a minute).
- Structure: cold open, host intro, title and theme, three acts, a "next time" teaser, then the outro and the plug.
- History context comes in as short host asides (2 to 4 sentences) tied to the story. No newsboy or headline segments.
- Real people (Soper, Baker and so on) say only documented, word-for-word quotes. A famous line that can't be verified gets paraphrased by the host ("According to Soper...").
- Keep a "Fact sources (teacher only, not read aloud)" section at the bottom of each script.
- The unit question ("Progress for whom?") stays under the surface and is never said out loud.

## 2. Voice (ElevenLabs)

- Host voice: **Cassidy** (`56AoDkrOh6qfVPDXZ7Pt`) on model **eleven_v4**. Host name: **Claire Pike**.
- Make a TTS text file from the script (`shows/<show>/tts/`): spoken lines only, plus tags.
  - Allowed tags: `[warmly]`, `[curious]`, `[dramatically]`, `[sarcastic]`, `[pause]`, `[short pause]`, `[long pause]`.
  - Never use: `[whispers]`, `[serious]`, `[slowly]`, `[gently]`. They make the read quiet and flat.
- Limit is 5,000 characters per generation, so split an episode into two parts at a scene break.
- A full episode costs about 3,300 credits per take. Patching a few lines costs 100 to 600.
- To fix lines, regenerate only the passages that change and splice them in (see section 5). Poll results include word timings, which make good splice points.
- Downloading: the `elevenlabsusercontent.com` links are blocked from the cloud container. Use the `fallback_download_url` (storage.googleapis.com) from the run status. It expires in 2 hours.

## 3. Music (Suno)

- Cues sit under only some parts of the episode. Silence makes the music hit harder when it comes in.
- Each cue's prompt lists Style, Exclude styles, Structure, and where it comes in and goes out. The Ep 1 prompts are in `shows/carrier/scripts/ep1_the_summer_house.md` under "Music cues and Suno prompts".
- Length = the spoken words the cue sits under, plus about 5 seconds. The main theme is 40 seconds.
- Suno settings: v6.1, Advanced, custom duration (it snaps to 5 seconds). Leave the lyrics box free of words for an instrumental: put only the [Instrumental] and section tags there. Make 2 versions and keep the better one.
- Suno Pro has a monthly download quota (2 left after the Ep 2 cues on Dec 16; it refreshes Jan 13, 2027), so download only the version you will use. If the cue has its own hard stop, line that stop up with the cut line (see `start offset` in `mix_ep2.py`).
- Suno songs are private, so they can't be fetched by URL. Download each one in the browser (row menu, Download, "Unlock & Download"; MP3 is preselected) and copy it into `shows/<show>/music/`.

## 4. Sound beds and effects (ElevenLabs SFX)

- Model: text to sound v3. Beds are 30-second loops; one-shots are short.
- The Carrier library (`shows/carrier/sfx/`): night room, summer bay, sickroom clock, old kitchen, 1900s street, plus door, gulls, rigging, cloth, buggy, foghorn, footsteps and trolley. They're reusable for any 1900s story.
- Keep them quiet (-16 to -30 dB) and lightly ducked under the voice.

## 5. Mixing (ffmpeg, Python)

See `shows/carrier/tools/mix_ep1.py`. It runs in about 40 seconds:
```
python3 shows/carrier/tools/mix_ep1.py out.mp3
```
How it works:
1. **Voice composite.** A list of `(file, start, end)` chunks is joined into one voice track. That's how patched lines replace old ones.
2. **Timeline.** Gaps are inserted after the cold open (4 s, for the door and gulls) and after the title (10 s of theme alone).
3. **Layer times.** Layers are written against the original take. An anchor list of word positions (old time to new time) maps them onto the new voice, so music still lands on the right line after re-records.
4. **Buses.** Music and ambience run on separate buses, each sidechain-ducked by the voice. Music: threshold 0.02, ratio 6. Ambience: ratio 2.5.
5. **Master.** Limiter at 0.89, then loudness normalized to -16 LUFS, true peak -1.5 dB.

Level checks: music should sit about 12 to 16 dB under the voice. Patched voice takes are leveled to within 0.5 LU of the main take (the `GAIN` table in the script).

## 6. Check before sending

Run a local transcript over every changed stretch:
```
pip install sherpa-onnx
# model: github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-tiny.en.tar.bz2, unpacked to ~/asr
python3 tools/asr_check.py /tmp/voice_timeline.wav 280 460
```
Read it against the script. Look for dropped, doubled or cut-off sentences, and for words a show's word rules forbid. This is free and fast. ElevenLabs Scribe works too, but costs about 2,300 credits for 7 minutes and cuts off after about 4 minutes.

## 7. Outro plug

Every episode ends, over the outro theme:
> "I'm Claire Pike. Thanks for listening. Carrier is made with Chunk History. If you want more stories like this, the strange and true corners of the past, find Chunk History on YouTube. See you next time."

The recorded line is `shows/carrier/audio/voice/plug.mp3`. Reuse it as is.

## 8. Cover art

- Image from Google Flow (Nano Banana); type and layout in HTML, rendered at 3000 x 3000 with Playwright (`cover-art/covers.html`, `render.js`).
- Add the Chunk History wordmark from `brand/chunk-history/`, recolored to the cover's palette.
- Also export a 1,400 px copy for sites with upload limits.
- Cover copy follows the show's spoiler rules.

## 9. Publishing

Show copy, episode titles and descriptions are kept in the show's README.
