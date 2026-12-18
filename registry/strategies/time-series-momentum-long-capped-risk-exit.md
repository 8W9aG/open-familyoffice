# Time-series momentum, long only and capped, with a risk target for each asset and a one-month exit

A revision of `time-series-momentum-long-capped-risk` in the `time-series-momentum` family, drawn as `draw-1218233234` (bonds, monthly, revise).

## What failed in `time-series-momentum-long-capped-risk`

Its risk target for each asset raised the net Sharpe ratio from the parent's +0.53 to +0.61, and to +0.82 after 2009. But its drawdown was −24.1%, deeper than the −20.7% that its thesis named as a refutation, and its deflated Sharpe ratio was 0.820, so it was rejected. Its worst loss ran from 2008-07-14 to 2008-11-13. Its write-up blamed the slow 252-day volatility estimate. The revision `time-series-momentum-long-capped-risk-fast` tested that, with a 63-day estimate, and the loss fell only to −22.4%, at a lower Sharpe ratio (+0.56). Its write-up concluded: "Its 2008 loss comes from holding the quiet assets at their cap of a third when the crisis began, and a shorter window moves that by little."

So the size of the shares is not the cause. The cause is that the book still holds an asset whose trend has already turned. In July 2008 oil, the euro and gold peaked. Their 252-day returns stayed above zero for months after the peak, so a 12-month signal kept them in the book through the fall. The bond in the book, TLT, rose in that crisis. A book that leaves the reversing assets sooner keeps more of its weight in the asset that hedges the crisis, and in bills.

## The claim

Adding a one-month exit to `time-series-momentum-long-capped-risk` gives a drawdown no deeper than the parent family's −20.7%, at a net Sharpe ratio no lower than `time-series-momentum-long-capped-risk`'s +0.61.

## The mechanism

A 12-month return is positive for many months after a peak, because it still includes the rise. A 21-day return turns negative within a month of a reversal. Requiring both to be positive keeps the 12-month signal as the trend, and uses the one-month return only to leave. Moskowitz, Ooi and Pedersen find that returns persist at horizons from 1 to 12 months, so a positive one-month return is itself a weak trend signal, not noise. The cost is whipsaw: in a long trend with a dip of a month, the book leaves and comes back, and pays to trade twice. The trend premium is the same as in the parent: slow reaction to news, then overreaction, and the overreaction is what a fast exit avoids.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset, the average over all N, and persistence at horizons from 1 to 12 months. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- The runs of `time-series-momentum-long-capped-risk` and `time-series-momentum-long-capped-risk-fast`, and their notes on the 2008 loss.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4), and there is no report for the other five tickers. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The asset is held when its return over the last 252 weekday bars is above zero (`zero: 0`) **and** its return over the last 21 weekday bars (`exit: 21`) is above zero. Otherwise it is in bills.
- A held asset holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 252 bars (`vol_window: 252`). Six is the number of assets, whether they are held or not.
- Each share is capped at a third (`third: 0.3333`), and the book's gross is capped at 1. The rest is in bills.

In the grammar, the score is the parent's binary 252-day score, and `when` is the `and` of the 252-day and the 21-day tests. The sizing is the parent's: `weights: forecast`, `forecast_cap: 1`, `target_volatility: 0.40`, `cap: a third`. `family: time-series-momentum`. Benchmark: 1/N of the six, as in the parent.

The 21-day window is the shortest horizon in Moskowitz, Ooi and Pedersen's range and the `fast` window of the family's vote members. It was chosen before the test. No other value was tried.

## The result expected, and what refutes it

Expected: a 2008 loss shallower than the parent's −24.1%, a drawdown no deeper than −20.7%, a lower time in market and mean gross exposure than the parent's 91.5% and 68.5%, higher costs than its 48.1% of capital, and a net Sharpe ratio at or above +0.61.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61.
