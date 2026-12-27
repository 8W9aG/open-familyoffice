## In brief

- **Claim:** Hierarchical risk parity cuts SPY beta and crash correlation across six multi-asset strategies and beats `1/N` and `inverse-volatility` on Sharpe ratio.
- **Rule:** Hold six multi-asset strategies, weighted by hierarchical risk parity over 120 daily bars, with weekly rebalancing.
- **Result:** Sharpe +0.45 against the 7-ticker buy and hold's +0.59 from 1993 to 2026, with a drawdown of 18% against 86%; candidate.

## Why this portfolio was chosen

This portfolio tests correlation-aware tree allocation without covariance matrix inversion across the six multi-asset `#425` strategies. It rests on four core literature reviews:

- **López de Prado (2016)** (`hierarchical-risk-parity.md`, `#600`): HRP clusters correlated sleeves by distance $d_{ij} = \sqrt{\tfrac{1}{2}(1 - \rho_{ij})}$ and bisects recursively by inverse cluster variance.
- **Longin and Solnik (2001)** (`extreme-correlation-crashes.md`, `#637`) and **Meucci (2009)** (`managing-diversification.md`, `#628`): equity strategies co-move sharply in crashes, so counting correlated sleeves as independent overstates diversification.
- **Maillard, Roncalli and Teïletche (2010)** (`equal-risk-contribution.md`, `#624`): diagonal `inverse-volatility` ignores correlation and over-weights clustered SPY sleeves (`equity-premium-timing`, `macro-cues`, `volatility-managed-spy`).
- **López de Prado (2019)** (`nested-clustered-optimization.md`, `#629`): on a 6-to-10 strategy tree, clustering avoids unstable matrix inversion. Its out-of-sample gain over diagonal rules must still be tested.

The pool holds the exact same six `#425` strategies as `inverse-volatility` and `shrunk-min-variance` (`bond-risk-premia`, `crypto-momentum`, `equity-premium-timing`, `macro-cues`, `time-series-momentum`, `volatility-managed-spy`), keeping the comparison strictly controlled. It omits `spy-intraday-momentum` (hourly/daily mismatch, `#840`), `pre-fomc-drift` (daily rebalance turnover per Gârleanu and Pedersen 2013) and the two large SEC EDGAR stock books.

## Pre-test thesis and falsification

**Thesis.** Clustering the three SPY-only strategies into one dendrogram branch before recursive bisection will cut SPY beta, down-market beta, and worst-5% crash correlation. It will also improve net risk-adjusted return over both `1/N` and `inverse-volatility`.

**Falsification.** Refuted if `hierarchical-risk-parity` fails to lower SPY down-market beta or fails to beat `1/N` and `inverse-volatility` on net excess Sharpe ratio after IBKR costs.

## Test setup

