## In brief

- **Claim:** Inverse-volatility weights cut exposure to volatile strategies, so they lower drawdown and match or beat `1/N` on Sharpe ratio.
- **Rule:** Hold six multi-asset strategies, weighted in inverse proportion to their volatility over 60 daily bars, with weekly rebalancing.
- **Result:** Sharpe +0.50 against the 7-ticker buy and hold's +0.59 from 1993 to 2026, with a drawdown of 21% against 86%; candidate.

## Why this portfolio was chosen

This portfolio tests diagonal risk-based weighting with zero mean-return estimation across six multi-asset `#425` strategies. It rests on four core literature reviews:

- **Kan and Zhou (2007)** (`parameter-uncertainty-kan-zhou.md`), **Chopra and Ziemba (1993)** (`chopra-ziemba-errors.md`), **Best and Grauer (1991)** (`mean-variance-sensitivity.md`) and **Kelly and Xiu (2023)** (`financial-machine-learning-survey.md`). With fewer than 10 strategies, plug-in mean estimates produce negative out-of-sample utility.
- **Maillard, Roncalli and Teïletche (2010)** (`equal-risk-contribution.md`): inverse volatility sits cleanly between `1/N` and minimum variance while estimating only each sleeve's own spread.
- **Carver (2015)** (`systematic-trading-carver.md`) and **Harvey et al. (2018)** (`impact-of-volatility-targeting.md`): volatility-scaled strategy blocks curb left-tail risk from volatile sleeves such as `crypto-momentum`.
- **Paleologo (2025)** (`elements-of-quantitative-investing.md`): combining whole strategies and netting their trades before venue costs matches `portfolios.combined`.

The pool holds all six non-daily multi-asset `#425` strategies across equities, bonds, commodities, FX and crypto: `bond-risk-premia` (`rejected`, included per `#598`), `crypto-momentum`, `equity-premium-timing`, `macro-cues`, `time-series-momentum` and `volatility-managed-spy`. It excludes `spy-intraday-momentum` (hourly bars do not align with daily bars, `#840`) and the two SEC EDGAR books (`graham-defensive`, `spin-offs`). It also omits `pre-fomc-drift` because daily rebalancing would force five slower rules to trade daily, inflating turnover per Gârleanu and Pedersen (2013).

## Pre-test thesis and falsification

**Thesis.** Weighting each strategy inversely by its trailing 60-bar book volatility cuts exposure to high-volatility sleeves (`crypto-momentum` at 54.9% volatility) relative to `1/N`. After IBKR trading costs and netting, `inverse-volatility` will lower maximum drawdown by at least 5 percentage points and match or beat `1/N` on net Sharpe ratio.

**Falsification.** Refuted if `inverse-volatility` trails `1/N` on net excess Sharpe ratio or fails to reduce maximum drawdown by at least 5 percentage points.

## Test setup

- **Spec parameters:** `weighting: inverse_volatility`, `window: 60`, weekly rebalance (`finest` horizon across held strategies), strictly point-in-time ex-ante weights with zero look-ahead.
- **Venue and tax:** Interactive Brokers US Stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate, seed `0`, evaluated through `portfolios.evaluate_portfolio` over `1993-02-01` to `2026-12-01` (10,007 daily periods, 33.83 years).
- **Trial ledger:** Logged in family `portfolio-inverse-volatility` beside `portfolio-hierarchical-risk-parity`, `portfolio-shrunk-min-variance`, `portfolio-equal-1-over-n` and `pool-score-climb`.

## Results against 1/N, peer portfolios and #591 metrics

**Verdict:** `candidate`. Passes look-ahead oracle, DSR (`1.000`), StepM on alpha (10% FWE) and position (`83.1%` mean gross). Fails only after-tax excess return against passive 7-ticker buy-and-hold (`-0.000233` per period), because passive buy-and-hold holds `BTC-USD` and `ETH-USD` at fixed 1/7 weights without rebalancing tax.

