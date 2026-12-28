# PPA short-term weekly momentum

## In brief

- **Claim:** Weekly 21-day momentum should fail on `PPA` because raw returns show negative autocorrelation at lags 1, 5, and 21 (Jegadeesh and Titman, 1993).
- **Rule:** Hold `PPA` weekly at 15% target volatility when trailing 21-day return is positive, and hold three-month Treasury bills otherwise.
- **Result:** 2.5% a year, Sharpe 0.12, max drawdown -24.6% over 2006-01-31 to 2026-12-28; rejected.

## Thesis

`PPA` displays negative raw return autocorrelation at lag 1 (`-0.028`), lag 5 (`-0.014`), and lag 21 (`-0.033`) against a `0.014` standard error (`docs/tickers/PPA.md`). This rule serves as a deliberate falsification test: short-horizon trend chasing should suffer severe whipsaw and transaction-cost drag.

## Rule

At each weekly rebalance, compute `PPA` trailing 21-day return and 63-day realized volatility. Hold `PPA` scaled to 15% annualized volatility when trailing 21-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2006-01-31 to 2026-12-28, net annual return collapses to 2.51% at 10.64% volatility, yielding a Sharpe ratio of 0.121 versus 0.616 for buy-and-hold. The harness rejects the rule cleanly: DSR is 0.710, StepM fails, `null_p` is 0.998, and FF5 plus momentum alpha is -1.65% +/- 2.04%. Weekly turnover reaches 4.01% per day equivalent with 0.936 cumulative cost drag, confirming the negative-autocorrelation falsification hypothesis.

## Caveats

This strategy exists to verify that short-term trend chasing fails on mildly mean-reverting defense ETF returns and is not intended for live allocation.
