#!/usr/bin/env python3
"""Build results.json for the public live-season page (Opening Night vs. Hollywood vs. actual).

Inputs (all in this repo):
  forecasts/forecast_log.csv          frozen forecasts (never edited); latest pre-release T-7 row per film wins
  live_season/drafts_2026-10-23.csv   the Oct 23 films, which were only ever drafts (T-7 freeze missed)
  live_season/industry.csv            Hollywood's last pre-release forecast per film (source, date, URL)
  live_season/actuals.csv             opening weekends (status: saturday_projection | sunday_estimate | bom_actual)
  forecasts/latest_draft.csv          drafts for films opening in the next 14 days (shown as "upcoming")

Miss = |actual / forecast - 1| (the paper's "typical miss"). Hollywood's forecast = the midpoint of its range.
Usage: .venv/bin/python site/export_results.py --out <path/to/results.json>
"""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FINAL = {"sunday_estimate", "bom_actual"}
V2_FACTOR = 1.37  # must match models/forecast_live.py (Amendment 7)
V3_B, V3_HINGE_M = 0.126, 25.0  # must match models/forecast_live.py (Amendment 9)
A9_START = "2026-11-25"  # Amendment 9: v3 is scored from these openings on (earlier films: retro)
A7_START = "2026-11-11"  # Amendment 7: v2 and Combined are locked and scored from these openings on
A8_START = "2026-11-18"  # Amendment 8: equal-width range test; clean set starts with these openings
SIDE_CASES = {"Wild Horse Nine"}  # limited releases, outside the model's population (HYPOTHESES.md): shown, not scored
# films opening in under 800 theaters that were still forecast (flag set at lock-in in tracker/upcoming.json)
UPCOMING_SIDE = {f["title"] for f in json.load(open(Path(__file__).resolve().parent.parent / "tracker" / "upcoming.json"))["films"] if f.get("side_case")}


def num(x, nd=1):
    return None if pd.isna(x) else round(float(x), nd)


def load_ours():
    rows = []
    log = ROOT / "forecasts/forecast_log.csv"
    if log.exists():
        f = pd.read_csv(log)
        f["rank"] = f.checkpoint.map({"T-7": 0, "T-28": 1})
        f = f.sort_values(["rank", "frozen_at_utc"], ascending=[True, False]).drop_duplicates(["title", "release_date"])
        f["kind"] = "locked"
        rows.append(f)
    d = pd.read_csv(ROOT / "live_season/drafts_2026-10-23.csv")
    d["kind"] = "draft"
    rows.append(d)
    out = pd.concat(rows, ignore_index=True)
    return out.drop_duplicates(["title", "release_date"], keep="first")


def days_before(stamp, release):
    """Days between a forecast's date and release; None if the date is only a month (e.g. '2026-10')."""
    s = str(stamp)[:10]
    try:
        return (date.fromisoformat(str(release)[:10]) - date.fromisoformat(s)).days
    except ValueError:
        return None


def matched_range(forecast, h_low, h_high):
    """Amendment 8: a range with Hollywood's relative width (high/low), centred on our forecast on the log scale."""
    if not forecast or not h_low or not h_high or h_low <= 0:
        return None
    half = (h_high / h_low) ** 0.5
    return {"low_m": num(forecast / half), "high_m": num(forecast * half), "width_ratio": num(h_high / h_low, 2)}


def miss(actual, forecast):
    return None if actual is None or forecast in (None, 0) else round(abs(actual / forecast - 1) * 100, 1)


