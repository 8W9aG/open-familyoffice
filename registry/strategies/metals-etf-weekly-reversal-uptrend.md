# Weekly reversal in metal ETFs, in an uptrend only

Draw `draw-1203183706`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-reversal`. This thesis was written before any test.

## In brief

- **Claim:** The metal ETF that fell most last week recovers when it is in an uptrend.
- **Rule:** Each week, hold the worst of GLD, SLV and DBB over 5 days if it fell and is above its 200-day mean, else bills.
- **Result:** Sharpe -0.21 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 69% against 57%; rejected.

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

## The result

The test: `scripts/backtest.py metals-etf-weekly-reversal-uptrend`, on Yahoo's daily prices from 2005-09-07 to 2026-12-02 (5,343 periods), with idle cash at the three-month bill rate and UK tax. The first 200 days go to the trend's mean, so the run starts later than the parent's. GLD trades from 2004, SLV from 2006 and DBB from 2007, so the early weeks choose among fewer tickers.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.075 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.045% a period.

| Metric | Strategy, net | `metals-etf-weekly-reversal`, net (rerun) | Buy and hold (in effect GLD, #1184) | 1/N |
| --- | --- | --- | --- | --- |
| Total | −41.0% | −94.7% | +646.0% | |
| A year | −2.5% | −12.5% | +9.9% | +6.7% |
| Volatility | 16.6% | 23.0% | 18.5% | |
| Sharpe ratio | −0.17 | −0.54 | +0.51 | +0.42 |
| Max drawdown | −66.5% | −95.4% | −45.6% | −55.9% |

It held a metal 40.9% of the time, against the parent's 66.1%. Its costs came to 109.9% of capital, and the harness reports that they take 127% of its return before costs.

**The thesis held in part.** It expected a positive return before costs, a drawdown much smaller than the parent's, and more time in bills. Each of the three held: the trend filter turned the parent's loss before costs into a gain, about +87% as a sum of returns over 21 years. That is near 4% a year, under 1/N's 6.7% a year. So the filter did skip the falls that kept falling. But the edge that remains is too small for weekly trades in one ETF at a time, and the costs take all of it. The unit is rejected on the harness's level, as the thesis said it would be if the costs took the edge.

The costs are still estimated from daily ranges for most of the sample (#1175). GLD and SLV have quoted spreads only from 2024, and DBB has none. That estimate is mostly the bar's volatility, so it may overstate the cost of a fill. But even with no costs at all, the return before costs is below 1/N's, so a better cost estimate would not make it a candidate.

The rerun of the family also updated `metals-etf-weekly-reversal`'s record to count 2 trials. Its verdict stays rejected.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the parent.
- **A quoted spread.** The ETFs' spreads are estimated for most of the sample (#1175). A history of quoted spreads is under `wanted` in the spec.
- **A dated source.** The pages that state the date and the sample of Connors and Alvarez's book could not be read, so the run has no split at a source's date and no `after the source` check.

## Literature issues opened

- #1772: Connors and Alvarez, *Short Term Trading Strategies That Work*.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.21% | -2.98% |
| Sharpe ratio, net | -0.223 | -0.208 |
| Maximum drawdown | -68.6% | -68.6% |
| Costs, of capital | 114.1% | 111.3% |
| Deflated Sharpe ratio | 0.002 | 0.002 |

The verdict does not change.
