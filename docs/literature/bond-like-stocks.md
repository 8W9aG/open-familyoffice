# Comovement and Predictability Relationships Between Bonds and the Cross-Section of Stocks

**Citation.** Malcolm Baker (Harvard Business School) and Jeffrey Wurgler (NYU Stern School of Business). "Comovement and Predictability Relationships Between Bonds and the Cross-Section of Stocks". *The Review of Asset Pricing Studies* 2(1), June 2012, pp. 57–87. [doi.org/10.1093/rapstu/ras002](https://doi.org/10.1093/rapstu/ras002).

**Status.** **Used.** Motivates bond-proxy duration analysis and rate-regime filters in `docs/tickers/KO.md` and `ko-bond-proxy-rate-regime`.

**Read.** Read on 2026-12-24 from the Harvard Business School abstract, Semantic Scholar summary, and published synopsis. The full journal PDF sits behind a publisher gate, so individual cross-sectional regression tables were not inspected verbatim.

## Summary

**Claim.** Government bonds comove far more strongly with "bond-like" stocks than with speculative stocks. Predictors from each market cross over to forecast returns in the other.

**Method.**

- **Cross-sectional sorts.** Sorts U.S. equities by size, age, volatility, profitability, dividends, and growth to isolate mature, stable, dividend-paying firms.
- **Comovement tests.** Regresses long-short stock portfolio returns on government bond returns across regimes where aggregate stocks and bonds decouple.
- **Predictability tests.** Tests whether bond yield-curve variables predict bond-like stock returns and whether equity sentiment predicts excess bond returns.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Bond-like traits | Large, mature, low-vol, dividend-paying | Profitable firms without extreme growth or distress |
| Decoupling resilience | Persistent comovement | Holds even when aggregate stock-bond correlation flips sign |
| Yield-curve spillover | Predicts bond-like stocks | Term-structure variables forecast defensive equity returns |
| Economic channels | Cash flows, premia, flight to quality | Shared discount-rate and safety-seeking flows |

## Where the claims go beyond the evidence

- **Inflation-shock regimes:** During sharp inflation spikes, rising yields can hurt both bonds and bond-like staples at once, weakening the hedge value of defensive stocks.
- **Portfolio vs single name:** The paper studies broad long-short portfolios of bond-like versus speculative equities. A single firm like `KO` also faces currency and earnings shocks.
- **Time-varying duration:** A stock's empirical sensitivity to Treasury yields shifts across monetary regimes and valuation multiples.

## Use in this repo

- **Rate-regime filter:** Motivates `ko-bond-proxy-rate-regime`, which holds `KO` when `DGS10` sits below its 63-day moving average and `KO`'s 126-day return is positive.
- **Ticker profile context:** Explains `KO`'s positive `AGG` beta (`+0.16`) and negative 65-year daily correlation with 10-year yield changes (`-0.095`) in `docs/tickers/KO.md`.
