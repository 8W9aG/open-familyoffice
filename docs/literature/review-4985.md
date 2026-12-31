# Asset Pricing in the Dark: The Cross Section of OTC Stocks

## Citation

Andrew Ang, Assaf A. Shtauber and Paul C. Tetlock. Review of Financial Studies 26(12), 2985–3028, December 2013. [Asset Pricing in the Dark: The Cross Section of OTC Stocks](https://www.nber.org/system/files/working_papers/w19309/w19309.pdf#page=2).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read NBER working paper 19309, including data construction, liquidity comparisons and trading cost analysis on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Over-the-counter stocks exhibit a larger illiquidity premium and weaker momentum than listed stocks.

**Method.** The authors compare portfolios by nontrading frequency, volume, volatility and other characteristics. They use institutional ownership as a proxy for investor composition.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 1977–2008 | 6,668 OTC firms |
| Firms above $1 million capitalization | Over 80% also traded on exchanges at some time |
| Low nontrading groups, OTC / listed | Bid and ask spreads of 6.3% / 4.6% |
| Typical monthly investor cost estimate | Below 50 basis points |
| Momentum premium | Roughly one third of the listed premium |

## Where the claims go beyond the evidence

**Trading frequency.** Typical investor turnover cannot price an active strategy. Stale marks and selection into listing can distort comparisons. Ownership measures cannot identify overconfidence directly.

## Use in this repo

**Connection.** `docs/tickers/ATRM.md` cites this distinction. Historical coverage in `registry/datasets/alpha-vantage-prices.yaml` requires checks for ticker changes and stale quotes.

**Test.** Separate missing prices from observations without trades. Match size and listing history, then recompute net returns with executable quotes and a participation cap.
