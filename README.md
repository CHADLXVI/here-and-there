# Here and There

Live time and weather in two places at once — built to keep track of what time it is, what it's like, and when you can actually reach someone you care about. Built by Chad.

**→ [chadlxvi.github.io/here-and-there](https://chadlxvi.github.io/here-and-there/)**

## New Offline version.
-no wether

## Logan Hill, Paris and Walla Walla tabs

Two more tabs at the top open a garden-weather dashboard for each location, from the same page (`outpost/index.html`):

- **Logan Hill** — [`/outpost/`](https://chadlxvi.github.io/here-and-there/outpost/): Chehalis, WA, Weather Underground station KWACHEHA29.
- **Paris** — [`/outpost/?loc=paris`](https://chadlxvi.github.io/here-and-there/outpost/?loc=paris): central Paris, Weather Underground station IPARIS18204.
- **Walla Walla** — [`/outpost/?loc=walla`](https://chadlxvi.github.io/here-and-there/outpost/?loc=walla): Walla Walla, WA, Weather Underground station KWAWALLA17 (Triple Creek).

Each shows live station readings, a plant-level frost forecast, a 10-day outlook, sunrise and sunset, freeze dates since 1991 and snowfall history, all in that location's own local time. The Weather Underground API key is entered once in Settings and kept only in the browser, never in this repo; the station, frost offset and position are set per location.

## Seahawks tab

A fifth tab ([`/seahawks/`](https://chadlxvi.github.io/here-and-there/seahawks/)) tracks the Seattle Seahawks:

- **During a game** — score, clock, timeouts and win chance, and a drawn field in the home team's colors with the ball spot, line of scrimmage, first-down line and the current drive, plus the last play, team stats, leaders and scoring plays.
- **Between games** — a countdown to the next kickoff, every result so far, and the playoff picture: ESPN's playoff odds, the conference race, and plain win-loss scenarios (which ignore tiebreakers).

Data comes from ESPN's public JSON feeds, which are unofficial and may change. The headline playoff chance is an average of several sources: a scheduled GitHub Action (`.github/workflows/playoff-odds.yml`, running `tools/playoff_odds.py`) reads them every three hours and saves `playoff-odds.json` to the `data` branch, which the page loads. It writes to `data`, not `main`, so the build number keeps counting real edits only. During a game the page updates itself every 5 seconds while it is open, and the game clock counts down between updates (an estimate, re-synced on every update). The wall-panel copy sets `AUTO = false` and loads only when opened or when Refresh is tapped. It is written in ES5 with no CSS grid so the same file also runs on an iOS 9 iPad.

## Solar tab

A sixth tab ([`/solar/`](https://chadlxvi.github.io/here-and-there/solar/)) covers the sun for a ZIP code or city: sunrise, sunset and the sun's path, a UV index estimate with time to burn, and a deep dive (clearness by month, analemma, equation of time). Solar System Info at the bottom shows production for a 10 kW system (NLR PVWatts v8), a roof pitch and direction table including north faces, best tilts and design temperatures. Production and weather figures are built into the page for 10 locations (Chehalis, Olympia, Seattle, Tacoma, Vancouver, Portland, Walla Walla, Spokane, Yakima, Paris); sun times and UV are computed live in the browser. Not on the wall iPad copy.

## What it shows

- **Two live clocks**, in 12-hour and 24-hour at the same time
- **Current weather** in °F and °C together — conditions, feels-like, today's high and low, wind
- **A live sky** on each card: night, dawn, day and dusk, with the sun or moon on its real arc for that city's daylight hours, and a plain-English label for the moment of day (Early morning, Before sunrise, Morning, Afternoon, Sunset, Evening, Night)
- **Sunrise and sunset** for each city, plus when that city's weather was last fetched
- **A call status line** that says in plain words whether to pick up the phone, with a live countdown to the next window
- **A "When to call" chart** — the next 24 hours for both cities, with the hours you can reach each other in between them
- **The time difference** between the two

Either city can be changed at any time — search any city worldwide, or tap one of the three most recent. Your two picks and your history are remembered in your own browser.

## When to call

This is the part the page exists for. Three bars stacked on one timeline:

- **Top and bottom** — each city's own day. Bright yellow while the sun is up, dark orange after it sets, with a sun and a moon marking the middle of each stretch. Each bar has its own hour axis, because the two cities are on different clocks.
- **The middle bar** — whether a call is possible. Three shades of green for three grades of "awake enough to pick up", and faint red for the hours somebody is asleep.
- **A purple line** marks right now.

The three green tiers are one table in the source, and the status line above reads from the same table — so the words, the countdown and the chart can't drift apart:

| Tier | Local hours, both cities | Meaning |
| --- | --- | --- |
| Brightest green | 8:00 am – 8:30 pm | Comfortable for both |
| Mid green | 6:45 am – 10:00 pm | A bit early or a bit late |
| Faint green | 6:00 am – 11:00 pm | The early-morning and late-evening stretch |
| Faint red | outside all of the above | Someone is asleep |

The status box works out the exact intersection of the two cities' windows rather than scanning hour by hour, so it gives real clock times on both ends ("Wait 58m and it's 9:00 PM in Olympia and 6:00 AM in Angers") instead of rounding to the nearest hour. The glow behind it is the band's current block blown up: whichever of the three greens the NOW line is standing on, or red when nobody is reachable.

## Install it

It's a progressive web app, so it installs without any app store:

- **iPhone / iPad** — open the link in Safari, tap Share, then **Add to Home Screen**
- **Android** — open in Chrome and take the **Install app** prompt, or Menu → Add to Home screen
- **Desktop Chrome / Edge** — install icon at the right end of the address bar

Installed, it launches full screen with its own icon and no browser chrome.

## Offline

A service worker caches the page itself, so it opens with no connection at all and the clocks keep running — they're pure browser math, no network needed.

Weather is deliberately **not** cached. Showing a stale temperature as if it were current would be misleading, so offline those requests simply fail and each card says its weather is unavailable while the clocks stay correct.

## How it works

One HTML file plus a manifest, a service worker, and three icons. No build step, no framework, no server, no API key, no tracking.

- Weather and city search come from [Open-Meteo](https://open-meteo.com/), which is free and needs no key
- Clocks and time-zone math use the browser's own `Intl` API, so daylight saving is handled correctly on both ends
- The clocks keep running with no network — only the weather needs a connection
- First-time visitors open on their own time zone; after that it remembers what they chose
- Skies are drawn on a `<canvas>`; the timeline bars are plain CSS
- Type is Archivo for the interface, IBM Plex Mono for clocks and figures, and Young Serif for the wordmark, all from Google Fonts
- Light and dark themes both follow the system setting

## Updating it

Replace `index.html` and commit. GitHub Pages redeploys in about a minute at the same URL.

**Bump `CACHE` in `sw.js` in the same commit** (`here-and-there-v14` → `v15`). The service worker serves the cached copy first, so without a new cache name anyone who has already opened the page keeps getting the old one.

## Version numbers

The version shows at the bottom of both pages as `vMAJOR.MINOR.PATCH · build N`, and the full history is in [CHANGELOG.md](CHANGELOG.md).

- **MAJOR** goes up for a rebuild or a change that drops something people rely on; MINOR and PATCH reset to 0.
- **MINOR** goes up for a new feature (a new tab, card or display); PATCH resets to 0.
- **PATCH** goes up for a fix or small adjustment.
- **Build** is the total number of commits on `main`, counting the new one (`git rev-list --count HEAD`). It never resets, so it is the running count of edits.

On every change, update the version in `index.html`, `outpost/index.html`, `seahawks/index.html` and `CHANGELOG.md`, and bump `CACHE` in `sw.js`, all in the same commit.

To run it without GitHub at all, download `index.html` and open it — it works from a local file just as well.
