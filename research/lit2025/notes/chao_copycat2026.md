## Citation  
Qin Chao, Eunsoo Kim, and Boyang Li. 2025. “Copycat vs. Original: Multi‑modal Pretraining and Variable Importance in Box‑office Prediction.” *IEEE Transactions on Multimedia*.

## Question and data  
- **Task:** Predict a movie’s total box‑office revenue (log‑10 transformed) before its release.  
- **Market/Country:** Implicitly U.S.‑centric (TMDB/IMDbPro data).  
- **Period & Sample:** 35,794 movies released 1920‑2022.  
- **Prediction timing:** Pre‑release (features are franchise‑release metadata: keywords, posters, budget, cast/crew, etc.).

## Method  
- Build a multimodal Transformer (BERT‑small size) that ingests textual tokens (keywords, cast/crew, genres, etc.) and visual features from a single movie poster.  
- **Two‑stage training:**  
  1. **Self‑supervised pre‑training** with (a) masked‑field prediction (MLM) and (b) visual‑grounding (VG) contrastive loss aligning keyword embeddings to poster object embeddings.  
  2. **Fine‑tuning** on box‑office revenue (Huber loss on log‑10 revenue).  
- Keyword preprocessing: fast‑Text + TF‑IDF embeddings → 350‑dim vectors → agglomerative clustering → 1,140 keyword clusters (features).  
- Additional “copycat” features: Jaccard similarity to blockbusters, copycat rank, franchise flag.  

## Main results  
- Visual‑grounding pre‑training **reduces test error by 14.5 %** compared with a strong Random Forest baseline.  
- **Table III (test Huber loss):**  
  - Random Forest = 0.3677 (+3.5 %);  
  - BERT‑small baseline = 0.3553;  
  - Long‑CLIP = 0.3213 (‑9.6 %);  
  - LLaVA‑1.5‑7B w/o poster = 0.3092 (‑13.0 %);  
  - LLaVA‑1.5‑7B with poster = 0.3028 (‑14.8 %);  
  - **Ours (MLM + VG) = 0.3037 (‑14.5 %).**  
- Adding VG pre‑training lowers loss from **0.3102 → 0.3037**.  
- On a post‑2023 test set (N = 789) our model outperforms LLaVA (0.7272 vs. 0.7406, **‑1.8 %**).  
- **Table V (MAPE after log‑10 reversal):**  
  - <$1 M = 46.582 % (3,698 movies);  
  - $1 M‑$100 M = 0.934 % (3,161 movies);  
  - $100 M‑$1 B = 0.571 % (326 movies);  
  - >$1 B = 0.522 % (11 movies).  
- Incorporating content variables yields up to **6.9 %** improvement (Table VII); copycat variables give **≈2 %** gain (Table VI).

## Validation quality  
- Data split: stratified (by “franchise movie” label) 70 % train / 10 % validation / 20 % test.  
- Split is **random across the 1920‑2022 timeline**, not a strict temporal hold‑out; thus test set contains movies from all years, which may leak future information (e.g., post‑2022 trends) into training.  
- No post‑release features (e.g., opening‑week sales) are used, so leakage from the target itself is avoided.

## Limitations  
- **Authors:** reliance on TMDB user‑generated keywords (sparse, noisy); missing keywords for less‑viewed movies; visual grounding limited to a single poster; dataset ends 2022, so recent market shifts are unseen.  
- **Additional:** random temporal split can over‑estimate performance on truly future releases; model still under‑performs for extreme‑high‑revenue films (no presale or social‑media buzz).  

## What our project could apply  
- **Adopt the two‑stage multimodal pipeline** (keyword clustering + visual grounding) to enrich our free‑public‑data feature set (keywords, posters).  
- **Use the copycat similarity and rank features** as additional predictors for opening‑weekend revenue.  
- **Leverage the Huber‑loss fine‑tuning** to handle the long‑tailed revenue distribution.  
- **Caveat:** to address the known under‑forecast of $100 M+ openings, we should augment the model with presale indicators (e.g., ticket‑sale aggregates, Google Trends) not present in this paper.