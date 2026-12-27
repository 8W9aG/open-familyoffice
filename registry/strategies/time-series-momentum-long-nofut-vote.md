# Long-only trend on a vote of 1-, 3- and 12-month returns, without continuous futures

A revision of `time-series-momentum-long-nofut` (draw-1218231032), in the family `time-series-momentum`.

## In brief

- **Claim:** A vote of 1-, 3- and 12-month trends times nine ETFs and FX pairs better than the 12-month trend alone.
- **Rule:** Each month, hold each of nine ETFs and FX pairs long if two of its 21-, 63- and 252-day returns are positive, inverse-volatility weighted with a 25% cap, else bills.
- **Result:** Sharpe +0.53 and +6.2% a year, against bills' +2.6% a year, from 1994 to 2026, with a drawdown of 14%; rejected.

## What failed in `time-series-momentum-long-nofut`

The revised unit holds each of nine ETFs and FX pairs long when its 252-weekday return is above zero, weighted inverse to its 63-bar volatility and capped at 25%. Its last record (`backtests/time-series-momentum-long-nofut.json`) is `rejected`. Each other gating check passes: StepM, the excess after costs and tax, the drawdown cap of 50% (its drawdown is 15.4%), and costs that take 3% of its Sharpe ratio. The check that fails is the deflated Sharpe ratio: 0.540 against the level 0.95, over 32 trials. Its Sharpe ratio over the bills is 0.0293 a day, about +0.47 a year. That is too small to pass the deflation of a family of 32 trials.

So the cost and the tax are not the problem. The problem is a weak signal. A 12-month lookback alone is slow: it stays long for months into a fall, and it comes back late after a recovery. The years that hurt such a rule are fast reversals, such as 2009, 2020 and 2022.

## The claim

A vote of three trend speeds, 1, 3 and 12 months, times the same nine instruments better than the 12-month return alone. It raises the Sharpe ratio over the bills from about +0.47 a year to about +0.6, with costs still well within Carver's limit of a third.

## The mechanism

Hurst, Ooi and Pedersen (2017, `docs/literature/century-of-trend-following.md`) use an equal mix of 1-, 3- and 12-month time-series momentum, after Moskowitz, Ooi and Pedersen (2012, `docs/literature/time-series-momentum.md`). The three speeds are not the same trend: a fast one sees a new move early, and a slow one keeps out the noise of a single month. A vote of two of three exits a falling asset when both shorter returns turn negative, before the 12-month return does. It enters a recovering asset when both shorter returns turn positive. The mechanism is the one that the parent's thesis gives: investors under-react to news, then herd late. Those who lose to the rule are holders who sit through a long bear market and buyers who come late to a trend.

The long-only form keeps the parent's fix from Huang, Li, Wang and Zhou (2020, `docs/literature/time-series-momentum-is-it-there.md`): the net profit of time-series momentum comes from the long side, and the short side loses.

## The sources

- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29. The main source. Its sample is 1880 to 2016 (sample end: 2016), and it was published in 2017. Reviewed in `docs/literature/century-of-trend-following.md`.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794 (`docs/literature/time-series-momentum-is-it-there.md`).

The same vote ran on CME futures (`time-series-momentum-futures-vote`, Sharpe +0.52, rejected), on bonds and on commodities. It did not run on this nine-asset ETF and FX set.

## What the dependency graph says

The research reports for `EURUSD`, `GLD`, `IWM` and `TLT` each say that the latest build has no usable edge into that ticker (section 4). `SPY`, `QQQ`, `EEM`, `HYG` and `USDJPY` have no report. The thesis uses no edge from the graph.

## The exact rule

- Tickers: `SPY`, `QQQ`, `IWM`, `EEM`, `TLT`, `HYG`, `GLD`, `EURUSD`, `USDJPY`, as in the parent.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `fast: 21`, `medium: 63`, `slow: 252`, `zero: 0`, `vol_window: 63`, `max_weight: 0.25`.
- Condition (`when`): at least two of `return(price(weekdays), fast)`, `return(price(weekdays), medium)` and `return(price(weekdays), slow)` are above `$zero`.
- Score: `return(price(weekdays), slow)`, as in the parent.
- Sizing: as in the parent. Weights are inverse to each held instrument's volatility over the last 63 bars, side long, each capped at 25%. The rest earns three-month Treasury bills (`DTB3`).
- Benchmark: `cash` (`DTB3`).

Only the condition changes from the parent, so the test measures the vote alone.

