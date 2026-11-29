# Minimum-Variance Portfolios in the U.S. Equity Market

**Citation.** Roger Clarke (chairman, Analytic Investors), Harindra de Silva (president, Analytic Investors) and Steven Thorley (Marriott School of Management, Brigham Young University). "Minimum-Variance Portfolios in the U.S. Equity Market." *The Journal of Portfolio Management* 33(1), Fall 2006, pp. 10–24. [doi.org/10.3905/jpm.2006.661366](https://doi.org/10.3905/jpm.2006.661366). No code. The data are CRSP returns, Ibbotson T-bill returns and the Fama/French factors from French's website. Two authors run a firm that manages money. The article gives no funding disclosure.

**Status.** **Planned.** #614 builds the first three portfolios of strategies, and its issue names minimum variance on a shrunk covariance as one candidate. This is one of the 32 reviews that #614 rests on. No code in the repo uses the article yet.

**Read.** Read on 2026-11-29 from the publisher's PDF, 13 pages, which the maintainer supplied on the issue. I read the whole text, the appendix and the endnotes with `pdftotext`. Exhibits 1 to 10 are images, and I saw their numbers only through the text. I read Exhibit 11 from its page image. The copy is not in the repo.

## Summary

**Claim.** A minimum-variance portfolio needs no forecast of returns. Built from the 1,000 largest US stocks each month from 1968 to 2005, it had about three-quarters of the market's risk, and no lower return.

**Method.**

- **Universe and dates.** The 1,000 largest US stocks in CRSP with 60 months of returns, chosen at the start of each month. The months run from January 1968 to December 2005, 456 in all. Returns are in excess of the T-bill.
- **Covariance.** The 60-month sample covariance, without demeaning, made invertible in one of two ways:
  - **Shrinkage** (Ledoit and Wolf), toward a prior in which every stock has the average variance and every pair the average covariance. The weight on the prior is estimated each month. It averaged 54.4% with monthly data and 31.3% with daily data.
  - **Five principal components**, with the stocks' own variances kept as they are.
- **The optimiser.** Minimum variance, long-only, with each weight at most 3% and the weights summing to 1. Optionally, the size, value and momentum exposures must equal the market's, measured either by stock characteristics or by regression on the Fama/French factors. A long/short version drops the long-only bound.
- **Daily data.** An alternative covariance from the past year of daily returns, about 250 observations.
- **Rebalance.** Monthly in the base case. A sensitivity test rebalances once a year.
- **Benchmark.** The capitalisation-weighted portfolio of the same 1,000 stocks, which correlates 99.7% with the Russell 1000 from 1979.

**Findings, as the source reports them.** All figures are annualised, 1968–2005, before costs.

| Setting | Number | Value |
| --- | --- | --- |
| The market | excess return, risk, Sharpe ratio | 5.6%, 15.4%, 0.36 |
| Minimum variance, shrinkage, long-only, 3% cap (base case) | excess return, risk, Sharpe ratio | 6.5%, 11.7%, 0.55 |
| The same, size, value and momentum matched to the market | excess return, risk, Sharpe ratio | 5.6%, 12.6%, 0.44 |
| The same, matched by factor sensitivities | Sharpe ratio | 0.47 |
| Base case on the market (Exhibit 11) | alpha, beta, R² | 2.8%, 0.65, 0.74 |
| Factor-matched (Exhibit 11) | alpha, beta | 1.3%, 0.76 |
| Base case against the market | tracking error | 8.0% |
| Base case | turnover a month: monthly, yearly rebalance | 11.9%, 4.7% |
| The market | turnover a month | 2.0% |
| Rolling 60-month risk, end of 2005 | minimum variance against the market | 10.0% against 14.4% |
| Principal components, without the 3% cap binding | stocks held, at the lowest | 40 |
| Long/short version | short positions | about 70% of capital |

A yearly rebalance changed the mean return by under one basis point a month, and the monthly risk from 337 to 341 basis points. The authors test the risk reduction with an F-test on the variance ratio, 0.578, and call it "highly significant".

## Where the claims go beyond the evidence

**The return claim has no test.** The F-test covers the lower risk only. The higher return, 6.5% against 5.6%, has no standard error, and Exhibit 11's alphas have no t-statistics. The article's own subtitle, "without sacrificing returns", rests on point estimates.

**Much of the return is small-cap and value exposure.** The base portfolio tilts to small and value stocks. Matching those exposures to the market's cuts the excess return to the market's own 5.6%, and the alpha from 2.8% to 1.3%. The authors find that a value tilt remains even after the match.

**No costs, and no simple benchmark but the market.** All returns are before costs, at 143% turnover a year in the base case. The article never compares minimum variance with 1/N or inverse volatility on the same stocks. Those are the rules that need no optimiser at all.

**One market, one period, large stocks only.** The test is US large caps from 1968 to 2005. The authors call international markets further work.

**The authors state the data-mining risk themselves.** They write that "all empirical research on the U.S. stock market suffers from the data-mining criticism". They chose the method partly because it needs no forecast of returns. They also note that the market's factor structure "has not been stable over the last few decades".

## Use in this repo

**Minimum variance suits a pool of strategies.** It needs only a covariance, which a pool of strategies has from their returns. It needs no estimate of each strategy's mean. #614 names it as its correlation-aware candidate. The article's base case gives the spec. Shrink toward a constant-correlation prior with the Ledoit–Wolf weight. Then minimise variance, long-only, with a cap on each weight.

**Few assets change the problem.** The article has 1,000 stocks and 60 months, so its covariance cannot be inverted without structure. A pool of about 10 strategies (#425) has a covariance that inverts easily. The risk is the reverse: the optimiser puts its weight on the one or two strategies with the lowest estimated risk. The article saw the same with principal components, which kept extreme variances and filled the 3% cap with as few as 40 stocks. Shrinking the variances as well, and capping each weight, are the article's remedies. Each is a choice, and so a trial in the ledger (#7): the window, the shrinkage target, the cap and the rebalance.

**Its benchmark must be 1/N and inverse volatility.** The article beats only the cap-weighted market. #614 already requires a comparison with 1/N and inverse volatility after costs. `portfolios.py` nets the trades. Inverse volatility is minimum variance with every correlation set to zero, so the comparison isolates what the correlations add.

**Low beta comes with it.** The base portfolio's beta to the market was 0.65. For a pool of strategies the tilt runs to strategies with low beta, which is the low beta that #591's scoring rewards. A result for minimum variance may therefore restate the low-volatility effect that `betting-against-beta.md` reviews, and not a gain from the optimiser. Reporting each portfolio's beta, as #614 asks, keeps the two apart.

**Rebalance less often.** A yearly rebalance kept the risk and the return, and cut turnover from 11.9% to 4.7% a month. For #614 the rebalance frequency is one of the spec's parameters, and this result suggests starting from the slower one.
