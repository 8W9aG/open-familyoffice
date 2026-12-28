# PPA versus QQQ defense-versus-Nasdaq duel

## In brief

- **Claim:** Switching between `PPA` and `QQQ` pairs sovereign-budget defense equities with long-duration technology growth across rate and fiscal cycles (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `PPA` and `QQQ` using 126-day score, 200-day trend gate, and 15% target volatility.
- **Result:** 6.6% a year, Sharpe 0.41, max drawdown -25.2% over 2000-01-04 to 2026-12-28; candidate.

## Thesis

`PPA` held up during the 2022 tightening cycle (`-18.37%` drawdown) while long-duration technology (`QQQ`) fell sharply, whereas `QQQ` led during low-rate secular tech booms (`docs/tickers/PPA.md`). Monthly dual-momentum rotation tests whether pairing these two distinct macro regimes improves full-cycle risk-adjusted returns.

## Rule

At each monthly rebalance, rank `PPA` and `QQQ` by trailing 126-day return. Hold the stronger asset scaled to 15% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2000-01-04 to 2026-12-28, net annual return is 6.60% at 14.14% volatility, delivering a Sharpe ratio of 0.407 versus 0.349 for 1/N buy-and-hold. Maximum drawdown drops dramatically from -82.96% (dot-com collapse) to -25.24%. The strategy clears DSR (0.983) as a candidate, misses StepM and the shared pool (`null_p = 0.576`), records near-zero FF5 plus momentum alpha (+0.33% +/- 1.78%, `53.1%` $R^2$), and trails post-2013 out-of-sample (0.648 vs 0.982) as `QQQ` compounded relentlessly.

## Caveats

The 2000 to 2005 prefix reflects `QQQ` trend timing before `PPA` launched, which drives much of the full-sample drawdown advantage over buy-and-hold.
