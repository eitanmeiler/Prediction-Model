# Pre-registered hypotheses

Written **2026-10-12, before any historical data was collected or modeled.** Only the hypotheses below count as
confirmatory findings. Anything discovered later is labeled *exploratory* in the write-up. Changes to this file
after today must be added as dated amendments, never silent edits (git history is the audit trail).

## Definitions (fixed now)

- **Population:** US domestic theatrical releases that opened in **≥ 600 theaters**, 2010–2025. 2020 and 2021 are
  excluded from model training and reported separately (pandemic closures, same-day streaming releases).
- **Target:** log(domestic opening weekend gross, Fri–Sun). The sensitivity check uses the film's share of that
  weekend's total domestic gross, which removes ticket-price inflation and overall market size.
- **Periods:** *pre* = 2010–2019, *post* = 2022–2025.
- **Sealed holdout:** films released in **2025** are not looked at until the final evaluation run.
- **Forecast checkpoints:** T-28 days (no theater count), T-7 (theater count known), T-1 (reviews in).
- **Star power:** mean log opening of the top-3 billed actors' prior wide releases in the previous 5 years,
  computed only from films released before the forecast date. Animated films: set to missing, with a flag.
- **Pre-release attention:** English Wikipedia daily user pageviews (available from July 2015 onward).
- **Significance:** α = 0.05 with Holm correction across H1–H5. Report effect sizes and 95% CIs, not only p-values.

## Hypotheses

**H1: The star-power effect is smaller after 2020.**
In a ridge/OLS model of log opening that controls for franchise/sequel, genre, MPAA rating, release season and budget
tier, the star-power × post-period interaction is negative. Reported both **with and without** opening theater count,
because theater count is partly a consequence of star power.

**H2: Openings are less predictable after 2020.**
With the same feature set and the same rolling backtest, the median absolute log error at T-7 is higher for 2022–2024
than for 2016–2019.

**H3: Pre-release attention adds predictive value beyond traditional variables.**
Adding Wikipedia attention features (level and growth over T-28…T-8) reduces backtest error versus the
traditional-only model (2016–2024). **H3b:** the gain is larger in the post period.

**H4 (X-factor candidate): An existing fanbase predicts outperformance.**
For adaptations, pageviews of the *source IP's* Wikipedia article in the 365 days ending T-180 are positively
associated with the traditional model's residuals (actual minus predicted).

**H5 (X-factor candidate): Attention acceleration predicts outperformance.**
The ratio of film-page views at T-14…T-8 to views at T-28…T-22 is positively associated with residuals, beyond the
attention level itself.

## Exploratory (not confirmatory)

- The 2023 SAG-AFTRA strike period (actors could not promote films) is too small a sample for a formal test. It is a
  case study only.
- Error patterns by genre, studio, budget tier and original vs. adapted.
- Case studies of the 10 largest over- and under-performers.

## Live forecasts

- **The Cat in the Hat (2026), Nov 6, 2026:** the primary live test. Forecasts are frozen in git at T-7 and T-1.
  *Student's prior call (2026-10-12): it flops.* "Flop" is defined as an actual opening **below the lower bound of the
  model's 80% interval at T-7**.
- **Wild Horse Nine, Nov 6, 2026:** tracked as a side case. It is likely a limited/platform release, outside the
  model's population, so no confirmatory claim is made.
- All other theatrical releases from Oct to Dec 2026 in `tracker/watchlist.json` get forecasts if they open wide. A
  single film is an anecdote; the backtest is the real validation.

## Amendment 1 (2026-10-18), made before any historical data was collected

The free data route replaces licensed data, so two definitions change:
- **Population:** "opened in ≥ 600 theaters" becomes **widest release ≥ 600 theaters** (Box Office Mojo yearly
  tables, copied manually). Opening theater counts are not available for free.
- **Target source:** opening weekend gross is extracted from English Wikipedia article text
  (`pipeline/extract_openings.py`). Its error rate is measured on a random sample of about 40 films checked by hand
  against Box Office Mojo, and reported. If a licensed source (OpusData) becomes available, it replaces Wikipedia,
  and Wikipedia figures become a cross-check.

## Amendment 2 (2026-10-19), made before any modeling

