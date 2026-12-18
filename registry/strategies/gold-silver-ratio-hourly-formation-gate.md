# Gold against silver from a stretch to the mean, only while their ratio reverts, hourly

Draw `draw-1218111854`: a revise draw of `gold-silver-ratio-hourly-close-at-mean`, an hourly strategy in the commodities market. This thesis was written before any test of this rule.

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
