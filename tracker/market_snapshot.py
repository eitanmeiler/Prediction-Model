#!/usr/bin/env python3
"""Amendment 11: snapshot Polymarket opening-weekend bracket markets (read-only, public API, no account).

  .venv/bin/python tracker/market_snapshot.py                 # upcoming films opening in the next 14 days
  .venv/bin/python tracker/market_snapshot.py --films ID,ID   # specific film_ids (as in forecasts/latest_draft.csv)

Writes live_season/markets/<film_id>_<UTC stamp>.json. Commit it with the lock-in, before release.
This study never trades; the snapshot is a benchmark.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "live_season" / "markets"
GAMMA = "https://gamma-api.polymarket.com"
UA = {"User-Agent": "opening-night-research"}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25))


def film_id(title, release_date):
    return f"{str(release_date)[:10].replace('-', '')}_{re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')}"


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower().replace("’", "'")).strip()


def find_events(title):
    """The primary '"<title>" Opening Weekend Box Office' event plus any companions (e.g. Higher Brackets)."""
    want = norm(f'"{title}" Opening Weekend Box Office')
    d = get(f"{GAMMA}/public-search?" + urllib.parse.urlencode({"q": f"{title} opening weekend box office",
                                                                   "limit_per_type": 20}))
    evs = [e for e in d.get("events", []) if norm(e["title"]).startswith(want)]
    primary = [e for e in evs if norm(e["title"]) == want]
    return (primary[0] if primary else None), [e for e in evs if norm(e["title"]) != want]


def parse_bounds(label):
    """'<260m' -> (0, 260); '260m-300m' -> (260, 300); '400m+' -> (400, inf). Units $M."""
    s = label.lower().replace("$", "").replace(" ", "")
    num = lambda x: float(x.rstrip("m").replace("b", "000")) if x.endswith(("m", "b")) else float(x)
    if s.startswith("<"):
        return 0.0, num(s[1:])
    if s.endswith("+"):
        return num(s[:-1]), float("inf")
    a, b = s.split("-")
    return num(a if a.endswith(("m", "b")) else a + "m"), num(b)


def snapshot_event(ev):
    full = get(f"{GAMMA}/events/slug/{ev['slug']}")
    br = []
    for m in full["markets"]:
        label = m.get("groupItemTitle") or m["question"]
        prices = json.loads(m.get("outcomePrices") or "[]")
        lo, hi = parse_bounds(label)
        f = lambda k: None if m.get(k) in (None, "") else float(m[k])
        br.append({"label": label, "low_m": lo, "high_m": None if hi == float("inf") else hi,
                   "mid": float(prices[0]) if prices else None, "best_bid": f("bestBid"), "best_ask": f("bestAsk"),
                   "last": f("lastTradePrice"), "volume": f("volume"), "closed": bool(m.get("closed")),
                   "token_yes": json.loads(m["clobTokenIds"])[0] if m.get("clobTokenIds") else None})
    br.sort(key=lambda b: b["low_m"])
    m0 = full["markets"][0] if full["markets"] else {}
    return {"title": full["title"], "slug": ev["slug"], "volume": float(full.get("volume") or 0),
            "taker_base_fee": m0.get("takerBaseFee"),
            "fee_schedule": m0.get("feeSchedule") if m0.get("feesEnabled") else None, "description": (full.get("description") or "")[:600], "brackets": br}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--films", default="")
    a = ap.parse_args()
    films = json.load(open(ROOT / "tracker" / "upcoming.json"))["films"]
    want = {x.strip() for x in a.films.split(",") if x.strip()}
    today = date.today()
    pick = [f for f in films if (film_id(f["title"], f["release_date"]) in want) if want] if want else \
        [f for f in films if today <= date.fromisoformat(f["release_date"]) <= today + timedelta(days=14)]
    if want and len(pick) != len(want):
        sys.exit(f"Unknown film_id(s): {sorted(want - {film_id(f['title'], f['release_date']) for f in pick})}")
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for f in pick:
        fid = film_id(f["title"], f["release_date"])
        primary, companions = find_events(f["title"])
        rec = {"film_id": fid, "title": f["title"], "release_date": f["release_date"],
               "snapshot_utc": stamp, "source": "Polymarket (gamma API, public)",
               "market": snapshot_event(primary) if primary else None,
               "companions": [snapshot_event(e) for e in companions]}
        path = OUT / f"{fid}_{stamp}.json"
        json.dump(rec, open(path, "w"), indent=1)
        if primary:
            m = rec["market"]
            s = sum(b["mid"] or 0 for b in m["brackets"])
            print(f"{f['title']}: {len(m['brackets'])} brackets, volume ${m['volume']:,.0f}, mids sum {s:.3f} -> {path.name}")
        else:
            print(f"{f['title']}: no Polymarket opening-weekend market -> {path.name}")


if __name__ == "__main__":
    main()
