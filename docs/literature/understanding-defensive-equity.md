# Understanding Defensive Equity

**Citation.** Robert Novy-Marx (University of Rochester and NBER). "Understanding Defensive Equity." NBER Working Paper No. 20591, October 2014. URL: <https://www.nber.org/papers/w20591>. The working paper includes no code or data archive.

**Status.** **used** — `docs/tickers/SPHD.md` and the `sphd-*` strategy family use this paper to evaluate whether low-volatility high-dividend tilts carry an independent premium beyond value and profitability.

**Read.** Read via web search summaries of the NBER working paper abstract and published empirical summaries on 2026-12-28. The full NBER PDF, appendices, and detailed regression tables were not read verbatim.

**Summary.**

- **Claim:** The abnormal performance of defensive equity strategies (low-volatility and low-beta stocks) is driven by their avoidance of small, unprofitable growth firms. Once a model controls for size, relative valuation, and profitability, defensive equity alpha disappears.
- **Method:** Sorts U.S. CRSP/Compustat equities on trailing realized volatility and market beta (starting in 1963 and 1968). Evaluates portfolios against the Fama–French three-factor model and a four-factor model adding gross profitability.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| High-volatility / high-beta U.S. portfolios | Tilt heavily toward small, unprofitable growth firms that drive poor absolute and risk-adjusted returns. |
| Defensive equity vs. Fama–French 3-factor model | Positive abnormal return appears because the three-factor model misprices small, unprofitable growth stocks. |
| Defensive equity controlling for size, value, and profitability | Abnormal performance disappears. Value and profitability alphas survive when controlling for defensive equity. |

*Note: We did not read the exact monthly alpha estimates and t-statistics from the paper's tables verbatim, so we omit them.*

**Where the claims go beyond the evidence.**

- **Gross paper returns without trading costs.** Cross-sectional long-short sorts on volatility and beta ignore bid-ask spreads, short-borrowing fees, and semi-annual reconstitution turnover.
- **U.S. sample concentration.** The main spanning regressions rely on U.S. CRSP/Compustat equities, leaving open whether international markets show the same full spanning by profitability and value.
- **Long-only implementation gap.** Real-world defensive ETFs such as `SPHD` cannot short small unprofitable growth stocks, so their live factor exposures differ from zero-cost long-short factor portfolios.

**Use in this repo.**

- **Factor-model spanning check.** Our backtest harness already reports Fama–French five-factor plus momentum (`FF5+Mom`) alphas for every strategy. Novy-Marx's result warns that a low-volatility dividend fund like `SPHD` should be tested for net `FF5+Mom` alpha rather than raw CAPM alpha.
- **High-yield screen interaction.** `SPHD` filters the S&P 500 for the 75 highest-yielding stocks before selecting the 50 lowest-volatility names. Because S&P 500 membership already excludes small unprofitable micro-caps, Novy-Marx's mechanism implies less remaining defensive alpha inside large caps.
- **Strategy design implication.** Do not assume `SPHD` delivers a standalone low-risk premium. Our `sphd-*` strategies test whether volatility management, cross-asset barbells, or relative-strength duels against `SPY`, `SCHD`, `VIG`, and `SPYD` add net value.
