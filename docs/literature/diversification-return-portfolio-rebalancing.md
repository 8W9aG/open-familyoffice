# Diversification Return, Portfolio Rebalancing, and the Commodity Return Puzzle

**Citation.** Scott Willenbrock (University of Illinois at Urbana-Champaign). "Diversification Return, Portfolio Rebalancing, and the Commodity Return Puzzle." *Financial Analysts Journal*, Vol. 67, No. 4, pp. 42–49, July/August 2011. DOI: [10.2469/faj.v67.n4.1](https://doi.org/10.2469/faj.v67.n4.1).

**Status.** **used** — clarifies that active rebalancing, not passive variance reduction alone, generates diversification return in `docs/tickers/XAR.md` and `xar-*` strategies.

**Read.** Read bibliographic details, theoretical critique, and commodity-index application via web search summaries on 2026-12-30. We did not inspect the full journal PDF verbatim.

## Summary

- **Claim:** Periodic rebalancing back to fixed weights, rather than variance reduction alone, drives the diversification return of a multi-asset portfolio.
- **Method:** Willenbrock contrasts continuously or periodically rebalanced portfolios against buy-and-hold portfolios with identical starting weights. He applies the exact geometric-return decomposition to equal-weighted commodity futures indices studied by Gorton and Rouwenhorst.
- **Findings, as the source reports them:**

| Mechanism | Portfolio type | Return driver |
| --- | --- | --- |
| Variance reduction | Necessary condition only | Insufficient without active weight resets |
| Periodic rebalancing | Fixed-weight equal or target allocation | Sells relative winners and buys relative losers |
| Buy-and-hold drift | Unrebalanced basket | Winners grow into larger weights over time |
| Commodity index returns | Equal-weighted collateralized futures | High individual volatility boosts rebalancing return |

## Where the claims go beyond the evidence

- **Trending markets penalize rebalancing.** When one asset trends strongly without mean reversion, a fixed-weight rebalance trims winners early and trails buy-and-hold.
- **Transaction costs scale with frequency.** Frequent rebalancing across less liquid small-cap or mid-cap stocks can erode gross diversification return.
- **Illustrative rather than exhaustive backtest.** The paper focuses on clarifying the mathematical mechanism and the Gorton-Rouwenhorst index rather than testing live sector ETFs.

## Use in this repo

- **Separates `XAR` from cap-weighted `PPA`.** `XAR` enforces quarterly modified equal-weight resets across volatile mid-cap aerospace suppliers, harvesting rebalancing return when leadership rotates.
- **Warns against over-trading single-name trends.** In our multi-asset `xar-*` strategies, rebalancing across low-correlation sleeves (`XAR`, `GLD`, `VGIT`, `BTC-USD`) beats frequent churning inside one trending asset.
- **Grounds `docs/tickers/XAR.md` Section 5.** Extends [Diversification Returns and Asset Contributions](diversification-returns-asset-contributions.md) and [Equal or Value Weighting?](equal-or-value-weighting.md).
