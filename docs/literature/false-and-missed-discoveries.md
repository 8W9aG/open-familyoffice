# False (and Missed) Discoveries in Financial Economics

**Citation.** Campbell R. Harvey (Duke University and NBER) and Yan Liu (Purdue University). "False (and Missed) Discoveries in Financial Economics." *Journal of Finance* 75(5), 2020, [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951). Preprint: [arXiv:2006.04269](https://arxiv.org/abs/2006.04269), v1, 7 June 2020, stat.ME. The authors release no code. The data need licences: S&P Capital IQ's strategy returns, Yan and Zheng's 18,113 anomalies, which the authors received privately, and CRSP mutual funds. The paper states no funding.

**Status.** **Planned.** #11 can use the double bootstrap to choose a t-statistic cutoff for a target false discovery rate. It can also test which multiple-testing method suits the repo's own trials. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the arXiv v1 PDF, 61 pages, extracted with `pdftotext`. I read Sections I and II, the conclusion and the tables in the authors' own words. I didn't read the Appendix on Romano, Shaikh and Wolf (2008). The Internet Appendix isn't in the preprint. I saw the figures only as captions. I checked the text's numbers against its own tables.

## Summary

**Claim.** Multiple-testing methods control false discoveries but ignore missed ones. A double bootstrap estimates both error rates on the actual data, for any cutoff or method. The right t-statistic cutoff depends on the data and on the share of true strategies. A common test of fund skill also has little power.

**Method.**

- **The plug-in p₀.** Assume a share p₀ of the N strategies is true. Bootstrap the time periods and rank the strategies by t-statistic. The top p₀N keep their bootstrapped means, and the method sets the others' means to zero. In that panel, the user knows which strategies are true.
- **The second bootstrap.** Resample that panel's time periods J times, and apply a cutoff or a method to each sample. Count false positives, false negatives, true positives and true negatives.
- **The error rates.** Type I is the realised false discovery rate, FP/(FP + TP). Type II is the false omission rate, FN/(FN + TN). The odds ratio is FP/FN. The method averages each over I = 100 first-stage and J = 1,000 second-stage samples.
- **The data.** 484 US equity long/short strategies from Capital IQ, 1985 to 2014. The 18,113 anomalies of Yan and Zheng (2017), as four-factor alphas. 3,030 US mutual funds, 1984 to 2006, as four-factor alphas.
- **The methods compared.** Fixed cutoffs, Benjamini–Hochberg (BH), Benjamini–Yekutieli (BY), Storey with θ = 0.4, 0.6 and 0.8, and Romano–Shaikh–Wolf (2008). For funds, the Fama–French (2010) bootstrap test of zero alpha for all funds.
- **A simulation check.** On the Capital IQ panel, 10% of strategies get a known mean from a Gamma distribution, and the rest are zero. That is 400 populations, each perturbed 100 times. The authors then compare their estimated FDR with the true one.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Capital IQ, 484 strategies | share with t > 2.0 | 22.1% (107 of 484) |
| 18,113 anomalies | share with t > 2.0 | 5.5% (989 of 18,113) |
| p₀ = 0 | t cutoff for a 5% FDR: Capital IQ, anomalies | 3.2 and 4.9 |
| Capital IQ, p₀ = 10% | t cutoff for a 5% FDR, and share that survives | 2.4 and 18% |
| The same | t cutoff for an odds ratio of 1/5, and share that survives | 2.6 and 15% |
| Capital IQ, p₀ = 20%, α = 10% (Table II) | Type II rate: BH and the authors' cutoff | 3.5% and 2.9% |
| Anomalies, FDR at 10% | strategies found true | about 0.1%, or 18 |
| Table IV: Yan and Zheng's method, p₀ = 0.5% | probability that it calls the top 10% true | 0.15 |
| Mutual funds, p₀ = 2%, average alpha 10.66% a year, t = 3.30 | Type II rate of the best Fama–French statistic at 5% | 86.9% |
| Mutual funds, p₀ = 5% | the same | 33.6% |
| Table V: BH at 5%, µ₀ = 5% | true FDR, and the authors' estimate at p₀ = 10% | 0.0472 and 0.0459 |

## Where the claims go beyond the evidence

**p₀ is a free input.** Every cutoff depends on the share of true strategies, which no one knows. The authors give guidelines, such as the share with t > 2.0, but no estimator. A user who picks p₀ after seeing the cutoffs it gives has a new forking path.

**The "true" strategies are the lucky ones.** The first bootstrap marks the top p₀N as true and gives them their in-sample means. Some of those are zero-mean strategies with lucky draws, so the planted effects run too high. The authors state this, and use no shrinkage. They warn against a small p₀ with a low signal-to-noise ratio, which is the repo's likely case.

**The bootstrap ignores serial dependence.** The paper resamples single time periods, which keeps the cross-section but breaks autocorrelation and volatility clustering. It never mentions a block bootstrap. Monthly long/short returns may tolerate this, but hourly returns won't.

**The simulation checks only one data set and one rate.** The validation runs on Capital IQ only, because each run takes a day on one core. It reports the FDR but not the Type II rate, which is the paper's subject. The anomaly and fund results have no such check.

**Capital IQ is a selected sample.** The database holds strategies that worked in the past, so its 22.1% share with t > 2.0 reflects publication bias. The authors state this and don't adjust for it.

**Inconsistencies in the text.**

- For p₀ = 20% and α = 10%, the text says the Storey tests give a Type I rate "too high, at 10%". Table II gives 11.7%, 12.3% and 14.2%.
- The text defines the false positive rate over the zero-mean strategies. Two paragraphs later it says the same denominator is "the total number of true strategies".
- Figure 1 labels the Capital IQ share 22.2%, and the text gives 22.1%. 107/484 is 22.1%.
- Table IV's caption reads "10,000 (= 100 × 1, 00)".

**Credit.** The authors state the bias of their first stage, the publication bias in Capital IQ, and the limits of a small p₀. They also give a simulation design that a user can rerun on their own data. Footnote 24 says that Harvey, Liu and Zhu's t > 3.0 was never meant as a universal rule.

## Use in this repo

**Don't hard-code a t-statistic cutoff.** The right cutoff was 2.4 for Capital IQ at p₀ = 10%, and 4.9 for the anomalies at p₀ = 0. Neither 2.0 nor 3.0 was right for either data set. #11 should compute its cutoff from the repo's own trials, not copy one.

**Test the method on the repo's data before trusting it.** BH held its FDR on Capital IQ and failed on the anomalies, although the anomalies were less correlated. The repo can run the paper's simulation on its own ledger. Plant known means in a share of trials, and check which method keeps its stated FDR. That is the same idea as the planted look-ahead oracle in Gençay's review (`llm-strategy-honest-evaluation.md`).

**Report power, not only the false discovery rate.** A verdict that only controls false positives can reject every real strategy, as the Fama–French test did 86.9% of the time at p₀ = 2%. #11 and the verdict (#12) should say how likely the test was to find a strategy of the claimed size.

**It needs the whole panel of trial returns.** Like SPA (`reality-check-and-spa.md`) and PBO, the double bootstrap needs every trial's return series on common dates. #7's ledger must keep them.

**The repo's case is small and noisy.** The paper works with hundreds or thousands of strategies. The repo will have tens of trials per idea, with low signal-to-noise. The authors warn that their method is least reliable there. Romano–Wolf (`stepwise-multiple-testing.md`) and DSR may suit small N better. The repo can check that with the same simulation.

**Resample in blocks.** For hourly or daily returns, the second bootstrap should use blocks, as SPA does. That is a change from the paper, and the simulation check should cover it.

**Nothing on paper trading.** The paper uses only historical data, and gives no advice on forward tests or how long to run them.

**A question for the maintainer.** What ratio of false discoveries to misses should the repo accept? The paper's odds ratio turns that cost into a cutoff. An investor who thinks a false strategy costs five times a missed one sets the ratio to 1/5.
