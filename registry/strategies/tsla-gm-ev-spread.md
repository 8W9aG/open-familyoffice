# TSLA versus GM EV relative-value spread

## In brief

- **Claim:** A volatility-balanced monthly relative-momentum long-short spread between `TSLA` and `GM` neutralizes equity beta while harvesting EV-versus-legacy-auto divergence.
- **Rule:** Each month, rank `TSLA` and `GM` on 63-day return and hold the leader long and laggard short using 63-day inverse-volatility weights to a 10% target.
- **Result:** Sharpe +0.13 and +2.5% a year, against cash's +1.7% a year, from 2011 to 2026, with a drawdown of 27.7%; rejected.

## Details

- **Status:** prelive
- **Result:** `rejected` — net `+2.52%/yr`, Sharpe `+0.13`, max drawdown `-27.67%`, DSR `0.700`, `Mkt-RF +0.013` (`backtests/tsla-gm-ev-spread.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`, `GM`

## Thesis

`TSLA` and `GM` compete in North American automotive markets yet sit on opposite sides of battery-pack learning curves and software-driven vertical integration (Nykvist and Nilsson 2015; Fahlenbrach 2009; `docs/tickers/TSLA.md`). A monthly long-short relative-momentum spread between `TSLA` and `GM` with inverse-volatility leg sizing to a 10% volatility target should neutralize broad equity and auto-cycle beta while capturing structural leadership shifts.

## How it trades

At each monthly rebalance, rank `TSLA` and `GM` by trailing 63-day return. Hold the leader long and the laggard short using inverse-volatility weights scaled to a 10% annualized volatility target.

## What could go wrong

- Sharp mean-reversion rallies in legacy automakers or sudden `TSLA` drawdowns can whipsaw monthly momentum switches.
- Shorting `TSLA` during right-tail squeezes carries heavy gap risk despite volatility scaling.

## The result

`rejected` over 2011-03-02 to 2026-12-31 (3,983 trading days): `+2.52%/yr` net at `10.93%` annual volatility, Sharpe `+0.13`, Sortino `+0.19`, and max drawdown `-27.67%`. DSR misses at `0.700` and StepM fails. Market neutrality succeeded (`Mkt-RF +0.013`, `R² 0.026`, max daily correlation to prior flagships `0.076`), but shorting `TSLA` during momentum reversals suffered from `TSLA`'s right-skewed rallies. Post-2014 OOS Sharpe is `+0.33`.
