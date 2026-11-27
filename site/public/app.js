// A Salt Spring Afternoon: works out what is "on the air" (weekdays from 1 p.m. Pacific, one
// afternoon per weekday in rotation) and plays it from the right moment, like a radio.

const $ = (id) => document.getElementById(id);
const player = $("player");

// British Columbia's clocks stopped changing in November 2026 (UTC-7 all year), and many browsers'
// time-zone data predate that. So the broadcast zone's UTC offsets come from catalog.json, generated
// from current tz data, and all schedule arithmetic here is plain UTC.
function offsetAt(catalog, ms) {
  let minutes = catalog.offsets[0].minutes;
  for (const o of catalog.offsets) if (Date.parse(o.from) <= ms) minutes = o.minutes;
  return minutes * 60000;
}

// A Date whose UTC fields read as the broadcast zone's wall clock at instant ms.
const wall = (catalog, ms) => new Date(ms + offsetAt(catalog, ms));

// The instant when the broadcast zone's clock reads y-m-d hh:mm.
function zonedInstant(catalog, y, m, d, hh, mm) {
  const wanted = Date.UTC(y, m - 1, d, hh, mm);
  return wanted - offsetAt(catalog, wanted - offsetAt(catalog, wanted));
}

const DAY = 86400000;
const isWeekday = (utcMidnight) => { const wd = new Date(utcMidnight).getUTCDay(); return wd >= 1 && wd <= 5; };

// Weekdays d with epoch <= d < date (dates as UTC midnights); matches the home scheduler.
function weekdaysBetween(epoch, date) {
  let count = 0;
  for (let t = epoch; t < date; t += DAY) if (isWeekday(t)) count++;
  return count;
}

function episodeFor(catalog, utcMidnight) {
  const [ey, em, ed] = catalog.epoch.split("-").map(Number);
  const n = weekdaysBetween(Date.UTC(ey, em - 1, ed), utcMidnight);
  return catalog.episodes[((n % catalog.episodes.length) + catalog.episodes.length) % catalog.episodes.length];
}

function schedule(catalog, now = Date.now()) {
  const [startH, startM] = catalog.start.split(":").map(Number);
  const today = wall(catalog, now);
  let day = Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), today.getUTCDate());
  if (isWeekday(day)) {
    const ep = episodeFor(catalog, day);
    const start = zonedInstant(catalog, today.getUTCFullYear(), today.getUTCMonth() + 1, today.getUTCDate(), startH, startM);
    if (now >= start && now < start + ep.duration * 1000) return { live: true, episode: ep, start };
    if (now < start) return { live: false, episode: ep, start };
  }
  do { day += DAY; } while (!isWeekday(day));
  const dt = new Date(day);
  const start = zonedInstant(catalog, dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate(), startH, startM);
  return { live: false, episode: episodeFor(catalog, day), start };
}

const clock = (catalog, ms) => new Intl.DateTimeFormat(undefined, { timeZone: "UTC", hour: "numeric", minute: "2-digit" }).format(wall(catalog, ms));
const dayName = (catalog, ms) => new Intl.DateTimeFormat(undefined, { timeZone: "UTC", weekday: "long" }).format(wall(catalog, ms));
const sameDay = (a, b) => a.toISOString().slice(0, 10) === b.toISOString().slice(0, 10);

// Relative times need no time-zone data at all, so every listener's device gets them right.
function fromNow(ms) {
  const minutes = Math.round((ms - Date.now()) / 60000);
  if (minutes < 1) return "any moment now";
  if (minutes < 60) return `in ${minutes} minute${minutes === 1 ? "" : "s"}`;
  const hours = Math.round(minutes / 60);
  if (hours < 36) return `in about ${hours} hour${hours === 1 ? "" : "s"}`;
  return `in ${Math.round(hours / 24)} days`;
}
const mmss = (s) => `${Math.floor(s / 3600)}:${String(Math.floor((s % 3600) / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

let current = null; // { episode }
let guideKey = null; // the guide is rebuilt only when what's on changes, so open lists stay open

// Playback starts inside the listener's click (browsers, iPhones especially, only allow sound from a
// gesture); the seek waits for the file's length. A live position is worked out at seek time, so a
// slow connection still joins the broadcast where it is.
function load(episode, liveStart = 0) {
  current = { episode };
  const src = new URL(episode.audio, location.href).href;
  if (player.src !== src) player.src = src;
  const seek = () => { player.currentTime = liveStart ? (Date.now() - liveStart) / 1000 : 0; };
  if (player.readyState >= 1) seek();
  else player.addEventListener("loadedmetadata", seek, { once: true });
  player.play().catch(() => {});
}

player.addEventListener("timeupdate", () => {
  if (!current) return;
  const chapters = current.episode.chapters;
  let now = chapters[0];
  for (const ch of chapters) if (ch.start <= player.currentTime) now = ch;
  $("now-playing").textContent = `Day ${current.episode.number}, ${current.episode.title}: ${now.title}`;
});

function render(catalog) {
  const s = schedule(catalog);
  const ep = s.episode;
  $("lamp").classList.toggle("live", s.live);
  if (s.live) {
    $("onair-title").textContent = `On the air: ${ep.title}`;
    $("onair-detail").textContent = `Day ${ep.number} began at ${clock(catalog, s.start)} Pacific and runs about two hours. Tune in to join wherever it is now.`;
    $("tune").hidden = false;
  } else {
    const today = sameDay(wall(catalog, Date.now()), wall(catalog, s.start));
    const when = `${today ? "today" : dayName(catalog, s.start)} at ${clock(catalog, s.start)} Pacific, ${fromNow(s.start)}`;
    $("onair-title").textContent = `Next on the air: ${ep.title}`;
    $("onair-detail").textContent = `Day ${ep.number} airs ${when}. ${ep.description}`;
    $("tune").hidden = true;
  }
  $("from-start").hidden = false;
  $("tune").onclick = () => { const live = schedule(catalog); if (live.live) load(live.episode, live.start); };
  $("from-start").onclick = () => load(ep, 0);
  if (guideKey === `${ep.number}:${s.live}`) return;
  guideKey = `${ep.number}:${s.live}`;

  const guide = $("guide");
  guide.replaceChildren(...catalog.episodes.map((e) => {
    const li = document.createElement("li");
    const badge = e.number === ep.number ? `<span class="badge">${s.live ? "On now" : "Next"}</span>` : "";
    li.innerHTML = `
      <h3>Day ${e.number}: ${e.title}${badge}</h3>
      <p class="meta">${Math.round(e.duration / 60)} minutes · ${e.chapters.length} chapters</p>
      <p>${e.description}</p>
      <div class="actions">
        <button class="secondary small" type="button">Play from the beginning</button>
        <a href="${e.audio}" download>Download MP3</a>
      </div>
      <details><summary>What's playing</summary><ol class="chapters">${e.chapters
        .map((c) => `<li><time>${mmss(c.start)}</time>${c.title}</li>`).join("")}</ol></details>`;
    li.querySelector("button").onclick = () => { load(e, 0); window.scrollTo({ top: 0, behavior: "smooth" }); };
    return li;
  }));
}

async function main() {
  const catalog = await (await fetch("/catalog.json", { cache: "no-cache" })).json();
  render(catalog);
  setInterval(() => render(catalog), 30000);
  $("copy-feed").onclick = async () => {
    await navigator.clipboard.writeText($("feed-url").textContent);
    $("copy-feed").textContent = "Copied";
  };
}

main().catch(() => { $("onair-title").textContent = "The station is off the air for a moment. Please try again shortly."; });
