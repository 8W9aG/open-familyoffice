# Portfolio Selection

**Citation.** Harry Markowitz (The Rand Corporation). "Portfolio Selection". *The Journal of Finance* 7(1), March 1952, pp. 77–91. [jstor.org/stable/2975974](https://www.jstor.org/stable/2975974). The work was done at the Cowles Commission for Research in Economics, "with the financial assistance of the Social Science Research Council". It was to be reprinted as Cowles Commission Paper, New Series, No. 60. No code or data: the paper has no empirical part.

**Status.** **Used.** The repo's portfolio rules start from its model, and each departs from it for a reason this page records. The pool weights strategies by inverse volatility, with no estimate of mean returns (`docs/soundness.md`). #614 builds the first portfolios against 1/N and inverse volatility.

**Read.** Read on 2026-11-30 from the JSTOR PDF that the maintainer attached to the issue, 16 pages, including the cover page. I read every page as an image, including the equations, the seven figures and the footnotes.

## Summary

**Claim.** An investor shouldn't simply maximise the discounted expected return, because that rule never implies diversification. The investor should choose among *efficient* portfolios. Each has the least variance for its expected return, and the most expected return for its variance. This "expected returns–variance of returns" (E-V) rule implies diversification, and the right kind of it: across securities with low covariances, not just across many securities.

**Method.**

- **The model:** a single period, with $N$ securities. Security $i$ has a mean return $\mu_i$, and each pair a covariance $\sigma_{ij}$. The investor puts a share $X_i$ of the assets in security $i$. The shares sum to one, and none is negative: "we will exclude negative values of the $X_i$ (i.e., short sales)". The portfolio's expected return and variance are

  $$
  E = \sum_{i=1}^{N} X_i \mu_i, \qquad V = \sum_{i=1}^{N} \sum_{j=1}^{N} \sigma_{ij} X_i X_j .
  $$

- **The rule:** choose a portfolio with "minimum $V$ for given $E$ or more and maximum $E$ for given $V$ or less". The investor then picks one point of the efficient set by preference.
- **The analysis:** geometric, for three and four securities, with "isomean" lines, "isovariance" ellipses and the "critical line". The paper doesn't derive the $N$-security case analytically, and it assumes "static probability beliefs".
- **The inputs:** the $\mu_i$ and $\sigma_{ij}$ are the investor's beliefs. The paper "does not consider the difficult question of how investors do (or should) form their probability beliefs".

**Findings, as the source reports them.** The paper reports no data and no numbers. Its results are statements of the model.

| Result | Setting | Statement |
| --- | --- | --- |
| Maximising expected return | Any discount rates | Puts all funds in the security with the greatest discounted value: "In no case is a diversified portfolio preferred" |
| The law of large numbers | Many securities | Doesn't remove risk: "The returns from securities are too intercorrelated" |
| The efficient set | Three or more securities, no short sales | A series of connected line segments, from the minimum-variance portfolio to the maximum-return one |
| The efficient frontier | The same | "A series of connected parabola segments" when $V$ is plotted against $E$ |
| What diversifies | Any | Low covariances, not the count: sixty railway securities diversify less than the same number across industries |
| Combining two portfolios | Equal variances | Never raises variance, and lowers it unless the two are perfectly correlated |
| The third moment | A utility of $E$, $V$ and skew | The E-V rule leaves out a taste for skew, which may explain gambling |

## Where the claims go beyond the evidence

**No test, by design.** The paper offers a rule and its geometry, not evidence that the rule's portfolios do better. It says plainly that it considers only "the second stage", from beliefs to a portfolio, and not "the formation of the relevant beliefs".

**The inputs are assumed known.** The rule treats $\mu_i$ and $\sigma_{ij}$ as given. Markowitz suggests that "the statistical computations should be used to arrive at a tentative set" and then adjusted by "the judgment of practical men". As a first try, he offers "the observed $\mu_i$, $\sigma_{ij}$ for some period of the past". He adds "I believe that better methods … can be found". Later work found that past estimates make the rule fail out of sample (see *Use in this repo*).

**One period, and variance as risk.** The model is static and single period, with no costs, rebalancing or taxes. Variance treats gains and losses alike. The paper notes itself that the E-V rule leaves out skew.

**Credit.** Markowitz states his limits: the geometric method for small $N$, the static beliefs, and the open question of how to form beliefs. He also anticipates the repo's use: "the $X_i$ might represent individual securities or they might represent aggregates".

## Use in this repo

**The model's inputs and assumptions (point 1).** The inputs are each strategy's mean return, its variance and each pair's covariance. The assumptions are one period, known inputs, no short sales and full investment, and variance as the only risk. The repo's strategies are Markowitz's "aggregates": the pool's assets are strategies, not securities.

**What the pool can estimate (point 2).** From strategy returns, the covariances are the best estimated input, and the means the worst.

- **Means:** `chopra-ziemba-errors.md` finds errors in means "about eleven times as important as errors in variances". A strategy's mean over a few years of backtest has a wide interval, and the deflated Sharpe ratio exists because selection inflates it (#7).
- **Variances and covariances:** these are better estimated. But with about 10 strategies (#425) and a few years of shared history, the covariance matrix is still noisy (`honey-shrunk-covariance.md`, `nested-clustered-optimization.md`).
- **So the pool uses no means.** Inverse volatility (`benchmarks.inverse_volatility`) uses only the variances. `optimal-versus-naive-diversification.md` finds that 1/N usually beats mean-variance out of sample, because the gain from optimising is smaller than the loss from estimating its inputs.

**Markowitz's own constraint helps.** His $X_i \ge 0$ and $\sum X_i = 1$ are the long-only, fully invested constraints that `jagannathan-ma-constraints.md` finds act like shrinking the covariance matrix. Any optimised portfolio in #614 keeps them.

**The minimum-variance end of the frontier needs no means.** The efficient set starts at the minimum-variance portfolio, which uses only $\sigma_{ij}$. That point is #614's mean-free optimised candidate (`minimum-variance-us-equity.md`), and the rest of the frontier would need the means the pool can't estimate.

**As a portfolio spec (#612).** The paper gives no estimation window and no rebalance, since it is static. A spec of the rule must choose them:

- the estimator of means and covariances, and its window.
- the target, a level of $E$, of $V$ or of risk aversion.
- the constraints, long-only and fully invested as in the paper, plus any cap.
- the rebalance frequency.

Each choice is a trial in the portfolio's family (#7).

**Diversify across low covariances.** The paper's "right kind" of diversification is the pool's rule for adding a strategy. `docs/soundness.md` scores a newcomer by its Sharpe ratio against its correlation with the pool, not by the count of strategies.

**For the maintainer.** None. The paper suggests no change to the decision rule.
