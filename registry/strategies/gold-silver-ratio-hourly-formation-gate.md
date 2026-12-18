# Gold against silver from a stretch to the mean, only while their ratio reverts, hourly

Draw `draw-1218111854`: a revise draw of `gold-silver-ratio-hourly-close-at-mean`, an hourly strategy in the commodities market. This thesis was written before any test of this rule.

## In brief

- **Claim:** A gold-to-silver stretch pays to trade only in years when the ratio's path was choppier than a random walk's, so a gate on that earns more than bills.
- **Rule:** Hold the cheap metal of GLD and SLV long and the dear one short from a two-standard-deviation stretch to the mean, only while the ratio's 12-month efficiency ratio is below 1/√1764.
- **Result:** Sharpe −0.88 against buy and hold's +0.36 from 2007 to 2026, with a drawdown of 56% against 58%; rejected.

## The claim

The gold-to-silver ratio doesn't always revert. In some years it wanders like a random walk or trends, and in other years it swings around its mean. A pairs trade earns only in the second kind of year. So add a formation step: trade the stretch of the ratio, as `gold-silver-ratio-hourly-close-at-mean` does, only when the ratio's path over the last year was choppier than a random walk's. Then the pair earns more than bills after costs.

## What failed in the unit that it revises

The family has two trials, both rejected, on hourly GLD and SLV bars from 2006 to 2026:

- `gold-silver-ratio-hourly` opened and closed at a stretch of two standard deviations. Sharpe −1.44. Costs were many times its small gain before costs.
- `gold-silver-ratio-hourly-close-at-mean` kept the pair from the stretch to the mean. Turnover fell to 36% of the first unit's, but the return over bills before costs was about −3.3% a year. Sharpe −0.67. Its write-up concludes that "a better exit can't repair this rule": the stretch didn't reverse often enough.

Both units traded the pair in every year. Their write-up lists "a formation step" under what the unit did without: Gatev, Goetzmann and Rouwenhorst trade only pairs whose prices moved together in a formation year. Do and Faff find that most of the rule's decline after 1988 is pairs that open and never converge, and that pairs whose spread crossed zero often in formation earn more. Gold and silver are always the same pair, so the formation step can't choose a different pair. It can choose the years in which to trade this one.

This revision doesn't change the signal, the open, the close or the time limit. It adds only the gate.

## The mechanism

The mechanism of the pair is the same as before. A large order in one metal stretches the ratio, and the trader who takes the other side is paid when it comes back. The losers are the hurried traders whose orders stretch it.

The gate is for the risk. A stretch can also come from news about one metal alone, such as industrial demand for silver or central banks' purchases of gold. Such a stretch has no reason to reverse. When news of that kind dominates, the ratio trends, and its path is straighter than a random walk's. When liquidity orders dominate, the ratio comes back again and again, and its path is more crooked. The gate reads which of the two the last year was, and it trades only in the second.

## The sources

