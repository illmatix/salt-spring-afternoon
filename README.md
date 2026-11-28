# A Salt Spring Afternoon

Two hours of classical radio for a weekday afternoon. There are two hosts, a story behind every piece,
guests who know the music from the inside, and the kettle on. It's a tribute to the afternoon radio
that drifted over the Gulf Islands from Vancouver: Bob Kerr's *Off the Record* and Jurgen Gothe's
*DiscDrive*, on CBC Stereo.

**Listen:** <https://saltspring.chadpayne.ca> airs weekdays at 1 p.m. Pacific, or you can play any
afternoon from the start. There's also a podcast feed at <https://saltspring.chadpayne.ca/feed.xml>.

This is an independent tribute. It is not affiliated with or endorsed by CBC/Radio-Canada.

## The afternoons

| Day | Title | First hour's featured work |
|---|---|---|
| 1 | Music Written on Holiday | Brahms, Symphony No. 2 |
| 2 | Grand Tours | Mendelssohn, "Scottish" Symphony |
| 3 | Heroes | Beethoven, "Eroica" Symphony |
| 4 | Autumn Light | Brahms, Symphony No. 4 |
| 5 | Slavic Winter | Tchaikovsky, "Pathétique" Symphony |
| 6 | Friends and Letters | Brahms, Symphony No. 3 |

Each afternoon has two hours. In the first, a warm, dry host builds the hour around one major work.
In the second, a wittier host plays shorter pieces. Each host introduces every piece with the story
behind it.

**Guests.** Each afternoon has two or three conversations with guest experts. The guests come from a
recurring cast of fourteen, listed in `cast.json`: a violist from Lyon, a Brahms scholar from Hamburg, a
Mallorcan pianist, a youth-orchestra conductor from Mexico City, a Sao Paulo musicologist, a London
programme-note writer, a Seattle cellist, a retired violinist on Salt Spring Island, and others. They
are **fictional characters**, voiced by speech synthesis. Their names were checked so they don't match
real musicians or scholars, and listeners are told so at the top of each hour. What they say about the
music is fact-checked like everything else on air.

**The Pacific Northwest.** Every afternoon has a regional thread:
- a guest based in the region;
- a story, such as John Cage's prepared piano at Seattle's Cornish School, Ernest Bloch at Agate Beach,
  the CBC Vancouver Orchestra, or the Vancouver Symphony's founding;
- a recording by Seattle's **Soni Ventorum Wind Quintet**, for many years the resident wind quintet at the
  University of Washington, from its archive on Wikimedia Commons (CC BY-SA 2.0).

Two archive threads run alongside it:
- **Days 2, 3, 4 and 6** each play a 1918 Edison record by the **Cherniavsky Trio**: the brothers Leo,
  Jan and Mischel Cherniavsky, whose pianist Jan made his home in Vancouver.
- **Day 5** plays Theo Karle, the Washington-raised tenor, on a 1916 Victor record.

Both are public domain. `restore.py` cleans the acoustic-era records for broadcast.

**Fact-checking.** Every script was checked by an independent fact-checker.
`episodes/*/factcheck.md` gives a verdict and a source for every claim, plus any corrections made, and
`sources.md` keeps the writers' own sources.

## How it's made

