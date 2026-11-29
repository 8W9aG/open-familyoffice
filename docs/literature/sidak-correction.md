# Rectangular Confidence Regions for the Means of Multivariate Normal Distributions

**Citation.** Zbyněk Šidák (Mathematical Institute, Czechoslovak Academy of Sciences). He made the final revision at the Statistical Laboratory, Michigan State University. "Rectangular Confidence Regions for the Means of Multivariate Normal Distributions." *Journal of the American Statistical Association* 62(318), June 1967, pp. 626–633. [doi.org/10.2307/2283989](https://doi.org/10.2307/2283989) (JSTOR), also [doi.org/10.1080/01621459.1967.10482935](https://doi.org/10.1080/01621459.1967.10482935) (Taylor & Francis). The final revision was funded by National Science Foundation grant GP 6035. No code.

**Status.** **Used.** `papers/capital-efficiency/` applies the Šidák bound to the best of N trials, beside deflation by the expected maximum. The verdict (`verdict.py`) uses the deflated Sharpe ratio and StepM instead, not this bound.

**Read.** Read on 2026-11-29 from a scan of the article, 9 pages, which the maintainer supplied on the issue. I read the whole text through its OCR layer. The OCR garbles most equations, so I took the statements of the theorems from the surrounding words and the corollary's printed form. The copy is not in the repo.

## Summary

**Claim.** A rectangular confidence region built as if the coordinates were independent is conservative for any correlation. This holds for the means of a multivariate normal distribution with known variances, or unknown but equal ones.

**Method.**

- **Theorem 1.** Let X have a k-dimensional normal distribution with zero means, any variances and any correlation matrix. Take any positive c₁, …, c_k. The probability that every |Xᵢ| ≤ cᵢ is then at least the probability for X₁ alone times the probability for the rest. The proof uses T. W. Anderson's inequality for symmetric unimodal densities.
- **Corollary 1.** By induction:

  $$P\left(|X_1| \le c_1, \dots, |X_k| \le c_k\right) \ge \prod_{i=1}^{k} P\left(|X_i| \le c_i\right).$$

- **Confidence rectangles.** With known variances, set each cᵢ = c so that Φ(c) = ½[1 + (1 − α)^{1/k}]. The rectangle has confidence at least 1 − α, whatever the correlations. In testing terms, each of k two-sided tests runs at level 1 − (1 − α)^{1/k}, and the family-wise error is at most α.
- **Theorem 2 and Corollary 2.** The same with a common unknown variance, estimated from one coordinate, so that the coordinates have a multivariate t distribution.
- **Table 1.** Critical values at α = 0.05 for k from 2 to 8 and several degrees of freedom. The article compares the exact multivariate t values with those from the product of ordinary t distributions. They are "very close, unless k is large and the number of degrees of freedom small".

**Findings, as the source reports them.**

| Setting | Result |
| --- | --- |
| Known variances, any correlations, two-sided | the independent-case rectangle is conservative |
| Unknown but equal variances | the same, with a multivariate t |
| Earlier proofs (Dunn, 1958, 1959) | only for k = 2 or 3, or correlations of the form ρᵢⱼ = bᵢbⱼ |
| One-sided analogue | Slepian (1962): holds when the correlations are not negative |
| Unknown, unequal variances | not covered: use Bonferroni or ellipsoids |

## Where the claims go beyond the evidence

**The theorem is two-sided.** Corollary 1 bounds the probability that every |Xᵢ| stays small. The article cites Slepian's one-sided result, which needs correlations that are not negative. A one-sided test across trials that can be negatively correlated is not covered.

**Normality is assumed.** The theorems are for normal and, in Theorem 2, multivariate t statistics. A t-statistic with an estimated Newey–West variance, as in the repo's tests, is only approximately normal, and less so in its far tail.

**Unequal unknown variances are left open.** The author hoped to prove that case later. For it, the article recommends Bonferroni's inequality, which it calls "in most cases very close" to the best procedure.

**The rectangle is conservative.** With strong positive correlation, the bound is loose, and other methods, such as a bootstrap of the maximum, use the correlation to gain power.

## Use in this repo

**The capital-efficiency paper's use is sound, with one condition.** It tests the best of N trials one-sided, at the normal quantile of 0.95^{1/N}: 2.568 for 10 trials and 3.283 for 100. For independent trials the level is exact. For trials with correlations that are not negative, Slepian's result makes it conservative. For trials that can be negatively correlated, neither result applies. The paper's trials are independent or positively correlated, so its use holds. A future use on hedged or opposed trials should not assume it.

**It explains the paper's finding.** The paper found the Šidák test a little lenient for independent trials, because its t-statistics use an estimated variance. That is the normality condition above, failing in the far tail.

**The verdict needs more than this.** The Šidák bound ignores correlation, except to stay valid under it. The verdict's deflated Sharpe ratio counts effective trials, and StepM (`verdict.py`) bootstraps the joint distribution, so both use the correlation. The Šidák level remains a simple check beside them.
