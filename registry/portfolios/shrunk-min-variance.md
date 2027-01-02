## In brief

- **Claim:** Shrunk minimum-variance weights give the lowest volatility and drawdown of the portfolios and beat `1/N` on Sharpe ratio.
- **Rule:** Hold six multi-asset strategies, with long-only Ledoit-Wolf shrunk minimum-variance weights over 120 daily bars, rebalanced weekly.
- **Result:** Sharpe +0.40 against the 7-ticker buy and hold's +0.59 from 1993 to 2026, with a drawdown of 17% against 86%; candidate.

## Why this portfolio was chosen

This portfolio tests classical covariance-based minimum variance stabilised by linear shrinkage and long-only constraints, with zero mean-return estimation. It rests on five core literature reviews:

- **Ledoit and Wolf (2004)** (`honey-shrunk-covariance.md`, `#620`) and **Ledoit and Wolf (2017)** (`nonlinear-shrinkage.md`, `#621`): shrinking the sample covariance matrix toward the constant-correlation target cuts estimation error before optimisation.
- **Jagannathan and Ma (2003)** (`jagannathan-ma-constraints.md`, `#619`) and **DeMiguel et al. (2009)** (`norm-constrained-portfolios.md`, `#633`): non-negativity constraints act as implicit covariance shrinkage and prevent extreme short weights.
- **Clarke, de Silva and Thorley (2006)** (`minimum-variance-us-equity.md`, `#626`): long-only minimum variance reduces portfolio volatility and crash risk without relying on expected-return forecasts.
- **Kan and Zhou (2007)** (`parameter-uncertainty-kan-zhou.md`, `#623`): on ~10 strategies with short histories, fully invested minimum variance avoids the catastrophic mean-estimation loss of plug-in Markowitz rules.
- **Markowitz (1952)** (`markowitz-portfolio-selection.md`, `#615`) and **Michaud (1989)** (`markowitz-optimization-enigma.md`, `#616`): testing shrunk minimum variance beside HRP and `inverse-volatility` isolates whether explicit covariance optimisation adds value over tree clustering or diagonal scaling.

The pool holds the exact same six `#425` strategies as `inverse-volatility` and `hierarchical-risk-parity` (`bond-risk-premia`, `crypto-momentum`, `equity-premium-timing`, `macro-cues`, `time-series-momentum`, `volatility-managed-spy`). It excludes hourly `spy-intraday-momentum` (`#840`), daily `pre-fomc-drift` (turnover mismatch per Gârleanu and Pedersen 2013) and the two large SEC EDGAR stock books.

## Pre-test thesis and falsification

**Thesis.** Long-only minimum variance on the Ledoit–Wolf (2004) shrunk covariance matrix over 120 trailing bars will deliver the lowest volatility, drawdown, and down-market beta overall. It will also beat `1/N` on net risk-adjusted return.

**Falsification.** Refuted if `shrunk-min-variance` fails to achieve lower volatility and drawdown than `1/N` and `inverse-volatility`, or trails `1/N` on net excess Sharpe ratio after IBKR costs.

## Test setup

- **Spec parameters:** `weighting: shrunk_min_variance`, `window: 120`, closed-form Ledoit–Wolf constant-correlation shrinkage intensity $\hat\delta^* \in [0, 1]$, long-only simplex QP solved by accelerated projected gradient, weekly rebalance, strictly ex-ante weights.
- **Venue and tax:** Interactive Brokers US Stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` bill rate, seed `0`, evaluated through `portfolios.evaluate_portfolio` over `1993-02-01` to `2026-12-01` (10,007 daily periods, 33.83 years).
- **Trial ledger:** Logged in family `portfolio-shrunk-min-variance`.

## Results against 1/N, inverse-volatility and #591 metrics

**Verdict:** `candidate`. Passes look-ahead oracle, DSR (`0.999`), StepM on alpha (10% FWE) and position (`78.5%` mean gross). Fails after-tax excess return against passive 7-ticker buy-and-hold (`-0.000318` per period).

| Portfolio or benchmark | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD | SPY beta / down-beta | 7-tkr beta / down-beta | Worst-5% SPY corr | Turnover | Costs (% cap) | Mean gross |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **shrunk-min-variance (120)** | +4.28% | **8.13%** | +0.42 (0.17) | +0.77 (0.25) | **-15.9%** | **+0.24 / +0.21** | **+0.19 / +0.11** | **+0.185** | 0.026 | 197.2% | 78.5% |
| hierarchical-risk-parity (120) | +4.73% | 8.71% | +0.44 (0.17) | +0.79 (0.25) | -19.0% | +0.29 / +0.26 | +0.21 / +0.13 | +0.218 | 0.026 | 195.4% | 80.8% |
| inverse-volatility (60) | +6.79% | 9.51% | +0.62 (0.17) | +1.03 (0.26) | -16.5% | +0.36 / +0.31 | +0.28 / +0.20 | +0.231 | 0.021 | 224.2% | 83.1% |
| 1/N of the same 6 strategies | +5.81% | 8.09% | +0.60 (0.17) | +1.05 (0.26) | -26.2% | +0.23 / +0.19 | +0.39 / +0.39 | +0.155 | — | — | — |

**Outcome:** **Risk-reduction thesis confirmed. Sharpe thesis refuted.** Among the three registered portfolios, `shrunk-min-variance` delivered the **lowest volatility (`8.13%`)** and **lowest maximum drawdown (`-15.9%`, `10.3` points below `1/N` and `39.5` points below SPY)**. It also delivered the **lowest SPY beta (`+0.24`), lowest SPY down-beta (`+0.21`), lowest 7-ticker down-beta (`+0.11`) and lowest worst-5% SPY crash correlation (`+0.185`)**. However, optimising strictly for variance loaded heavily on low-return `bond-risk-premia` (`+1.9%` standalone CAGR). That cut net return to `+4.28%`, excess Sharpe to `+0.42`, and capital efficiency to `+5.45%` per unit of gross exposure (cost intensity `0.0519`).

**Cross-portfolio correlations (all periods / worst 5% crash):** `+0.971 / +0.965` with `hierarchical-risk-parity`, `+0.891 / +0.820` with `inverse-volatility`, and `+0.559 / +0.219` with `1/N`.

**Capital overlap and #596 pool-score climb:** Capital overlap across the six strategies ranges from `0.808` (`time-series-momentum`) to `1.000` (`equity-premium-timing`, `volatility-managed-spy`), with peak pool capital use `1.006`. The `#596` greedy climb selects only `['crypto-momentum', 'time-series-momentum', 'volatility-managed-spy']`, showing that pruning weak or redundant sleeves matters more than covariance optimisation on a six-strategy pool.

