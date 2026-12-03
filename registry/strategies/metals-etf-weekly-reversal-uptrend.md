# Weekly reversal in metal ETFs, in an uptrend only

Draw `draw-1203183706`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-reversal`. This thesis was written before any test.

## The claim

Buying the metal ETF that fell most last week earns a positive return when the metal is in an uptrend, that is, when its price is above its 200-day mean. `metals-etf-weekly-reversal` lost 96%, mostly because it also bought metals that were falling in long bear markets.

## What failed before

`metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days, whenever that fall was below zero. It lost 96.3% net, with a Sharpe ratio of −0.53 and a drawdown of −96.7%, and its return before costs wasn't positive either. Its sample holds long bear markets: DBB in 2008 and from 2011 to 2015, and SLV from 2011 to 2015. In a bear market the metal that fell most last week is often the one that keeps falling, so the rule bought into each decline. `metals-weekly-reversal-shock`, a revision on futures that bought only extreme falls, also lost. It didn't look at the trend.

## The mechanism

Short-term reversal is pay for providing liquidity (Lehmann 1990). A seller who must sell fast pushes a price below its value for a few days, and the buyer is paid when it recovers. But a fall in a bear market is often news, not liquidity: the price moves to a new, lower value and doesn't recover. A price above its 200-day mean says that recent news was good. There, a short fall is more likely a liquidity shock, which reverses. The losers are the impatient sellers in uptrends.

## The sources

- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work* (TradingMarkets), a practitioners' book that buys pullbacks only above the 200-day moving average. The pages that state its publication date and sample could not be read, so the spec sets no `source` and the backtest has no split at a source's date.
- `metals-etf-weekly-reversal`, the unit revised here, and `metals-weekly-reversal` and `metals-weekly-reversal-shock` on Yahoo's continuous futures: each rejected.

## The exact rule

- Tickers: GLD (gold), SLV (silver) and DBB (base metals), as in `metals-etf-weekly-reversal`.
- At the start of each week, score each ticker by minus its 5-day return.
- A ticker may be held only when its 5-day return is below zero and its price is above the mean of its last 200 daily prices.
- Hold the one with the highest score among those (`top: 1`), else bills.
- Parameters: `lookback` 5 and `holdings` 1, as before, and `trend` 200, the usual length of this filter, not tuned here.
- Family: `metals-etf-weekly-reversal`, so this is its second trial.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a positive mean return before costs, a drawdown much smaller than the parent's −96.7%, and more time in bills.

Refuted if the mean return before costs is at or below zero, which would say that the trend filter doesn't change the sign of the edge. The unit is also rejected, as any unit is, if the deflated Sharpe ratio is below the harness's level. The ETFs' spreads are estimated from ranges (#1175), so costs may still take what edge there is.
