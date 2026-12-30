# Competition in Two-Sided Markets

## Citation

Mark Armstrong (University College London). "Competition in Two-Sided Markets." *The RAND Journal of Economics*, Vol. 37, No. 3, Autumn 2006, pp. 668–691. DOI: [10.1111/j.1756-2171.2006.tb00037.x](https://doi.org/10.1111/j.1756-2171.2006.tb00037.x).

## Status

**used.** This paper formalizes the competitive-bottleneck model of multi-sided platforms. It grounds the analysis of Google Search, Android, and YouTube distribution power in [GOOG](../tickers/GOOG.md).

## Read

Read on 2026-12-30 from the published abstract, model structure, and verified academic summaries of the Autumn 2006 *RAND Journal of Economics* article. We did not read the full PDF proofs verbatim, so we report only verified model setups and qualitative propositions.

## Summary

- **Claim:** Equilibrium prices on competing two-sided platforms depend on cross-group externalities, fee structure (lump-sum versus per-transaction), and whether each side single-homes or multi-homes. When one side single-homes and the other multi-homes, each platform becomes a competitive bottleneck over its exclusive users.
- **Method:** Industrial-organization game-theoretic models across three regimes: monopoly platform, competing platforms with two-sided single-homing, and competing platforms with one-sided multi-homing (competitive bottlenecks).
- **Findings, as the source reports them:**

| Regime | Homing structure | Pricing outcome |
| --- | --- | --- |
| Monopoly platform | Single platform controls both sides | Subsidizes the side with larger cross-group externalities |
| Two-sided single-homing | Both sides pick one platform | Platform competition lowers prices on both sides |
| Competitive bottleneck | One side single-homes, the other multi-homes | Platforms compete fiercely for single-homers and charge monopoly fees to multi-homers |
| Fee structure | Per-transaction versus lump-sum fees | Per-transaction fees soften competition relative to lump-sum membership fees |

## Where the claims go beyond the evidence

- **Symmetric two-platform baseline:** The core bottleneck theorems assume symmetric competing platforms with linear Hotelling differentiation. They do not model an asymmetric dominant incumbent.
- **No dynamic switching costs or AI substitution:** The static model omits habit formation, default browser placement, and generative-AI interfaces. These forces change user single-homing behavior over time.
- **Pure theory:** The paper derives equilibrium pricing formulas without empirical estimation on advertising or software-platform data.

## Use in this repo

- **Explains Alphabet's distribution spending:** In Google Search and Android, end-users largely single-home on a default search bar while advertisers multi-home across channels. Under Armstrong's bottleneck model, platforms spend billions to win single-homing users and recover that spend from advertisers.
- **Frames antitrust remedies:** US court orders barring exclusive default search payments directly target the single-homing mechanism that sustains the bottleneck ([GOOG](../tickers/GOOG.md)).
- **Extends existing platform literature:** Complements [Platform Competition in Two-Sided Markets](platform-competition-two-sided-markets.md) by adding multi-homing and competitive-bottleneck pricing.
