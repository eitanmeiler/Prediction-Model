#!/usr/bin/env python3
"""Amendment 11: score our forecast against Polymarket opening-weekend brackets, and run the paper ledger.

  .venv/bin/python analysis/amendment11.py           # live: snapshots in live_season/markets/ (from Dec 4 openings)
  .venv/bin/python analysis/amendment11.py --retro   # illustration: this season's earlier films, price history

Rules are fixed in HYPOTHESES.md Amendment 11 (draft: docs/amendment11_draft.md). Notional money only.
Output: docs/amendment11_results.md (+ --retro: docs/amendment11_retro.md) and live_season/markets/scored*.json
"""
import argparse
import glob
import json
import math
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tracker"))
from market_snapshot import find_events, get, parse_bounds  # noqa: E402

A11_START = "2026-12-04"
EDGE, PMIN, PMAX, MIN_VOL, STAKE = 0.10, 0.03, 0.97, 10_000, 100.0
Z80 = 1.2816


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def our_probs(brackets, f, lo, hi):
    """Log-normal centred on the locked forecast, spread from the locked 80% range."""
    mu, sd = math.log(f), (math.log(hi) - math.log(lo)) / (2 * Z80)
    cdf = lambda x: 0.0 if x <= 0 else (1.0 if x == math.inf else ncdf((math.log(x) - mu) / sd))
    return [cdf(b["high_m"] or math.inf) - cdf(b["low_m"]) for b in brackets]


def market_probs(brackets):
    m = [b["mid"] or 0.0 for b in brackets]
    s = sum(m)
    return [x / s for x in m]


def settle(brackets, actual):
    hits = [i for i, b in enumerate(brackets) if b["low_m"] <= actual < (b["high_m"] or math.inf)]
    return hits[0] if len(hits) == 1 else None


def rps(p, k):
    cp, co, s = 0.0, 0.0, 0.0
    for i in range(len(p) - 1):
        cp += p[i]
        co += 1.0 if i == k else 0.0
        s += (cp - co) ** 2
    return s / (len(p) - 1)


def logscore(p, k):
    return math.log(max(p[k], 0.005))


def fee_per_share(cost, sched):
    """Polymarket fee schedule: rate * (p * (1 - p)) ** exponent per share, taker side (no fee if none listed)."""
    if not sched:
        return 0.0
    return float(sched.get("rate", 0)) * (cost * (1 - cost)) ** float(sched.get("exponent", 1))


def ledger(brackets, p, k, fee, volume):
    """Fixed rule: YES if p - ask >= 0.10, NO if (1-p) - (1-bid) >= 0.10; brackets priced 0.03-0.97; $100 each."""
    if volume < MIN_VOL:
        return []
    out = []
    for i, (b, q) in enumerate(zip(brackets, p)):
        mid, bid, ask = b["mid"], b["best_bid"], b["best_ask"]
        if mid is None or not (PMIN <= mid <= PMAX) or bid is None or ask is None:
            continue
        for side, cost, prob, wins in (("YES", ask, q, i == k), ("NO", 1 - bid, 1 - q, i != k)):
            if cost > 0 and prob - cost >= EDGE:
                shares = STAKE / cost
                pnl = (shares if wins else 0.0) - STAKE - shares * fee_per_share(cost, fee)
                out.append({"bracket": b["label"], "side": side, "cost": round(cost, 3), "p_ours": round(prob, 3),
                            "won": wins if k is not None else None, "pnl": round(pnl, 2) if k is not None else None})
    return out


def locked():
    """Latest pre-release locked v1 row per film, plus actuals."""
    log = pd.read_csv(ROOT / "forecasts/forecast_log.csv")
    log = log[log.frozen_at_utc.str[:10] < log.release_date].sort_values("frozen_at_utc").groupby("film_id").tail(1)
    act = pd.read_csv(ROOT / "live_season/actuals.csv")
    act = {(r.title, r.release_date): r for r in act.itertuples()}
    return log, act


def score_film(r, market, actual, basis):
    br = market["brackets"]
    f3 = r.forecast_m * math.exp(0.126 * max(0.0, math.log(r.forecast_m / 25.0)))
    k3 = f3 / r.forecast_m
    po, p3, pm = our_probs(br, r.forecast_m, r.lo80_m, r.hi80_m), our_probs(br, f3, r.lo80_m * k3, r.hi80_m * k3), market_probs(br)
    k = None if actual is None else settle(br, actual)
    mids = sum(b["mid"] or 0 for b in br)
    checks = {"market_found": True, "mids_sum": round(mids, 3), "mids_ok": 0.9 <= mids <= 1.1,
              "ours_sum": round(sum(po), 4), "ours_ok": abs(sum(po) - 1) < 1e-6,
              "settles_once": None if actual is None else k is not None}
    res = {"title": r.title, "release_date": r.release_date, "basis": basis, "volume": market["volume"],
           "forecast_m": r.forecast_m, "actual_m": actual, "checks": checks,
           "brackets": [{"label": b["label"], "market": round(m, 3), "ours": round(o, 3), "v3": round(q, 3)}
                        for b, m, o, q in zip(br, pm, po, p3)]}
    if k is not None:
        res["actual_bracket"] = br[k]["label"]
        res["rps"] = {"ours": round(rps(po, k), 4), "v3": round(rps(p3, k), 4), "market": round(rps(pm, k), 4)}
        res["log"] = {"ours": round(logscore(po, k), 3), "v3": round(logscore(p3, k), 3), "market": round(logscore(pm, k), 3)}
    res["positions"] = ledger(br, po, k, market.get("fee_schedule"), market["volume"])
    return res


