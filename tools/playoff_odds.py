#!/usr/bin/env python3
"""Collect the Seahawks' make-the-playoffs chance from several public sources.

Run by .github/workflows/playoff-odds.yml, which saves the result as
playoff-odds.json on the `data` branch. The Seahawks page reads that file.
A source that fails or looks out of date is left out, never guessed.
Standard library only.
"""
import json, re, sys, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (here-and-there playoff odds; personal use)"}
TEAM_ID = "26"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text_of(html):
    html = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def record():
    """Current Seahawks record, e.g. '9-5', used to reject stale pages."""
    d = json.loads(get("https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/" + TEAM_ID))
    for item in d["team"]["record"]["items"]:
        if item.get("type") == "total":
            return item["summary"]
    return None


def espn(_rec):
    d = json.loads(get("https://site.web.api.espn.com/apis/fitt/v3/sports/football/nfl/powerindex"
                       "?region=us&lang=en&limit=40&view=projections"))
    names = [c["names"] for c in d["categories"] if c["name"] == "projections"][0]
    for t in d["teams"]:
        if str(t["team"]["id"]) == TEAM_ID:
            for c in t["categories"]:
                if c["name"] == "projections":
                    return float(c["values"][names.index("probmakeplayoffs")])


def playoffpicture(rec):
    page = get("https://playoffpicture.org/nfl/teams/seattle-seahawks/")
    m = re.search(r"playoff chances: (\d+-\d+(?:-\d+)?), (\d+(?:\.\d+)?)% to make the playoffs", page)
    if m and (rec is None or m.group(1) == rec):
        return float(m.group(2))


def playoffplayground(rec):
    t = text_of(get("https://playoffplayground.com/seahawks-playoff-chances/"))
    m = re.search(r"(\d+(?:\.\d+)?)% Playoffs .{0,160}?(\d+-\d+(?:-\d+)?) Record", t)
    if m and (rec is None or m.group(2) == rec):
        return float(m.group(1))


SOURCES = [
    ("ESPN", "ESPN FPI", "https://www.espn.com/nfl/fpi/_/view/projections", espn),
    ("PP", "PlayoffPicture.org", "https://playoffpicture.org/nfl/teams/seattle-seahawks/", playoffpicture),
    ("PPG", "Playoff Playground", "https://playoffplayground.com/seahawks-playoff-chances/", playoffplayground),
]


def main(out):
    try:
        rec = record()
    except Exception as e:  # noqa: BLE001
        rec = None
        print("record lookup failed:", e, file=sys.stderr)
    rows = []
    for short, name, url, fn in SOURCES:
        try:
            v = fn(rec)
        except Exception as e:  # noqa: BLE001
            v = None
            print(short, "failed:", e, file=sys.stderr)
        if v is not None and 0 <= v <= 100:
            rows.append({"id": short, "name": name, "url": url, "pct": round(v, 1)})
        else:
            print(short, "skipped (no current figure)", file=sys.stderr)
    data = {"updated": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "record": rec, "sources": rows}
    if rows:
        vals = [r["pct"] for r in rows]
        data.update(avg=round(sum(vals) / len(vals), 1), min=min(vals), max=max(vals))
    json.dump(data, open(out, "w"), indent=1)
    print(json.dumps(data))
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "playoff-odds.json"))
