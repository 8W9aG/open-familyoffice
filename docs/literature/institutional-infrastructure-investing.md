# Institutional Investors and Infrastructure Investing

**Citation.** Aleksandar Andonov (University of Amsterdam and CEPR), Roman Kräussl (University of Luxembourg and Hoover Institution), and Joshua D. Rauh (Stanford Graduate School of Business, Hoover Institution, and NBER). "Institutional Investors and Infrastructure Investing." *The Review of Financial Studies*, Vol. 34, No. 8, August 2021, pp. 3875–3926. DOI: `https://doi.org/10.1093/rfs/hhab048`.

**Status.** **used** — Challenges the claim that infrastructure behaves like stable, inflation-linked fixed income. It motivates `docs/tickers/GRID.md` and tests of `GRID`'s industrial cyclicality against `SPY`, `QQQ`, and `TLT`.

**Read.** Read on 2026-12-28 through the published journal abstract, Stanford/NBER working-paper summaries, and indexed empirical summaries. Headline fund-growth and ESG-attribution figures come from indexed summaries. Full deal-level regression tables and robustness appendices were not read verbatim.

## Summary

- **Claim.** Institutional investors access infrastructure mainly through finite-horizon closed private funds whose cash flows resemble cyclical private equity rather than safe, long-term inflation hedges. Public institutional investors underperform private peers partly because of ESG preferences and regulatory pressure.
- **Method.** The authors combine global infrastructure fund, investor, and deal records across closed private funds and direct holdings from 2008 through 2019. They compare net cash flows, exit timing, and performance across public and private institutional investor types.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Closed private fund AUM | Global infrastructure funds, 2008 to 2019 | Grew from \$59 billion to \$486 billion |
| Dominant access vehicle | Investor-deal sample | Closed private funds dominate (~1,096 direct deal observations) |
| Cash-flow profile | Net distributions and exit dynamics | Mirrors cyclical private equity buyouts rather than bond-like hedges |
| Public investor ESG allocation | Public vs. private institutional investors | ESG and regulation explain 25%–40% of higher public allocation |
| Public investor performance gap | Public vs. private institutional returns | ESG and regulation account for roughly 30% of public underperformance |

## Where the claims go beyond the evidence

- **Private funds vs. listed ETFs.** The paper studies closed private infrastructure funds rather than listed equity ETFs such as `GRID`, which hold daily-traded global industrial and utility stocks.
- **Pre-AI-capex sample.** The sample ends in 2019, before post-2022 hyperscaler data-center power demand and grid-modernization capex reshaped electrical-equipment earnings.
- **Valuation and benchmark choices.** Private fund cash-flow benchmarks depend on reported interim net asset values and exit timing, which differ from daily public-equity total returns.

## Use in this repo

- **Reframes `GRID` as cyclical industrial equity.** Investors often market smart-grid infrastructure as defensive utility exposure. Andonov et al.'s finding that infrastructure delivers cyclical equity-like risk aligns with `GRID`'s 60%–65% Industrials weight and explains why `GRID` requires active drawdown control.
- **Motivates rate and duration pairings.** Because infrastructure equities do not act as automatic bond substitutes, pairing `GRID` with `TLT` or `GLD` tests whether external safe havens can offset its cyclical drawdowns.
