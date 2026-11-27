# The Sharpe Ratio Efficient Frontier

**Citation.** David H. Bailey (Lawrence Berkeley National Laboratory) and Marcos M. López de Prado (Tudor Investment Corp., and Lawrence Berkeley National Laboratory). "The Sharpe Ratio Efficient Frontier." *Journal of Risk* 15(2), Winter 2012, pp. 3–44 ([risk.net](https://www.risk.net/journal-risk/2223785/sharpe-ratio-efficient-frontier)). Preprint: [SSRN 1821643](https://ssrn.com/abstract=1821643), first version May 2008, this version July 2012, marked "Forthcoming". The authors' later papers give the volume and pages. The preprint itself gives none, and I found no DOI. Appendices 3 and 4 print the Python code. The HFR index data aren't released. The U.S. Department of Energy (contract DE-AC02-05CH11231) funded the work.

**Status.** **Planned.** #8 implements the probabilistic Sharpe ratio (PSR) and the minimum track record length (MinTRL). The deflated Sharpe ratio (`docs/literature/deflated-sharpe-ratio.md`) is a PSR with a raised threshold, so #8 needs PSR first. No code in the repo uses either yet.

**Read.** Read on 2026-11-27 from the authors' PDF of the July 2012 version ([davidhbailey.com](https://www.davidhbailey.com/dhbpapers/sharpe-frontier.pdf)), 46 pages. I extracted Sections 1 to 8 and Appendix 3 with `pdftotext` and read them in the source's own words. The equations have no text layer, so I read pages 8, 10 and 11 as page images. I read the tables of Figures 4, 6 and 8 to 12 as text. I saw the other figures only as captions or axis labels. I skimmed Appendices 1, 2 and 4, and did not check their proofs. I recomputed the PSR examples, MinTRL and three cells of Figures 8 to 10 from Eq. (11) and (13).

## Summary

**Claim.** A Sharpe ratio's error grows with negative skew and fat tails. The probabilistic Sharpe ratio (PSR) turns a Sharpe ratio into the probability that the true value beats a threshold. From it follow the minimum track record length (MinTRL) and a portfolio frontier of Sharpe ratio against its error (SEF).

**Method.**

- **The error of the Sharpe ratio.** The paper takes Mertens (2002) for IID returns that need not be Normal. The estimate is then asymptotically Normal, with variance (1 − γ̂₃ SR + (γ̂₄ − 1)/4 · SR²) / (n − 1). Here γ̂₃ is the skewness, γ̂₄ the raw kurtosis (3 for the Normal) and n the number of returns. Citing Opdyke (2007), the paper says this holds for stationary and ergodic returns too.
- **PSR** (Eq. 11): PSR(SR*) = Z[(SR − SR*) √(n − 1) / √(1 − γ̂₃ SR + (γ̂₄ − 1)/4 · SR²)]. All values are in the frequency of the returns, with no annualisation.
- **MinTRL** (Eq. 13): the smallest n with PSR(SR*) above 1 − α, n* = 1 + (1 − γ̂₃ SR + (γ̂₄ − 1)/4 · SR²) (Z_α / (SR − SR*))². It counts observations, not years.
- **The data.** HFR monthly indices, January 2000 to May 2011, 134 months, for 32 styles (Figure 12 has 33 rows, one of them repeated).
- **SEF.** It finds the portfolios with the highest Sharpe ratio for each level of the Sharpe ratio's error. The example spans the 43,758 long-only, fully invested mixes of the nine styles that pass PSR(0.5) > 0.95.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Figure 6: a fund's 24 monthly returns, SR 0.458 monthly (1.59 annual), assumed Normal | PSR(0) | 0.982 |
| The same, with γ̂₃ = −2.448 and γ̂₄ = 10.164 | PSR(0) | 0.913 |
| The same, 36 months | PSR(0) | 0.953 |
| Annual SR 2 against 1, 95%, IID Normal: daily, weekly, monthly | MinTRL, years | 2.73, 2.83, 3.24 |
| The same, monthly, with γ̂₃ = −0.72 and γ̂₄ = 5.78 (HFR aggregate) | MinTRL | 59.895 months, about 4.99 years |
| HFR monthly indices, 2000–2011 | styles with PSR(0.5) > 0.95 | 9 of 32 |
| SEF on those nine: maximum PSR against maximum SR portfolio | monthly SR | 0.708 against 0.818 |
| The same | error of the SR | 0.103 against 0.155 |
| The same | styles held, largest weight | 5 and 30% against 4 and 50% |

My recomputation agrees with each number above to the places given, except the 36-month PSR, which I get as 0.954.

## Where the claims go beyond the evidence

**The appendix code gets the Normal case wrong.** `set_PSR` and `set_TRL` replace the dropped moments with zeros. With two moments, that sets the kurtosis to 0, not 3, which narrows the error. For Figure 11's inputs it gives a MinTRL of 30.8 months, but Eq. (13) with Normal returns gives 38.9. The paper's tables come from the formulas, so only the code's two- and three-moment outputs are wrong.

**The style results ignore their own selection.** The paper tests 32 HFR indices, keeps the 9 that pass, and then builds the SEF on the same 9 over the same months. Nothing corrects for the 32 tests or for the reuse of the data. The authors' later DSR paper addresses exactly this.

**No test of PSR's coverage.** No simulation checks that PSR(SR*) > 0.95 rejects a true SR* only 5% of the time. That matters most at the small n of the examples, such as 24 monthly returns with a kurtosis of 10.

**Serial correlation is assumed away.** The paper leaves "serial conditionality" to a future paper, and relies on Opdyke for non-IID returns. It doesn't measure the autocorrelation of the monthly HFR indices it uses.

**The SEF is in sample.** The maximum-PSR portfolio is chosen and judged on the same 134 months. No out-of-sample result supports the claim that it is more stable than the maximum-SR portfolio.

**Small errors in the text.** Section 3 refers to "Table 1", which is Figure 6. Figure 6's mean and deviation (0.036 and 0.079) give an SR of 0.456, not 0.458. The text lists "Mortgage Arbitrage", but the table's row is "Mrg Arbit", HFRIMAI, which is probably merger arbitrage. Figure 12 lists "Wgt Comp GBP" twice.

**Credit.** The authors warn that Eq. (11) and (13) are asymptotic and need more than 30 observations. They advise a worst-case skewness and kurtosis when those estimates are poor. They also say that PSR leaves out preferences over higher moments.

## Use in this repo

**PSR is the base of the evaluator's Sharpe inference.** #8 implements it, and DSR (#13) is PSR with the threshold SR₀. The variance in Eq. (8) is the non-Normal standard error that #8 asks for beside Lo's IID error (#21).

**The paper gives ready tests.** Figure 6 gives PSR(0) = 0.982 and 0.913, and Figure 11 gives MinTRL = 59.895 months. Figures 8 to 10 give 2.73, 2.83 and 3.24 years. I recomputed each. #8 must not copy Appendix 3, because of the kurtosis bug above. Its kurtosis must be the raw value, as on the DSR page.

**MinTRL answers how long a paper trade must run.** The hourly tick paper trades each candidate (RQ1, Phase 3). MinTRL turns a backtest's Sharpe ratio, skew and kurtosis into the number of forward returns needed to check a threshold. #87's "forward evidence" could report it as the time left until the paper record can decide. I note this on #87.

**Frequency changes the answer, but only for IID returns.** Hourly returns give more observations than daily ones. The paper's argument that higher frequency helps holds only while returns stay IID at that frequency. Markets that close overnight, or that trade on scheduled events, may break that.

**SEF bears on portfolio construction, but only out of sample.** The maximum-PSR portfolio is a candidate way to combine strategies. The repo should judge it out of sample and correct for the selection of the strategies first, which this paper does not do.

**A question for the maintainer.** Does the verdict (#12) use PSR(0) or a positive threshold, such as PSR(0.5) as the paper uses for its styles? A positive threshold demands much longer records. At 95%, the paper's Figure 11 needs 4.99 years to tell an annual SR of 2 from 1.
