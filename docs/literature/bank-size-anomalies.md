# Size Anomalies in U.S. Bank Stock Returns

**Citation.** Priyank Gandhi (Mendoza College of Business, University of Notre Dame) and Hanno Lustig (UCLA Anderson School of Management and NBER). "Size Anomalies in U.S. Bank Stock Returns," *The Journal of Finance*, vol. 70, no. 2 (April 2015), pp. 733–768, DOI `10.1111/jofi.12235` ([DOI](https://doi.org/10.1111/jofi.12235)).

**Status.** **used** — informs `docs/tickers/JPM.md` and `JPM` peer-comparison strategies by documenting how implicit systemic guarantees alter risk-adjusted returns for the largest U.S. commercial banks.

**Read.** Read on 2026-12-28 from the published *Journal of Finance* abstract, NBER working-paper summaries, and RePEc metadata. Full portfolio-sort tables and disaster-state calibration appendices were not read verbatim.

## Summary

**Claim.** The largest U.S. commercial banks earn significantly lower risk-adjusted stock returns than small and medium-sized banks, even though large banks carry higher financial leverage. Implicit government guarantees during systemic crises explain this anomaly by absorbing tail risk for too-big-to-fail institutions.

**Method.** The authors sort U.S. commercial bank stocks (1970–2005) into size portfolios by total balance-sheet assets and market capitalization. They evaluate risk-adjusted returns against standard Fama-French equity and bond factors and construct a bank-specific size factor orthogonal to standard size (`SMB`).

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Large vs. small bank alpha | U.S. commercial banks, 1970–2005 | Largest banks earn significantly lower risk-adjusted returns |
| Leverage relation | Large vs. small U.S. commercial banks | Large banks hold higher leverage yet earn lower risk-adjusted returns |
| Bank-specific size factor | Orthogonal to Fama-French market and size factors | Captures size-dependent exposure to systemic bank tail risk |
| Economic mechanism | Disaster-state pricing model | Implicit government guarantees lower required equity returns for large banks |

## Where the claims go beyond the evidence

- **Pre-Dodd-Frank sample window.** The core 1970–2005 sample ends before the 2008 financial crisis, Dodd-Frank capital surcharges, and annual Federal Reserve stress tests. Post-2010 G-SIB capital buffers and higher market concentration altered large-bank economics.
- **Commercial banks versus universal banks.** Today's money-center leaders like `JPM` combine retail banking with investment banking, markets trading, and asset management. Non-bank fee businesses alter risk-adjusted returns relative to pure balance-sheet lenders.
- **No investable single-stock strategy.** The paper documents cross-sectional bank-size spreads rather than testing realistic execution costs or single-bank timing rules.

## Use in this repo

- **Frames `JPM` versus peer banks and `SPY`.** As the largest U.S. bank by assets, `JPM` sits at the top of the Gandhi-Lustig size distribution. Testing `JPM` against `BAC`, `GS`, `MS`, `WFC`, and `SPY` checks whether post-2008 capital rules reversed or preserved the large-bank return gap.
- **Motivates credit-stress and crisis-flight filters.** Implicit guarantees and deposit flights to safety can shield `JPM` relative to weaker peers during credit stress (`BAMLH0A0HYM2`, `VIXCLS`). Relative-strength duels between `JPM` and peers or defensive assets can separate crisis winners from laggards.
- **Supports factor attribution in `backtests/`.** All `jpm-*` strategies report Fama-French five-factor plus momentum regressions, letting us check whether `JPM` rules earn alpha beyond market, value, and size loadings.
