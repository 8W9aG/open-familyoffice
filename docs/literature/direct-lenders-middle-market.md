# Direct Lenders in the U.S. Middle Market

**Citation.** Tetiana Davydiuk (Johns Hopkins Carey), Tatyana Marchuk (BI Norwegian Business School), and Samuel Rosen (Temple University). "Direct Lenders in the U.S. Middle Market." *Journal of Financial Economics*, Volume 162, 2024. Earlier working versions circulated as "Direct Lending in the U.S. Middle Market." <https://ideas.repec.org/a/eee/jfinec/v162y2024ics0304405x24001478.html>.

**Status.** **used**: frames Business Development Company (BDC) credit substitution and middle-market lending risks in `docs/tickers/ARCC.md` and the `arcc-*` strategy family.

**Read.** Read via web search summaries of the published *Journal of Financial Economics* abstract and NBER/RePEc metadata on 2026-12-29. We did not read the full PDF or online appendices verbatim.

**Summary.**

- **Claim:** Business Development Companies (BDCs) act as direct substitutes for commercial bank loans to U.S. middle-market firms when bank credit supply contracts. BDC funding raises borrower employment and innovation through capital and managerial assistance.
- **Method:** The authors build a hand-collected panel of 53 BDCs from 2001 to 2023 (677 BDC-years). They match deal-level holdings to firm employment and patent records. They identify substitution with difference-in-differences tests around three exogenous shocks to bank credit supply, including post-2008 banking rules and a major finance-company failure. They use an instrumental-variable design to estimate real effects on borrower outcomes.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Core BDC panel (2001–2023) | 53 BDCs across 677 BDC-years |
| Post-shock credit supply (DiD) | BDC lending expands where traditional banks retrench |
| Loan pricing vs bank loans | Direct lenders charge higher interest rates for riskier middle-market borrowers |
| Borrower real outcomes (IV) | Statistically significant increases in employment growth and patenting activity |

**Where the claims go beyond the evidence.**

- **Public BDC selection.** SEC-reporting BDCs disclose full loan schedules, so the sample tracks public and reporting BDCs rather than private closed-end direct-lending funds.
- **Unpriced credit-cycle tail.** The 2001–2023 window includes 2008 and 2020, when federal liquidity programs backstopped credit markets quickly. A prolonged private-credit default cycle could alter both survival and real effects.
- **No equity-return test for BDC shareholders.** The paper studies borrower outcomes and lending volumes rather than net-of-fee public BDC stock returns or drawdown risk for equity investors.
- **Summary-only reading.** Exact point estimates for employment growth, patenting, and spread differentials are not verified from verbatim tables here.

**Use in this repo.**

- **Economic driver for `ARCC` and peer BDCs.** The paper documents the structural tailwind behind `ARCC`, `GBDC`, and `HTGC`: post-2008 bank regulation pushed middle-market corporate lending onto BDC balance sheets.
- **Regime implication for strategies.** Because BDCs step in when banks tighten, BDC equity returns tie closely to bank credit conditions, high-yield spreads (`HYG`, `JNK`), and short-rate levels (`DTB3`).
- **Scope boundary.** The paper does not test whether public BDC shares outperform public high-yield bonds or leveraged loans after drawdowns. Our `arcc-*` strategies test that question directly against `SPY`, `HYG`, `BKLN`, and `TLT`.
