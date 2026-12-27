# Weekly reversal in metal ETFs, after a large fall in an uptrend only

Draw `draw-1204082104`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-reversal`. This thesis was written before any test.

## In brief

- **Claim:** A metal ETF in an uptrend rebounds after a large weekly fall by enough to pay for the trade.
- **Rule:** Each week, hold the one of GLD, SLV and DBB whose 5-day return has the lowest z-score, if it is below -1.5 and the ETF is above its 200-day mean, else bills.
- **Result:** Sharpe -0.11 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 37% against 57%; rejected.

## The claim

Buying a metal ETF after a large weekly fall, measured against its own volatility, earns a positive return after costs when the metal is in an uptrend. The edge of `metals-etf-weekly-reversal-uptrend` was positive before costs, but it traded too often for its size. A larger fall gives a larger rebound for each trade, and fewer trades pay less in costs.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days, whenever that fall was below zero. It lost 96.3% net, Sharpe −0.53, and its return before costs wasn't positive. It bought into long bear markets.
- `metals-etf-weekly-reversal-uptrend` added a trend filter: the ETF's price must be above its 200-day mean. Its return before costs became positive, about 4% a year, and its drawdown fell to −66.5%. But it held a metal 40.9% of the time and traded nearly every week. The costs came to 109.9% of capital and took 127% of the return before costs. Sharpe −0.17, rejected.
- So the trend filter fixed the sign of the edge, and the costs are what is left. This revision keeps the filter and trades less.
- `metals-weekly-reversal-shock`, in another family on futures, bought only falls below −1.5 standard deviations and had no trend filter. It also lost. This revision has both filters.

## The mechanism

Short-term reversal is pay for liquidity. A seller who must sell fast, such as a fund that meets redemptions or a hedger, pushes the price below its value for a few days. The buyer who takes the other side is paid when the price recovers (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). The larger the forced sale, the larger the discount that the buyer gets. A small weekly fall is mostly noise, and buying it pays the spread for little expected rebound. In a bear market, a large fall is more often news than a forced sale, so the trend filter skips those. The losers are the impatient sellers in a rising market.

A z-score of the 5-day return over 63 days puts GLD, SLV and DBB on one scale. Without it, SLV and DBB, which move more, are chosen more often for a fall that is ordinary for them.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as `silver-hedgers-weekly-trades` records from the paper. Published in 2020. The run splits at the sample end, 2014-11-01.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks only above the 200-day mean. Open as literature issue #1772. It states no dates that could be read, so it gives no split.

## The exact rule

- Tickers: GLD, SLV and DBB, as in the family.
- At the start of each week, for each ticker, take its 5-day return and its z-score over the last 63 days (`zscore(return(price, 5), 63)`).
- Hold the ticker with the lowest z-score (`top: 1`), long, only when its z-score is below −1.5 and its price is above the mean of its last 200 prices. Hold bills otherwise.
- Parameters: `lookback` 5 and `trend` 200, from the family; `z_window` 63 and `threshold` −1.5, from `metals-weekly-reversal-shock`. None is tuned here.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a metal is held much less often than the uptrend unit's 40.9% of the time, perhaps 5% to 15%. The costs fall to a small share of the return before costs, and the mean return after costs is positive. The drawdown is smaller than the uptrend unit's −66.5%.

Refuted if the mean return after costs is at or below zero. That would say that a larger fall does not give a rebound large enough to pay for the trade. The unit is also rejected, as any unit is, if the deflated Sharpe ratio is below the harness's level. With few trades the test has little power, so a positive but small return will likely be rejected on that level.

## The result

The test: `scripts/backtest.py metals-etf-weekly-shock-uptrend`, on Yahoo's daily prices from 2005-09-07 to 2026-12-03 (5,344 periods), with idle cash at the three-month bill rate and UK tax. GLD trades from 2004, SLV from 2006 and DBB from 2007, so the early weeks choose among fewer tickers.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.088 against the level 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.041% a period.

| Metric | Strategy, net | `metals-etf-weekly-reversal-uptrend`, net (rerun) | Buy and hold (in effect GLD, #1184) | 1/N |
| --- | --- | --- | --- | --- |
| Total | +19.3% | −41.0% | +673.5% | |
| A year | +0.8% | −2.5% | +10.1% | +6.8% |
| Volatility | 7.9% | 16.6% | 18.6% | |
| Sharpe ratio | −0.08 | −0.17 | +0.52 | +0.42 |
| Max drawdown | −36.1% | −66.5% | −45.6% | −55.9% |

Bills returned 1.8% a year over the same span, so the strategy, at +0.8% a year, earned less than bills. It held a metal 7.1% of the time, against the uptrend unit's 40.9%. Its costs came to 33.1% of capital, against the uptrend unit's 109.9%. The harness reports that the costs take 57% of its Sharpe ratio before costs.

As a sum of returns over bills, the rule earned about +19% over 21 years before costs, and −14% after them. The uptrend unit earned about +49% before costs over the same span. These sums are before tax, so they are approximate. So the large-fall filter cut the costs by 70%, but it also cut the return before costs by 60%. The weeks it skipped held much of the edge.

**After the source.** The `after the source` check splits at Kang, Rouwenhorst and Tang's sample end, 1 November 2014. Before it, over 2,305 periods, the Sharpe ratio is −0.15 against the benchmark's +0.59. After it, over 3,039 periods, it is +0.37 against +0.64. So the rule did better after the source's sample end than before it, but under the benchmark in both spans.

**The thesis held in part.** Three of its expectations held: the unit held a metal 7.1% of the time, inside the 5% to 15% expected, its costs fell to about a third of the uptrend unit's, and its drawdown, −36.1%, is much smaller than −66.5%. But the claim did not hold. The return after costs is below bills, so the excess return is negative, which is what the thesis said would refute it. A larger fall did not give a rebound large enough to pay for the trade. Each trade did earn more before costs than the uptrend unit's, but the rule made too few of them to beat bills, and the costs still took more than the return over bills before costs.

The costs are still estimated from daily ranges for most of the sample (#1175). A better estimate could put the return before costs above bills. But even with no costs, about +0.9% a year over bills is far under 1/N's return, so a better cost estimate would not make it a candidate.

The rerun of the family also updated `metals-etf-weekly-reversal`'s and `metals-etf-weekly-reversal-uptrend`'s records to count 3 trials. Their verdicts stay rejected.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the family.
- **A quoted spread.** The ETFs' spreads are estimated for most of the sample (#1175). A history of quoted spreads is under `wanted` in the spec.
- **Few trades.** The unit held a metal in about 7% of weeks, so the test has little power.

## Literature issues opened

None. Kang, Rouwenhorst and Tang (2020) is open as #1107, and Connors and Alvarez as #1772. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.58% | +0.67% |
| Sharpe ratio, net | -0.122 | -0.109 |
| Maximum drawdown | -37.3% | -37.3% |
| Costs, of capital | 37.7% | 35.8% |
| Deflated Sharpe ratio | 0.008 | 0.010 |

The verdict does not change.
