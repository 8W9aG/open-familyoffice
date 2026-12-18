# Metal ETFs held from a shared stretch below their mean to its return, in an uptrend only

Draw `draw-1218015915`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-stretch-band-uptrend`. It is the sixth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## The claim

A stretch below the 20-day mean that two or three metal ETFs share at one time reverts to the mean. A stretch in one metal alone does not revert by enough to pay for the trade. So the parent's rule, held only when at least two of GLD, SLV and DBB are stretched at once, earns more for each unit of exposure than the parent, and its excess over the benchmark in its weeks in the market is above zero.

## What failed before

- `metals-etf-stretch-band-uptrend`, the drawn unit, held each metal above its 200-day mean from a stretch 1.5 standard deviations below its 20-day mean until it was back at the mean. It earned +1.9% a year against bills' 1.8%, Sharpe +0.06, rejected. In its weeks in the market it earned +0.032% a period against the benchmark's +0.031%: no edge after costs, and none distinct from chance.
- `metals-etf-stretch-band-slots` held the same signal in fixed slots of a third. Its Sharpe ratio rose to +0.21, but not by the mechanism that its thesis named: the costs for each unit of exposure did not fall. The return before costs for each unit of exposure rose from about 23% a year to about 44%. Equal weights put all the capital in a lone stretched metal, and a third in each when all three were stretched. A fixed slot gives each stretch the same size. So that write-up suggested that a lone metal's stretch reverts less than a shared one.

**This idea was found after a test.** It comes from the comparison of two members of this family on the full sample, so it carries hindsight. It is a new trial in the family, and the deflated Sharpe ratio counts it as the sixth.

## The mechanism

Short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer who takes the other side is paid when the price recovers. Metal ETFs are sold together when an investor cuts commodity or precious-metal exposure as a whole: a fund that rebalances, a margin call, or a flow out of commodity index products. That selling is not about one metal's supply or demand, so it is the kind of pressure that reverts. A fall in one metal alone is more often news about that metal: a mine strike, a change in industrial demand, or a central bank's gold sales. News moves the value, so the price does not return to its old mean. The shared condition keeps the first kind of fall and skips the second. The losers are the forced sellers of metals as a group in a rising market.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. Published in 2020. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks only above the 200-day mean, and sell on the recovery. Open as literature issue #1772. It states no dates that could be read, so it gives no split.
- The shared condition comes from this family's own result (`metals-etf-stretch-band-slots`, merged in December 2026), not from a source. No source in `docs/literature/` tests it.

## What the dependency graph says

`docs/tickers/GLD.md` section 4 says that the latest build has no usable edge into GLD, and SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1 and +0.004 at lag 5, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge. It rests on a joint stretch across three tickers, which a pairwise linear edge does not measure.

## The exact rule

- Tickers: GLD, SLV and DBB, as in the family.
- Band: `band(0 − zscore(price, 20), open 1.5, close 0, window 20)`, as in the parent. It is 1 when the long side is open.
- Shared: the ticker's `percentile` of the band across the three tickers is below `shared` 0.9. For a ticker whose band is long, the percentile is 1.0 when it is the only long band, 0.83 when two are long, and 0.67 when all three are. While only two tickers have prices (2006 to 2007), it is 1.0 alone and 0.75 with the other. So the test reads "at least one other priced metal's band is long too".
- Hold every ticker whose band is long, whose band is shared, and whose price is above the mean of its last 200 prices, with equal weights, as in the parent. Hold bills in the rest. The other stretched metal need not be in an uptrend: the shared condition reads the selling, not the trend.
- The strategy acts once a week, as the family does.
- Parameters: `stretch` 20, `open` 1.5, `close` 0, `hold` 20 and `trend` 200 are the parent's. `shared` 0.9 has no tuning: any value between 0.84 and 0.99 gives the same rule with three tickers. No other rule is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: the unit is in the market less of the time than the parent's 22.3%, perhaps 8% to 15%. Its return before costs for each unit of mean gross exposure is above the parent's, about 23% a year. In its weeks in the market, its mean excess over the benchmark is above zero, and above the parent's +0.001% a period. Its Sharpe ratio after costs is above the parent's +0.06. It holds bills most of the time, so it will very likely earn less than 1/N, and the verdict will very likely stay rejected.

Refuted if the mean excess over the benchmark in its weeks in the market is at or below the parent's +0.001% a period, which would say that a shared stretch reverts no better than a lone one. It is also refuted if the Sharpe ratio after costs is at or below the parent's +0.06.
