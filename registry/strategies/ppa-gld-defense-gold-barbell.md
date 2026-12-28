# PPA versus GLD defense-and-gold barbell

## In brief

- **Claim:** Pairing `PPA` with gold (`GLD`, 0.075 daily correlation) should combine defense-budget trends with geopolitical safe-haven protection (Antonacci, 2014; Caldara and Iacoviello, 2022).
- **Rule:** Monthly dual-momentum switch between `PPA` and `GLD` using 126-day score, 200-day trend gate, and 12% target volatility.
- **Result:** 9.7% a year, Sharpe 0.66, max drawdown -23.1% over 2005-10-04 to 2026-12-28; candidate.

## Thesis

Defense equities (`PPA`) and physical gold (`GLD`) share a near-zero `0.075` daily correlation (`docs/tickers/PPA.md`). Both respond to geopolitical stress through distinct channels: gold rallies during acute safe-haven panics while defense equities compound on multi-year procurement budgets.

## Rule

At each monthly rebalance, rank `PPA` and `GLD` by trailing 126-day return. Hold the stronger asset scaled to 12% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2005-10-04 to 2026-12-28, net annual return is 9.70% at 12.57% volatility, producing a Sharpe ratio of 0.659, the highest raw Sharpe across all ten `PPA` tests. Maximum drawdown drops from -33.88% to -23.05%, DSR reaches 0.999, and FF5 plus momentum alpha hits +5.66% +/- 2.42% (`15.8%` $R^2$, 0.20 market beta). However, the strategy fails StepM and the shared pool (`null_p = 0.248`) because 1/N buy-and-hold of `PPA` and `GLD` already compounds at 12.14% with a 0.756 Sharpe (0.932 post-2013 vs 0.761 for the switch).

## Caveats

Because `PPA` and `GLD` are nearly uncorrelated, static equal-weight holding captures both assets during simultaneous rallies, setting a high hurdle for winner-take-all monthly switching.
