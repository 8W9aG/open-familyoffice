# The calmer half of sixteen commodity futures, held a quarter

Draw `draw-1219080349`: explore, futures, quarterly.

## In brief

- **Claim:** Calm commodity futures earn more for their risk than volatile ones, so the calmer half beats all sixteen on Sharpe.
- **Rule:** At the start of each quarter, hold the eight of sixteen commodity futures with the lowest 252-day volatility, in equal shares.
- **Result:** Sharpe +0.38 against the sixteen bought and held's +0.16 from 1999 to 2026, with a drawdown of 55% against 68%; rejected.

## Thesis

**The claim.** Among the sixteen commodity futures in the registry, the eight with the lowest volatility over the past year earn more per unit of risk over the next quarter than all sixteen do. A long-only book of the calm half, in equal shares, has a higher Sharpe ratio than 1/N of the sixteen.

**The mechanism.** Frazzini and Pedersen (2014) argue that investors who cannot borrow, or will not, buy risky assets for their exposure in place of levering safe ones. That bids up the risky assets and leaves a flatter security market line than the CAPM's. So low-risk assets earn more for their risk than high-risk ones, and the gap is a reward for the leverage that the constrained buyers will not take. The paper finds this betting-against-beta (BAB) return in commodity futures too, with a Sharpe ratio of 0.22 (Table IX). The loser is the investor who buys the volatile contracts for exposure, such as a long-only buyer of natural gas or cocoa. A long-only book with no leverage cannot earn the whole BAB return, because it does not lever the calm half up to the market's risk. But if the calm half earns more per unit of risk, its Sharpe ratio is above 1/N's, and a portfolio could lever it.

**The sources.** Frazzini, A. and Pedersen, L. H. (2014), "Betting against beta", *Journal of Financial Economics* 111(1), 1–25 ([review](../../docs/literature/betting-against-beta.md)). The review states that the sample ends in December 2009, and the journal version is of 2014. So the split for the `after the source` check is 2009-12-31. The related unit `commodity-etf-low-volatility` used the same signal, inverse total volatility over 252 days, long-short on six commodity funds, and was rejected. Its `wanted` entry asks for a broad cross-section of futures. This unit is a revision in its family: it uses sixteen futures in place of six funds, and holds the calm half long only in place of a long-short book. So the deflated Sharpe ratio counts both trials.

**What the dependency graph says.** The graph's edges are lead-lag links between pairs of series, such as micro gold leading lean hogs. This rule ranks the futures by their own past volatility, a cross-sectional risk measure, and uses none of the edges.

**The exact rule.** At the start of each quarter, score each of CL, NG, HO, GC, SI, HG, PL, ZC, ZW, ZS, KC, SB, CT, CC, LE and HE on the inverse of the standard deviation of its daily returns over the last `window` = 252 bars. Hold the `holdings` = 8 highest scores (the calmest half) long, in equal shares, with the whole book. A future with less than a year of data does not have a score. The benchmark is buy-and-hold of the sixteen, with 1/N. Total volatility stands in for beta: the grammar has no regression on a market return. The window and the half are my choice, not the paper's, and they are not tuned.

**The result expected.** A Sharpe ratio above that of 1/N of the sixteen over the full sample, with a lower volatility and a smaller drawdown, and a Sharpe ratio above the benchmark's after 2009.

**What refutes it.** A net Sharpe ratio at or below 1/N's over the full sample, or at or below the benchmark's after 2009-12-31, or a failed deflated Sharpe ratio.

## The test

`uv run python scripts/backtest.py commodity-futures-calm-half`, on Yahoo's daily bars from 1999-01-05 to 2026-12-18 (7,045 periods), rebalanced at the start of each quarter. Then `--family` reran the four members of `commodity-etf-low-volatility`'s family, so that each record counts four trials. No member's verdict changed.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.673 against the level 0.95, over 4 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs is −0.000197 a period, and the drawdown, 53.9%, is over the cap of 50%.

