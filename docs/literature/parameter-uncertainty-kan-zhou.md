# Optimal Portfolio Choice with Parameter Uncertainty

**Citation.** Raymond Kan (Rotman School of Management, University of Toronto) and Guofu Zhou (Olin School of Business, Washington University in St. Louis). `Optimal portfolio choice with parameter uncertainty`. *Journal of Financial and Quantitative Analysis* 42(3), September 2007, pp. 621–656. [doi.org/10.1017/S0022109000004129](https://doi.org/10.1017/S0022109000004129). Crossref and the PDF's header give the volume, issue and pages, which match the issue. Kan acknowledges funding from the Social Sciences and Humanities Research Council of Canada and a National Bank Financial professorship. The paper releases no code. Its calibration uses Kenneth French's portfolios.

**Status.** **Planned.** #614 builds the first portfolios from the strategies of #425. This paper sets how many months of returns a mean-variance rule needs, and it is far more than the pool has. No code in the repo uses it.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 36 pages of the published article, with a text layer. I read Sections I to III, Section V and the conclusion, with Tables 1, 2 and 3. I skimmed Section IV on Jorion's shrinkage and the appendix's proofs. The text layer set the equations out of line. So I took the formulas below from the text with care, and checked the constant $c_3$ against equation (45).

## Summary

**Claim.** Plugging sample means and covariances into the mean-variance formula loses most of the rule's value out of sample, and often all of it. With estimation error, the best rule is no longer two funds (cash and the tangency portfolio). A third fund, the sample global minimum-variance portfolio, diversifies the estimation error and does better.

**Method.**

- **The setting.** An investor with risk aversion $\gamma$ holds cash and $N$ risky assets. Returns are i.i.d. normal, with mean $\mu$ and covariance $\Sigma$. The investor estimates both from $T$ periods. The score is the expected out-of-sample mean-variance utility of the weights.
- **Exact losses.** The paper derives the expected utility of the plug-in rule $\hat w = \hat\Sigma^{-1}\hat\mu/\gamma$ in closed form. It does the same for two other plug-in rules, and for the Bayesian rule under a diffuse prior.
- **Two-fund rules.** Scale the sample tangency portfolio by the best constant. A version with no unknown parameters uses $c_3 = (T - N - 1)(T - N - 4)/(T(T - 2))$.
- **The three-fund rule.** Combine the sample tangency and sample minimum-variance portfolios, by the formula below. The more assets per period, the more weight on the minimum-variance portfolio.
- **The comparison.** Thirteen rules, with $\gamma = 3$. Parameters come from 10 NYSE size portfolios (1926–2003) and the 25 Fama–French size and value portfolios (1932–2003). The four rules without a closed form use 100,000 simulations. A check uses a multivariate t with five degrees of freedom.

The three-fund rule's weights are

$$
\hat w^{III} = \frac{c_3}{\gamma}\left[\frac{\hat\psi_a^2}{\hat\psi_a^2 + N/T}\,\hat\Sigma^{-1}\hat\mu + \frac{N/T}{\hat\psi_a^2 + N/T}\,\hat\mu_g\,\hat\Sigma^{-1}\mathbf{1}_N\right]
$$

Here $\hat\mu_g$ is the sample minimum-variance portfolio's mean excess return. $\hat\psi_a^2$ is an adjusted estimate of the squared slope of the frontier's asymptote.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Loss of the plug-in rule's value | $N = 10$, $T = 60$ months, Sharpe ratio 0.2 (Table 1) | 847% |
| The same | $N = 10$, $T = 240$ | 127% |
| The same | $N = 10$, $T = 480$, Sharpe ratio 0.4 | 17% |
| Utility with known parameters | 10 size portfolios (Table 2) | 0.419% a month |
| Plug-in rule | The same, $T = 60$, 120, 240, 360 | −5.12%, −1.53%, −0.41%, −0.11% a month |
| Estimated three-fund rule | The same | −0.34%, −0.05%, +0.11%, +0.17% a month |
| Global minimum-variance rule | The same | −0.15%, −0.01%, +0.06%, +0.09% a month |
| First $T$ with a positive value | Plug-in rules, 10 assets | Over 360 months |
| The same | Estimated two-fund rule | Over 120 months |
| Three-fund against minimum variance | 10 assets | Ahead from $T = 180$ |
| The same | 25 Fama–French portfolios (Table 3) | Ahead from $T = 120$: 0.600% against 0.490% a month |

## Where the claims go beyond the evidence

**No real out-of-sample test.** The tables give expected values under normal returns with known true parameters, set to sample estimates from 1926–2003. The paper doesn't backtest any rule on data it didn't calibrate to. DeMiguel, Garlappi and Uppal (2009) later ran it on real data (`optimal-versus-naive-diversification.md`).

**No 1/N, no costs, no turnover.** The paper compares the rules with each other and with minimum variance, not with equal weights. Nothing is charged for trading. Weights can be any size and any sign, and cash fills the rest.

**One utility, i.i.d. returns.** The score is a one-period mean-variance utility with $\gamma = 3$. The rankings don't depend on $\gamma$, as the authors show. But returns that change over time would change the losses.

**Credit.** The authors say better rules may exist, and that their choice of the third fund is one of many. They test heavy tails with a t distribution, and they note Mori (2004)'s overlapping result in a footnote.

## Use in this repo

**The expected loss of the plug-in rule (point 1).** The paper gives the cost in exact form. Take 10 assets, five years of monthly data and a true Sharpe ratio of 0.2. Plugging in sample estimates then loses 847% of the rule's value. The investor does far worse than holding cash. Even with 30 years, the plug-in rule's expected utility is negative. The three-fund rule reduces the loss, but it needs 15 years of monthly data to beat minimum variance with 10 assets.

**The pool's history (point 2).** The pool starts with about 10 strategies (#425), most with a few years of out-of-sample returns. In the paper's terms that is $N = 10$ and $T$ well under 120 months. There, every mean-variance rule in Table 2 has a negative expected value, the three-fund rule included. Daily returns don't solve this. They cut the covariance's error, but the mean's error depends on calendar time, and Table 1 shows the mean's error dominates when $N/T$ is small. That step is mine, not the paper's. So #614 should not weight strategies by estimated means, with any of these rules. The rules that need no mean, such as 1/N, inverse volatility and minimum variance, are the ones the pool's history can support. The minimum-variance rule itself is still negative at $T = 60$ in Table 2. But that rule holds cash beside it, scaled by an estimated mean. A fully invested minimum-variance portfolio needs no mean at all.

**As a spec for #612.** If a later portfolio, with a long history, uses the three-fund rule, its spec needs these inputs. Each is a choice, and each choice is a trial (#7):

- the estimation window $T$, and whether it rolls or expands.
- the risk aversion $\gamma$, which sets the share in cash.
- the rebalance frequency.
- the adjusted $\hat\psi_a^2$ of equation (67), or the plain sample $\hat\psi^2$.
- any limits on weights, which the paper's rule doesn't have.

**Against the other reviews.** `optimal-versus-naive-diversification.md` reviews DeMiguel et al. (2009), who include this paper's three-fund rule among their strategies and find that none reliably beats 1/N out of sample. That agrees with the tables here: a few hundred months is not enough. `kelly-parameter-uncertainty.md` reviews Baker and McHale's shrinking of a Kelly stake for estimation error. That is the betting version of the same idea: scale down the plug-in rule by how uncertain its inputs are.

**For the maintainer.** None. The paper suggests no change to the decision rule.
