# The Stationary Bootstrap

**Citation.** Dimitris N. Politis (Department of Statistics, Purdue University) and Joseph P. Romano (Department of Statistics, Stanford University). `The stationary bootstrap`. *Journal of the American Statistical Association* 89(428), December 1994, pp. 1303–1313. [doi.org/10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870). The PDF's header gives the volume, issue, pages and DOI, which match the issue. The paper is in the journal's Theory and Methods section. It gives no funding disclosure and releases no code.

**Status.** **Used.** `open_familyoffice/evaluation/stats/bootstrap.py` implements the paper's resampling as `stationary`. `crash.py` and `selection.py` use it, and the Sortino paper (`papers/sortino-inference/`, #29) cites it for its intervals.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 12 pages, with a text layer. I read Sections 1 to 3 and the examples of Section 5 in full, with Table 1 and the proof of Lemma 1. I skimmed Section 4's extensions and the other proofs. The figures came back only as axis labels, so I take their content from the text.

## Summary

**Claim.** Resampling blocks of random, geometric length, with the data wrapped round in a circle, gives a resampled series that is itself stationary. It gives asymptotically valid standard errors and confidence regions for weakly dependent stationary data. It is also less sensitive to its tuning than the moving blocks bootstrap.

**Method.**

- **The scheme.** Draw the first observation at random from the $N$. Then each next observation is the one after the last, with probability $1 - p$, or a new random draw, with probability $p$. Block lengths are geometric with mean $1/p$. After $X_N$ comes $X_1$.
- **Stationarity.** Proposition 1: given the data, the resampled series is stationary. The moving blocks bootstrap of Künsch (1989) and Liu and Singh (1992), with blocks of a fixed length $b$, is not.
- **The mean.** Lemma 1 gives the bootstrap variance of the mean in closed form, with no resampling. It is the sum of the sample autocovariances, weighted by $(1 - p)^i$ and an end-effect factor.
- **Consistency.** Theorem 2: if $p_N \to 0$ and $N p_N \to \infty$, the bootstrap distribution of $\sqrt{N}(\bar X^* - \bar X)$ approaches the true one. Section 4 extends this to smooth functions of means and to other parameters.
- **Examples.** Two simulated moving-average series of 200 observations, the Canadian lynx data, and a simulated heavy-tailed series for trimmed means.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| The best rate for $p$ | Minimising the mean squared error of the variance estimate (Section 3) | $p_N \propto N^{-1/3}$ |
| The constant in that rate | The same | Depends on the process, and "appears difficult" to estimate |
| Equivalence | Stationary with $p = 1/b$, against moving blocks of length $b$ | About the same variance estimate, a weighted average over $b$ |
| Sensitivity | Two MA(4) series of 200, variance estimate against $b$ or $1/p$ (Figures 1 and 2) | The stationary estimate varies much less |
| Lynx data, 95% interval for the mean | 500 replications, $p = 0.05$ | [1,233.8, 1,832.7], against moving blocks' [1,233.4, 1,826.1] |
| Trimmed means | Heavy-tailed series of 200, $p = 0.1$, 500 replications (Table 1) | The median has the least variance, 0.0028 against 0.1034 for the mean |

## Where the claims go beyond the evidence

**First-order theory, small examples.** Theorem 2 is asymptotic. The examples are two simulated series of 200 observations and one real series. The paper leaves for later work the "practical implementation, especially the choice of p, and the finite sample validity based on simulations".

**No rule for $p$.** The paper gives the rate, $N^{-1/3}$, but not the constant. In its examples it sets $p$ from a block length chosen by other means. That is $1/p = 25$ for the lynx data, and $p = 0.1$ from the sample autocovariances for the heavy-tailed series.

**Weak dependence only.** The theory needs stationarity and summable autocovariances, with moment and mixing conditions. A series with a structural break or long memory is outside it.

**Credit.** The paper proves the property that motivates the method, stationarity, and gives the variance in closed form. It is open about what it leaves undone: the choice of $p$ and finite-sample behaviour.

## Use in this repo

**The implementation matches.** `bootstrap.stationary(n, q, rng)` draws the first index uniformly, then follows the last index modulo $n$ with probability $1 - q$ or draws afresh with probability $q$. That is the paper's second description of the scheme, with $q = p$, and it wraps round as the paper does. `tests/test_overfitting.py` checks that its blocks have mean length $1/q$.

**The choice of block length.** The repo chooses $p$ in three ways:

- `papers/sortino-inference/` uses a mean block of $n^{1/3}$, the paper's rate, with a constant of 1. That paper already notes that "the block length of $n^{1/3}$ suits some processes better than others".
- `crash.py` fixes $q = 0.1$, a mean block of 10 periods, whatever the sample size. That meets Theorem 2's conditions only if the sample stays in a fixed range, since $p$ doesn't fall as $N$ grows.
- `sharpe_test.calibrate_block` chooses the circular block bootstrap's block size by calibration on a fitted VAR(1). That is a different bootstrap, which #708 reviews.

The paper says first-order validity doesn't depend on the constant, so each choice is defensible. A fixed $q$ in `crash.py` is the one that departs from the theory. Each rule is a choice that a study would record (#7).

**The Sortino intervals.** Section 4 covers smooth functions of means. With a fixed target $\tau$, a Sortino ratio is a smooth function of two means: the mean return, and the mean of $\min(r - \tau, 0)^2$. So the paper's theory covers it, given its moment and mixing conditions. That step is mine. The theory is asymptotic, so the Sortino paper's coverage results at one to ten years remain its own evidence.

**For the maintainer.** None. The paper suggests no change to the decision rule.
