# General Purpose Technologies 'Engines of Growth'?

## Citation

Timothy F. Bresnahan (Stanford University and NBER) and Manuel Trajtenberg (Tel Aviv University, NBER, and CEPR). "General Purpose Technologies 'Engines of Growth'?" *Journal of Econometrics*, Vol. 65, No. 1, pp. 83-108, January 1995. Also NBER Working Paper No. 4148 (August 1992). DOI: <https://doi.org/10.1016/0304-4076(94)01598-T>. No replication code accompanies this theoretical paper.

## Status

**used** — Provides the economic framework for AI compute as a general purpose technology and for co-invention cycles between `NVDA` and downstream hyperscalers (`docs/tickers/NVDA.md`).

## Read

Read on 2026-12-28 from published NBER and *Journal of Econometrics* records and web summaries. We did not read the full PDF proofs or technical derivations verbatim.

## Summary

- **Claim:** A small set of general purpose technologies drives long-run growth through downstream innovational complementarities, yet arm's-length markets produce too little and too late innovation.
- **Method:** Theoretical game-theoretic and macroeconomic growth model linking an upstream general purpose technology supplier (such as steam, electricity, or semiconductors) with multiple downstream application sectors. The model contrasts decentralized arm's-length contracting against coordinated investment and analyzes implications for R&D and productivity equations.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Three GPT criteria | Pervasiveness across sectors, inherent technical improvement, and innovational complementarities with user sectors |
| Macro feedback loop | Upstream GPT improvements raise downstream R&D productivity, creating economy-wide increasing returns to scale |
| Decentralized market equilibrium | Arm's-length coordination failures cause "too little, too late" innovation in both upstream and downstream sectors |
| Empirical growth accounting | Standard R&D equations must account for vertical spillovers from upstream GPT advances to downstream users |

## Where the claims go beyond the evidence

- **Theoretical coordination model.** The paper formalizes the GPT mechanism without testing it on firm-level equity returns or financial market cycles.
- **Abstracts from overinvestment booms.** While decentralized markets can underinvest early, public equity markets can also overshoot with synchronized capex booms and sudden inventory air pockets.
- **No quantitative timing rule.** The framework does not specify how long co-invention lags last or when downstream adoption peaks.

## Use in this repo

- **Explains `NVDA`'s vertical linkages.** `NVDA` sits at the upstream GPT core of AI compute while hyperscalers (`MSFT`, `AAPL`, `QQQ`) and grid builders (`GEV`, `PWR`, `GRID`) build downstream applications and power infrastructure (`docs/tickers/NVDA.md`).
- **Pairs with semiconductor learning and supply-chain papers.** Complements [Semiconductor Learning Spillovers](semiconductor-learning-spillovers.md) and [Technological Revolutions and Stock Prices](technological-revolutions-stock-prices.md) by tying hardware cycles to downstream co-invention waves.
- **Motivates cross-stack rotation tests.** Vertical co-invention lags motivate testing relative-strength duels between upstream silicon (`NVDA`), wafer foundry (`TSM`), cloud buyers (`MSFT`), and physical grid infrastructure (`GRID`, `PWR`).
