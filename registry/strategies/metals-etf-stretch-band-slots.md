# Metal ETFs held in fixed slots from a stretch below their mean to its return, in an uptrend only

Draw `draw-1212181840`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-stretch-band-uptrend`. It is the fifth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## In brief

- **Claim:** A fixed slot of a third for each stretched metal ETF removes resizing trades and so cuts costs for each unit of exposure.
- **Rule:** Each week, hold a third in each of GLD, SLV and DBB above its 200-day mean from a stretch 1.5 standard deviations below its 20-day mean until it is back at the mean, else bills.
- **Result:** Sharpe +0.20 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 15% against 57%; rejected.

## The claim

The parent rule's costs come partly from trades that earn nothing. With equal weights, each time that a second metal opens or closes its band, the rule resizes the metal that it already holds. It sells half of that position, or buys it back, and pays the spread for no change in the bet on that metal. A fixed slot of a third of capital for each metal removes those trades. Each position is then bought once when its band opens and sold once when it closes. So the cost for each unit of exposure falls, and the return after costs for each unit of exposure rises.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days. It bought into long bear markets and lost, before costs too.
- `metals-etf-weekly-reversal-uptrend` added a 200-day trend filter. Costs took 127% of the return before costs.
- `metals-etf-weekly-shock-uptrend` bought only z-scores of the 5-day return below −1.5. Costs fell, but the return before costs fell more. Sharpe −0.08, rejected.
- `metals-etf-stretch-band-uptrend` held each stretched metal until its price was back at its 20-day mean. Its return before costs, about 5% a year, is the largest in the family. But costs came to about 3.3% a year and took 54% of its Sharpe ratio before costs, and it earned +1.9% a year against bills' 1.8%. Sharpe +0.06, rejected. Its in-market excess over the benchmark was −0.025% a period.
- That rule weighted the held metals equally. So a lone metal took all the capital, and it was cut to a half or a third whenever another metal's band opened. The parent's write-up did not measure these resizing trades. This revision removes them. It does not change which metal is held or when.

## The mechanism

The mechanism of the family is unchanged. Short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer is paid when the price recovers. The trade is complete when the price is back at its recent mean. In a bear market a large fall is more often news, so the 200-day filter skips those. The losers are impatient sellers in a rising market.

The change is to the cost side. A spread is paid on each change in a position, and a resize of a held metal changes it with no new information. A fixed slot keeps the size of each bet the same from its open to its close.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. Published in 2020. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks above the 200-day mean and sell on the recovery. Open as literature issue #1772. It states no dates, so it gives no split.

## What the dependency graph says

As for the parent: `docs/tickers/GLD.md` section 4 says that the latest build has no usable edge into GLD, and SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge.

## The exact rule

- Tickers: GLD, SLV and DBB.
- Position: `band(0 − zscore(price, 20), open 1.5, close 0, window 20)`, as in the parent. The long side opens when the price is more than 1.5 standard deviations below its 20-day mean. It closes when the price is back at or above the mean, or 20 bars after the last bar past the open line.
- Hold every ticker whose band is long and whose price is above the mean of its last 200 prices. Hold bills in the rest.
- Sizing: equal weights, long, with `cap: 0.3333`. So each held metal takes a third of capital, whether one, two or three are held. The rest earns the bill rate. This is the only change from the parent.
- The strategy acts once a week.
- Parameters: all as in the parent. The cap of a third is 1/N for three tickers, so no value is chosen. No other value is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: the time in the market stays at the parent's 22.3%, because the signal is the same. The mean gross exposure falls from the parent's 22.2% to about 8% to 10%. The costs fall by more than the exposure falls, so the costs for each unit of mean gross exposure are lower than the parent's (69.6% / 0.222, about 3.1). The share of the Sharpe ratio before costs that the costs take falls below the parent's 54%. The Sharpe ratio after costs is above the parent's +0.06. The return a year is near bills', because the unit holds little risk. It will earn much less than 1/N, so the verdict will very likely stay rejected.

Refuted if the costs for each unit of mean gross exposure are not at least a fifth lower than the parent's, which would say that the resizing trades were not a material part of the costs. It is also refuted if the Sharpe ratio after costs is at or below the parent's +0.06.

## The result

The test: `scripts/backtest.py metals-etf-stretch-band-slots`, on Yahoo's daily prices from 2005-09-07 to 2026-12-11 (5,350 periods), with idle cash at the three-month bill rate and UK tax. GLD trades from 2004, SLV from 2006 and DBB from 2007.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.295 against the level 0.95, over the family's 5 trials. StepM does not reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.031% a period.

| Metric | Strategy, net | `metals-etf-stretch-band-uptrend`, net (rerun) | Buy and hold | 1/N |
| --- | --- | --- | --- | --- |
| Total | +83.5% | +49.0% | +343.4% | |
| A year | +2.9% | +1.9% | +7.3% | +6.7% |
| Volatility | 5.5% | 11.3% | 22.0% | |
| Sharpe ratio | +0.21 | +0.06 | +0.35 | +0.33 |
| Max drawdown | −14.8% | −32.9% | −56.9% | −55.9% |
| Mean gross exposure | 10.3% | 22.2% | | |
| Costs, of capital | 34.0% | 69.6% | | |
| Costs ÷ mean gross exposure | 3.29 | 3.13 | | |

Bills returned 1.8% a year over the same span, so the strategy earned about 1.1% a year more than bills. It was in the market 22.3% of the time, as the parent was, in 1,191 periods and 106 spells. The harness reports that its costs take 29% of its Sharpe ratio before costs, within Carver's limit of a third. The parent's costs took 54%.

In its weeks in the market, the strategy earned +0.030% a period against the benchmark's +0.031%, an excess of −0.001% a period. The in-market PSR is 0.91, under the pool's 0.95. The exposure null puts it at the 66th percentile of random holdings with the same exposure, so the timing is not distinct from chance.

**After the source.** The `after the source` check splits at Kang, Rouwenhorst and Tang's sample end, 1 November 2014. Before it, over 2,305 periods, the Sharpe ratio is +0.30 against the benchmark's +0.37. After it, over 3,045 periods, it is +0.75 against +0.50. So after the source's sample end the Sharpe ratio is above the benchmark's. The mean excess return is still below the benchmark's in both spans (−0.024% a period after), because the unit holds little risk.

**The thesis is refuted.** The thesis said that the resizing trades were a material part of the parent's costs, so the costs for each unit of exposure would fall by at least a fifth. They did not fall: they are 3.29 against the parent's 3.13, about 5% higher. The costs fell by 51%, and the mean gross exposure fell by 54%. So the parent's costs came from opening and closing positions, not from resizing them.

The second test of the thesis passed: the Sharpe ratio after costs, +0.21, is above the parent's +0.06. But the mechanism that the thesis named does not explain it. The return before costs for each unit of exposure rose, from about 23% a year in the parent to about 44%. Equal weights put all the capital in a lone stretched metal, and a third in each when all three were stretched. A fixed slot gives each stretch the same size. So the result suggests that a lone metal's stretch reverted less than a stretch shared by two or three metals. That idea was found after the test. A rule built on it would be a new trial in this family, and its thesis must say that it was found here.

The rerun of the family updated the records of `metals-etf-weekly-reversal`, `metals-etf-weekly-reversal-uptrend`, `metals-etf-weekly-shock-uptrend` and `metals-etf-stretch-band-uptrend` to count 5 trials. Their verdicts stay rejected.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the family.
- **A quoted spread.** The ETFs' spreads are estimated from daily ranges before 2024 (#1175). GLD and SLV take issuer quotes from 2024. DBB has no quote in the registry, and none could be added in this unattended run without the web. A history of quoted spreads is under `wanted` in the spec.
- **A daily exit.** The strategy acts once a week, so a position that gets back to its mean during the week is held to the next week's start.

## Literature issues opened

None. Kang, Rouwenhorst and Tang (2020) is open as #1107, and Connors and Alvarez as #1772. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.78% | +2.85% |
| Sharpe ratio, net | +0.191 | +0.202 |
| Maximum drawdown | -14.9% | -14.9% |
| Costs, of capital | 36.9% | 34.6% |
| Deflated Sharpe ratio | 0.170 | 0.188 |

The verdict does not change.
