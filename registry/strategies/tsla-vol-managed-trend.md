# TSLA volatility-managed trend

## In brief

- **Claim:** Volatility-targeting `TSLA` to 12% with a 63-day trend gate preserves right-tail upside while slashing its 73.63% drawdown and keeping equity beta low.
- **Rule:** Each month, hold `TSLA` when its trailing 63-day return is positive, scaled by 63-day volatility to a 12% target, holding Treasury bills otherwise.
- **Result:** Sharpe +0.61 and +8.1% a year, against buy and hold's +41.5% a year, from 2010 to 2026, with a drawdown of 17.2%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` — net `+8.09%/yr`, Sharpe `+0.61`, max drawdown `-17.18%`, DSR `0.993`, `Mkt-RF +0.185` (`backtests/tsla-vol-managed-trend.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`

## Thesis

`TSLA` compounded at 39.55% a year from 2010-06-29 to 2026-12-31, but suffered 57.20% annual volatility and a 73.63% drawdown (`docs/tickers/TSLA.md`). Moreira and Muir (2017) show that scaling equity exposure inversely by realized volatility improves risk-adjusted returns, while Fahlenbrach (2009) documents long-horizon outperformance in founder-led firms. Holding `TSLA` only when its trailing 63-day return is positive and scaling to a 12% annualized volatility target should preserve right-tail upside while cutting drawdown and equity-market beta, with zero overlap with prior gold or Treasury strategies.

## How it trades

At each monthly rebalance, check whether `TSLA`'s trailing 63-day return is positive. If so, hold `TSLA` sized inversely by its trailing 63-day volatility to a 12% annualized target; otherwise hold three-month Treasury bills.

## What could go wrong

- Whipsaws in choppy sideways markets trigger monthly entry and exit drag.
- Capping volatility at 12% limits participation in sudden short-squeeze rallies.

## The result

`candidate` over 2010-10-04 to 2026-12-31 (4,086 trading days): `+8.09%/yr` net at `10.88%` annual volatility, Sharpe `+0.61`, Sortino `+0.93`, and max drawdown `-17.18%` versus `-73.63%` for `TSLA` buy-and-hold (`+41.51%/yr`, Sharpe `+0.87`). DSR passes at `0.993`, StepM does not reject zero alpha, FF5+momentum alpha is `+4.29% ± 2.55%/yr` with `Mkt-RF +0.185` (`R² 0.147`), and post-2015 OOS Sharpe is `+0.80` (matching buy-and-hold's `+0.80`). Time in market is `60.4%`, mean gross exposure is `14.5%`, and max daily correlation to prior deep-dive flagships is `0.208`.
