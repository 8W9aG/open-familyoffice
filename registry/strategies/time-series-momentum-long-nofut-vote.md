# Long-only trend on a vote of 1-, 3- and 12-month returns, without continuous futures

A revision of `time-series-momentum-long-nofut` (draw-1218231032), in the family `time-series-momentum`.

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
