# Risk Reduction in Large Portfolios: Why Imposing the Wrong Constraints Helps

**Citation.** Ravi Jagannathan (Kellogg School of Management, Northwestern University, and NBER) and Tongshu Ma (David Eccles School of Business, University of Utah). "Risk Reduction in Large Portfolios: Why Imposing the Wrong Constraints Helps". *The Journal of Finance* 58(4), August 2003, pp. 1651–1683. [doi:10.1111/1540-6261.00580](https://doi.org/10.1111/1540-6261.00580). Crossref agrees with the issue's citation. An earlier version is NBER working paper 8922 (2002). The paper gives no funding disclosure and releases no code.

**Status.** **Planned.** #614 builds the first three portfolios from the strategies of #425, and this is one of the reviews it rests on. The paper bears on two choices that a portfolio spec makes (#612): whether weights are long only, and whether each has a cap.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 33 pages, with a text layer. I read the introduction, Section I's propositions and their interpretation, the simulation design, and the concluding remarks in full. I read the results of Sections II and III, and Tables III and V, for their numbers. The text layer drops minus signs, so I checked Table III against the page image. I didn't read the appendices' proofs or the daily-data corrections.

## Summary

**Claim.** A long-only constraint on a minimum-variance portfolio acts like shrinking the covariance matrix. It helps even when the true optimal portfolio has short positions, because the error it removes is larger than the error it adds. With the constraint in place, the plain sample covariance matrix does about as well as factor models, shrinkage and daily data.

**Method.**

- **The theory (Proposition 1).** Minimise $w^\top S w$ subject to $\sum_i w_i = 1$, $w_i \ge 0$ and $w_i \le \bar w$, for a sample covariance $S$. Let $\lambda_i$ be the multiplier of $w_i \ge 0$ and $\delta_i$ that of $w_i \le \bar w$. Then the constrained solution is the unconstrained minimum-variance portfolio of

  $$
  \tilde S = S + (\delta \mathbf{1}^\top + \mathbf{1} \delta^\top) - (\lambda \mathbf{1}^\top + \mathbf{1} \lambda^\top).
  $$

  An asset whose weight would go negative has high covariances with the others. The constraint lowers each of its covariances by $\lambda_i + \lambda_j$. An asset that hits the cap has low covariances, and the cap raises them. Since the extreme sample covariances carry the most error, both adjustments shrink them toward the middle. Proposition 2 shows that $\tilde S$ is the maximum-likelihood estimate under normal returns, subject to the weight constraints.
- **The simulation (Section II).** Returns from a two-factor model calibrated to NYSE stocks. $N$ is 30 to 300 assets, the estimation window $T$ is 60 or 360 periods, and $\sigma_\beta$ is the spread of the assets' market betas. At $\sigma_\beta = 0$ the long-only constraint is right. At 0.4, the NYSE's level, it is wrong to about the extent it is in real data.
- **The data (Section III).** Each April from 1968 to 1998, 500 NYSE and AMEX stocks, chosen at random. Each is priced above five dollars and is above the NYSE's 80th size percentile. The covariance comes from the previous 60 months. The portfolio is held 12 months, then rebuilt. Three versions are compared: unconstrained, long only, and long only with a cap of 2%, which is 10 times the equal weight.
- **The estimators.** The monthly sample covariance, one-factor, Fama–French three-factor and Connor–Korajczyk models, Ledoit's shrinkage, and daily-data versions of each.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Out-of-sample standard deviation, long-only sample covariance | 500 stocks, monthly, 1968–1999 | 12.43% a year |
| The same, unconstrained Ledoit shrinkage | The same | 10.76%, with short positions of 80.6% |
| The same, long-only Ledoit shrinkage | The same | 12.29% |
| The same, long only with a 2% cap, sample covariance | The same | 12.85% |
| Equal weight of the 500 stocks | The same | 17.48% |
| Equal weight of 25 random stocks | The same | 17.78% |
| Stocks held, long-only sample covariance | Average per year | 24.1 of 500 |
| Fall in standard deviation from the long-only constraint, against the sample covariance | Simulation, 30 assets, $T$ = 60, $\sigma_\beta$ = 0.4 | 16.8% |
| The same | 30 assets, $T$ = 360, $\sigma_\beta$ = 0.4 | −7.6%, so the constraint hurts |
| The same | 300 assets, $T$ = 360, $\sigma_\beta$ = 0.4 | 25.0% |
| Long-only constraint with factor models | 500 stocks, monthly | Standard deviation up "between 8 and 14 percent" |

The paper also reports that tangency portfolios, which use estimated means, did worse out of sample than the minimum-variance portfolios for 500 stocks. Every tangency portfolio had a lower Sharpe ratio than the equal-weighted portfolio.

## Where the claims go beyond the evidence

**Variance only.** The test is the out-of-sample standard deviation. The paper reports means, but doesn't test returns, costs or turnover, and the long-only portfolios hold only about 24 to 40 stocks.

**Large stocks, one market.** The sample is large US stocks, chosen at random each year. The simulation calibrates to one market's factor structure. With few assets and a long window, its own Table III shows the constraint hurting.

**"As well as" means close, not equal.** The constrained sample covariance's 12.43% is above the unconstrained Ledoit's 10.76%. The claim is that the constrained estimators come close to each other. Table VII finds that the other estimators don't, in general, do better once the constraint is in place.

**Credit.** The paper proves why the constraint helps, rather than only showing that it does. It names when the constraint hurts: precise estimators, long windows, and assets that are already diversified portfolios. Its own simulation shows those cases.

## Use in this repo

**Why a long-only constraint acts like shrinkage (point 1).** Proposition 1 shows it directly. A long-only minimum-variance portfolio is the plain minimum-variance portfolio of an adjusted covariance matrix. The adjustment lowers the covariances of the assets the optimiser wanted to short, which are the ones with the highest sample covariances. A high sample covariance is likely to be partly error. So the constraint pulls the most error-prone entries toward the rest, as shrinkage does (`honey-shrunk-covariance.md`). A cap does the same from the other side, for assets whose sample covariances are lowest.

**Long only for the pool (point 2).** Yes, for three reasons.

- **Few strategies, short histories.** The pool starts with about 10 strategies (#425), each with a short record. Table III's nearest case is 30 assets. There, a window of 60 periods let the constraint cut the standard deviation by 16.8%. A window of 360 periods made it 7.6% worse.
- **A short strategy is a different strategy.** Shorting a strategy means running its signal backwards, with its costs paid twice over. A spec shouldn't allow that by accident.
- **It removes the need for a better covariance estimate.** With the constraint, the plain sample covariance did about as well as the shrinkage and factor estimators. So #614's minimum-variance portfolio can start from the sample covariance, if the weights are long only.

**What the cap should be (point 2).** The paper's evidence on a cap is weak. A 2% cap, 10 times the equal weight of 500 stocks, changed the standard deviation little, from 12.43% to 12.85%. With 10 strategies, 10 times the equal weight is 100%, so the paper's cap has no meaning there. A cap for the pool is about concentration, not variance. The long-only portfolio held about 24 of 500 stocks. A long-only pool may likewise put most of its weight in one or two low-volatility strategies. A cap of two to three times the equal weight, 20–30% for 10 strategies, would bound that. It is a choice the paper doesn't test, so it is a trial (#7) and a parameter of the spec (#612).

**Weights without means.** The tangency portfolios did worse than the minimum-variance portfolios, and the paper says the sample mean carries too little information. That agrees with `chopra-ziemba-errors.md` and `parameter-uncertainty-kan-zhou.md`. It supports #614's portfolios that use no estimate of mean returns.

**Strategies are not stocks.** The paper's theory leans on one dominant market factor, which makes the true minimum-variance portfolio short the high-beta stocks. A pool of strategies across markets may have no such factor. Then the long-only constraint is closer to right in the population, which is the paper's Panel A case, where the constraint always helps.

**The trials.** Long only or not, the cap, the estimation window and the covariance estimator are each a trial (#7) in the portfolio's family.

**For the maintainer.** None. The paper suggests no change to the decision rule.
