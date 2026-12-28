# Amendment 13 results: franchise anchor for sequels

Rules: HYPOTHESES.md Amendment 13 (committed ffa381e before this script). CatBoost + attention at T-7, rolling quarterly 2017-2025 (2020-21 excluded), trained on 2016+ films before each quarter.

894 films, 159 anchored; 42 opened above $100M, 22 of them anchored.

## Verdict: **FAIL**

- (a) $100M+ openings, median actual ÷ forecast: v1 ×1.76, v3 ×1.62 → v5 ×1.72 (needs ≤ ×1.47): NOT met
- (b) typical miss, all: v1 33.4% → v5 33.7% (needs no more than +0.3 points): NOT met; 2022-25: 35.5% → 35.7%
- (c) anchored films, typical miss: v1 29.1% → v5 32.9% (needs to improve): NOT met
- (d) selection check, top 10% of forecasts, median actual ÷ forecast: v1 ×1.11 → v5 ×1.17
- Change in mean |log error| (v5 − v1): -0.0016, 95% block-bootstrap CI [-0.0053, +0.0019]
- 2025Q4 values: d = -0.2296, w = 0.2680

## All variants (only v1, v3 and v5 count for the decision)

| Variant | Typical miss | 2022-25 | Anchored films | $100M+ ratio | under-forecast | Top-10% ratio |
|---|---|---|---|---|---|---|
| v1 | 33.4% | 35.5% | 29.1% | ×1.76 | 40/42 | ×1.11 |
| v3 | 33.3% | 34.9% | 29.1% | ×1.62 | 36/42 | ×1.05 |
| v5 | 33.7% | 35.7% | 32.9% | ×1.72 | 41/42 | ×1.17 |
| anchor_alone | 34.7% | 36.4% | 37.6% | ×1.62 | 40/42 | ×1.06 |
| v5_best | 33.4% | 35.2% | 29.3% | ×1.74 | 41/42 | ×1.13 |
| v5_stretch | 33.2% | 34.9% | 31.5% | ×1.61 | 37/42 | ×1.09 |
| ridge | 35.7% | 36.6% | 33.1% | ×1.95 | 37/42 | ×1.08 |
| v5_ridge | 35.4% | 36.4% | 33.3% | ×1.83 | 37/42 | ×1.09 |

v5_best uses the family's best prior opening; v5_stretch adds the Amendment 9 stretch; v5_ridge blends with ridge.

## 2026 sequels (illustration only: seen before the rule was adopted)

| Film | Previous film | v1 (locked) | v5 | Actual |
|---|---|---|---|---|
| Godzilla Minus Zero | $11.4M | $13.4M | $12.1M | $30.6M |
| The Hunger Games: Sunrise on the Reaping | $44.6M | $43.6M | $41.3M | $119.3M |
| Focker-in-Law | $30.8M | $22.6M | $23.1M | $25.6M |
| Violent Night 2 | $13.5M | $10.5M | $10.6M | $7.6M |
| Dune: Part Three | $82.5M | $46.8M | $51.2M | $78.0M |
| Avengers: Doomsday | $357.1M | $95.8M | $128.2M | $365.3M |
| The Angry Birds Movie 3 | $10.4M | $7.1M | $7.4M | $9.7M |
| Jumanji: Open World | $59.3M | $14.7M | $20.1M | $56.0M |
