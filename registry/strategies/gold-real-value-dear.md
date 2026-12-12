# Gold unless its real price is dear

Draw `draw-1211193709`: a revise draw for a quarterly strategy in the commodities market, on `gold-real-value`. It is the third trial in the `gold-real-value` family. This thesis was written before any test.

## In brief

- **Claim:** Gold's real price warns of below-average returns only when it is dear, so hold gold except then.
- **Rule:** Each quarter, hold GLD unless its price over US CPI is over one standard deviation above its 5-year mean, then bills.
- **Result:** Sharpe +0.05 against GLD's +0.39 from 2010 to 2026, with a drawdown of 35% against 46%; rejected.

## What failed before

The family has two trials. Both hold GLD only when gold is cheap in real terms, and bills otherwise:

- `gold-real-value`: GLD's 5-year return below CPI's 5-year change. Rejected, Sharpe +0.16 against GLD's +0.38 from 2010.
- `gold-real-value-zscore`: the z-score of GLD's price over CPI, on 1,260 daily bars, below zero. Rejected, Sharpe +0.27 against GLD's +0.38 from 2010.

Both write-ups name the same cause. Gold's real price was above its 5-year mean for most of the sample. So each rule held gold about a quarter of the time and missed most of gold's rises.

## The claim

The two rules read Erb and Harvey's claim too strongly. The claim is that a high real price comes before *below-average* real returns, not before losses. A rule that is in bills whenever the real price is above its mean gives up gold's average return in all of those quarters. This revision turns the rule around: hold GLD by default, and hold bills only when gold is dear, that is, when its real price is more than one standard deviation above its trailing 5-year mean. This earns more per unit of risk than holding GLD, because it steps out only in the quarters when gold's later return is lowest.

## The mechanism

As in `gold-real-value.md`. Over long periods an ounce of gold buys a roughly constant basket of goods. When the real price is far above its usual level, as after a run of fear buying, the later real return tends to be low. The ones who lose to the rule are buyers who pay the highest real prices for gold. The revision only changes which quarters count as "far above".

## The sources

- Erb, C. B. and Harvey, C. R. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42. NBER working paper w18706, January 2013. As before, only its abstract and indexed summaries were read: a real gold price above its historical average suggests below-average real returns over the next 10 years. The source states no sample end that was read, so the spec gives only the year it was published, 2013, as the two earlier trials do. Issue #1075 holds its review. No new source is cited, and this run reads no external pages.

## What the dependency graph says

GLD has no research report in `docs/tickers/`, and the committed graph `registry/graphs/all.json` lists GLD as a member without edges. The rule uses no graph edge.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance. Deflator: FRED's `CPIAUCSL`, read on GLD's bars as known at each bar (#1074).
- Horizon: quarterly. The rule acts at the start of each quarter.
- Signal: hold GLD when `zscore(ratio(price, series(fred.CPIAUCSL)), window) < $dear`, with `window: 1260` daily bars (about 5 years, as in both earlier trials) and `dear: 1`.
- Sizing: GLD's whole book when the signal holds, bills otherwise.
- Benchmark: the default, GLD bought and held.
- Family: `gold-real-value`.

The only change from `gold-real-value-zscore` is the line, from 0 to +1. One standard deviation is a round level chosen before the test, not tuned. No other level is tried in this trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above GLD's and a smaller drawdown, from being out of gold after its spikes in 2011, 2020 and 2024–2026, with a return close to GLD's.

Refuted if its Sharpe ratio is below GLD's, or its mean excess over GLD after costs and tax is at or below zero, or the deflated Sharpe ratio over the family's three trials is below the harness's level. A spike in the real price is also gold's strongest trend. If the rule steps out of gold during its runs and misses their rest, that counts against the thesis.

## The result

The test: `scripts/backtest.py gold-real-value-dear`, on Yahoo's GLD with CPI read on GLD's bars as known at each bar, idle cash at the three-month bill rate, and UK tax. The 1,260-bar window and the warm-up trim start the backtest on 2010-01-05, and it runs to 2026-12-10 (4,260 periods).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.421 against the level 0.95, over 3 trials in its family. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over GLD after costs and tax is −0.000244 a period.

| Metric | Strategy, net | GLD bought and held |
| --- | --- | --- |
| Total | +28.9% | +207.1% |
| A year | +1.5% | +6.9% |
| Volatility | 10.3% | 16.9% |
| Sharpe ratio | +0.05 | +0.39 |
| Max drawdown | −35.1% | −45.6% |

The book held GLD 50.2% of the time. Costs were 0.7% of capital over the run. Against random timing with the same exposure, it ranks at the 12.6th percentile (p = 0.874). In the quarters it held gold, its return was the same as GLD's, as it must be, so all of the shortfall is from the quarters in bills.

**The after-the-source check.** Before Erb and Harvey's publication (to 2013-12-31, 1,005 periods) its Sharpe ratio was −0.63 against GLD's +0.17. After it (3,255 periods) it was +0.46 against GLD's +0.59, with a mean excess of −0.020% a period. The edge did not hold after the source either.

**The thesis did not hold.** It expected a Sharpe ratio above GLD's, and named a lower one as a refutation: +0.05 is far below +0.39, and the excess over GLD is negative. The drawdown was smaller, but it is still 35%. The quarters show why. The book was in bills from 2010 to the first quarter of 2013, through GLD's rise to its 2011 peak. It came back into gold in the second quarter of 2013, when GLD fell 23%, and held it through the fall to 2015. It was in bills again from the third quarter of 2019 to the third quarter of 2021, and from the second quarter of 2024 to the end, through most of gold's two largest runs. This is the risk that the thesis named: a real price one standard deviation above its 5-year mean is also gold's strongest trend. The rule stepped out during gold's runs, missed their rest, and was back in for the falls after them.

The rule did worse than both earlier trials (Sharpe +0.16 and +0.27 over the same span). So the earlier failures were not only from being out of gold too much: in this sample, a high real price against its 5-year mean came before *higher* returns, not lower. Three tests of the golden constant over 5 years now fail. A further revision on GLD alone is unlikely to help, because the 5-year window measures a trend, not the century-long level the paper uses.

The family rerun (`--family`) left both earlier members rejected, now over 3 trials each.

## What it did without

- **A long history.** The paper's average is over a century, and its horizon is 10 years. GLD starts in 2004, so the window is 5 years. No registered dataset has a gold price before 2000 that is free to read: `norgate-futures` is paid, and FRED's LBMA gold fixes are not registered.
- **The paper.** Only its abstract and summaries were read. #1075 holds its review.
- **A tuned line.** The line of one standard deviation was chosen before the test, and no other was tried.

## Literature issues opened

None. The only source, Erb and Harvey (2013), already has issue #1075.
