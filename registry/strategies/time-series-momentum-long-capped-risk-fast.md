# Time-series momentum, long only and capped, with a risk target for each asset from 63 days of volatility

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
