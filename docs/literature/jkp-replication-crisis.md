# Is There a Replication Crisis in Finance?

**Citation.** Theis Ingerslev Jensen (Copenhagen Business School), Bryan T. Kelly (Yale School of Management and NBER) and Lasse Heje Pedersen (Copenhagen Business School and NYU). "Is There a Replication Crisis in Finance?". *The Journal of Finance* 78(5), 2465–2518, October 2023, online 9 June 2023. DOI [10.1111/jofi.13249](https://doi.org/10.1111/jofi.13249), CC BY 4.0. Earlier as [NBER Working Paper 28432](https://www.nber.org/papers/w28432), February 2021. The data are at [jkpfactors.com](https://jkpfactors.com/). The code is at [bkelly-lab/jkp-data](https://github.com/bkelly-lab/jkp-data), which replaces the unmaintained `ReplicationCrisis` repository. **A disclosure that bears on it:** AQR Capital Management invests in factors. The working paper notes that AQR "may or may not apply similar investment techniques". The authors argue that factors are real.

**Status.** **Planned.** The 13 themes are the families that the trial ledger (`trials.py`, #7) should count within. The empirical Bayes model is a candidate third view of a family's trials, beside the DSR and StepM. Whether the project may use the factor data is a question for the maintainer, below.

**Read.** Read on 2026-11-28 from the NBER working paper of February 2021, 54 pages with a text layer, in full and in its own text. Wiley refuses the fetcher, so I didn't read the journal version, and its numbers may differ. The online appendix, with the factor list and the estimated parameters, isn't in the working paper. I read the figures only through their captions and the numbers printed on them. I checked the worked numbers and reran a smaller version of the simulation in Figure 2, as described below.

## Summary

**Claim.** Most published equity factors replicate: inside the US sample, out of sample, and in 93 countries. The test is a hierarchical Bayesian model of alphas, which allows for multiple testing.

**Method.**

- **Factors.** 153 characteristics, from Hou, Xue and Zhang's list plus 15 others. In each country and month, stocks are sorted into terciles on breakpoints from stocks above the NYSE 20th percentile. Each tercile is weighted by market value capped at the NYSE 80th percentile. A factor is the top tercile less the bottom, held for one month.
- **Data.** CRSP for US returns from 1926, and Compustat for accounts and for other countries, mostly from 1986. Accounting data are lagged four months. A missing delisting return for poor performance is set to −30%.
- **Alpha.** Each factor's CAPM alpha against its region's market.
- **The model.** Each alpha is the sum of three parts: a theme part, a characteristic part shared across regions, and its own part. Each part has a normal prior with mean 0. The prior variances are estimated from the data (empirical Bayes). A factor "replicates" when its posterior probability of a negative alpha is below 2.5%.
- **Themes.** Ward clustering on the correlations of US factors' CAPM residuals, cut into 13 clusters that the authors chose from the dendrogram.
- **Baselines.** OLS t-tests, and Benjamini–Yekutieli (BY) correction, as Harvey, Liu and Zhu advise.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Hou, Xue and Zhang's universe of 452 factors | replication rate | 35% |
| This sample, raw returns | replication rate | 56.9% |
| The same, without factors the original paper found insignificant | replication rate | 64.7% |
| US, CAPM alpha, OLS (101 of 119) | replication rate | 84.9% |
| US, BY correction (t above 2.75) | replication rate | 77.3% |
| US, empirical Bayes, US data / global data | replication rate | 84.0% / 80.7% |
| World, empirical Bayes | replication rate | 84.9% |
| US mega, large, micro and nano stocks, empirical Bayes | replication rate | 77.3%, 81.5%, 81.5%, 71.4% |
| Themes | replicating at 75% or more | 10 of 13: not seasonality, leverage or size |
| Tangency portfolio of the 13 themes and the market | themes with significant weight | 10: not profitability, investment or size |
| US alphas, in the original sample against after it | monthly alpha | 0.45% against 0.31% |
| Out-of-sample alpha on in-sample alpha, before / after / both | slope | 0.43 / 0.25 / 0.30 |
| The same, Bayesian expectation with no data mining | slope | about 0.9 |
| World factors, empirical Bayes | Bayesian FDR / FWER | 0.12% / 11.96% |
| Factors that empirical Bayes finds and BY rejects, US, out of sample | monthly alpha | 0.42% (t = 4.2) |

## Where the claims go beyond the evidence

**No costs anywhere.** Every alpha is gross: a monthly rebalanced long-short tercile spread with no trading cost, no short-sale cost and no capacity. The paper calls the portfolios "tradable", but never charges a trade. `trading-costs-anomalies.md` shows how costs cut the anomalies that trade most.

**"Replicates" means a positive CAPM alpha, not a usable edge.** A false discovery is an alpha of the wrong sign. An alpha of 0.1% a month, which costs could take, counts as a success. The benchmark matters too: leverage fails on CAPM alpha, but is among the strongest themes once the others are controlled for.

**The out-of-sample evidence shows decay that the model doesn't explain.** Alphas fall by about a third after the original sample. The slope of out-of-sample on in-sample alphas is 0.25 to 0.43, against the 0.9 that the Bayesian model expects without data mining. The authors say so: the highest in-sample alphas "may either be data-mined or arbitraged down".

**The themes come from the same data.** The clusters are fitted to the full-sample US residuals, and the authors chose 13 from the dendrogram. The model's prior is built on those themes, so the structure that shrinks the alphas was chosen after seeing them.

**Small inconsistencies.** Figure 7's caption defines Panel B's out-of-sample period as "before the in-sample period", the same words as Panel A's. The text says it is the period after. Footnote 37 uses τc = 0.38%, and footnote 38 and Figure 9 use 0.37%. Both give a slope of 0.90.

**Credit.** The paper tests its prior against Harvey, Liu and Zhu's scenarios of unpublished factors, and the rate stays high (Figure 9). It reports the decay and the low slope against its own model. It publishes the data, the code and the documentation.

## Use in this repo

**My checks.** The worked numbers agree. Footnote 37's slope is 0.903. A Sharpe ratio of 0.5 a year needs 15.4 years for t = 1.96, and 30.9 for t = 2.78. Section 3.2's example gives posterior volatilities of 2.24% and 1.83%. I also reran Figure 2 on its stated design, with 130 factors in 13 clusters, 68 years, 10% volatility and correlations of 0.55 and 0.03. BY kept false discoveries near 0 but found 15% of true positives at τc = 0.2%. Empirical Bayes found 44% at a false discovery rate of 0.4%, and OLS 38% at 0.9%. The paper's claim holds in my run: empirical Bayes controls false discoveries about as well as BY, with the power of OLS or more.

**Against `replicating-anomalies.md`: both are right about different questions.** Hou, Xue and Zhang count each holding period as a factor, use pure value weights and raw returns, and apply BY. This paper changes each of those, and the rate moves from 35% to 85%. So a published factor is neither false nor proven. It is a prior with a positive mean that shrinks out of sample. Both papers support what the repo already does. A strategy built on a published signal must pass the harness (#87) on its own backtest, after costs.

**Expect a third of the alpha to go.** The fall from 0.45% to 0.31% a month agrees with `post-publication-decay.md`'s 26% to 58%. A backtest of a published factor that keeps its full in-sample return out of sample is suspect, not reassuring.

**Themes as trial families.** `trials.py` counts trials within a family, by default the strategy's id. A theme fits better: ten valuation ratios are ten trials of one idea, with within-theme correlations above 0.5 in 10 of the 13 clusters. The DSR should still count every variant inside the theme, as `multiple-testing-clustering.md` says. `independence.py` warns that the effective-number estimates count common factors, not bets.

**Which themes the repo's data can build.** Yahoo Finance's prices can build four themes: momentum, low risk, seasonality and skewness. Yahoo drops delisted stocks (`survivorship: biased`), and the paper's −30% delisting return can't be applied without a delisting record. SEC EDGAR's delisting forms could supply those dates. Size needs shares outstanding. Eight themes need financial statements with their filing dates. They are value, profitability, investment, accruals, debt issuance, quality, profit growth and leverage. The registry has none yet: `sec-edgar` reads corporate events, not XBRL financial data. The French library (#330) gives market, size, value, profitability, investment and momentum factors for the US only, as benchmarks, not as a universe to trade.

**Empirical Bayes beside the DSR and StepM.** The DSR asks whether the best of N trials beats luck. StepM asks which strategies beat the benchmark, with the family-wise error controlled. Empirical Bayes shrinks every trial toward its family and toward zero, and gives each a posterior mean and a Bayesian false discovery rate. It could rank a family's trials from the ledger's return matrix (`Ledger.matrix`), with the prior fitted across families. It needs several families with long histories, and it judges the sign of alpha, not alpha after costs. It would be a third view in the report, not a change to the decision rule.

**A question for the maintainer.** The factor returns at jkpfactors.com are free to download, monthly and daily, through December 2025. They are licensed CC BY-NC 4.0, so non-commercial use only. Would the project register them as a dataset with `publish: derived`, as it does the French library? They could serve as a benchmark, a factor model for alpha, and a check on the repo's own factor builds.
