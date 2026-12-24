# Crude oil futures at a volatility target, rebalanced monthly

## In brief

- **Claim:** Holding crude futures at a 30% volatility target, rebalanced monthly, beats holding them at full weight after costs.
- **Rule:** At the start of each month, hold `CL` at min(1.0, 0.30 / its 21-day annualized volatility), with the rest in bills.
- **Result:** Sharpe -0.10 against CL's -0.01 from 2000 to 2026, with a drawdown of 96% against 99%; rejected.

## The claim

At the start of each month, hold `CL` (the WTI crude oil front-month future) long at the weight `min(1.0, 0.30 / σ_21)`, where `σ_21` is the annualized volatility of `CL`'s last 21 daily returns. Keep the rest in three-month US Treasury bills (`DTB3`). This rule has a higher net Sharpe ratio than `CL` held at full weight, after costs and UK tax. It also has a lower volatility and a smaller largest loss than a fixed position in `CL` at the same mean weight.

This is an explore draw (`draw-1218034633`: strategies, explore, futures, monthly). It is the first trial in a new family.

## The mechanism

- **Volatility clusters, and the mean return does not follow it.** In `docs/tickers/CL.md` (section 4), the autocorrelation of `CL`'s absolute daily returns is 0.243, 0.223 and 0.193 at lags 1, 5 and 21. The autocorrelation of the returns themselves is near zero. So the volatility of the last month predicts the volatility of the next month, but not its return. A book that holds less after a wild month takes less of the next month's risk, and gives up a smaller part of the mean return (Moreira and Muir 2017).
- **Crude's worst days come in clusters.** Four of the ten largest falls and the six largest rises in `CL`'s history came in March to May 2020 (section 4 of the report). The 2008 crash also came after months of high volatility. A month's delay misses the first days of a cluster, but not the rest of it.
- **Who loses to it:** holders of `CL` at a fixed weight, who carry the full variance drag of a 41% volatility in the wild months. Moskowitz, Ooi and Pedersen (2012) scale each future by its own volatility for the same reason.

The rule also has a cost. A volatility spike that comes after a calm month gets the full weight until the next month starts.

## The sources

- The idea is the second in `docs/tickers/CL.md`, section 8, which read `CL`'s full history to `data_through: 2026-12-15`. So the idea carries hindsight, and the spec sets `sample_end: 2026-12-15`. No span of the backtest is after it.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Its rule scales each future by the inverse of its ex-ante volatility.
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644. Reviewed in `docs/literature/volatility-managed-portfolios.md`. It rebalances monthly on the last month's realized variance.
- Harvey, C. R. et al. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33. Reviewed in `docs/literature/impact-of-volatility-targeting.md`. It finds that volatility targeting lowers the left tail of risk assets, and that it raises the Sharpe ratio most where volatility and return are negatively related.
- Cederburg, S. et al. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117. Reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. It finds that the gain out of sample is often small. This is the main reason to expect a weak result.

## What the dependency graph says

Section 4 of `docs/tickers/CL.md` says that the latest build has no usable edge into `CL`. The draw's suggested edges go into `6E`, `MGC` and `HE`, not `CL`. The rule reads only `CL`'s own prices, so it uses no edge.

## The exact rule

- Ticker: `CL`, Yahoo Finance's `CL=F`, daily bars from 2000-08-23, back-adjusted at each roll by the harness.
- Horizon: `monthly`. The rule acts once, at the start of each month.
- Parameters: `window: 21`, `target_vol: 0.30`. The window is one month, as in Moreira and Muir. The target is below `CL`'s 41% long-run volatility, so the cap of 1.0 does not bind in most months. The values are fixed before the test, and are the same as `bito-vol-managed-monthly`'s. They are not tuned.
- Score: `price`. With `side: long` and `weights: equal`, the rule always holds `CL`, and only the sizing changes the weight.
- Sizing: `weights: equal`, `side: long`, `window: window`, `target_volatility: target_vol`. The book scales down to a 30% annual volatility on the last 21 daily bars, and never up. The rest earns the bill rate.
- Benchmark: the default, `CL` bought and held.

