# Limitations of current box office prediction research (paragraph for the paper's literature review)

*Built only from studies read in full (see `review.md`). Every figure was checked against the source text.*

Recent box office prediction research has five recurring limitations.

- **Reporting.** A pre-registered review of 46 machine-learning studies found that 87% of abstracts report no
  performance measure, and 43% describe models with strong or leading words that no number supports (Leukel, Liu &
  Sugumaran 2026).
- **Validation.** Test films are often drawn at random rather than in time order: a stratified random split across
  1920-2022 in Chao, Kim & Li (2026), and a random 17:3 split in Wu, Sun & Zhang (2025). Models are therefore
  evaluated partly on films released before the ones they learned from.
- **Error scale and timing.** Error is sometimes measured on a scale that makes it look small. Wu et al. report a MAPE
  of 4.59% alongside an MAE of 0.70 on log revenue. Headline accuracy can also depend on information that only exists
  after release: Gerber (2025) scores predictions made once the actual opening day is known.
- **Large films stay hard.** Even a 35,794-film multimodal model misses films grossing $100 million to $1 billion by
  about 57% (Chao et al. 2026). Costly signals such as trailer EEG add only modest out-of-sample information beyond
  basic film characteristics: adjusted R² rose from .53 to .57 (Boksem et al. 2025).
- **Benchmarks.** Studies rarely target the opening weekend, compare against industry forecasts, or lock predictions
  before outcomes are known.
  - Prediction markets have produced distributions close to outcomes, but in small or single-film settings: 77 films
    with student traders in Australia (Court, Gillen, McKenzie & Plott 2018), and one film in a thin market (Walkup,
    Cobbs & Jensen 2026).
  - The most accurate model is not always the most useful one: the two differed in 22 of 30 validation folds in Chao,
    AnQi & Ma (2026).

The present study addresses these limitations directly.

- **Timing and lock-in.** It forecasts the opening weekend 1-3 days before release, from free public data. Each
  forecast is committed to a public, timestamped repository before release and never edited.
- **Validation.** It is tested in time order: a rolling quarterly backtest (2017-2025) that never uses later films,
  followed by live films graded after release.
- **Benchmarks and scoring.** Each forecast is compared with the industry benchmark (Boxoffice Pro) and with
  prediction-market prices (Polymarket). Ranges are scored with a probability score, and accuracy is reported as the
  median absolute percentage error in dollars, with confidence intervals.
- **Pre-registration.** Every change is pre-registered as a dated amendment before it is tested.

The live sample remains small, and free data does not capture presales. The study can therefore measure, but not
eliminate, the gap on the largest releases.
