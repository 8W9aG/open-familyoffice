# Gold Session Range Breakout EA MT4

## Citation

Karabeinikov, account DicKKopf, [Gold Session Range Breakout EA MT4](https://www.mql5.com/en/code/81263), MQL5 Code Base 81263, 18 December 2026. Source file `GoldSessionRangeBreakoutEA.mq4`.

## Status

**planned**. #5052 will check whether the available data support a faithful intraday comparison.

## Read

On 31 December 2026, a model read the public Code Base description and downloaded source directly. We inspected the calculation and defaults without running MetaTrader.

## Summary

On the first tick of a new bar, the program compares the last close with a range ending one bar earlier.
It buys above the high and sells below the low. It places the stop beyond the opposite boundary.
Broker minimum distances can widen the stop and target.

| Setting | Source finding |
| --- | --- |
| Suggested market | Hourly XAUUSD |
| Range indices | Bars 2 through 13 |
| Signal bar opening hour | 10 through 19, server time |
| Stop buffer | 0.20 times the 14-bar ATR |
| Target / default size | Twice initial risk / 0.10 lots |

## Where the claims go beyond the evidence

**Clock and filters.** The session applies to the signal, so a trade can start at 20.
The defaults leave trend, volatility, ADX, CCI and band-width checks off.
The listing supplies no controlled performance estimate or correction for trying optional filters.

## Use in this repo

**Distinct hypothesis.** `registry/strategies/gold-dollar-trend.yaml` conditions on the dollar. This rule uses a local price range.
A GC test via `registry/datasets/databento-cme.yaml` needs roll dates, a session mapping and the order of intrabar touches.
Compare the fixed rule with an all-hours breakout after costs. Report any futures test separately from spot.
