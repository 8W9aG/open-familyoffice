# The Other Side of Value: The Gross Profitability Premium

**Citation.** Robert Novy-Marx (University of Rochester and NBER). "The Other Side of Value: The Gross Profitability Premium". *Journal of Financial Economics* 108(1), April 2013, pp. 1–28. [doi.org/10.1016/j.jfineco.2013.01.003](https://doi.org/10.1016/j.jfineco.2013.01.003).

**Status.** **Used.** Backs `mu-gross-profitability-cycle` and `sp100-gross-profitability-capex`, which use point-in-time `sec-xbrl` revenue, cost of goods sold, and total assets.

**Read.** Read on 2026-12-23 from the published abstract, NBER working-paper metadata, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** Gross profits scaled by total assets predict cross-sectional stock returns with roughly the same power as book-to-market, while hedging value strategies.

**Method.**

- **Sample.** U.S. equities from CRSP and Compustat, July 1963 to December 2009, excluding financial firms.
- **Signal.** Gross profitability, defined as `(revenue - cost_of_goods_sold) / total_assets`, measured from annual accounting filings.
- **Portfolio rule.** Form value-weighted quintile and decile portfolios sorted on gross profitability and evaluate raw returns and Fama-French three-factor alphas.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| High minus low gross profitability | ~0.31% per month raw spread | Unverified from gated PDF. Strong in large, liquid stocks |
| Fama-French three-factor alpha | ~0.52% per month ($t > 4.4$) | Profitable firms are growth stocks, so value loading is negative |

## Where the claims go beyond the evidence

- **Cyclical operating leverage:** In commodity semiconductors (`MU`), gross profitability swings from negative in busts to extreme highs at cycle peaks. Static cross-sectional sorts can buy cyclical peaks.
- **Factor crowding after 2013:** Gross profitability entered mainstream quality ETFs and Fama-French five-factor models (RMW), compressing post-publication alpha.
- **Annual filing lag:** Annual XBRL filings lag quarterly price moves by months in fast-moving memory cycles.

## Use in this repo

- **Direct XBRL support:** `sec-xbrl` already tracks `revenue`, `cogs`, and `assets` point-in-time across the S&P 100 and `MU`.
- **The full cost of sales:** `cogs` is only a part of the cost for companies such as UNH. The field `gross_profit` uses the whole (#1886), and `gross-profitability-sp100-full-cost` ranks the S&P 100 on it.
- **Two causal tests:** We test gross profitability both as a time-series cycle filter on `MU` (`mu-gross-profitability-cycle`) and paired with capex discipline on the S&P 100 (`sp100-gross-profitability-capex`).
