# Stepwise Multiple Testing as Formalized Data Snooping

**Citation.** Joseph P. Romano (Department of Statistics, Stanford University) and Michael Wolf (Institute for Empirical Research in Economics, University of Zurich). "Stepwise Multiple Testing as Formalized Data Snooping." *Econometrica* 73(4), July 2005, pp. 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x). Received October 2003, final revision February 2005. Working paper: [UPF 712](https://econ-papers.upf.edu/en/onepaper.php?id=712), October 2003. No code or data. The application uses the CISDM hedge fund database, which is not free. The National Science Foundation (grant DMS-01-0392) funded Romano's part.

**Status.** **Planned.** #11 implements the Romano–Wolf stepdown (StepM) with Hansen's SPA. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published text, as the University of Zurich hosts it ([uzh.ch](https://uzh.ch/cmsssl/econ/dam/jcr:ffffffff-935a-b0d6-ffff-ffffa286d4d1/etca.pdf)), 46 pages. A subagent extracted the whole text with `pdftotext`. It read all of it, including Appendices A to D. The text layer drops decimal points, so the subagent read Tables II to VIII, Figure 1 and Remark 3.2 as page images. I checked Table II and page 1269 against the images myself. Nobody checked the proofs step by step. I did not read the working paper.

## Summary

**Claim.** A stepwise bootstrap method (StepM) finds which of S strategies beat a benchmark. It controls the familywise error rate (FWE) asymptotically, in the strong sense. It rejects more false hypotheses than the single-step Reality Check of White (2000), because it uses the dependence between the test statistics. The authors advocate studentized statistics.

**Method.**

- **The setup.** A T × (S + 1) data matrix holds S strategies and a benchmark. The benchmark can be fixed, such as the risk-free rate, or random, such as an index. Each strategy s has a parameter θ_s, with θ_s ≤ 0 under the null "strategy s does not beat the benchmark". Examples are a difference in mean returns, a difference in Sharpe ratios, or a CAPM alpha.
- **The error rate.** The FWE is the probability of rejecting at least one true null. The paper demands strong control: FWE ≤ α for every configuration of true and false nulls. It notes that White (2000) proves only weak control, when all nulls are true.
- **StepM (Algorithm 3.1).** Sort the strategies by their statistic w_s. Compute ĉ₁, the 1 − α bootstrap quantile of the maximum of (w*_s − θ*_s) over all strategies. Reject each H_s with w_s > ĉ₁. Then recompute the quantile over only the strategies not yet rejected, and repeat until no further rejection. The first step is White's Reality Check, modified to reject every strategy above the critical value.
- **The analogy.** StepM improves on the Reality Check as Holm improves on Bonferroni. Bonferroni and Holm assume the worst-case dependence. The Reality Check, SPA and StepM estimate the actual dependence from the bootstrap.
- **Studentization (Algorithm 4.1).** Use z_s = w_s / σ̂_s and its bootstrap quantile d̂_j. With time series, σ̂_s is a kernel (HAC) estimator, and each bootstrap sample gives its own σ̂*_s.
- **The bootstrap.** For i.i.d. data, Efron's bootstrap. For stationary time series, a block bootstrap: moving, circular or stationary. M ≥ 1,000 draws in practice. Algorithm 7.1 picks the block size by calibration on a fitted model, such as a low-order VAR.
- **The evidence.** Simulations with S = 40 strategies at the level α = 0.10: i.i.d. data with T = 100, and AR(1) data with T = 200. Then 105 hedge funds against the risk-free rate, at the level 0.05.

**Findings, as the source reports them.** FWE in percent. "Rejected" is the average number of false nulls rejected.

| Setting | Number | Value |
| --- | --- | --- |
| i.i.d., all 40 nulls true, ρ = 0, basic (Table II) | FWE, single-step and StepM | 10.5, 10.5 |
| i.i.d., 20 false nulls (mean 1.4), ρ = 0.5, basic | FWE, single-step and StepM | 6.1, 8.9 |
| The same | rejected, single-step and StepM | 8.6, 9.6 |
| The same, studentized | FWE, single-step and StepM | 6.2, 9.4 |
| The same | rejected, single-step and StepM | 12.6, 13.2 |
| i.i.d., 40 false nulls, ρ = 0.5, basic and studentized | rejected single, StepM | 17.2, 23.2 and 25.2, 29.3 |
| i.i.d., 20 false nulls with means from 1 to 4, ρ = 0, basic (Table III) | rejected single, StepM | 9.0, 13.7 |
| The same, single-step at a level that matches StepM's FWE (Table V) | nominal level needed | 77.8% |
| AR(1), all nulls true, ρ = 0, basic and studentized (Table VI) | FWE | 15.7 and 5.8 |
| AR(1), 20 false nulls with means from 1 to 7, ρ = 0.5 (Table VII) | FWE of StepM, basic and studentized | 12.0, 4.1 |
| The same | rejected by StepM, basic and studentized | 15.8, 8.5 |
| Hedge funds: S = 105, T = 147 months, 01/1992 to 03/2004, net of fees | median first-order autocorrelation | 0.172 |
| The same, FWE at 0.05, basic StepM | funds found | 0 |
| The same, studentized StepM | funds found in steps 1 and 2 | 6 and 1 |
| The same | ratio of the largest to the smallest standard error | 1.057 / 0.0477 = 22.2 |
| The same, without the five funds with σ̂ > 0.8 | basic ĉ₁ | 2.12 to 1.48 |
| The same | studentized d̂₁ | 5.25 to 5.18 |
| The same data, treated wrongly as i.i.d., studentized | funds found | 34 |

The top ten funds by the basic statistic and the top ten by the studentized statistic are "completely disjoint". I checked the arithmetic of the application: the six statistics above d̂₁ = 5.25 are the six funds of step 1.

## Where the claims go beyond the evidence

**The gain is mostly a level correction.** The authors also raise the single-step method's level until its FWE matches StepM's. Then the two find almost the same strategies (Tables IV and V). The authors say so. In two cells the matched single-step method finds more.

**The basic method fails with time series.** With AR(1) data, basic StepM has an FWE of 15–18% at a nominal 10% when all nulls are true, for every block size tried. The studentized method is conservative there instead, with FWEs from 2.3% to 7.5%.

**The power claim is wider than its proof.** The conclusion says studentization is more powerful "for several sensible definitions of power". Appendix C proves this for S = 2, the first step only, and a normal limit with known variances. In Tables III, VI and VII, basic StepM rejects more false nulls than studentized StepM.

**The simulations are small.** They use S = 40, M = 200 bootstrap draws "due to the computational expense", and only α = 0.10. They fix the block sizes "by trial and error" (b = 20 and b = 15), because Algorithm 7.1 was too expensive to simulate. The application uses α = 0.05 and Algorithm 7.1, and doesn't report the block sizes it chose.

**No comparison with the alternatives on the data.** The simulations compare only the single-step and stepwise forms of the same bootstrap. Neither the simulations nor the application run Holm, Bonferroni or Hansen's SPA.

**The hedge fund sample has survivors only.** It keeps the funds "that have a complete return history" from 01/1992 to 03/2004. It leaves out funds that closed, so the sample favours outperformers. The authors don't discuss this.

**Small errors.** The text spells "Eliott Associates", and Table VIII "Elliott Associates". The smallest standard error is 0.0477 in the text and 0.0476 in Figure 1's caption. Theorems 3.1 and 4.1 write lim where the definition uses lim sup. Lemma A.2 writes K where it means S.

**Credit.** The authors state real limits. Their simulation is not "exhaustive". The stepwise gain "can range from negligible to dramatic". Studentization "cannot be proven" to improve the level. The block-size calibration has no "asymptotic optimality properties". When S is very large, FWE control can become too strict, and they name k-FWE, the false discovery proportion and the FDR as alternatives.

## Use in this repo

**The repo has no multiple-testing code yet.** #11 will implement StepM with Hansen's SPA. #94 will implement Bonferroni, Holm and BHY (`docs/literature/backtesting-haircut-sharpe.md`). The paper's Table I places all four: StepM is the stepwise method that uses the true dependence.

**Studentize, and use a block bootstrap.** Strategy returns here are time series, often autocorrelated. The paper shows that basic StepM over-rejects with such data, and that treating them as i.i.d. finds 34 funds instead of 7. #11 should implement only the studentized form, with a HAC standard error and a circular or stationary bootstrap.

**StepM answers a question that DSR and PBO don't.** DSR (`docs/literature/deflated-sharpe-ratio.md`) asks whether the best Sharpe ratio beats luck. PBO (`docs/literature/probability-of-backtest-overfitting.md`) asks whether the selection holds out of sample. StepM names which strategies beat the benchmark, with the FWE controlled. That is the question of a verdict (#12) on several candidates at once.

**The benchmark must be explicit.** The paper's θ_s is always against a benchmark, fixed or random. RQ1 (#5) names buy-and-hold and 1/N as benchmarks. Each strategy's registry entry should name its benchmark, so that the harness (#87) can test against it.

**The family must include every trial.** StepM's maximum runs over all S strategies. The trial ledger (#7) must store each trial's returns on a common index, as PBO also needs. With thousands of parameter sets, FWE control may reject nothing, and the authors' own k-FWE or FDP methods become the alternative.

**Survivorship applies here too.** The paper's sample drops funds that closed. A strategy universe built only from assets that still trade has the same bias. #85 (crypto delisting) covers one case of it.

**The paper's design is a ready test.** Table II's i.i.d. design is simple to rebuild: S = 40, T = 100, means 1 or 1.4, three correlation structures. #11 can check that its StepM reproduces the FWE near 10% and the rejection counts. RQ1's Phase 2 (#5) can then add designs with Sharpe ratios and fat tails, which the paper doesn't test.

**Questions for the maintainer.** Does the verdict (#12) control the FWE with StepM, or a weaker error rate, such as k-FWE or the FDR (#94)? And which benchmark does each market use: the risk-free rate, buy-and-hold or 1/N?
