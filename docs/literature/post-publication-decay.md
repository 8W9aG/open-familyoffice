# Does Academic Research Destroy Stock Return Predictability?

**Citation.** R. David McLean (DePaul University) and Jeffrey Pontiff (Boston College). "Does Academic Research Destroy Stock Return Predictability?" *The Journal of Finance* 71(1), February 2016, pp. 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365). Submitted May 2013, final version May 2015, editor Kenneth Singleton. The Q Group, the Dauphine-Amundi Chair in Asset Management and SSHRC funded the work. Pontiff is an unpaid director of the Financial Research Association. The data come from CRSP and Compustat, which aren't free. An Internet Appendix lists the 97 predictors. No code is released.

**Status.** **Used.** `open_familyoffice/evaluation/out_of_sample.py` (#1342) splits a strategy's backtest at its source's sample end, or at its publication, as this paper splits its predictors. It warns when the edge after the date is gone, and the warning doesn't change the verdict. #32 (RQ5) asks how long a paper trade must run, and #12 sets the verdict. No verdict applies the paper's decay yet.

**Read.** Read on 2026-11-27. The journal is behind a paywall, and I found no author copy of the published text. I read the published PDF as gwern.net hosts it ([gwern.net](https://gwern.net/doc/economics/2016-mclean.pdf)), 28 pages. A subagent extracted the text with `pdftotext` and read all of it. It read Tables II to VII and Figures 1 and 2 as page images. I checked Table II on the image myself, and the ratios behind the 26%, 58% and 53%. Nobody read the Internet Appendix.

## Summary

**Claim.** Published predictors of the cross-section of stock returns earn 26% less out of sample and 58% less after publication. The authors read the 26% as an upper bound on data mining. They read the difference, 32%, as the effect of investors who trade on the publication.

**Method.**

- **The predictors.** 97 characteristics from 79 studies in peer-reviewed finance, accounting and economics journals, each significant at 5% in its original paper and built from public data.
- **The portfolios.** Long-short portfolios of the extreme quintiles, equal-weighted except for one predictor. The authors rebuild each predictor themselves, so the replications are approximate.
- **Three periods.** The original sample, the months after the sample but before publication, and the months after publication (the date on the journal's cover). On average, these spans are 323, 56 and 156 months.
- **The regression.** Monthly returns on a post-sample dummy and a post-publication dummy, with predictor fixed effects. Standard errors use feasible GLS with contemporaneous cross-correlation.
- **Other tests.** Interactions with in-sample return and t-statistic, a time trend and time fixed effects, and the costs of arbitrage (size, spreads, dollar volume, idiosyncratic risk, dividends). The paper also looks at trading volume and short interest, and at the correlation with other predictors.

**Findings, as the source reports them.** Returns in percent a month.

| Setting | Number | Value |
| --- | --- | --- |
| 97 predictors, in sample | mean return | 0.582 |
| The same, out of sample before publication | mean return | 0.402 |
| The same, after publication | mean return | 0.264 |
| Table II, all 97 | post-sample coefficient (SE) | −0.150 (0.077) |
| The same | post-publication coefficient (SE) | −0.337 (0.090) |
| The same | p-value, post-sample = post-publication | 0.024 |
| Table III, with time fixed effects | post-publication coefficient (SE) | −0.310 (0.122) |
| One SD more in-sample mean (0.395) | change in post-sample return | −0.21 |
| Post-publication years 3, 4, 5 | decay | 0.408, 0.433, 0.205 |
| Idiosyncratic risk, after publication | cost coefficient + interaction (p-value) | 2.017 (0.000) |
| 97 predictor portfolios | average pairwise correlation | 0.033 |
| After publication | correlation with other published predictors | rises (0.652 interaction) |

The 26% and 58% are the coefficients over the in-sample mean: 0.150 / 0.582 = 26% and 0.337 / 0.582 = 58%. With time fixed effects, 0.310 / 0.582 = 53%. The post-publication return stays above zero.

## Where the claims go beyond the evidence

**The 26% is barely significant.** Table II prints the post-sample coefficient as −0.150 with three stars (1%) and a standard error of 0.077. That gives t ≈ 1.95, so p ≈ 0.05. The 26% is a point estimate with a wide interval.

**The 32% has no error.** It is the difference of two point estimates. The paper calls it a "lower bound" in one place and an estimate in another. The only related test is post-sample against post-publication, p = 0.024.

**Publication is a proxy for when investors learn.** Working papers circulate years before publication: on average 44 months from sample end to SSRN. The authors note that volume and shorting rise before publication. So the split between "data mining" and "publication" is approximate, as they say.

**Equal weights favour small stocks.** The portfolios are equal-weighted. The Hou, Xue & Zhang review (`docs/literature/replicating-anomalies.md`) shows that value weights and NYSE breakpoints remove many anomalies outright. The decay here is measured on returns that small stocks inflate.

**Errors in the text.**

- Several stars don't match their standard errors, as for the post-sample coefficient above. In Table II, −0.532 (0.221) also has three stars, with t ≈ 2.4.
- The text gives a Table VII coefficient as −0.653, and the table as −0.674.
- Page 14 calls the post-publication interaction the post-sample one, and writes "−0.210 bp" for 21 basis points.
- Page 23 says that returns after publication are lower for stocks with more idiosyncratic risk. The table's sum (+2.017) says higher.
- The introduction says decay is larger for predictors built only from prices and volume. Table IV's interaction is not significant, as page 21 admits.

**Credit.** The authors control for a time trend, a post-1993 indicator and time fixed effects. They check that the original authors didn't choose sample ends to flatter their results. They state that replication is imperfect, and that theory doesn't say how fast decay should happen.

## Use in this repo

**Expect a strategy's edge to shrink.** Even a published, peer-reviewed predictor loses about a quarter of its return out of sample and over half after publication. The verdict (#12) should expect a backtest's return to fall in forward trading, and not treat a smaller forward return as a failure by itself.

**Larger backtests decay more.** The higher a predictor's in-sample return or t-statistic, the larger its decline. That is what a selection effect predicts, and it agrees with the haircut (`docs/literature/backtesting-haircut-sharpe.md`) and DSR reviews. The harness (#87) should shrink the strongest backtests the most.

**One year of forward trading may show nothing.** In the first year after the sample the decay is near zero. It is largest in years 3 and 4 after publication. RQ5 (#32) should not expect a short paper trade to reveal decay in a published signal.

**Decay is larger where trading is cheaper.** Predictors in large, liquid, low-risk stocks lose more. For the repo, an edge in a cheap, liquid market should get a larger expected decay than one in a costly market. The cost models (#9) decide which is which.

**Watch the correlation with known factors.** After publication, a predictor moves more with other published predictors. The harness can track a strategy's correlation with known factors over time, as a sign that its edge is now common.

**A question for the maintainer.** Take a strategy built on a published signal. Should the verdict (#12) apply a fixed decay to its backtest, such as the paper's 26% to 58%? The verdict would then compare the reduced return with the hurdle.
