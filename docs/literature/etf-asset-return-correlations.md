# Exchange Traded Funds and Asset Return Correlations

**Citation.** Zhi Da (University of Notre Dame) and Sophie Shive (University of Notre Dame). "Exchange Traded Funds and Asset Return Correlations." *European Financial Management*, Vol. 24, No. 1, January 2018, pp. 136–168. DOI: `https://doi.org/10.1111/eufm.12137`. The journal page links no public code archive.

**Status.** **used** — Documents that ETF turnover and arbitrage increase return correlations among constituent stocks and generate subsequent price reversals. It motivates `docs/tickers/SMH.md`, `smh-qqq-tech-rotation`, and `smh-korea-netherlands-supply-rotation`.

**Read.** Read on 2026-12-25 through published journal abstract, RePEc record, and citation summaries. The core mechanism, cross-sectional splits, and reversal evidence come from indexed academic summaries. Full regression tables and robustness appendices were not read verbatim.

## Summary

- **Claim.** Exchange-traded fund (ETF) arbitrage creates excessive return comovement across underlying constituent stocks. Heavy ETF turnover transmits basket-level order flow into component equities, followed by partial price reversals.
- **Method.** The authors examine U.S. equity ETF holdings, ETF turnover, ownership shares, and flows at both fund and stock levels. They test how ETF activity affects constituent return correlations after controlling for fundamentals, common risk factors, and fixed effects, and check lagged betas for reversals.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Comovement effect | Fund-level and stock-level regressions | Higher ETF turnover raises constituent correlations |
| Size and liquidity split | Small and illiquid underlying stocks | Comovement increase is significantly stronger |
| Reversal test | ETF autocorrelations and lagged stock betas | Partial price reversals follow excess comovement |

## Where the claims go beyond the evidence

- **No exact magnitude in summary.** The indexed summaries show direction and significance, not verbatim regression coefficients for every specification.
- **Mega-cap semiconductor liquidity.** `SMH` holds the 25 largest U.S.-listed semiconductor equities, which are more liquid than the small-cap stocks where Da and Shive find the strongest effect.
- **Fundamental vs. non-fundamental overlap.** In a tightly linked supply chain like semiconductors, shared customer demand (AI hyperscalers) also raises correlation alongside ETF arbitrage.

## Use in this repo

- **Explains `SMH` vs. `SOXX` near-identity.** In `docs/tickers/SMH.md`, `SMH` and `SOXX` show a 0.972 full-sample daily correlation (0.989 in 2026) despite different constituent caps, while `SMH` shows −0.053 lag-1 daily autocorrelation.
- **Motivates cross-asset and geographic rotation.** Because intra-sector chip stocks move together under ETF arbitrage, diversification requires rotating out of `SMH` into `QQQ`, `SPY`, `TLT`, or country-level supply-chain proxies (`EWY`, `EWN`).
- **Tests reversal limits.** `smh-lag1-arbitrage-reversion` directly tests whether the negative short-horizon autocorrelation documented here survives bid-ask spreads and tax drag.
