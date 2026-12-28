# PPA versus SPY defense-versus-market duel

## In brief

- **Claim:** Rotating between `PPA` and `SPY` tests whether defense excess returns capture fiscal-spending repricing cycles ahead of broad equities (Fisher and Peters, 2010; Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `PPA` and `SPY` using 126-day score, 200-day trend gate, and 15% target volatility.
- **Result:** 8.4% a year, Sharpe 0.52, max drawdown -32.0% over 1993-12-02 to 2026-12-28; candidate.

## Thesis

Fisher and Peters (2010) use defense-contractor excess returns over the broad market to identify unanticipated government spending shocks (`docs/literature/defense-stock-fiscal-shocks.md`). Yet `PPA` correlates at `0.843` with `SPY` (`docs/tickers/PPA.md`), leaving open whether monthly rotation adds net value after turnover.

## Rule

At each monthly rebalance, rank `PPA` and `SPY` by trailing 126-day return. Hold the stronger asset scaled to 15% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 1993-12-02 to 2026-12-28, net annual return is 8.39% at 13.31% volatility, yielding a Sharpe ratio of 0.516 versus 0.558 for 1/N buy-and-hold. Maximum drawdown falls from -56.35% to -31.97%, and DSR clears (0.998) as a candidate. However, the rule fails StepM and the shared pool (`null_p = 0.827`), posts negative FF5 plus momentum alpha (-0.67% +/- 1.51%, `55.4%` $R^2$), and trails post-2013 out-of-sample (0.635 vs 0.889).

## Caveats

`PPA` launched in October 2005, so the 1993 to 2005 prefix reflects `SPY` trend following only. High `PPA`/`SPY` correlation limits cross-sectional rotation dispersion.
