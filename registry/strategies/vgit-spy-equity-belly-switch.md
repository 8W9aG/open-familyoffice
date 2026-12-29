# VGIT versus SPY equity-and-belly Treasury switch

## In brief

- **Claim:** Pairing U.S. equities (`SPY`) with negatively correlated intermediate Treasuries (`VGIT`, `-0.226` corr) dampens equity bear markets (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `SPY` and `VGIT` using 126-day relative return, 200-day trend gate, and 10% target volatility.
- **Result:** 5.8% a year, Sharpe 0.40, max drawdown -31.8% over 1993-12-02 to 2026-12-28; candidate.

## Thesis

`VGIT` correlates at -0.226 with `SPY` and rallies sharply during equity volatility spikes (`docs/tickers/VGIT.md`). Under Antonacci (2014) dual momentum, switching from `SPY` into `VGIT` when equity momentum fades tests whether intermediate duration cushions stock drawdowns cleanly.

## Rule

At each monthly rebalance, rank `SPY` and `VGIT` by trailing 126-day return. Hold the stronger ETF if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 10% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1993-12-02 to 2026-12-28, net annual return is 5.81% at 9.71% volatility, yielding a 0.396 Sharpe ratio (Sortino 0.540) and cutting maximum drawdown from -49.41% (1/N buy-and-hold) to -31.82%. Deflated Sharpe clears the bar at 0.989 (candidate), though Romano-Wolf StepM does not pass (false) and FF5 plus momentum alpha is -1.29% +/- 1.13% ($R^2 = 52.2\%$, market beta 0.338).

## Caveats

Because `VGIT` launched in November 2009, the 1993 to 2009 window trades `SPY` and Treasury bills only. Post-2013 out-of-sample gross Sharpe (0.434) trails 1/N buy-and-hold (0.911) because persistent equity bull markets punish monthly risk-off switches, and exposure-null p-value is 0.860.
