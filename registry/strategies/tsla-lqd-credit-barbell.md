# TSLA and LQD investment-grade credit barbell

## In brief

- **Claim:** Pairing `TSLA` with investment-grade corporate bonds (`LQD`) under a 63-day trend gate and 10% inverse-volatility scaling keeps equity beta low without duplicating prior gold or Treasury sleeves.
- **Rule:** Each month, hold whichever of `TSLA` and `LQD` has positive 63-day return, weighted inversely by 63-day volatility to a 10% target, holding Treasury bills otherwise.
- **Result:** Sharpe +0.40 and +4.8% a year, against 1/N buy and hold's +17.7% a year, from 2002 to 2026, with a drawdown of 22.9%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` — net `+4.82%/yr`, Sharpe `+0.40`, max drawdown `-22.93%`, DSR `0.975`, `Mkt-RF +0.084` (`backtests/tsla-lqd-credit-barbell.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`, `LQD`

## Thesis

Combining `TSLA`'s right-skewed equity upside with investment-grade corporate bonds (`LQD`) pairs a high-volatility founder-led equity with a low-beta income anchor unused in prior deep-dive strategies (Moreira and Muir 2017; Fahlenbrach 2009; `docs/tickers/TSLA.md`). Gating both sleeves on positive 63-day trend and weighting inversely by 63-day volatility to a 10% target should avoid simultaneous 2022 rate-shock losses while maintaining low equity-market beta.

## How it trades

At each monthly rebalance, select whichever of `TSLA` and `LQD` has positive trailing 63-day return and size qualifying sleeves inversely by 63-day volatility to a 10% annualized target, parking inactive capital in Treasury bills.

## What could go wrong

- `LQD` starts in 2002 before `TSLA` lists in 2010, so early backtest years reflect `LQD` alone.
- Inverse-volatility weighting allocates most capital to `LQD`, which can cap upside during strong `TSLA` bull markets.

## The result

`candidate` over 2002-11-04 to 2026-12-31 (6,078 trading days): `+4.82%/yr` net at `7.70%` annual volatility, Sharpe `+0.40`, Sortino `+0.57`, and max drawdown `-22.93%` versus `-73.26%` for 1/N buy-and-hold (`+24.00%/yr`, Sharpe `+0.68`). DSR passes at `0.975`, StepM fails, FF5+momentum alpha is `+2.40% ± 1.60%/yr` with `Mkt-RF +0.084` (`R² 0.072`), and post-2015 OOS Sharpe is `+0.47` versus `+0.79` for buy-and-hold. Pre-2010 `LQD`-only history and low-vol credit dominance diluted `TSLA`'s contribution. Max daily correlation to prior flagships is `0.213`.
