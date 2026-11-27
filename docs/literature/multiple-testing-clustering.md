# A Data Science Solution to the Multiple-Testing Crisis in Financial Research

**Citation.** Marcos López de Prado (AQR Capital Management, and Cornell University). "A Data Science Solution to the Multiple-Testing Crisis in Financial Research." *The Journal of Financial Data Science* 1(1), Winter 2019, pp. 99–110, published 23 January 2019. [doi.org/10.3905/jfds.2019.1.099](https://doi.org/10.3905/jfds.2019.1.099). No code for the method, which rests on López de Prado & Lewis's ONC algorithm ([SSRN 3167017](https://ssrn.com/abstract=3167017)). The data are the backtests of a strategy that, the paper says, corresponds to "an actual investment mandate", and they aren't public. The author worked at AQR, which hosts the PDF and whose disclaimer the article carries.

**Status.** **Planned.** #89 estimates the effective number of trials for DSR and names this paper's clustering as its second method. #7's trial ledger supplies the trials. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the journal PDF that AQR links from the article's page ([aqr.com](https://www.aqr.com/insights/research/journal-article/a-data-science-solution-to-the-multiple-testing-crisis-in-financial-research)), 14 pages. Each page carries the publisher's "not for distribution" mark, so the repo links to it and doesn't copy it. I extracted the text with `pdftotext` and read all of it. The exhibits use an encoded font, so I read Exhibits 1 and 6 as page images. I saw Exhibits 2 to 5 and 7 only through their captions and the text. I recomputed every column of Exhibit 6.

## Summary

**Claim.** Researchers should report every trial behind a result. Clustering the trials by their return correlations gives the effective number of independent trials. The deflated Sharpe ratio (DSR) then corrects the chosen strategy for selection bias under multiple testing (SBuMT).

**Method.**

- **The trials.** 6,385 backtests of a market-neutral strategy in U.S. investment-grade corporate bonds, 2010 to 2018, net of costs. The paper says its research platform logged every backtest, and that no one could delete one.
- **Clustering.** The ONC algorithm clusters the correlation matrix of the trials' returns for k = 2 to 6,385. A quality score qₖ picks the number of clusters. It peaks at k = 4.
- **One series per cluster.** Each cluster's returns are a minimum-variance portfolio of its trials, so one volatile trial can't dominate the series.
- **Deflation.** The expected maximum Sharpe ratio under the null comes from the "false strategy theorem". It uses K = 4 and the variance of the four cluster Sharpe ratios. DSR is then the probability that the true Sharpe ratio is above zero, for each cluster.
- **Robustness.** The same table for k = 2, 3 and 5 to 10.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| The chosen strategy, 2010–2018 (Exhibit 1) | annualised Sharpe ratio, annual return | 2.00, 9.35% |
| The iBoxx IG index, the same period | annualised Sharpe ratio, annual return | 0.99, 4.90% |
| ONC on 6,385 trials | number of clusters with the highest quality | 4 |
| k = 4: trials in clusters 0 to 3 (Exhibit 6) | count | 3,265, 1,843, 930, 347 |
| Cluster 2, which holds the chosen strategy | daily SR, annualised SR | 0.1255, 2.0275 |
| All four clusters | standard deviation of the cluster SRs | 0.0256 |
| All four clusters | expected maximum SR (daily) | 0.0270 |
| Clusters 0 to 3 | DSR | 0.9993, 0.9985, 1.0000, 0.9558 |
| k = 2 to 10 | "the lowest DSR" | 0.9995 at k = 10 |

My recomputation agrees with Exhibit 6. The standard deviation of the four cluster SRs, with n − 1 in the divisor, is 0.0256. The false strategy theorem with K = 4 gives 0.0269 to 0.0270. DSR from Eq. (8) of the 2014 paper gives 0.9993, 0.9985, 1.0000 and 0.9557.

## Where the claims go beyond the evidence

**The deflation ignores the search inside a cluster.** Cluster 2 holds 930 trials, and the paper chose one of them. DSR here deflates for picking one of 4 clusters, not one of 930 correlated variants. Highly correlated trials still differ, and choosing the best of 930 still inflates its Sharpe ratio. The paper doesn't measure how much.

**The tested series is not the chosen strategy.** DSR is computed on the cluster's minimum-variance portfolio of 930 trials, not on the strategy in Exhibit 1. The two Sharpe ratios are close (2.0275 against 2.00), but the paper doesn't show that the strategy itself passes.

**K = 4 makes DSR nearly trivial.** With four clusters, the expected maximum SR is small (0.027 a day), and any strong cluster passes. The variance of the cluster SRs comes from only four numbers.

**One case, with no ground truth.** The paper applies the method to one strategy, from the author's own firm, with data that aren't public. It shows no simulation in which the true number of independent strategies is known. The ONC paper may hold that evidence, but this one doesn't.

**The trial log depends on trust.** The claims that the set of trials is "complete" and "untainted" rest on the firm's research platform. A reader can't check them.

**Credit.** The paper discloses the number of trials, which most papers don't. It reports results for every k from 2 to 10, so a reader can see that the conclusion doesn't depend on k = 4. It states that a low chance of a false positive is not a promise of profit.

## Use in this repo

**#89 has its test values.** Exhibit 6 recomputes from its own inputs. #89 can test the false-strategy expected maximum and DSR on those numbers. They are K = 4, a standard deviation of 0.0256, and each cluster's SR, skew, kurtosis and T.

**Cluster, and count inside the cluster too.** #89 should report the number of clusters and the number of trials in the chosen cluster. DSR with K clusters answers "which family?". The trials inside the family still need their own correction, such as the Eq. 9 interpolation of the DSR review (`docs/literature/deflated-sharpe-ratio.md`) applied within the cluster.

**Test the strategy, not only its cluster.** The harness (#87) should compute DSR on the chosen strategy's own returns. A cluster portfolio can serve as a check beside it.

**The ledger is the precondition.** The method needs every trial's returns on one index. #7 records them automatically, including agents' reruns, which matches the paper's "research surveillance" rule. The repo can do what the paper only asserts: publish the full ledger, so a reader can check it.

**Calibrate before trusting it.** RQ1's Phase 2 (#5) can test ONC on synthetic families with a known number of independent strategies, as #89 already plans.

**A question for the maintainer.** Should the verdict (#12) deflate a strategy for the clusters, for the trials inside its cluster, or for both?