## Datasets that would help (free and paid)

- **Free — multi-country bond and FX macro series (FRED / BIS / ECB):** As `honey-shrunk-covariance.md` notes, Ledoit–Wolf's constant-correlation target fits single-class pools best. Broader fixed-income and FX data enable cross-sectional carry strategies with higher standalone return-to-risk.
- **Free — point-in-time corporate events (`congress-trades`, SEC Form 4 insiders):** Low-correlation event-driven sleeves let minimum-variance optimisation reduce risk without over-weighting low-yield bond timing.
- **Paid — survivor-free equities and historical bid-ask quotes (CRSP / TAQ / Polygon):** Allows cost-aware aim-portfolio smoothing (Gârleanu and Pedersen 2013, Jensen et al. 2022, `#1012`) using true market impact rather than daily range spreads.
- **Paid — continuous global futures (Databento / Pinnacle):** Adds 20–40 liquid trend and carry contracts where covariance shrinkage yields its largest out-of-sample gains. Ledoit and Wolf (2004) report `+28%` to `+54%` information-ratio gains at $N = 30$ to $100$.

## Follow-up issues opened

- **#1036** (`priority: high`, `area: evaluation`): Memoize `interpreter.values` and avoid full-history rescans in forecast rules (>10x speedup).
- **#1037** (`priority: low`, `area: literature`): Review Raffinot (2018), *The Hierarchical Equal Risk Contribution Portfolio* (HERC).

**Note, 2026-12-08 (#1903): the verdict is now rejected, not candidate.** The rerun under decision rule version 7 (`backtests/portfolios/shrunk-min-variance.json`) uses Coinbase BTC-USD bars from 2015-07-20 in place of the earlier 2014-09-18 Yahoo series (9,923 periods against 10,009). That lowers the DSR from 0.980 to 0.924, below the 0.95 level. The primary benchmark stays buy and hold (+2640.9% against reset weekly +2640.9%). The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text above is from the run before the change.

**Note, 2026-12-09 (#2314): the verdict is candidate again.** The rerun dates each daily currency bar on the day of its close. A bar before 2010-08-04 stays on its own day, and a later bar moves to the day before, in every year. The later bars also add a Sunday period in each week before BTC's bars start (10,178 periods against 9,926). The DSR rises from 0.938 to 0.953, just above the 0.95 level. StepM and the excess after costs and tax still fail. The text above is from earlier runs.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.31 to +0.40, the maximum drawdown from 21% to 17%, and the turnover from 2.61% to 1.57% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-20: each member's book drifts between its decisions

Before 2026-12-20, the portfolio rebalanced each member to its last target weights each time the portfolio acted, also between the member's own decisions (#2068). Now the member's book drifts with its tickers' prices between its decisions, as it does when the member runs alone. On the rerun at the same date, the Sharpe ratio goes from +0.40 to +0.40, the maximum drawdown from 17% to 17%, and the turnover from 1.57% to 1.54% a period. The verdict stays "candidate". The line "Result" above gives the new numbers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +5.62% | +5.62% |
| Sharpe ratio, net | +0.408 | +0.407 |
| Maximum drawdown | -16.8% | -16.8% |
| Costs, of capital | 264.0% | 264.4% |
| Deflated Sharpe ratio | 0.991 | 0.991 |

The verdict does not change.
