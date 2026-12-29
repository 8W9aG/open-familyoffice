# Durability of Output and Expected Stock Returns

**Citation.** João F. Gomes (Wharton), Leonid Kogan (MIT Sloan and NBER), and Motohiro Yogo (Wharton and NBER). "Durability of Output and Expected Stock Returns," *Journal of Political Economy*, Vol. 117, No. 5, October 2009, pp. 941–986, DOI `10.1086/648882`. NBER working paper record: <https://www.nber.org/papers/w12630>.

**Status.** **used**: explains the higher systematic risk, volatility, and countercyclical risk premium of durable-goods makers like `TXT`. Motivates macro-regime and cyclical rotation tests.

**Read.** Read on 2026-12-29 from the NBER abstract, published journal metadata, and secondary summaries of Table 4 (1927–2007). We did not inspect the full PDF derivations or online appendix verbatim. Published summaries provide the headline figures below, marked as secondary where we did not verify them against original tables.

## Summary

- **Claim**: Producers of durable goods face more cyclical demand than producers of nondurable goods or services. That cyclicality raises their systematic risk and generates a higher unconditional expected return and a countercyclical risk premium.
- **Method**: The authors map U.S. industries to final demand categories (services, nondurables, and durables) using National Income and Product Accounts (NIPA) benchmark input-output tables. They form value-weighted industry portfolios from CRSP stocks over 1927–2007 (with sub-samples over 1927–2004) and compute annual excess returns over the three-month Treasury bill. They rationalize the cross-sectional and time-series spreads in a two-sector dynamic general equilibrium production economy.
- **Findings, as the source reports them**:

| Portfolio | Sample period | Mean annual excess return | Annual standard deviation |
| :--- | :--- | ---: | ---: |
| Services | 1927–2007 (Table 4, secondary) | 6.11% | 18.46% |
| Nondurables | 1927–2007 (Table 4, secondary) | 8.81% | 18.51% |
| Durables | 1927–2007 (Table 4, secondary) | 10.30% | 28.38% |
| Durables minus Services | 1927–2007 (secondary) | >4.0%/yr | Countercyclical premium |

## Where the claims go beyond the evidence

- **Broad industry aggregation**: NIPA input-output classifications group aircraft, autos, and appliances together. Firm-level revenue mixes (such as aftermarket parts and multi-year defense contracts) smooth cash flows differently from pure consumer durables.
- **High volatility offsets the raw premium**: Durables earn 4.19 percentage points more per year than services, yet their volatility is 28.38% versus 18.46%. The raw Sharpe ratio gap is modest.
- **Historical U.S. industrial structure**: The 1927–2007 sample includes the Great Depression and post-war manufacturing booms that carry less weight in modern U.S. equity indices.
- **No trading-cost analysis**: Dynamic time-series timing of the countercyclical durables premium is not tested net of transaction costs or drawdown constraints.

## Use in this repo

- **Explains `TXT` behavior**: Textron builds long-lived capital goods (business jets, helicopters, and specialized vehicles) whose orders drop in recessions and surge in expansions. That explains its deep recession drawdowns (such as 2008–2009) and high equity beta.
- **Motivates macro-conditioned strategies**: Links to [understanding-defensive-equity.md](understanding-defensive-equity.md). Motivates testing whether credit spreads, yield-curve regimes, or volatility filters separate expansionary durables rallies from recessionary crashes in `TXT`.
- **Distinguishes commercial aviation from defense**: Textron's defense segment (Bell military and Textron Systems) relies on government budgets rather than private durable-goods demand. That creates an internal hedge whose strength varies over time.
