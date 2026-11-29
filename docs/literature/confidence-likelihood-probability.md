# Confidence, Likelihood, Probability

**Citation.** Tore Schweder (University of Oslo) and Nils Lid Hjort (University of Oslo). *Confidence, Likelihood, Probability: Statistical Inference with Confidence Distributions*. Cambridge Series in Statistical and Probabilistic Mathematics 41, Cambridge University Press, New York, 2016. ISBN 978-0-521-86160-1 (hardback). [doi.org/10.1017/CBO9781139046671](https://doi.org/10.1017/CBO9781139046671). A monograph of 15 chapters and an appendix on large-sample theory, about 500 pages.

**Status.** **Planned.** The repo's probabilistic Sharpe ratio is already a confidence statement in the book's sense: the confidence that the true Sharpe ratio beats a threshold (`metrics.psr`). The book's warnings on ratios, and its bootstrap confidence distributions, bear on the Sortino question of #29. I've noted them there.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, 521 pages with a text layer. The book is too long to read in full here. Two subagents read the parts that the issue's questions bear on, in the book's own text:

- chapter 1, sections 1.1–1.8.
- the part of section 2.6 on the focused information criterion.
- chapter 3, sections 3.1–3.4 and 3.7.
- from chapter 4, sections 4.2 (bounded parameters), 4.6 (the ratio of two normal means) and 4.9 (time series).
- chapter 7, sections 7.1–7.6.
- chapter 13, sections 13.1–13.7.
- chapter 15, sections 15.1 and 15.4.

I checked the quotes and the numbers below against the text. Not read: chapters 5, 6, 8–12 and 14, the rest of chapters 2–4, section 7.7 onward, and the appendix. That includes section 4.8 on Markov chains, and section A.7, which gives the focused information criterion in full. The equations came out garbled, so they are described in words.

## Summary

**Claim.** A confidence distribution is a distribution for a parameter, built by frequentist methods, that gives every confidence interval and every one-sided p-value at once. It is "objective epistemic probability", but it "is not a distribution of probabilities but of confidence".

**Method.**

- **The definition** (Definition 3.1). A function C of the parameter, from the data, is a confidence distribution under one condition. C at the true value must be uniform on (0, 1), whatever that value is. Any two of its quantiles give an interval, with the difference of their levels as its confidence. The confidence of "ψ ≤ ψ₀" equals the p-value of the one-sided test (Lemma 3.2).
- **The confidence curve.** cc(ψ) = |1 − 2C(ψ)|. Its level sets are the equal-tailed intervals, and it is 0 at the median estimate.
- **Three recipes from the likelihood** (section 3.4). The first is a normal around the estimate, the Wald form. The second is the signed root of the deviance, and the third the deviance through the χ²₁ distribution. The authors expect the deviance form to be the most accurate.
- **Corrections for small samples** (chapter 7): Bartlett correction of the deviance, median-bias correction, pivot tuning by simulation, the t-bootstrap and the abc bootstrap.
- **Combining sources** (chapter 13): inverse-variance weights under fixed effects. Random effects have their own confidence distribution for the spread between studies. Confidence distributions can also be turned into likelihoods and added.
- **Dependent data** (section 4.9): the dependence is modelled in the likelihood, for example AR(1) errors, and the other parameters are profiled out.

**Findings, as the book reports them.**

| Setting | Result | Where |
| --- | --- | --- |
| Exponential rate, n = 10 | estimate 2.899, median of the confidence distribution 2.803, 90% interval [1.573, 4.552] | Example 3.1 |
| A variance component at its boundary, p = 4 | the confidence distribution has a point mass of 0.406 at 0 | Section 4.2 |
| A ratio of normal means, â = 1.333, b̂ = 0.333, σ = 1 | no interval at a level of 83.1% or more. From 0.35 to 0.80, each confidence set is two half-lines | Example 4.7 |
| Bolt's 100 m, 195 races, a 9.72 or better in 2008 | chance 3.5%, 90% interval [0%, 18.9%]. The Bartlett correction changed the curve little | Section 7.4 |
| 12 British hospitals, random effects | Bristol is an outlier (residual 4.006, p 0.0007). Confidence 0.063 that the spread is 0. Overall rate 0.113, 95% interval (0.096, 0.136) | Section 13.3 |

## Where the claims go beyond the evidence

**Nearly every result assumes independent data.** Section 4.9 handles dependence only by modelling it in the likelihood. It excludes "long-term memory", which "might not fit here". Neither HAC errors nor a block bootstrap appears in the parts read. The Bolt example treats "the 195 races as independent", even several results from one athlete.

**Combining needs independence, and the book doesn't go further.** The archetype is "k independent studies of the same phenomenon". On correlation between studies, the authors say "We have not much to add".

**Inference after model choice is left open.** The authors call ignoring the choice "the quiet scandal of statistics". An interval "might be optimistically narrow" after it. They say a conservative bootstrap "does not always work", and list the problem as unresolved.

**Ratios may have no interval at all.** For a ratio whose denominator is imprecise, the confidence set "is not always an interval". Above some level, "the data do not support any interval conclusions at all". The authors read this as the data's true content, not as a flaw. They give no remedy, because they see none as needed.

**Credit.** The authors state each of these limits themselves. They add that confidence distributions are often approximate, and "might be computationally demanding". They also say that "Confidence distributions, however, do not obey these rules fully", that is, the rules of probability.

## Use in this repo

**PSR is already a confidence distribution, read at one point.** `metrics.psr` gives the probability that the true Sharpe ratio is above a threshold. It uses a normal around the estimate, with an error that allows for skew and kurtosis. That is the book's first recipe, read at the threshold, and by Lemma 3.2 it is one minus a one-sided p-value. So PSR, and DSR built on it, are confidences in the book's sense, not posterior probabilities. The verdict's records should keep that word: "confidence that the Sharpe ratio is above the bar", not "the probability that the strategy has an edge" (`verdict.py`).

**The Sortino ratio is the book's ratio problem.** The Sortino ratio divides by a downside deviation from the few returns below the target. `metrics.sortino` gives De Capitani's delta-method error, which is symmetric by construction. The book shows that a ratio with an imprecise denominator can have strongly asymmetric, even unbounded, confidence sets, and that the delta method then misleads. The Sortino's denominator can't go to zero as a Fieller denominator can, so the nearer case is the book's ratio of standard deviations. RQ2 (#29) could build the Sortino's confidence curve by simulation, or by the abc or t-bootstrap of section 7.6. Then it could compare that curve with the delta method on short samples. I've noted this on #29.

**Dependence must come from the repo's own tools.** The book models dependence parametrically. The repo estimates it without a model: Newey–West variance (`metrics.long_run_variance`) and a circular block bootstrap (`metrics.bootstrap_se`). A bootstrap confidence distribution for a strategy's returns would have to draw blocks, as `bootstrap_se` does. The book's bootstrap methods assume independent draws, so that adaptation is the repo's own, and needs its own test.

**The backtest and the paper trade can't be combined as independent sources.** Chapter 13's methods need independent estimates of one common parameter. A strategy's paper trade was chosen because its backtest passed, so the two aren't independent of the choice. The book gives no method for that case. The repo keeps them apart: the verdict judges the backtest, and the paper trade tests it on new data (#32). The same strategy in several markets would need the random-effects form, since its edge differs by market.

**Selection makes intervals too narrow, as the deflated Sharpe ratio assumes.** The book's "quiet scandal" is the problem that DSR (`metrics.dsr`) and StepM (`verdict.py`) exist for: a result chosen from many is better than its interval says. The book's focused information criterion chooses a model for one quantity, and its intervals don't allow for the choice. So a choice made by it still counts as a trial in the ledger (`trials.py`, #7).

**A confidence curve would say how long to paper trade.** RQ5 (#32) asks when a paper trade has run long enough. A confidence curve for the Sharpe ratio narrows as the record grows. The repo's minimum track record length already asks when it narrows enough to exclude a threshold (`metrics.min_track_record`). A tearsheet could draw the curve as well as the one number, but nothing needs it yet.
