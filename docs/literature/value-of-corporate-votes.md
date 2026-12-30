# What Determines the Value of Corporate Votes?

## Citation

Luigi Zingales (University of Chicago Graduate School of Business). "What Determines the Value of Corporate Votes?" *The Quarterly Journal of Economics*, Vol. 110, No. 4, November 1995, pp. 1047–1073. DOI: [10.2307/2946648](https://doi.org/10.2307/2946648).

## Status

**used.** This paper explains why voting shares trade at a premium over non-voting shares of the same company. It directly grounds the `GOOGL` versus `GOOG` share-class analysis in [GOOG](../tickers/GOOG.md).

## Read

Read on 2026-12-30 from the published abstract, bibliographic metadata, and verified academic summaries of the November 1995 *Quarterly Journal of Economics* article. We did not inspect the full PDF regression tables or appendices verbatim, so we restrict quantitative figures to the headline sample and voting-premium estimates.

## Summary

- **Claim:** The price spread between voting and non-voting shares of the same firm depends on the expected extra payment voters receive in a control contest. That payment rises with both the probability that an outside vote is pivotal and the size of private benefits of control.
- **Method:** Cross-sectional and panel empirical study of U.S. dual-class companies with two listed classes carrying identical cash-flow rights and different voting rights. Regresses the voting premium on ownership concentration, Shapley-value pivot probabilities, and takeover-contest proxies.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | --- |
| Sample | U.S. dual-class firms with two traded classes | 94 companies |
| Voting premium | Average relative price premium of voting shares | Approximately 10.5% |
| Private benefits of control | Implied share of equity value across specifications | 4% to 10.5% |
| Explanatory power | Regressions using pivot-probability and control proxies | Up to 30% of cross-sectional and time-series variance |

## Where the claims go beyond the evidence

- **Pre-tech dual-class sample:** The 1984–1990 U.S. sample predates modern founder-controlled technology firms with 10-vote unlisted B shares like Alphabet and Meta.
- **Unobserved private benefits:** Private benefits of control cannot be observed directly. The paper infers them from market price spreads under structural assumptions about control contests.
- **Liquidity confounds:** Non-voting and voting classes often differ in index inclusion, institutional ownership, and share-buyback concentration. Those microstructure forces can push the spread negative even when voting rights have non-negative value.

## Use in this repo

- **Explains the tiny `GOOGL`/`GOOG` spread:** Founders Larry Page and Sergey Brin hold 52.7% of Alphabet's total voting power through unlisted Class B shares ([GOOG](../tickers/GOOG.md)). Because an outside Class A vote has zero probability of being pivotal in a control contest, Zingales's model predicts a near-zero voting premium.
- **Matches our observed data:** Since April 2014, `GOOGL` traded at a median premium of only 0.1% over `GOOG`. It often traded at a discount during heavy Class C buybacks.
- **Complements existing governance reviews:** Works alongside [Extreme Governance](extreme-governance-dual-class.md) and [Twin Stocks](location-of-trade-twin-stocks.md) to explain why relative-value trades between `GOOGL` and `GOOG` face slow convergence and thin spreads.
