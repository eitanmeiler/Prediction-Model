## Citation  
Walkup, B., Cobbs, J., & Jensen, J. (2026). *Fake team, real sponsors, unexpected returns: Prediction and stock market responses to authentic brand integration in F1 The Movie*. Research Article. https://doi.org/10.21203/rs.3.rs-11495833/v1  

## Question and data  
- **Prediction target:** Not a forecast; the study investigates how a film’s opening‑weekend performance relative to expectations influences the stock returns of brands authentically integrated in the movie.  
- **Market/Country:** U.S. equity market (stock prices of seven publicly‑traded firms).  
- **Time frame:** Film released June 27 2025; event windows span days –3 to +5 around release.  
- **Sample size:** 7 firms (Electronic Arts, Expensify, GEICO, Heineken, Mercedes‑Benz, SharkNinja, T‑Mobile).  
- **Timing:** Post‑release event study; expectations are derived from a Polymarket prediction‑market contract that existed before the film’s opening.  

## Method  
- **Expectation benchmark:** Hourly Polymarket contract prices (five outcome ranges) to infer market‑implied probability of a domestic opening > $55 M.  
- **Event‑study design:**  
  - **Abnormal returns (AR)** computed via two models:  
    - *Market‑Adjusted Returns Model*: ARₜ = Rₜ – Rₘₜ.  
    - *Market Model*: ARₜ = Rₜ – (α̂ + β̂·Rₘₜ).  
  - Estimation window of 250 trading days for α̂, β̂.  
  - Cumulative abnormal returns (CAR) summed over specified intervals; averaged across firms to obtain cumulative average abnormal returns (CAAR).  
- **Statistical tests:** Boehmer‑Musumeci‑Poulsen (BMP), Corrado‑Zivney (CZ), and Kolari‑Pynnönen (KP) adjustments for cross‑sectional correlation.  

## Main results  
- **Day 0 (release day) CAAR:** 1.88 % (Market‑Adjusted) and 1.51 % (Market Model).  
- **Opening‑weekend (0 to 1) CAAR:** 2.75 % (Market‑Adjusted) and 2.00 % (Market Model).  
- **Significance:**  
  - Day 0 CAAR significant at 95 % (BMP) and 90 % (CZ) for Market‑Adjusted; significant at 95 % (BMP & CZ) for Market Model.  
  - 0‑to‑1 CAAR significant at 99 % (BMP) and 95 % (CZ & KP) for both models.  
- **Pre‑release anticipation:** –3 to –1 CAAR = 1.81 % (Market‑Adjusted) significant at 99 % (BMP) and 95 % (Kolari).  
- **Median sponsor market‑cap gain:** ≈ $230 M.  

## Validation quality  
- **Out‑of‑sample:** The expectation benchmark (Polymarket) is formed before the film’s opening; abnormal returns are measured after the information event, avoiding leakage.  
- **Temporal split:** Event windows are defined relative to the release date; no post‑release features are used to construct expectations.  
- **Risk of leakage:** Minimal, aside from the inherent limitation of a single‑film case study.  

## Limitations  
- **Authors’ stated:**  
  1. Sample limited to seven firms and a single film; results may not generalize.  
  2. Cannot disentangle the effect of “authentic integration” from the film’s overall performance.  
  3. Polymarket contract thin and open‑ended, capturing timing better than magnitude.  
  4. Event studies do not measure realized cash flows; concurrent marketing activities may confound returns.  
- **Additional:** Small‑sample statistical power; reliance on a single prediction‑market platform.  

## What our project could apply  
- **Use of prediction‑market probabilities** (e.g., Polymarket) as an external, real‑time benchmark for expected opening‑weekend grosses, complementing our free‑public‑data model.  
- **Event‑study timing methodology** to align our forecast release dates with market‑implied expectation updates, enabling precise evaluation of forecast surprise.  
- **Statistical testing framework** (BMP, CZ, KP) for assessing significance of forecast errors when sample sizes are small.  

*If none of these align with our pipeline, the answer would be “nothing.”*