- **Spec parameters:** `weighting: hrp`, `window: 120` (longer trailing window than diagonal volatility to stabilise pairwise correlations), single-linkage clustering on correlation distances, weekly rebalance, strictly point-in-time ex-ante weights.
- **Venue and tax:** Interactive Brokers US Stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` bill rate, seed `0`, evaluated through `portfolios.evaluate_portfolio` over `1993-02-01` to `2026-12-01` (10,007 daily periods, 33.83 years).
- **Trial ledger:** Logged in family `portfolio-hierarchical-risk-parity`.

## Results against 1/N, inverse-volatility and #591 metrics

**Verdict:** `candidate`. Passes look-ahead oracle, DSR (`0.999`), StepM on alpha (10% FWE) and position (`80.8%` mean gross). Fails after-tax excess return against passive 7-ticker buy-and-hold (`-0.000301` per period).

| Portfolio or benchmark | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD | SPY beta / down-beta | 7-tkr beta / down-beta | Worst-5% SPY corr | Turnover | Costs (% cap) | Mean gross |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **hierarchical-risk-parity (120)** | +4.73% | 8.71% | +0.44 (0.17) | +0.79 (0.25) | -19.0% | +0.29 / +0.26 | +0.21 / +0.13 | +0.218 | 0.026 | 195.4% | 80.8% |
| inverse-volatility (60) | +6.79% | 9.51% | +0.62 (0.17) | +1.03 (0.26) | -16.5% | +0.36 / +0.31 | +0.28 / +0.20 | +0.231 | 0.021 | 224.2% | 83.1% |
| shrunk-min-variance (120) | +4.28% | 8.13% | +0.42 (0.17) | +0.77 (0.25) | -15.9% | +0.24 / +0.21 | +0.19 / +0.11 | +0.185 | 0.026 | 197.2% | 78.5% |
| 1/N of the same 6 strategies | +5.81% | 8.09% | +0.60 (0.17) | +1.05 (0.26) | -26.2% | +0.23 / +0.19 | +0.39 / +0.39 | +0.155 | — | — | — |

**Outcome:** **Sharpe thesis refuted. Beta-reduction mechanism confirmed.** HRP cut SPY beta from `+0.36` to `+0.29`, SPY down-beta from `+0.31` to `+0.26`, and 7-ticker down-beta from `+0.20` to `+0.13`. It also lowered worst-5% SPY crash correlation (`+0.218` vs `+0.231`) and cut maximum drawdown by `7.2` points below `1/N` (`-19.0%` vs `-26.2%`). However, net return (`+4.73%`) and excess Sharpe (`+0.44`) trail both `1/N` (`+0.60`) and `inverse-volatility` (`+0.62`). Turnover is higher (`0.026` vs `0.021`), capital efficiency is lower (`+5.85%` vs `+8.17%`), and cost intensity is `0.0507`.

**Why it lost return:** HRP allocates purely by correlation and variance with zero return estimate. It shifts large weight out of the correlated SPY cluster into `bond-risk-premia`, a `rejected` sleeve earning `+1.9%` a year. The `#596` pool-score climb confirms this directly by rejecting `bond-risk-premia` at every step and selecting only `['crypto-momentum', 'time-series-momentum', 'volatility-managed-spy']`.

**Cross-portfolio correlations (all periods / worst 5% crash):** `+0.971 / +0.965` with `shrunk-min-variance`, `+0.927 / +0.882` with `inverse-volatility`, and `+0.592 / +0.261` with `1/N`. On six strategies, HRP and shrunk minimum variance behave almost identically.

**Capital overlap:** Shared across the six sleeves, overlap sits at `0.997–1.000` for the three SPY sleeves, `0.990` for `crypto-momentum`, `0.954` for `bond-risk-premia` and `0.808` for `time-series-momentum` (peak capital use `1.006`).

## Datasets that would help (free and paid)

- **Free — broader uncorrelated asset-class series (CFTC COT, ECB/BoE rates, OECD macro):** HRP needs positive-expectancy non-equity sleeves. Otherwise, de-concentrating out of equities funnels capital into a weak bond rule.
- **Free — full Treasury yield curves and credit spreads (FRED / Fed GSW):** Improves fixed-income strategy quality. That lets the bond cluster earn positive returns instead of dragging HRP down.
- **Paid — multi-asset futures (Databento / CSI Data) across rates, FX, ags and metals:** Expands the pool from 6 strategies to 15–30 asset sleeves. Clustering can then separate genuine risk groups.
- **Paid — option-implied volatility surfaces (OptionMetrics / CBOE DataShop):** Supports defensive tail-risk and variance-risk-premium sleeves that diversify equity crashes with positive carry.

## Follow-up issues opened

- **#1036** (`priority: high`, `area: evaluation`): Memoize `interpreter.values` and avoid full-history rescans in forecast rules (>10x speedup).
- **#1037** (`priority: low`, `area: literature`): Review Raffinot (2018), *The Hierarchical Equal Risk Contribution Portfolio* (HERC), to test dendrogram-cut cluster risk parity against binary-bisection HRP.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.34 to +0.44, the maximum drawdown from 19% to 18%, and the turnover from 2.60% to 1.63% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.21% | +6.21% |
| Sharpe ratio, net | +0.448 | +0.448 |
| Maximum drawdown | -17.6% | -17.6% |
| Costs, of capital | 268.1% | 268.6% |
| Deflated Sharpe ratio | 0.995 | 0.995 |

The verdict does not change.
