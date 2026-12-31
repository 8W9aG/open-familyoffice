# Index futures while US output is below its trend

Draw `draw-1227045459`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** US stocks earn more over bills when US output is below its trend than when it is above.
- **Rule:** Each quarter, hold ES and NQ if industrial production's two-year change is below its ten-year mean, else bills.
- **Result:** Sharpe +0.28 against the two futures' +0.41 from 2000 to 2026, with a drawdown of 56% against 66%; rejected.

## The claim

US stocks earn more over bills when US output is low against its trend than when it is high. A rule that holds E-mini S&P 500 (`ES`) and E-mini Nasdaq-100 (`NQ`) futures only in the quarters that start with output below trend has a higher Sharpe ratio than holding the two all the time.

## The mechanism

When output is below its trend, incomes are under pressure and investors can bear less risk. They then ask for a higher return to hold stocks. When output is above trend, they are confident and accept a low return. Who loses: the investors who sell stocks in a slump because they can't carry the risk, and who buy them back in a boom. The rule takes the risk that they pass on.

## The sources

- **Main source:** Cooper, I. and Priestley, R. (2009), "Time-Varying Risk Premiums and the Output Gap", *The Review of Financial Studies* 22(7). Only summaries of the abstract were read, because the text is behind a paywall. They say that the output gap is a strong predictor of US stock returns in sample and out of sample, and that it also predicts returns in other G7 countries. The pages read give no sample end, so none is given here. `published: 2009`.
- **The measure of the gap:** Hamilton, J. D. (2018), "Why You Should Never Use the Hodrick-Prescott Filter", *The Review of Economics and Statistics* 100(5). It proposes to read a cycle as the part of a series that its values of two years before don't explain. It notes that the plain two-year change is a simple form of that. It is cited from general knowledge, and it was not read for this unit.
- **The evidence against it:** [Welch and Goyal's review of equity-premium predictors](../../docs/literature/welch-goyal-equity-premium.md) finds that most predictors fail out of sample.
- **What the project has tested:** `spy-growth-trend-timing` leaves `SPY` when industrial production falls and the price trend is down. That is close to the opposite bet: it sells in a slump, and this rule buys. `fx-dollar-industrial-production` reads the same series for the dollar. No unit reads an output gap for stocks.

**The dependency graph.** `ES` has no research report. The report on [`NQ`](../../docs/tickers/NQ.md) is the only one of the two. The thesis uses no edge.

## The exact rule

- **Tickers:** `ES` and `NQ`, Yahoo's continuous front months, back-adjusted by the harness.
- **Output:** FRED's `INDPRO`, US industrial production, monthly and seasonally adjusted, as known at the bar.
- **Gap:** the change in `INDPRO` over its last 24 monthly values, less the mean of that change over the last 120 monthly values. The mean stands in for trend growth, so the gap needs no fit on later data.
- **Position:** at the start of each quarter, hold `ES` and `NQ` in equal shares if the gap is below 0. Otherwise hold bills.
- **Benchmark:** the default, the two futures bought and held, and 1/N of them.
- The two years come from Hamilton, and the ten years are the window that `fx-dollar-industrial-production` uses for trend growth. Neither was searched.

## The result expected, and what refutes it

- **Expected:** in the market in about half of the quarters, with a Sharpe ratio a little above that of the two held. The gap turns negative only once a slump is under way, so the rule should catch the recoveries after 2002, 2009 and 2020.
- **Refuted** if the net Sharpe ratio is not above that of the two futures held, or if the rule fails the deflated Sharpe ratio. Also refuted if the mean excess over the benchmark after 2009 is not above 0.
- **Weaknesses known before the test:** the sample has only about 100 quarters and three slumps. Output also falls below trend while stocks are still falling, so the drawdowns of 2001 to 2002 and 2008 may be caught in full. The long rise of stocks in a steady economy may be missed.

## The result

The test: `uv run python scripts/backtest.py index-futures-output-gap`, one trial, from 2000-10-03 to 2026-12-23 (6,621 daily periods). The figures are net of costs.

| | The rule | `ES` and `NQ` held |
| --- | ---: | ---: |
| Return a year | +5.0% | +8.1% |
| Volatility | 15.7% | 21.5% |
| Sharpe ratio | +0.28 | +0.41 |
| Largest loss | −56.5% | −65.6% |

**Verdict: rejected.** The deflated Sharpe ratio is 0.926 against the level 0.95, over one trial. StepM does not reject a zero alpha. The monthly Sharpe ratio is 0.032 below the benchmark's (p = 0.76), and the largest loss is over the cap of 50%.

**The thesis did not hold.** Each of its three refutations is met: the Sharpe ratio is below that of the two futures held, the rule fails the deflated Sharpe ratio, and the mean excess after 2009 is −0.033% a day.

**The gap does not sort the quarters.** In a check on the recorded returns, the two futures earned a mean of 1.56% over bills in the 46 quarters mostly held, and 1.43% in the 59 others. The difference has t = 0.06. From 2010 the two means are 4.81% and 2.58% (t = 1.01), which has the sign of the claim but is far from evidence. The harness agrees: against random timing at the same exposure, the rule is at the 41st percentile (p = 0.59). This check is not a trial and is not in the ledger.

**After the source.** To the end of 2009 the rule's Sharpe ratio was +0.11 against −0.05. After it, over 4,271 periods, it was +0.91 against +0.96. The lead before 2010 came from one spell: the rule was in bills from October 2000 to 2 April 2001, while the two futures lost 40%.

**When it held.** The rule was in the market 44% of the time, in seven spells:

| Held from | To | `ES` and `NQ` held |
| --- | --- | ---: |
| April 2001 | April 2005 | −4% |
| July 2007 | October 2007 | +5% |
| January 2008 | January 2011 | +0% |
| July 2016 | July 2017 | +22% |
| October 2017 | January 2018 | +7% |
| April 2020 | April 2022 | +98% |
| April 2024 | April 2025 | +2% |

Both weaknesses that the thesis named showed up. The rule bought in 2001 and 2008 while stocks were still falling, so it caught the rest of the first fall and nearly all of the second, and its largest loss runs from May 2001 to March 2009. It also sat in bills from January 2011 to July 2016, while the two futures gained 92%. The spell from 2020 made about half of its compounded return, and that is one event.

**Note of 2027-01-01.** A revision, [`index-futures-output-gap-turn`](index-futures-output-gap-turn.md), waits for output to rise and compares the two-year change with its median. It was rejected too. This unit's record now counts both trials: its deflated Sharpe ratio is 0.915, and its verdict is the same. The revision also found that the lower mean was not why the rule stayed out from 2011 to 2016. The two-year change was then counted from near the bottom of the slump.

## What it did without

- **The paper's own measure.** Only summaries of the abstract were read. The two-year change less its mean may differ from the paper's gap. In particular, a deep slump lowers the ten-year mean, so output can look above trend for years afterwards. That may be why the rule stayed out from 2011 to 2016. It was not tested.
- **Years before 2000.** The two futures start in September 2000 on Yahoo, so the sample holds only three slumps and seven spells.
- **A quoted spread for `ES` and `NQ`.** The harness estimates it from daily ranges, which overstates it for futures (#1659). Costs took 15% of the Sharpe ratio before costs, too little to change the verdict.

No dataset is recorded under `wanted`: `INDPRO` starts in 1919, and longer futures history would not mend a signal that barely sorts the quarters.

## Literature

- Issue #4466: review Cooper and Priestley (2009). A revision should wait for it, because it would say how the paper measures the gap.
- Issue #4467: review Hamilton (2018).
