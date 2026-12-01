## Citation  
Boksem, M., van Diepen, R., Eijlers, E., Boekel, W., & Smidts, A. (2025). *Do EEG metrics derived from trailers predict the commercial success of movies? A systematic analysis of five independent datasets.* Journal of Marketing Research, 62(4), 703‑720. https://doi.org/10.1177/00222437241309875  

## Question and data  
- **Prediction target:** Gross U.S. box‑office revenue (also examined opening‑weekend revenue in a supplemental analysis).  
- **Market/country:** United States.  
- **Time span / sample:** 161 movie trailers (k = 161) from five studies; box‑office revenues ranged $1.4 M–$333.2 M (median = $45.5 M, mean = $57.1 M, SD = $52.2 M).  
- **Prediction timing:** Pre‑release (EEG recorded while participants watched trailers; all predictors are available before the movie opens).  

## Method  
- **Data:** EEG recordings from 188 participants (n = 188) viewing 161 trailers; additional movie‑characteristic variables (budget, genre, star power, sequel/adaptation, self‑reported liking).  
- **EEG metrics:** Alpha, beta, theta, gamma power; alpha asymmetry; inter‑subject correlation (ISC); CBC (alpha‑band ISC).  
- **Modeling:** Linear mixed‑effects models with random intercept for study; restricted model (movie characteristics + liking) vs. models adding each EEG metric; forward selection to build final model.  
- **Out‑of‑sample test:** Five‑fold cross‑validation, each fold leaving out one of the five independent datasets; predictive accuracy measured by Pearson correlation between predicted and actual revenues; Hotelling’s test for dependent correlations.  

## Main results  
- **Self‑reported liking:** Alpha asymmetry (b = .15, t = 1.98, p = .050) and ISC (b = .24, t = 3.08, p = .003) were significant predictors; likelihood‑ratio χ²(2) = 13.34, p = .001, adjusted R² rose from .07 to .13.  
- **Commercial success:** Only gamma activity was significant (Table 4): estimate = 10.08, t = 3.82, p < .001. A model with gamma alone explained 34 % of variance. In the final model (Table 5) gamma remained the sole EEG predictor; likelihood‑ratio χ²(1) = 13.90, p < .001, adjusted R² increased from .53 to .57.  
- **Out‑of‑sample prediction:** Correlation r = .48 (movie characteristics + liking) improved to r = .57 when gamma was added; Hotelling’s t(145) = 2.85, p = .005.  
- **Baseline predictors:** Budget alone explained ~50 % of variance; genre (comedies) and budget were significant in the restricted model (Table 3).  

## Validation quality  
- **Temporal leakage:** None; all predictors (EEG, budget, genre, star power, self‑reported liking) are pre‑release.  
- **Out‑of‑sample:** Five‑fold cross‑validation across independent studies (temporal split not applicable, but studies are distinct).  
- **Leakage risk:** Minimal; no post‑release features used.  

## Limitations  
- **Authors:** Small per‑study sample sizes, inability to compute power‑based EEG metrics for Study 5, potential confounds (color, saturation, length) ruled out but still possible unmeasured factors, reverse‑inference problem.  
- **Additional:** Generalizability limited to settings where EEG can be collected; EEG data are costly and not publicly available, unlike the free data used in our project.  

## What our project could apply  
The paper demonstrates that a neural metric (gamma activity) can improve box‑office forecasts, but it requires EEG data that are not part of the free public data we intend to use. Consequently, **nothing** from this study can be directly incorporated into our pre‑release forecasting pipeline based on franchise history, distributor, cast/director records, competition, market level, theater count, Wikipedia page views, and Google Trends.