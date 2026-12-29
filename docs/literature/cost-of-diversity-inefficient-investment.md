# The Cost of Diversity: The Diversification Discount and Inefficient Investment

**Citation.** Raghuram Rajan (University of Chicago), Henri Servaes (London Business School), and Luigi Zingales (University of Chicago and NBER). "The Cost of Diversity: The Diversification Discount and Inefficient Investment," *The Journal of Finance*, Vol. 55, No. 1, February 2000, pp. 35–80, DOI `10.1111/0022-1082.00200`. NBER working paper record: <https://www.nber.org/papers/w6368>.

**Status.** **used**: explains how diverse multi-segment capital allocation creates a valuation discount in conglomerates like `TXT` and frames Textron's November 2026 Industrial divestiture in `docs/tickers/TXT.md`.

**Read.** Read on 2026-12-29 from the NBER working-paper abstract, journal bibliographic record, and secondary summaries. We did not inspect the full PDF tables or proofs verbatim. Qualitative findings and sample windows below come from published summaries.

## Summary

- **Claim**: Internal capital markets in diversified firms misallocate funds toward weaker divisions when division investment opportunities diverge. That misallocation increases with divisional diversity and drives the conglomerate valuation discount.
- **Method**: The authors build a capital-budgeting model where headquarters holds weak power over division managers. Headquarters transfers resources to weaker divisions to curb rent-seeking. They test the model on a Compustat panel of U.S. multi-segment firms from 1979 to 1993. Their metrics include asset-weighted diversity of divisional Tobin's q, relative investment ratio (RINV), relative value added (RVA), and Berger-Ofek excess value (EXVAL).
- **Findings, as the source reports them**:

| Finding | Setting | Direction |
| :--- | :--- | :--- |
| Capital transfer distortion | High-diversity U.S. conglomerates, 1979–1993 | Funds flow from high-q to low-q divisions |
| Diversity versus RVA | Cross-section of multi-segment firms | Higher diversity reduces RVA |
| RVA versus excess value | Panel regressions on EXVAL | Lower RVA predicts deeper valuation discount |

## Where the claims go beyond the evidence

- **Endogenous diversification**: Later work (Campa and Kedia, 2002, and Villalonga, 2004) shows that firms choosing to diversify often traded at discounts beforehand. Cross-sectional regressions therefore overstate causal value destruction.
- **Compustat segment reporting noise**: Pre-1997 SFAS 14 segment disclosures gave managers discretion over segment boundaries, introducing measurement error in imputed Tobin's q and divisional investment.
- **No trading strategy test**: The paper measures cross-sectional valuation levels rather than tradable stock-return alpha from divestitures or narrowing diversity.
- **Sample ends in 1993**: Modern activist investors and private-equity carve-outs discipline internal capital markets more aggressively than in the 1980s.

## Use in this repo

- **Pairs with Berger and Ofek (1995)**: Extends [diversification-discount-firm-value.md](diversification-discount-firm-value.md) by isolating divisional diversity as the mechanism behind inefficient internal capital allocation.
- **Frames `TXT`'s structural pivot**: Textron combined high-margin aerospace and defense (Textron Aviation, Bell, Textron Systems) with automotive fuel tanks and specialized vehicles (Industrial). Its November 18, 2026 agreement to sell the Industrial segment directly reduces divisional diversity.
- **Portfolio design lesson**: Multi-segment valuation discounts do not automatically imply positive single-stock alpha on their own. Any strategy trading `TXT` around peers (`PPA`, `XLI`, `LMT`, `RTX`) must still pass full-history cost and multiple-testing gates.
