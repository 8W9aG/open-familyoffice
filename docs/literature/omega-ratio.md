# A Universal Performance Measure

**Citation.** Con Keating and William F. Shadwick (The Finance Development Centre, London). "A Universal Performance Measure." *The Journal of Performance Measurement*, 2002. I didn't check the volume and pages. Working paper, May 2002. No code. The hedge fund index data came from two unnamed vendors and were "presented blind". No funding is stated.

**Status.** **Planned.** #8 implements Omega among the metrics with errors. The De Capitani review (`docs/literature/sortino-omega-intervals.md`) already gives Omega's intervals. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the authors' working paper of May 2002, as a Duke University course page hosts it ([people.duke.edu](https://people.duke.edu/~charvey/Teaching/BA453_2004/Keating_A_universal_performance.pdf)), 42 pages. It is the link the issue gives. I couldn't read the journal version, which may differ. I extracted the text with `pdftotext` and read the body and the conclusions in its own words. Most of the pages are figures and tables, which I saw only through their captions and text. I recomputed the probability ratios of Section 1, and checked an identity for Omega numerically.

## Summary

**Claim.** Mean and variance don't describe a return distribution, and the threshold that counts as a loss differs between investors. The Omega function Ω(r) is the ratio of probability-weighted gains to losses above and below a threshold r. It "captures all higher moment information", and ranks assets without a utility function.

**Method.**

- **The definition.** For a distribution F on (a, b), Ω(r) = ∫ᵣᵇ [1 − F(x)] dx / ∫ₐʳ F(x) dx. In expectations, this is E[(R − r)⁺] / E[(r − R)⁺].
- **Its properties.** Ω is smooth and decreasing in r, from ∞ to 0. It equals 1 at the mean. It determines the distribution, and is invariant to a positive affine change of the returns.
- **Model examples.** Pairs of distributions with the same mean and variance, whose Omega functions cross. They are two normals with different variances, two distributions with mirrored skew, and a normal against a fat-tailed one.
- **The data.** Monthly returns of hedge fund style indices from two vendors, with MSCI World and a world government bond index. They run from January 1993 to April 2001, 100 months each. The paper ranks them by Ω(0) and by a Sharpe ratio with a zero risk-free rate, against MSCI as a threshold, and against tracking error.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Normal assets, mean 7, variances 1.44 and 2.25, threshold 8 | ratio of P(gain) to P(loss), A and B | 0.254 and 0.338 |
| The same, threshold 6 | the same | 3.94 and 2.96 |
| Normal E against fat-tailed F, mean 3, variance 2.76 | odds of a return 4 SD below the mean, F to E | 137 times |
| 100 months, hedge fund indices | Sharpe ratio range | 0.23 to 1.70 |
| The same | highest and lowest Ω(0) | 43.98 (ARV) and 1.78 (MSCI) |
| The same, rankings by Ω(0) and by Sharpe | ranks that agree | 5 of 18 |
| The same | Kendall and Spearman rank correlation | 0.89 and 0.97 |
| The same | first-order autocorrelation | 0.20 to 0.55 |

I recomputed the four probability ratios of Section 1 exactly. For the normal asset E, the conditional means below and above the mean are 1.67 and 4.33, against the paper's 1.66 and 4.34.

## Where the claims go beyond the evidence

**At one threshold, Omega is a simple ratio.** Since E[(R − r)⁺] − E[(r − R)⁺] = µ − r, Ω(r) = 1 + (µ − r) / E[(r − R)⁺]. At any single threshold, Omega depends only on the mean and the first lower partial moment. The whole function does determine the distribution, but the paper ranks the funds at one threshold, Ω(0). I checked the identity numerically.

**The rankings mostly agree.** The paper calls five points of agreement "a clear indication of the importance of higher moment effects". Its own rank correlations between Ω(0) and the Sharpe ratio are 0.89 (Kendall) and 0.97 (Spearman). Most of the "disagreements" are neighbours that swap places.

**No errors on any estimate.** Ω(0) of 43.98 from 100 months rests on the few months with losses. The paper reports no interval or test for any Omega value or ranking. The De Capitani review supplies the intervals.

**The data are biased.** The authors say the indices have "survivor and other biases" and serve only "for pedagogic purposes". The first-order autocorrelations of 0.20 to 0.55 suggest smoothed returns. That inflates both Omega and the Sharpe ratio, and the paper doesn't correct for it.

**"Universal" is wider than the evidence.** The paper shows examples where Omega and the Sharpe ratio rank differently. It doesn't show that ranking by Omega predicts later performance.

**Credit.** The authors state the data's biases, and that they don't treat serial behaviour or portfolio optimisation. Omega needs no distributional assumption, and the threshold is explicit, which a Sharpe ratio hides.

## Use in this repo

**Implement Omega as its identity.** #8 can compute Ω(r) as 1 + (mean − r) / mean of (r − R)⁺. That shows what it measures: the mean against the first lower partial moment. The threshold r should be stated with every value, as the Sortino ratio's target is (`docs/literature/sortino-omega-intervals.md`).

**Report a curve or a stated threshold, not a bare number.** Omega's rankings change with the threshold. The harness (#87) should report Ω at the strategy's stated target, such as zero, the risk-free rate or the benchmark's return. Plotting the curve can show where two strategies cross.

**Give it an interval.** An Omega from few losing periods is unstable. #8 should take the interval from De Capitani, or from the block bootstrap of the Ledoit–Wolf review (`docs/literature/sharpe-ratio-difference-test.md`) when returns are autocorrelated.

**Don't treat it as a replacement for the Sharpe ratio.** On the paper's own data it ranks almost as the Sharpe ratio does. It earns its place for strategies with a clear threshold, such as a betting strategy's break-even, or with skewed payoffs.

**A question for the maintainer.** Which threshold should the harness use for Omega by default: zero, the risk-free rate, or the strategy's benchmark?
