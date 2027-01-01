# Spot Bitcoin ETFs: The Struggle Was Worth It

**Citation.** Andrew M. Hornback and Robert E. Whaley (Owen Graduate School of Management, Vanderbilt University). "Spot Bitcoin ETFs: The Struggle Was Worth It". *Financial Analysts Journal* 81(2), 2025, pp. 39–50. [doi.org/10.1080/0015198X.2025.2458054](https://doi.org/10.1080/0015198X.2025.2458054). The published metadata links no public code repository.

**Status.** **used**. The paper documents the fee, roll-cost, and tracking-error gap between US spot Bitcoin ETFs such as `IBIT` and futures-based Bitcoin ETFs such as `BITO`. That gap underpins our ticker report (`docs/tickers/IBIT.md`) and our `ibit-*` strategy suite.

**Read.** Read on 31 December 2026 via web search of the *Financial Analysts Journal* abstract, Taylor & Francis listing, and RePEc index records. The full paywalled PDF and its tables were not read verbatim. Numbers below come only from the published abstract and verified index summaries.

**Summary.**

- **Claim.** US spot Bitcoin ETFs gathered more than $75 billion in new assets during their first year after 11 January 2024. They outperformed Bitcoin futures and futures-based ETFs by removing futures roll drag and compressing sponsor fees to 19–25 basis points.
- **Method.** Empirical first-year evaluation of the US spot Bitcoin ETF cohort launched on 11 January 2024. The authors compare asset growth, sponsor fees, turnover, and return tracking against spot Bitcoin, CME Bitcoin futures, and futures-based ETFs. They also review the SEC approval timeline.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| First-year new AUM | US spot Bitcoin ETF cohort, 2024 | > \$75 billion |
| Major-fund sponsor fees | Large US spot Bitcoin ETFs, 2024 | 19–25 bps/yr |
| Performance vs futures ETFs | First year post-11 Jan 2024 | Removes contango roll drag |
| Tracking discrepancies | Spot ETF close vs 24/7 spot BTC | Expense ratio plus closing-time mismatch |

**Where the claims go beyond the evidence.**

- **One-year bull-market window.** The study covers only the first twelve months after launch in 2024. That window saw persistent net inflows and rising Bitcoin prices, with no sustained redemption cycle like 2026Q4.
- **Fee waivers mask long-run cost.** Promotional fee waivers during 2024 lowered realised expense ratios below stated prospectus fees. Long-run net tracking depends on post-waiver sponsor fees and trading spreads.
- **Closing-time basis is not arbitrage-free.** Measuring daily ETF returns at the 16:00 New York equity close against 24/7 spot prices creates weekend and overnight gaps that retail holders still bear.
- **Paywalled tables unread.** Exact per-fund tracking-error standard deviations and turnover ratios were not verified from the full PDF.

**Use in this repo.**

- **Direct wrapper choice for `IBIT` vs `BITO`.** Our registry tracks both `BITO` (futures ETF, `registry/tickers/BITO.yaml`) and `IBIT` (spot ETF, `registry/tickers/IBIT.yaml`). Hornback and Whaley show why spot wrappers avoid the futures roll drag that hurts `BITO`.
- **Short history constraint.** Because `IBIT` launched on 11 January 2024, any `ibit-*` backtest spans roughly three years. We must treat `IBIT` strategies as short-sample evaluations alongside eleven-year `BTC-USD` tests (`docs/tickers/BTC-USD.md`).
- **Closing-time mismatch in cross-asset tests.** Because `IBIT` trades on Nasdaq equity hours alongside `GLD`, `VGIT`, `VGSH`, and `GOVT`, daily cross-asset rebalancing avoids the weekend timestamp gap present in 24/7 `BTC-USD`.
