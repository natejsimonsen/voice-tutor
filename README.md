# voice-tutor

A Claude Code skill that turns an explanation into a narrated, animated tutorial. A local AI voice
(Kokoro-82M) reads a script while each scene's picture builds sentence by sentence. The result is one
self-contained HTML page with captions, chapters, a progress bar and a transcript. The voice runs on
your machine, so no text leaves it.

It also reads any text aloud: `pbpaste | read-aloud`.

## Install

In a Claude Code session:

```
/plugin marketplace add natejsimonsen/voice-tutor
/plugin install voice-tutor@voice-tutor
```

Or from a terminal: `claude plugin marketplace add natejsimonsen/voice-tutor`, then
`claude plugin install voice-tutor@voice-tutor`.

Then run the skill's `scripts/setup.sh` once (Claude does this on first use). It needs macOS with
Homebrew and [uv](https://docs.astral.sh/uv/). It installs espeak-ng and ffmpeg, puts Kokoro, Whisper
and spaCy in `~/.local/share/kokoro-reader/.venv`, and adds `~/.local/bin/read-aloud`.
Screenshots (`scripts/shots.mjs`) also need Node, `playwright-core` and Google Chrome.

## Use

```
/voice-tutor [topic, or 'this' for the last explanation] [--voice am_michael] [--speed 1.1]
```

1. Claude writes `script.py`: scenes, one sentence per line, pictures that build as it talks.
2. `build_tutorial.py` voices each sentence and writes the page, MP3, transcript and cue times.
3. `check_audio.py` transcribes the audio with Whisper and diffs it against the script, to catch
   mispronounced words.
4. `shots.mjs` screenshots each scene in light and dark mode.
5. You get `standalone.html`, ready to host anywhere.

Nothing here can actually hear. The checks turn audio into text; your ears decide.

## What's inside

- `scripts/setup.sh`: one-time install.
- `scripts/read_aloud.py`: Markdown cleanup + Kokoro, behind `read-aloud`.
- `scripts/build_tutorial.py`: script → narration, widget, standalone page, transcript.
- `scripts/check_audio.py`: Whisper transcript diffed against the script.
- `scripts/shots.mjs`: light and dark screenshots at each scene.
- `references/script-format.md` and `references/example_script.py`: the script format, with a full example.

## License

MIT
