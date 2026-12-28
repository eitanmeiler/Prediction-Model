#!/usr/bin/env python3
"""Amendment 13: does a franchise anchor fix the sequel misses? Rules: HYPOTHESES.md Amendment 13.

Written after Amendment 13 was committed (ffa381e), before any anchor result was computed.
v5 = w * anchor + (1 - w) * v1 on the log scale, for films with a qualifying earlier film in the franchise; else v1.
Output: docs/amendment13_results.md, data/processed/amendment13_predictions.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "models"), str(ROOT / "analysis")]
from amendment9_backtest import KNOWN_LAG, correct, prefix  # noqa: E402
from backtest import EXCLUDED_YEARS, catboost_model, ridge_model  # noqa: E402
from feature_sets import ATTENTION, checkpoint_features  # noqa: E402

MIN_FILMS = 50


def previous_openings(df):
    """Most recent and best earlier log opening in each film's franchise family (linking as in franchise_family())."""
    parent = {}
    find = lambda x: x if parent.get(x, x) == x else find(parent[x])
    by_prefix = {}
    for r in df[df.collection_id.notna()].itertuples():
        p = prefix(r.title)
        if p:
            by_prefix.setdefault(p, set()).add(r.collection_id)
    for cids in by_prefix.values():
        cids = sorted(cids)
        for c in cids[1:]:
            parent[find(c)] = find(cids[0])
    hist, rows = {}, []
    for r in df.sort_values("release_date").itertuples():
        f = find(r.collection_id) if pd.notna(r.collection_id) else None
        past = [lo for dt, lo in hist.get(f, []) if dt <= r.release_date - KNOWN_LAG] if f is not None else []
        rows.append({"film_id": r.film_id, "prev": past[-1] if past else np.nan, "prev_best": max(past) if past else np.nan})
        if f is not None and r.open_theaters >= 800 and r.opening >= 1e6 and not r.rerelease and not r.event:
            hist.setdefault(f, []).append((r.release_date, np.log(r.opening)))
    return pd.DataFrame(rows)


def blend(s, films, prev_col):
    """Add anchor, w and v5 to one model's backtest rows, using only information from before each quarter."""
    out, seen = [], []
    for q, g in s.groupby("quarter", sort=True):
        start = pd.Period(q, freq="Q").start_time
        past = films[(films.release_date < start) & films[prev_col].notna()]
        d = float((past.log_opening - past[prev_col]).median()) if len(past) >= MIN_FILMS else np.nan
        g = g.assign(anchor=g[prev_col] + d, d=d)
        h = pd.concat(seen) if seen else g.iloc[:0]
        h = h[h.anchor.notna()]
        w = 0.0
        if len(h) >= MIN_FILMS:
            x, y = h.anchor - h.v1, h.actual - h.v1
            w = float(np.clip((x * y).sum() / (x * x).sum(), 0, 1))
        g["w"] = w
        g["v5"] = np.where(g.anchor.notna(), w * g.anchor + (1 - w) * g.v1, g.v1)
        seen.append(g)
        out.append(g)
    return pd.concat(out)


def stretched(s, col):
    out = []
    t = s.assign(pred=s[col], err=s.actual - s[col])
    for q, g in t.groupby("quarter", sort=True):
        p, _ = correct(g.pred, t[t.quarter < q])
        out.append(p)
    return pd.concat(out).reindex(s.index)


