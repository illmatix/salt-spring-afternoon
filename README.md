# A Salt Spring Afternoon

Two hours of classical radio for a weekday afternoon. There are two hosts, a story behind every piece,
and the kettle on. It's a tribute to the afternoon radio that drifted over the Gulf Islands from
Vancouver: Bob Kerr's *Off the Record* and Jurgen Gothe's *DiscDrive*, on CBC Stereo.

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
behind it. Every story was then checked by an independent fact-checker. Each afternoon's
`episodes/*/factcheck.md` gives a verdict and a source for every claim, plus any corrections made.
Days 2 to 6 also keep the writers' own `sources.md`.

## How it's made

- **Music:** public-domain recordings from [Musopen](https://musopen.org), via the Internet Archive.
  `sources/manifest.json` lists every file and its licence. The hosts' voices come from the open
  [Phonon 31M](https://huggingface.co/gradium/phonon-31m-en) speech model (Apache-2.0), run locally
  through `omp say`.
- **`episodes/NN-slug/script.json`:** the host segments and each afternoon's running order.
- **`build.py`:** synthesizes the voices and levels everything to broadcast loudness: music at
  −20 LUFS, voice at −19 LUFS. It then writes one MP3 per afternoon, with chapters.
- **Editions:**
  - `public` opens with Haydn's "Lark".
  - `home` opens with Antal Doráti's 1958 recording of Respighi's Bergamasca, the record *Off the
    Record* opened with. That recording is public domain in Canada only, so the home edition is for
    private listening in Canada.

```
python3 fetch_sources.py          # download the recordings (about 1.4 GB)
python3 build.py --edition=public # or: build.py 3 --edition=home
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
- **Publishing:** `site/deploy.py` regenerates the catalogue, the podcast feed and the chapter files,
  uploads any new audio, deploys, and then checks the live site. `site/serve_local.py` serves the
  site locally for testing.

## Licences

- Code: MIT (`LICENSE`).
- Scripts and finished programmes: CC BY 4.0.
- Recordings: Public Domain Mark 1.0 / CC0 (Musopen).
- Speech model: Apache-2.0.
