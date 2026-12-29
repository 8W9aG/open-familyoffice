# The closed-end fund rule on business development companies (2026-12-30)

A business development company (BDC) is a listed fund that lends to private companies. Its shares trade above or below its net asset value, as a closed-end fund's do. The rule `closed-end-fund-discounts-within-type` is the pool's best single rule, and its funds are not BDCs. This page tests it on them. It is fixed before any price is read.

## The data

- **The funds:** every BDC on the NYSE or Nasdaq since 2010 that I can name, with those that merged or closed. The list is in the result.
- **Net asset value:** the value a share in each quarter's 10-Q and 10-K, from the SEC's structured data. It counts from the day after the filing. A corrected value counts from its own filing.
- **Prices:** Alpha Vantage, with dividends.

## The rule BD1

- **The score:** log(price / last known net asset value), in standard deviations from its own mean over the past 252 days. At least 120 days are needed.
- **The book, each week at the last close:** long the fifth with the lowest scores, short the fifth with the highest. A position closes when its score crosses the middle of the group. All BDCs are one group. At least 15 are needed.
- **Limits:** a price of USD 2 or more, and USD 500,000 a day.
- **Size:** equal weights, each side at 50% of the capital. A position trades only when it is more than half of its target away from it, as in the parent rule.
- **The trade** is at the close of the session after the score.
- **Costs:** spreads fitted as in `lock-up-expiry.md`, 5 basis points a trade, and 3% a year to borrow.
- **Pass, all needed:** a monthly Sharpe ratio of +0.5 or more from 2018, a t of 2 or more from 2010, and a return above 0 from 2023.
- **Also reported:** a fee of 6%, twice the spreads, and the correlation with the parent rule.

## Limits known before the test

- **The value is up to four months old.** A closed-end fund gives one each day. A fall in the price before a write-down looks cheap, and it is not.
- **Few funds:** about 45 at a time, so 9 on each side.
- **They move together,** so the market is hedged only by the two sides being equal.
