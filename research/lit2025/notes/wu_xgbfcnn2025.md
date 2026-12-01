**## Citation**  
Wu, F., Sun, R., & Zhang, H. (2025). *Prediction of movie box office revenue based on the XGBoost‑FCNN model*. Article, posted August 26 2025. DOI: https://doi.org/10.21203/rs.3.rs‑7169537/v1  

**## Question and data**  
- **Target:** total box‑office gross revenue (continuous).  
- **Geography:** movies from the publicly available IMDb dataset (global).  
- **Period / Sample:** 7,668 movies (Kaggle IMDb data).  
- **Prediction timing:** not explicitly pre‑release; the model uses pre‑release attributes (budget, cast, director, genre, etc.) to predict the final gross, i.e., a post‑release revenue estimate rather than a one‑week‑ahead opening‑weekend forecast.  

**## Method**  
1. **Pre‑processing:** drop rows with missing *budget* or *gross*, mean‑impute *score*/*runtime*, log‑transform *gross* and *budget*, one‑hot/label encode categorical fields, standardize numerical features, create engineered features (e.g., budget_runtime_ratio).  
2. **Base learners:**  
   - **XGBoost** – hyper‑parameters tuned by Bayesian optimization (50 iters, 5‑fold CV).  
   - **FCNN** – three hidden layers, dropout, L2 regularization; hyper‑parameters tuned by a two‑stage strategy (improved particle‑swarm + Optuna Bayesian).  
3. **Ensemble:** weighted linear combination of the two models; weights (≈ 0.6667 XGBoost, 0.3333 FCNN) obtained by minimizing MAE with the SLSQP algorithm under positivity and sum‑to‑one constraints.  
4. **Evaluation metrics:** R², MAE, MAPE, MSE, RMSE on training, validation, and test splits.  

**## Main results**  
- **Test‑set performance (XGBoost‑FCNN):** R² = 0.7240, MAE = 0.7048, MAPE = 4.5858, MSE = 1.0678, RMSE = 1.0334.  
- **Training‑set performance:** R² = 0.7938, MAE = 0.5894, MAPE = 3.7191, MSE = 0.7056, RMSE = 0.8400.  
- **Compared models (test set):** XGBoost R² = 0.6916, FCNN R² = 0.6486, gradient_boost R² = 0.6880 (over‑fitting indicated by huge MAPE = 379.7546).  

**## Validation quality**  
- Data split: 68 % train, 17 % validation, 15 % test using a stratified 17:3 split followed by an 8:2 split of the training portion.  
- **Temporal leakage:** none; all features are available before release (budget, cast, etc.).  
- **Out‑of‑sample:** test set is held‑out but not a time‑based split; therefore performance may be optimistic for future releases.  

**## Limitations**  
- **Authors:** low‑budget films are under‑represented; missing key variables such as marketing budget and post‑release social‑media popularity (e.g., Douban); model struggles with extreme low‑revenue cases.  
- **Additional:** the dataset is global IMDb, not restricted to the US market; no explicit handling of competition, theater count, or opening‑weekend timing; the split is random rather than chronological, which could mask temporal drift.  

**## What our project could apply**  
- **Ensemble architecture:** adopt the weighted XGBoost + FCNN fusion (optimizing weights via SLSQP) to combine a strong tabular model with a deep learner for our US‑opening‑weekend task.  
- **Hyper‑parameter pipeline:** reuse Bayesian optimization for XGBoost and a particle‑swarm/Bayesian two‑stage search for the NN, leveraging Optuna for reproducibility.  
- **Feature‑engineering template:** log‑transform budget‑like monetary variables, standardize, and create interaction ratios (e.g., franchise‑history‑to‑budget).  
- **Validation improvement:** replace the random split with a rolling‑origin (time‑based) split to match our pre‑release forecasting horizon and avoid optimistic bias.  

*Overall, the XGBoost‑FCNN framework is directly transferable, but we must tailor the feature set (franchise, distributor, cast/director track records, competition, theater count, Wikipedia/Google Trends) and enforce a temporal out‑of‑sample test to meet our project’s pre‑release, US‑only focus.*