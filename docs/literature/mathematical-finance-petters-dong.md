# An Introduction to Mathematical Finance with Applications

**Citation.** Arlie O. Petters and Xiaoying Dong. *An Introduction to Mathematical Finance with Applications: Understanding and Building Financial Intuition*. Springer Undergraduate Texts in Mathematics and Technology, Springer, New York, 2016. ISBN 978-1-4939-3781-3, e-book ISBN 978-1-4939-3783-7, [DOI 10.1007/978-1-4939-3783-7](https://doi.org/10.1007/978-1-4939-3783-7). An undergraduate textbook of eight chapters, with exercises.

**Status.** **Planned.** The book defines the Sharpe ratio, beta and alpha on returns in excess of the risk-free rate. The repo has no risk-free rate: idle cash earns nothing, and the Sharpe ratio is on raw returns. #461 would add the T-bill rate. Otherwise the book is a map to the mathematics behind the repo's metrics and markets.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer. Two subagents read:

- **Reader 1:** section 3.7 (diversification) and chapter 4 (the CAPM, risk measures and factor models), up to part of Example 4.25.
- **Reader 2:** section 2.10 (bonds), sections 7.2–7.3 (forwards and futures) and section 8.8 (Black–Scholes against market data).

I checked the quotes and numbers below against the text. Not read: chapters 1–2 and 5–6, sections 3.1–3.6, the rest of chapters 7 and 8, and the exercises. The issue expected a chapter on duration and convexity. The book has none: bonds get only section 2.10, on valuation.

## Summary

**Claim.** A textbook that builds intuition beside the mathematics, from the time value of money to Black–Scholes.

**Method.** Definitions, theorems and worked examples. A few use real data from Yahoo Finance: 2,385 NASDAQ stocks in 2011–2013, and the S&P 500 from 1950 to 2015.

**What the chapters read give.**

| Topic | What the book gives | Where |
| --- | --- | --- |
| Diversification | the expected variance of a random portfolio tends to the average covariance: "the covariances between securities have a greater impact" than the variances | 3.7 |
| Beta | Cov(R_i, R_M)/σ_M². The no-intercept CAPM beta and the regression beta "are different unless" both mean excess returns are 0 | 4.1, 4.3.5 |
| Alpha | the intercept of a factor regression. The book has no Jensen's alpha and no Treynor ratio | 4.3 |
| The Sharpe ratio | on excess returns. With constant r, t = √n·Ŝ, so "without information on n, one cannot tell the reliability" | 4.2 |
| Sortino, drawdown, VaR, CVaR | definitions. VaR isn't coherent, and CVaR is | 4.2 |
| Factor models | single-index, multifactor and Fama–French three-factor | 4.3 |
| Forwards | F = S·e^{(r−q)T}, with only a dividend yield as carry | 7.2 |
| Futures | marking to market and margin. Gold margin falls 40% on a 1.7% move. "margin calls can only mitigate, not eliminate, the risk" | 7.3 |
| Black–Scholes against data | S&P 500 daily log returns, 1950–2015: skewness −1.0281, excess kurtosis 27.6769. They "are not normal, i.e., the prices do not follow geometric Brownian motion" | 8.8 |

## Where the claims go beyond the evidence

**It is a textbook, with few tests.** The prerequisites include no statistics, so section 4.2 chooses to "avoid statistical tests". Most examples use made-up numbers. The real-data examples are one or two series, with no errors.

**Gaps for this repo's markets.** Bonds have no duration, yield curve, accrued interest or carry. Futures have no basis, convergence, roll or continuous contract. The forward price models only a dividend yield, and the book calls its own simplification on carry not a reasonable one.

**A small inconsistency.** The S&P excess kurtosis is 27.6769 in the text and 27.6208 in Figure 8.9's caption.

**Credit.** The book is candid about its models' limits. Alphas and betas "may become quite unstable when the volatility of the market is high". They depend on the frequency and the window. "Almost none of the published models remain profitable." And it shows the S&P's fat tails with real data, not only in words.

## Use in this repo

**The repo has no risk-free rate.** The book's Sharpe ratio, beta and alpha are on excess returns. `metrics.sharpe` uses raw returns. In the harness, cash earns nothing. So a strategy that is often out of the market loses the T-bill rate it would have earned, about 5% a year in 2023–2024. #461 would add FRED's three-month bill rate, point-in-time, as the return on idle cash. It would also report the Sharpe ratio on excess returns beside the raw one. Whether DSR and StepM should judge excess returns would change the decision rule, so that is a question for the maintainer.

**The verdict's beta is the book's regression beta.** `verdict.alphas` takes β̂ as the covariance with the benchmark over the benchmark's variance (#324). That is the book's β_LF, the slope of a regression with an intercept. The book's no-intercept CAPM beta differs unless the mean excess returns are 0. The repo's choice is the one that doesn't absorb the alpha into the beta. The book's warning that betas drift with the window applies: the verdict estimates one β̂ over the whole backtest.

**Fat tails, with numbers.** The book's S&P figures, an excess kurtosis of about 28 in daily returns, bear on #455. An estimate that large and unstable is what the tail exponent would explain. PSR and DSR take the sample kurtosis as given (`metrics.psr_from`).

**Futures need more than the book has.** The registry already specifies how a future rolls (`units.Contract`, #133). The roll yield, the basis and back-adjustment are in `goldman-roll.md`, `carry.md` and `advanced-futures-trading-strategies.md`, not here. The margin example supports the harness's leverage report (`stress.leverage`, #219): a small price move takes a large share of the margin.

**Diversification has a floor.** The average covariance remains however many securities are added. 1/N's benefit is limited by that floor, as in `optimal-versus-naive-diversification.md` (#25).

**A map for the rest.** For the binomial tree and Itô calculus, chapters 5–6 sit beside `stochastic-processes-calculus.md`. For Black–Scholes, chapter 8 sits beside `princeton-companion.md`. The volatility smile of section 8.8 bears on any options strategy (#133).
