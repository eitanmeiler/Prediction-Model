# Literature review: box office prediction research, 2025-2026 (compiled 2026-11-30)

**Scope.** Google Scholar, "predicting box office" since 2025 (pages 1-2), plus four tighter searches: "box office"
prediction machine learning; "opening weekend" forecast; search data / Wikipedia / presales; out-of-sample / temporal /
leakage. About 35 relevant papers. About half the default query's hits were off-topic ("model predictive control" for
office buildings).

**How each paper was read.**
- Full text for 5: Leukel et al.; both Chao papers; Boksem et al.; Court et al.
- Abstract only for the rest.
- Free-model summaries are in `notes/`. Their key numbers were checked against the source text, and three errors were
  corrected below.

## The papers that matter for us

| Paper | What they did | Success | Failure / limitation | Relevance |
|---|---|---|---|---|
| **Leukel, Liu & Sugumaran 2026**, J. Revenue & Pricing Mgmt (pre-registered systematic review, 46 ML box office studies through 2024) | Coded abstracts for "spin" | Pre-registered (OSF), double-coded | **87% of abstracts report no performance metric. 43% use unsupported strong words** ("accurate", "superior"). One study claims a 4.1% MAPE. 11% treat correlation as accuracy. | **High**: how to write our paper |
| **Chao, Kim & Li 2026**, IEEE Trans. Multimedia ("Copycat vs. Original") | Multimodal transformer on 35,794 films (1920-2022), pre-release metadata, poster and TMDB keywords | −14.5% test loss vs random forest; keyword clusters +6.4%, copycat features +2% | **Random split, not temporal** (train and test mix all years). MAPE stays **52-57% for films above $100M**. | Medium: keyword and copycat features. It confirms the big-film gap persists even with rich features |
| **Chao, AnQi & Ma 2026**, Research Square preprint (decision-outcome validation) | Overseas grosses of 14 Chinese films (76 film-market pairs). Judged models on market-selection payoff, not only error | Walk-forward, region-out and film-out tests | "The accuracy-optimal and decision-optimal models diverge in 22 of 30 validation folds". Tiny sample. | **High**: backs Amendment 11 (scoring by decisions and money, not only error) |
| **Court, Gillen, McKenzie & Plott**, Caltech working paper 2015 / *Economic Theory* 2018 | Bucket-ticket prediction market and "guess of the guesses" game, Australia, 77 films | The market's probability spread was "indistinguishable from the actual revenues" except for art-house films | Small student pool. Play money, though winners were paid real cash. | **High**: the academic precedent for Amendment 11 |
| **Research Square 2026**, "Fake team, real sponsors" (F1 *The Movie*) | Used **Polymarket** opening-weekend odds as the measure of expectations, then stock returns of the film's sponsors | Probability of a >$55M opening rose from about 50% to 87% *during release day* | Single film | **High**: someone has already used Polymarket as an expectations benchmark. Markets move on release day, so our snapshot must stay pre-release (it does) |
| **Koçak 2025**, J. Revenue & Pricing Mgmt | Google Trends terms about going to the cinema → *total* daily top-10 North American revenue; LSTM vs XGBoost, SVR, ANN | Search interest "is a statistically significant driver"; LSTM best | Market-level, not per film. Full text paywalled. | **High**: Trends works at the *market* level, a fix for our stale market input |
| **Kim & Woo 2025**, Information Systems Review (Korea, KOBIS 2013-2024) | Pre-release static data, AutoML, plus Naver search trends | Search-trend data improved results; derived actor × distributor × genre combination features were key | Classification (hit bands), not revenue. Korean market. | Medium: independent support for Amendment 10, and for combination features |
| **Boksem et al. 2025**, J. Marketing Research | EEG while watching 161 trailers, 5 datasets | Gamma activity added signal out of sample (adjusted R² .53 → .57) | Budget alone explains about half the variance. EEG is costly. | Low (we can't use EEG). Lesson: an expensive signal adds little over the basics |
| **Gerber 2025**, Rice thesis | Daily box office from nearest-neighbour comparable films plus daily, weekly and seasonal multipliers | Uses Wikipedia views; notes about 30% of the last 500 films had Thursday previews | Mostly post-release, updating as data arrives | Low-medium: a preview flag is known before release |
| **Boehm 2026**, Claremont thesis | Opening-weekend "surprises" vs expectations → studio stock returns | Builds on Lehrer & Xie (2022) | — | Lead: **Lehrer & Xie 2022, *Management Science*** (combining econometrics with machine learning improves movie forecasts) is a key reference we haven't read |
| Mammadov 2025; Abdulrashid 2025 (explainable ML) | SHAP and other explanation tools on YouTube, TMDb, IMDb; pre-release social posts | Interpretable drivers | Social data we can't access for free | Low: we already report drivers |
| Jose 2025; Khilari 2025; Wu 2025; Shi & Gu 2026; Wu, Sun & Zhang 2025 | Generic transformer, XGBoost or ensemble papers | — | Mostly random splits, small or Chinese samples, error metrics missing from the abstract (exactly what Leukel describes) | Low |

## What the field does well, and badly

**What works.**
- Combining structured data with some measure of attention: search, social or trailer engagement.
- Explainable models.
- A few rigorous designs: walk-forward tests and pre-registration.

**Common failures.**
- **Random train/test splits.** The model "sees the future", and reported accuracy looks better than it is.
- **No error metrics in abstracts.**
- **Unsupported claims** ("accurate", "robust").
- **Post-release inputs** (reviews, opening week) presented as forecasting.
- **Total gross rather than opening weekend.**
- **No outside benchmark.** No study we found compares itself with industry forecasts or with markets.

**Where we stand.**
- Our design already avoids every common failure: rolling quarterly tests with no future data, locked-in forecasts,
  an industry benchmark, and now a market benchmark.
- That is the study's selling point. Our honest 33% typical miss is not comparable to the field's inflated claims, and
  the paper should say why.

## What we can apply, ranked

1. **Paper write-up: follow Leukel's checklist now** (no amendment needed).
   - Put the typical miss, with its confidence interval, plus the head-to-head result in the abstract.
   - Remove strong words not backed by a number.
   - Report unitless measures (median absolute percentage error, R², RMSE ÷ SD) and the mean and SD of openings.
   - Cite TRIPOD+AI as the reporting standard.
   - Add one paragraph explaining why our numbers look worse than published ones: temporal test, pre-release only,
     opening weekend.
2. **A "random-split" demonstration** (paper section, exploratory). Re-run our backtest with a random split and show
   how much it flatters accuracy. That turns the field's most common mistake into a measured result.
3. **Market-level search interest to replace the stale market input** (2027 candidate; maybe a mid-season amendment).
   - Koçak shows Trends terms about going to the cinema track total revenue.
   - Our current market input comes from a manually copied Box Office Mojo table that is six weeks stale.
   - A daily Trends series ("movie tickets", "movies near me", Fandango) is free, automatic and always current.
4. **Amendment 11 is on solid ground.** Cite Court et al. (market spread matches outcomes), "Fake team, real sponsors"
   (Polymarket as an expectations benchmark) and Chao et al. 2026 (decision quality ≠ accuracy). Add one decision metric
   per weekend: did we rank that weekend's openings in the right order?
5. **Amendment 10 has independent support** (Kim & Woo, Koçak). Don't over-read it: both are classification or
   market-level. Our pre-registered test is still the real answer.
6. **Feature candidates for the 2027 model**, each to be tested on 2026 films first:
   - TMDB keyword clusters (Chao: +6.4%);
   - a "copycat" similarity to recent hits (+2%);
   - combinations such as distributor × genre and director × distributor (Kim & Woo);
   - a Thursday-previews flag (Gerber);
   - budget where TMDB has it (Boksem: budget alone explains about half the variance in their sample).
7. **Read next:** Lehrer & Xie (2022, *Management Science*) on combining forecasts; McKenzie (2023, *J. Economic Surveys*)
   on movie economics.

## What none of them solve

No paper fixes the big-film problem with free data. Chao et al.'s rich multimodal model still misses $100M+ films by
about 52-57%. The only information that consistently helps on blockbusters comes from presales or markets: Court et al.,
the F1 *The Movie* study, and our own Hunger Games result. That supports the study's main conclusion.
