# Politically connected boards and procurement contracts

**Citation.** Eitan Goldman (Indiana University), Jörg Rocholl (ESMT Berlin), and Jongil So (Sungkyunkwan University). "Politically Connected Boards of Directors and the Allocation of Procurement Contracts." *Review of Finance*, 17(5), 1617–1648, 2013. DOI: `10.1093/rof/rfs039`.

**Status.** **used**. The study explains how political shifts move federal procurement awards across S&P 500 contractors, informing `docs/tickers/NOC.md` and `noc-*` strategy theses.

**Read.** Read on 2026-12-30 from publisher and RePEc bibliographic records and secondary research summaries. We did not read full PDF tables verbatim, so this page omits exact regression coefficients and sub-table counts.

**Summary.**

- **Claim.** S&P 500 firms with board members tied to the winning political party receive larger federal procurement awards after an election shift. Firms tied to the losing party lose contract volume.
- **Method.** The authors hand-collect past political appointments and elected offices for board members of S&P 500 firms. They link firms and subsidiaries to federal procurement awards around two U.S. political shifts. The tests compare 1990–1993 against 1995–1998 (1994 midterm) and 1996–1999 against 2001–2004 (2000 election). Regressions control for industry, firm size, book-to-market ratio, market concentration, and geography.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| :--- | :--- | :--- |
| Board connection prevalence | S&P 500 board sample | Roughly 31% of S&P 500 firms have at least one politically connected director |
| 1994 congressional shift | 330 S&P 500 firms, 1990–1993 vs. 1995–1998 | Republican-connected firms increase procurement contracts, while Democratic-connected firms decrease contracts |
| 2000 presidential shift | S&P 500 sample, 1996–1999 vs. 2001–2004 | Republican-connected firms increase contracts, while the Democratic-connected decline is weaker |

**Where the claims go beyond the evidence.**

- **Two election shocks only.** The natural-experiment design relies on 1994 and 2000, both Republican gains, so it does not test a symmetric Democratic takeover in the same sample.
- **Procurement volume is not net equity return.** Larger contract totals do not show whether fixed-price or cost-plus margins translate into positive abnormal stock returns after trading costs.
- **Selection of board ties.** Firms that rely on federal contracts recruit former officials because of their business model, which complicates separating board influence from incumbent program inertia.

**Use in this repo.**

- **Complement to existing fiscal-cycle reviews.** `docs/literature/government-spending-political-cycles.md` (Belo, Gala & Li, 2013) documents cross-sectional equity return spreads across presidential administrations, and `docs/literature/defense-procurement-incentives.md` (Rogerson, 1994) models contract pricing. This paper adds the firm-level governance channel for prime contractors like `NOC`, `LMT`, and `RTX`.
- **Direct testability limit.** The repo does not store board-biography datasets or contract-award ledgers (`USAspending.gov`). Any `noc-*` strategy must therefore rely on price, volatility, or cross-asset signals rather than board-connection indicators.
- **Portfolio implication.** Political turnover creates idiosyncratic contract-allocation risk for single-name defense primes. Pairing `NOC` with uncorrelated macro hedges (`GLD`, `VGIT`, `VGSH`, or `BTC-USD`) reduces concentrated equity beta.