def market_for(title, release_date):
    """Amendment 11: latest pre-release Polymarket snapshot for a film -> implied midpoint and brackets (or None)."""
    import glob, math, re as _re
    slug = _re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    rd = str(release_date)[:10].replace("-", "")
    snaps = [x for x in sorted(glob.glob(str(ROOT / f"live_season/markets/{rd}_{slug}_*.json")))
             if json.load(open(x))["snapshot_utc"][:8] < rd]
    if not snaps:
        return None
    s = json.load(open(snaps[-1]))
    m = s.get("market")
    if not m:
        return {"available": False, "snapshot_utc": s["snapshot_utc"]}
    br = m["brackets"]
    tot = sum(b["mid"] or 0 for b in br) or 1
    probs = [(b["mid"] or 0) / tot for b in br]
    # implied median: interpolate on the log scale within the bracket; open top bracket treated as low x 1.25
    cum, mid = 0.0, None
    for b, q in zip(br, probs):
        lo, hi = max(b["low_m"], 0.5), (b["high_m"] or b["low_m"] * 1.25)
        if cum + q >= 0.5 and q > 0:
            f = (0.5 - cum) / q
            mid = math.exp(math.log(lo) + f * (math.log(hi) - math.log(lo)))
            break
        cum += q
    return {"available": True, "source": "Polymarket", "snapshot_utc": s["snapshot_utc"], "volume": round(m["volume"]),
            "implied_mid_m": num(mid), "brackets": [{"label": b["label"], "p": round(q, 3)} for b, q in zip(br, probs)],
            "tradable_for_ledger": m["volume"] >= 10_000}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    ours = load_ours()
    ind = pd.read_csv(ROOT / "live_season/industry.csv")
    act = pd.read_csv(ROOT / "live_season/actuals.csv")
    key = lambda r: (r["title"], str(r["release_date"]))
    ind_by = {key(r): r for _, r in ind.iterrows()}
    act_by = {key(r): r for _, r in act.iterrows()}

    v2_by = {}
    dr_all = ROOT / "forecasts/latest_draft.csv"
    if dr_all.exists() and "v2_forecast_m" in pd.read_csv(dr_all, nrows=0).columns:
        for _, r in pd.read_csv(dr_all).iterrows():
            v2_by[(r.title, str(r.release_date)[:10])] = (r, "retro")
    lv2 = ROOT / "forecasts/forecast_log_v2.csv"
    if lv2.exists():
        l = pd.read_csv(lv2)
        l["rank"] = l.checkpoint.map({"T-7": 0, "T-28": 1})
        for _, r in l.sort_values(["rank", "frozen_at_utc"], ascending=[False, True]).iterrows():
            v2_by[(r.title, str(r.release_date)[:10])] = (r, "locked")  # later rows win: the T-7 row, newest
    films = []
    for _, r in ours.iterrows():
        k = key(r)
        f = {"title": r.title, "release_date": str(r.release_date), "checkpoint": r.checkpoint,
             "locked_at_utc": r.frozen_at_utc, "kind": r.kind,
             "git_commit": None if pd.isna(r.get("git_commit")) else str(r.git_commit),
             "ours": {"forecast_m": num(r.forecast_m), "low_m": num(r.lo80_m), "high_m": num(r.hi80_m),
                      "model": r.primary_model if "primary_model" in r and pd.notna(r.get("primary_model")) else r.model}}
        h = ind_by.get(k)
        if h is not None:
            f["hollywood"] = {"source": h.source, "published": str(h.published), "low_m": num(h.low_m),
                              "high_m": num(h.high_m), "mid_m": num((h.low_m + h.high_m) / 2), "url": h.url,
                              "note": None if pd.isna(h.notes) else h.notes,
                              "days_before": days_before(h.published, r.release_date)}
            f["ours"]["matched"] = matched_range(f["ours"]["forecast_m"], h.low_m, h.high_m)
        f["ours"]["days_before"] = days_before(r.frozen_at_utc, r.release_date)
        vk = v2_by.get(k)
        if vk is not None:
            v, how = vk
            if how == "locked":
                f["v2"] = {"forecast_m": num(v.v2_forecast_m), "low_m": num(v.v2_lo80_m), "high_m": num(v.v2_hi80_m),
                           "adjusted": bool(v.v2_adjusted), "basis": "locked"}
            else:  # retro: apply the Amendment 7 rule to the forecast that was actually locked (or drafted) for this film
                fx = V2_FACTOR if bool(v.v2_adjusted) else 1.0
                o = f["ours"]
                f["v2"] = {"forecast_m": num(o["forecast_m"] * fx), "low_m": num(o["low_m"] * fx),
                           "high_m": num(o["high_m"] * fx), "adjusted": bool(v.v2_adjusted), "basis": "retro"}
        if f["ours"]["forecast_m"]:  # Amendment 9: v3 is a fixed function of the locked v1 forecast
            fx3 = float(np.exp(V3_B * max(0.0, np.log(f["ours"]["forecast_m"] / V3_HINGE_M))))
            o = f["ours"]
            f["v3"] = {"forecast_m": num(o["forecast_m"] * fx3), "low_m": num(o["low_m"] * fx3),
                       "high_m": num(o["high_m"] * fx3), "factor": round(fx3, 3),
                       "basis": "locked" if str(r.release_date) >= A9_START else "retro"}
        if "hollywood" in f and f["ours"]["forecast_m"]:
            f["combined"] = {"forecast_m": num((f["ours"]["forecast_m"] * f["hollywood"]["mid_m"]) ** 0.5),
                             "basis": "locked" if str(r.release_date) >= A7_START else "retro"}
        a = act_by.get(k)
        if a is not None:
            av = float(a.actual_m)
            f["actual"] = {"m": num(av, 3), "theaters": None if pd.isna(a.theaters) else int(a.theaters),
                           "status": a.status, "source": a.source, "url": a.url, "as_of": str(a.as_of)}
            hm = f.get("hollywood", {}).get("mid_m")
            om, hi_err = miss(av, f["ours"]["forecast_m"]), miss(av, hm)
            f["grade"] = {"our_miss_pct": om, "hollywood_miss_pct": hi_err,
                          "in_our_range": f["ours"]["low_m"] <= av <= f["ours"]["high_m"],
                          "in_hollywood_range": None if hm is None else f["hollywood"]["low_m"] <= av <= f["hollywood"]["high_m"],
                          "in_our_matched_range": None if not f["ours"].get("matched") else
                              f["ours"]["matched"]["low_m"] <= av <= f["ours"]["matched"]["high_m"],
                          "closer": None if hi_err is None else ("ours" if om < hi_err else "hollywood" if hi_err < om else "tie"),
                          "provisional": a.status not in FINAL,
                          "v2_miss_pct": miss(av, f.get("v2", {}).get("forecast_m")),
                          "combined_miss_pct": miss(av, f.get("combined", {}).get("forecast_m")),
                          "v3_miss_pct": miss(av, f.get("v3", {}).get("forecast_m"))}
            f["status"] = "graded"
        else:
            f["status"] = "awaiting_results"
        f["side_case"] = r.title in SIDE_CASES or r.title in UPCOMING_SIDE
        films.append(f)

    # drafts for films opening in the next 14 days that are not locked yet
    today = date.today()
    dr = ROOT / "forecasts/latest_draft.csv"
    have = {(f["title"], f["release_date"]) for f in films}
    if dr.exists():
        for _, r in pd.read_csv(dr).iterrows():
            rd = date.fromisoformat(str(r.release_date)[:10])
            if today < rd <= today + timedelta(days=14) and (r.title, str(r.release_date)[:10]) not in have:
                films.append({"title": r.title, "release_date": str(r.release_date)[:10], "checkpoint": r.checkpoint,
                              "kind": "draft", "status": "upcoming",
                              "ours": {"forecast_m": num(r.forecast_m), "low_m": num(r.lo80_m), "high_m": num(r.hi80_m),
                                       "model": r.primary_model}})

    for f in films:  # Amendment 11 market snapshot, where one was taken before release
        mk = market_for(f["title"], f["release_date"])
        if mk:
            f["market"] = mk
    films.sort(key=lambda f: (f["release_date"], f["title"]))
    g = [f for f in films if f["status"] == "graded" and not f.get("side_case")]
    gh = [f for f in g if f["grade"]["hollywood_miss_pct"] is not None]
    med = lambda xs: None if not xs else round(float(pd.Series(xs).median()), 1)
    summary = {
        "films_graded": len(g),
        "films_graded_final": sum(not f["grade"]["provisional"] for f in g),
        "our_median_miss_pct": med([f["grade"]["our_miss_pct"] for f in g]),
        "hollywood_median_miss_pct": med([f["grade"]["hollywood_miss_pct"] for f in gh]),
        "in_our_80pct_range": sum(f["grade"]["in_our_range"] for f in g),
        "head_to_head": {"ours": sum(f["grade"]["closer"] == "ours" for f in gh),
                         "hollywood": sum(f["grade"]["closer"] == "hollywood" for f in gh),
                         "tie": sum(f["grade"]["closer"] == "tie" for f in gh)},
    }
    a7 = [f for f in g if f["release_date"] >= A7_START and f.get("combined", {}).get("basis") == "locked"]
    summary["amendment7"] = {
        "since": A7_START, "films": len(a7),
        "median_miss_pct": {"v1": med([f["grade"]["our_miss_pct"] for f in a7]),
                            "v2": med([f["grade"]["v2_miss_pct"] for f in a7 if f["grade"]["v2_miss_pct"] is not None]),
                            "combined": med([f["grade"]["combined_miss_pct"] for f in a7]),
                            "hollywood": med([f["grade"]["hollywood_miss_pct"] for f in a7])},
        "note": "Pre-registered 2026-11-08 (HYPOTHESES.md Amendment 7). Films before this date show v2/Combined as 'retro' only.",
    }
    a9 = [f for f in g if f.get("v3", {}).get("basis") == "locked"]
    summary["amendment9"] = {
        "since": A9_START, "films": len(a9),
        "median_miss_pct": {"v1": med([f["grade"]["our_miss_pct"] for f in a9]),
                            "v3": med([f["grade"]["v3_miss_pct"] for f in a9]),
                            "combined": med([f["grade"]["combined_miss_pct"] for f in a9 if f["grade"]["combined_miss_pct"] is not None]),
                            "hollywood": med([f["grade"]["hollywood_miss_pct"] for f in a9 if f["grade"]["hollywood_miss_pct"] is not None])},
        "big_films_note": "Backtest 2017-2025: v1 under-forecast 40 of 42 openings above $100M (median x1.76); v3 36 of 42 (x1.62).",
        "note": "Pre-registered 2026-11-23 (HYPOTHESES.md Amendment 9). Films before Nov 25 show v3 as 'retro' only.",
    }
    def fair(fs):
        fs = [f for f in fs if f["grade"]["hollywood_miss_pct"] is not None]
        om, hm = med([f["grade"]["our_miss_pct"] for f in fs]), med([f["grade"]["hollywood_miss_pct"] for f in fs])
        cm = [f["grade"]["combined_miss_pct"] for f in fs if f["grade"]["combined_miss_pct"] is not None]
        return {"films": len(fs),
                "equal_width_hits": {"ours": sum(bool(f["grade"]["in_our_matched_range"]) for f in fs),
                                     "hollywood": sum(bool(f["grade"]["in_hollywood_range"]) for f in fs)},
                "closer": {"ours": sum(f["grade"]["closer"] == "ours" for f in fs),
                           "hollywood": sum(f["grade"]["closer"] == "hollywood" for f in fs)},
                "median_miss_pct": {"ours": om, "hollywood": hm, "combined": med(cm)},
                "gap_ratio": None if not om or not hm else round(om / hm, 2),
                "combined_beats_hollywood": None if not cm or hm is None else med(cm) < hm}
    summary["amendment8"] = {
        "since": A8_START,
        "clean": fair([f for f in g if f["release_date"] >= A8_START]),
        "retro": fair([f for f in g if f["release_date"] < A8_START]),
        "note": "Pre-registered 2026-11-17 (HYPOTHESES.md Amendment 8). Equal-width test: our forecast given "
                "Hollywood's range width. Films before Nov 18 are retro, outside the clean totals.",
    }
    def load_json(path):
        q = ROOT / path
        return json.load(open(q)) if q.exists() else None
    live11, retro11 = load_json("live_season/markets/scored.json") or [], load_json("live_season/markets/scored_retro.json") or []
    def a11_sum(rows):
        sc = [r for r in rows if "rps" in r]
        pos = [x for r in rows for x in r["positions"] if x["pnl"] is not None]
        mean = lambda k: None if not sc else round(sum(r["rps"][k] for r in sc) / len(sc), 3)
        return {"films_scored": len(sc), "mean_rps": {"ours": mean("ours"), "v3": mean("v3"), "market": mean("market")},
                "paper_positions": len(pos), "paper_pnl": round(sum(x["pnl"] for x in pos), 2),
                "paper_largest_win": None if not pos else round(max(x["pnl"] for x in pos), 2),
                "paper_pnl_without_largest_win": None if not pos else round(sum(x["pnl"] for x in pos) - max(x["pnl"] for x in pos), 2)}
    summary["amendment11"] = {"since": "2026-12-04", "live": a11_sum(live11), "retro": a11_sum(retro11),
                              "note": "Pre-registered 2026-11-30. Polymarket opening-weekend brackets snapshotted before release. "
                                      "RPS = ranked probability score (lower is better). Paper ledger: fixed rule, notional $100 "
                                      "positions, never real money; no edge is claimed below 30 positions. Retro = this season's "
                                      "earlier films, illustration only."}
    # Amendments for the site. Full text stays in HYPOTHESES.md. The page shows the latest one up front
    # (summary.amendment_latest) and the rest behind "View all" (summary.amendments_all, newest first).
    # summary.amendments keeps only the latest, so older page versions also show just one.
    all_amendments = [
        {"n": 1, "date": "2026-10-18", "title": "Free data instead of licensed data", "status": "superseded by 2",
         "changed": "Switched to free public sources and defined which films count."},
        {"n": 2, "date": "2026-10-19", "title": "Official openings from Box Office Mojo", "status": "in effect",
         "changed": "Used Box Office Mojo's official opening numbers; the study covers films opening in 800+ theaters."},
        {"n": 3, "date": "2026-10-19", "title": "No budget data (it leaks the answer)", "status": "in effect",
         "changed": "Removed budget, which is entered after release, and fixed how the market level is measured."},
        {"n": 4, "date": "2026-10-19", "title": "Faith and Spanish-language audiences", "status": "tested",
         "changed": "Added a test of whether community audiences are systematically under-forecast."},
        {"n": 5, "date": "2026-10-20", "title": "Breakout films from online creators", "status": "tested",
         "changed": "Defined rules for creator-native and community films before analysing breakouts."},
        {"n": 6, "date": "2026-10-20", "title": "Word of mouth after release", "status": "tested",
         "changed": "Added a test of whether early post-release attention predicts a film's legs."},
        {"n": 7, "date": "2026-11-08", "title": "Non-English event films (v2) and a Combined forecast with Hollywood",
         "status": "in effect", "changed": "Added v2 for big non-English releases and a Combined forecast that averages ours with Hollywood's."},
        {"n": 8, "date": "2026-11-17", "title": "A fair scorecard: equal-width ranges", "status": "in effect",
         "changed": "Compared ranges of equal width, so a wider range can't win by default."},
        {"n": 9, "date": "2026-11-23", "title": "Big-film correction (v3)", "status": "in effect",
         "changed": "Added v3, which raises large forecasts, after the model under-forecast 40 of 42 openings above $100M."},
        {"n": 10, "date": "2026-11-25", "title": "Google Trends test for big films", "status": "failed its test; not used",
         "changed": "Tested Google search interest as a big-film fix.",
         "note": "Google search interest did not close the big-film gap (×1.76 → ×1.73) and raised the typical miss from 33.4% to 34.6%."},
        {"n": 11, "date": "2026-11-30", "title": "Prediction markets as a third benchmark", "status": "in effect from Dec 4",
         "changed": "Added Polymarket as a benchmark, probability scoring and a paper-only ledger."},
        {"n": 12, "date": "2026-11-30", "title": "Reporting standards from recent research", "status": "in effect",
         "changed": "Adopted stricter reporting: no claims without numbers, and time-ordered tests only."},
        {"n": 13, "date": "2026-12-27", "title": "A franchise anchor for sequels", "status": "failed its test; not used",
         "changed": "Tested forecasting sequels from the previous film's opening, blended with the model.",
         "note": "The sequel anchor barely moved the big-film gap (×1.76 → ×1.72; it needed ×1.47 or lower) and raised the typical miss on sequels from 29.1% to 32.9%.",
         "explanation": "The model still misses the biggest openings by multiples: Avengers: Doomsday was forecast at $95.8M "
                        "and opened at about $365M. Amendment 9 found that franchise history used as an input barely moves the "
                        "model. This amendment tested a separate, simple forecaster for sequels: start from the previous "
                        "installment's opening, apply the typical sequel ratio, and blend that with the model. It was tested on "
                        "2017-2025 films under rules fixed in advance, and it failed all three pass conditions, so it is not used.",
         "builds_on": ["Amendment 9 added v3, a correction for big films, which helps only a little.",
                       "Amendment 10 tested Google search interest; it failed.",
                       "Amendments 7 and 11 compare every forecast with Hollywood and Polymarket, which see presales."]},
    ]
    latest = max(all_amendments, key=lambda a: a["n"])
    summary["amendment_latest"] = latest
    summary["amendments_all"] = sorted(all_amendments, key=lambda a: -a["n"])
    summary["amendments"] = [latest]
    out = {
        "project": "Opening Night: what predicts a box office opening now?",
        "author": "Eitan Meiler",
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "how_to_read": {
            "ours": "Model forecast of the US opening weekend (Fri-Sun incl. previews), locked in before release. "
                    "The 80% range should contain about 8 of every 10 actual openings.",
            "hollywood": "Boxoffice Pro's last published pre-release forecast range; its midpoint is used for scoring.",
            "miss": "|actual / forecast - 1|, in percent.",
            "draft": "The Oct 23 films were scored on drafts committed Oct 20 (the one-week lock-in did not run).",
            "provisional": "Graded on a Saturday projection; updated when Sunday estimates or final numbers arrive.",
            "v2": "v1 x 1.37 for non-English films opening in 2,000+ theaters (a blind spot found in the backtest); otherwise equal to v1.",
            "v3": "v1 stretched upward above $25M (x1.07 at $44M, x1.19 at $100M; unchanged below $25M), because the model under-forecasts big openings.",
            "market": "Polymarket's opening-weekend bracket prices, read before release; implied_mid_m is the market's median. Read-only: this study never trades.",
            "rps": "Ranked probability score over the brackets: how much probability a forecast put near the actual result. Lower is better.",
            "combined": "Geometric mean of our v1 forecast and Hollywood's midpoint; tests whether the two carry different information.",
            "matched": "Our forecast given Hollywood's range width (same high/low ratio), so 'inside the range' compares aim, not width.",
            "gap_ratio": "Our median miss divided by Hollywood's: how far free public data is from paid tracking (1.0 = level).",
            "retro": "Computed after release for illustration; not part of the Amendment 7 test, which starts with the Nov 11 openings.",
        },
        "summary": summary,
        "films": films,
    }
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
