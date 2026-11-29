# Sequential Tests of Statistical Hypotheses

**Citation.** Abraham Wald (Columbia University). "Sequential Tests of Statistical Hypotheses." *The Annals of Mathematical Statistics* 16(2), 1945, pp. 117–186. [doi.org/10.1214/aoms/1177731118](https://doi.org/10.1214/aoms/1177731118). The work came from the Statistical Research Group at Columbia, which worked under a contract with the Office of Scientific Research and Development. Wald devised the test in April 1943. A restricted report of September 1943 kept it secret during the war, and the article followed its release. No code.

**Status.** **Used.** `papers/paper-trading-length/` applies a version of the sequential probability ratio test to decide when a paper trade has run long enough (#32). The verdict's paper-trade stage (#12) may adopt it.

**Read.** Read on 2026-11-29 from a scan of the article, 70 pages, which the maintainer supplied on the issue. The scan has no text layer. A subagent read every page as an image, and I checked the optimality footnote on its page image myself. The copy is not in the repo.

## Summary

**Claim.** Take observations one at a time, and stop as soon as the likelihood ratio crosses one of two boundaries. This test reaches given error rates with far fewer observations on average than the best test of fixed size.

**Method.**

- **The sequential probability ratio test (SPRT).** After m observations, compute the ratio p₁ₘ/p₀ₘ of their joint density under H₁ to that under H₀. Accept H₁ if it reaches A, accept H₀ if it falls to B, and otherwise take another observation (§3.1).
- **The boundaries.** For target error rates α and β, set

  $$A = \frac{1-\beta}{\alpha}, \qquad B = \frac{\beta}{1-\alpha}.$$

  Wald proves that the true error rates then satisfy α′ ≤ α/(1 − β), β′ ≤ β/(1 − α) and α′ + β′ ≤ α + β (§3.4). The gap comes only from the ratio overshooting a boundary at the last step.
- **Termination, OC and ASN.** The test ends with probability one. The operating characteristic (the chance of accepting H₁) and the average sample number follow from Wald's identity, E(n) = E(Zₙ)/E(z), for independent, identically distributed observations (§3–4).
- **The normal mean, known variance** (§5.4). The log ratio of mean θ₁ against θ₀ is linear in the running sum. With θ₀ = 0 and θ₁ = μ₁ it is (μ₁/σ²)(Σxᵢ − nμ₁/2).
- **Composite hypotheses** (§6). For an unknown variance, Wald integrates the densities over the nuisance parameter with weight functions. His example tests a mean of zero against |μ/σ| = d₀, and the ratio then depends only on the sample mean over the sample standard deviation.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Normal mean, known variance, α and β from 0.01 to 0.05 (Table 1) | saving in average sample size, against the best fixed test | 47% to 63% |
| General statement | typical saving | "about 50%" |
| Error rates with the approximate boundaries | bound | α′ + β′ ≤ α + β |
| Truncation at n₀ | bound on α | α(n₀) ≤ α + P̄₀(n₀) |

## Where the claims go beyond the evidence

**Optimality is conjectured, not proved.** Wald shows that the SPRT very nearly attains a lower bound on the expected sample size. He writes that he "conjectures that E₀(n) and E₁(n) are exactly minimized" for this test, "but he did not succeed in proving this". Wald and Wolfowitz (1948) proved it later.

**The savings assume independence and a known variance.** The 47–63% figures are for a normal mean with known variance, small effects and α, β at most 0.05, measured at θ₀ and θ₁ only. The expected sample size is largest between the two hypotheses, where the savings are smaller.

**The error bounds need a true likelihood ratio.** They follow from the stopped statistic being a ratio of joint densities. Wald notes that independence is not needed for them, only for termination. A statistic that is not a likelihood ratio, such as one with an estimated variance plugged in, has no such guarantee.

**Composite alternatives are left open.** Part II states "several unsolved problems". Choosing weight functions is left as a problem of the calculus of variations.

Wald states one limit plainly: when the sample size is fixed in advance, as with historical data, "the current most powerful test procedure is preferable".

## Use in this repo

**The paper-trading paper's boundaries are Wald's.** Its rule accepts at Λₙ ≥ ln((1 − β)/α) = 2.77 and rejects at Λₙ ≤ ln(β/(1 − α)) = −1.56, with α = 0.05 and β = 0.2. Its Λₙ is Wald's normal-mean log ratio with σ known.

**Its plug-in variance is outside Wald's guarantee.** The paper puts the running sample variance in place of σ², and says so: "a plug-in approximation to his test". Wald's bound α′ + β′ ≤ α + β does not cover that statistic. The paper measures its error rates by simulation, so its results stand on their own evidence. Wald's own test for an unknown variance is §6.2's ratio, integrated over σ, with the alternative stated as an effect in units of σ. That fits a planned Sharpe ratio better than a planned mean does.

**Dependence.** Wald's error bounds hold for dependent observations when the ratio uses their true joint density. His expected sample sizes assume independence. The paper's own limit, independent returns, is where its sample lengths are most at risk.

**Monthly looks and a cap.** Looking only monthly enlarges the overshoot, and so the gap between the target and the true error rates. It does not break the bounds for a true ratio. A cap on the length is Wald's truncation, with its bound on the added error. This reading of the monthly looks is mine, not Wald's.
