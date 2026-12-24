# Innovation and Informed Trading: Evidence from Industry ETFs

**Citation.** Shiyang Huang (University of Hong Kong), Maureen O'Hara (Cornell University), and Zhuo Zhong (University of Melbourne). "Innovation and Informed Trading: Evidence from Industry ETFs." *The Review of Financial Studies*, Vol. 34, No. 3, March 2021, pp. 1280–1316. DOI: `https://doi.org/10.1093/rfs/hhaa077`. The journal page links no public code archive.

**Status.** **used** — Shows how informed investors use industry ETFs to hedge sector risk while trading single-stock news, linking ETF flows to constituent price discovery. It motivates `docs/tickers/SOXX.md`, `soxx-nvda-breadth-confirmation`, and `soxx-wfe-equipment-lead`.

**Read.** Read on 2026-12-24 through published journal abstract and working-paper summaries. The main mechanism, difference-in-difference design, and directional results come from indexed summaries. Full regression tables and sub-sample appendices were not read verbatim.

## Summary

- **Claim.** Industry exchange-traded funds (IETFs) let informed investors hedge away industry-wide risk while taking larger long bets on individual constituent stocks. As a result, IETFs improve firm-level price discovery and reduce post-earnings-announcement drift.
- **Method.** The authors combine U.S. industry ETF short-interest data, institutional 13F hedge-fund holdings, and quarterly earnings surprises across U.S. equities. They run difference-in-difference tests around industry ETF inception dates to measure changes in post-earnings-announcement drift (PEAD). They also test whether IETF short interest predicts future IETF returns.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Long-stock / short-ETF hedging | Hedge-fund 13F filings and IETF short interest | IETF short interest rises alongside hedge-fund buying of member stocks before positive earnings surprises |
| IETF return predictability | Cross-section of industry ETF short interest ratios | Higher IETF short interest positively predicts future IETF returns as hedging pressure reverses |
| Informational efficiency | Difference-in-difference around IETF inception | Post-earnings-announcement drift declines significantly, especially for stocks with high industry beta |

## Where the claims go beyond the evidence

- **No daily short-interest feed.** Standard U.S. short-interest disclosures arrive twice a month, so short-horizon timing of hedging reversals is coarse without proprietary stock-loan feeds.
- **Concentration regime shift.** Modern semiconductor ETFs (`SOXX`, `SMH`) hold top weights between 8% and 20% in single mega-cap firms. Hedging a single stock with a 15%-weighted ETF leaves less pure diversification than in equal-weighted industries.
- **Gross vs. net tradability.** Positive short-interest predictability before borrow fees and rebalancing costs does not establish a net-of-cost strategy on daily data.

## Use in this repo

- **Explains `SOXX`'s role in institutional books.** `SOXX` is not only a directional bet on chips. Hedge funds short `SOXX` against single-name semiconductor longs (`NVDA`, `AMD`, `MU`, `AVGO`), linking constituent breadth to ETF flows.
- **Connects to existing PEAD and diffusion work.** Our repo already tests S&P 100 earnings drift (`pead-sp100-sue`) and intra-industry diffusion (`docs/literature/industry-information-diffusion.md`). `soxx-nvda-breadth-confirmation` and `soxx-wfe-equipment-lead` test whether upstream equipment (`AMAT`, `LRCX`) or bellwether (`NVDA`) confirmation improves `SOXX` trend timing.
- **Data gap.** The store does not hold bi-weekly ETF short-interest ratios. Testing the paper's exact IETF short-interest reversal signal requires adding FINRA short-interest data.