## The result expected, and what refutes it

Expected: the realized volatility falls from about 41% to about 30%, and the largest loss falls well below `CL`'s 98%. The Sharpe ratio before costs rises a little, because crude's high-volatility months (2008, 2020) had low returns. Costs stay small, because the rule trades once a month. But `CL`'s own Sharpe ratio is only about 0.2, and Cederburg et al. find small gains out of sample. So the DSR most likely fails 0.95. The most likely verdict is rejected, with the risk claim held.

Refuted if the net Sharpe ratio is at or below `CL`'s, or if the DSR is below 0.95. The risk claim is refuted if the book's volatility or largest loss is not below that of a fixed position in `CL` at the book's mean gross weight, on the same days.

## The result

The test: `uv run python scripts/backtest.py crude-vol-managed-monthly`, on Yahoo Finance's daily `CL=F` bars, back-adjusted at each roll, from 2000-10-03 to 2026-12-17 (6,580 trading days). The rule acts at the start of each month. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay the registry's futures costs. The returns are before UK tax. The benchmark is `CL` bought and held.

**Verdict label: rejected.** The deflated Sharpe ratio was **0.311** against 0.95, over 1 trial, and StepM did not reject zero alpha. The excess after costs and tax failed: the mean excess over `CL` was **−0.000137** a period. The maximum drawdown check failed, at 95.9% against the cap of 50%. The look-ahead oracle and the position check (85.7% mean gross exposure) passed. The trading-speed warning failed: costs took **113%** of the Sharpe ratio before costs.

| Metric | Strategy, net | Buy and hold (`CL`) |
| --- | --- | --- |
| Total | −78.6% | −84.9% |
| A year | −5.7% | −7.0% |
| Volatility | 31.0% | 41.5% |
| Sharpe ratio | −0.10 | −0.01 |
| Max drawdown | −95.9% | −99.3% |

**The risk claim, against a fixed position.** I took the harness's daily net returns from `backtests/crude-vol-managed-monthly.json` and scaled the benchmark's returns by the book's mean gross weight, 0.857. That fixed position had a volatility of 35.6% and a largest loss of 98.2%. The book had 31.1% and 95.9%. So the risk claim held, but the drawdown was only a little smaller. Both lost almost everything from 2008 to 2020.

| Span | Book, Sharpe | `CL`, Sharpe | Book, largest loss | Fixed 0.857, largest loss |
| --- | ---: | ---: | ---: | ---: |
| 2000 to 2008 | +0.33 | +0.15 | −47.6% | −75.0% |
| 2009 to 2019 | −0.36 | −0.24 | −85.2% | −84.0% |
| 2020 to 2026 | −0.01 | +0.24 | −68.7% | −79.9% |

These Sharpe ratios are of the daily returns, not over bills, so they differ from the table above.

**Did the thesis hold?** No. The return claim was refuted: the net Sharpe ratio was below `CL`'s, and the DSR failed. The risk claim held, because the volatility fell by about 13% against a fixed position at the same weight. The table shows where the scaling helped: from 2000 to 2008 its Sharpe ratio was higher than `CL`'s, and its largest loss much smaller. From 2009 to 2019 it was worse than `CL` on both. This run did not record the monthly weights, so it does not show why.

**The after-the-source check.** The source's `sample_end` is `data_through: 2026-12-15`, the end of the data. So only 2 periods came after it, too few for the check.

## What the unit had to do without

- **Single contracts.** The series is Yahoo's front month, back-adjusted by ratio at each roll. The costs took more than the Sharpe ratio before costs. This series has no quote for each contract, so the cost of each trade is an estimate, not a measured spread.
- **A lower target with leverage.** The cap of 1.0 means the book never scales up in calm months. So the book is a filter that cuts risk, not a constant-risk position as in Moskowitz, Ooi and Pedersen.

## Literature issues

None. Each source that the thesis cites has a page in `docs/literature/`.
