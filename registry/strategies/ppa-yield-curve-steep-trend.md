# PPA steep yield-curve trend

## In brief

- **Claim:** Restricting `PPA` to steep yield-curve regimes (`T10Y2Y > 0`) tests whether macro inversion warnings help or falsely sideline defense equities (Estrella and Mishkin, 1998).
- **Rule:** Hold `PPA` monthly at 15% target volatility when `T10Y2Y > 0` and trailing 200-day return is positive, and hold Treasury bills otherwise.
- **Result:** 5.4% a year, Sharpe 0.34, max drawdown -39.4% over 2006-09-05 to 2026-12-28; rejected.

## Thesis

Yield-curve inversions often precede recessions, yet defense procurement responds to geopolitical crises and sovereign budgets rather than short-term credit cycles (`docs/tickers/PPA.md`). Gating `PPA` on `T10Y2Y > 0` tests whether curve inversions protect capital or sideline the fund during inverted-curve re-armament expansions such as 2022 to 2024.

## Rule

At each monthly rebalance, check whether `FRED T10Y2Y` is positive and `PPA` trailing 200-day return exceeds zero. Hold `PPA` scaled to 15% annualized volatility when both hold, and hold three-month Treasury bills otherwise.

## Results

Over 2006-09-05 to 2026-12-28, net annual return is 5.44% at 13.40% volatility, producing a Sharpe ratio of 0.344 versus 0.622 for buy-and-hold and a -39.36% maximum drawdown. The harness rejects the strategy: DSR reaches 0.940, StepM fails, `null_p` is 0.958, and FF5 plus momentum alpha is negative (-0.68% +/- 2.44%). Time in market drops to 64.6%, confirming that the 2022 to 2024 curve inversion falsely sidelined `PPA` during strong defense gains.

## Caveats

Yield-curve inversions can persist for years while fiscal defense outlays expand, making `T10Y2Y` a poor macro gate for aerospace and defense equities.
