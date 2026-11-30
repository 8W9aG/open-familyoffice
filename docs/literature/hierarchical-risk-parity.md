# Building Diversified Portfolios that Outperform Out of Sample (Hierarchical Risk Parity)

**Citation.**

- **The paper:** Marcos López de Prado (Guggenheim Partners, and Lawrence Berkeley National Laboratory). "Building Diversified Portfolios that Outperform Out-of-Sample". *The Journal of Portfolio Management* 42(4), 2016, pp. 59–69. [doi:10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059). Read as SSRN working paper 2708678, first version 25 December 2015, this version 23 May 2016: [ssrn.com/abstract=2708678](https://ssrn.com/abstract=2708678). The paper gives Python code in its appendix. No funding is stated, and the views are "strictly those of the authors".
- **The extension:** Thomas Raffinot (Silex-IP, Paris). "Hierarchical Clustering-Based Asset Allocation". *The Journal of Portfolio Management* 44(2), pp. 89–99. The article's header reads "JPM 2017", but it carries [doi:10.3905/jpm.2018.44.2.089](https://doi.org/10.3905/jpm.2018.44.2.089) and the "Multi-Asset Special Issue 2018" running head.
- **A mismatch with the issue:** the issue names this article as HERC. It is HCAA, which weights equally within and across clusters. HERC is, from memory, Raffinot's later paper on hierarchical equal risk contribution, which this page didn't read.

**Status.** **Planned.** #614 builds the first three portfolios of strategies, and lists HRP as its correlation-aware candidate. #873 reviews the independent out-of-sample tests that these two papers lack.

**Read.** Read on 2026-11-30 from two PDFs that the maintainer attached to the issue. They are the SSRN working paper (31 pages) and the published HCAA article (12 pages). I read both in full in their own text. Raffinot's results tables (Exhibits 2–4) are images, so I use only the numbers his text states. I didn't run the paper's code.

## Summary

**Claim.** Quadratic optimisers such as Markowitz's critical line algorithm (CLA) invert the covariance matrix, which amplifies estimation errors. Hierarchical risk parity (HRP) uses the covariance matrix's information without inverting it. It gives lower out-of-sample variance than CLA's minimum-variance portfolio and than inverse-variance weights. Raffinot's HCAA, a hierarchical method with equal weights, gives better risk-adjusted returns than risk-based portfolios on real data.

**Method.**

- **HRP's three stages:**
  - **Tree clustering:** a distance $d_{ij} = \sqrt{\tfrac{1}{2}(1 - \rho_{ij})}$ from the correlations, then single-linkage clustering on the Euclidean distances between the columns of that matrix.
  - **Quasi-diagonalisation:** the covariance matrix reordered so similar assets sit together.
  - **Recursive bisection:** the ordered list is split in two again and again. Each split's weight goes to its halves in inverse proportion to the variance of each half's inverse-variance portfolio.
- **HRP's test:** a Monte Carlo of 10 Gaussian series, 520 observations each, with random shocks and a random correlation structure. Weights come from the last 260 observations, rebalanced every 22, and each of HRP, CLA and inverse-variance weights (IVP) is scored by its out-of-sample variance. 10,000 runs.
- **HCAA:** hierarchical clustering with single, complete or average linkage, Ward's method, or the directed bubble hierarchical tree (DBHT). The number of clusters comes from the gap index. Capital is split equally across clusters, then equally within each.
- **HCAA's test:** three datasets:
  - 10 S&P sector portfolios, 1995–2016.
  - a multi-asset set, 1989–2016.
  - individual stocks from the current S&P 500, 1996–2016.

  Weights come from a 252-day window and are rebalanced daily. The comparison set is equal weight, minimum variance, the most diversified portfolio, equal risk contribution and inverse volatility. The tests are the adjusted Sharpe ratio, the certainty-equivalent return and Hansen's model confidence set, with no transaction costs.

**Findings, as the sources report them.**

| Result | Setting | Number |
| --- | --- | --- |
| Out-of-sample variance, CLA / IVP / HRP | Monte Carlo, 10 assets, 10,000 runs | 0.1157 / 0.0928 / 0.0671 |
| CLA's variance over HRP's | The same | "72.47% greater" |
| IVP's variance over HRP's | The same | "38.24% greater" |
| HRP's gain in Sharpe ratio over CLA | The same, as variance | "about 31.3%" |
| Weight in the top 5 holdings, CLA / HRP | One simulated example | 92.66% / 62.57% |
| Best models, S&P sectors | HCAA, model confidence set | DBHT alone in the 70% set, for both measures |
| Best models, multi-asset | The same | Inverse volatility for the adjusted Sharpe ratio, but with a certainty-equivalent return of 0.951 |
| Best models, individual stocks | The same | DBHT for the adjusted Sharpe ratio, average linkage for the certainty-equivalent return |
| Turnover each rebalance | S&P sectors | 3.45% for DBHT, 0.817% for complete linkage |

## Where the claims go beyond the evidence

**HRP's evidence is a simulation.** López de Prado tests HRP only on simulated Gaussian returns with planted shocks, not on real returns. He says this avoids picking "a particular historical dataset". But the simulation's own choices, its shocks and its correlation structure, set how far HRP wins. He also says HRP's lead grows "when … rebalancing costs are taken into account", but the paper shows no run with costs.

**The benchmark is weak.** CLA is unconstrained minimum variance from a year of data, the method most hurt by estimation error. The paper doesn't compare HRP with shrunk minimum variance (Ledoit–Wolf) or with 1/N on the same runs.

**HCAA doesn't test HRP.** Raffinot compares hierarchical methods with risk-based ones, but HRP isn't among his models. His individual-stock universe is "the current S&P 500", which "does not incorporate information on delistings". It has no transaction costs, and it rebalances daily, which he says is not "a real investment strategy". DBHT, the best on two datasets, also has the highest turnover.

**Inconsistent dates.** The text dates the sector data from January 1995, but Exhibit 2's title says January 1996. Exhibit 3's title names "S&P 500 Sectors" for the multi-asset data.

**Many variants, one sample each.** Five linkages and two allocation rules make many trials, each scored on one history.

**Credit.** López de Prado publishes complete code and argues where CLA's instability comes from. Raffinot reports turnover and uses a model confidence set against data snooping. He also says plainly where risk-based portfolios win and why the multi-asset result is misleading.

## Use in this repo

**HRP against the pool's baseline.** #614 measures each portfolio against 1/N and inverse volatility (`benchmarks.inverse_volatility`, the pool's weights in `docs/soundness.md`). In the HRP paper's Monte Carlo, inverse-variance weights had 38% more out-of-sample variance than HRP. But that is one simulation, against IVP on a diagonal covariance. The independent tests that #873 reviews are what #614 needs before it prefers HRP.

