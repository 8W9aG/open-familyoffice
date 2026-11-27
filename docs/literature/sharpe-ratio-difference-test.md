# Performance Hypothesis Testing with the Sharpe Ratio

**Citation.** Oliver Ledoit (Equity Proprietary Trading, Credit Suisse, London) and Michael Wolf (Institute for Empirical Research in Economics, University of Zurich). `Robust performance hypothesis testing with the Sharpe ratio`. *Journal of Empirical Finance* 15(5), December 2008, pp. 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002). Received May 2007, accepted March 2008. Working paper: IEW Working Paper 320, University of Zurich. The authors say their code is free on Wolf's university pages. The mutual fund data come from Yahoo! Finance and the hedge fund data from CISDM, which isn't free. The University of Zurich's research program on finance and a Spanish ministry grant (MTM2006-05650) funded the work.

**Status.** **Planned.** #8 asks for "the Ledoit–Wolf (2008) test for a difference" of two Sharpe ratios. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF on the University of Zurich's economics site ([uzh.ch](https://uzh.ch/cmsssl/econ/dam/jcr:ffffffff-935a-b0d6-0000-00007214c2bc/jef_2008pdf.pdf)), 10 pages. I extracted it with `pdftotext` and read all of it in its own words, including Tables 1 to 3. The equations lost their layout, and I read them from the surrounding text. I saw Figure 1 only through its caption. I recomputed Table 2's Sharpe ratios and simulated the JKM column of Table 1 for four of its six designs.

## Summary

**Claim.** The usual test for equal Sharpe ratios, Jobson & Korkie (1981) as Memmel (2003) corrected it, assumes i.i.d. normal returns. With fat tails or time-series dependence, it rejects a true null too often. A studentized circular block bootstrap gives a test whose size is close to nominal.

**Method.**

- **The problem.** Δ = Shᵢ − Shₙ for two strategies observed over the same T periods. The JKM test's variance formula holds only for i.i.d. bivariate normal returns. With fat tails, the fourth-moment terms change, and with serial correlation, the autocovariances enter.
- **HAC inference.** Write Δ as a function of the two means and two uncentered second moments, and use the delta method. Estimate their covariance matrix with a kernel (QS or Parzen, with or without prewhitening) and an automatic bandwidth. This is valid asymptotically, but "often liberal" in small samples.
- **The studentized bootstrap.** Resample blocks of return pairs with the circular block bootstrap. Studentize each bootstrap statistic with its own standard error. Reject when zero lies outside the symmetric interval, or use the p-value of Eq. (9). Resampling the observed data avoids building data that satisfy the null.
- **The block size.** Algorithm 3.1 calibrates it. Fit a VAR(1), or a bivariate GARCH for daily data. Simulate from it, and choose the block size whose intervals cover best. The authors suggest {1, 2, 4, 6, 8, 10} for T = 120.
- **The evidence.** 5,000 simulations with T = 120 and a true null under six designs. The returns are normal or t₆, each i.i.d., with GARCH(1,1) variances, or with AR(1) autocorrelation of 0.2. Then two pairs of funds, monthly, 1994 to 2003.

**Findings, as the source reports them.** Rejection rates in percent at a nominal 5%, under a true null (Table 1).

| Design | JKM | HAC | HAC, prewhitened | i.i.d. bootstrap | time-series bootstrap |
| --- | --- | --- | --- | --- | --- |
| Normal, i.i.d. | 5.0 | 5.3 | 5.4 | 4.9 | 4.8 |
| t₆, i.i.d. | 10.7 | 6.7 | 6.9 | 5.2 | 5.0 |
| Normal, GARCH | 7.2 | 7.1 | 7.2 | 6.0 | 5.5 |
| t₆, GARCH | 7.4 | 7.7 | 7.5 | 6.9 | 5.7 |
| Normal, AR(1) 0.2 | 9.5 | 6.9 | 6.1 | 8.5 | 5.0 |
| t₆, AR(1) 0.2 | 14.5 | 7.9 | 7.3 | 7.3 | 5.1 |

