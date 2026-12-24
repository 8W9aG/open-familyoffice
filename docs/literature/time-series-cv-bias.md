# A Note on the Finite Sample Bias in Time Series Cross-Validation

**Citation.** Amaze Lusompa (Federal Reserve Bank of Kansas City). "A Note on the Finite Sample Bias in Time Series Cross-Validation". Preprint, [arXiv 2512.05900](https://arxiv.org/abs/2512.05900), v1, 5 December 2025, stat.ME, 9 pages. No venue given. The note is theory only, with no data or code. It states that its views are not the Federal Reserve's, and thanks one research assistant.

**Status.** **Planned.** RQ4 (#31) plans a paper, `papers/purge-embargo/`, that measures the leak of the repo's splitters by simulation, and cites this note. `open_familyoffice/evaluation/stats/splits.py` (#10) already has purged k-fold and walk-forward splits.

**Read.** Read on 2026-11-29 from the arXiv PDF, 9 pages, with a text layer. I read the whole text in the source's own words: the set-up, the argument, the AR(1) counterexample, the footnotes and the conclusion. The text layer garbles the equations, so I read each one against the surrounding words.

## Summary

**Claim.** Model selection by cross-validation is biased in finite samples for time series, even when the model's residuals are a martingale difference sequence. This contradicts the conventional view, from Burman and Nolan (1992) and Bergmeir et al. (2018), that a martingale-like structure makes cross-validation valid.

**Method.** The note works with leave-one-out cross-validation and squared error.

- **The decomposition.** For model $\alpha$, the leave-one-out residual's square splits into three parts: the noise, a cross term and the model's error.

  $$\frac{1}{T}\sum_i \tilde\varepsilon_{-i}^2 = \frac{1}{T}\sum_i \varepsilon_i^2 + \frac{1}{T}\sum_i 2\mu_i\varepsilon_i - \frac{1}{T}\sum_i 2\tilde\mu_{-i}\varepsilon_i + \frac{1}{T}\sum_i (\mu_i - \tilde\mu_{-i})^2.$$

  Cross-validation picks the model with the smallest mean squared error on average only if $E[\tilde\mu_{-i}(\alpha)\,\varepsilon_i] = 0$ for every $i$.
- **Independent data.** With independent observations and exogenous regressors, the cross term is zero, and cross-validation is unbiased.
- **The counterexample.** Take a stationary AR(1), $y_i = \rho y_{i-1} + \varepsilon_i$, with martingale difference errors and the true model as the candidate. The left-out prediction uses coefficients estimated from the other observations. Those include later values of $y$, which depend on $\varepsilon_i$. So $E[\tilde\mu_{-i}\varepsilon_i] \neq 0$ in general. The exception is the last observation, $i = T$, which no estimate uses.
- **What the earlier arguments showed.** Burman and Nolan (1992) and Bergmeir et al. (2018) analyse the "correlation effect" on the variance part of the error. They assume the cross term away.

**Findings, as the source reports them.** The note is a proof, with no numbers.

| Setting | Result |
| --- | --- |
| Independent data, exogenous regressors | cross-validation unbiased |
| Time series, martingale difference errors, lagged dependent variable | biased in finite samples, in general |
| The same, as $T \to \infty$ | the bias vanishes (footnote 4, citing Lusompa, 2025) |
| Strict exogeneity of every candidate's regressors | unbiased, but "unrealistic" for time series |
| The remedy it suggests | block cross-validation (Chu & Marron, 1991, and Burman et al., 1994) |

## Where the claims go beyond the evidence

**No size of the bias.** The note shows that the bias is not zero, but not how large it is, or whether it changes which model is chosen in practice. Footnote 1 grants that cross-validation may still perform well if the bias is near zero.

**Leave-one-out only.** The argument is for leave-one-out with squared error. The note suggests block methods as remedies, but does not show that they remove the bias.

**Credit.** The note is short, its counterexample is checkable, and it states the exception at $i = T$ and the asymptotic result itself.

## Use in this repo

**Every training set that holds later data has the bias.** The argument rests on one fact: a prediction for period $i$ uses a fit that saw periods after $i$, which depend on $\varepsilon_i$. That fact holds for any split whose training set lies after its test set. In `splits.py`, purged k-fold trains on blocks on both sides of each test block. Purging and embargo remove the observations whose labels overlap the test block, the leak that López de Prado's purge targets. They do not remove the later blocks, so this bias remains.

**Walk-forward avoids it.** `splits.walk_forward` trains only on data before each test block, the case of the note's exception at $i = T$. So a model chosen by walk-forward has no such cross term. That is my reading of the note's footnote 3, applied to blocks.

**What RQ4 should measure (#31).** The note gives no size, so the planned purge-embargo paper is the place to measure it. It could compare purged k-fold with walk-forward, on series with a lagged dependent variable, as the number of observations grows. The note predicts a bias that shrinks with $T$. If the bias is small at the project's sample sizes, purged k-fold stays usable for model selection, with walk-forward as the check. I add this as a comment on #31, not a new issue.

**No current result rests on it.** Outside `splits.py` itself, no code in the package or the scripts calls `purged_kfold` or `walk_forward` yet. So the bias bears on future model selection with these splitters, not on any verdict so far. The soundness checklist already lists walk-forward first among the splits (`docs/soundness.md`).
