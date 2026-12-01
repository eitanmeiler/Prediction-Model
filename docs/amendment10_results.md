# Amendment 10 results: Google Trends backtest

Rules: HYPOTHESES.md Amendment 10 (committed 4a39d58 before this script). CatBoost + attention at T-7, rolling quarterly 2017-2025 (2020-21 excluded), trained on 2016+ films before each quarter.

Trends coverage: 1011 of 1774 test-period films; topic-matched 688.

## Verdict: **FAIL**

- (a) $100M+ openings, median actual ÷ forecast: base ×1.76 → trends ×1.73 (pass needs ≤ ×1.61 and ≥ 0.15 better)
- (b) typical miss, all: 33.4% → 34.6% (pass needs no more than +0.3 points); 2022-25: 35.5% → 36.5%
- (c) selection check, top 10% of forecasts, median actual ÷ forecast: ×1.11 → ×1.10
- Change in mean |log error| (trends − base): +0.0045, 95% block-bootstrap CI [-0.0071, +0.0176]

## All variants (secondary rows are reported only, not used for the decision)

| Variant | Typical miss | 2022-25 | $100M+ ratio | under-forecast | Top-10% ratio |
|---|---|---|---|---|---|
| base | 33.4% | 35.5% | ×1.76 | 40/42 | ×1.11 |
| trends | 34.6% | 36.5% | ×1.73 | 38/42 | ×1.10 |
| ridge | 35.7% | 36.6% | ×1.95 | 37/42 | ×1.08 |
| ridge_trends | 36.0% | 38.6% | ×1.63 | 37/42 | ×1.06 |
| base_stretch | 33.3% | 34.9% | ×1.62 | 36/42 | ×1.05 |
| trends_stretch | 34.6% | 36.4% | ×1.73 | 37/42 | ×1.02 |

Topic-matched films only (secondary):

| Variant | Typical miss | $100M+ ratio | n |
|---|---|---|---|
| base | 33.0% | ×1.77 | 593 |
| trends | 32.0% | ×1.69 | 593 |
