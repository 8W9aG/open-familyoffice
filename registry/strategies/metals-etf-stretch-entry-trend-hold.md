# Metal ETFs bought at a stretch below their mean and held for a quarter in an uptrend

Draw `draw-1226202721`: a revise draw for a weekly strategy in the commodities market. It revises `metals-etf-weekly-reversal`. This thesis was written before any test of this rule.

## In brief

- **Claim:** A metal ETF bought at a stretch below its mean in an uptrend, and held for a quarter, earns more after costs than one sold at the mean.
- **Rule:** Each week, hold a third in each of GLD, SLV and DBB above its 200-day mean and stretched 1.5 standard deviations below its 20-day mean in the last 63 days, else bills.
- **Result:** Sharpe +0.30 against buy and hold's +0.35 from 2005 to 2026, with a drawdown of 38% against 57%; rejected.

## The claim

In an uptrend, a large fall below the 20-day mean is a good time to buy a metal ETF, but the return to that mean is a bad time to sell it. A metal bought at a stretch, and then held for a quarter while its uptrend lasts, earns more after costs than one sold as soon as it is back at its mean.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days. It bought into long bear markets and lost before costs too.
- `metals-etf-weekly-reversal-uptrend` added a 200-day trend filter. The return before costs became positive, and weekly trades took all of it.
- `metals-etf-weekly-shock-uptrend` bought only after large falls. It traded less, but it earned less before costs too.
- `metals-etf-stretch-band-uptrend`, `metals-etf-stretch-band-slots` and `metals-etf-stretch-band-shared` held each stretched metal until it was back at its 20-day mean. The slots unit is the family's best, at a Sharpe ratio of +0.19 in its record of 2026-12-18. Its write-up found that its costs came from opening and closing positions, not from resizing them. It held a mean gross exposure of only 10%, so it earned near to bills.

So the family has two faults left. Each entry pays for one short holding period, and the capital is in bills most of the time. This revision changes only the exit, which bears on both.

## The mechanism

The entry is the family's: short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer is paid when the price recovers. The 200-day filter skips falls in a bear market, which are more often news.

The holding is new. A metal above its 200-day mean is in a trend, and trends in commodities have gone on for up to a year (Moskowitz, Ooi and Pedersen 2012, reviewed in `docs/literature/time-series-momentum.md`). They pay the buyer who takes risk from hedgers, and they come from investors who react slowly to news. The rebound pays for the entry, and the trend then pays for the holding. One round trip is spread over a quarter, not a few weeks. The losers are the impatient sellers in a rising market.

**This idea carries hindsight.** It comes from the family's own results on the same prices, and the metals rose strongly in 2024 and 2025, which any longer holding catches. So it counts as a further trial in the family, and a gain over the earlier units is partly a gain from more exposure. The tests below separate the two.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), on time-series momentum. Reviewed in `docs/literature/time-series-momentum.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks above the 200-day mean. Open as literature issue #1772.

## What the dependency graph says

`docs/tickers/GLD.md` section 4, with data through 2026-12-10, says that the latest build has no usable edge into GLD. SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge.

## The exact rule

- Tickers: GLD, SLV and DBB.
- Hold a ticker when both are true:
  - the lowest value of `zscore(price, 20)` over its last 63 bars is below −1.5, so it was stretched in the last quarter;
  - its price is above the mean of its last 200 prices.
- Sizing: equal weights, long, with `cap: 0.3333`, as in `metals-etf-stretch-band-slots`. So each held metal takes a third of capital, and the rest earns the bill rate.
- The strategy acts once a week.
- Parameters: the stretch of 20 bars, the line of 1.5, the trend of 200 bars and the cap are the family's. The hold of 63 bars is one quarter of trading days. No other value is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a mean gross exposure of 25% to 40%, against the slots unit's 10%. Costs for each unit of mean gross exposure less than half the slots unit's 3.29. A Sharpe ratio after costs of +0.25 to +0.40, near the benchmark's +0.35, with a much smaller drawdown. The deflated Sharpe ratio will very likely stay below the harness's level, so the verdict will likely stay rejected.

Refuted if any of these is true:

