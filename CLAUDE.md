# Notes for Claude

Read `PRODUCTION_GUIDE.md` before working on any episode, and the show's own `README.md` for its rules (voice, word rules, host name, what is still open).

- Real people speak only their documented, word-for-word words. Everything else is host narration.
- Audio is pure entertainment: never mention class, worksheets or activities.
- Never use the ElevenLabs tags `[whispers]`, `[serious]`, `[slowly]` or `[gently]`. They come out too quiet.
- Check every edited cut with `tools/asr_check.py` before sending it. Silence detection alone has dropped and duplicated lines before.
- Every episode ends with the Chunk History plug (see the guide).
