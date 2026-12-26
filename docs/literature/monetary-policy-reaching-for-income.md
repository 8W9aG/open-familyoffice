# Monetary Policy and Reaching for Income

**Citation.** Kent Daniel (Columbia Business School and NBER), Lorenzo Garlappi (Sauder School of Business, University of British Columbia), and Kairong Xiao (Columbia Business School). "Monetary Policy and Reaching for Income." *The Journal of Finance*, Vol. 76, No. 3, June 2021, pp. 1145–1193. DOI: [10.1111/jofi.13004](https://doi.org/10.1111/jofi.13004). NBER Working Paper 25344.

**Status.** **used** — motivates `SPYD` interest-rate and monetary-policy rotation strategies, closes `#2707`, and supports [docs/tickers/SPYD.md](../tickers/SPYD.md).

**Read.** Read on 2026-12-27 via web search of the published abstract, NBER working paper summary, and RePEc metadata. The full journal PDF, empirical tables, and online appendix remain unread. Numbers below come from the published abstract and secondary summaries and carry that caveat.

## Summary

- **Claim.** Low interest rates push income-focused investors out of safe bonds and into high-dividend stocks and high-yield funds. Investors treat regular dividend payouts as a commitment device to limit consumption, so rate cuts raise demand and prices for high-dividend equities.
- **Method.** The authors combine a theoretical asset-pricing model with empirical tests on US household brokerage portfolios, mutual fund flows, and equity returns. The model uses quasi-hyperbolic time preferences to explain why households follow a "living off income" rule rather than selling principal. Empirically, they measure how changes in the federal funds rate affect portfolio tilts, mutual fund inflows, and the relative valuation of high-dividend stocks.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Household portfolio tilt | US brokerage accounts, low-rate regimes | Low policy rates raise household holdings of high-dividend stocks and high-yield bond funds | Published abstract |
| Demographic heterogeneity | US households by income reliance | Reaching-for-income flows concentrate in older and retired investors who consume dividends | NBER summary |
| Mutual fund flows | US equity and income mutual funds | Lower federal funds rates drive persistent inflows into high-dividend funds | Published abstract |
| Relative price pressure | US cross-section of dividend yields | A 1 percentage point drop in the federal funds rate lifts relative demand and valuation of high-dividend assets over multi-year horizons | Secondary summary |

## Where the claims go beyond the evidence

- **Overlapping duration channel.** High-dividend stocks concentrate in utilities, REITs, and consumer staples, which also respond to discount-rate changes through fundamental cash-flow duration and refinancing costs. Separating behavioral reaching for income from rational duration sensitivity is difficult in aggregate ETF returns.
- **Pre-ETF and zero-rate sample.** Much of the empirical sample predates modern zero-commission ETFs and the 2022–2024 rate-hiking cycle, when money-market funds again offered 4% to 5% risk-free yields.
- **No net trading rule.** The paper studies portfolio tilts, flows, and multi-year valuation shifts rather than a point-in-time switching rule net of spreads and dividend taxes.
- **Unverified table precision.** Without the full PDF, exact regression t-statistics, impulse-response lags, and subsample stability across ETFs remain unchecked.

## Use in this repo

- **Direct test on `SPYD` and rates.** The reaching-for-income channel predicts that `SPYD` gains relative to `SPY` or `VGT` when policy rates and Treasury yields fall. It also predicts `SPYD` lags when risk-free yields compete with its 4.5% dividend yield. We test this directly against `fred.DTB3`, `fred.DGS10`, `SPY`, and `TLT` in the `SPYD` strategy suite.
- **Complements behavioral dividend literature.** This paper links macro policy rates to the micro-level behavioral bias documented in [dividend-disconnect.md](dividend-disconnect.md) and the valuation cycles in [catering-theory-dividends.md](catering-theory-dividends.md).
- **Closes `#2707`.** Resolves the open literature issue opened by [docs/tickers/SPYD.md](../tickers/SPYD.md) section 5 and section 8.
