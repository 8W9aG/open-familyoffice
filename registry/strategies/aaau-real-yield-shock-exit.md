# AAAU out only after a real-yield shock

## In brief

- **Claim:** Exiting `AAAU` only during sharp 20-day 10-year TIPS yield surges preserves secular bullion returns while sidestepping rate shocks.
- **Rule:** Weekly, hold `AAAU` unless FRED `DFII10` rose more than 0.50 percentage points over 20 daily bars, else T-bills.
- **Result:** Net +14.07%/yr, Sharpe +0.69, max drawdown -35.0%; candidate.

## Thesis

Grounded in Erb and Harvey (2013), Barsky, Epstein, Lafont-Mueller, and Yoo (2021), and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). This replicates the repo's paper-traded `gold-real-yield-shock-exit` logic directly on lower-fee `AAAU` over its 2018 to 2026 lifespan.

## Result

Over 2018-08-21 to 2026-12-29 (2,100 bars), net return was +14.07%/yr at 17.45% volatility (Sharpe +0.694, Sortino +0.963, max drawdown -35.03%, 97.0% time in market) versus +13.69%/yr at 17.75% volatility (Sharpe +0.662, max drawdown -34.73%) for `AAAU` buy-and-hold. It passed DSR (0.977, `candidate`) and was the only `aaau-*` strategy to beat buy-and-hold on raw annual return and pass `after the source`, though it did not pass StepM.
