# Financing biomedical innovation

**Citation.** Andrew W. Lo and Richard T. Thakor (MIT Sloan School of Management and University of Minnesota). "Financing Biomedical Innovation." *Annual Review of Financial Economics*, Vol. 14, pp. 231–270, November 2022. [DOI 10.1146/annurev-financial-031721-081537](https://doi.org/10.1146/annurev-financial-031721-081537).

**Status.** **used**. The report [IBB](../tickers/IBB.md) and our macro-regime strategies use this review's analysis of external financing frictions, funding cycles, and credit-spread sensitivity in biomedical equities.

**Read.** Read on 2026-12-25 via web search summaries of the *Annual Review of Financial Economics* article and NBER working-paper abstracts. Individual review figures and full citation tables remain unread.

**Summary.**

- **Claim:** Drug development requires long horizons, heavy cash burn, and high scientific uncertainty. These traits amplify capital-market frictions and make biotech valuations acutely sensitive to external financing conditions, interest rates, and credit availability.
- **Method:** The authors synthesize corporate finance, health economics, and asset-pricing studies on biomedical R&D productivity and external equity financing. They also review asymmetric information and portfolio securitization ("megafunds").
- **Findings, as the source reports them:**

| Theme | Setting | Reported conclusion |
| :--- | :--- | :--- |
| R&D productivity trend | Approved drugs per billion dollars spent | Exponential multi-decade decline |
| Financing dependence | Pre-revenue biotech firms | Heavy reliance on external equity |
| Market frictions | Scientific opacity and binary trial risk | Severe funding gaps in tight markets |
| Risk-pooling mechanism | Diversified drug-trial portfolios | Reduces idiosyncratic risk via pooling |

**Where the claims go beyond the evidence.**

- **Survey rather than new empirical test.** The article reviews prior papers and models instead of testing a new trading rule on out-of-sample equity returns.
- **Megafund assumptions.** Securitized drug-development vehicles rely on low cross-trial correlation, which can break down when shared biological pathways or regulatory standards fail simultaneously.
- **Policy and pricing shifts.** The review predates full implementation of the Inflation Reduction Act drug-price negotiations, which alter cash-flow horizons for commercial biopharma.

**Use in this repo.**

- **Motivates rate and credit filters on IBB.** Because early-stage and growth biotech relies on external capital, widening high-yield credit spreads (`BAMLH0A0HYM2`), tightening financial conditions (`NFCI`), or rising long-term real yields (`DFII10`) should compress biotech multiples.
- **Explains IBB's structural buffer.** Modified market-cap weighting tilts `IBB` toward self-funded commercial leaders (`AMGN`, `GILD`, `REGN`), reducing financing-cliff risk relative to `XBI` during credit squeezes.
- **Connects to existing R&D literature.** Extends [rd-stock-valuation.md](rd-stock-valuation.md) and [misvaluing-innovation.md](misvaluing-innovation.md) from accounting mispricing to capital-supply cycles.