## The result expected, and what refutes it

Expected: a Sharpe ratio over the bills of about +0.6 a year, above the parent's +0.47, with a drawdown under the parent's 15.4% and costs within a third of the gross Sharpe ratio. Even so, the deflated Sharpe ratio over a family of 33 trials will likely stay below 0.95, so `rejected` is the likely verdict.

Refuted if the Sharpe ratio over the bills is at or below the parent's (0.0293 a day), or if the costs take more than a third of the Sharpe ratio before costs. The `after the source` check, from 2017, must also show a positive excess over the bills for the thesis to hold out of sample.

## The result

The test: `scripts/backtest.py time-series-momentum-long-nofut-vote`, on Yahoo Finance daily bars from 1994-02-02 to 2026-12-18 (9,380 periods), with the parent's data and costs. Idle cash earns `DTB3`, and fills pay IBKR costs. The returns are before UK tax. The record is `backtests/time-series-momentum-long-nofut-vote.json`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.602 against the level 0.95, over 34 trials. That is the only gating check that fails, as for the parent (0.544, rerun over the same 34 trials). StepM rejects zero alpha, the excess after costs and tax is positive, and the drawdown is under the cap.

| Metric, net | `time-series-momentum-long-nofut-vote` | `time-series-momentum-long-nofut` | Bills (`DTB3`) |
| --- | --- | --- | --- |
| A year | +6.2% | +6.2% | +2.6% |
| Volatility | 7.2% | 7.8% | 0.2% |
| Sharpe ratio | +0.53 | +0.51 | |
| Sharpe ratio over the bills, a day | 0.0309 (about +0.49 a year) | 0.0294 (about +0.47 a year) | |
| Max drawdown | −14.2% | −15.4% | |
| Turnover a period | 1.7% | 0.9% | |
| Costs, summed over the sample | 41.6% of capital | 22.5% of capital | |
| Share of the Sharpe ratio before costs that costs take | 6% | 3% | |
| Mean gross exposure | 69.7% | 71.3% | |
| Beta to the market | 0.21 | 0.25 | |

**After the source.** The harness splits the sample at Hurst, Ooi and Pedersen's sample end, 2016-12-31. The mean excess over the bills was +0.012% a period in the 3,102 periods after it, against +0.014% in the 6,278 periods before it. The harness's Sharpe ratio for each part was +0.89 after and +0.90 before. So the rule did about as well after the source as before it.

**The thesis did not hold.** The vote kept the same return a year, with a little less volatility and a smaller drawdown. Its Sharpe ratio over the bills rose from 0.0294 to 0.0309 a day, about +0.47 to +0.49 a year, not to the +0.6 that the thesis expected. That is above the parent's, so the refutation test in the thesis is not met. But the gain is small against the noise of a Sharpe ratio over 33 years (about ±0.17 a year), so this test cannot tell the two rules apart. The faster signals doubled the turnover and almost doubled the costs, which took back part of what the earlier exits saved. The deflated Sharpe ratio rose from 0.544 to 0.602, far below 0.95.

The same vote on CME futures (`time-series-momentum-futures-vote`) gave a Sharpe ratio of +0.52. On these nine instruments the result is about the same. So in this family the speed of the trend signal is not what holds the Sharpe ratio near +0.5. The limit is more probably the small set of assets: nine instruments, of which four are US equity funds that move together.

## What it did without

- **A wider set of assets.** Hurst, Ooi and Pedersen use 67 markets. This rule has nine, and `SPY`, `QQQ`, `IWM` and `EEM` move together. Equity-index, bond and currency series from more countries would give more independent trends.
- **A volatility target for the whole book.** The source scales the portfolio to 10% a year from a covariance matrix. This rule caps each weight and leaves the rest in bills, as the parent does.
- **Short positions.** The source is long and short. This rule is long only, after Huang et al. (2020).
- **Regulated FX venues and carry before 2013.** `EURUSD` and `USDJPY` are Yahoo spot rates on unregulated venues. The harness credits their carry only from 2013-06-04 (#1130).

## Literature issues opened

- None. Hurst, Ooi and Pedersen (2017), Moskowitz, Ooi and Pedersen (2012) and Huang et al. (2020) each have a page in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.18% | +6.18% |
| Sharpe ratio, net | +0.533 | +0.532 |
| Maximum drawdown | -14.2% | -14.2% |
| Costs, of capital | 42.5% | 42.9% |
| Deflated Sharpe ratio | 0.512 | 0.508 |

The verdict does not change.
