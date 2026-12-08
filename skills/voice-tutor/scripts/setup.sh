#!/usr/bin/env bash
# One-time install: Kokoro TTS, its English helpers, and Whisper for checks,
# in ~/.local/share/kokoro-reader/.venv; `read-aloud` in ~/.local/bin.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
home=~/.local/share/kokoro-reader
command -v espeak-ng >/dev/null || brew install espeak-ng
command -v ffmpeg >/dev/null || brew install ffmpeg
mkdir -p "${home}" ~/.local/bin
[[ -x ${home}/.venv/bin/python ]] || uv venv -q --python 3.12 "${home}/.venv"
uv pip install -q --python "${home}/.venv/bin/python" "kokoro>=0.9.4" soundfile faster-whisper pip \
    "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
printf '#!/bin/bash\nexec "%s/.venv/bin/python" "%s/read_aloud.py" "$@"\n' "${home}" "${here}" >~/.local/bin/read-aloud
chmod +x ~/.local/bin/read-aloud
echo "ready: ${home}/.venv/bin/python, ~/.local/bin/read-aloud"
