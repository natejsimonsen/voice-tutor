"""Machine ears: transcribe the narration with Whisper and diff it against
what the script meant to say. Nobody here can hear; this is the check.

  check_audio.py script.py out/

Prints the word-match ratio and every spot where Whisper heard something
else. Spelling-only differences (policybot / policy bot) are fine; a word
that comes out as a different word (codeowner -> codener) needs a "say".
"""

import difflib
import importlib.util
import os
import re
import subprocess
import sys

import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_aloud import speakable  # noqa: E402


def main() -> None:
    script, out = sys.argv[1], sys.argv[2]
    spec = importlib.util.spec_from_file_location("tutorial_script", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    wav16 = os.path.join(out, "heard16k.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(out, "narration.mp3"),
                    "-ac", "1", "-ar", "16000", wav16], check=True)
    from faster_whisper import WhisperModel

    audio, _ = sf.read(wav16, dtype="float32")
    segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(audio, beam_size=5)
    heard = " ".join(s.text.strip() for s in segs)
    open(os.path.join(out, "heard.txt"), "w").write(heard)
    said = " ".join(
        (ln.get("say") if isinstance(ln, dict) and ln.get("say") else speakable(ln if isinstance(ln, str) else ln["text"]))
        for sc in mod.SCENES for ln in sc["lines"])
    norm = lambda s: re.findall(r"[a-z0-9]+", s.lower())  # noqa: E731
    a, b = norm(said), norm(heard)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f"word match {sm.ratio():.3f} ({len(a)} scripted, {len(b)} heard)")
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            print(f"{op:8}| {' '.join(a[i1:i2])} -> {' '.join(b[j1:j2])}")


if __name__ == "__main__":
    main()
