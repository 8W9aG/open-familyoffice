# Institutional Investor Preferences and Price Pressure: The Case of Corporate Spin-Offs

**Citation.** Jeffery S. Abarbanell (UNC), Brian J. Bushee (Wharton), and Jana Smith Raedy (UNC), *"Institutional Investor Preferences and Price Pressure: The Case of Corporate Spin-Offs,"* *The Journal of Business*, Vol. 76, No. 2 (2003), pp. 233–261. DOI: `10.1086/367749`.

**Status.** **used**: informs `docs/tickers/GEV.md`, `docs/tickers/SPINCO-1996810.md`, and the `spin-offs` strategy family, and resolves `#2196`.

**Read.** Read on 2026-12-26 via the *Journal of Business* abstract and published summary records. Full regression tables and institutional-ownership appendix breakdowns were not inspected verbatim.

## Summary

- **Claim:** Institutions rebalance heavily after corporate spin-offs due to style mandates and fiduciary rules. Yet this trading does not systematically cause abnormal price pressure.
- **Method:** The authors study US corporate spin-offs completed between 1981 and 1996 using quarterly 13F institutional holdings and daily stock returns around the distribution date. They classify institutions by fiduciary type and investment style, then test whether mandate-driven net trading explains abnormal returns for parents and subsidiaries.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Sample period | US corporate spin-offs | 1981 to 1996 |
| Institutional demand shift | Post-distribution 13F holdings | Style mandates and fiduciary limits strongly predict net institutional buying and selling |
| Abnormal price pressure | Parent and subsidiary returns around spin-offs | Preference-driven trading is not systematically linked to abnormal price movements |
| Mechanism | Market absorption | Other institutional buyers absorb mandate-driven sales without persistent mispricing |

## Where the claims go beyond the evidence

- **Quarterly 13F resolution:** Institutional holdings come from quarterly 13F snapshots, which miss rapid intra-quarter selling during the first few days of regular-way trading.
- **Pre-index-fund era:** The 1981–1996 sample predates today's passive ETF dominance, where mechanical S&P 500 deletion creates sharper forced selling for small spincos.
- **No trading-cost model:** Return tests do not model bid-ask spreads or short-horizon market impact in newly listed shares.

## Use in this repo

- **Qualifies Greenblatt's forced-selling claim:** Our `spin-offs-smallest-8` strategy tested the forced-selling story in `docs/literature/stock-market-genius.md` and failed (`rejected`, Sharpe +0.23). Abarbanell, Bushee, and Raedy explain why institutional rebalancing alone does not guarantee post-spin mispricing.
- **Applies directly to `GEV`:** GE Vernova entered the S&P 500 on distribution (`2024-04-02`) as a mega-cap spinco, so index funds did not dump it. Its −13.6% dip from `2024-04-01` to `2024-04-05` was brief and absorbed quickly (`docs/tickers/GEV.md`).
- **Existing repo coverage:** Our `sec-13f-filers` dataset tracks quarterly 13F breadth for `GEV` (`CUSIP 36828A101`), though it shares the same quarterly lag.
