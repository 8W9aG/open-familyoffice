# Index futures while US output is below its trend and rising again

Draw `draw-1231220015`: a revise draw for a quarterly strategy in the futures market, on `index-futures-output-gap`. This thesis was written before any test.

## In brief

- **Claim:** US stocks earn more over bills once US output that is below its trend has begun to rise.
- **Rule:** Each quarter, hold ES and NQ if industrial production's two-year change is below its ten-year median and output rose over three months, else bills.
- **Result:** Sharpe +0.31 against the two futures' +0.41 from 2000 to 2026, with a drawdown of 39% against 66%; rejected.

## The claim

`index-futures-output-gap` held E-mini S&P 500 (`ES`) and E-mini Nasdaq-100 (`NQ`) futures in the quarters that started with US output below its trend. It was rejected: Sharpe +0.28 against +0.41 for the two futures held. Its write-up names two faults:

- **It bought while the slump was still under way.** It entered in April 2001 and January 2008, and took most of both falls.
- **Its measure of trend moved with the slump.** The mean of ten years of two-year changes falls after a deep slump. Output can then look above trend for years, which may be why the rule stayed out from 2011 to 2016.

This revision mends each fault with one change. It holds the two futures only when output is below trend **and rose over its last three months**. It also takes the median of the ten years in place of the mean. The claim is that this rule has a higher net Sharpe ratio than the two futures held all the time.

## The mechanism

When output is below its trend, investors can bear less risk, and they ask for a higher return to hold stocks. While output still falls, that required return is still rising. A rising required return pushes prices down, so the buyer who comes early takes a loss first. Once output turns up, the required return is high and has begun to fall, so the buyer earns both the premium and the rise in prices. Who loses: the investors who sold in the slump and wait until output is back at its trend before they buy again.

A slump of two years fills under a quarter of a ten-year window. It pulls the mean of the window down by its depth, but it moves the median only by a few places.

## The sources

