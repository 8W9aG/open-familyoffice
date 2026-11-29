# A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix

**Citation.** Whitney K. Newey (Department of Economics, Princeton University) and Kenneth D. West (Woodrow Wilson School, Princeton University). "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix". *Econometrica* 55(3), 1987, pp. 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610). The journal details come from Crossref. The open version is [NBER Technical Working Paper 55](https://www.nber.org/papers/t0055), April 1986, revised February 1986 by its own heading. It is a note of 14 pages, with no data, no code and no simulation. The NBER footnote says it is part of the NBER's programme in Economic Fluctuations.

**Status.** **Used.** `metrics.long_run_variance` is this estimator. The verdict's StepM, the CVaR error, the betas, the scores and the capital-efficiency paper all studentize with it.

**Read.** Read on 2026-11-29 from the NBER working paper, 14 pages. The file is a scan with no text layer, so I read it through OCR (Tesseract). I read the whole text. That is the problem, the estimator, Theorems 1 and 2, and the remarks on choosing the lag. It is also the proof of Theorem 2, the footnotes and the references. OCR garbles the equations, so I checked each one against the surrounding text. I did not see the journal's typeset version. `time-series-analysis.md` also summarises this note, as one of four open sources for Hamilton's book.

## Summary

**Claim.** Weight the sample autocovariances by $1 - j/(m+1)$, and the estimate of a long-run covariance matrix is positive semi-definite in every sample. It is also consistent under mixing conditions, if the number of lags $m$ grows with the sample, but slowly.

**Method.** The setting is GMM. The moments $h_t(\theta)$ have mean zero at the true parameter. The estimator's covariance needs $S_T$, the long-run covariance of the moments.

- **The problem.** The plain estimator is $\hat S_T = \hat\Omega_0 + \sum_{j=1}^m (\hat\Omega_j + \hat\Omega_j')$, with $\hat\Omega_j = \sum_t \hat h_t \hat h_{t-j}'/T$. It "need not be positive semi-definite in any finite sample when m is not zero". Variances and test statistics can then come out negative.
- **The estimator.** It weights each lag.

  $$\tilde S_T = \hat\Omega_0 + \sum_{j=1}^m w(j,m)\,(\hat\Omega_j + \hat\Omega_j'), \qquad w(j,m) = 1 - \frac{j}{m+1}.$$

  The authors note that it is $2\pi$ times a spectral density estimate at frequency zero, with modified Bartlett weights.
- **Theorem 1.** $\tilde S_T$ is positive semi-definite. The proof writes $c'\tilde S_T c$ as a quadratic form in a sample autocovariance matrix, which is positive semi-definite. Any weights that give a non-negative spectral density estimate work too.
- **Theorem 2.** It assumes mixing, moments slightly above the fourth, and bounded weights with $w(j,m) \to 1$ for each $j$. Then $\tilde S_T$ is consistent if $m(T) \to \infty$ and $m(T)/T^{1/4} \to 0$.

**Findings, as the source reports them.** The note is theory only.

| Setting | Result |
| --- | --- |
| The plain estimator, any $m > 0$ | can be negative definite in a finite sample |
| Bartlett weights $1 - j/(m+1)$ | positive semi-definite in every sample (Theorem 1) |
| Mixing, moments above the fourth | consistent if $m \to \infty$ and $m/T^{1/4} \to 0$ (Theorem 2) |
| An infinite moving average with i.i.d. innovations | another growth condition suffices, with Fuller's (1976) theorem: the OCR garbles the rate |
| The choice of $m$ in practice | no rule: the growth rate "gives little guidance" |

## Where the claims go beyond the evidence

**No rule for the lag.** The authors say so themselves: the rate "gives little guidance concerning the choice of m in practice". They point to cross-validation or to White and Domowitz's test, and call Monte Carlo work "an important topic of future research". The rule $\lfloor 4(T/100)^{2/9} \rfloor$, which this repo uses, comes from later work, not from this note.

**Consistent, not accurate.** Theorem 2 is an asymptotic result. The note says nothing about the estimator's bias or its coverage in samples of the size a backtest has. The Bartlett weights shrink every autocovariance toward zero, so in a finite sample the estimate is biased down when the true autocovariances are positive. That is my reading, not the note's.

**Mixing conditions.** The authors note, from Lars Hansen, that a growth rate may be hard to find under weaker conditions, such as the stationary, ergodic case.

**Credit.** The note is short, its proofs are given, and it flags its own gaps. It also corrects an error in a lemma of White (1984) on the way.

## Use in this repo

**`metrics.long_run_variance` is this estimator.** It sums the variance and $2\sum_k (1 - k/(L+1))\gamma_k$ up to $L$ lags, with divisor $n$, which is Theorem 1's estimator for one series. Its docstring says the weights keep the sum from going negative, as Theorem 1 proves. The verdict's StepM (`selection.py`), the CVaR error (`metrics.cvar_estimate`), the betas (`betas.py`) and the score's difference test (`scoring.py`) all call it or the same sum.

**The lag is a choice the note leaves open.** The repo makes two choices:

- **Always 5 lags** for StepM, the betas and the dependency graph (`betas.LAGS`, `graph.LAGS`, `scripts/calibrate_evaluator.py`).
- **The rule $\lfloor 4(n/100)^{2/9} \rfloor$** in `scoring.default_lags`. The capital-efficiency study now imports it, where it had a copy.

Both satisfy Theorem 2's condition only in spirit: a constant 5 doesn't grow at all, and the rule grows as $n^{2/9}$, slower than $n^{1/4}$. Neither is tested by this note. `time-series-analysis.md` already says the lag should be recorded as a trial when it is tuned (#7).

**What the repo measured.** The capital-efficiency paper (`papers/capital-efficiency/`, #30) measured this estimator's coverage, which the note does not. With 60 periods of serially uncorrelated residuals, its intervals were 3.3% to 3.4% narrower than the i.i.d. ones. They covered 92.4% to 92.5%, against 94.1% to 94.2%. With 250 periods or more, it covered 93.8% to 95.1% in the designs without crash risk. That is the finite-sample bias the note's asymptotics don't show.

**Nothing to change.** The repo already uses the estimator as the note defines it. A study of the lag rule, against a constant 5, could follow the capital-efficiency paper's design, but no issue asks for it yet.