**Note, 2026-12-24 (#4138): the benchmark was levered, and the verdict stays "rejected".** Buy and hold set each future back to an old, larger share after a later listing. Without that error, it returns +156.6%, not +344.0%, with a drawdown of 68.1%, not 87.8%. This rule's own returns did not change. It now beats buy and hold on the monthly Sharpe ratio after costs and tax (one-sided p 0.046), and StepM rejects a zero alpha. The drawdown check passes too, at the benchmark's volatility. The deflated Sharpe ratio, 0.637, is still under the level of 0.95. The text above gives the record before the fix.

| Metric | The strategy, net | Buy and hold of the sixteen | 1/N of the sixteen, rebalanced |
| --- | --- | --- | --- |
| A year | +7.0% | +6.7% | +1.2% |
| Volatility | 17.7% | 33.9% | — |
| Sharpe ratio | +0.41 | +0.32 | +0.01 |
| Max drawdown | −53.9% | −86.0% | −76.4% |
| Beta to the benchmark | 0.34 | 1 | — |
| Mean gross exposure | 99.7% | 100% | 100% |

The Carhart alpha is +4.9% a year with a standard error of 2.7%, and the book's beta to the stock market is 0.15.

**The `after the source` check.** Split at the source's sample end, 2009-12-31. These Sharpe ratios are of the raw returns, not of the excess over bills, so they are higher than the full sample's before 2010, when bills paid more:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 1999-01 to 2009-12 | 2,777 | +0.70 | +0.65 | −0.000305 |
| 2010-01 to 2026-12 | 4,268 | +0.41 | +0.20 | −0.000070 |

The Sharpe ratio stayed above the benchmark's after the source's date, by more than before it. But the mean excess a period stayed below 0 in both spans: the calm half earns about what all sixteen earn, with half the volatility.

**The thesis held in part, and the verdict rejects it.** The thesis named a Sharpe ratio above the benchmark's, a lower volatility and a smaller drawdown, and each of these held, also after 2009. But it named a failed deflated Sharpe ratio as a refutation too, and the DSR is 0.673 over the family's four trials. A gap of +0.09 in Sharpe ratio over 28 years is not distinguishable from luck. The harness's excess check, which compares Sharpe ratios over bills after costs and tax, also finds the gap below 0 (−0.000827 a period), so the gap is small enough that tax and costs remove it. The drawdown of 54% fails the cap on its own.

So the low-risk effect shows as lower risk for the same return, which is what Frazzini and Pedersen's mechanism predicts. But an unlevered book can't earn it as a return, and the gain in Sharpe ratio is too small for this harness to accept. A portfolio that levers the calm half to the benchmark's volatility would test whether the gap is a usable return.

**Note (2026-12-26, #4282):** The old exposure null shifted an almost constant gross exposure, so it only said whether the rule beat its benchmark's mean (p = 0.001). Circular shifts of the weights put the rule's timing at the 7th percentile (p = 0.926). So the pool-candidate check changes from pass to fail. The verdict stays `rejected`.

## What it did without

- **Beta.** Total volatility stands in for beta to a commodity market return. The grammar has no rolling regression on a market.
- **Leverage.** The paper levers the low-beta leg to a beta of 1 and shorts the high-beta leg. This book holds the calm half long with no leverage, so it earns the effect as lower risk, not as excess return.
- **Real contracts.** Yahoo's continuous front months, back-adjusted by ratio at the provider's rolls, stand in for each contract. Before about 2000 there is no data, so the test misses the paper's years from 1963.
- **The window and the half.** 252 bars and 8 of 16 are my choices, not tuned.

## Datasets that would help

Recorded under `wanted`: Norgate's futures, for a stated roll and a longer, broader cross-section.

## Literature

The source has its review in `docs/literature/betting-against-beta.md`. No new source was cited, so no literature issue was opened.
