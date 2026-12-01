# DRAFT: Amendment 11 (written 2026-11-30, before any past market price was compared with an outcome)

## Amendment 11 (2026-11-30): prediction markets as a third benchmark, probability scoring, and a paper ledger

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