**Ten strategies is a small tree.** The pool starts with about 10 strategies (#425). With 10 assets, the tree has nine splits, and HRP differs from IVP only where strategies correlate. `nested-clustered-optimization.md` reached the same view for NCO: with so few assets, clustering changes little. HRP needs no inversion, so a small or singular covariance is no obstacle. That still makes it the simpler clustered candidate, as that page says.

**The choices are trials (#7).** Four choices each change the weights: the distance, the linkage, the estimation window and the rebalance frequency. HRP uses single linkage and 260 days, and HCAA tries several linkages and 252 days. #614 records each as a parameter of the portfolio spec (#612), and each run as a trial in the portfolio's family.

**No look-ahead in the fit.** Each rebalance must cluster on its own trailing window only. Both papers do so. #614's specs already fit weights on a trailing window at each rebalance.

**Constraints and caps.** HCAA's equal split across at least two clusters caps each weight at 50%. `jagannathan-ma-constraints.md` suggests a cap of two to three times the equal weight for the pool, a separate choice. HRP's bisection keeps weights long-only and fully invested, which that review also recommends.

**Costs.** Neither paper charges costs. `implementation-risk-backtesting.md` finds that results diverge most with turnover, and DBHT's turnover was the highest of Raffinot's methods. #614 should report each portfolio's turnover and cost intensity next to its result.

**For the maintainer.** None. The papers suggest no change to the decision rule.
