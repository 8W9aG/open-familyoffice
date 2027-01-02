# TSLA yield-curve trend

## In brief

- **Claim:** Conditioning a 126-day volatility-managed `TSLA` trend rule on a steepening yield curve (`T10Y2Y` at or above its 63-day mean) avoids monetary-tightening drawdowns and captures right-tail rallies.
- **Rule:** Each month, hold `TSLA` at a 12% volatility target when its 126-day return is positive and `T10Y2Y` is at or above its 63-day mean, holding Treasury bills otherwise.
- **Result:** Sharpe +0.87 and +7.9% a year, against buy and hold's +40.0% a year, from 2011 to 2026, with a drawdown of 9.8%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` (StepM PASS) — net `+7.87%/yr`, Sharpe `+0.87`, max drawdown `-9.83%`, DSR `1.000`, `Mkt-RF +0.108`, post-2015 OOS Sharpe `+1.22` (`backtests/tsla-curve-steep-trend.json`).
- **Horizon:** monthly
- **Universe:** `TSLA` (conditioned on FRED `T10Y2Y`)

## Thesis

Long-duration founder-led growth equities suffer severe valuation compression during monetary tightening cycles when the Treasury curve flattens or inverts (`docs/tickers/TSLA.md`; Fahlenbrach 2009). Conditioning a 126-day `TSLA` trend rule on a steepening yield curve (`T10Y2Y` at or above its 63-day mean) with 12% volatility targeting should avoid tightening-cycle drawdowns while keeping equity beta low and orthogonal to prior strategies.

## How it trades

At each monthly rebalance, hold `TSLA` scaled by 63-day inverse volatility to a 12% annualized target when its 126-day return is positive and `T10Y2Y` is at or above its 63-day average; otherwise hold three-month Treasury bills.

## What could go wrong

- Bull-flattening rallies in growth equities can occur while `T10Y2Y` is below its 63-day mean.
- Reduced market exposure can limit statistical power over a 16-year sample.

## The result

`candidate` over 2011-01-04 to 2026-12-31 (4,022 trading days): `+7.87%/yr` net at `7.08%` annual volatility, Sharpe `+0.87`, Sortino `+1.44`, and max drawdown `-9.83%` versus `-73.63%` for `TSLA` buy-and-hold (`+40.02%/yr`, Sharpe `+0.86`). Both DSR (`1.000`) and StepM (`PASS` at 10% FWER) pass. FF5+momentum alpha is `+4.80% ± 1.83%/yr` with `Mkt-RF +0.108` (`R² 0.094`), and post-2015 OOS Sharpe jumps to `+1.22` over 2,765 days versus `+0.80` for buy-and-hold. Time in market is `31.0%`, mean gross exposure is `6.8%`, turnover is `0.78x/yr`, and max daily correlation to prior deep-dive flagships is `0.121`.
