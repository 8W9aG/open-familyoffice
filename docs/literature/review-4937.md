# How I Build Algorithmic Trading Strategies on Gold

## Citation

Roberto Danilo Riccio, [initial X post](https://x.com/RobertoDRiccio/status/2137203116218941680), 27 December 2026 UTC, and [extended article](https://x.com/i/article/2137966601508950018), 29 December 2026.
The author used MetaTrader 5 and Dukascopy tick history.

## Status

**planned**. #5052 will check whether the available data support a faithful intraday comparison.

## Read

On 31 December 2026, a model read the original posts, article text, pseudocode and comparison table through FxTwitter.
We did not reproduce the broker simulation or inspect its trade files.

## Summary

The hourly rule waits for the 100-bar commodity channel index on typical price to cross above 100 at the close.
It places a buy stop at the previous day’s high for 24 hours. It exits after 24 hourly bars without a protective stop.
The comparison places the order at each day’s start instead. Both versions allow one order or position of 0.01 lots.

| Setting | Source finding |
| --- | --- |
| Original CCI result, over 15 years | 399 trades, profit factor 1.81 |
| Fresh unfiltered run | 1,348 trades, factor 1.347, $2,662.76 net |
| Fresh filtered run | 365 trades, factor 1.831, $1,473.60 net |
| Unfiltered / filtered equity drawdown | 6.39% / 2.54% |
| Unfiltered / filtered profit per trade | $1.98 / $4.04 |
| Separate half-hour MACD test | 658 trades, factor 1.60 |

## Where the claims go beyond the evidence

**Different order times.** Riccio acknowledges that the filter changes entry times and reduces exposure.
The later comparison uses fresh runs. It gives no uncertainty interval or matched random entry control.
The author also warns that a time limit cannot cap losses.

## Use in this repo

**Replicate the comparison.** Preserve the author’s EST 07 session convention, commissions, spread, overnight funding and cash yield.
Check whether the results survive random thinning to the filtered trade count and a passive gold comparison.

**Keep variants separate.** The MACD version requires a positive zero crossing and the prior daily close above its 200-day mean.
It expires orders after 20 hours and exits after 40 half-hour bars or a two-ATR loss.
Neither variant matches the two-sided range rule in #4710 or `registry/strategies/gold-dollar-trend.yaml`.
