# Metal ETFs held from a shared stretch below their mean to its return, in an uptrend only

Draw `draw-1218015915`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-stretch-band-uptrend`. It is the sixth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## In brief

- **Claim:** A metal ETF stretched below its 20-day mean together with another metal reverts to the mean, and a lone stretch does not.
- **Rule:** Each week, hold equally each of GLD, SLV and DBB above its 200-day mean from a stretch 1.5 standard deviations below its 20-day mean, shared by another metal, until it is back at the mean, else bills.
- **Result:** Sharpe +0.11 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 32% against 57%; rejected.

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

## The result

The test: `scripts/backtest.py metals-etf-stretch-band-shared`, on Yahoo's daily prices from 2005-09-07 to 2026-12-17 (5,354 periods), with idle cash at the three-month bill rate and UK tax. GLD trades from 2004, SLV from 2006 and DBB from 2007.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.213 against the level 0.95, over the family's 6 trials. The mean excess over the benchmark after costs and tax is −0.034% a period.

| Metric | Strategy, net | `metals-etf-stretch-band-uptrend`, net (rerun) | `metals-etf-stretch-band-slots`, net (rerun) | Buy and hold | 1/N |
| --- | --- | --- | --- | --- | --- |
| Total | +78.2% | +49.1% | +83.7% | +342.2% | |
| A year | +2.8% | +1.9% | +2.9% | +7.2% | +6.7% |
| Volatility | 9.7% | 11.3% | 5.5% | 22.0% | |
| Sharpe ratio | +0.12 | +0.06 | +0.21 | +0.35 | +0.33 |
| Max drawdown | −30.9% | −32.9% | −14.8% | −56.9% | −55.9% |
| Time in market | 14.9% | 22.3% | 22.2% | | |
| Mean gross exposure | 14.9% | 22.2% | 10.3% | | |
| Costs, of capital | 54.5% | 69.6% | 34.0% | | |
| Costs ÷ mean gross exposure | 3.67 | 3.13 | 3.29 | | |
| In-market excess a period | −0.003% | +0.002% | −0.001% | | |

Bills returned 1.8% a year over the same span, so the strategy earned about 1.0% a year more than bills. It was in the market 14.9% of the time, in 798 periods and 79 spells, inside the 8% to 15% expected. The harness reports that its costs take 39% of its Sharpe ratio before costs, over Carver's limit of a third. The parent's took 54%.

In its weeks in the market, the strategy earned +0.059% a period against the benchmark's +0.062%, an excess of −0.003% a period. The in-market PSR is 0.82, under the pool's 0.95. The exposure null puts it at the 56th percentile of random holdings with the same exposure, so the timing is not distinct from chance.

**After the source.** The `after the source` check splits at Kang, Rouwenhorst and Tang's sample end, 1 November 2014. Before it, over 2,305 periods, the Sharpe ratio is +0.15 against the benchmark's +0.37. After it, over 3,049 periods, it is +0.42 against +0.50. The mean excess over the benchmark is below zero in both spans (−0.028% and −0.022% a period). In its weeks in the market after the split, the excess is +0.027% a period, but the rule holds bills most of the time, so it still earns less than the benchmark over the whole span.

**The thesis is refuted.** The first test of the thesis failed: in its weeks in the market, the unit earned −0.003% a period over the benchmark, below the parent's +0.002% on the same data. So a stretch that two or three metals share did not revert better, for each week held, than the parent's mix of shared and lone stretches. The second test passed: the Sharpe ratio after costs, +0.12, is above the parent's +0.06. But that rise comes from fewer weeks in the market and so lower costs, 54.5% of capital against 69.6%, not from a better trade: the costs for each unit of exposure rose, from 3.13 to 3.67, because the shared condition closes a metal when the other metal's band closes. The slot unit's higher return for each unit of exposure was not from lone stretches that failed to revert. It came from the smaller size that the slot gave each stretch. Its Sharpe ratio, +0.21, stays the family's best.

The rerun of the family updated the records of `metals-etf-weekly-reversal`, `metals-etf-weekly-reversal-uptrend`, `metals-etf-weekly-shock-uptrend`, `metals-etf-stretch-band-uptrend` and `metals-etf-stretch-band-slots` to count 6 trials, on data to 2026-12-17. Their verdicts stay rejected.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the family.
- **A cause for each fall.** The shared condition is a proxy for selling of metals as a group. A record of flows out of commodity index funds, or of margin changes at the exchanges, would name the forced sales directly. The registry has neither, and this unattended run could not add one without the web.
- **A quoted spread.** The ETFs' spreads are estimated from daily ranges before 2024 (#1175). A history of quoted spreads is under `wanted` in the spec.
- **A daily exit.** The strategy acts once a week, so a position that gets back to its mean during the week is held to the next week's start.

## Literature issues opened

None. Kang, Rouwenhorst and Tang (2020) is open as #1107, and Connors and Alvarez as #1772. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.52% | +2.61% |
| Sharpe ratio, net | +0.103 | +0.111 |
| Maximum drawdown | -32.4% | -32.4% |
| Costs, of capital | 59.7% | 56.7% |
| Deflated Sharpe ratio | 0.134 | 0.145 |

The verdict does not change.
