## In brief

- **Claim:** Holding `SMH` only under a positive Treasury yield curve avoids inverted-curve semiconductor recessions (Estrella and Mishkin, 1998).
- **Rule:** Weekly, hold `SMH` at 20% target vol when `T10Y2Y` is positive and 126-day `SMH` return is positive; else bills.
- **Result:** +5.76%/yr, Sharpe +0.344, DD −35.99%, DSR 0.961 over 6,550 days; candidate.

## Thesis

In `docs/tickers/SMH.md` Section 4, `SMH` averages −0.267% per day at 3.895% daily standard deviation when `T10Y2Y` is inverted under high VIX. Gating `SMH` on a positive 10y–2y spread alongside a 126-day uptrend tests whether macro cycle avoidance improves risk-adjusted returns.

## Result

From `2000-12-05` to `2026-12-23` (6,550 trading days), `smh-yield-curve-capex-filter` returned +5.76%/yr at 15.14% volatility (Sharpe +0.344, Sortino +0.477, max drawdown −35.99%, DSR 0.961), earning a `candidate` verdict. It cut max drawdown by 39.4 percentage points versus buy-and-hold `SMH` (−35.99% vs. −75.38%) across 54 trades while invested 57.6% of days, though full-sample Sharpe trailed buy-and-hold (+0.344 vs. +0.486).

## Caveats

- The 2022–2024 yield-curve inversion kept the rule sidelined during much of the early AI chip rally.
- Macro slope filters react slowly compared to price-based or volatility-based signals.
