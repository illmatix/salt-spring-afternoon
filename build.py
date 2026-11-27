#!/usr/bin/env python3
"""Build "A Salt Spring Afternoon" episodes: two hosted hours of classical radio each.

    python3 build.py [EPISODE ...] [--edition home|public|all] [--only-tts]

EPISODE is a number (1, 2, ...); default is every episode. Layout beside this file:
  config.json                     the hosts' voices, and each edition's theme recording
  episodes/NN-slug/script.json    host segments and the running order ("plan")
  sources/*.mp3 + analysis.json   recordings, with their loudness and credits
Output: program/<edition>/NN - Title.mp3 (with chapters), a tracklist beside it, and catalog.json.

Plan entries:
  {"open": "A0"}                          theme alone, then dipped under this segment
  {"say": "A1", "chapter": "..."}         a host segment (chapter optional)
  {"play": "file.mp3", "title": "..."}    one piece; its chapter starts at the host's introduction
  {"work": ["a.mp3", ...], "titles": [...]}  movements of one work, levelled together
  {"pause": 4}                            extra silence, in seconds
  {"close": "B6"}                         the farewell over the theme, which then rises to its end
A segment may carry "text_public": the public edition reads that instead of "text".
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "sources"
WORK = Path("/tmp/salt-spring-work")
OMP = Path.home() / ".bun/bin/omp"

MUSIC_LUFS = -20.0
VOICE_LUFS = -19.0
MAX_BOOST_DB = 10.0
RATE = 44100
GAP = {("voice", "music"): 1.2, ("music", "voice"): 2.0, ("voice", "voice"): 0.8, ("music", "music"): 3.0}
MOVEMENT_GAP = 4.0

config = json.loads((ROOT / "config.json").read_text())
analysis = json.loads((ROOT / "analysis.json").read_text())


def run(*args: str) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{args[0]} failed ({result.returncode}): {result.stderr[-1500:]}")
    return result.stderr


def duration(path: Path) -> float:
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    found = re.search(r"Duration: (\d+):(\d+):([\d.]+)", probe)
    if not found:
        raise RuntimeError(f"no duration for {path}")
    return int(found[1]) * 3600 + int(found[2]) * 60 + float(found[3])


def measure_lufs(path: Path) -> float:
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def wav(path: Path) -> list[str]:
    return [f"aresample={RATE},aformat=sample_fmts=s16:channel_layouts=stereo", str(path)]


class Episode:
    def __init__(self, folder: Path):
        self.folder = folder
        self.script = json.loads((folder / "script.json").read_text())
        self.number = int(self.script["number"])
        self.segments = {s["id"]: s for s in self.script["segments"]}
        self.voice_dir = ROOT / "voice" / f"{self.number:02d}"
        self.work = WORK / f"{self.number:02d}"

    def text(self, seg_id: str, edition: str) -> str:
        seg = self.segments[seg_id]
        return seg.get(f"text_{edition}", seg["text"])

    def tts(self, seg_id: str, edition: str) -> Path:
        """Synthesize one host segment, cached by voice, speed and text."""
        host = config["hosts"][self.segments[seg_id]["host"]]
        text = self.text(seg_id, edition)
        key = hashlib.sha1(f"{host['voice']}|{host['speed']}|{text}".encode()).hexdigest()[:12]
        raw = self.voice_dir / f"{seg_id}-{key}.wav"
        if not raw.exists():
            self.voice_dir.mkdir(parents=True, exist_ok=True)
            self.work.mkdir(parents=True, exist_ok=True)
            text_file = self.work / f"{seg_id}-{key}.txt"
            text_file.write_text(text)
            run(str(OMP), "say", "--file", str(text_file), "--voice", host["voice"], "--speed", str(host["speed"]), "--out", str(raw))
        return raw

    def voice_part(self, seg_id: str, edition: str) -> Path:
        """A host segment as 44.1 kHz stereo, gently shaped and levelled to VOICE_LUFS."""
        raw = self.tts(seg_id, edition)
        out = self.work / f"voice-{raw.stem}.wav"
        if out.exists():
            return out
        shaped = self.work / f"voice-{raw.stem}-shaped.wav"
        run("ffmpeg", "-y", "-hide_banner", "-i", str(raw), "-af",
            "highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=15:release=250," + wav(shaped)[0], wav(shaped)[1])
        gain = VOICE_LUFS - measure_lufs(shaped)
        run("ffmpeg", "-y", "-hide_banner", "-i", str(shaped), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:level=disabled", str(out))
        shaped.unlink()
        return out


def music_gain(names: list[str]) -> float:
    """One static gain for a work, so its movements keep their relative levels."""
    total = sum(analysis[n]["secs"] for n in names)
    energy = sum(analysis[n]["secs"] * 10 ** (analysis[n]["I"] / 10) for n in names) / total
    return min(MUSIC_LUFS - 10 * math.log10(energy), MAX_BOOST_DB)


def music_part(name: str, gain_db: float, trim: tuple[float, float] | None = None, fade_out: float = 0.0) -> Path:
    """Decode, trim silent lead-in and tail (keeping a breath), apply gain, guard peaks. Cached."""
    tag = f"{gain_db:+.2f}" + (f"-{trim[0]:.1f}-{trim[1]:.1f}-f{fade_out:.0f}" if trim else "")
    out = WORK / f"music-{Path(name).stem}-{tag}.wav"
    if out.exists():
        return out
    WORK.mkdir(parents=True, exist_ok=True)
    cut = ["-ss", str(trim[0]), "-to", str(trim[1])] if trim else []
    edge = "silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.4"
    fade = f",afade=t=out:st={trim[1] - trim[0] - fade_out:.2f}:d={fade_out}" if trim and fade_out else ""
    head = f"{edge},areverse,{edge},areverse" if not fade else edge
    run("ffmpeg", "-y", "-hide_banner", *cut, "-i", str(SRC / name), "-af",
        f"{head}{fade},volume={gain_db:.2f}dB,alimiter=limit=0.89:level=disabled," + wav(out)[0], wav(out)[1])
    return out


def theme_clip(edition: str) -> Path:
    theme = config["editions"][edition]["theme"]
    name = theme["file"]
    return music_part(name, MUSIC_LUFS - analysis[name]["I"], (theme["start"], theme["end"]), theme.get("fade_out", 0.0))


def silence(seconds: float) -> Path:
    out = WORK / f"silence-{seconds:.2f}.wav"
    if not out.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        run("ffmpeg", "-y", "-hide_banner", "-f", "lavfi", "-i", f"anullsrc=r={RATE}:cl=stereo", "-t", f"{seconds}",
            "-c:a", "pcm_s16le", str(out))
    return out


def opening(work: Path, theme: Path, voice: Path) -> Path:
    """Theme alone, then dipped under the host, then gone shortly after the last word."""
    solo, dip = 38.0, 3.0
    start = solo + dip
    end = start + duration(voice) + 2.5
    out = work / f"part-opening-{voice.stem}-{theme.stem}.wav"
    bed = (f"[0]atrim=0:{end + 4:.2f},volume='if(lt(t,{solo}),1,if(lt(t,{solo + dip}),1-0.8*(t-{solo})/{dip},0.2))':eval=frame,"
           f"afade=t=out:st={end:.2f}:d=4[bed]")
    run("ffmpeg", "-y", "-hide_banner", "-i", str(theme), "-i", str(voice), "-filter_complex",
        f"{bed};[1]adelay={int(start * 1000)}|{int(start * 1000)}[v];[bed][v]amix=inputs=2:duration=first:normalize=0[out]",
        "-map", "[out]", "-c:a", "pcm_s16le", str(out))
    return out


def closing(work: Path, theme: Path, voice: Path) -> Path:
    """The theme's final stretch under the farewell, then up full to its end."""
    v = duration(voice)
    bed_len = 1.5 + v + 2.0 + 32.0
    offset = max(0.0, duration(theme) - bed_len)
    rise = 1.5 + v + 0.5
    out = work / f"part-closing-{voice.stem}-{theme.stem}.wav"
    bed = (f"[0]atrim=start={offset:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=2,"
           f"volume='if(lt(t,{rise}),0.2,if(lt(t,{rise + 4}),0.2+0.8*(t-{rise})/4,1))':eval=frame[bed]")
    run("ffmpeg", "-y", "-hide_banner", "-i", str(theme), "-i", str(voice), "-filter_complex",
        f"{bed};[1]adelay=1500|1500[v];[bed][v]amix=inputs=2:duration=first:normalize=0[out]",
        "-map", "[out]", "-c:a", "pcm_s16le", str(out))
    return out


