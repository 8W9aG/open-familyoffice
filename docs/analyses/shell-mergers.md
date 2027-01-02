# Selling short the companies that listed through a SPAC (2026-12-30)

A SPAC is a listed shell that buys a private company. LU3 (`lock-up-expiry.md`) sells new listings short from day 100 to day 200. Most companies that came through a SPAC are not in it, because the shell listed years before. This page tests the same rule on them. It is fixed before any price is read.

## Why it should pay

- **The same reasons as for LU3:** hopeful buyers, reports that disappoint, and few shares to borrow.
- **More supply:** the sponsors, the private investors and the holders of warrants can sell some months after the merger.
- **It is known to happen.** Klausner, Ohlrogge and Ruan (2022) report heavy losses after the mergers of 2019 and 2020. So a part of this test lies in their sample, and the years from 2021 are the better proof.

## The rule DS1

- **The event:** a form 8-K with item 5.06, "Change in Shell Company Status", from the SEC's full-text search. The day is the one that the form reports. The first such form of a company counts.
- **The stocks:** those with prices at Alpha Vantage, except the ones that LU3 traded.
- **Everything else is LU3's,** with the event in place of the listing: short at the first session on or after day 100, out at day 200, 5% each, at most 20 open. A price of USD 5 or more, USD 2 million a day, and a volatility of 25% or more. The fee comes from the options, is at most 20% a year, and is charged. The hedge is in IWM and QQQ, and reads only returns after the event.
- **The days 100 to 200 aren't tuned here.** They are LU3's.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more, a mean return above 0 by two standard errors, and a return above 0 from 2023.
- **Also reported:** twice the fees, twice the spreads, the stocks left out, the correlation with LU3, and the pool with it.

## Limits known before the test

- **The mergers come in one wave.** Most were completed from 2020 to 2023, so few independent months exist.
- **Fees are high** in these stocks, so the limit of 20% can leave out most of them.
- **A foreign company** files no form 8-K, so it isn't in the list.

## The result of DS1: it fails (2026-12-30)

The list has 1,675 companies with an 8-K of item 5.06 since 2010. Most are tiny shells. Prices at day 100 exist for 353, and 142 of those pass the limits on price, volume and volatility. LU3 already traded 21 of them, one has another company's prices, and one is there twice. That leaves 119, of which 84 have a fee.

| | From 2018 | From July 2021 | From 2023 | Trades | Mean gain before costs |
|---|---|---|---|---|---|
| **DS1** | **+0.63** (t 1.9) | +0.53 | **-0.32** | 62 | +20.4% (se 5.0%) |
| Twice the fees | +0.60 | +0.50 | -0.32 | 62 | |
| Twice the spreads | +0.62 | +0.52 | -0.32 | 62 | |

- **It fails two of the three conditions.** The t is under 2, and the return from 2023 is below 0.
- **The effect is large, but it is one wave.** 50 of the 62 trades opened in 2021, and that year gave +63% of the capital. The next years had few mergers, and one loss of 200% of its position (2024) took back more than their gains.
- **It is not a new source.** Its monthly correlation with LU3 since 2020 is +0.47.
- **The stocks left out fell as much:** 23% for those with no fee, and 19% for those with a fee over 20%.
- **So it does not join the pool.** It could earn again in the next wave of mergers.
