# The calmer half of sixteen commodity futures, held a quarter

Draw `draw-1219080349`: explore, futures, quarterly.

## Thesis

**The claim.** Among the sixteen commodity futures in the registry, the eight with the lowest volatility over the past year earn more per unit of risk over the next quarter than all sixteen do. A long-only book of the calm half, in equal shares, has a higher Sharpe ratio than 1/N of the sixteen.

**The mechanism.** Frazzini and Pedersen (2014) argue that investors who cannot borrow, or will not, buy risky assets for their exposure in place of levering safe ones. That bids up the risky assets and leaves a flatter security market line than the CAPM's. So low-risk assets earn more for their risk than high-risk ones, and the gap is a reward for the leverage that the constrained buyers will not take. The paper finds this betting-against-beta (BAB) return in commodity futures too, with a Sharpe ratio of 0.22 (Table IX). The loser is the investor who buys the volatile contracts for exposure, such as a long-only buyer of natural gas or cocoa. A long-only book with no leverage cannot earn the whole BAB return, because it does not lever the calm half up to the market's risk. But if the calm half earns more per unit of risk, its Sharpe ratio is above 1/N's, and a portfolio could lever it.

**The sources.** Frazzini, A. and Pedersen, L. H. (2014), "Betting against beta", *Journal of Financial Economics* 111(1), 1–25 ([review](../../docs/literature/betting-against-beta.md)). The review states that the sample ends in December 2009, and the journal version is of 2014. So the split for the `after the source` check is 2009-12-31. The related unit `commodity-etf-low-volatility` used the same signal, inverse total volatility over 252 days, long-short on six commodity funds, and was rejected. Its `wanted` entry asks for a broad cross-section of futures. This unit is a revision in its family: it uses sixteen futures in place of six funds, and holds the calm half long only in place of a long-short book. So the deflated Sharpe ratio counts both trials.

**What the dependency graph says.** The graph's edges are lead-lag links between pairs of series, such as micro gold leading lean hogs. This rule ranks the futures by their own past volatility, a cross-sectional risk measure, and uses none of the edges.

**The exact rule.** At the start of each quarter, score each of CL, NG, HO, GC, SI, HG, PL, ZC, ZW, ZS, KC, SB, CT, CC, LE and HE on the inverse of the standard deviation of its daily returns over the last `window` = 252 bars. Hold the `holdings` = 8 highest scores (the calmest half) long, in equal shares, with the whole book. A future with less than a year of data does not have a score. The benchmark is buy-and-hold of the sixteen, with 1/N. Total volatility stands in for beta: the grammar has no regression on a market return. The window and the half are my choice, not the paper's, and they are not tuned.

**The result expected.** A Sharpe ratio above that of 1/N of the sixteen over the full sample, with a lower volatility and a smaller drawdown, and a Sharpe ratio above the benchmark's after 2009.

**What refutes it.** A net Sharpe ratio at or below 1/N's over the full sample, or at or below the benchmark's after 2009-12-31, or a failed deflated Sharpe ratio.
