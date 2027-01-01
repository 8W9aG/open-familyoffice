# Stablecoins and Safe Asset Prices

**Citation.** Rashad Ahmed (Andersen Institute for Finance and Economics) and Iñaki Aldasoro (Bank for International Settlements). "Stablecoins and Safe Asset Prices". BIS Working Paper No. 1270, May 2025. [bis.org/publ/work1270.htm](https://www.bis.org/publ/work1270.htm). No public replication code link appears in the BIS listing.

**Status.** **used**. The paper quantifies how USD stablecoin inflows—dominated by Tether (`USDT`) and Circle (`USDC`)—compress short-term US Treasury bill yields. Its mechanism directly informs the reserve-yield and short-Treasury strategies tested around `CRCL` in `docs/tickers/CRCL.md`.

**Read.** Read on 1 January 2027 via web search of the BIS Working Paper 1270 page, RePEc abstract, and Cleveland Fed summaries. The full PDF tables and appendices were not read verbatim. Numbers below come only from the published abstract and verified summaries.

**Summary.**

- **Claim.** Capital inflows into dollar-backed stablecoins generate measurable downward pressure on 3-month US Treasury bill yields because issuers park reserves in short-dated government debt.
- **Method.** Daily local projections and instrumental variables link stablecoin flows (`USDT`, `USDC`, and smaller dollar tokens) to US Treasury yields across tenors.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| 3-month T-bill yield response | \$3.5B (~2 SD) stablecoin inflow over 10–20 days | -2.0 to -3.5 bps |
| Stress / bill-scarcity response | Debt ceiling or high RRP usage regimes | -5.0 to -8.0 bps |
| Tenor concentration | Short bills vs intermediate and long bonds | Concentrated at 3M bill |
| Issuer attribution | `USDT` vs `USDC` share of price impact | Proportional to market cap |

**Where the claims go beyond the evidence.**

- **Working paper status.** BIS Working Paper 1270 has not yet completed blind journal peer review. Effect magnitudes can change across revisions.
- **Asymmetric outflow risk.** The authors note that fire-sale liquidation during sudden stablecoin redemptions could push T-bill yields up asymmetrically. Historical stress episodes remain scarce in the sample.
- **Equity valuation gap.** Measuring T-bill yield compression does not directly price a stablecoin issuer's equity (`CRCL`), because revenue-sharing agreements and distribution costs mediate reserve income.
- **Full tables unread.** Exact instrumental-variable first-stage F-statistics and issuer-specific `USDC` regression coefficients were not verified from the full PDF.

**Use in this repo.**

- **Links `CRCL` revenue to the short end of the curve.** Because Circle backs `USDC` with short-dated Treasury bills and overnight repo, `CRCL`'s reserve income tracks `DTB3` and short-Treasury ETFs (`VGSH`) rather than long-duration bonds (`TLT`).
- **Motivates rate-hedged and barbell designs.** Pairing `CRCL` with short- or intermediate-Treasury ETFs (`VGSH`, `VGIT`, `GOVT`) tests whether Treasury carry offsets `CRCL`'s 104.77% equity volatility while keeping market beta near zero.
- **Frames monetary-policy risk.** If falling short rates compress reserve yields, `CRCL` faces a negative rate-cut shock that bond duration can partially hedge.
