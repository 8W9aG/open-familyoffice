# Nonlinear Shrinkage of the Covariance Matrix for Portfolio Selection: Markowitz Meets Goldilocks

**Citation.** Olivier Ledoit (University of Zurich, and AlphaCrest Capital Management) and Michael Wolf (University of Zurich). "Nonlinear shrinkage of the covariance matrix for portfolio selection: Markowitz meets Goldilocks". *Review of Financial Studies* 30(12), 2017, pp. 4349–4388. [doi.org/10.1093/rfs/hhx052](https://doi.org/10.1093/rfs/hhx052). The journal details come from Crossref. The published version is on [the University of Zurich's site](https://www.uzh.ch/cmsssl/econ/dam/jcr:ee86799b-f478-4495-b6c5-9e3ee0b07a51/rfs_2017.pdf), and the working paper is UZH Econ Working Paper 137. The data are daily US stock returns from CRSP. Ledoit also works for AlphaCrest, an investment manager.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this page is one of the reviews it rests on. The repo has no covariance shrinkage yet.

**Read.** Read on 2026-11-29 from the published version, 40 pages. I extracted the text. I read the introduction, Section 3's argument on small portfolios, and Section 4's data and rules. I also read its remarks on short sales and transaction costs. I read Table 1 in the source's own figures. I read the estimator's derivation in Section 2 only in part, and didn't read the appendices.

## Summary

**Claim.** The best covariance estimator for portfolio selection changes each eigenvalue of the sample matrix by its own amount, keeping the eigenvectors. That has "just the right number of free parameters", one per asset. It gives minimum-variance portfolios with lower out-of-sample volatility than linear shrinkage and other estimators.

**Method.**

- **The estimator.** Keep the sample eigenvectors, and replace each sample eigenvalue by a nonlinear function of the sample spectrum. The function is "asymptotically optimal for portfolio selection when the number of assets is of the same magnitude as the sample size".
- **Data.** CRSP daily returns, January 1972 to December 2011. Out of sample from 19 January 1973 to 31 December 2011: 480 "months" of 21 trading days, 10,080 days.
- **Portfolios.** Each month, N stocks are drawn at random from the 500 largest, for N = 30, 50, 100, 250 and 500. The covariance comes from the last 250 daily returns, and the portfolio is the global minimum-variance one, with short sales allowed. It is rebalanced monthly.
- **Compared with.** 1/N, the sample matrix, linear shrinkage, factor models (single-factor, Fama–French, POET) and others, 11 in all. The test of significance compares only linear and nonlinear shrinkage.

**Findings, as the source reports them.** Annualised, out-of-sample excess returns, 1973–2011 (Table 1).

| Setting | Number | Value |
| --- | --- | --- |
| N = 30 | volatility: 1/N, linear, nonlinear | 20.05%, 14.16%, 14.08% |
| N = 30 | Sharpe ratio: 1/N, linear, nonlinear | 0.56, 0.60, 0.62 |
| N = 100 | volatility: 1/N, linear, nonlinear | 19.34%, 11.79%, 11.52% |
| N = 100 | Sharpe ratio: 1/N, linear, nonlinear | 0.54, 0.42, 0.44 |
| N = 500 | volatility: 1/N, linear, nonlinear | 18.95%, 10.20%, 9.65% |
| N = 500 | Sharpe ratio: 1/N, linear, nonlinear | 0.52, 0.49, 0.55 |
| N = 30 | nonlinear against linear, volatility | lower, significant at 10% |
| N = 50 to 500 | nonlinear against linear, volatility | lower, significant at 1% |
| With no short sales | best estimator by volatility | the sample matrix |

## Where the claims go beyond the evidence

**The goal is volatility, not the Sharpe ratio.** The estimator is built to minimise the minimum-variance portfolio's risk, and it does. But 1/N often has the higher Sharpe ratio: 0.54 against 0.44 at N = 100, and 0.48 against 0.41 at N = 50. The authors argue that volatility is the right test for this portfolio. A reader who cares about the Sharpe ratio would draw a weaker conclusion.

**The gain over linear shrinkage is small for small portfolios.** At N = 30, volatility is 14.08% against 14.16%, significant only at 10%. The gain grows with N, which fits the theory, since the estimator is built for N close to T.

**Short sales are allowed.** With a no-short-sales constraint, "Sample is uniformly best", and "disallowing short sales helps Sample but hurts Lin, NonLin". The authors explain this by Jagannathan and Ma (2003): the constraint itself shrinks the matrix.

**No costs in the main results.** "None of our results so far take transaction costs into account." The portfolio universe changes each month, which adds turnover.

**Credit.** The authors compare against 1/N and many other estimators. They limit their test of significance to one comparison, to avoid multiple testing. They also report the case with no short sales, where their estimator doesn't win.

## Use in this repo

**Nonlinear, linear and clipping (point 1, #487).** Linear shrinkage (`honey-shrunk-covariance.md`) moves every entry part-way toward a target, with one intensity. Clipping at the Marčenko–Pastur edge (`scikit-rmt.md`, #487) replaces every eigenvalue below the edge by their average. Nonlinear shrinkage changes each eigenvalue by its own amount, with no threshold. In this paper's test, nonlinear beats linear on volatility at every N, by a little at N = 30 and more as N grows.

**Few assets against many periods (point 2, #425).** The pool starts with about 10 strategies. With daily returns over a year, that is N/T of about 0.04, far below the paper's smallest case, 30/250 = 0.12. The paper argues that correction is needed even at small N/T, but its own gain over linear shrinkage is smallest at the smallest N. So for about 10 strategies, the gain over linear shrinkage, or over the sample matrix, is likely small. That is my reading of its trend.

**Long-only weights (#612).** A portfolio here is likely long-only, with each strategy's weight at zero or more. The paper finds that under that constraint the sample matrix is best, and shrinkage hurts a little. So for a long-only pool of strategies, this estimator may add nothing, and the plain sample matrix is the fair first choice.

**The rule as a spec, and trials (#612, #7).** If used, the rule is: the last 250 periods of strategy returns, the nonlinear estimator, minimum-variance weights, monthly rebalancing. The window, the objective and any constraint are trials. The estimator itself has no tuned parameter.

**The bar to clear.** The harness's benchmarks include 1/N and inverse volatility. This paper's own Table 1 shows 1/N with a higher Sharpe ratio than nonlinear shrinkage for 50 and 100 stocks. So a shrinkage portfolio here must beat those benchmarks on the verdict's own measures, which this paper doesn't show.
