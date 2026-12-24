# A Generalized Approach to Portfolio Optimization: Constraining Portfolio Norms

**Citation.** Victor DeMiguel (London Business School), Lorenzo Garlappi (McCombs School of Business, University of Texas at Austin), Francisco J. Nogales (Universidad Carlos III de Madrid) and Raman Uppal (London Business School). `A generalized approach to portfolio optimization: Improving performance by constraining portfolio norms`. *Management Science* 55(5), May 2009, pp. 798–812. [doi.org/10.1287/mnsc.1080.0986](https://doi.org/10.1287/mnsc.1080.0986). The PDF's header gives the volume, issue, pages and DOI, which match the issue. The authors acknowledge funding from INQUIRE-UK, and Nogales from the Spanish Ministry of Education and Science. The paper releases no code. Its data are Kenneth French's portfolios and CRSP. An electronic companion holds the details of the partial minimum-variance portfolios, which I didn't see.

**Status.** **Planned.** #614 builds the first portfolios. This paper gives a family of minimum-variance rules that shrink the weights toward 1/N, with one parameter. No code in the repo uses it.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 16 pages of the published article, with a text layer. I read Sections 1 to 5 in full, with Tables 1 to 5 and footnotes 12 to 16. I skimmed the appendix's proofs. The text layer dropped the decimal points in the tables. I read "02854" as 0.2854, as the column headers and the text imply.

## Summary

**Claim.** Minimising variance subject to a bound on the norm of the weight vector gives portfolios that do well out of sample. The bound is a form of shrinkage of the weights, not of the moments. It nests the short-sale-constrained portfolio of Jagannathan and Ma (2003), the Ledoit and Wolf (2003, 2004) portfolios and 1/N.

**Method.**

- **The rule.** Minimise $w^\top \hat\Sigma w$ over weights $w$ that sum to 1, subject to $\lVert w \rVert \le \delta$.
  - **The 1-norm.** $\sum_i |w_i| \le \delta$. With $\delta = 1$ this is the short-sale-constrained minimum-variance portfolio. With $\delta > 1$ it limits total short selling, as a 130–30 portfolio does.
  - **The 2-norm.** $\sum_i w_i^2 \le \delta$. With $\delta = 1/N$ the only feasible portfolio is 1/N.
  - **The A-norm**, and **partial minimum-variance portfolios** from the conjugate-gradient method, which stop after $k$ steps.
- **Choosing $\delta$ or $k$.** The rules ending in V use leave-one-out cross-validation of the portfolio's variance within the estimation window. The rules ending in R use the portfolio's return in the window's last month.
- **The test.** A rolling 120-month window, rebalanced monthly, on five data sets. They are 10 and 48 industries and 6 and 25 Fama–French portfolios (07/1963–12/2004), and 500 random CRSP stocks (1968–2005). The paper scores the out-of-sample variance, Sharpe ratio and turnover against 10 rules from the literature. P-values come from Ledoit and Wolf's (2008) block bootstrap for Sharpe ratios and from a stationary bootstrap for variances.

**Findings, as the source reports them.** Sharpe ratios are monthly. Turnover is the mean share of wealth traded each month.

| Result | 10 industries | 25 Fama–French | CRSP 500 |
| --- | --- | --- | --- |
| Sharpe ratio, 1/N (Table 4) | 0.2541 | 0.2565 | 0.3326 |
| Sharpe ratio, short-sale-constrained minimum variance (MINC) | 0.2852 | 0.2720 | 0.3985 |
| Sharpe ratio, 2-norm, cross-validated (NC2V) | 0.2919 | 0.4089 | 0.3994 |
| Sharpe ratio, partial minimum variance, last month's return (PARR) | 0.3293 | 0.4403 | 0.4768 |
| Turnover, 1/N (Table 5) | 0.0232 | 0.0174 | 0.0595 |
| Turnover, NC2V | 0.1448 | 0.4570 | 0.5808 |
| Turnover, PARR | 1.0414 | 3.5657 | 1.0984 |
| Variance, 1/N against NC2V (Table 3) | 0.00179 against 0.00134 | 0.00249 against 0.00130 | 0.00169 against 0.00066 |

## Where the claims go beyond the evidence

**No costs.** The paper reports turnover but charges nothing for it. PARR, the best Sharpe ratio, trades 104% of wealth a month on 10 industries and 357% on 25 portfolios, against 2% for 1/N.

**The p-values compare with PARR, not with 1/N.** Table 4's p-values test each rule against PARR. The text says the norm-constrained rules beat 1/N "for all data sets", and PARR does so significantly except for 48 industries. For the other rules against 1/N, the table gives no p-value.

**Many rules, one test.** Eight new rules and 10 old ones meet on five data sets that overlap in time. The paper doesn't correct its p-values for the number of comparisons. The R rules' choice of the last month's return also came after trying two to six months (footnote 12).

**Ten years of monthly data per window.** Every result uses a 120-month window, and the authors say 60 and 240 give similar results without showing them.

**Credit.** The paper relates its rules to known ones in exact propositions, and gives a Bayesian reading of each. It reports turnover beside every Sharpe ratio, and uses a bootstrap built for serially dependent, fat-tailed returns.

## Use in this repo

**A norm bound as shrinkage (point 1).** The 2-norm bound is a dial between minimum variance and 1/N: $\delta = 1/N$ is 1/N, and a large $\delta$ gives the unconstrained minimum-variance portfolio. That fits #614, which compares optimised weights with 1/N. A portfolio of strategies could use the 2-norm rule with $\delta$ set in advance, between those two ends, rather than fitted. It needs only a covariance matrix, which Kan & Zhou (`parameter-uncertainty-kan-zhou.md`) show the pool can estimate far better than means. The 10-industry case is closest to the pool's size. There NC2V's Sharpe ratio was 0.2919 against 1/N's 0.2541, with six times the turnover.

**Choosing the bound without look-ahead (point 2).** Both of the paper's ways of choosing $\delta$ use only the estimation window, so neither looks ahead. But the leave-one-out cross-validation drops one month and refits on the rest, including the months after it. With serially dependent returns, that leaks the test month's neighbours into training. `open_familyoffice/evaluation/stats/splits.py` has `purged_kfold` and `walk_forward` for exactly this, with a purge and an embargo (#10). A version here should choose $\delta$ by `walk_forward` within each window, or by `purged_kfold` with a purge of at least one month. The choice of criterion (variance or last return), the grid of $\delta$ values and the window are each trials (#7).

**As a spec for #612.** The rule's inputs are the covariance estimate, the norm (1 or 2), $\delta$ or how to choose it, the window, and the rebalance frequency. The weights sum to 1, so the rule is fully invested, unlike Kan & Zhou's rules with cash.

**With few strategies and short histories.** The paper never tests fewer than six assets or a window shorter than 120 months, which it says gives similar results to 60. The pool has about 10 strategies and only a few years of returns. Each cross-validation fold would then hold only a few dozen months, so its choice of $\delta$ would be noisy. Setting $\delta$ in advance avoids that, at the cost of not tuning it.

**Costs.** A backtest here charges costs (`open_familyoffice/costs/costs.py`), which the paper doesn't. The V rules' turnover, 14% to 58% a month, is modest. The R rules' turnover, over 100% a month, would lose much of their edge to costs.

**Against the other reviews.** `optimal-versus-naive-diversification.md` is the same group's study that found 1/N hard to beat. This paper is their answer: shrink toward 1/N rather than choose between it and optimisation. `nonlinear-shrinkage.md` reviews Ledoit and Wolf's later covariance estimator, which this paper's framework nests in its linear form.

**For the maintainer.** None. The paper suggests no change to the decision rule.
