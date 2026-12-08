"""Voice a tutorial script sentence by sentence with Kokoro, then write the
narrated, animated widget (tutorial.html), the narration (MP3 + WAV) and a
transcript, all into the output directory.

  build_tutorial.py script.py out/ [--voice af_heart] [--speed 1.0]

script.py defines SCENES; see references/script-format.md.
"""

import argparse
import base64
import html
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

import importlib.util

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_aloud import RATE, speakable  # noqa: E402


def load_scenes(path):
    spec = importlib.util.spec_from_file_location("tutorial_script", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SCENES

SENTENCE_GAP = 0.3
SCENE_GAP = 0.9

STYLE = """
<style>
  .xw .pbt { --pbt-warn-bg: #fff4e0; --pbt-ok-bg: #e8f6ee; --pbt-bad-bg: #fdeaea; --pbt-hl: #fff2a8; }
  html[data-doc-theme="dark"] .xw .pbt { --pbt-warn-bg: #3a2c12; --pbt-ok-bg: #12321f; --pbt-bad-bg: #3a1717; --pbt-hl: #4a4310; }
  .xw .pbt { border: 1px solid var(--zds-border); border-radius: 12px; background: var(--zds-bg); color: var(--zds-text); overflow: hidden; }
  .xw .pbt-stage { position: relative; min-height: 330px; padding: 22px 26px 8px; }
  .xw .pbt-scene { position: absolute; inset: 22px 26px 8px; opacity: 0; transform: translateY(10px); transition: opacity .5s, transform .5s; pointer-events: none; }
  .xw .pbt-scene.cur { opacity: 1; transform: none; pointer-events: auto; }
  .xw .pbt-scene h3 { margin: 0 0 18px; font-size: 22px; }
  .xw .pbt-scene .num { color: var(--zds-text-muted); font-weight: 400; margin-right: 8px; }
  .xw .pbt [data-at] { opacity: 0; transform: translateY(8px) scale(.98); transition: opacity .45s, transform .45s, background .3s, box-shadow .3s; }
  .xw .pbt [data-at].on { opacity: 1; transform: none; }
  .xw .pbt .hl { background: var(--pbt-hl) !important; box-shadow: 0 0 0 2px var(--zds-brand); }
  .xw .pbt .row { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
  .xw .pbt .row.top { align-items: stretch; }
  .xw .pbt .card { border: 1px solid var(--zds-border); background: var(--zds-surface); border-radius: 10px; padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; min-width: 150px; }
  .xw .pbt .card b { font-size: 15px; }
  .xw .pbt .card span { font-size: 13px; color: var(--zds-text-muted); }
  .xw .pbt .card.brand { border-color: var(--zds-brand); }
  .xw .pbt .card.warn { background: var(--pbt-warn-bg); border-color: var(--zds-warning); }
  .xw .pbt .card.ok { background: var(--pbt-ok-bg); border-color: var(--zds-success); }
  .xw .pbt .muted { font-style: italic; }
  .xw .pbt .arrow, .xw .pbt .and, .xw .pbt .or { font-size: 22px; color: var(--zds-text-muted); }
  .xw .pbt .and, .xw .pbt .or { font-size: 13px; text-transform: uppercase; letter-spacing: .08em; align-self: center; }
  .xw .pbt .pill { border-radius: 999px; padding: 6px 14px; border: 1px solid var(--zds-border); background: var(--zds-surface); font-weight: 600; font-size: 14px; }
  .xw .pbt .pill.ok { background: var(--pbt-ok-bg); border-color: var(--zds-success); }
  .xw .pbt .note { color: var(--zds-text-muted); font-size: 14px; margin-top: 14px; }
  .xw .pbt code { font-family: ui-monospace, Menlo, monospace; font-size: 12.5px; }
  .xw .pbt .rule { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .xw .pbt .half { border: 1px solid var(--zds-border); border-radius: 10px; padding: 14px; display: flex; flex-direction: column; gap: 6px; background: var(--zds-surface); }
  .xw .pbt h4 { margin: 0 0 6px; font-size: 14px; text-transform: uppercase; letter-spacing: .06em; color: var(--zds-text-muted); }
  .xw .pbt .group { border: 1px dashed var(--zds-border); border-radius: 10px; padding: 12px; min-width: 150px; display: flex; flex-direction: column; gap: 6px; }
  .xw .pbt .group.skip.on { opacity: .45; }
  .xw .pbt .opt { background: var(--zds-surface); border: 1px solid var(--zds-border); border-radius: 8px; padding: 6px 8px; font-size: 13px; }
  .xw .pbt .code { font-family: ui-monospace, Menlo, monospace; font-size: 13px; border: 1px solid var(--zds-border); border-radius: 10px; background: var(--zds-surface); padding: 10px 0; }
  .xw .pbt .ln { padding: 5px 16px; }
  .xw .pbt .ln .k { color: var(--zds-brand); }
  .xw .pbt .ln.strike.on { text-decoration: line-through; color: var(--zds-error); }
  .xw .pbt .ln.add { color: var(--zds-success); }
  .xw .pbt .swap { color: var(--zds-success); margin-left: 6px; }
  .xw .pbt .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .xw .pbt .chip { border-radius: 999px; padding: 5px 12px; font-size: 13px; border: 1px solid var(--zds-border); }
  .xw .pbt .chip.ok { background: var(--pbt-ok-bg); border-color: var(--zds-success); }
  .xw .pbt .chip.lock { background: var(--zds-surface); color: var(--zds-text-muted); }
  .xw .pbt .chips[data-at] { opacity: 0; }
  .xw .pbt .chips[data-at].on { opacity: 1; }
  .xw .pbt ul.ticks { margin: 6px 0 0; padding-left: 18px; font-size: 13px; display: flex; flex-direction: column; gap: 3px; }
  .xw .pbt table.t { border-collapse: collapse; width: 100%; font-size: 13px; }
  .xw .pbt table.t th, .xw .pbt table.t td { border-bottom: 1px solid var(--zds-border); padding: 8px 10px; text-align: left; }
  .xw .pbt .cmp { flex: 1; min-width: 260px; }
  .xw .pbt .vs { display: flex; gap: 10px; flex-wrap: wrap; }
  .xw .pbt ol.steps { margin: 0; padding-left: 22px; display: flex; flex-direction: column; gap: 10px; font-size: 15px; }
  .xw .pbt ol.steps li { padding: 8px 12px; border-radius: 8px; background: var(--zds-surface); border: 1px solid var(--zds-border); }
  .xw .pbt ol.steps li.bad { background: var(--pbt-bad-bg); border-color: var(--zds-error); font-weight: 600; }
  .xw .pbt-cap { min-height: 48px; padding: 10px 26px; font-size: 15px; line-height: 1.45; border-top: 1px solid var(--zds-border); background: var(--zds-surface); }
  .xw .pbt-bar { display: flex; align-items: center; gap: 12px; padding: 10px 16px; border-top: 1px solid var(--zds-border); }
  .xw .pbt-bar button { border: 1px solid var(--zds-border); background: var(--zds-bg); color: var(--zds-text); border-radius: 8px; padding: 6px 12px; cursor: pointer; font-size: 14px; min-width: 84px; }
  .xw .pbt-bar button.primary { background: var(--zds-brand); border-color: var(--zds-brand); color: var(--zds-bg); }
  .xw .pbt-prog { flex: 1; height: 8px; background: var(--zds-surface); border: 1px solid var(--zds-border); border-radius: 999px; position: relative; cursor: pointer; }
  .xw .pbt-prog > span { position: absolute; left: 0; top: 0; bottom: 0; background: var(--zds-brand); border-radius: 999px; width: 0; }
  .xw .pbt-prog i { position: absolute; top: -3px; width: 2px; height: 14px; background: var(--zds-text-muted); opacity: .5; }
  .xw .pbt-time { font-variant-numeric: tabular-nums; font-size: 13px; color: var(--zds-text-muted); min-width: 86px; text-align: right; }
  .xw .pbt-ch { display: flex; flex-wrap: wrap; gap: 6px; padding: 0 16px 14px; }
  .xw .pbt-ch button { border: 1px solid var(--zds-border); background: var(--zds-bg); color: var(--zds-text-muted); border-radius: 999px; padding: 3px 10px; font-size: 12px; cursor: pointer; }
  .xw .pbt-ch button.cur { color: var(--zds-text); border-color: var(--zds-brand); }
</style>
"""

SCRIPT = """
<script>
(() => {
  const cues = __CUES__;
  window.__pbtCues = cues;
  const root = document.getElementById("pbt-root");
  const audio = document.getElementById("pbt-audio");
  const scenes = [...root.querySelectorAll(".pbt-scene")];
  const cap = document.getElementById("pbt-cap");
  const play = document.getElementById("pbt-play");
  const prog = document.getElementById("pbt-prog");
  const fill = prog.querySelector("span");
  const time = document.getElementById("pbt-time");
  const chips = [...root.querySelectorAll(".pbt-ch button")];
  const total = cues.total;
  const fmt = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  cues.scenes.forEach((sc) => {
    const tick = document.createElement("i");
    tick.style.left = `${(sc.start / total) * 100}%`;
    prog.appendChild(tick);
  });
  let last = "";
  function show(t, idle) {
    let s = 0;
    cues.scenes.forEach((sc, i) => { if (t >= sc.start - 0.05) s = i; });
    let line = -1;
    cues.scenes[s].lines.forEach((ln, i) => { if (t >= ln.start - 0.05) line = i; });
    if (idle) line = cues.scenes[s].lines.length - 1;
    const key = `${s}:${line}`;
    fill.style.width = `${Math.min(100, (t / total) * 100)}%`;
    time.textContent = `${fmt(t)} / ${fmt(total)}`;
    if (key === last) return;
    last = key;
    scenes.forEach((el, i) => el.classList.toggle("cur", i === s));
    chips.forEach((el, i) => el.classList.toggle("cur", i === s));
    scenes[s].querySelectorAll("[data-at]").forEach((el) => el.classList.toggle("on", Number(el.dataset.at) <= line));
    scenes[s].querySelectorAll("[data-hl]").forEach((el) => el.classList.toggle("hl", Number(el.dataset.hl) === line && !idle));
    cap.textContent = line >= 0 ? cues.scenes[s].lines[line].text : "Press play to hear the walkthrough, or pick a chapter.";
  }
  function seek(t) { audio.currentTime = Math.max(0, Math.min(total, t)); show(audio.currentTime, audio.paused && t === 0); }
  play.addEventListener("click", () => { audio.paused ? audio.play() : audio.pause(); });
  audio.addEventListener("play", () => { play.textContent = "Pause"; });
  audio.addEventListener("pause", () => { play.textContent = "Play"; });
  audio.addEventListener("ended", () => { play.textContent = "Replay"; show(total, true); });
  audio.addEventListener("timeupdate", () => show(audio.currentTime, false));
  prog.addEventListener("click", (e) => { const r = prog.getBoundingClientRect(); seek(((e.clientX - r.left) / r.width) * total); });
  chips.forEach((el, i) => el.addEventListener("click", () => { seek(cues.scenes[i].start + 0.01); if (audio.paused) audio.play(); }));
  function frame() { if (!audio.paused) show(audio.currentTime, false); requestAnimationFrame(frame); }
  requestAnimationFrame(frame);
  show(0, true);
})();
</script>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--title", default="Walkthrough")
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    SCENES = load_scenes(a.script)
    from kokoro import KPipeline

    pipe = KPipeline(lang_code=a.voice[0], repo_id="hexgrad/Kokoro-82M")
    chunks, cues, t = [], {"scenes": []}, 0.0

    def add(samples):
        nonlocal t
        chunks.append(samples)
        t += len(samples) / RATE

    for sc in SCENES:
        scene = {"title": sc["title"], "start": round(t, 2), "lines": []}
        for i, line in enumerate(sc["lines"]):
            text = line if isinstance(line, str) else line["text"]
            say = line.get("say") if isinstance(line, dict) else None
            spoken = say or speakable(text)
            scene["lines"].append({"text": text, "start": round(t, 2)})
            for _, _, audio in pipe(spoken, voice=a.voice, speed=a.speed, split_pattern=None):
                add(np.asarray(audio, dtype=np.float32))
            if i < len(sc["lines"]) - 1:
                add(np.zeros(int(RATE * SENTENCE_GAP), dtype=np.float32))
        add(np.zeros(int(RATE * SCENE_GAP), dtype=np.float32))
        cues["scenes"].append(scene)
    cues["total"] = round(t, 2)

    out = a.out
    os.makedirs(out, exist_ok=True)
    wav = os.path.join(out, "narration.wav")
    mp3 = os.path.join(out, "narration.mp3")
    sf.write(wav, np.concatenate(chunks), RATE)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "loudnorm=I=-18:TP=-1.5",
                    "-ac", "1", "-ar", "24000", "-b:a", "56k", mp3], check=True)
    b64 = base64.b64encode(open(mp3, "rb").read()).decode()

    scenes_html = []
    for n, sc in enumerate(SCENES, 1):
        scenes_html.append(
            f'<div class="pbt-scene"><h3><span class="num">{n:02d}</span>{html.escape(sc["title"])}</h3>{sc["visual"]}</div>')
    chapters = "".join(f"<button>{n:02d} {html.escape(sc['title'])}</button>" for n, sc in enumerate(SCENES, 1))
    widget = (STYLE
              + '<div class="pbt" id="pbt-root">'
              + f'<audio id="pbt-audio" preload="auto" src="data:audio/mpeg;base64,{b64}"></audio>'
              + '<div class="pbt-stage">' + "".join(scenes_html) + "</div>"
              + '<div class="pbt-cap" id="pbt-cap" aria-live="polite"></div>'
              + '<div class="pbt-bar"><button class="primary" id="pbt-play">Play</button>'
              + '<div class="pbt-prog" id="pbt-prog"><span></span></div><span class="pbt-time" id="pbt-time"></span></div>'
              + f'<div class="pbt-ch">{chapters}</div></div>'
              + SCRIPT.replace("__CUES__", json.dumps(cues)))
    open(os.path.join(out, "tutorial.html"), "w").write(widget)
    open(os.path.join(out, "cues.json"), "w").write(json.dumps(cues, indent=1))
    # A standalone preview (and a page to host anywhere): the widget plus the
    # theme tokens a host page would supply, light and dark.
    standalone = """<!doctype html><html><head><meta charset="utf-8"><title>%s</title><style>
:root{--zds-text:#1d2433;--zds-text-muted:#5c6475;--zds-bg:#ffffff;--zds-surface:#f4f6f9;--zds-border:#d9dee7;--zds-brand:#0b7a5c;--zds-success:#1f8a4c;--zds-warning:#b26b00;--zds-error:#c2312f}
html[data-doc-theme="dark"]{--zds-text:#e8ebf1;--zds-text-muted:#a3abba;--zds-bg:#15181e;--zds-surface:#1e222a;--zds-border:#343a46;--zds-brand:#3fbf94;--zds-success:#4cc27e;--zds-warning:#e0a040;--zds-error:#ef6461}
body{margin:0;padding:32px;background:var(--zds-bg);color:var(--zds-text);font-family:system-ui,sans-serif}
</style><script>if(matchMedia("(prefers-color-scheme: dark)").matches)document.documentElement.dataset.docTheme="dark"</script></head>
<body><h1>%s</h1><div class="xw">%s</div></body></html>""" % (html.escape(a.title), html.escape(a.title), widget)
    open(os.path.join(out, "standalone.html"), "w").write(standalone)

    transcript = []
    for n, sc in enumerate(SCENES, 1):
        lines = [ln if isinstance(ln, str) else ln["text"] for ln in sc["lines"]]
        transcript.append(f"**{n}. {sc['title']}.** " + " ".join(lines))
    open(os.path.join(out, "transcript.md"), "w").write("\n\n".join(transcript) + "\n")
    print(f"{cues['total']:.1f}s of narration, {len(SCENES)} scenes, mp3 {os.path.getsize(mp3) // 1024} KB")


if __name__ == "__main__":
    main()
