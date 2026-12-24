# Extreme Correlation of International Equity Markets

**Citation.** François Longin (ESSEC, and director of research and innovation at HSBC CCF Group) and Bruno Solnik (HEC). `Extreme correlation of international equity markets`. *The Journal of Finance* 56(2), April 2001, pp. 649–676. [doi.org/10.1111/0022-1082.00340](https://doi.org/10.1111/0022-1082.00340). Crossref gives the volume, issue and pages, which match the issue. Longin acknowledges funding from the CERESSEC research fund and the BSI GAMMA Foundation, and Solnik from the Fondation HEC. The data are MSCI's, and the authors release no code.

**Status.** **Planned.** #614 builds the first portfolios, and `open_familyoffice/evaluation/crash.py` (#594) already measures a strategy's correlation with the pool in the pool's worst periods. This paper shows how to read that number: against what it would be with no change in correlation. #775 adds that baseline.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 28 pages of the published article, with a text layer. I read the introduction, Sections I to III and the conclusion, with Tables I and II as the text layer gives them. I skimmed Tables III and IV and the appendix on choosing the threshold. I didn't see Figures 1 to 4.

## Summary

**Claim.** Correlation between equity markets rises in bear markets, but not in bull markets. It follows the market's trend, not its volatility.

**Method.**

- **The trap.** A correlation measured only on large returns differs from the overall correlation, even when the true correlation is constant. With bivariate normal returns of correlation 0.5, conditioning on the larger half of absolute US returns gives 0.62, and on the smaller half 0.21.
- **Exceedance correlation.** Take the returns of both markets beyond a threshold $u$ in the same direction: both below $-u$, or both above $+u$. Under bivariate normality this correlation falls as $|u|$ grows, and reaches 0 in the limit. With a correlation of 0.80, it is 0.48 at one standard deviation, 0.36 at two, 0.24 at three and 0.14 at four.
- **The model.** Extreme value theory: each tail follows a generalized Pareto distribution, with a tail probability, a dispersion and a tail index. A logistic function links the two tails, with one correlation parameter $\rho$. The paper fits it by maximum likelihood.
- **The null.** For each threshold, simulate bivariate normal returns with the sample's means and covariance. That gives the finite-sample normal correlation $\rho_{nor}(u)$, which the paper tests with likelihood-ratio and Wald tests.
- **Data.** Monthly MSCI index returns for the US, the UK, France, Germany and Japan, January 1959 to December 1996. That is 456 months, as four pairs with the US. The thresholds are 0, 3, 5, 8 and 10 percentage points from the mean, and an "optimal" threshold per country. The optimal thresholds leave 16 to 25 observations in the left tail.

**Findings, as the source reports them.** Correlations of exceedances, with standard errors in parentheses (Tables I and II).

| Threshold | US–UK | US–France |
| --- | --- | --- |
| Below −10% | 0.676 (0.131) | 0.845 (0.086) |
| Below −5% | 0.553 (0.072) | 0.474 (0.076) |
| Below the mean | 0.530 (0.045) | 0.493 (0.048) |
| Above the mean | 0.415 (0.051) | 0.347 (0.056) |
| Above +5% | 0.360 (0.090) | 0.247 (0.088) |
| Above +10% | 0.189 (0.173) | 0.159 (0.151) |

For US–UK below −5%, the normal value is 0.39 against the estimated 0.55, and the finite-sample test rejects normality (p = 0.022 by likelihood ratio). For all four pairs, the tests reject normality in the left tail at 5% for large negative thresholds, but not in the right tail. The result doesn't rest on October 1987 alone: the UK had 29 months below −8% and 19 below −10%.

## Where the claims go beyond the evidence

**Few observations in the tails.** The −10% estimates rest on a handful of months, and their standard errors are 0.09 to 0.13. The optimal thresholds use 16 to 25 months in a tail, about 4% to 5% of the sample.

**Five developed markets, monthly, 1959–1996.** The paper tests only pairs with the US, and doesn't test daily data, other assets or later years.

**A model of the tails, not of the portfolio.** The authors note that their result "has potential implications for asset allocation and portfolio construction, but we do not explore them here".

**Credit.** The paper's main contribution is the null. It shows that naive conditional correlations mislead, and it tests against the value a constant correlation would give at each threshold. It reports the right tail as carefully as the left, and checks that the result is not one crash.

## Use in this repo

**Correlation in bear markets (point 1).** For the pool, the paper says that strategies which look uncorrelated on average can fall together when markets fall. That is why `docs/soundness.md` M6 reports down-market beta and the worst months. It is also why `crash.py` reports a strategy's correlation with the pool in the pool's worst 5% of periods, beside the all-period correlation. The paper's evidence is for equity indices, and the pool holds strategies, some of them not long equity. So the effect is a risk to test for in the pool, not a known property of it.

**How to read a crash correlation (point 2).** `crash.py` conditions on the pool's worst periods, one-sided and on one series. The paper shows that such a conditional correlation differs from the overall one even when nothing changes. Under normality it is lower, by the paper's exceedance results and the standard result for truncating one variable. That second step is mine. So a crash correlation below the all-period correlation is not evidence of diversification in a crash. A crash correlation above it is stronger evidence than it looks. The report should give the baseline at the same cutoff: the correlation that the same conditioning gives when the true correlation is constant. The paper simulates it from a bivariate normal with the sample's moments. A resample that keeps the all-period dependence but breaks any change in it would serve too. #775 adds this to `crash.py`'s report.

**How many observations.** The paper's tail estimates use 16 to 25 months each and still have standard errors near 0.1. `crash.py` takes the worst 5% of periods and needs only `MIN_PERIODS = 3`. At 5%, 20 tail observations need 400 periods: about 1.6 years of daily returns, or 33 years of monthly ones. Daily crash days cluster, so 20 daily observations are worth fewer independent ones. `crash.py` already gives each value an error from a stationary bootstrap (S6), which allows for that clustering. The page's view is that a crash correlation from fewer than about 20 periods should be reported with its error and not relied on.

**As a spec (#612) and trials (#7).** The paper gives no weighting rule. A study here would count three of its choices as trials. They are the threshold or share (5% in `crash.py`), the conditioning series (the pool, or each strategy) and the frequency.

**For the maintainer.** None. The paper suggests no change to the decision rule.
