#!/usr/bin/env python3
"""Synthesize a batch of lines with Phonon (run with the project's .venv, which has ptts).

    .venv/bin/python tts.py jobs.json

jobs.json: {"model": "hf://gradium/phonon-31m-en", "quant": "q8",
            "jobs": [{"voice": "Preston", "pace": 0.0, "seed": 7, "text": "...", "out": "/path/line.wav"}, ...]}
The model loads once. Each line is written to a temporary file and renamed, so an interrupted run
never leaves a half-written WAV in the cache.
"""
import json
import os
import sys

import ptts


def main() -> None:
    batch = json.load(open(sys.argv[1]))
    tts = ptts.TTS(batch["model"], lang="en", quant=batch.get("quant", "q8"))
    for i, job in enumerate(batch["jobs"], 1):
        tts.set_conditions({"duration_delta": float(job.get("pace", 0.0))})
        tmp = job["out"] + ".tmp.wav"
        tts.save(tmp, job["text"], voice=job["voice"], seed=int(job.get("seed", 7)))
        os.replace(tmp, job["out"])
        print(f"  [{i}/{len(batch['jobs'])}] {job['voice']}: {job['text'][:60]}", flush=True)


if __name__ == "__main__":
    main()
