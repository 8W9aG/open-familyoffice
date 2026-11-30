# On the Sensitivity of Mean-Variance-Efficient Portfolios to Changes in Asset Means

**Citation.** Michael J. Best (University of Waterloo) and Robert R. Grauer (Simon Fraser University). "On the Sensitivity of Mean-Variance-Efficient Portfolios to Changes in Asset Means: Some Analytical and Computational Results". *The Review of Financial Studies* 4(2), 1991, pp. 315–342. It supersedes the authors' "Should Investors Hold Well-Diversified Portfolios?". Funded by the Natural Science and Engineering Research Council of Canada. No code or data release. Its data is CRSP monthly returns.

**Status.** **Used.** It gives the size of the effect behind the pool's choice to use no estimated means (`docs/soundness.md`, *Why inverse volatility*). #614 should hold any rule that uses estimated means to these sizes.

**Read.** Read on 2026-11-30 from the PDF that the maintainer attached to the issue: 28 scanned pages with no text layer. I read every page as an image, including the derivations, Tables 1–7, Figures 1–3 and the footnotes.

## Summary

**Claim.** The weights of a mean-variance-efficient portfolio are extremely sensitive to changes in the asset means, but its expected return and risk are not. With only the budget constraint, the weights, mean and variance can all swing widely. With no short sales, "a surprisingly small increase in the mean of just one asset drives half the securities from the portfolio". Yet the portfolio's return and standard deviation barely move.

**Method.**

- **Analysis:** the mean-variance problem as parametric quadratic programming, with risk tolerance $T$. A change in the means, $\mu + t\mathbf{q}$, moves the weights linearly in $t$. With only the budget constraint, the rate of change is $T[\Sigma^{-1}\mathbf{q} - \Sigma^{-1}\iota\,(\mathbf{q}'\Sigma^{-1}\iota)/c]$, which depends on $\Sigma^{-1}$ but not on the means. Upper bounds on the changes grow with the ratio of the covariance matrix's largest to smallest eigenvalue.
- **Data:** the 958 firms on CRSP with no missing monthly returns from January 1976 to December 1985 (120 months). Random samples of 10, 20, 50 and 100 stocks, each a universe.
- **The experiment:** estimate each universe's covariance matrix from its history. Set the means so that equal weights are efficient, with a zero-beta rate and an excess return of 0.75% a month each. Then raise one asset's mean at a time, with weights kept non-negative. Record the elasticities of the weights and of the portfolio's mean, standard deviation and certainty equivalent. Record also how large a rise drives one to half the assets out.
- **Robustness:** with and without a riskless asset, and with covariances of three kinds. The kinds are uncorrelated, a random sample correlated about 0.25, and 20 beta-ranked portfolios correlated about 0.85.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Rate of change of asset 1's weight, per unit rise in its mean | 10 assets, first interval (Table 2) | 228 |
| Rate of change of asset 4's weight | The same | −131 |
| Rise in asset 1's mean that drives 5 of 10 assets out | 10 assets, no short sales (Table 3) | 49.34% |
| The portfolio's change in mean / in variance | The same | 12.79% / −12.73% |
| The same, without non-negativity | The same shift, short sales allowed | 42.83% / 72.05%, weights from −0.59 to 1.31 |
| Rise in one mean that drives 1 / 5 of 10 assets out, on average | 10 assets (Table 5) | 22.70% / 77.68% |
| Weight in the two largest holdings after 5 are out | The same | 0.71 and 0.12 |
| Rise that drives 50 of 100 assets out, on average | 100 assets (Table 5) | 11.60%, for example 18% to 20.1% a year |
| The portfolio's change in mean / standard deviation | The same | 2.14% / 1.52% |
| Average absolute elasticity of the weights | 10 / 20 / 50 / 100 assets (Table 4) | 5.69 / 7.27 / 20.00 / 218.00 |
| Average elasticity of the portfolio's mean | The same | 0.127 / 0.066 / 0.028 / 0.015 |
| Average absolute elasticity of the weights | Uncorrelated / sample, about 0.25 / beta portfolios, about 0.85 | 0.44 / 7.27 / 105.22 |
| Rise in one mean that drives half the assets out | The same three | 673% / 58% / 2.6% |
| Bound on the change in weights, $\lVert x - x^* \rVert \le tT \times$ | 10 / 100 assets | 72,000 / $2.7 \times 10^8$ |

## Where the claims go beyond the evidence

**The means are made, not estimated.** The experiment sets the means so that equal weights are efficient, a CAPM-like start. It then perturbs one mean at a time. That isolates sensitivity, but it is not the error of means estimated from data. The authors keep estimation risk out on purpose (their note 17), because adding it would make the starting portfolio no longer long-only.

**One decade of one market.** The data is ten years of US stocks that survived the whole period. The covariances are estimated once, in sample.

**Weights, not performance.** The paper measures how much the weights move, not whether the moves cost anything out of sample. Its own result is that, with no short sales, the portfolio's return and risk change little. So the cost of sensitivity is turnover and concentration, not a worse frontier point.

**Credit.** The analytical bounds and the computations agree, and the robustness checks vary the covariances in both directions. The authors report the cases that favour optimisation too: uncorrelated assets are "relatively insensitive".

## Use in this repo

**The size of the effect (point 1).** For 10 assets, the nearest case to #614's pool of about 10 strategies (#425):

- one asset's weight moved at 228 times the rate of its mean.
- a rise of 22.7% in one mean drove one asset out, on average, and 77.7% drove half out.
- after that, two assets held 83% of the weight.

For a strategy, a 23% change in its estimated mean is well within its error. A strategy with a Sharpe ratio of 0.5, measured over five years, has a $t$-statistic of about $0.5\sqrt{5} \approx 1.1$. So the standard error of its mean is about 90% of the mean. That calculation is mine, not the paper's. So any rule that uses estimated strategy means will pick its holdings largely by noise. This is the size behind Michaud's error maximisation (`markowitz-optimization-enigma.md`) and Chopra and Ziemba's finding that errors in means cost most (`chopra-ziemba-errors.md`).

**Constraints (point 2).** No short sales keep the portfolio's return and risk stable, but not its weights. In the 10-asset example, the constraint cut the change in variance from 72% to −13% for the same shift. Yet half the assets still left, and the weights moved by any measure. So constraints don't rescue a rule that uses estimated means: its holdings still churn. `jagannathan-ma-constraints.md` finds that the same constraint helps minimum variance, which uses no means, and that is the case #614 should use.

**Correlation drives it.** Sensitivity rose steeply with correlation: half the assets left after a 673% rise in one mean when uncorrelated, and after 2.6% when correlated about 0.85. Strategies that share a market or a factor are the correlated case. Uncorrelated strategies are where any mean-based weighting is least fragile.

**For #614.** The pool's baseline uses no means (inverse volatility), and so do its mean-free candidates: 1/N, minimum variance with long-only weights, and HRP (`hierarchical-risk-parity.md`). A rule that does use means should report its turnover. It should also report how its weights change when each strategy's mean moves within its standard error, as this paper's experiment does.

**For the maintainer.** None. The paper suggests no change to the decision rule.
