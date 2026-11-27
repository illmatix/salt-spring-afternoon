#!/usr/bin/env python3
"""Check finished afternoons: loudness and peaks, dead air, chapters, and, by listening with Whisper,
that the fictional-guest disclosure is heard at the top of each hour and the guests' names come out right.

    .venv/bin/python qa.py [EPISODE ...] [--edition=public]     (needs faster-whisper in the venv)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent
DISCLOSURE = ["characters written for the programme", "speech synthesis"]


def norm(s: str) -> str:
    s = re.sub(r"\bprogram\b", "programme", s.lower())
    return " ".join(re.sub(r"[^a-z ]", " ", s).split())


def audio(path: Path, start: float, seconds: float) -> np.ndarray:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", str(path),
                          "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32)


def main() -> None:
    wanted = {int(a) for a in sys.argv[1:] if a.isdigit()}
    edition = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--edition=")), "public")
    catalog = json.loads((ROOT / "program" / edition / "catalog.json").read_text())
    cast = json.loads((ROOT / "cast.json").read_text())["guests"]
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    ok = True
    for ep in catalog:
        if wanted and ep["number"] not in wanted:
            continue
        mp3 = ROOT / "program" / edition / ep["file"]
        log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp3), "-af",
                              "ebur128=peak=true,silencedetect=noise=-55dB:d=6", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
        peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
        gaps = log.count("silence_end")
        good = -21.0 <= lufs <= -19.0 and peak <= -0.5 and gaps == 0
        print(f"day {ep['number']} {ep['title']}: {ep['duration'] / 60:.0f} min, {len(ep['chapters'])} chapters, "
              f"{lufs} LUFS, peak {peak} dBFS, dead air >6 s: {gaps} {'ok' if good else 'CHECK'}")
        ok &= good

        script = json.loads(next((ROOT / "episodes").glob(f"{ep['number']:02d}-*/script.json")).read_text())
        # Top of each hour: the opening chapter, and the chapter where the second host begins (B0).
        b0 = next((i for i, item in enumerate(script["plan"]) if item.get("say") == "B0"), None)
        b0_title = script["plan"][b0].get("chapter") if b0 is not None else None
        hours = [("hour one", ep["chapters"][0]["start"])]
        if b0_title:
            hours.append(("hour two", next(c["start"] for c in ep["chapters"] if c["title"] == b0_title)))
        for label, start in hours:
            heard = norm(" ".join(s.text for s in asr.transcribe(audio(mp3, start, 150), language="en")[0]))
            found = all(norm(d) in heard for d in DISCLOSURE)
            print(f"  disclosure, {label}: {'heard' if found else 'NOT HEARD'}")
            ok &= found

        # Each guest's name, where it is first spoken: transcribe the conversation chapter's opening.
        guests = {t["who"] for s in script["segments"] for t in s.get("turns", []) if t["who"] in cast}
        for gid in sorted(guests):
            seg = next(s for s in script["segments"] if any(t["who"] == gid for t in s.get("turns", [])))
            title = next((i.get("chapter") for i in script["plan"] if i.get("say") == seg["id"]), None)
            chapter = next((c for c in ep["chapters"] if c["title"] == title), None)
            if not chapter:
                print(f"  {cast[gid]['spoken']}: no chapter for segment {seg['id']}, skipped")
                continue
            heard = " ".join(s.text for s in asr.transcribe(audio(mp3, chapter["start"], 45), language="en")[0])
            surname = cast[gid]["spoken"].split()[-1].split("-")[0]
            hit = cast[gid]["first"].lower() in heard.lower() or surname.lower()[:5] in heard.lower()
            print(f"  {cast[gid]['spoken']}: {'name heard' if hit else 'name unclear'}; \"{heard.strip()[:110]}\"")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
