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

## First look: it passes, on a part of the data (2026-12-30)

**A deviation.** The SEC's structured data for these funds starts in November 2022, and its older values reach back to 2019. So this run has only the funds that were alive in late 2022, and it starts in July 2019. A value from an old period counts 50 days after the period, or 75 days for a 10-K.

| | From July 2019 | t | From July 2021 | From 2023 |
|---|---|---|---|---|
| **BD1** | **+1.12** | 3.1 | +0.87 | +0.54 |
| Fee of 6% a year | +0.85 | 2.3 | +0.57 | +0.25 |
| Twice the spreads | +0.82 | 2.2 | +0.55 | +0.28 |

The correlation with the parent rule is +0.32. The year 2020 gave +21.7%, of 6.4% a year on average.

**This does not count as a pass.** A fund that got cheap and then closed before late 2022 is missing, and the rule buys cheap funds. So the result can be flattered.

## The full test, fixed before the older values are read

- **The values:** read from the text of each 10-Q and 10-K since June 2009, on the day after its filing. The first number after "net asset value per share" is the value. The structured data checks the reader where both exist.
- **The funds that left:** American Capital, American Capital Senior Floating, MCG, THL Credit, Alcentra, Garrison, Full Circle, Harvest, Oaktree Strategic Income, Solar Senior, MVC, NGP/OHA, Corporate Capital Trust, Harris & Harris, Keating/Crossroads, and Medallion while it was a BDC (to April 2018). Medley, Capitala, KCAP, Triangle, Fifth Street and TICC live on under new names.
- **The rule, the costs and the conditions are BD1's,** with no change. The years from 2010 to June 2019 were not seen.
- **One more condition:** the ratio before July 2019 must be above 0.

## The full test: BD1 fails, by a little (2026-12-30)

It ran once, on 67 funds and about 31 at a time. The reader took a value from 2,803 of 2,838 filings. Where the structured data has the same period, 86% of the values are equal and 89% are within 3%. Three of the funds that left have no prices (Alcentra, THL Credit and Solar Senior), and Harris & Harris has another fund's.

| | From June 2010 | t | 2010 to June 2019 | From 2018 | From July 2021 | From 2023 |
|---|---|---|---|---|---|---|
| **BD1** | +0.48 | **1.96** | +0.22 | +0.64 | +0.66 | +0.33 |
| Before costs | +1.06 | 4.3 | +0.76 | +1.23 | +1.33 | +0.94 |
| Fee of 6% a year | +0.22 | 0.9 | -0.02 | +0.36 | +0.32 | +0.01 |
| Twice the spreads | +0.15 | 0.6 | -0.09 | +0.29 | +0.30 | +0.03 |

- **It misses one condition.** The t from 2010 is 1.96, and the bar is 2. The bar does not move after the test.
- **The first look was flattered.** On the funds alive in late 2022 with restated values, the ratio was +1.12. On all funds, with the values as filed, it is +0.64 from 2018.
- **The effect is real before costs,** with a t of 4.3. The costs take more than half of it.
- **It would not help the pool.** Its correlation with the pool is +0.21 from 2018. With it, an estimate of the pool goes from 1.75 to 1.73 from 2018, and from 1.73 to 1.53 from 2023.
- **What would change this:** a true fee for each fund, and trades inside the spread.
