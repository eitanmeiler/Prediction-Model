#!/usr/bin/env python3
"""Amendment 10: does Google Trends search interest close the big-film gap? Rules: HYPOTHESES.md Amendment 10.

Written after Amendment 10 was committed (4a39d58), before any Trends result was computed.
Primary: CatBoost + attention at T-7, rolling quarterly 2017-2025 (2020-21 excluded), trained on 2016+ films before
each quarter; v1 features vs v1 features + trend_level, trend_growth, trend_topic.
Secondary (reported, not used for the decision): ridge; the Amendment 9 stretch on top; topic-matched films only.
Output: docs/amendment10_results.md, data/processed/amendment10_predictions.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "models"))
from backtest import EXCLUDED_YEARS, catboost_model, ridge_model  # noqa: E402
from feature_sets import ATTENTION, checkpoint_features  # noqa: E402

TRENDS = ["trend_level", "trend_growth", "trend_topic"]
HINGE = np.log(25e6)


def trend_features():
    rows = []
    for f in sorted((ROOT / "data/trends/history").glob("*.csv")):
        d = pd.read_csv(f, parse_dates=["date", "release_date"])
        if d.empty:
            continue
        d["days_before"] = (d.release_date - d.date).dt.days
        r = lambda a, b: (lambda w: w.interest.sum() / w.anchor_interest.sum() if w.anchor_interest.sum() > 0 else np.nan)(
            d[(d.days_before <= a) & (d.days_before >= b)])
        rows.append({"film_id": d.film_id.iat[0], "trend_level": np.log1p(r(35, 7)),
                     "trend_growth": np.log1p(r(14, 7)) - np.log1p(r(35, 28)),
                     "trend_topic": float(d.kind.iat[0] == "topic")})
    return pd.DataFrame(rows)


def stretch(r, src, name):
    """Amendment 9 correction on top, fitted on earlier quarters only (as in amendment9_backtest.py)."""
    s, out = r[r.variant == src].sort_values("quarter"), []
    for q, g in s.groupby("quarter", sort=True):
        past = s[s.quarter < q]
        b = 0.0
        if len(past) >= 200:
            h = np.maximum(0, past.pred - HINGE)
            b = max(float((h * past.err).sum() / max((h * h).sum(), 1e-9)), 0.0)
        p2 = g.pred + b * np.maximum(0, g.pred - HINGE)
        out.append(g.assign(variant=name, pred=p2, err=g.actual - p2))
    return pd.concat(out)


def main():
    df = pd.read_csv(ROOT / "data/processed/model_table.csv", parse_dates=["release_date"])
    df["primary_genre"] = df["genres"].fillna("Unknown").str.split("|").str[0]
    tf = trend_features()
    df = df.merge(tf, on="film_id", how="left")
    d = df[df.in_model & ~df.year.isin(EXCLUDED_YEARS) & (df.year <= 2025)].copy()
    d["quarter"] = d.release_date.dt.to_period("Q")
    base_f = checkpoint_features("T-7") + ATTENTION
    out = []
    for q in pd.period_range("2017Q1", "2025Q4", freq="Q"):
        if q.year in EXCLUDED_YEARS:
            continue
        test, train = d[d.quarter == q], d[(d.release_date < q.start_time) & (d.year >= 2016)]
        if test.empty:
            continue
        preds = {"base": catboost_model(train, test, base_f), "trends": catboost_model(train, test, base_f + TRENDS),
                 "ridge": ridge_model(train, test, base_f), "ridge_trends": ridge_model(train, test, base_f + TRENDS)}
        for name, p in preds.items():
            out.append(pd.DataFrame({"film_id": test.film_id.values, "title": test.title.values, "year": test.year.values,
                                     "quarter": str(q), "variant": name, "pred": p, "actual": test.log_opening.values,
                                     "trend_topic": test.trend_topic.values}))
        print(f"  {q}: {len(test)} films", flush=True)
    r = pd.concat(out, ignore_index=True)
    r["err"] = r.actual - r.pred
    r = pd.concat([r, stretch(r, "base", "base_stretch"), stretch(r, "trends", "trends_stretch")], ignore_index=True)
    r.to_csv(ROOT / "data/processed/amendment10_predictions.csv", index=False)

    mape = lambda e: float(np.median(np.abs(np.exp(e) - 1)) * 100)
    big = set(r[(r.variant == "base") & (np.exp(r.actual) >= 100e6)].film_id)

    def stats(s):
        b = s[s.film_id.isin(big)]
        top = s[s.pred >= s.pred.quantile(0.9)]
        return {"all": mape(s.err), "recent": mape(s[s.year >= 2022].err), "big_ratio": float(np.exp(b.err.median())),
                "big_under": f"{int((b.err > 0).sum())}/{len(b)}", "top10_ratio": float(np.exp(top.err.median())), "n": len(s)}

    S = {v: stats(r[r.variant == v]) for v in ("base", "trends", "ridge", "ridge_trends", "base_stretch", "trends_stretch")}
    topic = set(r[(r.variant == "base") & (r.trend_topic == 1)].film_id)
    S_topic = {v: stats(r[(r.variant == v) & r.film_id.isin(topic)]) for v in ("base", "trends")}

    # block bootstrap by quarter: mean per-film change in |log error| (trends - base); negative = trends better
    a = r[r.variant == "base"].set_index("film_id")
    t = r[r.variant == "trends"].set_index("film_id").loc[a.index]
    delta = (t.err.abs() - a.err.abs()).groupby(a.quarter).agg(["sum", "count"])
    rng = np.random.default_rng(0)
    qs = delta.index.to_numpy()
    boots = []
    for _ in range(2000):
        pick = delta.loc[rng.choice(qs, len(qs), replace=True)]
        boots.append(pick["sum"].sum() / pick["count"].sum())
    point = float(delta["sum"].sum() / delta["count"].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])

    B, T = S["base"], S["trends"]
    passed = T["big_ratio"] <= 1.61 and (B["big_ratio"] - T["big_ratio"]) >= 0.15 and T["all"] <= B["all"] + 0.3
    strong = passed and T["all"] < B["all"] and hi < 0
    verdict = "STRONG PASS" if strong else "PASS" if passed else "FAIL"

    L = ["# Amendment 10 results: Google Trends backtest", "",
         "Rules: HYPOTHESES.md Amendment 10 (committed 4a39d58 before this script). CatBoost + attention at T-7, "
         "rolling quarterly 2017-2025 (2020-21 excluded), trained on 2016+ films before each quarter.", "",
         f"Trends coverage: {d.trend_level.notna().sum()} of {len(d)} test-period films; topic-matched {int((d.trend_topic == 1).sum())}.", "",
         f"## Verdict: **{verdict}**", "",
         f"- (a) $100M+ openings, median actual ÷ forecast: base ×{B['big_ratio']:.2f} → trends ×{T['big_ratio']:.2f} "
         f"(pass needs ≤ ×1.61 and ≥ 0.15 better)",
         f"- (b) typical miss, all: {B['all']:.1f}% → {T['all']:.1f}% (pass needs no more than +0.3 points); "
         f"2022-25: {B['recent']:.1f}% → {T['recent']:.1f}%",
         f"- (c) selection check, top 10% of forecasts, median actual ÷ forecast: ×{B['top10_ratio']:.2f} → ×{T['top10_ratio']:.2f}",
         f"- Change in mean |log error| (trends − base): {point:+.4f}, 95% block-bootstrap CI [{lo:+.4f}, {hi:+.4f}]", "",
         "## All variants (secondary rows are reported only, not used for the decision)", "",
         "| Variant | Typical miss | 2022-25 | $100M+ ratio | under-forecast | Top-10% ratio |", "|---|---|---|---|---|---|"]
    for v, s in S.items():
        L.append(f"| {v} | {s['all']:.1f}% | {s['recent']:.1f}% | ×{s['big_ratio']:.2f} | {s['big_under']} | ×{s['top10_ratio']:.2f} |")
    L += ["", "Topic-matched films only (secondary):", "", "| Variant | Typical miss | $100M+ ratio | n |", "|---|---|---|---|"]
    for v, s in S_topic.items():
        L.append(f"| {v} | {s['all']:.1f}% | ×{s['big_ratio']:.2f} | {s['n']} |")
    (ROOT / "docs/amendment10_results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
