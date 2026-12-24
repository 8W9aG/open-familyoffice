# Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly

**Citation.** Malcolm Baker (Harvard Business School and Acadian Asset Management), Brendan Bradley (Acadian Asset Management), and Jeffrey Wurgler (NYU Stern School of Business). "Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly". *Financial Analysts Journal* 67(1), January/February 2011, pp. 40–54. [doi.org/10.2469/faj.v67.n1.4](https://doi.org/10.2469/faj.v67.n1.4).

**Status.** **Used.** Motivates low-volatility and defensive-equity rules in `docs/tickers/KO.md`, `ko-low-vol-defensive-flight`, `ko-vix-trend-vol-target`, and `ko-staples-low-vol-rotation`.

**Read.** Read on 2026-12-24 from the published abstract, NYU Stern working paper summary, and Financial Analysts Journal synopsis. The full journal PDF sits behind a publisher gate, so individual subperiod decile tables were not inspected verbatim.

## Summary

**Claim.** Low-volatility and low-beta stocks earn higher risk-adjusted returns than high-volatility and high-beta stocks. Institutional benchmark mandates prevent professional managers from arbitraging this gap away.

**Method.**

- **Empirical sorts.** Sorts U.S. equities by trailing volatility and beta over 1968 to 2008 and compares cumulative wealth and Sharpe ratios across quintiles.
- **Delegated-agency model.** Models an institutional manager who maximizes information ratio against a fixed market benchmark without leverage.
- **Behavioral demand.** Combines retail preference for lottery-like skewness, overconfidence, and representativeness with institutional limits to arbitrage.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Sample period | 1968 to 2008 | U.S. equities sorted by volatility and beta |
| Low-vol vs high-vol | Higher return, lower risk | Contradicts the standard CAPM risk-return slope |
| Institutional barrier | Tracking-error mandate | Unlevered managers avoid low-beta alpha stocks |
| Time trend | Stronger in later decades | Grew alongside institutional benchmark dominance |

## Where the claims go beyond the evidence

- **Benchmark-only mechanism:** Other work links part of the low-volatility effect to profitability, investment, and interest-rate sensitivity rather than tracking error alone.
- **Crowding and valuation:** Low-volatility ETFs grew rapidly after 2011. Heavy inflows can compress the forward premium of defensive blue chips during valuation peaks.
- **Single-stock concentration:** The paper tests diversified quintiles across the U.S. market. A single low-beta stock still carries firm-specific drawdown risk.

## Use in this repo

- **Defensive staples rotation:** Motivates `ko-staples-low-vol-rotation`, which selects the lowest-volatility names inside a six-stock consumer-staples basket (`KO`, `PEP`, `PG`, `CL.N`, `WMT`, `MO`).
- **Single-stock defensive timing:** Motivates `ko-low-vol-defensive-flight` and `ko-vix-trend-vol-target` on `KO`, and frames `KO`'s 0.55 market beta in `docs/tickers/KO.md`.
