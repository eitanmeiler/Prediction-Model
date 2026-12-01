## Citation  
Aidan Gerber. *The Gerber Method: Using Multipliers for Daily Box Office Prediction*. May 20 2025. Rice University, Professional Master of Statistics (MSSTAT) program (student project).

## Question and data  
- **Prediction target:** Daily domestic box‑office gross (U.S. + Canada) for each film over its theatrical run.  
- **Market/country:** United States & Canada (domestic).  
- **Time span:** Movies released 2015 – 2025 (data scraped from The Numbers, TMDb, IMDb, etc.).  
- **Sample size:** > 3,000 movies.  
- **Prediction timing:** Opening‑day forecast (pre‑release) using only publicly available features; thereafter the model updates predictions daily as new box‑office data become available (post‑release).

## Method  
1. **Feature set** – budget, franchise flag, Wikipedia page‑views, YouTube trailer views, genre, MPAA rating, source, production company/country/language, release type, theater count, TMDB popularity, etc.  
2. **Comparable movies** – K‑nearest‑neighbors (K = 8) on 12 weighted features; distance weights tuned via randomized grid search.  
3. **Multipliers** –  
   * **Seasonal/holiday multipliers** derived from median daily gross adjusted for weighted budget + theater count.  
   * **Weekly multipliers** – median week‑over‑week drop of comps, applied geometrically.  
   * **Daily multipliers** – median daily change by day‑of‑week (Table 2).  
4. **Opening‑day model** – robust linear regression (Huber loss) with formula:  

   `opening_day = 0.0719·budget + 0.5205·wiki_views·(1‑in_franchise) + 7.7492·wiki_views·in_franchise + 4.967e‑08·wiki_views·yt_views`  

5. **Recursive prediction** –  

   `rev_{n+1} = rev_n × weekly[1/7]^n × daily_{n mod 7} × seasonal_{date,n+1}/seasonal_{date,n}`  

   (Equation 3 in the paper).  

## Main results (quoted exactly)  
- Median weighted mean absolute percentage difference (WMAPD) = **0.2** (abstract).  
- Opening‑day robust regression R² = **0.46** (Figure 7).  
- Transformer One (1‑day): **WMAPD = 10.17 %**, **MAPD = 10.94 %**; 14‑day: **WMAPD = 54.72 %**, **1‑day = 27.18 %**, **7‑day = 12.59 %**, **14‑day = 7.55 %** (Figure 42).  
- Captain America : Brave World (1‑day): **WMAPD = 11.34 %**, **MAPQ = 25.80 %** (Figure 38).  
- The Wild Robot (1‑day): **MAPD = 12.92 %**, **MAPE = 29.67 %** (Figure 43).

## Validation quality  
- Test set consists of the **200 most recent releases** (temporal hold‑out).  
- No post‑release features are used for the initial forecast; only opening‑day gross and static movie attributes.  
- Daily updates rely on newly observed box‑office data, which is permissible because predictions are re‑estimated each day.  
- Random‑grid search for KNN hyper‑parameters performed on the same temporal split, minimizing leakage risk.

## Limitations  
- **Authors**: under‑forecast of very large openings (e.g., $100 M+ films) due to lack of presale information; limited ability to model theater‑count expansions for limited releases; no awards, competition, drive‑in, or special‑engagement effects; seasonal multipliers are genre‑agnostic; previews only affect opening‑day gross.  
- **Additional**: reliance on daily gross from The Numbers may introduce reporting delays; KNN comps may be sparse for novel franchise/genre combinations; linear opening‑day model may not capture nonlinear hype spikes.

## What our project could apply  
- Use the same **public‑data feature set** (budget, franchise flag, Wikipedia/YouTube views, TMDb metadata) as a baseline.  
- Adopt the **KNN‑comp + multiplier** framework for daily forecasting after release.  
- **Address the under‑forecast issue** by adding a presale‑proxy feature (e.g., ticket‑pre‑sale aggregates from secondary markets) or by incorporating Polymarket/BoxOffice Pro price signals as additional covariates.  
- Extend **seasonal multipliers** to be genre‑specific (e.g., horror‑fall, summer‑action).  
- Incorporate **competition** (simultaneous releases) and **award‑prediction** signals for long‑run legs.  

These adaptations would let our project leverage the Gerber Method’s strengths while mitigating its most critical weaknesses.