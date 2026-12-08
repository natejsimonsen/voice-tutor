"""Read text aloud with Kokoro-82M, locally. Nothing leaves the laptop after
the one-time model download from Hugging Face.

Usage:
  read-aloud [file|-]                 speak a file, or stdin (pbpaste | read-aloud)
  read-aloud -o out.wav notes.md      write a WAV instead of playing
  read-aloud --voice am_michael ...   pick a voice (af_heart, af_bella, am_michael, am_fenrir, bf_emma, bm_george)
  read-aloud --speed 1.1 ...          faster or slower

Markdown is cleaned first: code blocks, tables, links and symbols are turned
into something a person would say.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

RATE = 24000


def speakable(text: str) -> str:
    text = re.sub(r"```.*?```", " (code example skipped) ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if re.fullmatch(r"\|?[\s:|-]+\|?", s) and "-" in s:
            continue  # table divider
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            s = ". ".join(c for c in cells if c) + "."
        s = re.sub(r"^#+\s*", "", s)
        s = re.sub(r"^[-*]\s+", "", s)
        s = re.sub(r"^\d+\.\s+", "", s)
        lines.append(s)
    text = "\n".join(lines)
    text = text.replace("`", "").replace("**", "").replace("__", "")
    text = re.sub(r"\[bot\]", " bot", text)
    text = text.replace("→", " to ").replace("&", " and ").replace("/", " slash ")
    text = re.sub(r"\.(ya?ml|go|md|tf)\b", r" dot \1", text)
    text = re.sub(r"_", " ", text)
    text = re.sub(r"\n{2,}", "\n\n", text)
    return text.strip()


def synthesize(text: str, voice: str, speed: float) -> np.ndarray:
    from kokoro import KPipeline

    pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
    parts = []
    gap = np.zeros(int(RATE * 0.35), dtype=np.float32)
    for para in [p for p in text.split("\n\n") if p.strip()]:
        for _, _, audio in pipe(para, voice=voice, speed=speed, split_pattern=r"\n+"):
            parts.append(np.asarray(audio, dtype=np.float32))
        parts.append(gap)
    return np.concatenate(parts) if parts else np.zeros(1, dtype=np.float32)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", default="-")
    ap.add_argument("-o", "--out")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--raw", action="store_true", help="don't clean markdown")
    a = ap.parse_args()
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    if not a.raw:
        text = speakable(text)
    audio = synthesize(text, a.voice, a.speed)
    out = a.out or os.path.join(tempfile.mkdtemp(), "read-aloud.wav")
    sf.write(out, audio, RATE)
    if a.out:
        print(f"{out}: {len(audio) / RATE:.1f}s")
    else:
        subprocess.run(["afplay", out], check=False)


if __name__ == "__main__":
    main()
