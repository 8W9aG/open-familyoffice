# A Catering Theory of Dividends

**Citation.** Malcolm Baker (Harvard Business School and NBER) and Jeffrey Wurgler (New York University Stern School of Business). "A Catering Theory of Dividends." *The Journal of Finance*, Vol. 59, No. 3, June 2004, pp. 1125–1165. DOI: [10.1111/j.1540-6261.2004.00658.x](https://doi.org/10.1111/j.1540-6261.2004.00658.x).

**Status.** **used** — motivates `SCHD` relative-strength and style-rotation strategies against growth benchmarks and [docs/tickers/SCHD.md](../tickers/SCHD.md).

**Read.** Read on 2026-12-24 via web search of the published Harvard Business School abstract, NYU Stern summary, and Semantic Scholar citation record. The full journal PDF and regression tables remain unread. Summary items below distinguish verbatim abstract claims from secondary coverage.

## Summary

- **Claim.** Time-varying investor demand for dividend payers drives corporate dividend policy. Rational managers initiate dividends when investors put a valuation premium on payers and omit dividends when investors favor non-payers.
- **Method.** The authors build four stock-price proxies for the "dividend premium" using CRSP and Compustat data from 1963 to 2000. One proxy is the log market-to-book difference between payers and non-payers. They regress annual initiation, continuation, and omission rates on lagged dividend-premium proxies, controlling for profitability, investment opportunities, and firm size.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Dividend initiations | US CRSP/Compustat, 1963–2000 | Non-payers initiate dividends more often when all four dividend-premium proxies are high | Verbatim abstract |
| Dividend omissions | US CRSP/Compustat, 1963–2000 | Payers omit dividends more often when demand proxies are low (significant on some measures) | Verbatim abstract |
| Time-varying demand | US market regimes, 1963–2000 | Relative valuation of dividend payers vs. non-payers swings sharply across growth and defensive cycles | Secondary summary |

## Where the claims go beyond the evidence

- **Corporate supply vs. investor returns.** The paper's main regressions forecast corporate initiation and omission rates rather than net-of-cost ETF trading returns.
- **Pre-ETF sample.** The 1963–2000 sample ends before share buybacks dominated US corporate payouts and before rules-based dividend ETFs existed.
- **Confounding with value and profitability.** The market-to-book spread between payers and non-payers overlaps with the value factor and industry composition (utilities, financials, and mature industrials vs. young technology firms).
- **Exact regression coefficients unread.** Without the full PDF, exact $R^2$ values and t-statistics across the four proxies remain unverified.

## Use in this repo

- **Connects to existing sentiment review.** This repo already reviews Baker and Wurgler's 2006 sentiment paper in [baker-wurgler-investor-sentiment.md](baker-wurgler-investor-sentiment.md). Their 2004 catering paper supplies the specific dividend-payer mechanism.
- **Motivates style-regime rotation for `SCHD`.** Because investor demand for dividend payers swings between multi-year regimes of favor and neglect, holding `SCHD` statically exposes capital to prolonged growth-led underperformance. Relative-momentum switching between `SCHD` and `QQQ` or `SPY` tests whether capturing the dividend-premium regime works out of sample.
- **Informs `SCHD` reconstitution analysis.** `SCHD`'s Dow Jones U.S. Dividend 100 Index requires 10 consecutive years of dividends. This rule insulates the ETF from short-term initiations, though relative returns still reflect dividend-premium shifts.
