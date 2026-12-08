---
name: voice-tutor
description: Turn an explanation into a narrated, animated tutorial - a local AI voice (Kokoro) reads a script while scenes build sentence by sentence, with captions, chapters and a transcript - as one standalone HTML page. Also reads any text aloud with `read-aloud`. Use when the user runs /voice-tutor or asks to "read this out loud", "narrate this", or make an audio/animated walkthrough of something.
argument-hint: "[topic, or 'this' for the last explanation] [--voice am_michael] [--speed 1.1]"
disable-model-invocation: true
metadata:
  author: Nate Simonsen
---

# Voice tutor

Makes one self-contained page: a player that plays the narration and builds
each scene's picture as the narrator reaches it, with captions, a progress bar,
chapter buttons and a transcript. The voice is Kokoro-82M, run locally, so no
text leaves the laptop.

Hard rules:

- Nobody here can hear. Check the audio with `check_audio.py`, say so when
  reporting, and ask the user to listen before calling it done.
- The script is the user's explanation, made speakable. Don't add claims.
  Check every name, number and path in it before it's voiced.
- Close every browser you open.

## Setup (once)

`scripts/setup.sh` installs espeak-ng and ffmpeg (brew), and Kokoro, Whisper
and spaCy's English model in `~/.local/share/kokoro-reader/.venv`. It also
installs `~/.local/bin/read-aloud`. Run it again if any import fails.

`V=~/.local/share/kokoro-reader/.venv/bin/python` below.

## Just read something aloud

`pbpaste | read-aloud` or `read-aloud notes.md`. It cleans up Markdown first.
Add `-o out.wav` to save the audio instead of playing it, `--voice am_michael`
(or `af_bella`, `am_fenrir`, `bf_emma`, `bm_george`) and `--speed 1.1`.

## Make a tutorial

Work in `~/.local/share/kokoro-reader/projects/<slug>/`.

1. **Script.** Write `script.py` from the explanation, following
   [`references/script-format.md`](references/script-format.md). Aim for
   3–5 minutes, 6–12 scenes, one idea per sentence, and pictures that build
   with `data-at`. When the page is for others, apply the `writing-for-humans`
   skill if it exists.
2. **Voice and widget.**
   `$V scripts/build_tutorial.py script.py out/ --title "<point, not topic>"`
   writes `out/tutorial.html` (the widget), `standalone.html`,
   `narration.mp3`, `transcript.md` and `cues.json`.
3. **Listen with machine ears.** `$V scripts/check_audio.py script.py out/`.
   Over 0.95 is normal. Fix every wrong word (not spelling-only differences)
   with a `say` override, then rebuild.
4. **Look.** `PLAYWRIGHT_FROM=<package.json of a project with playwright-core>
   node scripts/shots.mjs out/standalone.html out/shots`, then join a few
   shots with ffmpeg `hstack`/`vstack` and Read the sheet. Check both themes,
   and that nothing overflows its scene.
5. **Publish.** `out/standalone.html` is the finished page: one file, with
   the audio inside, that you can host anywhere. To embed the player in
   another page, use `out/tutorial.html` and give the page the `--zds-*`
   color variables that `standalone.html` defines. If `local/LOCAL.md`
   exists next to this file, read it first: it holds site-specific
   publishing steps.
6. **Report.** Give the link or path, the length, the word-match score and
   what you fixed. Say that you can't hear it, and ask the user to listen.

To change it later, edit `script.py`, rerun steps 2–4 and publish again.

## Files

| File | Does |
|---|---|
| `scripts/setup.sh` | one-time install |
| `scripts/read_aloud.py` | Markdown cleanup + Kokoro; behind `read-aloud` |
| `scripts/build_tutorial.py` | script → narration, widget, preview page, transcript |
| `scripts/check_audio.py` | Whisper transcript diffed against the script |
| `scripts/shots.mjs` | light/dark screenshots at each scene |
| `references/script-format.md` | the script format and visual building blocks |
| `references/example_script.py` | a complete 7-scene example |
