# VGSH versus SPY equity-and-Treasury safe harbor

## In brief

- **Claim:** Pairing U.S. equities (`SPY`) with negatively correlated short-term Treasuries (`VGSH`, `-0.166` corr) cushions bear markets (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `SPY` and `VGSH` using 126-day relative return, 200-day trend gate, and 10% target volatility.
- **Result:** 6.2% a year, Sharpe 0.43, max drawdown -28.0% over 1993-12-02 to 2026-12-24; candidate.

## Thesis

`VGSH` correlates at -0.166 with `SPY` while carrying only 1.39% annual volatility (`docs/tickers/VGSH.md`). Under Antonacci (2014) dual momentum, switching from `SPY` into `VGSH` when equity momentum fades tests whether short-term Treasuries cut equity drawdowns cleanly.

## Rule

At each monthly rebalance, rank `SPY` and `VGSH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1993-12-02 to 2026-12-24, net annual return is 6.17% at 9.70% volatility, giving a Sharpe ratio of 0.433 (Sortino 0.591) and cutting maximum drawdown from -49.41% (1/N buy-and-hold) to -28.01%. Deflated Sharpe ratio is 0.994 (candidate), though Romano-Wolf StepM does not pass and FF5 plus momentum alpha is -1.06% +/- 1.11% ($R^2 = 54.6\%$, market beta 0.39).

## Caveats

Because `VGSH` launched in November 2009, the 1993 to 2009 span trades `SPY` and Treasury bills only. Post-2013 out-of-sample Sharpe (0.518) trails 1/N buy-and-hold (0.899) because strong equity bull markets penalize monthly cash/bond switches.