- **Main source:** Cooper, I. and Priestley, R. (2009), "Time-Varying Risk Premiums and the Output Gap", *The Review of Financial Studies* 22(7). The [project's review](../../docs/literature/review-4466.md) is partial: it read the abstract and a secondary account. That account gives a sample of 1948 to 2005, which the review marks as unverified, so no sample end is given here. `published: 2009`.
- **The turn:** Lustig, H. and Verdelhan, A. (2012), "Business Cycle Variation in the Risk-Return Trade-Off", *Journal of Monetary Economics* 59(S), S35–S49. **Only the abstract was read**, because no copy of the text could be fetched. It says that expected returns on stocks, adjusted for volatility, are much higher in recessions than in expansions. It tests strategies that "buy or sell shortly after business cycle turning points that are identifiable in real time", held for up to a year. It does not say in the abstract that returns are low early in a recession. That step is this thesis's own.
- **The evidence against it:** [Welch and Goyal's review of equity-premium predictors](../../docs/literature/welch-goyal-equity-premium.md) finds that most predictors fail out of sample.
- **The parent's write-up.** Both changes come from it, after its test, so they carry hindsight of 2001, 2008 and 2011 to 2016. The spec counts this unit as a second trial in the parent's family. No span of the backtest is free of that hindsight, not even the one after 2009.
- **What the project has tested:** `fx-dollar-industrial-production-trend` made a similar repair for the dollar, with a gate on price, and was rejected. `spy-growth-trend-timing` leaves `SPY` when output falls and its price trend is down. This rule also stays out when output falls, but it reads no price.

**The dependency graph.** `ES` has no research report. The report on [`NQ`](../../docs/tickers/NQ.md) says that the latest build has no usable edge. The thesis uses no edge.

## The exact rule

- **Tickers:** `ES` and `NQ`, Yahoo's continuous front months, back-adjusted by the harness.
- **Output:** FRED's `INDPRO`, US industrial production, monthly and seasonally adjusted, as known at the bar.
- **Below trend:** the change in `INDPRO` over its last 24 monthly values is below the median of that change over the last 120 monthly values.
- **Rising again:** the change in `INDPRO` over its last 3 monthly values is above 0.
- **Position:** at the start of each quarter, hold `ES` and `NQ` in equal shares if both are true. Otherwise hold bills.
- **Benchmark:** the default, the two futures bought and held, and 1/N of them.
- The 24 and the 120 are the parent's. The 3 is the length of the holding period, one quarter. None was searched, and no other value will be tried.

## The result expected, and what refutes it

- **Expected:** in the market in about a third of the quarters, with a smaller largest loss than the parent's 56%, and a Sharpe ratio a little above that of the two futures held.
- **Refuted** if the net Sharpe ratio is not above that of the two futures held, or if the rule fails the deflated Sharpe ratio over the family's two trials. Also refuted if the mean excess over the benchmark after 2009 is not above 0.
- **Weaknesses known before the test:** output rose in early 2002 while stocks fell until October, so the rule may take that fall. Three months of `INDPRO` are noisy, and a storm or a strike can turn the sign. With fewer quarters held than the parent, the test has even less power. A rule in bills most of the time also gives up the long rise of stocks.

## The result

The test: `uv run python scripts/backtest.py index-futures-output-gap-turn`, the family's second trial, from 2000-10-03 to 2026-12-29 (6,624 daily periods). The figures are net of costs. The parent's column is its own record, which ends four trading days earlier.

| | This rule | The parent | `ES` and `NQ` held |
| --- | ---: | ---: | ---: |
| Return a year | +4.6% | +5.0% | +8.1% |
| Volatility | 10.1% | 15.7% | 21.5% |
| Sharpe ratio | +0.31 | +0.28 | +0.41 |
| Largest loss | −38.6% | −56.5% | −65.6% |
| Time in the market | 32% | 44% | 100% |

**Verdict: rejected.** The deflated Sharpe ratio is 0.937 against the level 0.95, over two trials. StepM does not reject a zero alpha. The monthly Sharpe ratio is 0.023 below the benchmark's (p = 0.64).

**The thesis did not hold.** Each of its three refutations is met: the Sharpe ratio is below that of the two futures held, the rule fails the deflated Sharpe ratio, and the mean excess after 2009 is −0.047% a day. Two of its forecasts did hold. The rule was in the market for about a third of the time, and its largest loss is smaller than the parent's.

**After the source.** To the end of 2009 the rule's Sharpe ratio was +0.42 against −0.05. After it, over 4,274 periods, it was +0.61 against +0.96. The parent had +0.11 and +0.91. So the revision helped only in the years whose losses suggested it, and it did worse than the parent in the years since.

**When it held.** The rule was in the market in ten spells:

| Held from | To | `ES` and `NQ` held |
| --- | --- | ---: |
| April 2002 | January 2003 | −26% |
| April 2003 | July 2003 | +18% |
| October 2003 | October 2006 | +30% |
| April 2007 | October 2007 | +14% |
| October 2009 | April 2011 | +35% |
| October 2016 | January 2017 | +3% |
| April 2017 | October 2017 | +9% |
| October 2020 | April 2021 | +17% |
| July 2021 | April 2022 | +2% |
| July 2024 | October 2024 | +2% |

## Why it failed

These checks read the recorded returns and the stored releases of `INDPRO` after the test. They are not trials and are not in the ledger. The two conditions, rebuilt from the releases known at each quarter's start, match the recorded position in all 104 quarters from 2001.

**Waiting for the turn cuts both ways.** It kept the rule out of the falls of 44% to April 2002 and 44% from October 2007 to April 2009. But stocks turned before output did. The rule was still in bills from April to October 2009, when the two futures gained 31%, and from April to October 2020, when they gained 52%. At the start of July in both years, output was still lower than three months before. A premium that is paid when prices turn is gone, in large part, by the time that output shows the turn.

**The median did not mend the measure.** The rule was in bills from April 2011 to October 2016, while the two futures gained 94%. In 18 of those 22 quarters, output was above trend by the median too. The fault is in the two-year change, not in the average that it is compared with. In April 2011 the change was +6.9%, because it was counted from near the bottom of the slump, and the median was +1.8%. A two-year change forgets the level of output before the slump. It calls a recovery a boom: output stayed under its peak of 2007 until late 2013.

**The signal does not sort the quarters.** The two futures earned a mean of 2.5% over bills in the 33 quarters mostly held, and 1.8% in the 72 others (t = 0.30). From 2010 the two means are 3.8% and 3.6% (t = 0.09). The harness agrees: against random timing at the same exposure, the rule is at the 47th percentile (p = 0.53).

**The weakness named before the test showed up.** The largest loss runs from April to October 2002, when output rose and stocks fell.

## What it did without

- **A gap measured on the level of output.** The paper's gap, as the secondary account describes it, is the distance of output from a fitted time trend. That measure keeps the level before the slump, so it may not make this error. The grammar has no fitted time trend. It was not tested here, and the family has now used two trials on the same three slumps. A third should wait for the review of the paper in #4466.
- **Years before 2000.** The two futures start in September 2000 on Yahoo.
- **A quoted spread for `ES` and `NQ`.** The harness estimates it from daily ranges, which overstates it for futures (#1659). Costs took 12% of the Sharpe ratio before costs. Without any cost it would be about +0.36, still under the benchmark's +0.41.

No dataset is recorded under `wanted`. `INDPRO` starts in 1919, and the fault is in the measure and in the timing, not in the data.

## Literature

- Issue #5145: review Lustig and Verdelhan (2012), of which only the abstract was read.
- Issue #4466, still open: the full text of Cooper and Priestley (2009).