def retro_market(title, frozen_at):
    """Closed Polymarket event, priced from daily history at our lock-in time; bid/ask = price -/+ 0.01."""
    primary, _ = find_events(title)
    if not primary:
        return None
    full = get(f"https://gamma-api.polymarket.com/events/slug/{primary['slug']}")
    t0 = datetime.fromisoformat(frozen_at.replace("Z", "+00:00")).timestamp()
    br = []
    for m in full["markets"]:
        tok = json.loads(m["clobTokenIds"])[0]
        h = get(f"https://clob.polymarket.com/prices-history?market={tok}&interval=max&fidelity=60").get("history", [])
        before = [x for x in h if x["t"] <= t0]
        if not before:
            return None
        p = float(before[-1]["p"])
        lo, hi = parse_bounds(m.get("groupItemTitle") or m["question"])
        br.append({"label": m.get("groupItemTitle") or m["question"], "low_m": lo,
                   "high_m": None if hi == math.inf else hi, "mid": p,
                   "best_bid": max(p - 0.01, 0.0), "best_ask": min(p + 0.01, 1.0)})
    br.sort(key=lambda b: b["low_m"])
    m0 = full["markets"][0]
    return {"title": full["title"], "volume": float(full.get("volume") or 0), "brackets": br,
            "fee_schedule": m0.get("feeSchedule") if m0.get("feesEnabled") else None}


def report(rows, path, title):
    sc = [r for r in rows if "rps" in r]
    pos = [p for r in rows for p in r["positions"] if p["pnl"] is not None]
    L = [f"# {title}", "", f"Generated {datetime.now():%Y-%m-%d %H:%M}. Rules: HYPOTHESES.md Amendment 11. Notional money only.", "",
         "| Film | Volume | Actual | Bracket | RPS ours | RPS v3 | RPS market | Log ours | Log market | Checks |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        c = r["checks"]
        ok = all(v for v in (c["market_found"], c["mids_ok"], c["ours_ok"]) ) and c["settles_once"] in (True, None)
        L.append(f"| {r['title']} | ${r['volume']:,.0f} | {r['actual_m'] or '-'} | {r.get('actual_bracket', '-')} | "
                 f"{r.get('rps', {}).get('ours', '-')} | {r.get('rps', {}).get('v3', '-')} | {r.get('rps', {}).get('market', '-')} | "
                 f"{r.get('log', {}).get('ours', '-')} | {r.get('log', {}).get('market', '-')} | {'pass' if ok else 'FAIL'} (mids {c['mids_sum']}) |")
    if sc:
        mean = lambda k, w: round(sum(r[k][w] for r in sc) / len(sc), 4)
        L += ["", f"Mean RPS (lower is better): ours {mean('rps', 'ours')}, v3 {mean('rps', 'v3')}, market {mean('rps', 'market')} "
              f"over {len(sc)} films."]
    L += ["", f"Paper ledger: {len(pos)} settled positions, P&L ${sum(p['pnl'] for p in pos):,.2f} on ${STAKE * len(pos):,.0f} staked."
          + (" No edge can be claimed below 30 positions." if len(pos) < 30 else ""), ""]
    for r in rows:
        for p in r["positions"]:
            L.append(f"- {r['title']}: {p['side']} {p['bracket']} at {p['cost']} (ours {p['p_ours']}) -> "
                     + ("open" if p["pnl"] is None else f"{'won' if p['won'] else 'lost'} ${p['pnl']:,.2f}"))
    path.write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retro", action="store_true")
    a = ap.parse_args()
    log, act = locked()
    rows = []
    if a.retro:
        for r in log[log.release_date < A11_START].itertuples():
            m = retro_market(r.title, r.frozen_at_utc)
            if m is None:
                print(f"  {r.title}: no market (or no price before lock-in)")
                continue
            ac = act.get((r.title, r.release_date))
            rows.append(score_film(r, m, None if ac is None else float(ac.actual_m), "retro"))
        report(rows, ROOT / "docs/amendment11_retro.md", "Amendment 11 retro check (illustration only, not the test)")
        json.dump(rows, open(ROOT / "live_season/markets/scored_retro.json", "w"), indent=1)
    else:
        for r in log[log.release_date >= A11_START].itertuples():
            snaps = sorted(glob.glob(str(ROOT / f"live_season/markets/{r.film_id}_*.json")))
            snaps = [x for x in snaps if json.load(open(x))["snapshot_utc"][:8] < r.release_date.replace("-", "")]  # pre-release only
            if not snaps or json.load(open(snaps[-1]))["market"] is None:
                continue
            m = json.load(open(snaps[-1]))["market"]
            ac = act.get((r.title, r.release_date))
            rows.append(score_film(r, m, None if ac is None else float(ac.actual_m), "locked"))
        report(rows, ROOT / "docs/amendment11_results.md", "Amendment 11 results (pre-registered, from Dec 4 openings)")
        json.dump(rows, open(ROOT / "live_season/markets/scored.json", "w"), indent=1)


if __name__ == "__main__":
    main()
