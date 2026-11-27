#!/usr/bin/env python3
"""Listen to every synthesized line and compare it with the script, to catch speech glitches:
a spoken "dash", garbled or skipped words, a line cut short. Prints the worst lines for review.

    .venv/bin/python audit_lines.py [EPISODE ...]     (needs faster-whisper in the venv)
"""
from __future__ import annotations

import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

import build

NUMBER_WORDS = re.compile(r"\d")


def words(s: str) -> list[str]:
    s = s.lower().replace("programme", "program").replace("colour", "color").replace("favourite", "favorite")
    return re.sub(r"[^a-z' ]", " ", s).replace("'", "").split()


def wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i in range(1, len(ref) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(hyp) + 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ref[i - 1] != hyp[j - 1]))
    return d[len(hyp)] / max(1, len(ref))


def main() -> None:
    wanted = {int(a) for a in sys.argv[1:] if a.isdigit()}
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    rows = []
    for folder in sorted((build.ROOT / "episodes").glob("[0-9][0-9]-*")):
        ep = build.Episode(folder)
        if wanted and ep.number not in wanted:
            continue
        seen = set()
        for seg_id in ep.segments:
            for edition in build.config["editions"]:
                for i, (who, text) in enumerate(ep.lines(seg_id, edition)):
                    path = ep.line_file(seg_id, i, who, text)
                    if path in seen or not path.exists():
                        continue
                    seen.add(path)
                    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                         capture_output=True, check=True).stdout
                    heard = " ".join(s.text for s in asr.transcribe(np.frombuffer(pcm, dtype=np.float32), beam_size=5, language="en")[0])
                    script = ep.lines(seg_id, edition)[i][1]
                    original = (ep.segments[seg_id].get("turns") or [ep.segments[seg_id]])[i]
                    shown = original.get(f"text_{edition}", original["text"])
                    ref, hyp = words(script), [w for w in words(heard) if not NUMBER_WORDS.search(w)]
                    score = wer(ref, hyp) if not NUMBER_WORDS.search(heard) else wer([w for w in ref], hyp) * 0.8
                    with wave.open(str(path)) as w:
                        secs = w.getnframes() / w.getframerate()
                    flags = []
                    if re.search(r"\bdash\b|\bhyphen\b", heard, re.I) and not re.search(r"\bdash\b", shown, re.I):
                        flags.append("DASH")
                    if len(ref) / max(secs, 0.1) * 60 > 230:
                        flags.append("RUSHED")
                    rows.append((score, ep.number, seg_id, i, who["name"], flags, shown, heard.strip(), path.name))
    rows.sort(key=lambda r: (-len(r[5]), -r[0]))
    print(f"{len(rows)} lines audited")
    for score, number, seg_id, i, name, flags, shown, heard, fname in rows[:25]:
        print(f"\nday {number} {seg_id}[{i}] {name} WER {score:.0%} {' '.join(flags)}  ({fname})")
        print(f"  script: {shown[:300]}")
        print(f"  heard:  {heard[:300]}")


if __name__ == "__main__":
    main()