- **Music:**
  - Public-domain recordings from [Musopen](https://musopen.org), via the Internet Archive.
  - The Soni Ventorum Wind Quintet, from Wikimedia Commons (CC BY-SA 2.0).
  - One 1916 Victor record, from the Library of Congress National Jukebox.

  `sources/manifest.json` lists every file and its licence.
- **Voices:** the open [Phonon 31M](https://huggingface.co/gradium/phonon-31m-en) speech model and its
  [voice catalogue](https://huggingface.co/gradium/phonon-voices) (Apache-2.0), run locally through
  the `ptts` runtime (`tts.py`). The hosts are Preston and Hugh. Each guest's voice is set in
  `cast.json`. `config.json` respells the few names the voices mispronounce.
- **`episodes/NN-slug/script.json`:** each afternoon's running order and its spoken segments. A
  segment is either one host speaking, or a conversation (`turns`) between a host and a guest.
- **`build.py`:** synthesizes the voices and levels everything to broadcast loudness: music at
  −20 LUFS, voice at −19 LUFS. It then writes one MP3 per afternoon, with chapters.
- **`qa.py`:** checks each finished afternoon. It measures loudness and dead air, then transcribes the
  audio to confirm that listeners hear the disclosure about the guests each hour, and that the guests'
  names come through clearly.
- **Editions:**
  - `public` opens with Haydn's "Lark".
  - `home` opens with Antal Doráti's 1958 recording of Respighi's Bergamasca, the record *Off the
    Record* opened with. That recording is public domain in Canada only, so the home edition is for
    private listening in Canada.

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
python3 fetch_sources.py          # download the recordings (about 1.4 GB)
python3 build.py --edition=public # or: build.py 3 --edition=home
.venv/bin/python qa.py            # optional checks (also needs: .venv/bin/pip install faster-whisper)
```

## Home radio

`scheduler/salt-spring-radio` plays the day's afternoon in Rhythmbox when a systemd user timer fires,
weekdays at 1 p.m. It follows the same rotation as the website.
- **Calls:** if an app is using the microphone, it waits for the call to end. If a call starts
  mid-programme, it pauses, then resumes when the call ends.
- **Other audio:** it never interrupts something already playing.

```
ln -s "$PWD/scheduler/salt-spring-radio" ~/.local/bin/
cp scheduler/salt-spring-radio.{service,timer} ~/.config/systemd/user/
systemctl --user enable --now salt-spring-radio.timer
salt-spring-radio status
```

## Website

`site/` is a Cloudflare Worker with static assets.
- **Audio:** the programmes are published as downloads on this repository's
  [`audio` release](https://github.com/illmatix/salt-spring-afternoon/releases/tag/audio). The Worker
  streams them at `saltspring.chadpayne.ca/audio/…` with byte ranges and the right content type. If an
  R2 bucket is bound as `AUDIO`, it serves from R2 instead, and the links stay the same.
- **The live player:** `app.js` works out what's "on the air", from 1 p.m. Pacific on weekdays, and
  joins the programme at the right moment. British Columbia stopped changing its clocks in November
  2026, and many browsers' time-zone data predate that. So `generate.py` writes Vancouver's UTC offsets
  into the catalogue from current tz data, and the page does plain UTC arithmetic.
- **Photographs:** the home page shows the south end of Salt Spring Island, around Fulford Harbour and Beaver
  Point Road. The photos come from Wikimedia Commons: Michal Klajban (CC BY-SA 4.0) and Flata (CC0). `site/make_photos.py`
  fetches, crops and sizes them, and records the credits in `site/public/img/credits.json`.
- **Publishing:** `site/deploy.py` regenerates the catalogue, the podcast feed and the chapter files,
  uploads any new audio, deploys, and then checks the live site. `site/serve_local.py` serves the
  site locally for testing.

## Licences

- Code: MIT (`LICENSE`).
- Scripts and finished programmes: CC BY 4.0, except the Soni Ventorum recordings inside them, which
  stay under CC BY-SA 2.0.
- Recordings:
  - Musopen: Public Domain Mark 1.0 / CC0.
  - Soni Ventorum Wind Quintet: CC BY-SA 2.0.
  - Theo Karle (Victor, 1916): Public Domain Mark 1.0.
  - The Cherniavsky Trio (Edison, 1918): public domain; arranger of the trio versions not identified.
- Site photographs (`site/public/img`): CC BY-SA 4.0 (Michal Klajban, cropped and resized) and CC0 (Flata).
- Speech model and voices: Apache-2.0.
