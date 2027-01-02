# TSLA credit-calm trend

## In brief

- **Claim:** Gating a 63-day volatility-managed `TSLA` trend rule on calm corporate credit spreads (`BAA10Y` at or below its 252-day mean) avoids financing-stress drawdowns with low market beta.
- **Rule:** Each month, hold `TSLA` at a 12% volatility target when its 63-day return is positive and `BAA10Y` is at or below its 252-day mean, holding Treasury bills otherwise.
- **Result:** Sharpe +0.60 and +7.1% a year, against buy and hold's +41.5% a year, from 2010 to 2026, with a drawdown of 13.9%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` — net `+7.12%/yr`, Sharpe `+0.60`, max drawdown `-13.93%`, DSR `0.993`, `Mkt-RF +0.093` (`backtests/tsla-credit-calm-trend.json`).
- **Horizon:** monthly
- **Universe:** `TSLA` (conditioned on FRED `BAA10Y`)

## Thesis

Automobile purchases rely heavily on consumer financing, and high-multiple growth equities contract sharply when corporate credit spreads widen (`docs/tickers/TSLA.md`). Combining a 63-day trend filter with a credit-calm gate (`BAA10Y` at or below its 252-day average) and 12% volatility targeting should isolate `TSLA`'s favorable risk-on regimes while avoiding credit-stress sell-offs, remaining uncorrelated with prior gold and Treasury strategies.

## How it trades

At each monthly rebalance, hold `TSLA` scaled by 63-day inverse volatility to a 12% annualized target when its 63-day return is positive and `BAA10Y` is at or below its trailing 252-day mean; otherwise hold three-month Treasury bills.

## What could go wrong

- `TSLA` can rally early out of credit-stress bottoms while `BAA10Y` remains above its 252-day average.
- Tight conditioning reduces time in market and may lower total return.

## The result

`candidate` over 2010-10-04 to 2026-12-31 (4,086 trading days): `+7.12%/yr` net at `8.92%` annual volatility, Sharpe `+0.60`, Sortino `+0.93`, and max drawdown `-13.93%` versus `-73.63%` for `TSLA` buy-and-hold (`+41.51%/yr`, Sharpe `+0.87`). DSR passes at `0.993`, StepM does not reject zero alpha, FF5+momentum alpha is `+4.37% ± 2.26%/yr` with `Mkt-RF +0.093` (`R² 0.086`), and post-2015 OOS Sharpe is `+0.80` (matching buy-and-hold's `+0.80`). Time in market is `38.3%`, mean gross exposure is `9.7%`, and max daily correlation to prior deep-dive flagships is `0.158`.
