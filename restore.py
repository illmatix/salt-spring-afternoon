#!/usr/bin/env python3
"""Restore acoustic-era records (1910s 78s and Edison discs) for broadcast, and register them for build.py.

    python3 restore.py

For each entry in RECORDS: sum to mono (these discs are mono), remove clicks, keep 70 Hz to 6.5 kHz
(what an acoustic recording holds; above it is mostly surface hiss), reduce the remaining hiss gently,
then bring the level to MUSIC_LUFS with a peak limiter that only touches leftover clicks.
Writes sources/<name>.flac and updates analysis.json and sources/manifest.json.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "sources"
TARGET_LUFS = -20.0
CHAIN = "pan=mono|c0=0.5*c0+0.5*c1,adeclick=w=40:o=75:t=3,highpass=f=70,lowpass=f=6500,afftdn=nr=8:nf=-50:tn=1"
NOTE = "Restored for broadcast: mono, clicks removed, band-limited to 70 Hz to 6.5 kHz, light hiss reduction, levelled."
CHERNIAVSKY = ("The Cherniavsky Trio: Leo (violin), Jan (piano) and Mischel (cello) Cherniavsky. Edison Diamond Disc, "
               "recorded 1918 (public domain in Canada and the US). Arranger of the trio version not identified.")

RECORDS = {
    "e2-cherniavsky-spring-song-1918": {
        "url": "https://archive.org/download/edison-80429_01_6130/cusb_ed_80429_01_6130_0c.mp3",
        "item": "https://archive.org/details/edison-80429_01_6130",
        "title": "Mendelssohn: Spring Song, Op. 62 No. 6 (arr. for piano trio)", "disc": "Edison 80429, matrix 6130"},
    "e3-cherniavsky-anitra-brook-1918": {
        "url": "https://archive.org/download/edison-80429_01_6128/cusb_ed_80429_01_6128_0a.mp3",
        "item": "https://archive.org/details/edison-80429_01_6128",
        "title": "Grieg: Anitra's Dance; Boisdeffre: At the Brook, Op. 52 (arr. for piano trio)", "disc": "Edison 80429, matrix 6128"},
    "e4-cherniavsky-barcarolle-1918": {
        "url": "https://archive.org/download/78_barcarolle-the-tales-of-hoffman_leo-jan-and-mischel-cherniavsky-offenbach_gbia0191882b/"
               "Barcarolle%20-%20The%20Tales%20%20-%20Leo%2C%20Jan%20and%20Mischel%20CHERNIAVSKY.mp3",
        "item": "https://archive.org/details/78_barcarolle-the-tales-of-hoffman_leo-jan-and-mischel-cherniavsky-offenbach_gbia0191882b",
        "title": "Offenbach: Barcarolle, from The Tales of Hoffmann (arr. for piano trio)", "disc": "Edison 80428, matrix 6129"},
    "e6-cherniavsky-thome-andante-1918": {
        "url": "https://archive.org/download/78_andante-religioso_leo-cherniavsky-jan-cherniavsky-mischel-cherniavsky-francis-thome_gbia0191882a/"
               "Andante%20Religioso%20-%20Leo%20CHERNIAVSKY%20-%20Jan%20CHERNIAVSKY.mp3",
        "item": "https://archive.org/details/78_andante-religioso_leo-cherniavsky-jan-cherniavsky-mischel-cherniavsky-francis-thome_gbia0191882a",
        "title": "Thome: Andante religioso, Op. 70 (arr. for piano trio)", "disc": "Edison 80428, matrix 6127"},
}


def loudness(path: Path) -> dict:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    grab = lambda pattern: float(re.findall(pattern, log)[-1])  # noqa: E731
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log).groups()
    return {"I": grab(r"I:\s+(-?[\d.]+) LUFS"), "LRA": grab(r"LRA:\s+([\d.]+) LU"), "TP": grab(r"Peak:\s+(-?[\d.]+) dBFS"),
            "secs": int(h) * 3600 + int(m) * 60 + float(s)}


def main() -> None:
    analysis = json.loads((ROOT / "analysis.json").read_text())
    manifest = json.loads((SRC / "manifest.json").read_text())
    for stem, rec in RECORDS.items():
        raw, out, cleaned = SRC / f"{stem}.mp3", SRC / f"{stem}.flac", SRC / f"{stem}.cleaned.flac"
        if not raw.exists():
            subprocess.run(["curl", "-sL", "-o", str(raw), rec["url"]], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", CHAIN, "-ar", "44100", "-c:a", "flac", str(cleaned)], check=True)
        gain = TARGET_LUFS - loudness(cleaned)["I"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cleaned), "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=1:release=50:level=disabled",
                        "-ar", "44100", "-c:a", "flac", str(out)], check=True)
        cleaned.unlink()
        level = loudness(out)
        secs = level["secs"]
        analysis[out.name] = {"secs": round(secs, 1), "I": level["I"], "LRA": level["LRA"], "TP": level["TP"],
                              "tags": {"title": rec["title"], "artist": "The Cherniavsky Trio",
                                       "comment": f"{rec['disc']}, 1918. {rec['item']}. {NOTE}"}}
        manifest[out.name] = {"item": rec["item"], "file": raw.name, "url": rec["url"],
                              "license": f"Public domain (published 1918 to 1920). {CHERNIAVSKY} {NOTE}"}
        print(f"{out.name:<42} {secs / 60:4.1f} min, gain +{gain:4.1f} dB -> {level['I']} LUFS, peak {level['TP']} dBFS, LRA {level['LRA']}")
    (ROOT / "analysis.json").write_text(json.dumps(analysis, indent=1, ensure_ascii=False))
    (SRC / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