- Do, B. and Faff, R. (2010). Does simple pairs trading still work? *Financial Analysts Journal* 66(4), 83–95. Reviewed in `docs/literature/simple-pairs-trading.md`. Its sample is CRSP daily, July 1962 to June 2009, so its sample end is 2009-06-30, and it was published in 2010. It reports that pairs that open and never converge explain most of the decline, and that pairs whose spread crossed zero often in formation earn more. The second finding was chosen on the same sample, as the review says.
- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md`. The opening line, the close at the mean and the 12-month formation period come from it. Its working paper's sample ends in 1997.
- Kaufman's efficiency ratio, the net move over the path's length, is the grammar's `efficiency` operator (#1302). It is a measure, not a claim about returns.

The failures above were seen on the same data that this rule is tested on, so this is a third trial in the family, and its deflated Sharpe ratio counts all three.

## What the dependency graph says

The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4). `SLV` has no research report. The rule uses no edge from the graph.

## The exact rule

- Tickers: GLD and SLV, hourly bars.
- The spread: the gold-to-silver ratio, with opposite signs on the two legs, as in the two earlier units. On GLD it reads 1 − GLD/SLV, and on SLV, GLD/SLV − 1.
- Signal, open, close and time limit: as in `gold-silver-ratio-hourly-close-at-mean`. The z-score of the spread over `window: 140` hourly bars (about four weeks). Open when it is more than `open: 2` from 0, with the cheap metal long and the dear one short in equal halves. Close when it is back at `close: 0`, or when the last bar past the opening line is `hold: 140` bars ago.
- The gate: Kaufman's efficiency ratio of the spread over the last `formation: 1764` hourly bars, about 12 months of 7 bars a day, as in Gatev, Goetzmann and Rouwenhorst's formation year. The rule holds the pair only while that ratio is below `line: 0.0238`.
- Otherwise bills.
- Benchmark: the default, the two held long.

**Why 0.0238.** For a random walk with normal steps, the expected net move over n steps is √(2n/π) σ, and the expected path length is n √(2/π) σ. So the efficiency ratio of a random walk is about 1/√n. For n = 1764, that is 1/42 = 0.0238. A series that reverts has a smaller ratio, and a series that trends has a larger one. So the line is fixed by the formation window. It is not fitted. Hourly returns have fat tails, which make the expected path length smaller for a given σ, so a random walk's ratio is a little above 1/√n. The gate is then a little strict. That is accepted.

The gate reads the same expression on both legs. The efficiency ratio reads only changes and their absolute values, so it is the same for 1 − GLD/SLV and for GLD/SLV − 1. The two legs open and close together.

No parameter is fitted. The window, the open, the close and the time limit are the earlier unit's. The formation period is Gatev, Goetzmann and Rouwenhorst's, and the line follows from it.

## The result expected, and what refutes it

Expected: the gate keeps the pair out for a large part of the 20 years. In the hours that it allows, the mean return over bills is positive before costs, and it stays positive after costs. The Sharpe ratio is above the earlier unit's −0.67.

Refuted if the mean return over bills after costs is at or below zero, or if the deflated Sharpe ratio is below the harness's level of 0.95. If the return before costs in the allowed hours is no better than in the earlier unit, then a crooked path in the past year doesn't predict reversal in the next weeks, and the family has no reversal to trade on hourly ETF bars.

## The result

The test: `scripts/backtest.py gold-silver-ratio-hourly-formation-gate --family`, on the hourly GLD and SLV bars from 2007-05-02 to 2026-12-17 (34,567 periods). The run starts a year after the earlier units, because the gate needs 1,764 bars of history. The ETFs' quoted spreads apply from 2024, and before that the harness estimates the spreads from the bars' ranges. Idle cash earns the three-month bill rate. The family rerun left the two earlier members' verdicts unchanged.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 3 trials. StepM doesn't reject a zero alpha. The mean excess over buy and hold after costs is −0.000073 a period. The drawdown of 56% is over the cap of 50%.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| A year | −3.1% | +7.4% | +6.4% |
| Volatility | 5.4% | 23.2% | |
| Sharpe ratio | −0.88 | +0.36 | +0.31 |
| Max drawdown | −56.4% | −58.4% | −60.7% |

Beside the unit that it revises:

| | This unit | `gold-silver-ratio-hourly-close-at-mean` |
| --- | --- | --- |
| Time in the pair | 28% | 61% |
| Turnover, an hour | 2.1% | 1.6% |
| Costs, a share of capital | 45% | 52% |
| Return a year | −3.1% | −4.4% |
| Sharpe ratio | −0.88 | −0.66 |
| Return an hour in the pair, after costs | −0.0072% | −0.0046% |

The return over bills, after costs, in three spans. Each figure is the mean excess over bills an hour, times 1,764 hours:

| Span | This unit | `gold-silver-ratio-hourly-close-at-mean` |
| --- | --- | --- |
| 2007 to 2014 | −6.6% | −7.5% |
| 2015 to 2023 | −3.9% | −4.2% |
| 2024 to 2026, with quoted spreads | −1.5% | −5.5% |

**The thesis didn't hold.** The gate kept the pair out for most of the 20 years, as expected, so the loss a year is smaller. But the loss in each hour in the pair is larger, and the Sharpe ratio is worse. A rough sum puts the return before costs, in the hours in the pair, at about −0.0026% an hour, against about −0.0023% for the earlier unit. So the hours that the gate allowed were no better before costs. That is the second refutation: a crooked path in the past year doesn't predict that the next stretch reverses. The gate also adds trades, because it can close a pair while it is open, so turnover an hour went up.

Three trials now agree. A stretch of the gold-to-silver ratio on hourly ETF bars isn't a reversal that pays, whatever the exit or the gate. Only 2024 to 2026 lost less, and that span is short.

**After the source.** Do and Faff's sample ends on 2009-06-30. Before it, on 3,817 hours, the Sharpe ratio is −1.86 against the benchmark's +0.41. After it, it is −0.40 against +0.43. So the edge didn't hold after the source either.

## What it did without

- **Quoted spreads before 2024.** The range estimates are larger than GLD's 1 bp and SLV's 2 bp. They don't explain the result, because the loss is there before costs.
- **Futures.** Gold and silver futures trade through more hours than the ETFs, whose bars stop overnight.
- **A test of the gate's line.** The line 1/√n assumes normal steps. Hourly steps have fat tails, so a random walk's ratio is a little above the line. A looser line would be another trial, and with no reversal before costs in the allowed hours it is not likely to help.

## Literature issues opened

None. Do and Faff (2010) is reviewed in `docs/literature/simple-pairs-trading.md`, and Gatev, Goetzmann and Rouwenhorst (2006) in `docs/literature/pairs-trading.md`.
