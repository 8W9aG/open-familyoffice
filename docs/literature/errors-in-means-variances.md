# The Effect of Errors in Means, Variances, and Covariances on Optimal Portfolio Choice

**Citation.** Vijay K. Chopra (Frank Russell Company) and William T. Ziemba (University of British Columbia). "The effect of errors in means, variances, and covariances on optimal portfolio choice". *The Journal of Portfolio Management* 19(2), Winter 1993, pp. 6–11. [doi.org/10.3905/jpm.1993.409440](https://doi.org/10.3905/jpm.1993.409440). No funding or code is stated. The issue's citation is correct.

**Status.** **Planned.** #614 builds three portfolios from the reviews of portfolio construction, and this paper bears on which inputs they estimate. No code in the repo optimises a portfolio on estimated means yet.

**Read.** Read on 2026-11-29 from the published PDF, 6 pages, which the maintainer supplied on the issue. The publisher sells it to subscribers only. I read every page as an image, with Exhibits 1 to 5 and the endnotes. The copy is not in the repo.

## Summary

**Claim.** Errors in estimated means cost a mean-variance investor far more than errors of the same relative size in variances or covariances. At a risk tolerance of 50, errors in means cost about 11 times as much as errors in variances. Errors in variances cost about twice as much as errors in covariances.

**Method.**

- **Data.** Monthly returns of 10 Dow Jones Industrial Average stocks, chosen at random, January 1980 to December 1989, from CRSP.
- **The "true" inputs.** The sample means, variances and covariances of those returns.
- **The optimiser.** Maximise expected return less variance over the risk tolerance *t*, with no short sales and weights that sum to one. This is expected utility with negative exponential utility and normal returns. The base case is *t* = 50, which the authors say fits large US pension funds.
- **Errors.** Each mean is multiplied by $(1 + k z_i)$, with $z_i$ standard normal and *k* from 0.05 to 0.20. Variances and covariances get the same treatment, one kind of input at a time. Each case runs 100 times.
- **The measure.** The percentage cash-equivalent loss (CEL). It is the certain wealth that the investor gives up by holding the portfolio built on the wrong inputs, judged on the true ones.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Exhibit 2, base portfolio at *t* = 50 | weights | Coca-Cola 79.40%, Chevron 16.26%, Alcoa 3.50%, Amex 0.82%, others 0 |
| Exhibit 3, *t* = 50, *k* = 0.10 | mean CEL, errors in means, variances, covariances | 2.45, 0.22 and 0.11 |
| Exhibit 3, *t* = 50, *k* = 0.20 | the same | 10.16, 0.90 and 0.47 |
| Exhibit 3, *t* = 50, *k* = 0.20, errors in means | largest CEL of 100 runs | 36.09 |
| Exhibit 5, *t* = 25 | ratio of CELs: means to variances, means to covariances, variances to covariances | 3.22, 5.38, 1.67 |
| Exhibit 5, *t* = 50 | the same | 10.98, 22.50, 2.05 |
| Exhibit 5, *t* = 75 | the same | 21.42, 56.84, 2.68 |

The authors conclude that most of an investor's effort should go into estimating means. Where good forecasts of means are not available, they suggest setting all means equal, which leaves a minimum-variance portfolio. Then estimates of variances and covariances matter.

## Where the claims go beyond the evidence

**"Errors of the same size" are not equally likely errors.** Each input gets the same relative error, *k* times its own value. In practice a sample mean is far less precise than a sample variance from the same data. So the paper measures sensitivity to a given error, not the cost of the errors an investor actually makes. It may understate the problem with means.

**One small sample.** The study uses 10 stocks over 10 years, and one draw of them. The base portfolio is almost 80% in one stock, so a small change in means moves a lot of weight. A larger or less concentrated universe could give different ratios.

**The errors are independent across assets.** Real estimation errors are correlated, especially in covariances. Independent errors in covariances may also give a matrix that is not a valid covariance, and the paper doesn't say how it handled that.

**No intervals.** Each cell is a mean over 100 runs, with the minimum and maximum. The paper gives no standard error or test of the ratios.

**The ratios depend on the risk tolerance.** The authors say so. The headline "about ten times" holds near *t* = 50. It is about 3 at *t* = 25 and 21 at *t* = 75.

## Use in this repo

**A correction to `kelly-criterion.md`.** That page reports MacLean, Thorp and Ziemba citing this paper for "about 20 times" the cost of errors in variances. This paper gives 10.98 at the base risk tolerance of 50. About 20 is its ratio for means against covariances at that tolerance, or for means against variances at *t* = 75. The PR that adds this page notes this on that page.

**It is the argument for minimum variance and equal weights.** If means can't be estimated well, take them out of the optimiser. The reviews that follow this path are `minimum-variance-us-equity.md`, `fallacy-of-1-over-n.md` and `optimal-versus-naive-diversification.md`. `black-litterman.md` takes the other path: it starts from equilibrium means and changes them only by stated views.

**What #614 should do with it.** A portfolio that needs estimated means should say where they come from and how wrong they could be. The harness can test this directly, as the paper did. Perturb the means by a stated *k* and report the loss, on the repo's own assets and costs. That test also covers what the paper left out: realistic, correlated errors, and many assets.

**Every choice is a trial.** The risk tolerance, the estimation window, and whether the optimiser uses means at all are trials in the ledger (#7).
