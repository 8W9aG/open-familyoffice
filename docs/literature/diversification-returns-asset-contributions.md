# Diversification Returns and Asset Contributions

**Citation.** David G. Booth (Dimensional Fund Advisors) and Eugene F. Fama (University of Chicago). "Diversification Returns and Asset Contributions." *Financial Analysts Journal*, Vol. 48, No. 3, pp. 26–32, May/June 1992. DOI: [10.2469/faj.v48.n3.26](https://doi.org/10.2469/faj.v48.n3.26).

**Status.** **used** — formalizes how constant-weight rebalancing lifts compound returns above constituent geometric averages in `docs/tickers/XAR.md` and `xar-*` strategies.

**Read.** Read bibliographic metadata, analytical decomposition, and headline definitions via web search summaries on 2026-12-30. We did not inspect the full journal PDF verbatim.

## Summary

- **Claim:** A constantly rebalanced portfolio earns a compound return higher than the weighted average of its assets' standalone compound returns.
- **Method:** Booth and Fama expand the geometric return of a fixed-weight portfolio using arithmetic means, asset variances, and portfolio covariances. They express each asset's return contribution as its arithmetic mean minus half its covariance with the portfolio.
- **Findings, as the source reports them:**

| Concept | Definition | Implication |
| --- | --- | --- |
| Standalone compound return | Arithmetic mean minus half asset variance | High standalone volatility creates variance drag |
| Portfolio return contribution | Arithmetic mean minus half portfolio covariance | Exceeds standalone compound return |
| Diversification return | Portfolio compound return minus weighted asset compound returns | Positive whenever assets are imperfectly correlated |
| Rebalancing mechanism | Fixed percentage weights reset each period | Sells relative winners and buys relative losers |

## Where the claims go beyond the evidence

- **Frictionless rebalancing assumption.** The analytical approximation ignores bid-ask spreads, market impact, and taxes from periodic weight resets.
- **Second-order Taylor approximation.** Fat tails and large return skewness can create gaps between the variance-covariance formula and realized compound growth.
- **No dynamic allocation rule.** The derivation assumes fixed target weights rather than testing momentum or volatility-targeted tilts.

## Use in this repo

- **Explains `XAR` modified equal-weight construction.** `XAR` resets roughly 45 to 50 aerospace and defense stocks quarterly toward modified equal weights. That rebalance captures diversification return across primes and mid-cap suppliers.
- **Motivates uncorrelated multi-asset sleeves.** Pairing `XAR` with low-covariance assets such as `GLD`, `VGIT`, or `BTC-USD` lowers portfolio covariance relative to standalone variance.
- **Grounds `docs/tickers/XAR.md` Section 5.** Complements [Diversification Return, Portfolio Rebalancing, and the Commodity Return Puzzle](diversification-return-portfolio-rebalancing.md) and [Equal or Value Weighting?](equal-or-value-weighting.md).
