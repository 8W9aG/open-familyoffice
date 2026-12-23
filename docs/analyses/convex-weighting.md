# Portfolio weights that know the cost of a trade (#3784)

Run on 2026-12-22 by `scripts/convex_weighting_study.py`. The data is in `convex-weighting.jsonl`.

## In brief

- **Question:** does a convex optimiser on a shrunk covariance, with a charge for each trade, beat equal and inverse-volatility weights after costs?
- **Answer:** not reliably. It gains in Sharpe ratio on average, but the gain comes from a few portfolios. No t-statistic reaches 2.
- **What the charge does:** it cuts the turnover of minimum variance from 2.5 to 0.2 a year, with almost the same volatility and drawdown.
- **Decision:** the rule set before the run asked for t of 2 or more against three baselines. The optimiser did not meet it, so it is not a `weighting` of the registry. The solver stays in `open_familyoffice/sizing/convex.py` for studies.

## Method

The optimiser chooses the weights $w$ of a portfolio's strategies at each rebalance. It minimises

$$
\frac{\gamma}{2} w^\top \Sigma w - \mu^\top w + \frac{c}{h} \sum_i |w_i - w_i^{\text{held}}|,
$$

where the weights are 0 or more and sum to 1. $\Sigma$ is the Ledoit and Wolf (2004) covariance of the last 252 days. The risk aversion $\gamma$ is 5, the cost $c$ is 10 bp of the money moved, and $h$ spreads that cost over 21 days. The plan on the issue fixed these values before the first run.

| Rule | What it is |
| --- | --- |
| `equal` | the same weight for each strategy |
| `inverse_volatility`, `hrp`, `shrunk_min_variance` | the registry's weightings |
| `min_variance_buffer` | `shrunk_min_variance`, which trades only when a weight is more than 25% from its target |
| `min_variance_exact` | the optimiser with $\mu = 0$ and $c = 0$ |
| `min_variance_cost` | the optimiser with $\mu = 0$ |
| `min_variance_cost_cap` | the same, with each weight at most 1.5 times an equal share |
| `mean_variance_cost` | the optimiser with trailing means, shrunk as Jorion (1986) does |

- **The books:** the 73 portfolios of the registry with different sets of strategies. Each strategy's returns are net of its own costs, from the portfolio's committed record. The runs start in 1994 at the earliest and end in December 2026 at the latest.
- **Out of sample:** each rebalance reads only the days before it. Weights drift between rebalances.
- **Costs:** each rule pays 10 bp of the money that it moves between strategies.
- **The t-statistic:** many portfolios share strategies, so they are not independent. Each of nine market groups gives one mean, and the t-statistic is over those nine.

## Results

Daily rebalances, after costs of 10 bp. The first four numbers are the median portfolio's.

| Rule | Sharpe | Volatility | Drawdown | Turnover a year |
| --- | --- | --- | --- | --- |
| `equal` | 0.20 | 7.9% | 24.5% | 0.87 |
| `inverse_volatility` | 0.16 | 5.8% | 19.8% | 1.98 |
| `hrp` | 0.09 | 5.2% | 18.8% | 2.36 |
| `shrunk_min_variance` | 0.10 | 5.2% | 18.2% | 2.46 |
| `min_variance_buffer` | 0.13 | 5.3% | 18.3% | 1.91 |
| `min_variance_exact` | 0.10 | 5.2% | 18.2% | 2.52 |
| `min_variance_cost` | 0.19 | 5.5% | 18.7% | 0.18 |
| `min_variance_cost_cap` | 0.21 | 6.3% | 23.2% | 0.40 |
| `mean_variance_cost` | 0.18 | 9.1% | 30.8% | 1.83 |

The next table gives each rule's Sharpe ratio less a baseline's, portfolio by portfolio. Each cell has the mean over the market groups, its t-statistic, and the median portfolio.

| Rule | Over `equal` | Over `inverse_volatility` | Over `shrunk_min_variance` |
| --- | --- | --- | --- |
| `hrp` | −0.16 (t −1.6), −0.039 | +0.01 (t 0.1), −0.016 | −0.01 (t −0.6), +0.009 |
| `min_variance_buffer` | −0.11 (t −1.2), −0.046 | +0.06 (t 0.9), −0.003 | +0.04 (t 2.7), +0.013 |
| `min_variance_cost` | +0.37 (t 1.2), +0.021 | +0.54 (t 1.3), +0.026 | +0.52 (t 1.4), +0.080 |
| `min_variance_cost_cap` | +0.10 (t 1.1), +0.041 | +0.28 (t 1.5), +0.044 | +0.26 (t 1.7), +0.101 |
| `mean_variance_cost` | +0.60 (t 1.7), +0.049 | +0.77 (t 1.8), +0.100 | +0.75 (t 1.9), +0.129 |

- **The means mislead.** Two hourly portfolios with Sharpe ratios of −21.5 and −7.5 under equal weights give most of the mean gain. Any rule that leaves their worst member gains there. Without those two, the plain mean gain of `min_variance_cost` over `equal` is +0.03.
- **The charge helps minimum variance.** `min_variance_cost` beats `shrunk_min_variance` in 74% of the portfolios. The median gain is 0.08.
- **A buffer gives a smaller but steadier gain.** `min_variance_buffer` beats `shrunk_min_variance` in 84% of the portfolios. It is the only rule with a t-statistic above 2 against any baseline here. The registry has a `buffer` field already, though that one acts on each ticker's net weight.
- **Equal weights are hard to beat.** No registry weighting beats `equal` in the median portfolio. DeMiguel, Garlappi and Uppal (2009) found the same for estimated weights.
- **HRP is no better than minimum variance.** Their difference is 0.01.
- **The means add return and risk.** `mean_variance_cost` has the largest gains, and also the largest volatility and drawdown. Its t-statistics stay below 2.

**Sensitivity.** Against `equal`, the t-statistic of `min_variance_cost` is between 1.1 and 1.2 in every run. The runs rebalance daily or monthly, at costs of 5, 10 and 25 bp. They also try a charge of a quarter and of four times the main one.

**The registry's solver.** `shrunk_min_variance` can stop before the least variance when the strategies' volatilities are far apart. In 38 of the 73 portfolios, its variance is more than 1% above the least on some days. The mean Sharpe ratio changes by about −0.001. #3876 holds the fix.

## Limits

- **Hindsight in the books.** Someone chose each portfolio's strategies with their records in view. That raises every rule's Sharpe ratio, and can favour the rule that reads means.
- **A flat cost.** A real move costs the spread of the tickers that a strategy holds. A move into a strategy that is in bills costs nothing. So 10 bp is too high for idle strategies, and can be too low for others.
- **Nine groups are few.** The test can miss a gain that is real but small.
- **Not tried:** the OAS estimator, a factor-model covariance and short weights. A book can't sell a strategy short. So its gross and net exposure to its strategies are the same sum.

## References

- Beck, A., & Teboulle, M. (2009). A fast iterative shrinkage-thresholding algorithm for linear inverse problems. *SIAM Journal on Imaging Sciences*, 2(1), 183–202.
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). Optimal versus naive diversification. *Review of Financial Studies*, 22(5), 1915–1953.
- Jorion, P. (1986). Bayes-Stein estimation for portfolio analysis. *Journal of Financial and Quantitative Analysis*, 21(3), 279–292.
- Ledoit, O., & Wolf, M. (2004). Honey, I shrunk the sample covariance matrix. *Journal of Portfolio Management*, 30(4), 110–119.
