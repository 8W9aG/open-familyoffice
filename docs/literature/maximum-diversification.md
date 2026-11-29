# Toward Maximum Diversification

**Citation.** Yves Choueifaty and Yves Coignard (then Quantitative Asset Management, Lehman Brothers, Paris). "Toward maximum diversification". *Journal of Portfolio Management* 35(1), 2008, pp. 40–51. [doi.org/10.3905/jpm.2008.35.1.40](https://doi.org/10.3905/jpm.2008.35.1.40). The journal details come from Crossref. The published article is on [TOBAM's site](https://www.tobam.fr/wp-content/uploads/2014/12/TOBAM-JoPM-Maximum-Div-2008.pdf), the firm Choueifaty founded, which sells funds built on this method. The data are daily returns of the S&P 500 and the Dow Jones Euro Stoxx Large Cap stocks. No code is shared.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this page is one of the reviews it rests on. The pool score already weights by inverse volatility (`docs/soundness.md`, S2), a special case of this method.

**Read.** Read on 2026-11-29 from the published article on TOBAM's site, 12 pages, with a text layer. I read all its text: the definitions, the theoretical results, the methodology, the results and the conclusion. The exhibits are images, and OCR of them was too garbled to use, so their figures are left out. The page uses only the figures that the text states.

## Summary

**Claim.** Diversification can be measured as a single ratio, and the portfolio that maximises it is a good default. In US and Eurozone stocks from 1992 to 2008, that portfolio had the highest Sharpe ratio. It beat the market-cap index, the minimum-variance portfolio and equal weights.

**Method.**

- **The ratio.** For weights $w$, volatilities $\sigma$ and covariance $V$, the diversification ratio is
  $$D(w) = \frac{w^\top \sigma}{\sqrt{w^\top V w}},$$
  the weighted average volatility over the portfolio's volatility. It is 1 for a single asset and above 1 for any diversified long-only portfolio.
- **The portfolio.** The Most-Diversified Portfolio maximises $D$ under constraints. Without constraints, $M \propto \sigma^{-1} C^{-1} \mathbf{1}$, where $C$ is the correlation matrix. If all volatilities are equal, it is the minimum-variance portfolio. If expected returns are proportional to volatility, it is the tangency portfolio.
- **A property.** Every asset held has the same correlation with the portfolio. Any portfolio's correlation with it is $D(P)/D(M)$.
- **The test.** Each month-end, maximise $D$ over the stocks of the S&P 500 or the Euro Stoxx Large Cap, from December 1991 to February 2008. The covariance comes from 250 daily returns. The portfolio is long-only, and each asset contributes at most 4% of risk. The weights follow UCITS III: at most 10% each, and those above 5% sum to at most 40%.

**Findings, as the source reports them.** December 1991 to February 2008.

| Setting | Number | Value |
| --- | --- | --- |
| Eurozone | volatility, the portfolio and the index | 13.9% and 17.9% |
| US | volatility, the portfolio and the index | 12.7% and 13.4% |
| Eurozone, Fama–French three-factor alpha | the portfolio, minimum variance, equal weights | 6.0% (t 4.14), 5.1% (t 3.51), 0.6% (t 1.16) |
| US, the same | the portfolio, minimum variance, equal weights | 3.1% (t 1.83), 2.2% (t 1.40), 1.2% (t 2.27) |
| Both regions, the whole period | Sharpe ratio | highest of the four portfolios |
| The portfolio's holdings | number of stocks | 30 to 60 |

## Where the claims go beyond the evidence

**The authors sell the method.** They built it at Lehman Brothers and Choueifaty's firm, TOBAM, runs funds on it. The rule may still be sound, but the case is made by its sellers.

**One period, two markets.** The test runs from 1992 to 2008 in two large-stock markets. The US alpha, 3.1%, has a t-statistic of 1.83, not significant at 5%. The Eurozone result is stronger.

**No costs or turnover.** The text reports neither. The portfolio is rebalanced monthly and holds 30 to 60 stocks, so its turnover could be high.

**Survivorship isn't addressed.** The authors warn that the data must be checked for "survivorship bias", but don't say how their index data handle it.

**Credit.** The definition is clear and the theory is short and checkable. The authors compare against minimum variance and equal weights, not only the index, and report the Fama–French alphas and t-statistics.

## Use in this repo

**The ratio and the portfolio as a spec (point 1, #612).** A portfolio unit could maximise $D$ over the pool's strategies:

- **Inputs:** each strategy's returns over a window, such as the last 250 periods.
- **Objective:** maximise $D(w)$, long-only, with a cap per strategy.
- **Rebalance:** monthly.

The window, the cap and any risk-contribution limit are trials (#7). The rule needs only the correlation matrix and the volatilities, with no expected returns. If every pair of strategies has the same correlation, it gives inverse-volatility weights, which the pool score already uses (S2). So the Most-Diversified Portfolio is the pool score's weighting with the correlations added.

**In the pool score (point 2, #591).** The pool score already measures a newcomer's correlation with the pool and its crash correlation. The diversification ratio adds one number for the whole pool: how much of its volatility diversification removes. For a newcomer, the change in the pool's $D$ when it joins is a direct measure of what it adds. But the paper's identity $\rho_{P,M} = D(P)/D(M)$ shows that $D$ and correlation carry the same information about a portfolio against the Most-Diversified one. So the ratio would summarise what the score already measures, not add a new signal. That is my reading of the identity. Whether to add it to the score is a choice for the maintainer.

**The bar to clear.** The harness's benchmarks include 1/N and inverse volatility. A Most-Diversified pool here would need to beat them after costs, which this paper doesn't test.
