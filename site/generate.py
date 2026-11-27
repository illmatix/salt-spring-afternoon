#!/usr/bin/env python3
"""Generate the site's data from the public edition: catalog.json, feed.xml and chapters/NN.json.

    python3 site/generate.py

Audio keys carry a content hash, so a rebuilt afternoon gets a new URL (the CDN caches audio forever).
Also writes site/uploads.json ({key: local path}) for deploy.py.
"""
from __future__ import annotations

import email.utils
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "site" / "public"
EDITION = ROOT / "program" / "public"
SITE = "https://saltspring.chadpayne.ca"
EPOCH = "2026-11-27"  # day 1 aired on this date; shared with scheduler/salt-spring-radio
TIMEZONE = "America/Vancouver"
START = "13:00"
SHOW = "A Salt Spring Afternoon"
SUMMARY = ("Two hours of classical music and stories, every weekday at one in the afternoon, Pacific time. "
           "Two hosts introduce every piece with the story behind it, with guests who know the music from the inside, "
           "in the spirit of the afternoon radio that drifted over the Gulf Islands from Vancouver. "
           "The hosts and guests are speech-synthesis voices, and the guests are fictional characters; everything said "
           "about the music is checked. Recordings from Musopen (public domain) and Seattle's Soni Ventorum Wind Quintet (CC BY-SA 2.0).")


def sha8(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()[:8]


def hms(seconds: float) -> str:
    s = int(round(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def zone_offsets(name: str, years: int = 3) -> list[dict]:
    """The zone's UTC offset from now on, with any changes in the next few years: [{from, minutes}].

    Browsers carry their own time-zone data, often older than the system's (BC's November 2026 move
    to UTC-7 all year, for one), so the site schedules from these offsets instead of asking the browser.
    """
    zone, t = ZoneInfo(name), datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    minutes = lambda at: int(at.astimezone(zone).utcoffset().total_seconds() // 60)  # noqa: E731
    offsets = [{"from": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "minutes": minutes(t)}]
    for _ in range(24 * 366 * years):
        t += timedelta(hours=1)
        if minutes(t) != offsets[-1]["minutes"]:
            offsets.append({"from": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "minutes": minutes(t)})
    return offsets


def render_cast() -> None:
    """Write the guest list from cast.json into credits.html, between its cast markers."""
    cast = json.loads((ROOT / "cast.json").read_text())["guests"]
    items = "".join(f"\n        <li><b>{escape(g['name'])}</b>, {escape(g['role'])}; {escape(g['from'])}"
                    f"{' (Pacific Northwest)' if g.get('pnw') else ''}. <i>Voice: {escape(g['voice'])}.</i></li>"
                    for g in sorted(cast.values(), key=lambda g: g["name"].split()[-1]))
    page = PUBLIC / "credits.html"
    html = page.read_text()
    start, end = html.index("<!-- cast:start -->") + len("<!-- cast:start -->"), html.index("<!-- cast:end -->")
    page.write_text(html[:start] + f"\n      <ul class=\"cast\">{items}\n      </ul>\n      " + html[end:])


def main() -> None:
    entries = json.loads((EDITION / "catalog.json").read_text())
    uploads, episodes = {}, []
    for e in entries:
        mp3 = EDITION / e["file"]
        key = f"salt-spring-afternoon-{e['number']:02d}-{sha8(mp3)}.mp3"
        uploads[key] = str(mp3)
        episodes.append({"number": e["number"], "title": e["title"], "description": e["description"],
                         "duration": round(e["duration"]), "bytes": mp3.stat().st_size, "audio": f"/audio/{key}",
                         "chapters": [{"start": round(c["start"], 1), "title": c["title"]} for c in e["chapters"]]})
    catalog = {"show": SHOW, "timezone": TIMEZONE, "offsets": zone_offsets(TIMEZONE), "start": START, "epoch": EPOCH,
               "episodes": episodes}
    (PUBLIC / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n")

    chapters_dir = PUBLIC / "chapters"
    chapters_dir.mkdir(exist_ok=True)
    for ep in episodes:
        (chapters_dir / f"{ep['number']:02d}.json").write_text(json.dumps(
            {"version": "1.2.0", "chapters": [{"startTime": c["start"], "title": c["title"]} for c in ep["chapters"]]},
            indent=1, ensure_ascii=False) + "\n")

    # Serial podcast: episode order is the rotation order. Dates are staggered so apps keep that order.
    base = datetime(2026, 11, 27, 21, 0, tzinfo=timezone.utc)
    items = []
    for ep in episodes:
        pub = email.utils.format_datetime(base + timedelta(minutes=ep["number"]))
        chapter_list = "".join(f"<li>{hms(c['start'])} {escape(c['title'])}</li>" for c in ep["chapters"])
        items.append(f"""    <item>
      <title>Day {ep['number']}: {escape(ep['title'])}</title>
      <itunes:title>{escape(ep['title'])}</itunes:title>
      <itunes:episode>{ep['number']}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <guid isPermaLink="false">saltspring.chadpayne.ca/afternoon/{ep['number']:02d}</guid>
      <pubDate>{pub}</pubDate>
      <description>{escape(ep['description'])}</description>
      <content:encoded><![CDATA[<p>{escape(ep['description'])}</p><ol>{chapter_list}</ol>]]></content:encoded>
      <enclosure url="{SITE}{ep['audio']}" length="{ep['bytes']}" type="audio/mpeg"/>
      <itunes:duration>{ep['duration']}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
      <podcast:chapters url="{SITE}/chapters/{ep['number']:02d}.json" type="application/json+chapters"/>
    </item>""")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/"
     xmlns:atom="http://www.w3.org/2005/Atom" xmlns:podcast="https://podcastindex.org/namespace/1.0">
  <channel>
    <title>{SHOW}</title>
    <link>{SITE}/</link>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>en-ca</language>
    <description>{escape(SUMMARY)}</description>
    <itunes:summary>{escape(SUMMARY)}</itunes:summary>
    <itunes:author>{SHOW}</itunes:author>
    <itunes:type>serial</itunes:type>
    <itunes:image href="{SITE}/cover.jpg"/>
    <image><url>{SITE}/cover.jpg</url><title>{SHOW}</title><link>{SITE}/</link></image>
    <itunes:category text="Music"><itunes:category text="Music Commentary"/></itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <copyright>Scripts and programmes CC BY 4.0. Recordings: Musopen (public domain); Soni Ventorum Wind Quintet (CC BY-SA 2.0). Voices: Phonon 31M (Apache-2.0). Guests are fictional characters.</copyright>
{chr(10).join(items)}
  </channel>
</rss>
"""
    (PUBLIC / "feed.xml").write_text(feed)
    (ROOT / "site" / "uploads.json").write_text(json.dumps(uploads, indent=1) + "\n")
    render_cast()
    total = sum(e["bytes"] for e in episodes) / 1e6
    print(f"catalog: {len(episodes)} afternoons, {total:.0f} MB of audio; feed.xml and chapters/ written")


if __name__ == "__main__":
    main()