def main():
    df = pd.read_csv(ROOT / "data/processed/model_table.csv", parse_dates=["release_date"], low_memory=False)
    for c in ("rerelease", "event"):
        df[c] = df[c].fillna(False).astype(bool)
    df["primary_genre"] = df["genres"].fillna("Unknown").str.split("|").str[0]
    df = df.merge(previous_openings(df), on="film_id")
    films = df[df.in_model & (df.year <= 2025)]
    d = films[~films.year.isin(EXCLUDED_YEARS)].copy()
    d["quarter"] = d.release_date.dt.to_period("Q")
    feats = checkpoint_features("T-7") + ATTENTION
    out = []
    for q in pd.period_range("2017Q1", "2025Q4", freq="Q"):
        if q.year in EXCLUDED_YEARS:
            continue
        test, train = d[d.quarter == q], d[(d.release_date < q.start_time) & (d.year >= 2016)]
        if test.empty:
            continue
        out.append(pd.DataFrame({
            "film_id": test.film_id.values, "title": test.title.values, "year": test.year.values, "quarter": str(q),
            "prev": test.prev.values, "prev_best": test.prev_best.values, "actual": test.log_opening.values,
            "v1": catboost_model(train, test, feats), "ridge": ridge_model(train, test, feats)}))
        print(f"  {q}: {len(test)} films", flush=True)
    r = pd.concat(out, ignore_index=True)
    m = blend(r, films, "prev").sort_index()
    m["v3"] = stretched(m, "v1")
    m["anchor_alone"] = m.anchor.fillna(m.v1)
    m["v5_best"] = blend(r, films, "prev_best").sort_index().v5
    m["v5_stretch"] = stretched(m, "v5")
    m["v5_ridge"] = blend(r.assign(v1=r.ridge), films, "prev").sort_index().v5
    m.to_csv(ROOT / "data/processed/amendment13_predictions.csv", index=False)

    miss = lambda e: float(np.median(np.abs(np.exp(e) - 1)) * 100)
    big, anch, recent = np.exp(m.actual) >= 100e6, m.anchor.notna(), m.year >= 2022
    S = {}
    for v in ("v1", "v3", "v5", "anchor_alone", "v5_best", "v5_stretch", "ridge", "v5_ridge"):
        e = m.actual - m[v]
        S[v] = {"all": miss(e), "recent": miss(e[recent]), "anch": miss(e[anch]), "big": float(np.exp(e[big].median())),
                "under": f"{int((e[big] > 0).sum())}/{int(big.sum())}",
                "top": float(np.exp(e[m[v] >= m[v].quantile(0.9)].median()))}
    delta = ((m.actual - m.v5).abs() - (m.actual - m.v1).abs()).groupby(m.quarter).agg(["sum", "count"])
    rng, boots = np.random.default_rng(0), []
    for _ in range(2000):
        p = delta.loc[rng.choice(delta.index.to_numpy(), len(delta), replace=True)]
        boots.append(p["sum"].sum() / p["count"].sum())
    point = float(delta["sum"].sum() / delta["count"].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    A, B, C = S["v1"], S["v3"], S["v5"]
    a_ok, b_ok, c_ok = C["big"] <= 1.47, C["all"] <= A["all"] + 0.3, C["anch"] < A["anch"]
    passed = a_ok and b_ok and c_ok
    strong = passed and C["all"] < A["all"] and hi < 0
    verdict = "STRONG PASS" if strong else "PASS" if passed else "FAIL"
    yn = lambda x: "met" if x else "NOT met"
    last = m[m.quarter == m.quarter.max()].iloc[0]
    L = ["# Amendment 13 results: franchise anchor for sequels", "",
         "Rules: HYPOTHESES.md Amendment 13 (committed ffa381e before this script). CatBoost + attention at T-7, rolling "
         "quarterly 2017-2025 (2020-21 excluded), trained on 2016+ films before each quarter.", "",
         f"{len(m)} films, {int(anch.sum())} anchored; {int(big.sum())} opened above $100M, {int((big & anch).sum())} of them anchored.", "",
         f"## Verdict: **{verdict}**", "",
         f"- (a) $100M+ openings, median actual ÷ forecast: v1 ×{A['big']:.2f}, v3 ×{B['big']:.2f} → v5 ×{C['big']:.2f} (needs ≤ ×1.47): {yn(a_ok)}",
         f"- (b) typical miss, all: v1 {A['all']:.1f}% → v5 {C['all']:.1f}% (needs no more than +0.3 points): {yn(b_ok)}; "
         f"2022-25: {A['recent']:.1f}% → {C['recent']:.1f}%",
         f"- (c) anchored films, typical miss: v1 {A['anch']:.1f}% → v5 {C['anch']:.1f}% (needs to improve): {yn(c_ok)}",
         f"- (d) selection check, top 10% of forecasts, median actual ÷ forecast: v1 ×{A['top']:.2f} → v5 ×{C['top']:.2f}",
         f"- Change in mean |log error| (v5 − v1): {point:+.4f}, 95% block-bootstrap CI [{lo:+.4f}, {hi:+.4f}]",
         f"- 2025Q4 values: d = {last.d:+.4f}, w = {last.w:.4f}", "",
         "## All variants (only v1, v3 and v5 count for the decision)", "",
         "| Variant | Typical miss | 2022-25 | Anchored films | $100M+ ratio | under-forecast | Top-10% ratio |", "|---|---|---|---|---|---|---|"]
    for v, s in S.items():
        L.append(f"| {v} | {s['all']:.1f}% | {s['recent']:.1f}% | {s['anch']:.1f}% | ×{s['big']:.2f} | {s['under']} | ×{s['top']:.2f} |")
    L += ["", "v5_best uses the family's best prior opening; v5_stretch adds the Amendment 9 stretch; v5_ridge blends with ridge.", "",
          "## 2026 sequels (illustration only: seen before the rule was adopted)", "",
          "| Film | Previous film | v1 (locked) | v5 | Actual |", "|---|---|---|---|---|"]
    log = pd.read_csv(ROOT / "forecasts/forecast_log.csv").merge(
        pd.read_csv(ROOT / "live_season/actuals.csv")[["title", "actual_m"]], on="title").merge(df[["film_id", "prev"]], on="film_id")
    for f in log[log.prev.notna()].itertuples():
        v5 = np.exp(last.w * (f.prev + last.d) + (1 - last.w) * np.log(f.forecast_m * 1e6)) / 1e6
        L.append(f"| {f.title} | ${np.exp(f.prev) / 1e6:.1f}M | ${f.forecast_m:.1f}M | ${v5:.1f}M | ${f.actual_m:.1f}M |")
    (ROOT / "docs/amendment13_results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
