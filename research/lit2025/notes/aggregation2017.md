## Citation  
Court, D., Gillen, B., McKenzie, J., & Plott, C. R. (2015). *Two Information Aggregation Mechanisms for Predicting the Opening Weekend Box Office Revenues of Films: Boxoffice Prophecy and Guess of Guesses*. Social Science Working Paper 1412 (December 28, 2015).

## Question and data  
- **What is predicted:** Opening‑weekend box‑office revenue (in Australian dollars).  
- **Market/Country:** Australia.  
- **Years / sample:** Field tests in 2006, 2008, 2010, 2012; 77 films, 118 forecasts, 37 sessions, 167 participants.  
- **Prediction timing:** Pre‑release (participants made forecasts before the film opened).

## Method  
Two Information‑Aggregation Mechanisms (IAMs) were field‑tested:  

1. **Boxoffice Prophecy (BOP)** – a parimutuel‑style ticket market.  
   - Revenue range partitioned into 16 “buckets”.  
   - Participants receive a synthetic budget of 500 Francs per film and purchase tickets in any bucket; ticket price rises over time to deter last‑minute waiting.  
   - The final ticket distribution yields a probability distribution over box‑office outcomes.  

2. **Guess of the Guesses (GOG)** – a “guessing‑game”.  
   - Each participant submits a single anonymous numeric guess.  
   - The prize goes to the guess closest to the median of all other guesses.  

Participants were mainly film‑school students (10–20 per session) plus a few industry professionals. No real money was at stake; payouts were made in AUD after the film’s actual box office was known.

## Main results  
- “Except for ‘art house films’, the predicted distribution is indistinguishable from the actual revenues.”  
- “The second mechanism … tested well against data and contains information not encompassed by the first mechanism.”  
- Sample statistics: 77 films, 118 forecasts, 167 participants, total payments ≈ $62,000 AUD (Table 1).  

## Validation quality  
- Forecasts were generated **before** the films opened; actual revenues were observed later, providing a true out‑of‑sample test.  
- The study spans four non‑contiguous years, so the evaluation is temporally separated from model development.  
- Potential leakage: results of prior BOP exercises (ticket allocations and outcomes) were posted on the website, allowing participants to learn from past data.  
- No post‑release features (e.g., presale tickets) were used in the forecasts.

## Limitations  
- **Stated by authors:** small, inexperienced participant pool; limited to the Australian market; no systematic quantitative data available to participants; reliance on subjective intuition.  
- **Additional:** synthetic currency may not induce realistic risk‑aversion; bucket size and number fixed (16) regardless of film scale; modest sample size (77 films) limits statistical power; no mechanism to incorporate presale or marketing spend, leading to under‑forecasting of very large openings.  

## What our project could apply  
- The **BOP‑style parimutuel bucket market** could be adapted to the US market, using our free public features (franchise history, cast/director track records, Wikipedia views, Google Trends, etc.) as the information pool.  
- To address the known under‑forecast of blockbuster openings, we would augment the mechanism with **presale ticket data** (or a proxy such as advance‑sale Google Trends) and possibly increase the budget or introduce real monetary incentives to attract a larger, more expert participant pool.  
- The **GOG median‑guess** approach could be used as a lightweight backup when incentive‑compatible markets are infeasible, but would need a larger, more diverse sample to improve reliability.