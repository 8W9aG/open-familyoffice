# Maximizing the Out-of-Sample Sharpe Ratio

**Citation.** Nathan Lassance (LFIN/LIDAM, UCLouvain, Belgium). *Maximizing the Out-of-Sample Sharpe Ratio*. *Operations Research*, published online on 1 September 2026. [doi.org/10.1287/opre.2025.2500](https://doi.org/10.1287/opre.2025.2500). Crossref gives no volume or issue yet. The open copy is the [accepted manuscript](https://hdl.handle.net/2078.5/279462) of 10 August 2026, in UCLouvain's repository. The F.R.S.-FNRS funded the work (grant J.0135.25). The paper says that the publisher's site has its code and data.

**Status.** **Not applicable.** The paper's rules put weight on estimated mean returns. The portfolios here don't, by the guard rails of #3481. The paper's formula for the loss from estimation is still useful, and this page applies it to our pools.

**Read.** Read on 2026-12-20 from the text layer of the accepted manuscript: 36 pages, and a 23-page electronic companion. I read all the sections, the tables and the proofs in the paper's own words. I didn't check the proofs. I didn't see the figures, the published version or the code, because the publisher's page refused the request. The same repository holds a [discussion paper](https://hdl.handle.net/2078.5/107256) of December 2021 with the same title. Its samples, costs and results differ, so no number below comes from it.

## Summary

**Claim.** The expected out-of-sample Sharpe ratio of a portfolio on the sample mean-variance frontier has an exact formula. The formula gives the best place on that frontier when the means and covariances are estimates. Rules built on it generally beat minimum variance and 1/N.

**Method.**

- **The setting.** $N$ assets have mean excess returns $\mu$ and covariance $\Sigma$. The investor estimates both from $T$ past periods. Most results assume i.i.d. normal returns.
- **With cash.** The rule holds the sample tangency portfolio, the sample global minimum-variance (GMV) portfolio and cash. The rule that maximises expected utility then almost maximises the expected Sharpe ratio too.
- **Fully invested.** The weights sum to one, so the two aims differ. The portfolio is GMV moved part of the way toward the sample tangency portfolio.
- **The version with a penalty.** It subtracts $\lambda = 2$ standard deviations of the out-of-sample Sharpe ratio. This moves the portfolio back toward GMV.
- **The data.** Four sets of US stock portfolios from Kenneth French's library, monthly from July 1963 to May 2025. They are 10 by momentum, 25 by size and book-to-market, 25 by profitability and investment, and 30 industries.
- **The tests.** The windows are 120 and 240 months, rebalanced monthly. Costs are 10 basis points. A block bootstrap tests each rule against GMV.

With a known $\Sigma$, the best share of the tangency portfolio is

$$
\frac{\psi^2}{\psi^2 + (N-1)/T}, \qquad \psi^2 = \theta^2 - \theta_g^2 .
$$

Here $\theta$ is the highest true Sharpe ratio a period, and $\theta_g$ is that of GMV. More assets or fewer periods move the portfolio toward GMV.

**Findings, as the source reports them.** Each Sharpe ratio is annual, except in the first row.

| Result | Setting | Number |
| --- | --- | --- |
| Highest expected Sharpe ratio a month, when the true one is 0.3 | Known covariance, $T = 120$, and $N = 5$, 20, 50 | 0.262, 0.205, 0.176 |
| Best weight on GMV | $N = 20$, $T = 120$, covariance estimated | 0.739 |
| The same | Covariance known | 0.691 |
| The four rules' mean, before and after costs | Real data, shrunk covariance | 0.871, 0.829 |
| An equal mix of the four rules | The same, in the abstract | 0.891, 0.847 |
| GMV | The same | 0.760, 0.732 |
| MAXSER, a sparse-regression rule | The same | 0.802, 0.728 |
| Bootstrap version of the same aim | The same | 0.866, 0.819 |
| 1/N | Real data, all settings | 0.510, 0.507 |
| Rule with the penalty (approximate) against GMV | 30 industries, $T = 120$, mean of both covariances | 0.498 against 0.495 |
| The same, after costs | The same | 0.459 against 0.459 |

## Where the claims go beyond the evidence

I averaged the paper's tables to check its text. Most averages agree, such as those of the four rules, GMV, MAXSER and 1/N. These points don't.

**The abstract's main number doesn't follow from Table 4.** The abstract gives the equal mix 0.891 before costs and 0.847 after. The mix's eight entries in Table 4 average 0.877 and 0.835. The lead over GMV stays, at 0.117 and not 0.131. The lead over the bootstrap rule falls from 0.025 to 0.011.

**"All four" rules don't always beat GMV outside industries.** The text says that they do on three data sets, with and without costs. In Table 5, three of the four trail GMV after costs on the profitability and investment set, at $T = 120$. The gaps are small: 0.621 to 0.630 against 0.631.

**With limits on the weights, the lead goes.** The companion limits each weight to $1/N \pm 0.5$. Its text quotes only $T = 120$, where the mix has 0.725 and GMV 0.686. At $T = 240$, its Table EC.1 gives GMV 0.835 and the mix 0.813. Over both windows, each has 0.733 after costs.

**Table EC.2 looks like a copy.** It should use the sample covariance, and Table EC.1 the shrunk one. But 40 of their 44 rows are the same, and only the bootstrap rule's rows differ. The same rules differ between Tables 4 and 5.

**One kind of asset.** Each test uses diversified US stock portfolios. Three of the four sets sort stocks on traits already known to predict returns. The fourth, industries, is the neutral one. With the shrunk covariance and $T = 240$, GMV beats all the new rules there.

**A setting chosen on the test data.** The estimate of the tangency portfolio's risk aversion has a floor of 5. The author tried 3 and 5, and kept 5 because it did better on the real data.

**Normal returns.** The author says that the theory leaves out fat tails and serial dependence. A footnote says that a multivariate t gives similar results, with no table. The claim of robustness covers "moderate deviations" in monthly returns.

**Credit.** The paper tests against GMV and not only 1/N, reports turnover, and says that industries are the hard case.

## Use in this repo

**What each rule estimates (point 1).** Every new rule estimates the means, the covariances, $\psi^2$, GMV's variance and the tangency portfolio's risk aversion. Each is a formula, so nothing here is a judgement to make testable. A test would fix the window, the covariance estimator, $\lambda$ and the floor before the run. Each choice is a trial (#7).

**The loss at our sizes (point 2).** This table is this page's own, from the paper's equation (20) with no weight on GMV. It gives the expected annual Sharpe ratio of the sample tangency portfolio, on daily returns.

| Members | Years | True best 0.5 | True best 1.0 | True best 1.6 |
| --- | --- | --- | --- | --- |
| 3 | 10 | 0.34 | 0.90 | 1.54 |
| 3 | 30 | 0.43 | 0.97 | 1.58 |
| 8 | 10 | 0.24 | 0.75 | 1.41 |
| 8 | 30 | 0.35 | 0.90 | 1.53 |
| 14 | 10 | 0.19 | 0.65 | 1.29 |
| 14 | 30 | 0.29 | 0.83 | 1.48 |

- **The loss depends on calendar time.** With 8 members, 10 years and a true ratio of 1.0, daily returns give 0.75 and monthly returns 0.73.
- **The loss is large when the edge is small.** With 14 members, 10 years and a true ratio of 0.5, 62% of it goes.

**Should the eight-source pool estimate its means?** The data can't say. Its members' Sharpe ratios from 2016 run from 0.28 to 1.50 ([paper](../../papers/eight-sources-equal-risk/README.md), Table 3). Suppose 11 years of data and no correlation between the members:

- **Taken as true,** those ratios give equal risk 90% of the best Sharpe ratio. Estimated weights would keep 94%.
- **With the noise removed,** the order turns. A ratio over 11 years has an error of about 0.30, and that explains about 70% of the members' spread. Equal risk then gets 96%, and estimated weights 93%.

The members were also chosen for their records, so even the second case flatters estimated weights. Equal risk needs no means and costs little. This supports the guard rail of #3481.

**Sizes from the past only (#3668).** The paper has no result for inverse-volatility sizes. The pool's Sharpe ratio falls from 1.60 to 1.41 when its sizes use only the past. The paper's argument is about errors in means, so it doesn't explain that fall.

**Why minimum variance lost to equal thirds.** It wasn't noise in the covariance. With no weight on the tangency portfolio, equation (37) gives minimum variance $\sqrt{(T-N-1)/(T-2)}$ of its true Sharpe ratio. For the bond portfolio's 3 sleeves and 140 bars, that is 99%. The portfolio also shrinks its covariance and allows no short weights, so this is only a guide. It agrees with the [paper](../../papers/bonds-hourly-events-credit-minvar/README.md), which blames idle sleeves that get no weight and stale prices.

**Choosing the pool.** The paper weights a fixed set of assets. It says nothing about the choice of 10 members from 153 to 358 candidates in [strongest-or-offsetting](../analyses/strongest-or-offsetting.md). That loss is selection, which the DSR and the random pools measure. The formulas also need more periods than assets, and that study has as few as 156 weeks.

**Fat tails and rare trades (point 3).** The exact formula needs i.i.d. normal returns. I simulated 10 years of daily returns, with uncorrelated members of equal merit and a true ratio of 1.0. There were 1,000 runs for each case, each with a standard error of about 0.004.

| Members | Formula | Normal | Student t, 3 degrees of freedom | The same t, active on 5% of days |
| --- | --- | --- | --- | --- |
| 3 | 0.900 | 0.899 | 0.900 | 0.899 |
| 8 | 0.751 | 0.745 | 0.757 | 0.765 |
| 14 | 0.645 | 0.643 | 0.653 | 0.665 |

So fat tails and idle days alone barely move the loss over 10 years. The simulation has no autocorrelation, no change over time and no days when all members fall together. Our pools have the first: Lo's correction lowers the eight-source pool's monthly ratio from 1.39 to 0.93.

**The gain over 1/N after costs (point 4).** With the shrunk covariance, the mix has 0.835 after costs in Table 4, and 1/N has 0.507. The paper gives no test of that gap. GMV alone gets 0.732, so most of the gain needs no means. The assets are stock portfolios that move with one market. Our members are close to uncorrelated, so the covariance has less to offer.

**Beside the DSR (point 5).** I don't recommend it. The formula gives the expected Sharpe ratio of *mean-variance* weights, from a true Sharpe ratio that nobody knows. Our portfolios use equal weights, inverse volatility, HRP, shrunk minimum variance, a shared pool or a regime switch. For these, the formula has no answer, or an answer near 100%. A number beside the DSR would suggest a check that it doesn't make. The DSR deals with the larger risk, the choice among trials.

**What would change this.** If a portfolio ever weights its members by estimated means, its thesis should state this loss first. [Kan and Zhou](parameter-uncertainty-kan-zhou.md) give the same warning for utility, and [DeMiguel et al.](optimal-versus-naive-diversification.md) for 1/N. I opened no issue, because no open work needs the rule.

**For the maintainer.** None. The paper suggests no change to the decision rule.
