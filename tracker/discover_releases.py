#!/usr/bin/env python3
"""Find every upcoming US theatrical release so none is missed, and add new ones to tracker/upcoming.json.

  .venv/bin/python tracker/discover_releases.py            # add new films (release from 7 days ago to 120 days ahead)
  .venv/bin/python tracker/discover_releases.py --dry-run  # only print what would be added

Sources (public, no keys):
  1. Wikipedia "List of American films of <year>" (current and next year): every dated release, minus films whose row
     names a streaming-only service.
  2. Polymarket: every active "<title>" Opening Weekend Box Office market (a market means a theatrical opening).
New films get "source" and "added" fields. A film found only after its release date gets "missed": true: it is
listed so the gap is visible, but it is never forecast (a forecast counts only if locked in before release).
Whether a film is in the scored population (opened in 800+ theaters) is decided at lock-in from its theater count.
"""
import argparse
import json
import re
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tracker" / "upcoming.json"
UA = {"User-Agent": "opening-night-research"}
STREAMING = ("netflix", "prime video", "apple tv", "disney+", "hulu", "peacock", "hbo max", "paramount+",
             "max original", "tubi", "roku")
# Wikipedia link text -> Box Office Mojo distributor name (what the model's distributor features use)
BOM_NAMES = {"Universal Pictures": "Universal Pictures", "Warner Bros. Pictures": "Warner Bros.",
             "Warner Bros.": "Warner Bros.", "Walt Disney Studios Motion Pictures": "Walt Disney Studios Motion Pictures",
             "Walt Disney Pictures": "Walt Disney Studios Motion Pictures", "20th Century Studios": "20th Century Studios",
             "Searchlight Pictures": "Searchlight Pictures", "Paramount Pictures": "Paramount Pictures",
             "Sony Pictures Releasing": "Sony Pictures Releasing", "Columbia Pictures": "Sony Pictures Releasing",
             "Sony Pictures Classics": "Sony Pictures Classics", "TriStar Pictures": "Sony Pictures Releasing",
             "Screen Gems": "Sony Pictures Releasing", "Lionsgate": "Lionsgate", "Lionsgate Films": "Lionsgate",
             "Focus Features": "Focus Features", "A24": "A24", "Neon": "Neon", "Amazon MGM Studios": "Amazon MGM Studios",
             "Angel Studios": "Angel Studios", "Bleecker Street": "Bleecker Street", "GKIDS": "GKIDS",
             "Fathom Events": "Fathom Events", "Blumhouse Productions": "Universal Pictures",
             "Crunchyroll": "Crunchyroll", "IFC Films": "IFC Films", "Roadside Attractions": "Roadside Attractions",
             "Metro-Goldwyn-Mayer": "Amazon MGM Studios", "Sony Pictures": "Sony Pictures Releasing",
             "Marvel Studios": "Walt Disney Studios Motion Pictures", "Lucasfilm": "Walt Disney Studios Motion Pictures"}
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))


def norm(t):
    t = t.lower().replace("’", "'").replace("&", "and")
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"^the\s+", "", t)).strip()


def link_text(cell):
    m = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", cell)
    return (m.group(2) or m.group(1)).strip() if m else re.sub(r"<[^>]+>|'''?", "", cell).strip()


def wikipedia(year):
    q = urllib.parse.urlencode({"action": "parse", "page": f"List of American films of {year}", "prop": "wikitext",
                                "format": "json", "formatversion": 2})
    try:
        text = get(f"https://en.wikipedia.org/w/api.php?{q}")["parse"]["wikitext"]
    except Exception as e:  # page may not exist yet for next year
        print(f"Wikipedia {year}: {e}")
        return []
    films, month, day = [], None, None
    for row in text.split("\n|-"):
        m = re.search(r'aria-label="([A-Za-z]+)"', row)
        if m and m.group(1).lower()[:3] in {k[:3] for k in MONTHS}:
            month = next(v for k, v in MONTHS.items() if k[:3] == m.group(1).lower()[:3])
        d = re.search(r"rowspan=\"?\d+\"?[^|\n]*\|\s*'''(\d{1,2})'''", row)
        if d:
            day = int(d.group(1))
        t = re.search(r"(?<!')''\[\[([^\]|]+)(?:\|([^\]]+))?\]\]''(?!')|(?<!')''([^'\[\]{}|\n]+)''(?!')", row)
        if not (t and month and day):
            continue
        title = (t.group(2) or t.group(1) or t.group(3)).strip()
        after = row[t.end():]
        cells = [c for c in after.split("||")]
        dist_raw = link_text(cells[1]) if len(cells) > 1 else ""
        if any(s in row.lower() for s in STREAMING):
            continue
        try:
            rd = date(year, month, day)
        except ValueError:
            continue
        films.append({"title": title, "release_date": rd.isoformat(),
                      "distributor": BOM_NAMES.get(dist_raw, dist_raw), "source": "wikipedia"})
    return films


def polymarket():
    out = []
    for q in ["opening weekend box office", "box office opening weekend"]:
        d = get("https://gamma-api.polymarket.com/public-search?" + urllib.parse.urlencode(
            {"q": q, "limit_per_type": 50, "events_status": "active"}))
        for e in d.get("events", []):
            m = re.match(r'^"(.+)" Opening Weekend Box Office$', e["title"].strip())
            if not m or e.get("closed") or not e.get("endDate"):
                continue
            end = date.fromisoformat(e["endDate"][:10])  # markets end on the Sunday of the opening weekend
            out.append({"title": m.group(1), "release_date": (end - timedelta(days=2)).isoformat(),
                        "distributor": "", "source": "polymarket"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    today = date.today()
    lo, hi = today - timedelta(days=7), today + timedelta(days=120)
    doc = json.loads(SRC.read_text())
    have = {norm(f["title"]) for f in doc["films"]}
    found = wikipedia(today.year) + wikipedia(today.year + 1) + polymarket()
    added = []
    for f in sorted(found, key=lambda x: (x["source"] != "wikipedia", x["release_date"])):
        if not lo <= date.fromisoformat(f["release_date"]) <= hi or norm(f["title"]) in have:
            continue
        have.add(norm(f["title"]))
        f["added"] = today.isoformat()
        if date.fromisoformat(f["release_date"]) <= today:
            f["missed"] = True
        added.append(f)
    for f in added:
        flag = "  MISSED (already released: listed, never forecast)" if f.get("missed") else ""
        print(f"+ {f['release_date']}  {f['title']}  [{f['distributor'] or '?'}]  via {f['source']}{flag}")
    if not added:
        print("No new films.")
    if added and not a.dry_run:
        doc["films"] += added
        doc["films"].sort(key=lambda x: x["release_date"])
        SRC.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        print(f"{len(added)} added to {SRC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
