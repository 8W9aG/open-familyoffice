# Market Underreaction to Open Market Share Repurchases

**Citation.** David Ikenberry (Rice University), Josef Lakonishok (University of Illinois at Urbana-Champaign), and Theo Vermaelen (INSEAD). "Market Underreaction to Open Market Share Repurchases". *Journal of Financial Economics* 39(2–3), October–November 1995, pp. 181–208. [doi.org/10.1016/0304-405X(95)00826-Z](https://doi.org/10.1016/0304-405X(95)00826-Z).

**Status.** **Used.** `share-count-shrink-sp100` (a `candidate` strategy in `registry/strategies/`) implements net share-count reduction on the S&P 100 based on this paper. We also combine it with asset-growth discipline in `sp100-buyback-capex-discipline` for `SNDK`'s USD 20 billion buyback program.

**Read.** Read on 2026-12-22 from the published abstract and NBER/RePEc bibliographic summaries. The publisher gates the journal PDF, so we did not inspect exact sub-period tables verbatim.

## Summary

**Claim.** Stocks announcing open-market share repurchase programs earn positive abnormal returns over the following four years because investors initially underreact to the undervaluation signal.

**Method.**

- **Sample.** U.S. firms announcing open-market share repurchase programs between 1980 and 1990.
- **Horizons.** Announcement-window returns plus four-year buy-and-hold abnormal returns across book-to-market quintiles.
- **Benchmark.** Size- and book-to-market-matched reference portfolios.

**Findings, as the source reports them.**

| Setting | Reported direction | Notes |
| --- | --- | --- |
| Announcement window | Positive initial reaction | Modest relative to subsequent multi-year drift |
| Four-year post-announcement drift | Positive abnormal returns | Strongest in high book-to-market ("value") repurchasers. Exact table unverified from gated PDF |

## Where the claims go beyond the evidence

- **Announcement vs. actual execution:** An open-market buyback authorization is not a binding commitment, and firms can cancel or delay purchases during downturns.
- **Value-factor overlap:** Much of the four-year abnormal return concentrates in high book-to-market stocks, overlapping with the Fama-French HML factor.
- **Pre-1990 sample:** Corporate payout norms shifted heavily toward buybacks after 1990. Stock-based compensation now offsets gross repurchases in many technology firms.

## Use in this repo

- **Existing candidate rule:** `share-count-shrink-sp100` measures net year-over-year fall in `sec-xbrl` diluted shares on the S&P 100. It holds `candidate` status (net Sharpe 0.81 vs. 0.76 for 1/N).
- **Application to `SNDK`:** Sandisk authorized USD 20 billion in buybacks in 2026 and spent USD 5.0 billion in Q1 fiscal 2027. Shares fell roughly 3.9% in six months. Pairing share-count shrink with asset-growth restraint tests whether capital discipline offsets memory-cycle risk.
- **Split adjustment:** Any XBRL share-count rule must align pre- and post-split share bases across events like `SNDK`'s 8-for-1 split on 2026-11-20.
