# The Markowitz Optimization Enigma: Is 'Optimized' Optimal?

**Citation.** Richard O. Michaud (Equity Analytics, Merrill Lynch Capital Markets). "The Markowitz Optimization Enigma: Is 'Optimized' Optimal?". *Financial Analysts Journal* 45(1), January–February 1989, pp. 31–42. The copy read is SSRN's scan, [ssrn.com/abstract=2387669](https://ssrn.com/abstract=2387669). The author thanks P. Jorion, and no funding is stated. The article has no data of its own and no code.

**Status.** **Used.** The pool's weights rest on its argument. They use no estimate of mean returns, because errors in the inputs cost more than optimising gains (`docs/soundness.md`, *Why inverse volatility*). #614 compares its portfolios with 1/N and inverse volatility for the same reason.

**Read.** Read on 2026-11-30 from the PDF that the maintainer attached to the issue: 12 scanned pages with no text layer. I read every page as an image, including Figures A–G, the appendix and the footnotes.

**A mismatch with the issue.** The issue asks about resampled efficiency as the remedy. This 1989 article doesn't propose it. Its remedies are Bayes–Stein shrinkage, a benchmark, constraints and the IC adjustment. Resampling came later, from Michaud's book *Efficient Asset Management* (1998), which this page didn't read. #885 reviews the later tests of resampling.

## Summary

**Claim.** Mean-variance (MV) optimisers are "estimation-error maximizers". They overweight the securities with large estimated returns, negative correlations and small variances, which are the ones most likely to have large estimation errors. So "equal weighting can be shown to be superior to MV optimization in some cases". MV optimisation helps only when its inputs are adjusted and constrained with sound priors.

**Method.** An essay that argues from the mathematics of the optimiser and from others' results. Its evidence is one simulation that it cites, by Jobson and Korkie:

- **The setting:** a known multivariate distribution of monthly returns for 20 stocks.
- **The simulation:** draw 60 months, estimate the means, variances and covariances, and find the maximum-Sharpe portfolio from the estimates. Repeat by Monte Carlo.
- **The comparison:** the true Sharpe ratios of the estimated optimal portfolios on average, of the true optimal portfolio, and of equal weights.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| True Sharpe ratio of the estimated optimal portfolios, on average | Jobson and Korkie, 20 stocks, 60 months, as cited | 0.08 |
| The same portfolios' Sharpe ratio, as estimated | The same | 0.29 |
| True Sharpe ratio of the true optimal portfolio | The same | 0.34 |
| True Sharpe ratio of equal weights | The same | 0.27 |

The article lists further limits, each argued, not measured:

- **Unstable solutions:** small changes in the inputs give large changes in the weights, partly from an ill-conditioned covariance matrix.
- **Non-uniqueness:** a confidence region below the frontier holds "an infinite number of statistically equivalent portfolios", with "even radically different" structures.
- **Mismatched information:** the optimiser treats all inputs as equally certain, although means are far less certain than risks.
- **Missing factors:** liquidity, for example, which a large portfolio's trades move.

Its remedies are:

- **A benchmark:** define efficiency against a benchmark or a liability.
- **Bayes–Stein shrinkage:** shrink sample means toward a global mean, which moves the optimal mix "in the direction of the minimum-variance efficient-frontier portfolio".
- **The IC adjustment:** scale forecasts by their information coefficient.
- **Constraints:** add them "based on fundamental investment considerations".

## Where the claims go beyond the evidence

**One cited simulation.** The headline numbers are Jobson and Korkie's, not the article's own. Michaud notes himself that their optimal portfolios had no short-sale constraint. He adds that "including this condition would have reduced the magnitude of the differences". The rest of the argument has no numbers.

**The confidence region is a sketch.** Figure E's shaded region is "a rough illustration … based on some unpublished simulations provided by P. Jorion".

**Credit.** Michaud names the effect clearly, and his remedies became the standard ones. He says plainly that "equal weighting may significantly outperform unconstrained MV optimization in many cases". He also says that the problems seem "largely attributable to estimate errors in the return, rather than the risk, dimension". `chopra-ziemba-errors.md` later measured that.

## Use in this repo

**Error maximisation applies with force to strategies (point 1).** A strategy's estimated mean comes from its backtest, after selection. So the strategies with the highest estimated means are the most likely to be overestimated (#7, the deflated Sharpe ratio). An optimiser fed those means would load on exactly them. That is why the pool's weights use no means, as `markowitz-portfolio-selection.md` sets out.

**Shrinkage points to minimum variance.** Michaud's Bayes–Stein shrinkage moves the optimal mix toward the minimum-variance portfolio. With no reliable means, the pool's candidates for #614 are the mean-free ones: inverse volatility, 1/N, minimum variance with long-only weights (`jagannathan-ma-constraints.md`), and HRP (`hierarchical-risk-parity.md`).

**Statistically equivalent portfolios.** With about 10 strategies (#425) and a few years of history, the confidence region around any portfolio is wide. So #614 should test whether its portfolios differ from 1/N and inverse volatility, not only rank them, for example with `sharpe-ratio-difference-test.md`. A small difference in Sharpe ratio between two portfolios is likely within that region.

**Resampled efficiency (point 2).** This article doesn't contain it, so this page can't judge it. #885 reviews the later out-of-sample tests of resampling. `pyportfolioopt.md` reviews a library that #614 might use.

**For the maintainer.** None. The article suggests no change to the decision rule.
