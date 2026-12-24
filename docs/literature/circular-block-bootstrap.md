# A Circular Block-Resampling Procedure for Stationary Data

**Citation.** Dimitris N. Politis (Department of Statistics, Purdue University) and Joseph P. Romano (Department of Statistics, Stanford University). `A circular block-resampling procedure for stationary data`. In R. LePage and L. Billard (eds.), *Exploring the Limits of Bootstrap*, Wiley, 1992, pp. 263–270. It has no DOI. Purdue Statistics lists the 1991 technical report: [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991). The PDF reviewed here is the earlier Stanford version: Technical Report No. 370, Department of Statistics, Stanford University, March 1991. National Science Foundation grants DMS89-05874 and DMS89-57217 funded it. I didn't see the 1992 chapter, so the chapter's text may differ from the report's.

**Status.** **Used.** `open_familyoffice/evaluation/stats/bootstrap.circular` implements the report's resampling. `metrics.bootstrap_se` and the verdict's StepM (`selection.py`, `verdict.py`) draw from it. The capital-efficiency paper (`papers/capital-efficiency/`, #30) cites it for one of its three standard errors.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue. It is a 10-page scan of Stanford Technical Report No. 370, with no text layer. I read all of it by OCR (tesseract at 300 dpi): the abstract, Sections 1 and 2, both theorems with their proofs, and the references. The OCR garbled some subscripts, so I checked Theorem 1's conditions against the page image.

## Summary

**Claim.** Wrapping the data round in a circle before cutting blocks makes the block bootstrap's distribution centred on the sample mean. That removes a bias of the moving blocks bootstrap, which needs re-centring to be accurate.

**Method.**

- **The problem.** The moving blocks bootstrap of Künsch (1989) and Liu and Singh (1988) uses the overlapping blocks of length $b$ that fit in the data. There are $N - b + 1$ of them. Observations near either end appear in fewer blocks, so the bootstrap mean is $\bar X_N + O_p(b/N)$, not $\bar X_N$. Lahiri (1990) showed that the bootstrap beats the normal approximation only after re-centring on the bootstrap mean.
- **The circular bootstrap.** Define $X_i = X_{i \bmod N}$ for $i > N$, so the series wraps round. There are then $N$ blocks of length $b$, one starting at each observation. Draw $k$ blocks with replacement, with $kb \approx N$, and join them. Every observation has the same chance to be drawn, so the bootstrap mean is exactly $\bar X_N$.
- **Theorem 1 (consistency).** Assume a moment and a mixing condition, with $b \to \infty$ and $b/N \to 0$. Then the bootstrap variance of $\sqrt{l}\,\bar Y_l$ converges to the true long-run variance. The bootstrap distribution converges to the true one.
- **Theorem 2 (accuracy).** Assume geometric mixing, further regularity conditions, and $b N^{-1/3} \to 0$. Then the studentized bootstrap distribution is within $o(N^{-1/2})$ of the true one, with no re-centring.

**Findings, as the source reports them.** The report is theoretical, with no data, simulation or table.

| Result | Condition | Statement |
| --- | --- | --- |
| Bootstrap mean | Circular scheme | Exactly $\bar X_N$ |
| Bootstrap mean | Moving blocks | $\bar X_N + O_p(b/N)$ |
| Consistency (Theorem 1) | $E\lvert X\rvert^{6+\delta} < \infty$, a mixing condition, $b \to \infty$, $b/N \to 0$ | The variance and the distribution converge |
| Accuracy (Theorem 2) | Geometric mixing, regularity conditions (a0)–(a3), $b N^{-1/3} \to 0$ | Error $o(N^{-1/2})$, studentized |
| Künsch's condition | For the moving blocks' bias to be small | $b N^{-1/2} \to 0$, which the report calls "unnecessarily strong" here |

## Where the claims go beyond the evidence

**No simulation and no rule for $b$.** The report proves rates, not a choice of block length for a sample of a given size. A user still has to choose $b$.

**The mean only.** Both theorems are for the sample mean. The report says the construction applies to general statistics "immediately", as in Künsch (1989), but it doesn't prove that here.

**A report, not the chapter.** The 1992 chapter may extend or revise the report. This page reviews only what the report says.

**Credit.** The report names the defect it fixes, gives a construction that removes it exactly, and states its conditions in full.

## Use in this repo

**The implementation matches.** `bootstrap.circular(n, block, rng)` draws each block's start uniformly from all $n$ periods and wraps round modulo $n$. That is the report's scheme, with every period equally likely. It joins blocks until it has $n$ indices and cuts the last block short, where the report joins $k$ whole blocks with $kb \approx N$. The two agree when $b$ divides $n$, and differ only in the last block otherwise.

**A fixed block length.** The report's theorems need $b \to \infty$ as $N$ grows. The repo fixes it: the verdict's StepM uses `block = 5` (`verdict.py`), and the harness's standard errors use `min(5, n)` (`harness.py`). A fixed $b$ is consistent only if the returns' dependence dies out within $b$ periods. For daily returns with short-lived dependence, 5 days is plausible. For a strategy whose returns depend over weeks, 5 periods would understate the variance. `sharpe_test.calibrate_block` chooses $b$ by calibration for the Sharpe ratio test, and `capital.py` caps it at 5. The choice is a trial in each study (#7).

**Against the stationary bootstrap.** `stationary-bootstrap.md` (#704) reviews the same authors' later method, which draws blocks of random length. Both wrap the data round. The circular bootstrap is the special case with a fixed length. The later paper finds the random length less sensitive to its tuning. The repo uses both: the circular one in StepM and the standard errors, and the stationary one in `crash.py` and `selection.py`.

**For the capital-efficiency paper.** The paper cites the 1992 chapter for the circular bootstrap's even weighting. It says the bootstrap "wraps the series round so that every period is equally likely to be drawn". The report supports that claim.

**For the maintainer.** None. The report suggests no change to the decision rule.
