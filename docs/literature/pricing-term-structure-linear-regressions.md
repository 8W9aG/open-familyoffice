# Pricing the Term Structure with Linear Regressions

## Citation

Tobias Adrian (Federal Reserve Bank of New York), Richard K. Crump (Federal Reserve Bank of New York), and Emanuel Moench (Federal Reserve Bank of New York). "Pricing the Term Structure with Linear Regressions." *Journal of Financial Economics*, Vol. 110, No. 1, pp. 110-138, October 2013. DOI: <https://doi.org/10.1016/j.jfineco.2013.04.009>. Staff Report No. 340: <https://www.newyorkfed.org/research/staff_reports/sr340.html>.

## Status

**used** — Introduces the five-factor ACM term-premium model to decompose U.S. Treasury yields into rate expectations and term premia. Motivates duration-rotation tests around `GOVT` (`docs/tickers/GOVT.md`).

## Read

Read on 2026-12-28 from published bibliographic records, the New York Fed Staff Report summary, and academic summaries of the *Journal of Financial Economics* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** A three-step ordinary-least-squares estimator prices arbitrage-free affine term-structure models with five yield-curve factors quickly. It beats four-factor benchmarks out of sample.
- **Method:** Dynamic Fama-MacBeth regressions on U.S. Treasury zero-coupon yields from 1961 to 2011. Step one fits a vector autoregression to yield principal components. Step two regresses excess returns on factors and innovations, and step three prices cross-sectional risk.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Pricing-factor count | Five principal components of yields explain cross-sectional and time-series Treasury pricing best |
| Out-of-sample forecasting | The five-factor ACM model beats the four-factor Cochrane-Piazzesi specification out of sample |
| Yield decomposition | Separates Treasury yields into expected future short-rate paths and time-varying term premia |
| Unspanned macro factors | The linear framework incorporates macro risk factors without requiring nonlinear maximum likelihood |

## Where the claims go beyond the evidence

- **Fitted zero-coupon curve inputs.** The estimator relies on smoothed Gurkaynak-Sack-Wright yield curves rather than live executable Treasury ETF prices.
- **Model-dependent term premia.** Estimated term premia vary materially across factor counts and sample endpoints, as shown by divergences from Kim-Wright estimates.
- **No trading-cost evaluation.** Statistical forecasting gains do not establish positive net Sharpe ratios after Treasury ETF spreads and turnover.

## Use in this repo

- **Directly illuminates `GOVT`'s intermediate duration profile.** `GOVT` blends 1- to 30-year Treasuries (`docs/tickers/GOVT.md`), so its return reflects both short-rate expectations and intermediate term premia.
- **Links short, intermediate, and long Treasury ETFs.** Connects `VGSH` (1-3y), `GOVT` (1-30y core), `IEF` (7-10y), and `TLT` (20+y) into a single yield-curve framework.
- **Motivates curve-positioning duels.** Supports testing `GOVT` against `VGSH` and `TLT` under momentum, volatility-managed, and yield-curve-slope rules.
