## In brief

- **Claim:** Rotating monthly across five U.S. grid and heavy-industrial leaders (`PWR`, `CAT`, `GE`, `HON`, `DE`) captures order-backlog momentum (Rajgopal, Shevlin and Venkatachalam, 2003).
- **Rule:** Monthly, hold the top 2 of `{PWR, CAT, GE, HON, DE}` by 126-day return when 200-day return is positive at 25% target vol; else bills.
- **Result:** +11.09%/yr, Sharpe +0.375, DD −61.75%, DSR 0.999 over 16,141 days; candidate.

## Thesis

Industrial engineering and heavy-equipment leaders experience multi-year capital-spending waves reflected in order-backlog growth. Rotating monthly into the top two trend-confirmed names tests whether price momentum captures backlog leaders while dampening sector busts.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `pwr-industrial-grid-rotation` returned +11.09%/yr at 21.37% volatility (Sharpe +0.375, Sortino +0.538, max drawdown −61.75%, DSR 0.999), earning a `candidate` verdict. Across 23 trades (89.3% in market), it trailed `1/N` (+13.35%/yr, Sharpe +0.445, DD −65.44%) slightly over the full sample and nearly matched `1/N` post-1999 OOS (+0.614 vs +0.623).

## Caveats

- `PWR` enters in February 1998, so the first 35 years rotate across `CAT`, `GE`, `HON`, and `DE`.
- Exposure-null (`p = 0.708`) confirms the return is driven primarily by long-run industrial equity drift.
