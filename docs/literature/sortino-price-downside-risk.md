# Performance Measurement in a Downside Risk Framework

**Citation.** Frank A. Sortino (Pension Research Institute and San Francisco State University) and Lee N. Price (RCM Capital Management). "Performance Measurement in a Downside Risk Framework." *The Journal of Investing* 3(3), Fall 1994, pp. 59–64, [doi.org/10.3905/joi.3.3.59](https://doi.org/10.3905/joi.3.3.59). The PDF's footer confirms the DOI and the pages. The publisher's site requires a login. No code or data. Price is a principal of RCM Capital Management, and RCM's Growth Equity Fund ranks first by the paper's Sortino ratio. The paper states no funding.

**Status.** **Planned.** #8 implements the Sortino ratio "with its target return and its divisor stated", and RQ2 (#29) asks for its inference. This paper is the ratio's origin, but its downside deviation differs from the sample estimator that #8 plans to use. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the publisher's PDF, 6 pages, which the maintainer supplied. I read all of it in the authors' own words, with Exhibits 3 to 6, the appendix and the endnotes. Exhibits 1 and 2 are scatter plots, and I read only rough positions from them. I recomputed Exhibit 4 under a normal distribution, Exhibit 5's three ratio columns from its own inputs, and the appendix's risk premia.

## Summary

**Claim.** Risk is the chance of falling short of a minimal acceptable return (MAR), not dispersion around the mean. Downside deviation below the MAR measures that risk best. The Sortino ratio and the Fouse index rank managers better than the Sharpe ratio, which can rank a money market fund first.

**Method.**

- **Downside deviation (DD).** The deviations of returns below the MAR. The MAR comes from the investor's goal, and it must be the same reference point for every asset compared.
- **The Sortino ratio.** (Return − MAR) / DD. The paper says the ratio "has come to be called" this, so the name predates the paper.
- **The Fouse index.** U = r − V · DD², after Fishburn's (1977) utility, which is linear above the MAR and quadratic below it. V is the investor's risk aversion, and the study uses V = 1.
- **The estimator.** The paper doesn't use sample deviations. Endnote 5 calls them "seriously flawed". It fits a three-parameter lognormal to the 10th percentile, mean and 90th percentile, and integrates below the MAR.
- **The data.** Monthly returns for the ten years to December 1992, for two growth funds (Twentieth Century Growth, RCM Growth Equity) and six indexes. The authors annualise returns by geometric average. The MAR is 8% and the risk-free rate 5%. A money market fund stands in for Treasury bills.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Exhibit 4, Manager A: mean 20%, SD 20%, MAR 10% | DD and downside probability | 9% and 31% |
| The same, MAR 5% | DD | 7% |
| Exhibit 4, Manager C (Treasuries): mean 5%, SD 2%, MAR 10% | DD and downside probability | 6% and 100% |
| Exhibit 5, money market fund | Sharpe, Sortino and Fouse | 4.12, −0.88 and 7.1 |
| Exhibit 5, RCM | Sharpe, Sortino and Fouse | 0.75, 1.39 and 16.3 |
| Exhibit 5, Twentieth Century | Sharpe, Sortino and Fouse | 0.58, 0.95 and 16.6 |
| Exhibit 6 | first by Sharpe, by Sortino and by Fouse | money market, RCM and Twentieth Century |
| Appendix: V = 1, 2 and 3 | risk premium over a certain return | 200, 400 and 600 basis points |

I recomputed Exhibit 5 from its own returns, deviations and rates. The Sharpe, Sortino and Fouse columns match to ±0.01, with three exceptions. The money market fund's Sharpe is 4.2, not 4.12, and its Sortino is −0.82, not −0.88. Twentieth Century's Sortino is 0.96, not 0.95. Rounding in the inputs could explain all three. Under a normal distribution, Manager A's DD is 9.2% at a 10% MAR and 7.2% at 5%, and its downside probability is 30.9%. All three match.

## Where the claims go beyond the evidence

**No errors and no test.** The rankings come from one decade of 120 monthly returns, with no standard error for any ratio. The paper ranks Twentieth Century's Sortino of 0.95 above World's 0.91. The paper offers no way to tell whether they differ.

**The DD isn't the sample statistic.** The paper fits a lognormal to three points of each distribution and integrates. It doesn't say how it annualises the result, or how good the fit is. The sample downside deviation that most software calls "Sortino" is the estimator the authors reject.

**The Sharpe comparison is one case.** The money market fund ranks first by Sharpe because its deviation is 0.5%. That shows that the Sharpe ratio ignores the MAR, as the paper says. It doesn't show that the Sortino ratio ranks risky managers better in general. The paper's evidence is one example and the authors' argument.

**Inconsistencies in the text.**

- Exhibit 4 gives Manager C a DD of 6%. Under a normal distribution with mean 5% and SD 2%, the DD below 10% is √(5² + 2²) = 5.4%.
- Exhibit 2 plots Treasuries near 18 on the downside-deviation axis. Exhibit 5 gives the money market fund a DD of 1.1 at an 8% MAR. The paper doesn't state Exhibit 2's MAR.
- The appendix solves V = (b − a)/a², written "V = b − a/a²". Its table of premia (200, 400 and 600 basis points) holds only for a downside of a ≈ 14%, which it doesn't state. The main text then deducts 100 basis points for Twentieth Century at V = 1.
- The text says the Sortino and Fouse rankings "reverse" the Sharpe ordering of the money market fund (first) and Twentieth Century (fourth). The money market fund falls to last by both. Twentieth Century rises to first only by Fouse, and to second by Sortino.

**A conflict of interest.** One author manages the fund that ranks first by the proposed ratio. The paper discloses his affiliation but doesn't comment on it.

**Credit.** The paper insists that the reference point be stated and be the same for every asset. It also states that all three rankings are "snapshots" of one period.

## Use in this repo

**#8 must say which Sortino it computes.** The original uses a downside deviation from a fitted lognormal. De Capitani's intervals (`sortino-omega-intervals.md`) are for the sample estimator, with divisor n. Only the sample estimator has a known variance, so #8 should use it. Its docstring should say that it isn't the 1994 fitted version.

**The MAR is part of the metric.** The paper's case rests on one MAR for every asset compared. The registry should store each strategy's MAR, and the verdict (#12) should compare strategies only at the same MAR. That matches #8's "target return stated".

**The Sharpe ratio's blind spot is real for cash-like strategies.** A strategy with tiny volatility and a small excess return gets a high Sharpe ratio. Reporting the Sortino ratio at a stated MAR beside it shows this. That is a reporting choice, not a change to the decision rule.

**The Fouse index needs a risk aversion.** It turns downside deviation into a certainty-equivalent return, but V is the user's choice. The repo has no V to use, so the Fouse index belongs in reports only if the maintainer sets one.

**RQ2 starts from zero here.** The paper gives no inference at all. De Capitani's variance and the 2026 Sharpe paper's deflation (`how-to-use-the-sharpe-ratio.md`) remain RQ2's sources.

**Nothing on overfitting or paper trading.** The paper ranks a fixed set of managers over one past decade. It says nothing on trials, out-of-sample tests or forward trading.

**A question for the maintainer.** What MAR should the repo use by default: zero, the risk-free rate, or a per-strategy target?