At a nominal 10%, JKM rejects up to 22.5% of true nulls (t₆, AR(1)), and the time-series bootstrap 9.6% to 11.1%.

| Setting | Number | Value |
| --- | --- | --- |
| Mutual funds, Fidelity against Fidelity Aggressive Growth, 1994–2003 | monthly Sharpe ratios | 0.108 and 0.011 |
| The same | p-value: JKM, HAC, time-series bootstrap | 3.9%, 6.3%, 9.2% |
| Hedge funds, Coast Enhanced Income against JMG Capital Partners | monthly Sharpe ratios | 1.461 and 1.014 |
| The same | first-order autocorrelation | 0.152 and 0.435 |
| The same | p-value: JKM, HAC, time-series bootstrap | 1.0%, 14.7%, 29.4% |
| The same | calibrated block size | 6 (mutual funds: 4) |

JKM rejects equality for both pairs at 5%. HAC and the time-series bootstrap reject neither.

My simulation of the JKM column agrees for normal returns. I.i.d., it gives 1.0, 5.2 and 10.6% (paper 1.2, 5.0, 10.3). With AR(1), it gives 2.4, 8.9 and 15.7% (paper 2.5, 9.5, 15.6). For t₆ returns my JKM over-rejects too, but less than the paper: 8.9% against 10.7% at 5% i.i.d. The construction of the t₆ data may differ. Table 2's Sharpe ratios follow from its means and standard deviations.

## Where the claims go beyond the evidence

**One sample size.** Every simulation uses T = 120, and the authors call them "necessarily limited". The repo's daily and hourly series are much longer, where HAC may already be close to nominal.

**Size, not power.** Every design has a true null. The paper doesn't show how often each test detects a real difference. The bootstrap's correct size may cost power, as its p-values in the examples are the largest.

**The calibration is tuned to the designs.** The block-size calibration fits a VAR(1), and three of the six designs are VAR(1) or AR(1). The paper doesn't test the calibration when the fitted model is wrong.

**Two examples, chosen to show the point.** The paper picks two pairs of funds and shows that JKM disagrees with the HAC and bootstrap tests. It doesn't say how it chose them.

**Errors in the text.**

- The simulation's nominal levels are given as "α = 0.01, 0.5, 0.1". Table 1 shows 1%, 5% and 10%.
- Section 2 writes the estimated parameter vector as (µ̂ᵢ, µ̂ₙ, σ̂ᵢ², σ̂ᵢ²). The last term should be σ̂ₙ².
- Section 3.2.2 defines l = ⌊n/b⌋, where n should be T.

**Credit.** The authors state that the Sharpe ratio may be the wrong measure in some uses, and leave that choice to the user. They publish their code. They point out that Lo's (2002) i.i.d. formula assumes normal returns. They also report an error in Opdyke (2007), whose time-series formulas reduce to the i.i.d. ones.

## Use in this repo

**Don't use the JKM test.** Strategy returns here have fat tails and, in thin markets, autocorrelation. #8 should implement the studentized circular block bootstrap for a difference of Sharpe ratios. A HAC test can serve as a fast first check on long series.

**One bootstrap for the whole evaluator.** The Romano–Wolf stepdown (`docs/literature/stepwise-multiple-testing.md`) and this test use the same studentized circular block bootstrap, with the same calibration of the block size. #8 and #11 should share one implementation.

**Compare with the benchmark, not with zero.** The natural use is a strategy against its benchmark, such as buy-and-hold or 1/N (#5). With a benchmark other than cash, the authors note, the statistic is an information ratio.

**This supports the Lo review's caveat.** The Lo review (`docs/literature/statistics-of-sharpe-ratios.md`) says Lo's i.i.d. error assumes normal returns. This paper says the same of Lo's "IID Returns" section.

**Test the test.** RQ1's Phase 2 (#5) can rerun Table 1's designs on the repo's implementation, with T set to the repo's own sample lengths. It can add designs with a real difference to measure power.

**A question for the maintainer.** Should the verdict (#12) require a strategy to beat its benchmark's Sharpe ratio on this test? Or is a positive Sharpe ratio after deflation enough?
