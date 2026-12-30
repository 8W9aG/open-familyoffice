# What Drives the Market Value of Firms in the Defense Industry?

**Citation.** Gunther Capelle-Blancard (University of Paris 1 Pantheon-Sorbonne) and Nicolas Couderc (University of Paris 1 Pantheon-Sorbonne). "What Drives the Market Value of Firms in the Defense Industry?" *Review of Financial Economics*, Vol. 17, No. 1, pp. 14–32, 2008. DOI: [10.1016/j.rfe.2007.02.001](https://doi.org/10.1016/j.rfe.2007.02.001).

**Status.** **used** — links defense-firm stock jumps to contract bids, mergers, earnings, and conflict shocks in `docs/tickers/XAR.md` and `xar-*` strategies.

**Read.** Read bibliographic metadata, sample scope, GARCH event-study design, and qualitative findings via web search summaries on 2026-12-30. We did not inspect the full PDF or event tables verbatim.

## Summary

- **Claim:** Defense-contractor share prices react both to standard corporate news and to sector-specific catalysts such as contract bids, mergers, and geopolitical conflicts.
- **Method:** Capelle-Blancard and Couderc examine the 58 largest publicly listed global defense firms from 1995 through 2005. They identify statistically significant abnormal daily returns with GARCH-type models and match each jump to public news announcements.
- **Findings, as the source reports them:**

| Dimension | Setting | Reported finding |
| --- | --- | --- |
| Sample panel | Global listed defense firms, 1995–2005 | 58 largest companies |
| Abnormal-return screen | Daily stock returns | GARCH-type event identification |
| Routine equity catalysts | Firm-level releases | Earnings and analyst recommendations drive jumps |
| Sector-specific catalysts | Procurement and geopolitics | Contract awards, bids, rumors, M&A, and conflicts |

## Where the claims go beyond the evidence

- **Pre-2006 sample window.** The 1995–2005 dataset predates modern autonomous drones, commercial space launch suppliers, and post-2022 NATO rearmament cycles.
- **Large-firm selection.** Studying the 58 largest global defense firms underrepresents smaller tier-2 and tier-3 aerospace subcontractors held in equal-weighted baskets like `XAR`.
- **Retrospective news matching.** Tracing news backward from large return days explains realized jumps better than it predicts future returns out of sample.

## Use in this repo

- **Explains idiosyncratic dispersion inside `XAR`.** Contract awards, bid rumors, and M&A create firm-specific jumps across aerospace names, which equal-weighting diversifies relative to mega-cap primes.
- **Supports volatility-controlled exposure.** Conflict shocks and procurement surprises produce sudden volatility bursts, backing volatility-managed trend and calm-VIX filters on `XAR`.
- **Grounds `docs/tickers/XAR.md` Section 5.** Complements [Does Geopolitical Risks Predict Stock Returns and Volatility of Leading Defense Companies?](geopolitical-risk-defense-volatility.md) and [Using Stock Returns to Identify Government Spending Shocks](defense-stock-fiscal-shocks.md).
