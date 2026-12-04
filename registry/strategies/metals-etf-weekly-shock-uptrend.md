# Weekly reversal in metal ETFs, after a large fall in an uptrend only

Draw `draw-1204082104`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-weekly-reversal`. This thesis was written before any test.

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