| Portfolio or benchmark | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD | SPY beta / down-beta | 7-tkr beta / down-beta | Worst-5% SPY corr | Turnover | Costs (% cap) | Mean gross |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **inverse-volatility (60)** | **+6.79%** | 9.51% | **+0.62 (0.17)** | **+1.03 (0.26)** | **-16.5%** | +0.36 / +0.31 | +0.28 / +0.20 | +0.231 | 0.021 | 224.2% | 83.1% |
| hierarchical-risk-parity (120) | +4.73% | 8.71% | +0.44 (0.17) | +0.79 (0.25) | -19.0% | +0.29 / +0.26 | +0.21 / +0.13 | +0.218 | 0.026 | 195.4% | 80.8% |
| shrunk-min-variance (120) | +4.28% | 8.13% | +0.42 (0.17) | +0.77 (0.25) | -15.9% | +0.24 / +0.21 | +0.19 / +0.11 | +0.185 | 0.026 | 197.2% | 78.5% |
| 1/N of the same 6 strategies | +5.81% | 8.09% | +0.60 (0.17) | +1.05 (0.26) | -26.2% | +0.23 / +0.19 | +0.39 / +0.39 | +0.155 | — | — | — |
| SPY buy-and-hold | +10.36% | 18.55% | +0.56 (0.17) | +0.89 (0.26) | -55.4% | +1.00 / +1.00 | — | — | — | — | 100.0% |
| 1/N 7-ticker buy-and-hold | +9.23% | 13.54% | +0.64 (0.17) | +1.03 (0.27) | -42.8% | — | +1.00 / +1.00 | — | — | — | 100.0% |

**Outcome:** **Thesis supported.** `inverse-volatility` beats `1/N` by `+0.98%` a year and cuts maximum drawdown by `9.7` percentage points (`-16.5%` vs `-26.2%`). It edges above `1/N` on excess Sharpe (`+0.62` vs `+0.60`) and beats both correlation-aware peers by more than `2.0%` a year. Its capital efficiency is `+8.17%` per unit of gross exposure (`+5.85%` for HRP, `+5.45%` for shrunk min-variance) with the lowest cost intensity (`0.0466`).

**Cross-portfolio correlations (all periods / worst 5% crash):** `+0.927 / +0.882` with `hierarchical-risk-parity`, `+0.891 / +0.820` with `shrunk-min-variance`, and `+0.746 / +0.353` with `1/N`.

**Capital overlap and #596 pool-score climb:** Equal-weighted capital overlap is near `1.00` for the three SPY-only sleeves (`equity-premium-timing` `1.000`, `volatility-managed-spy` `1.000`, `macro-cues` `0.997`), `0.990` for `crypto-momentum`, `0.954` for `bond-risk-premia` and lowest (`0.808`) for `time-series-momentum` (peak pool capital use `1.006`). The `#596` greedy climb at a `10%` annual risk target and cap `1.0` selects only `['crypto-momentum', 'time-series-momentum', 'volatility-managed-spy']`, dropping `bond-risk-premia` and the two redundant SPY sleeves.

## Datasets that would help (free and paid)

- **Free — continuous futures series (`#898`, CFTC/CME/Databento):** Replacing Yahoo proxies (`GC=F`, `CL=F`) and `TLT` with rolled futures removes ETF drag and adds rate and commodity carry.
- **Free — US Treasury zero-coupon yield curves (Gurkaynak–Sack–Wright, Fed):** Replaces the coarse `DGS2`/`DGS10` slope in `bond-risk-premia` with full forward rates needed for Cochrane–Piazzesi bond return forecasting.
- **Paid — survivor-free equity prices and fundamentals (CRSP / Compustat / Sharadar):** Needed before adding `graham-defensive` and `spin-offs` to a live portfolio without Yahoo survivorship bias.
- **Paid — institutional futures and options data (Databento / OptionMetrics):** Enables low-correlation volatility-carry and commodity-term-structure sleeves. Those sleeves can reduce SPY beta (`+0.36`) without relying on low-return bond timing.

## Follow-up issues opened

- **#1036** (`priority: high`, `area: evaluation`): Memoize `interpreter.values` and avoid full-history rescans in forecast rules (>10x speedup), surfaced while profiling multi-horizon portfolio backtests.
- **#1037** (`priority: low`, `area: literature`): Review Raffinot (2018), *The Hierarchical Equal Risk Contribution Portfolio* (HERC), addressing the gap noted in `docs/literature/hierarchical-risk-parity.md`.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.49 to +0.49, the maximum drawdown from 19% to 22%, and the turnover from 2.01% to 1.27% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.49 to +0.50, the maximum drawdown from 22% to 22%, and the turnover from 1.27% to 1.25% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +7.08% | +7.08% |
| Sharpe ratio, net | +0.498 | +0.498 |
| Maximum drawdown | -21.0% | -21.0% |
| Costs, of capital | 378.1% | 378.3% |
| Deflated Sharpe ratio | 0.998 | 0.998 |

The verdict does not change.
