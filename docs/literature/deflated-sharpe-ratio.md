# The Deflated Sharpe Ratio

**Citation.** David H. Bailey (Lawrence Berkeley National Laboratory, recently retired, and University of California, Davis) and Marcos López de Prado (Guggenheim Partners, and Lawrence Berkeley National Laboratory). "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality." *Journal of Portfolio Management* 40(5), 2014. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094). Preprint: [SSRN 2460551](https://ssrn.com/abstract=2460551), first version 15 April 2014, this version 31 July 2014, marked "Forthcoming". No code or data repository. Appendix 2 prints a Python script for its simulation. No funding statement. The authors say that the views are not those of Guggenheim Partners.

**Status.** **Used.** `open_familyoffice/evaluation/stats/metrics.py` (#8) computes the deflated Sharpe ratio, tested against the paper's example (DSR 0.9004). It reads its trial count and the trials' variance from the trial ledger (#7).

**Read.** Read on 2026-11-27 from the authors' PDF of the 31 July 2014 preprint ([davidhbailey.com](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf)), 22 pages. SSRN refused the fetch, and the journal version is behind a login. I read the whole text in the source's own words, through `pdftotext`. The equations have no text layer, so I read pages 8, 9, 10 and 14 as page images. I recomputed the numerical example from Eq. (2), and it agrees to four places. I saw Exhibits 1, 2 and 4 only as axis labels, and Exhibits 3.1 and 3.2 only as their captions. I did not see the journal's typeset version.

## Summary

**Claim.** The best Sharpe ratio from many backtests is inflated by selection and by non-Normal returns. The Deflated Sharpe Ratio (DSR) corrects for both. It is the probability that the true Sharpe ratio is above the maximum that luck alone would give.

**Method.**

- **The expected maximum.** Take N independent trials whose estimated Sharpe ratios are Normal, with variance V[{SR_n}]. Under the null of no skill, the expected maximum is

  SR₀ = √V[{SR_n}] · ((1 − γ) Z⁻¹[1 − 1/N] + γ Z⁻¹[1 − 1/(N e)])

  Here γ ≈ 0.5772 is the Euler–Mascheroni constant, Z⁻¹ is the inverse standard Normal CDF, and e is Euler's number (Eq. 1 and Eq. 6, derived in Appendix 1).
- **The deflation.** DSR is the Probabilistic Sharpe Ratio (PSR) of Bailey & López de Prado (2012) with SR₀ as its threshold (Eq. 2):

  DSR = Z[ (SR − SR₀) √(T − 1) / √(1 − γ̂₃ SR + (γ̂₄ − 1)/4 · SR²) ]

  SR is the selected strategy's Sharpe ratio, T is its number of returns, γ̂₃ is their skewness and γ̂₄ is their kurtosis. The Normal case is γ̂₃ = 0 and γ̂₄ = 3, so γ̂₄ is the raw kurtosis, not the excess. SR, SR₀ and V use the frequency of the returns, not annual values.
- **The number of independent trials.** M correlated trials count as fewer independent ones. Appendix 3 interpolates on the average correlation ρ̂ of the trials: N̂ = ρ̂ + (1 − ρ̂) M (Eq. 9). It also names dimension reduction and information theory as other ways.
- **The check.** Appendix 2 compares Eq. 1 with the mean maximum of 10⁴ simulated sets, for means from −100 to 100 and N from 10 to 1000.
- **The stopping rule.** The paper also proposes the 1/e law of the secretary problem. Sample about 37% of the configurations that theory justifies, then take the first later one that beats all of them.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Example: treasury auction strategy, annualised SR 2.5, daily data, T = 1250, N = 100, V[{SR_n}] = 1/2 (annual), γ̂₃ = −3, γ̂₄ = 10 | SR₀, daily | ≈ 0.1132 |
| The same | DSR | 0.9004, below 0.95, so the investor declines |
| The same, with N = 46 | DSR | 0.9505 |
| The same, with Normal returns (γ̂₃ = 0, γ̂₄ = 3), N = 88 | DSR | 0.9505 |
| Appendix 2, V[{SR_n}] = 1, N under about 50 | Eq. 1 minus the simulated maximum | under 0.05 |
| Appendix 2, V[{SR_n}] = 1, N = 1000 | Eq. 1 minus the simulated maximum | 0.006 |
| Appendix 2, V[{SR_n}] = 4 | the largest error | about 0.11 |

## Where the claims go beyond the evidence

**No test of DSR itself.** Appendix 2 checks only the approximation of the expected maximum. No experiment measures the false-positive rate or the power of the DSR test on simulated strategies with a known edge or none.

**The text misreads its own statistic once.** Page 10 says that the investor sees "only a 90% chance that the true SR … is greater than zero". DSR is the probability that the true SR exceeds SR₀, not zero.

**The model of the trials is strong.** Eq. 1 needs independent trials with Normal, identically distributed Sharpe ratios. The authors argue that a "strategy class" makes this reasonable, but they show no data for it.

**V[{SR_n}] comes from the trials that it judges.** The null sets the mean of the trials to zero but takes their variance from the observed trials. Real skill among the trials then raises SR₀. The paper does not discuss this.

**Eq. 9 is an interpolation, not a result.** The paper gives no derivation or test of it. The authors state its limits themselves: correlation sees only linear dependence, and when M exceeds T the average correlation can itself be overfit.

**One example, with chosen inputs.** The only application is a hypothetical strategy. No real track record or published backtest is deflated.

**Small errors in the text.** The caption of Exhibit 3.2 refers to "Exhibit 2.1", which does not exist. The text names the "American Statistical Society" and the year 1997, and the reference list gives 1999. "Watabane [1960]" in the text is Watanabe in the references.

**Credit.** The authors state that holdout does not control for overfitting, that the count of trials must be disclosed, and that Eq. 9's average correlation is fragile. They also offer Harvey & Liu's threshold as a complement to their own.

## Use in this repo

**The repo has no Sharpe code yet.** `git grep` finds no metric in `open_familyoffice/`. #8 will put PSR and DSR in one place, with their errors, and #87's harness will report them.

**The worked example is a ready test.** Eq. 2 with the example's inputs gives SR₀ = 0.1132 and DSR = 0.9004, and 0.9505 for N = 46 and for the Normal case at N = 88. I recomputed all three. The test for #8 must also pin the kurtosis convention: the paper uses the raw kurtosis, and the common `scipy.stats.kurtosis` returns the excess by default.

**The trial count must come from the ledger.** DSR is only as good as N and V[{SR_n}]. #7's ledger must record each trial's Sharpe ratio and its return series, so the harness can compute the variance and the correlation of the trials. A count that the author types defeats the correction.

**Independent trials need their own method.** Parameter sweeps in this repo will give highly correlated trials. Eq. 9 is the simplest estimate. López de Prado (2019), reviewed under #58, gives a clustering method. #89 holds this work.

**DSR is defined for the Sharpe ratio only.** The project ranks on Sortino too (#29, RQ2). The same expected-maximum threshold could deflate a Sortino ratio, but its standard error differs. #29 takes this paper as its starting point.

**The 1/e stopping rule is not for the evaluator.** It limits a search, not a test. It could guide how a strategy author plans a sweep, but nothing in the repo runs sweeps yet.

**A question for the maintainer.** Which DSR level does the verdict (#12) require: 0.95, as the paper uses, or another level for each market? And does the verdict use the paper's SR₀, Harvey & Liu's threshold (#17), or both, as the authors advise?