Box Office Mojo's "In-year releases" tables include official **opening weekend gross and opening theater count**,
so Amendment 1's Wikipedia extraction is no longer needed:
- **Population:** films that **opened in ≥ 800 theaters** (BOM "Open Th"), 2010–2025. 800 is used instead of 600
  because the copied tables cover films down to 800 opening theaters in *every* year (2025's page stops at 800). That
  keeps the population definition identical across years. Re-releases are excluded; event cinema (concerts, Fathom
  one-night events, TV-episode screenings) is flagged and excluded from the main models.
- **Target source:** BOM opening weekend gross for all years (one source across the whole period, so a change
  between periods can't come from switching sources). Wikipedia extraction is kept only as an optional cross-check.

## Amendment 3 (2026-10-19), during development — before the sealed 2025 run

- **Budget removed** from all models: TMDB budgets are entered after release (leakage; see LIMITATIONS.md).
- **Star-power tests start in 2013** (2010-2012 is the burn-in for cast track records; data begins in 2010).
- **Market-share sensitivity target replaced** by year fixed effects (H1) and a "current market level" feature
  (models): weekend-total box office was not collected, so share of the weekend market can't be computed.
- **H3 model:** H3 was written without naming a model. Development results are reported for both ridge and
  CatBoost; the confirmatory run will report both, and the conclusion will not rest on picking the better one.
- **Development results so far** (2025 sealed): H1 not supported; H2 not supported once 2022 is excluded;
  H3/H3b supported for CatBoost (weakly for ridge); H4 borderline; H5 positive but misses the Holm threshold narrowly.

## Amendment 4 (2026-10-19) — new hypothesis H6, written before it was tested

Motivated by exploratory case studies (`docs/case_studies_dev.md`): faith and Spanish-language over-performers
are not captured by English-Wikipedia attention.

**H6: Community audiences are systematically under-forecast.** Films whose Box Office Mojo distributor is
faith-focused (**Angel, Affirm Films, Pure Flix Entertainment, Pure Flix / Quality Flix**) or Spanish-language
(**Pantelion Films**) have **positive mean residuals** in the traditional T-7 model (actual > forecast).
- *Exploratory check:* 2014-2025 backtest residuals (already seen data — descriptive only).
- *Confirmatory test:* **2026 releases only** (not yet seen at the time of writing): mean residual of flagged
  films > 0, one-sided, with the frozen T-7 model. If fewer than 8 flagged 2026 films exist, H6 is reported as
  "insufficient data", not tested.
- *Correction (same day, before any H6 computation):* the distributor list was reworded to the five names above;
  an earlier draft ambiguously mentioned Fathom Events and Kingdom Story Company.

## Amendment 5 (2026-10-20) — the breakout question, written before any of this was analysed

Motivation (seen, so these are hypotheses, not findings): 2026 breakouts from internet-native creators
(*Obsession* — Curry Barker; *Backrooms* — Kane Parsons; *Iron Lung* — Markiplier) and the community-audience
misses in `docs/case_studies_dev.md`.

### Community-audience classes (rules fixed now; the film list is built from these rules and frozen before testing)
- **C1 creator-native**: the film's director, writer or core IP began as self-published online work (YouTube
  channel, web series, online creepypasta/ARG/indie web game), documented by a sentence in the creator's or film's
  Wikipedia article. Studio adaptations of large commercial game franchises are not C1.
- **C2 game IP**: TMDB keyword "based on video game" (existing `src_game`).
- **C3 anime**: original language Japanese and genre Animation.
- **C4 faith audience**: distributor in the H6 list or TMDB keyword "christian" / "faith" / "religion" / "bible".
- **C5 Spanish-language / Latino audience**: original language Spanish or distributor Pantelion Films.

### Hypotheses
- **H7 (creator-native under-forecast):** C1 films have positive mean residuals (actual > forecast) in the frozen
  traditional T-7 model. *Exploratory* on releases before 2026-10-20 (the motivating cases are in that set).
  *Confirmatory* only on C1 releases after 2026-10-20 (one-sided test once ≥ 8 exist; until then reported as
  "insufficient data").
- **H8 (legs):** a "legs" model (log of domestic total ÷ opening, pre-release features + the opening itself) is
  improved by attention acceleration and community class (C1-C5) beyond traditional features: paired bootstrap
  gain in MAE, rolling quarterly backtest 2017-2025, films ≥ 10 weeks past release only. This relationship has not
  been examined before this amendment.
- **Breakout model (descriptive, not a hypothesis test):** probability that a film opens at ≥ 2× its traditional
  T-7 forecast; rolling backtest; reported with Brier score, ROC-AUC vs. the base rate, and a calibration table.
- *Clarifications (2026-10-20, before any H7/H8 computation):* a game IP is C1 only if it was self-published by a
  solo or small independent developer **and** its original creator is credited on the film (Five Nights at
  Freddy's yes; A Minecraft Movie no). The frozen C1 list with evidence and exclusions is
  `data/reference/creator_native_c1.csv`; 2026 titles enter the analysis once the 2026 box office table is loaded.
- *Correction to C4 (2026-10-20, before any H7/H8 or class-residual computation):* the keyword part of C4
  matched films *about* religion (e.g. The Book of Eli, Legion) rather than films made for faith audiences. C4 is
  now: faith distributor (H6 list) **or** an exact TMDB keyword "christian film", "christian faith" or "faith-based".

## Amendment 6 (2026-10-20) — after the breakout chapter's first results, before any post-release data was pulled

First results (`docs/breakout_results.md`): H8 not supported (pre-release signals don't predict legs); the
breakout classifier ranks above chance (AUC 0.68) but is not calibrated; creator-native **horror** films all opened
above forecast while non-horror creator films flopped (exploratory, n = 8).

- **H9 (word of mouth can be caught early):** post-release attention momentum — log(mean daily Wikipedia views,
  days +3..+9 after release) minus log(mean views, days T-7..T-1 before release) — improves the legs model
  (log total ÷ opening) beyond the opening weekend and traditional features. Test: rolling quarterly backtest
  2017-2025 (2016+ training), paired bootstrap MAE gain, ridge and CatBoost both reported, conservative p = the
  larger, α = 0.05. Use case: a "nowcast" of the final total nine days after release.
- **H7b (creator-native horror):** C1 films that are horror (TMDB genre) open above the traditional T-7 forecast.
  Exploratory on everything released before 2026-10-20 (it was suggested by those films). Confirmatory only on
  C1 horror releases after 2026-10-20 (≥ 5 needed; otherwise reported as insufficient data).

## Amendment 7 (2026-11-08): v2 adjustment and a combined forecast, written before the Nov 11 lock-ins

**Why.** In the live season so far, Boxoffice Pro's pre-release forecast was closer than ours on 3 of 4 graded films.
A backtest check (2022-2025, CatBoost + attention, T-7) found one blind spot, matching the Godzilla Minus Zero
miss: non-English films opening in 2,000+ theaters (Japanese anime and event releases) opened above our forecast
in 10 of 11 cases since 2017. A general "stretch" recalibration for film size was also tested. It made the 2024
and 2025 typical miss worse, so it is **not** adopted.

**v1 is unchanged and remains the official record.** Every locked forecast stays as logged. The following are
added, locked alongside v1 from the Nov 11 openings on:

1. **v2 = v1 × 1.37 for non-English films with a known opening theater count of 2,000 or more**; v2 = v1 for all
   other films. The 80% range is scaled by the same factor. The factor is exp(mean log error) of the 11 such
   films in the 2017-2025 T-7 backtest (95% CI 0.95-1.86), fixed now and never refit during the season. Note
   that its interval includes 1.0: it is a pre-registered correction, not an established effect.
2. **Combined = the geometric mean of v1 and Hollywood's midpoint** (Boxoffice Pro's last pre-release range, as
   recorded in `live_season/industry.csv` before release). It is computed only for films with a pre-release
   Hollywood row.

**Evaluation (descriptive; too few films for a confirmatory test).** Wide releases from Nov 11 to Dec 31, 2026,
graded on Sunday estimates or final numbers. Measures: the median miss |actual / forecast − 1| for v1, v2,
Combined and Hollywood; head-to-head counts; and 80%-range coverage for v1 and v2. Expectation, stated in
advance: Combined beats both v1 and Hollywood on median miss (H10). v2 differs from v1 only on qualifying
films, so it will be reported film by film.

## Amendment 8 (2026-11-17): a fair scorecard against Hollywood, written before the Nov 20 openings

**Why.** Our 80% range is about 4× wide (high ÷ low); Boxoffice Pro's is about 1.3-1.7×. "Inside the range" is
therefore not a fair contest: a range that wide is hard to miss, and Boxoffice Pro never states what share of
openings its range is meant to contain. Boxoffice Pro also has paid tracking surveys and presales and publishes a
few days before release; we use free public data and lock up to a week earlier (T-7, or T-28 for films whose
theater count was not out). This amendment fixes, before any further results, how the comparison is scored.
Nothing already logged changes.

**1. Range-inside counts are demoted to a calibration check.** Our 80% coverage is still reported (it tests
whether our ranges are honest), but never as a head-to-head result.

**2. Equal-width range test.** For every film with a pre-release Boxoffice Pro range, we build a *matched range*:
the same relative width as theirs (ratio r = high ÷ low), centred on our locked forecast F on the log scale:
F ÷ √r to F × √r. The head-to-head range result is: how many actual openings fall in our matched range vs. in
theirs. Same width, different centre, so this compares only who aimed better.

**3. Point forecasts stay the headline** (unchanged from the live log): median miss |actual / forecast − 1| and
film-by-film "closer" counts, ours vs. Boxoffice Pro's midpoint.

**4. The information gap is reported, not hidden.** Each film lists both forecasts' dates (days before release).
The claim this project makes is **not** "free data beats paid tracking." It is two measured questions:
- (a) *How big is the gap?* Our median miss ÷ Boxoffice Pro's median miss.
- (b) *Does free public data add anything they don't have?* This is Amendment 7's Combined test (H10): if the
  geometric mean of ours and theirs beats Boxoffice Pro alone, our model carries information their tracking
  misses. This is the result that counts most.

**Films covered.** Clean (pre-registered) set: wide releases opening **Nov 18 – Dec 31, 2026**, graded on Sunday
estimates or final numbers. Films through Nov 13 were already graded when this was written; they are shown with
the same measures but marked **retro** and kept out of the clean totals. Limited releases stay side cases.

## Amendment 9 (2026-11-23): the big-film ceiling. Two fixes tested, one adopted, written before the Nov 25 openings

**Why.** *The Hunger Games: Sunrise on the Reaping* (Nov 20) was locked in at $43.6M and opened at about $120M.
Two causes were found:

1. **Split franchises.** TMDB files the four original Hunger Games films (2012-15, $103-158M openings) and the
   prequels as two separate collections, so the franchise inputs saw only *The Ballad of Songbirds & Snakes* ($44.6M).
2. **A ceiling on big openings.** At T-7 the model under-forecast 40 of the 42 openings above $100M in 2017-2025, by a
   median of 1.76×. Tree models predict by averaging similar past films, so they rarely forecast beyond the
   typical big release.

**Backtest** (`analysis/amendment9_backtest.py`, `docs/amendment9_backtest.md`). CatBoost + attention at T-7, rolling
quarterly 2017-2025; every correction is fitted only on earlier quarters.

| Variant | Typical miss | 2022-25 | $100M+: actual ÷ forecast | Under-forecast |
|---|---|---|---|---|
| Current | 33.4% | 35.5% | ×1.76 | 40/42 |
| A: franchise family (best, mean and last prior opening across linked collections) | 34.0% | 35.9% | ×1.84 | 40/42 |
| B: top-end correction, err = b·max(0, log forecast − log $25M) | 33.3% | 34.9% | ×1.62 | 36/42 |

Applied to *Sunrise on the Reaping*: A $40.0M, B $46.8M, actual about $120M. **Neither fixes the miss.**

**Decision.**
- **A is rejected.** It made forecasts worse overall, and the model makes little use of a franchise's best opening
  even when it is correct.
- **B is adopted as v3 (approved by the student 2026-11-23), locked alongside v1, v2 and Combined from the Nov 25 openings on.** The rule is v3 = v1 ×
  exp(b · max(0, log v1 − log $25M)), with b = 0.126 fixed now from the 2017-2025 backtest errors and never refit
  during the season. That is ×1.07 at a $43.6M forecast and ×1.19 at $100M; forecasts under $25M are unchanged. The
  gain is small (−0.1 points overall, −0.6 points for 2022-25, 36 rather than 40 big films under-forecast), and it
  is reported as such.
- **v1 stays the official record.** Nothing already logged changes.

**What this establishes (for the paper).** The big-film gap is a gap in **information**, not in model tuning.
Events whose demand shows up in presales, book and social buzz look the same as ordinary franchise sequels to free
public signals: on Wikipedia, *Sunrise on the Reaping* matched *Ballad* almost exactly, and it accelerated more
slowly. The pre-registered **Combined** forecast (Amendment 7), which uses Hollywood's presale-informed projection,
is the remedy this study can test. It said $69.3M for *Sunrise on the Reaping*.

**Scope of v3.** b was fitted on CatBoost + attention errors at T-7. v3 is applied to whatever v1 forecast is logged;
for the rare film locked at T-28 (ridge, no theater count) the stretch is untested and is reported as such. v3 is a
fixed function of the locked v1, so it can be recomputed exactly from `forecasts/forecast_log.csv`; it is also
logged in `forecasts/forecast_log_v3.csv`.

**Also tested and not adopted (exploratory, from `data/processed/backtest_predictions.csv`, T-7, 2017-2025, 746 films).**
Blends of the ridge and CatBoost forecasts, because ridge extrapolates and trees do not:

| Variant | Typical miss | 2022-25 | $100M+: actual ÷ forecast |
|---|---|---|---|
| CatBoost + attention (v1) | 33.3% | 36.3% | ×1.76 |
| 50/50 blend with ridge | 32.9% | 36.3% | ×1.55 |
| Higher of the two when ridge > $50M | 33.8% | 36.3% | ×1.33 |

The "higher of the two" guard fixes most of the big-film bias but overshoots (Avengers: Endgame forecast $680M,
actual $357M) and makes the 85 films it touches worse (typical miss 26.9% → 32.8%); its threshold was also picked
after seeing the data. Neither blend is adopted mid-season. Both are candidates for the 2027 model, to be re-tested
on 2026 films that were not used to choose them.

**Next step (not part of this amendment).** The big-film gap is about information, so the next candidate input is a
free proxy for presales: Google Trends search interest before release. Daily logging of upcoming films starts
2026-11-23 (`tracker/track_trends.py`); the historical backtest will be pre-registered as its own amendment before
any result is seen.

## Amendment 10 (2026-11-25): does Google search interest close the big-film gap? Written before any Trends result was seen

**Adopted** with the student's approval on 2026-11-30, before any Trends result was computed.

**Why.** Amendment 9 found that the model under-forecasts big openings (40 of 42 openings above $100M in 2017-2025,
median ×1.76) and that the cause is missing information: demand that shows up in presales, not in our free inputs.
Google Trends search interest is the best free proxy for that demand. This amendment fixes, in advance, how it will be
tested, so that the result cannot be shaped by trying variants until one works.

**Data, frozen before analysis.**
- History: `data/trends/history/`, committed at 4bebdf6 (1,009 of 1,032 model films, 2016-2025, 2020-21 excluded).
  The 23 missing films may be fetched with the same script before the analysis runs; films still missing are left
  missing (CatBoost handles gaps). No film is dropped or re-fetched after any result is seen.
- Each file is the 63 days before release, US, daily, the film queried alongside the fixed anchor "Fandango".
- Search target: Google's film topic where one matched (title similarity ≥ 0.75, film year within 1 of release),
  otherwise the plain title (`data/trends/topics.json`: 688 topic, 321 title). The mapping is frozen as of this
  amendment. It may only be corrected for clear mismatches found by reading labels, before the analysis runs.
- Google scales each query to 0-100 over the whole window. The film ÷ anchor ratio does not depend on that scale, so
  ratios are comparable across films. The query window runs to release day, but only days up to 7 days before release
  are used (the T-7 rule). The later days affect integer rounding only.

**Inputs (exactly three, fixed now).** With r(a, b) = sum of film interest ÷ sum of anchor interest, days a to b
before release:
1. `trend_level` = log(1 + r(35, 7)): how much the film is searched relative to ticket-buying in general.
2. `trend_growth` = log(1 + r(14, 7)) − log(1 + r(35, 28)): whether interest is accelerating in the last weeks.
3. `trend_topic` = 1 if the film was matched to a topic, else 0, so the model can discount title-only matches.

**Test.** Same frozen procedure as the backtest and Amendment 9: CatBoost + attention at T-7, rolling quarterly
2017-2025 (2020-21 excluded), trained on 2016+ films released before each quarter.
- **Primary comparison:** v1 features vs v1 features + the three Trends inputs. Nothing else changes: no tuning, no
  feature selection.
- **Secondary (reported, never used for the decision):** the same with ridge; the Amendment 9 stretch applied on top;
  topic-matched films only.

**Outcomes and decision rule (fixed now).**
- (a) Big films: median actual ÷ forecast for openings above $100M. Baseline ×1.76 (Amendment 9 backtest).
- (b) Overall typical miss (median |actual ÷ forecast − 1|), 2017-2025 and 2022-2025.
- (c) Selection check: because (a) selects on the outcome, also report the median ratio for the 10% of films with the
  highest *forecasts*.
- **Pass:** (a) improves to ×1.61 or lower (at least 0.15 better) **and** (b) overall is no more than 0.3 points worse.
- **Strong pass:** pass, and (b) overall improves, with a 95% confidence interval that excludes zero. The interval
  comes from a block bootstrap by quarter on the per-film change in absolute log error, 2,000 draws, seed 0.
- **Fail:** anything else. It is reported as a fail, with the numbers, and Trends is not used.

**What happens with the result.**
- v1 stays the official record whatever happens. Nothing already logged changes.
- If it **passes**, a **v4** forecast (CatBoost + attention + Trends, trained exactly as in the test through 2025) is
  locked alongside v1, v2, v3 and Combined from the first opening at least 3 days after the result is committed.
  Its Trends inputs come from the daily snapshot (`data/trends/daily/`) dated 7 days before release, or the nearest
  earlier one. This would include *Avengers: Doomsday* and *Dune: Part Three* (Dec 18) if the test is finished by
  Dec 10.
- If it **fails**, the paper says so. The big-film gap then stays the study's main stated limitation, with Combined
  (Amendment 7) as the remedy that works.
- Either way, the result is a candidate input for the 2027 model and will be re-tested on 2026 films.

**Script.** `analysis/amendment10_trends_backtest.py` will be written after this amendment is committed. The
commit order (amendment, then script, then results) is the proof that the rules came first.

## Amendment 11 (2026-11-30): prediction markets as a third benchmark, probability scoring, and a paper ledger

**Adopted** with the student's approval on 2026-11-30. The rules were committed as a draft (a0120ed) before the retro check ran.

**Why.** Our forecast sees free public data, Hollywood's sees industry tracking, and a prediction market prices in
everything public plus traders with money at stake. Bracket markets also give a full probability spread, which lets
ranges be scored properly instead of by "inside or outside" (see Amendment 8). Kalshi lists no opening-weekend
markets (all 12,000 open events checked 2026-11-30). Polymarket does, and settles on the final Friday-Sunday domestic
gross (The Numbers, then Box Office Mojo), which is the figure this study grades on.

**Recording (read-only, no account, no trading by this study).**
- At every lock-in, `tracker/market_snapshot.py` saves the Polymarket event titled `"<film>" Opening Weekend Box
  Office`, if one exists, to `live_season/markets/`. The snapshot keeps each bracket's bounds, its displayed
  probability (mid), best bid, best ask and volume, plus the event's volume and taker fee. It is committed and pushed
  with the forecast, before release.
- Films without a market are noted as such. Companion events (for example "Higher Brackets") are recorded if present
  but are not used for scoring.

**Probabilities.**
- *Market:* each bracket's mid, rescaled so the brackets sum to 1.
- *Ours:* a log-normal distribution centred on the locked v1 forecast, with its spread taken from the locked 80% range:
  σ = (ln high − ln low) ÷ 2.563. The same is computed for v3, as a secondary result.
- Hollywood publishes a range with no stated coverage, so it is scored on its point miss only (as now), not on
  probabilities.

**Scoring (fixed now).**
- **Primary:** ranked probability score (RPS) over the ordered brackets. Lower is better; it rewards putting
  probability near the actual even when the exact bracket is missed.
- **Secondary:** log score, ln(probability given to the bracket the actual landed in), floored at ln 0.005.
- Each film is settled on the actual in `live_season/actuals.csv`, using the final figure once it exists.

**Paper ledger (fixed rule, notional money only).**
- For each bracket, YES costs the best ask and NO costs 1 − best bid. A position is taken when our probability beats
  that cost by at least 0.10: buy YES if p_ours − ask ≥ 0.10; buy NO if (1 − p_ours) − (1 − bid) ≥ 0.10. Only brackets
  priced between 0.03 and 0.97 qualify.
- Each position is a notional $100: shares = 100 ÷ cost, paying $1 a share if right. Polymarket's taker fee, if
  listed, is deducted.
- Positions are taken only in events with at least $10,000 traded. Smaller markets are scored but not traded.
- The ledger reports bets, profit or loss, and return. With so few films this season it is a demonstration, not
  evidence of an edge: no claim of an edge is made below 30 settled positions.

**Retro check (illustration only, not part of the test).** The same procedure is run on this season's earlier films
that had markets, using Polymarket's daily price history at our lock-in time in place of a live snapshot. Bid and ask
are set to the price ∓ 0.01, because history has no order book. These results are labelled **retro**.

**What "works" means for adopting this amendment.** The method passes if:
1. the market is found for each film that has one;
2. bracket bounds parse, with mids summing to between 0.9 and 1.1;
3. our probabilities sum to 1;
4. each graded film settles into exactly one bracket.

Profit is **not** a criterion: the ledger is adopted whether it wins or loses.

**Starts with:** the Dec 4 openings (*Violent Night 2*: scored; its market is below $10,000, so no positions). It
covers *Avengers: Doomsday* and *Dune: Part Three* on Dec 18. v1 stays the official record.

**Clarifications added after the retro check (2026-11-30). These concern eligibility only; no scoring rule or threshold changed.**
- Only markets on the 3-day Friday-Sunday opening are scored. *Focker-in-Law* and *Hexed* (Wednesday openers) had
  only 5-day markets, a different measure, so they are not scored.
- The "mids sum to 0.9-1.1" check applies to live snapshots. Daily price history records each bracket's last trade
  at a different time, so retro sums can drift (they ranged from 1.01 to 1.63). Retro results are illustration only.
- The retro check (`docs/amendment11_retro.md`) passed checks 1, 3 and 4 for all 6 films. Check 2 passed on every
  live snapshot.

## Amendment 12 (2026-11-30): evaluation and reporting standards from the 2025-26 literature. Written before any result below is computed

**Adopted** with the student's approval on 2026-11-30, before any of its results were computed.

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

## Amendment 13 (drafted 2026-12-21, adopted 2026-12-27): a franchise anchor for sequels. Written before any anchor result was computed

**Status: adopted.** Approved by the student 2026-12-27. The text below is the 2026-12-21 draft (commit 97c056c), unchanged.
The adoption note at the end was added on 2026-12-27, before the script was written or any anchor result computed.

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

**Adoption note (2026-12-27).**
- *More results seen since the draft.* The Dec 23-25 openings are now known: *Jumanji: Open World* (locked $14.7M, opened
  about $56M; previous film $59.3M) and *The Angry Birds Movie 3* (locked $7.1M, opened about $9.7M; previous film
  $10.4M), as Sunday estimates. The decision to adopt was made after seeing them. They are illustration only, like the
  other 2026 films. The 2017-2025 test is still uncomputed.
- *Details the draft left open, fixed now.* Only counts of qualifying films were looked at to settle them.
  1. A film counts as a previous film if its opening theater count is 800+, its opening is $1M+, it is not a re-release
     or event, and it opened at least 7 days before the film being forecast (the lag used by `franchise_family()`).
     Films from 2020-21 can be previous films.
  2. Collections are linked with `prefix()` and the linking step of `franchise_family()`, on the full film table.
  3. d uses every anchored film in the model table from 2010 on that was released before the quarter, 2020-21 included,
     because the draft names no exclusion.
  4. w is a no-intercept least-squares fit of (actual - v1) on (anchor - v1), using each earlier film's anchor as it was
     computed in its own quarter.
  5. v3 in the backtest is Amendment 9's variant B (stretch refitted each quarter on earlier errors), the source of the
     x1.62 baseline. Thresholds are applied to unrounded numbers.
