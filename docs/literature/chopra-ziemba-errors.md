# The Effect of Errors in Means, Variances, and Covariances on Optimal Portfolio Choice

**Citation.** Vijay K. Chopra (Frank Russell Company) and William T. Ziemba (University of British Columbia). "The Effect of Errors in Means, Variances, and Covariances on Optimal Portfolio Choice". *The Journal of Portfolio Management* 19(2), Winter 1993, pp. 6–11. [doi:10.3905/jpm.1993.409440](https://doi.org/10.3905/jpm.1993.409440). The issue's citation matches the article's own header. The article gives no funding disclosure, and no code or data beyond its Exhibit 2.

**Status.** **Planned.** #614 builds the first three portfolios from the strategies of #425, and this is one of the reviews it rests on. The paper argues for weights that need no estimate of mean returns, which #614 lists as its first portfolio.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, six pages. Four pages have no text layer, so I read all six by OCR (tesseract at 300 dpi). That covers the introduction, the theory, the data and method, the results, the conclusions and the endnotes. I checked Exhibits 2, 3 and 5 against the page images. OCR had misread two of their numbers.

## Summary

**Claim.** In a mean-variance portfolio, errors in the expected returns cost the investor far more than errors in the variances or covariances. For a typical institutional risk tolerance, errors in means are "about eleven times as important as errors in variances". Errors in variances are "about twice as important as errors in covariances".

**Method.**

- **The data.** Monthly returns of ten Dow Jones Industrial Average stocks, chosen at random, from January 1980 to December 1989, from CRSP.
- **The "true" inputs.** The sample means, variances and covariances of those 120 months, taken as the truth. The optimal long-only portfolio for risk tolerance 50 holds four stocks. Coca-Cola is 0.7940, Chevron 0.1626, Alcoa 0.0350 and American Express 0.0082.
- **The errors.** Each true mean $\bar r_i$ becomes $\bar r_i (1 + k z_i)$. Here $z_i$ is standard normal, and $k$ is 0.05, 0.10, 0.15 or 0.20. The variances, and then the covariances, get the same treatment, one kind of input at a time. Each case runs 100 times.
- **The measure.** The cash equivalent loss (CEL): the percentage of the optimal portfolio's certainty-equivalent value lost by holding the portfolio that is optimal for the wrong inputs. Utility is negative exponential, $U(W) = -e^{-aW}$, and returns are normal.
- **Risk tolerance.** 50, with 25 and 75 as the conservative and aggressive cases. The paper says that 50 "describes the typical portfolio allocations of large U.S. pension funds and other institutional investors".

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Mean CEL, errors in means | Risk tolerance 50, $k$ = 0.05, 0.10, 0.15, 0.20 | 0.66, 2.45, 5.12, 10.16 |
| Mean CEL, errors in variances | The same | 0.05, 0.22, 0.55, 0.90 |
| Mean CEL, errors in covariances | The same | 0.02, 0.11, 0.27, 0.47 |
| Worst CEL of 100, errors in means | Risk tolerance 50, $k$ = 0.20 | 36.09 |
| Ratio, means to variances | Risk tolerance 25, 50, 75, averaged over $k$ | 3.22, 10.98, 21.42 |
| Ratio, means to covariances | The same | 5.38, 22.50, 56.84 |
| Ratio, variances to covariances | The same | 1.67, 2.05, 2.68 |

## Where the claims go beyond the evidence

**Ten stocks, ten years, one sample.** The result comes from one set of ten stocks over the 1980s. The base portfolio puts 79% in Coca-Cola, the stock with the highest mean and one of the lowest volatilities. A sample with a less dominant asset could give different ratios.

**The same relative error for each input.** Each input gets an error of $k$ times its own size. But a sample mean is far noisier, relative to its size, than a sample variance. So the paper measures how sensitive the optimiser is to each input, not how large each input's real estimation error is. The paper doesn't say this.

**No test out of sample.** The paper perturbs inputs that it calls "true", and never estimates them from one period and tests them on another. The conclusion that equal means can give "a better portfolio allocation" is argued, not tested.

**Long only, and normal returns.** The weights can't be negative, which limits how far an error can move the portfolio. The losses for a long-short optimiser would be larger.

**Credit.** The paper separates the three kinds of error, which earlier work treated as one. It shows how the ratios depend on risk tolerance. And it states the condition for its advice. Equal means suit assets "that belong to the same asset class", not a mix such as "stocks and T-bills".

## Use in this repo

**What it says for the pool (point 2).** The pool of #614 combines strategies, and their mean returns are the least reliable thing the harness estimates. The paper's advice, set all means equal and optimise only on risk, then gives minimum variance. That fits #614's first portfolio, risk-based with no estimate of mean returns. Inverse volatility, equal risk contribution (`equal-risk-contribution.md`) and HRP (#600) go further and need less of the covariance matrix too. The paper's ratios rank the inputs by how much error they pass through: means first, then variances, then covariances.

**The ratio depends on the risk target (point 1).** The "ten times" holds at risk tolerance 50. At 25 it falls to about three, and at 75 it rises to about 21. A pool run at a low volatility target is closer to the conservative case, where variances and covariances matter more. So the risk target that #596's pool score sets also sets how much the covariance estimate matters.

**Strategies are not one asset class.** The paper limits equal means to assets of one class. The pool mixes strategies across stocks, futures, crypto and betting, with very different risks. Equal means across them would be the paper's "stocks and T-bills" case. Inverse volatility or ERC avoids that problem, because neither uses means at all.

**Against the other reviews.**

- `parameter-uncertainty-kan-zhou.md` derives what this paper simulates: plugging in sample means loses most of the rule's value, and the global minimum-variance portfolio helps.
- `optimal-versus-naive-diversification.md` (DeMiguel et al.) needs windows of about 3,000 months for 25 assets before mean-variance beats 1/N. Errors in means are the main reason.
- `fallacy-of-1-over-n.md` replies that long-run or judgemental means, or none at all, beat 1/N.
- `honey-shrunk-covariance.md` (Ledoit and Wolf) handles the covariance error, which this paper finds the least costly, but which matters more at a low risk target.

**What a test here counts.** The size of $k$, the risk tolerance and the estimation window are choices. For #614, each weighting rule and its window are trials (#7), and the paper's ratios don't replace an out-of-sample test against 1/N and inverse volatility.

**For the maintainer.** None. The paper suggests no change to the decision rule.
