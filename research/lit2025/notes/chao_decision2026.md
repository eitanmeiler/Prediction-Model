## Citation  
Lu Chao, Xu AnQi, XiaoXi Ma. 2026. *When accuracy does not improve decisions: a decision‑outcome validation framework for cross‑regional box office forecasting*. Research Article. DOI: https://doi.org/10.21203/rs.3.rs-10573773/v1  

## Question and data  
- **Prediction target:** log of 12‑week cumulative overseas gross for a film‑market pair (used to rank markets for entry).  
- **Geography:** overseas territories of Chinese‑language films (18 territories, e.g., North America, Europe, East Asia).  
- **Period:** films released 2023‑2025.  
- **Sample size:** 14 Chinese films → 76 film‑market pairs → 265 weekly observations.  
- **Timing:** forecasts are generated **pre‑release** (or with an “early‑signal” version that may use the opening‑week observation).  

## Method  
- Proposes a **decision‑outcome validation framework**: models are evaluated by **top‑k market‑selection payoff** rather than only RMSE/MAE.  
- Uses **temporal walk‑forward holdouts**, plus **region‑out** (leave‑one‑region) and **film‑out** (leave‑one‑film) generalisation protocols; a random‑split control is also reported.  
- Five models compared:  
  - M0 = mean baseline,  
  - M1 = panel model with market fixed effects,  
  - M2 = elastic‑net regression,  
  - M3 = gradient‑boosting,  
  - M4 = decision‑aware ranking model (pairwise logistic loss + calibrated point predictions).  
- Decision policy: for a budget *k* (k = 1, 3, 5) select the *k* markets with highest predicted cumulative gross; payoff = sum of realized gross in selected markets.  
- Evaluation metrics: RMSE (accuracy), mean top‑k payoff, payoff share, hit‑rate, regret; statistical tests via paired bootstrap and Wilcoxon signed‑rank.  

## Main results  
- **Divergence:** “The accuracy‑optimal and decision‑optimal models diverge in 22 of 30 validation folds.”  
- **2025 temporal fold (3 releases):**  
  - Decision‑optimal model (M1) captures **89.3 %** of the achievable revenue share, accuracy‑optimal model (M4) captures **88.7 %**, boosting model (M3) captures **78.9 %**.  
  - Payoff gap between decision‑based and accuracy‑based selection is **$152,746** (≈ 1.57 % of achievable payoff).  
- **Fold‑level RMSE & payoff (excerpt from Table 3):**  
  - Fold 2025‑01‑01: best RMSE = 1.74 (M4); best payoff = 9.91 M (M1); accuracy‑optimal model ranks second on payoff (9.76 M).  

## Validation quality  
- **Out‑of‑sample in time:** temporal walk‑forward uses expanding windows; no future information leaks into training.  
- **Generalisation checks:** region‑out and film‑out protocols test transfer to unseen territories and new films.  
- **Leakage risk:** minimal; only an “early‑signal” variant may use the opening‑week observation, but the primary setup excludes post‑release data.  
- **Random split control** included for comparison, showing that random splits can hide