# ETF Arbitrage, Non-Fundamental Demand, and Return Predictability

**Citation.** David C. Brown (University of Arizona), Shaun William Davies (University of Colorado Boulder), and Matthew C. Ringgenberg (University of Utah). "ETF Arbitrage, Non-Fundamental Demand, and Return Predictability." *Review of Finance*, Vol. 25, No. 4, July 2021, pp. 937–972. DOI: `https://doi.org/10.1093/rof/rfaa027`. The journal page links no public code archive.

**Status.** **used** — Explains how exchange-traded fund creation and redemption flows reveal non-fundamental demand shocks and predict negative future returns. It motivates `docs/tickers/SMH.md`, `smh-vix-vol-managed-trend`, and `smh-lag1-arbitrage-reversion`.

**Read.** Read on 2026-12-25 through published journal abstract, working-paper summary, and citation records. The abstract, economic mechanism, and headline monthly portfolio spreads come from indexed academic summaries. Full regression tables and robustness appendices were not read verbatim.

## Summary

- **Claim.** Exchange-traded fund (ETF) creation and redemption flows signal non-fundamental demand shocks rather than fundamental news. Authorized participants correct relative mispricing between the ETF and its basket, leaving temporary fundamental mispricing that later reverses.
- **Method.** The authors model ETF arbitrage with authorized participants and test flow-sorted U.S. equity ETF portfolios. They sort ETFs by primary-market creation and redemption flows and measure subsequent monthly excess returns and risk-adjusted alphas.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Long-short flow spread | Long low-flow ETFs, short high-flow ETFs | 1.1% to 2.0% monthly excess return |
| Signal mechanism | Primary-market creations and redemptions | Captures non-fundamental demand shocks |
| Arbitrage scope | Authorized participant basket trades | Enforces law of one price, not fair value |

## Where the claims go beyond the evidence

- **No primary-flow feed in this repo.** Our store tracks daily and hourly OHLCV bars for `SMH`, not daily share-creation or redemption counts. Testing the exact flow-sorted strategy requires a primary-flow dataset.
- **Cross-sectional sort vs. single-ETF timing.** The reported 1.1% to 2.0% monthly spread comes from a cross-sectional long-short sort across many ETFs. A single-ETF timing rule on `SMH` cannot harvest cross-sectional dispersion.
- **Capacity and shorting costs.** Shorting high-inflow thematic ETFs carries borrow fees and squeeze risk that gross monthly sorts can understate.

## Use in this repo

- **Explains `SMH`'s boom-bust drawdowns.** In `docs/tickers/SMH.md`, `SMH` suffered an 85.92% drawdown across 2000–2008 and a 36.89% drawdown in Q4 2026 after surging earlier in the year. That pattern matches non-fundamental demand waves reversing after heavy inflows.
- **Motivates volatility and reversal tests.** `smh-vix-vol-managed-trend` scales exposure down during stress, while `smh-lag1-arbitrage-reversion` tests whether short-term pullbacks inside an uptrend revert cleanly after spreads and UK tax.
- **Data gap to close.** Adding daily ETF shares-outstanding or creation-redemption flows would allow a direct test of the Brown-Davies-Ringgenberg flow signal on `SMH` and `SOXX`.
