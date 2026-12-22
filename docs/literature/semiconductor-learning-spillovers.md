# Learning-by-Doing Spillovers in the Semiconductor Industry

**Citation.** Douglas A. Irwin (University of Chicago Graduate School of Business) and Peter J. Klenow (University of Chicago Graduate School of Business). "Learning-by-Doing Spillovers in the Semiconductor Industry". *Journal of Political Economy* 102(6), December 1994, pp. 1200–1227. [doi.org/10.1086/261968](https://doi.org/10.1086/261968).

**Status.** **Planned.** Provides the industrial-organization foundation for semiconductor memory strategies (`sndk-memory-wfe-pairs`, `sndk-semi-vol-managed-trend`) and `docs/tickers/SNDK.md` by explaining why memory production consolidates into a high-fixed-cost oligopoly.

**Read.** Read on 2026-12-22 from the published abstract and RePEc/ResearchGate bibliographic summaries. The publisher gates the journal PDF, so we did not inspect exact regression standard errors verbatim.

## Summary

**Claim.** Semiconductor memory producers experience steep internal learning curves (~20% cost drop per output doubling). Internal learning is three times stronger than rival spillovers, driving dynamic scale concentration.

**Method.**

- **Sample.** Quarterly firm-level production and pricing data across seven generations of DRAM memory chips from 1974 to 1992.
- **Model.** Structural dynamic oligopoly model estimating internal learning-by-doing, cross-firm spillovers (domestic vs. foreign), and intergenerational spillovers across chip nodes.

**Findings, as the source reports them.**

| Parameter | Reported figure | Setting |
| --- | --- | --- |
| Average learning rate | ~20% cost drop per output doubling | Seven DRAM generations, 1974–1992 |
| Internal vs. external learning | 3x stronger from own output | Firm-level vs. rival cumulative output |
| Cross-border spillovers | Equal to domestic spillovers | International vs. domestic firms |
| Intergenerational spillovers | Weak | Older to newer DRAM generations |

## Where the claims go beyond the evidence

- **DRAM vs. 3D NAND:** The study covers planar DRAM from 1974 to 1992, not modern 3D NAND flash like Sandisk's BiCS10 chips. Vertical layer scaling and joint-venture fabs alter modern unit economics.
- **No equity return test:** This is an industrial-organization paper. It does not test stock-return predictability or trading rules directly.
- **Modern fab consolidation:** Today's memory market has far fewer producers than in 1974–1992, changing strategic capacity discipline relative to the paper's era.

## Use in this repo

- **Structural anchor for `SNDK`:** Explains why Sandisk anchors nearly all wafer supply in its 49.9% Flash Ventures joint venture with Kioxia through 2034. Steep internal learning and massive fab fixed costs make short-run supply inelastic, amplifying ASP swings.
- **Relative-value motivation:** Because wafer-fab equipment suppliers (`LRCX`, `AMAT`) sell tools across generations without carrying memory-chip inventory risk, pairing memory producers (`SNDK`, `MU`) against equipment peers (`sndk-memory-wfe-pairs`) isolates cyclical ASP overshoot.
