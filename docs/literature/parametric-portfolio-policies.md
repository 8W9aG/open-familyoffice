# Parametric Portfolio Policies: Exploiting Characteristics in the Cross-Section of Equity Returns

**Citation.** Michael W. Brandt (Fuqua School of Business, Duke University), Pedro Santa-Clara and Rossen Valkanov. "Parametric portfolio policies: exploiting characteristics in the cross-section of equity returns". *Review of Financial Studies* 22(9), 2009, pp. 3411–3447. [doi.org/10.1093/rfs/hhp003](https://doi.org/10.1093/rfs/hhp003). The journal details come from Crossref. The open version is [NBER working paper w10996](https://www.nber.org/papers/w10996), December 2004. The data are CRSP and Compustat. No code is shared, and no funding is disclosed.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this page is one of the reviews it rests on. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the NBER working paper of December 2004, 50 pages. The published version came in 2009 and may differ, so the numbers here are the working paper's. I extracted the text and read the introduction and Section 2 on the method in the source's own text. From Section 3 I read the base case, the 500 largest stocks and the out-of-sample test. I read the tables only where the text quotes them.

## Summary

**Claim.** Model each asset's weight directly as a function of a few of its characteristics. Fit the function's coefficients by maximising the investor's average utility over the sample. That avoids modelling means and covariances, scales to thousands of assets, and gives stable weights.

**Method.**

- **The weight.** For stock $i$ at time $t$,
  $$w_{i,t} = \bar w_{i,t} + \frac{1}{N_t}\, \theta^\top \hat x_{i,t},$$
  Here $\bar w_{i,t}$ is a benchmark weight, such as the market's. The $\hat x_{i,t}$ are the stock's characteristics, standardised across stocks. The tilts sum to zero.
- **The fit.** Choose $\theta$ to maximise the average utility of the portfolio's return over the sample. The investor has constant relative risk aversion, 5 in the base case. Standard errors come from the asymptotic formula and from a bootstrap.
- **The test.** All CRSP–Compustat stocks, monthly, 1964 to 2002. The characteristics are size, book-to-market and the lagged one-year return. Versions with short sales and without, and the 500 largest stocks.
- **Out of sample.** The sample is split in half, at June 1983. The coefficients fitted on each half are used in the other.

**Findings, as the source reports them.** Annualised, 1964 to 2002, in the working paper.

| Setting | Number | Value |
| --- | --- | --- |
| All stocks, short sales allowed | return, volatility | 24.4%, 19% |
| The market | return, volatility | 12.0%, 16% |
| All stocks, short sales allowed | alpha, beta, information ratio | over 15%, 0.440, 0.890 |
| The same | average sum of long weights | 224% |
| The same | turnover a year, the portfolio and the market | 50%, 12% |
| Certainty-equivalent gain over the market, risk aversion 5 | with short sales, long-only | 10%, 3% |
| The 500 largest stocks | return, alpha, beta | 20%, 10%, 0.704 |
| Second half, fitted on the first half | return, volatility | 26.5%, 22.4% |
| Second half, fitted on itself | return, volatility | 24.5%, 16.3% |
| Second half | certainty equivalent, out and in sample | 12.1%, 17.7% |

## Where the claims go beyond the evidence

**The characteristics were chosen knowing they work.** Size, value and momentum were known anomalies by 2004, found on much of the same data. So the fit's success in 1964 to 2002 partly repeats what earlier papers found. It isn't a test of whether characteristics chosen in advance would work.

**Half the out-of-sample test runs backwards.** The paper fits on 1983–2002 and tests on 1964–1983, as well as the other way round. Using later data to forecast earlier isn't a real-time test. The forward direction, fitting on 1964–1983 and testing on 1983–2002, is the one that counts. It still shows a lower certainty equivalent, 12.1% against 17.7%.

**No costs.** The authors call a turnover of 50% a year "eminently implementable", but charge no costs. With short sales, the portfolio is about 224% long and 124% short, so financing and borrowing would also cost something.

**The long-only gain is small.** Without short sales, the certainty-equivalent gain over the market is 3% a year, against 10% with them.

**Credit.** The method is simple and has few parameters: three coefficients for thousands of stocks. The authors report bootstrap errors, the long-only case, the large-stock case, and an out-of-sample test.

## Use in this repo

**The rule as a portfolio spec (point 1, #612).** A portfolio unit could weight strategies the same way:

- **Benchmark weights:** 1/N or inverse volatility, which the harness already computes.
- **Characteristics:** a few traits of each strategy, standardised across the pool each period.
- **Fit:** $\theta$ maximises a utility of the pool's past returns, on an expanding window.
- **Rebalance:** monthly, with long-only weights and a cap if the pool needs them.

The number of fitted parameters is the number of characteristics, which can be 2 or 3. So the rule has far fewer parameters than mean-variance optimisation, which needs a mean and a covariance for every strategy.

**Weighting strategies by their own traits (point 2, #596).** The natural characteristics for a strategy are its recent Sharpe ratio, its volatility, and its correlation with the rest of the pool. A positive coefficient on the Sharpe ratio tilts toward recent winners, which is momentum among strategies. A negative one on correlation tilts toward diversifiers, which the pool score already rewards (#596). With about 10 strategies, the standardisation across the pool uses only 10 values each period, so each coefficient is noisy. The paper's case had thousands of stocks. Three characteristics would be the limit for a pool this small, and each choice of characteristic, utility and window is a trial (#7). That is my reading, not the paper's test.

**Against the benchmarks.** The paper beats the market portfolio. A pool here would have to beat 1/N and inverse volatility after costs. Starting from those weights as the benchmark $\bar w$ means a fitted $\theta$ of zero gives back the benchmark exactly. So the rule can't do worse in sample, and the out-of-sample test is whether its tilts help.