- The Sharpe ratio after costs is at or below that of `metals-etf-stretch-band-slots` on the same data.
- The costs for each unit of mean gross exposure are not at least halved.
- The exposure null puts the unit at or below the 50th percentile of random holdings with the same exposure. Then the gain is from more exposure to rising metals, and not from the time of entry or the trend.

## The result

The test: `scripts/backtest.py metals-etf-stretch-entry-trend-hold`, on Yahoo's daily prices from 2005-09-07 to 2026-12-24 (5,359 periods), with idle cash at the three-month bill rate. GLD trades from 2004, SLV from 2006 and DBB from 2007. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.273 against the level 0.95, over the family's 7 trials. StepM does not reject a zero alpha. After costs and UK tax, the mean excess over the benchmark is −0.027% a period.

| Metric | Strategy | `metals-etf-stretch-band-slots`, to 2026-12-17 | Buy and hold | 1/N |
| --- | --- | --- | --- | --- |
| Total | +159.2% | +79.1% | +331.2% | |
| A year | +4.6% | +2.8% | +7.1% | +6.5% |
| Volatility | 11.6% | 5.5% | 22.0% | |
| Sharpe ratio | +0.29 | +0.19 | +0.35 | +0.33 |
| Max drawdown | −37.8% | −14.9% | −56.9% | −55.9% |
| Time in market | 76.7% | 22.2% | | |
| Mean gross exposure | 45.9% | 10.3% | | |
| Costs, of capital | 50.3% | 36.9% | | |
| Costs ÷ mean gross exposure | 1.10 | 3.58 | | |
| Exposure null, percentile | 46th | 64th | | |

Bills returned 1.8% a year over the same span, so the strategy earned about 2.8% a year more than bills. Its Sharpe ratio is the family's best. The harness reports that its costs take 22% of its Sharpe ratio before costs, within Carver's limit of a third.

**After the source.** The `after the source` check splits at Kang, Rouwenhorst and Tang's sample end, 1 November 2014. Before it, over 2,305 periods, the Sharpe ratio is +0.42 against the benchmark's +0.37. After it, over 3,054 periods, it is +0.48 against +0.49. The mean excess over the benchmark is below zero in both spans (−0.014% and −0.019% a period). So the rule showed no edge over the benchmark after the source's date.

**The thesis is refuted.** Two of its three tests passed, and the third failed:

- **Passed:** the Sharpe ratio after costs, +0.29, is above the slots unit's +0.19. The slots unit's record ends one week earlier.
- **Passed:** the costs for each unit of mean gross exposure fell by 69%, from 3.58 to 1.10. The thesis needed a half.
- **Failed:** the exposure null puts the unit at the 46th percentile of random holdings with the same exposure. The thesis needed more than the 50th.

So the longer holding cured the cost fault, as the thesis said. But the unit's times in the market were no better than random times with the same exposure. The gain over the earlier units comes from more exposure to metals that rose, bought at a lower cost. The entry at a stretch and the trend filter added no timing that this test can see.

The mean gross exposure, 45.9%, is also above the 25% to 40% expected. A metal in an uptrend falls 1.5 standard deviations below its 20-day mean often. So the stretch in the last 63 days is true for much of the uptrend, and the rule is close to a plain 200-day trend rule. No run here measured that plain rule.

The family's other six records were rerun to count 7 trials, each as of its own record's time. Their verdicts stay rejected. Four of them, the shock unit and the three stretch-band units, also moved by a small amount, because they had not run since the harness limited purchases to the cash that a bar has (#4243). No Sharpe ratio moved by more than 0.01.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures, as in the family.
- **A quoted spread.** The ETFs' spreads are estimated from daily ranges for most of the sample (#1175). A history of quoted spreads is under `wanted` in the spec.
- **A control without the stretch.** A 200-day trend rule in the same slots would show directly what the entry adds. It would be a further trial, and the exposure null already answers the thesis's question.

## Literature issues opened

None. Kang, Rouwenhorst and Tang (2020) is open as #1107, and Connors and Alvarez as #1772. Lehmann (1990) and Moskowitz, Ooi and Pedersen (2012) are reviewed in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.57% | +4.63% |
| Sharpe ratio, net | +0.291 | +0.296 |
| Maximum drawdown | -37.8% | -37.8% |
| Costs, of capital | 50.3% | 47.6% |
| Deflated Sharpe ratio | 0.273 | 0.287 |

The verdict does not change.
