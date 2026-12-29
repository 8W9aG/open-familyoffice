# VGIT volatility-managed intermediate Treasury trend

## In brief

- **Claim:** Holding intermediate Treasuries (`VGIT`) only when trailing trend is positive dodges prolonged rate-hike drawdowns (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Monthly rebalance into `VGIT` scaled to 6% target volatility when 200-day return is positive, holding Treasury bills otherwise.
- **Result:** 1.8% a year, Sharpe 0.09, max drawdown -6.7% over 2010-10-04 to 2026-12-28; rejected.

## Thesis

`VGIT` suffered an unrecovered 16.05% drawdown from August 2020 through October 2022 (`docs/tickers/VGIT.md`). Applying a 200-day time-series momentum gate with volatility targeting tests whether simple trend following preserves intermediate Treasury carry while avoiding tightening cycles.

## Rule

At each monthly rebalance, check whether `VGIT`'s trailing 200-day return is positive. Hold `VGIT` scaled by trailing 63-day volatility to a 6% annualized target when positive, and hold three-month Treasury bills otherwise.

## Results

Over 2010-10-04 to 2026-12-28, net annual return is 1.85% at 2.84% volatility, giving a Sharpe ratio of 0.095 (Sortino 0.135) and cutting maximum drawdown from -16.56% (buy-and-hold) to -6.69%. It beats buy-and-hold Sharpe (-0.052) and stays in the market 52.0% of days, yet fails the deflated Sharpe gate (DSR 0.649, StepM false, rejected). FF5 plus momentum alpha is +0.82% +/- 0.66% ($R^2 = 10.7\%$, market beta -0.046).

## Caveats

The 200-day lookback reacts slowly to sharp FOMC pivots and whipsaws during range-bound yield regimes. Exposure-null p-value is 0.325, showing that trend timing on `VGIT` alone lacks statistical separation from random exposure.
