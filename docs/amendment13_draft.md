## Amendment 13 (DRAFT, 2026-12-21): a franchise anchor for sequels. Written before any anchor result was computed

**Status: draft.** Not adopted until the student approves it. On approval it is appended to HYPOTHESES.md unchanged
(apart from this status line) and committed before `analysis/amendment13_anchor_backtest.py` is written.

**Why.** The model still misses the biggest openings by multiples. *Avengers: Doomsday* (Dec 18) was locked in at
$95.8M (v3 $113.5M) and opened at about $365M; *Dune: Part Three* was locked in at $46.8M (v3 $50.6M) and opened at
about $78M. Amendment 9 showed why franchise *inputs* do not help: the model shrinks toward typical films and made
little use of a franchise's prior openings (variant A, rejected). This amendment tests a different route: a separate,
very simple forecaster for sequels, built directly from the previous installment's opening, then blended with the
model.

**Disclosure.** The idea came from seeing the Dec 18 results (Doomsday ≈ *Endgame*'s $357M opening; Dune 3 ≈ *Part
Two*'s $82.5M). The 2026 films are therefore not evidence for or against it. They are reported as illustration only.
The confirmatory test is the 2017-2025 backtest below, whose results nobody has seen.

**Which films (fixed now).** A film is *anchored* if it has at least one earlier film in its franchise family that
opened in 800+ theaters with an opening of $1M or more. Franchise family = TMDB collections linked by a shared title
prefix, exactly as `franchise_family()` in `analysis/amendment9_backtest.py` (frozen; no new links are added by hand).
Re-releases and event screenings are excluded, as in the model. All other films keep their v1 forecast unchanged.

**The anchor (fixed now).**
- `prev` = the opening of the most recent earlier film in the family (by release date).
- `anchor` = log(prev) + d, where d = the median of log(opening ÷ prev) over all anchored films released **before the
  quarter being forecast** (2010 onward; at least 50 such films, else no anchor that quarter).
- No other inputs, no inflation adjustment, no tuning.

**The blend (fixed now).** On the log scale, v5 = w · anchor + (1 − w) · v1. The weight w is fitted each quarter by
least squares on anchored films from earlier quarters only (their v1 backtest forecasts and anchors), clipped to
[0, 1]; w = 0 when fewer than 50 such films exist. Non-anchored films: v5 = v1.

**Test.** Same frozen procedure as Amendments 9 and 10: CatBoost + attention at T-7, rolling quarterly 2017-2025
(2020-21 excluded), trained on 2016+ films released before each quarter. Nothing about v1 changes.
- **Primary comparison:** v5 vs v3 (the current big-film remedy), and v5 vs v1.
- **Secondary (reported, never used for the decision):** anchor alone (w = 1) on anchored films; anchor from the
  family's *best* prior opening instead of the most recent; v5 with the Amendment 9 stretch on top; ridge in place of
  CatBoost.

**Outcomes and decision rule (fixed now).**
- (a) Big films: median actual ÷ forecast for openings above $100M. Baselines: v1 ×1.76, v3 ×1.62.
- (b) Overall typical miss (median |actual ÷ forecast − 1|), 2017-2025 and 2022-2025. Baseline v1 33.4%.
- (c) Anchored films only: typical miss, v5 vs v1.
- (d) Selection check: median actual ÷ forecast for the 10% of films with the highest *forecasts*.
- **Pass:** (a) ×1.47 or lower (at least 0.15 better than v3) **and** (b) overall no more than 0.3 points worse
  than v1 **and** (c) anchored films improve.
- **Strong pass:** pass, and (b) overall improves on v1, with a 95% confidence interval that excludes zero (block
  bootstrap by quarter on the per-film change in absolute log error, 2,000 draws, seed 0).
- **Fail:** anything else. Reported as a fail, with the numbers; v5 is not used.

**What happens with the result.**
- v1 stays the official record whatever happens. Nothing already logged changes.
- If it **passes**, a **v5** forecast is locked alongside v1, v2, v3 and Combined from the first opening at least 3
  days after the result is committed. d and w are frozen at their values from the last backtest quarter (2025Q4) and
  not refit during the season. The site shows v5 under this amendment.
- The 2026 sequels already graded (*Sunrise on the Reaping*, *Violent Night 2*, *Focker-in-Law*, *Avengers:
  Doomsday*, *Dune: Part Three*, and any other anchored 2026 film) are reported as illustration only, labelled as seen
  before the rule was written.
- If it **fails**, the paper says so, and the big-film gap stays the study's main stated limitation.

**Script.** `analysis/amendment13_anchor_backtest.py`, written only after this amendment is committed. The commit order
(amendment, then script, then results) is the proof that the rules came first.
