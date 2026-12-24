# Active Portfolio Management

**Citation.** Richard C. Grinold and Ronald N. Kahn. *Active Portfolio Management: A Quantitative Approach for Producing Superior Returns and Controlling Risk*, 2nd edition. McGraw-Hill. The issue gives 1999. Kahn's own references cite it as "Grinold and Kahn (2000)", so the year depends on the printing. The book is paywalled and **was not read**. This page reviews the authors' open equivalent instead: Ronald N. Kahn (then at BlackRock), [*The Future of Investment Management*](https://rpc.cfainstitute.org/-/media/documents/book/rf-publication/2018/future-of-investment-management-kahn.pdf), CFA Institute Research Foundation, 2018, chapter 4, "Seven Insights into Active Management". Kahn says the chapter's insights appeared in the book, in papers, and in a 1999 summary published by Barra and Barclays Global Investors. The fundamental law itself is Grinold (1989), in the *Journal of Portfolio Management*, which isn't open.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this page is one of the reviews it rests on. `open_familyoffice/evaluation/stats/independence.py` already counts the independent trials in a family (#89), which is close to the law's breadth.

**Read.** Read on 2026-11-29 from Kahn (2018), 138 pages, with a text layer. I read chapter 4 in the source's own text: Insights 3, 5, 6 and 7 in full, and Insights 1, 2 and 4 in part. The text layer drops square-root signs, so I checked each formula against the chapter's worked examples. I did not see the book. Its chapters 14 to 16, on portfolio construction and transaction costs, are not covered here beyond what Kahn's Insight 7 says.

## Summary

**Claim.** A manager's information ratio, the active return over the active risk, depends on three things. They are skill, breadth and efficiency. A high information ratio needs some skill applied over many independent bets, with few constraints in the way.

**Method.** The chapter derives each insight from mean-variance optimisation, with worked examples and one simulation.

- **The fundamental law.** IC is the information coefficient, BR the breadth and TC the transfer coefficient. Then
  $$\mathrm{IR} = \mathrm{IC} \cdot \sqrt{\mathrm{BR}} \cdot \mathrm{TC}.$$
  IC is the correlation of forecasts with outcomes. BR is "the number of independent bets the manager takes per year". TC is the correlation of the actual portfolio with the unconstrained optimal one. Grinold (1989) had the first two terms. Clarke, de Silva and Thorley (2002) added TC.
- **Breadth is a rate.** "It's not the number of assets in the portfolio." For $N$ assets whose information turns over at rate $\gamma$, $\mathrm{BR} = \gamma N$.
- **Combining managers (Insight 3).** With uncorrelated residual returns, the investor allocates risk to each manager in proportion to the manager's information ratio.
- **Refining signals (Insight 4).** A forecast alpha is IC × volatility × score, where the score is the signal standardised.
- **The long-only constraint (Insight 7).** A simulation of 900 sets of 500 alphas, with an intrinsic information ratio of 1.5, against a 500-stock lognormal benchmark. It compares optimal long-short and long-only portfolios at each level of residual risk.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Roulette, one bet, IC 0.052 | information ratio | 0.052 |
| Roulette, 100,000 bets | information ratio | 16 |
| Stock picker, IC 0.05, breadth 2,000, TC 0.35 | information ratio | 0.78 |
| Market timer, IC 0.1, breadth 4, TC 0.6 | information ratio | 0.12 |
| Global macro, 25 asset classes quarterly, IC 0.08, TC 0.9 | information ratio | 0.72 |
| Long-short futures portfolios | TC | "well above 0.9" |
| Long-only, 2% residual risk | loss of information ratio | about 30% |
| Long-only, 4.5% residual risk | loss of information ratio | about 50% |
| 20 strategies with no skill | chance of at least one with t of 2 | 64% |

## Where the claims go beyond the evidence

**Breadth assumes independent bets.** The law counts bets with independent errors. Correlated bets give less breadth than their number, and the chapter's examples assume uncorrelated residual returns. Kahn's estimate $\mathrm{BR} = \gamma N$ also counts assets as independent. So in practice the law gives an upper bound unless breadth is measured, not counted.

**The numbers are examples, not tests.** The information ratios above come from assumed ICs, breadths and TCs. The law isn't tested against managers' realised records in this chapter. The one simulation, on the long-only constraint, uses alphas with no correlation to size.

**IC is assumed constant.** The law uses one IC for every bet. A manager who adds breadth by forecasting more assets may have less skill on the new ones. Kahn's macro example shows this, with IC falling from 0.1 to 0.08.

**Costs only through TC.** Transaction costs enter only as a loss of efficiency. The chapter gives no model of costs, and the book's chapters on costs weren't read.

**The author's firm.** Kahn wrote this while at BlackRock, where the data-mining safeguards he describes are in use. He gives credit to outside work, Ioannidis (2005) and Glaeser (2008), for the statistics behind them.

**Credit.** The law is short and checkable, and its terms are defined. The chapter says that breadth "works only in combination with skill". It also says that adding assets the manager knows nothing about adds no breadth.

## Use in this repo

**Breadth and independent strategies (point 1, #591).** For a pool of strategies, breadth is the number of independent bets the pool makes a year. Two things follow:

- **Count independent strategies, not strategies.** Ten strategies with correlated returns make fewer bets than ten. `independence.py` (#89) estimates the number of independent trials from the correlation matrix, by three methods. Those counts could estimate a pool's breadth. But its docstring warns that they "count common factors, not independent bets", from the calibration in `papers/evaluator-calibration/`. So a breadth estimate needs the strategies' active returns, not their raw returns.
- **Low correlation is breadth.** #591's aim, a pool score that rewards low correlation with the pool, is the law's breadth in other words. A newcomer that is uncorrelated with the pool adds a bet. One that is correlated adds less, even with a high Sharpe ratio.

That link is my reading. The law is for one manager's bets, and a pool's strategies trade at different rates, which the law's rate-based breadth handles only roughly.

**Combining strategies (point 2).** Insight 3 gives a rule for the pool directly: with uncorrelated strategies, allocate risk to each in proportion to its information ratio. That is the mean-variance answer with a diagonal covariance. Its inputs are each strategy's information ratio, which is as noisy as a Sharpe ratio. So the rule's weights carry the estimation error that 1/N and inverse-volatility weights avoid. The harness's benchmarks are those two, and a proportional-to-IR pool would need to beat them out of sample.

**Data mining (Insight 6).** Kahn's figure is a 64% chance that one of 20 strategies with no skill reaches t = 2. The repo's false-discovery corrections (`haircut.bh`, `haircut.bhy`) and the deflated Sharpe ratio rest on the same arithmetic. The chapter adds nothing to them, but it is a short reference for the reason.

**Long-only weights (#612).** Insight 7 shows that the long-only constraint can halve the information ratio at high active risk. A pool of strategies with long-only weights is less affected: each weight is a size, not a bet against a benchmark. So this insight applies to the strategies' own positions more than to the pool's weights. That is my reading.

**What isn't covered.** The book's chapters 14 to 16, on portfolio construction and transaction costs, weren't read. If #614 needs them, a copy of the book would be the next step.
