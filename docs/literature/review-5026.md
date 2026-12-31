# Volatility Percentile Regime

## Citation

Emerald2003, [Volatility Percentile Regime](https://www.mql5.com/en/code/81414), MQL5 Code Base 81414, 21 December 2026. Source file `VolatilityPercentileRegime.mq5`.

## Status

**planned**. #5052 will check whether the available data support a faithful intraday comparison.

## Read

On 31 December 2026, a model read the public Code Base description and downloaded source directly. We inspected the calculation and defaults without running MetaTrader.

## Summary

The indicator places the current average true range (ATR) in its recent distribution.
For each bar it counts earlier observations less than or equal to the current value and divides by the window size.
The indicator draws a color for each range.

| Setting | Source finding |
| --- | --- |
| Suggested chart | XAUUSD, 15 minutes |
| ATR period / comparison window | 14 / 100 bars |
| Low / normal | Below 20 / 20 to below 70 |
| Elevated / extreme | 70 to below 90 / 90 and above |

## Where the claims go beyond the evidence

**Ties matter.** The code excludes the current bar from the reference window but counts ties.
A flat sequence can therefore rank at 100. A live bar can still change rank.
The author reports no return comparison or threshold search.

## Use in this repo

**Use closed bars.** Compare a fixed breakout with and without the extreme-volatility exclusion, charging identical spreads.
Report exposure and losses alongside net Sharpe. Freeze the threshold before inspecting results.

**Different markets.** `registry/datasets/databento-cme.yaml` supplies exchange futures. A GC comparison would include rolls and a different session.
It cannot check the original spot feed.
