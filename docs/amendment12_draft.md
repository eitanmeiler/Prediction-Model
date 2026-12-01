# DRAFT: Amendment 12 (2026-11-30; not yet in HYPOTHESES.md, adopt only with the student's OK)

## Amendment 12: evaluation and reporting standards from the 2025-26 literature. Written before any result below is computed

**Why.** A full-text review of recent box office prediction studies (`research/lit2025/review.md`) found recurring
weaknesses:
- random rather than time-ordered test splits (Chao, Kim & Li 2026; Wu, Sun & Zhang 2025);
- error measures that look small because they are computed on log revenue (Wu et al. 2025 report a "MAPE" of 4.59%
  next to an MAE of 0.70 log units);
- headline accuracy that depends on information from after release (Gerber 2025 scores predictions made after the
  actual opening day is known);
- abstracts that omit error measures or overstate them (87% and 43% of 46 studies; Leukel, Liu & Sugumaran 2026);
- accuracy treated as the goal, though the most accurate model is not always the most useful one (they differ in 22
  of 30 test folds in Chao, AnQi & Ma 2026).

This amendment fixes, in advance, four measurements that show how our design avoids these problems, and the reporting
rules the paper will follow. **It changes no forecast and no model.** v1 stays the official record. These are
measurements, so there is no pass or fail.

**A. How much does a random split flatter accuracy?** Same features, model and training years as the frozen v1
procedure (CatBoost + attention, 2016+ films, test years 2017-2025 excluding 2020-21), with two test designs:
- (i) the existing rolling quarterly backtest (no future data);
- (ii) a random 80/20 split of the same films, stratified by year, seed 0, repeated over 20 seeds, reporting the
  median.

Report the typical miss, the $100M+ ratio and R² under each. The gap between (i) and (ii) is the measured cost of
the field's most common shortcut.

**B. How much does the choice of error scale flatter accuracy?** On the rolling backtest predictions, report the same
errors three ways:
- (i) our measure, median |actual ÷ forecast − 1|;
- (ii) MAPE on dollars;
- (iii) "MAPE" on log revenue, as used by Wu et al. 2025.

Also report RMSE ÷ SD of log openings, and the mean and SD of openings, as Leukel et al. recommend.

**C. A decision measure: do we put each weekend's openings in the right order?**
- For each weekend with at least two wide openings (2,000+ theaters), measure whether v1 ranked them in the actual
  order. Report the share of pairs ordered correctly and Kendall's τ.
- Backtest: rolling predictions, 2017-2025.
- Live: every weekend from Dec 4 to Dec 31, 2026, comparing v1, Hollywood's midpoint and, where every film has a
  market, the market's implied midpoint.
- This follows Chao, AnQi & Ma 2026: a model can be less accurate yet better for the decision that matters (which
  film wins the weekend).

**D. Do we miss where the market misses?** For live films with a Polymarket snapshot (Amendment 11), report:
- the correlation between our log error and the market's log error (actual vs the market's implied midpoint);
- the share of films where our miss and the market's miss point the same way.

A high overlap means our errors come from surprises nobody saw. A low overlap means the market had information we
lacked (presales). Walkup, Cobbs & Jensen 2026 use the market midpoint the same way, to measure surprise. Their own
caveat applies: thin markets, and open-ended top brackets, measure timing better than size.

**E. Reporting rules for the paper** (TRIPOD+AI and Leukel et al. 2026):
1. The abstract states the typical miss with a 95% confidence interval, the number of graded films, the head-to-head
   result against Hollywood, and the probability score against the market.
2. No "accurate", "robust", "superior" or similar word appears without the number that supports it.
3. Unitless measures (median absolute percentage error, R², RMSE ÷ SD) are reported alongside dollar errors.
4. Every reported result states whether it is pre-registered, exploratory or retro, and the date it was first
   committed.
5. Limitations are reported with the same prominence as results: free public data only, a small live sample, and the
   big-film gap.

**Outputs.**
- `analysis/amendment12_eval.py` (written after this amendment is committed);
- `docs/amendment12_results.md`;
- for C and D, a live table updated after each weekend.
