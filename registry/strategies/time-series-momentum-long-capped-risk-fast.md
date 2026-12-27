# Time-series momentum, long only and capped, with a risk target for each asset from 63 days of volatility

## In brief

- **Claim:** Estimating each asset's volatility over 63 days, not 252, keeps `time-series-momentum-long-capped-risk`'s Sharpe ratio and cuts its 2008 drawdown.
- **Rule:** Each month, hold each of six assets with a positive 252-day return at 0.40 / σ(63 days) / 6, capped at a third, gross at most 1, else bills.
- **Result:** Sharpe +0.57 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 22% against 78%; rejected.

## What failed in `time-series-momentum-long-capped-risk`

Its risk target for each asset raised the net Sharpe ratio from the parent's +0.53 to +0.61, and its net Sharpe ratio after 2009 to +0.82. But its drawdown was −24.1%, deeper than the −20.7% that its thesis named as a refutation, and its deflated Sharpe ratio was 0.820 over the family's 29 trials, so it was rejected. Its worst loss ran from 2008-07-14 to 2008-11-13. In mid-2008 the trailing 252-day volatilities of the quiet assets were low, so the risk target gave them large shares. When their volatility rose in the crisis, the slow estimate kept those shares large for months. Its write-up names what it did without: **a fast volatility estimate**. Moskowitz, Ooi and Pedersen use an exponentially weighted estimate with a centre of mass of 60 days.

## The claim

Estimating each asset's volatility over the last 63 weekday bars, in place of 252, gives the risk-targeted book a drawdown no deeper than the parent family's −20.7%, at a net Sharpe ratio no lower than `time-series-momentum-long-capped-risk`'s +0.61.

## The mechanism

A risk target divides by the estimate of volatility. When volatility jumps, as in late 2008 or March 2020, a 252-day estimate takes most of a year to catch up, so the book holds a share sized for calm markets into the storm. A 63-day estimate catches up within a month or two, so the next monthly rebalance cuts the share. Volatility clusters, so recent volatility forecasts next month's better than last year's does. The cost is more turnover, because the shares move with each change in short-run volatility. The trend premium itself is the same as in the parent: slow reaction to news, then overreaction (Moskowitz, Ooi and Pedersen).

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset, averaged over all N, with volatility from an exponentially weighted average of squared daily returns with a centre of mass of 60 days. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- `time-series-momentum-long-capped-risk`'s run, and its note on a fast volatility estimate.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4), and there is no report for the other five tickers. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The score is 1 when its return over the last 252 weekday bars is above zero (`zero: 0`), else 0. An asset with a score of 0 is in bills.
- An asset with a score of 1 holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 63 bars (`vol_window: 63`). Six is the number of assets, whether they trend or not.
- Each share is capped at a third (`third: 0.3333`), and the book's gross is capped at 1, scaled down in proportion when it is over 1. The rest is in bills.

In the grammar, this is `weights: forecast` with the binary score and `forecast_cap: 1`, as in the parent. The grammar's sizing `window` also sets the trailing mean of the absolute score. With a binary score that mean is at most 1, so the capped forecast of a held asset stays exactly 1 at any window. `family: time-series-momentum`. Benchmark: 1/N of the six, as in the parent.

The grammar has no exponentially weighted volatility. A simple 63-bar window is the family's standing proxy for the source's 60-day estimate: twelve members of the family use `vol_window: 63`. No other window was tried before the test.

## The result expected, and what refutes it

Expected: a worst loss in 2008 shallower than the parent's −24.1%, a drawdown no deeper than −20.7%, a net Sharpe ratio at or above +0.61, and higher costs than the parent's 48.1% of capital.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-risk-fast --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-16 (9,929 periods), with idle cash at the three-month bill rate, FX carry and UK tax. The family now counts 31 trials, with `time-series-momentum-fx-long-short`, which landed on main during this run, and every member was rerun to count them.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.685 against the level 0.95, over the family's 31 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000470 a period.

| Metric | This trial, net | `time-series-momentum-long-capped-risk`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- |
| Total | +884.4% | +996.0% | +11,206.3% | |
| A year | +7.2% | +7.6% | +15.5% | +8.8% |
| Volatility | 8.6% | 8.6% | 34.7% | |
| Sharpe ratio | +0.56 | +0.61 | +0.54 | +0.49 |
| Max drawdown | −22.4% | −24.1% | −78.1% | −46.7% |

Time in market was 91.5%, as for the parent, and the mean gross exposure was 68.3%, against 68.4%. Costs came to 53.8% of capital, against 48.1%, because the shares now move with short-run volatility. Capital efficiency was 0.070, against 0.075.

**Where the drawdown came from.** The worst loss ran over the same span as the parent's, from 2008-07-14 to 2008-11-13. It was −22.4% against −24.1%, so the faster estimate cut the crisis loss, as the mechanism said, but by less than two points. A monthly rebalance still holds a share sized at the start of the month through the month's jump in volatility. In other falls the faster estimate did not help: from 2020-02-15 to 2020-04-30 the book lost 16.0% against the parent's 15.2%, and in 2022 it lost 5.1% against 3.5%. After a calm spell, a 63-day estimate is lower than a 252-day one, so it gives larger shares just before a shock.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. Before 2010 the net Sharpe ratio was +1.10 against the benchmark's +0.67. After it, +0.74 against +0.66, over 5,865 periods, where the parent had +0.82. The Sharpe ratio stayed above the benchmark's after the source, but by less than the parent's, and the mean excess over the benchmark was −0.067% a period. The edge in return did not hold.

**The thesis did not hold.** It named a drawdown deeper than −20.7% or a net Sharpe ratio below +0.61 as refutations, and both apply: −22.4% and +0.56. A faster volatility estimate is not what this book lacked. Its 2008 loss comes from holding the quiet assets at their cap of a third when the crisis began, and a shorter window moves that by little.

## What it did without

- **An exponentially weighted volatility.** The grammar has only a simple trailing window. The family's 63-bar window stands in for the source's 60-day centre of mass. An exponentially weighted estimate puts more weight on the last few days, so it would react to a shock sooner than either window here.
- **A rebalance inside the month.** The book trades monthly, so a jump in volatility inside the month changes no share until the next rebalance.
- **Leverage.** Crypto's venue margin caps the book's gross at 1, as in the parent.

## Literature issues opened

None. Both sources are reviewed in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.26% | +7.26% |
| Sharpe ratio, net | +0.570 | +0.570 |
| Maximum drawdown | -22.4% | -22.4% |
| Costs, of capital | 54.9% | 55.0% |
| Deflated Sharpe ratio | 0.612 | 0.610 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.26% | +7.28% |
| Sharpe ratio, net | +0.570 | +0.573 |
| Maximum drawdown | -22.4% | -22.4% |
| Costs, of capital | 55.0% | 48.0% |
| Deflated Sharpe ratio | 0.610 | 0.616 |

The verdict does not change.