def assemble(ep: Episode, edition: str) -> dict:
    ep.work.mkdir(parents=True, exist_ok=True)
    theme = theme_clip(edition)
    parts: list[tuple[Path, str | None, str]] = []  # (file, chapter title, kind)
    last = None

    def add(path: Path, kind: str, title: str | None = None) -> None:
        nonlocal last
        if last and (last, kind) in GAP:
            parts.append((silence(GAP[(last, kind)]), None, "gap"))
        parts.append((path, title, kind))
        last = kind

    for item in ep.script["plan"]:
        if "open" in item:
            add(opening(ep.work, theme, ep.voice_part(item["open"], edition)), "voice", item.get("chapter", "Good afternoon"))
        elif "say" in item:
            add(ep.voice_part(item["say"], edition), "voice", item.get("chapter"))
        elif "play" in item:
            add(music_part(item["play"], music_gain([item["play"]])), "music", item["title"])
        elif "work" in item:
            gain = music_gain(item["work"])
            for i, (name, title) in enumerate(zip(item["work"], item["titles"], strict=True)):
                if i:
                    parts.append((silence(item.get("gap", MOVEMENT_GAP)), None, "gap"))
                    parts.append((music_part(name, gain), title, "music"))
                else:
                    add(music_part(name, gain), "music", title)
        elif "pause" in item:
            parts.append((silence(float(item["pause"])), None, "gap"))
        elif "close" in item:
            add(closing(ep.work, theme, ep.voice_part(item["close"], edition)), "voice", item.get("chapter", "Farewell"))
        else:
            raise ValueError(f"episode {ep.number}: unknown plan entry {item}")

    # A piece's chapter starts at the host's introduction to it, so skipping ahead keeps the story.
    chapters, t, intro_start = [], 0.0, None
    for path, title, kind in parts:
        if title:
            chapters.append({"start": round(intro_start if intro_start is not None and kind == "music" else t, 2), "title": title})
            intro_start = None
        elif kind == "voice" and intro_start is None:
            intro_start = t
        t += duration(path)
    total = round(t, 2)

    out_dir = ROOT / "program" / edition
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{ep.number:02d} - {ep.script['title']}"
    meta = ep.work / f"chapters-{edition}.ffmeta"
    lines = [";FFMETADATA1", f"title=A Salt Spring Afternoon · {ep.script['title']}", "artist=A Salt Spring Afternoon",
             "album=A Salt Spring Afternoon", f"track={ep.number}", "genre=Classical", f"comment={ep.script.get('description', '')}"]
    for i, ch in enumerate(chapters):
        end = chapters[i + 1]["start"] if i + 1 < len(chapters) else total
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(ch['start'] * 1000)}", f"END={int(end * 1000)}", f"title={ch['title']}"]
    meta.write_text("\n".join(lines) + "\n")
    concat = ep.work / f"concat-{edition}.txt"
    concat.write_text("".join(f"file '{p}'\n" for p, _, _ in parts))
    mp3 = out_dir / f"{stem}.mp3"
    run("ffmpeg", "-y", "-hide_banner", "-f", "concat", "-safe", "0", "-i", str(concat), "-i", str(meta),
        "-map_metadata", "1", "-map_chapters", "1", "-c:a", "libmp3lame", "-b:a", "192k", "-id3v2_version", "3", str(mp3))
    listing = [f"A Salt Spring Afternoon · {ep.script['title']} ({int(total // 3600)} h {int(total % 3600 // 60)} min)", ""]
    listing += [f"{int(c['start'] // 3600)}:{int(c['start'] % 3600 // 60):02d}:{int(c['start'] % 60):02d}  {c['title']}" for c in chapters]
    (out_dir / f"{stem}.txt").write_text("\n".join(listing) + "\n")
    return {"number": ep.number, "slug": ep.folder.name, "title": ep.script["title"], "description": ep.script.get("description", ""),
            "file": mp3.name, "bytes": mp3.stat().st_size, "duration": total, "chapters": chapters}


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    edition_arg = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--edition=")), "all")
    editions = list(config["editions"]) if edition_arg == "all" else [edition_arg]
    folders = sorted((ROOT / "episodes").glob("[0-9][0-9]-*"))
    episodes = [Episode(f) for f in folders if not args or int(f.name[:2]) in {int(a) for a in args}]

    for ep in episodes:
        for seg_id in ep.segments:
            for edition in editions:
                ep.tts(seg_id, edition)
        print(f"episode {ep.number}: voices ready", flush=True)
    if "--only-tts" in sys.argv:
        return

    for edition in editions:
        catalog_path = ROOT / "program" / edition / "catalog.json"
        catalog = {e["number"]: e for e in json.loads(catalog_path.read_text())} if catalog_path.exists() else {}
        for ep in episodes:
            entry = assemble(ep, edition)
            catalog[ep.number] = entry
            print(f"{edition}: {entry['file']} ({entry['duration'] / 60:.0f} min, {entry['bytes'] / 1e6:.0f} MB, {len(entry['chapters'])} chapters)",
                  flush=True)
        catalog_path.write_text(json.dumps([catalog[n] for n in sorted(catalog)], indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
