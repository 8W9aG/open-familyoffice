# Hold S&P 100 members only in calm market conditions

Draw `draw-1215113201`: an explore draw for a daily strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** Holding S&P 100 members only in calm market conditions beats holding 1/N at all times.
- **Rule:** Each day, hold S&P 100 members equally while the expanding-window Gaussian mixture regime is 0 or 1, else bills.
- **Result:** Sharpe +0.38 against buy-and-hold's +0.99 and 1/N's +0.82 from 2008 to 2026, with a drawdown of 32% against 36%; rejected.

## The claim

Holding point-in-time S&P 100 members in equal shares only on days classified into the two calmest market conditions by an expanding-window Gaussian mixture model of the VIX and the 10-year less 2-year Treasury spread—and holding three-month Treasury bills in the two turbulent conditions—earns a higher net Sharpe ratio over bills and suffers a smaller maximum drawdown than holding 1/N of the same S&P 100 universe at all times, after costs and tax.

## The mechanism

- **Volatility clusters while expected returns do not rise to match it.** Equity volatility is strongly persistent: `AAPL`'s absolute daily returns have autocorrelation 0.213 at 1 day, 0.162 at 5 days and 0.106 at 21 days (`docs/tickers/AAPL.md`, section 4), whereas raw daily returns have near-zero autocorrelation. Moreira and Muir (2017, `docs/literature/volatility-managed-portfolios.md`) show that scaling down equity exposure after volatility spikes can lift the Sharpe ratio because high volatility predicts future high volatility far better than it predicts future high returns.
- **Turbulent regimes concentrate left-tail risk and cross-stock correlation.** In Botte and Bao's (2021) four-condition framework (`docs/literature/regime-modeling-gmm.md`), market stress manifests in factor volatility and macro-rate states. In the project's public two-factor implementation (`open_familyoffice/evaluation/conditions.py`, reading FRED's `VIXCLS` and `T10Y2Y`), conditions are ordered by variance relative to the full history up to each refit, so conditions 0 and 1 are the two calmest regimes and conditions 2 and 3 are the two turbulent regimes. Stepping into three-month Treasury bills during turbulent regimes aims to avoid sustained crisis drawdowns (such as 2008–2009 and March 2020) when correlations across large-cap stocks converge toward one.
- **Who loses, and the counter-risk.** Investors constrained to stay fully invested through stress (index trackers and mandate-bound funds) and reactive sellers who cut risk only after losses deepen bear the turbulent-regime drawdowns. The main risk to this rule is the opposite side documented by Cederburg, O'Doherty, Wang and Yan (2020, `docs/literature/volatility-managed-portfolios-reply.md`): real-time volatility timing often fails to improve Sharpe ratios out of sample once look-ahead is removed. Stepping out in turbulent regimes can miss sharp rebound days (such as 2025-04-09), incur turnover costs when the mixture flips without transition memory, and trail buy-and-hold in raw annual return because leverage is capped at 1.

## The sources

- **Main source:** section 8 ("Hold S&P 100 members only in the calm market conditions") and section 4 (market condition means) of the research report on `AAPL` (`docs/tickers/AAPL.md`, written 2026-12-10, `data_through: 2026-12-09`). In section 4, `AAPL`'s daily mean return was +0.183% and +0.180% in conditions 1 and 2 (standard deviations 2.34% and 2.25%), +0.074% in condition 3 (3.31%), and −0.066% ± 0.069% in condition 4 (3.09%). Because the report read `AAPL`'s full history up to `2026-12-09`, this idea carries hindsight. The spec sets `source` with `cite: the research report on AAPL, section 8, via docs/tickers/AAPL.md` and `sample_end: 2026-12-09`. Only a few trading days lie after that date, well below the 36 bars needed for the after-source check, so that check will not be able to judge.
- **Regime model:** Alex Botte and Doris Bao (2021), "A Machine Learning Approach to Regime Modeling", Two Sigma *Street View*, 6 October 2021 (`docs/literature/regime-modeling-gmm.md`; data ending in late 2020, labels through July 2021). Their model is a four-cluster Gaussian mixture with no transition memory; they explicitly note it is not predictive and fit it on the full sample. `open_familyoffice/evaluation/conditions.py` removes that look-ahead by refitting on an expanding window using public FRED series (`VIXCLS` and `T10Y2Y`).
- **Economic mechanism and critique:** Alan Moreira and Tyler Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`, sample ending 2015); and Scott Cederburg, Michael S. O'Doherty, Feifei Wang and Xuemin Yan (2020), "On the performance of volatility-managed portfolios", *Journal of Financial Economics* 138(1), 95–117 (`docs/literature/volatility-managed-portfolios-reply.md`, sample ending December 2016).
- **Related unit:** `cad-out-in-turbulent` tested `regime(markov) < 2` on `CADUSD` (rejected; Sharpe +0.10 against −0.03). Its write-up observed that `regime(markov)` spent only 38% of days in conditions 0 and 1, whereas the ticker profile (`open_familyoffice/research/profile.py`) fits `conditions.labels(..., memory=False)`, which is `regime(mixture)`. This rule uses `regime(mixture)` to match both Botte and Bao's Gaussian mixture and the exact model behind `AAPL`'s section 4 table.

## What the dependency graph says

Section 4 of `docs/tickers/AAPL.md` states that the latest build of the dependency graph has no usable edge into `AAPL`. The five edges suggested by this draw from the 2020-01-01 build are monthly foreign three-month interbank rates (`IR3TIB01DKM156N`, `IR3TIB01NOM156N`, `IR3TIB01GBM156N`) predicting `IVV`, `SMH` or `EFA` at lags of 3 to 5 months. This daily S&P 100 regime-gating rule uses none of those edges.

## The exact rule

- **Universe:** the 157 registered S&P 100 tickers (`pead-sp100-sue` and `share-count-shrink-sp100`'s universe): 101 current S&P 100 members, 39 surviving former members on Yahoo Finance, and 17 departed members on Alpha Vantage (`#1352`). Some survivorship bias remains because 16 departed members still lack prices.
- **Horizon and fill:** `daily`, acting at each daily bar on information visible by then and filling at that day's close (`fill: close`, default).
- **Gate (`when`):** `member(sp100) > $zero and regime(mixture) < $turbulent`, where `zero: 0` and `turbulent: 2`. `regime(mixture)` returns the 0-indexed most likely condition (0 = calmest to 3 = most turbulent) from `open_familyoffice/evaluation/conditions.py` (`memory=False`) fitted on FRED's `VIXCLS` and `T10Y2Y`, first fitted after 252 joint observations and refitted every 63 observations on past rows only, using each series' vintage visibility. Thus `< 2` holds on conditions 0 and 1 (labelled 1 and 2 in `docs/tickers/AAPL.md` section 4). On days in conditions 2 or 3, no stock passes `when`, so the book holds three-month US Treasury bills (`DTB3`).
- **Score and sizing:** `score: price`, `sizing: {weights: equal, side: long}`. Equal shares across all qualifying point-in-time S&P 100 members; maximum gross exposure 1.0 (no leverage).
- **Parameters:** `zero: 0`, `turbulent: 2`, model `mixture`. All fixed before any test; no grid search.
- **Benchmark:** default universe buy-and-hold and 1/N of the S&P 100 universe.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio over bills higher than 1/N of the S&P 100 universe held at all times, a smaller maximum drawdown, and a verdict better than `rejected`.
- **Refuted** if the strategy's net Sharpe ratio over bills does not beat 1/N held at all times after costs and tax, or if the harness's verdict is `rejected`, or if StepM fails to reject zero alpha over the benchmark, or if the random-exposure test shows the Sharpe difference cannot be told apart from randomly holding equities for the same fraction of days.

## The test

`uv run python scripts/backtest.py sp100-calm-conditions`, one run on daily bars from 2008-12-04 to 2026-12-14 (4,534 periods), with quoted spreads, `ibkr-us-stocks` commissions, idle cash earning `DTB3`, and UK tax. The record is `backtests/sp100-calm-conditions.json`.

To let a 157-ticker daily `regime(mixture)` rule finish in minutes rather than hours, this branch also added an $O(\log n)$ single-offset lookup (`regimes.reads.at`, reading precomputed scalar series on `Factors`) with tests in `tests/test_regime_input.py`. It returns the exact same values as `regimes.reads.on_bars`.

## The result

| | A year | Volatility | Sharpe | Max drawdown |
| --- | ---: | ---: | ---: | ---: |
| This strategy, net | +5.9% | 13.5% | +0.38 | −32.0% |
| 1/N of the universe | +14.6% | — | +0.82 | −38.1% |
| Buy and hold | +18.6% | 19.3% | +0.99 | −36.2% |

- **Verdict: rejected.** Every gating performance check failed:
  - **Deflated Sharpe ratio:** 0.948 against the 0.95 threshold over 1 trial (failed).
  - **StepM:** at a 10% family-wise error rate, does not reject zero alpha (failed).
  - **Excess after costs and tax:** net Sharpe over bills trails buy-and-hold by −0.0302 a period, with mean excess −0.045% a day (−0.033% a day against `SPY`).
  - **Look-ahead oracle:** caught (passed).
- **Whipsaw and trading costs:** the strategy was in the market 89.3% of days (4,051 of 4,534 bars) across 51 holding spells, including many one-day exits and re-entries because the Gaussian mixture has no transition memory. Daily turnover averaged 3.1%, and trading costs consumed 35% of the pre-cost Sharpe ratio—exceeding Carver's one-third trading-speed limit.
- **Bad timing on held days:** the exposure null p-value is 1.000 (0th percentile), meaning every random exposure draw of the same 89.3% size beat the rule. On its 4,051 in-market days, the strategy averaged +0.023% a day against +0.053% for buy-and-hold (excess −0.030% ± 0.006% a day; in-market PSR 0.942). Market beta was asymmetric in the wrong direction: 0.61 on down days against 0.46 on up days, showing the expanding-window VIX/yield-curve filter exited after sell-offs were already underway and missed sharp rebounds.
- **Factor regression (FF5 + momentum, 4,504 periods):** annualized alpha −2.3% ± 2.2% ($R^2 = 0.55$, `Mkt-RF` beta 0.54 ± 0.05).
- **After the source:** split at `2026-12-09` (`data_through` of `docs/tickers/AAPL.md`), there are 4,531 periods before (Sharpe +0.51 vs benchmark +1.09, mean excess −0.049% a day) and only 3 periods after, well under the 36-period minimum, so the after-source check cannot judge.

**Did the thesis hold?** No—it is decisively refuted on every criterion. Although maximum drawdown fell modestly (−32.0% against −38.1% for 1/N and −36.2% for buy-and-hold), net Sharpe (+0.38) was less than half of 1/N (+0.82) and buy-and-hold (+0.99), costs ate more than a third of gross Sharpe, and random timing of the same exposure beat the regime gate on 100% of draws. The in-sample condition means observed on `AAPL` in `docs/tickers/AAPL.md` do not translate into a tradable daily S&P 100 filter once executed out of sample on point-in-time expanding-window mixtures after costs.

## What it had to do without

- **Transition memory or hysteresis.** Faithful to Botte and Bao's Gaussian mixture (`regime(mixture)`) and `profile.py`, the rule had no transition matrix and no minimum holding buffer, producing frequent one-day regime flips across ~100 stocks.
- **Delisted members.** Even with 17 departed members from Alpha Vantage, only 89 of the ~100 S&P 100 members had prices on 2008-12-04, leaving survivorship bias in both the strategy and its benchmarks (recorded under `wanted`).
- **Time-varying crisis spreads.** Each stock uses a single median quoted spread from 2013 (`#2302`), which understates real execution costs on turbulent exit days; true net performance would likely be even worse (recorded under `wanted`).
- **Richer macro factors.** The model reads only `VIXCLS` and `T10Y2Y` rather than Botte and Bao's 17-factor lens (credit spreads, inflation, factor spreads; recorded under `wanted`).
- **Post-report span.** Because the idea comes from `docs/tickers/AAPL.md` (`data_through: 2026-12-09`), only 3 trading days lie after the source date.

## Literature

No new literature issue was opened. All cited sources are already covered in the repository: `docs/tickers/AAPL.md`, `docs/literature/regime-modeling-gmm.md`, `docs/literature/volatility-managed-portfolios.md`, and `docs/literature/volatility-managed-portfolios-reply.md`. This run was unattended and read no external web pages.
