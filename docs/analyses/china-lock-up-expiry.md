# Buying Shanghai shares after a lock-up ends (2026-12-31)

The maintainer asked for event trades on the Shanghai Stock Exchange. Foreign investors can hardly sell short there, so the rule must buy what others are made to sell. This page fixes the rule before any price is read for it.

## Why it should pay

- **The event has a known date.** Holders from before a listing can normally sell only 12 months after it. The controlling holder can normally sell only after 36 months.
- **Who pays:** holders who sell before the date because they fear the new supply, and holders who sell at the date at any price.
- **The evidence, from search summaries and not from the papers:** one study of 1,004 firms finds -1.6% in the three days before the date. Another, on private placements from 2013 to 2016, finds the fall in the five days before it. No study was found that tests a rise afterwards.
- **A warning:** one study finds that much of the fall comes from a bad benchmark.

## The rule CN1

- **Shares:** each Shanghai share with a code from 601000, 603000, 605000 or 688000 up. Its first price is in 2012 or later. The first price gives the listing date. Shares that left the market stay in.
- **Trade:** buy at the close of the second session after 12 months from the listing, and again after 36 months. Hold for 20 sessions.
- **No trade** when the share doesn't trade on the entry day, or closes 9.5% or more above the day before, because it can't be bought at the daily limit. A share that doesn't trade on the exit day leaves on the next day with trades.
- **Limits:** a mean traded value of CNY 20 million a day over the 60 sessions before the entry.
- **Size:** 5% of the capital a trade. With more than 20 open, they share 100% equally.
- **Hedge:** a short of the CSI 500 fund `510500` equal to the long. From 2013, when that fund starts.
- **Costs:** 25 basis points a trade for the spread and the broker. Each sale pays a stamp tax of 0.1%, and 0.05% from 28 August 2023. The hedge pays 5 basis points a trade and 2% a year.

## A pass

All of these, on monthly returns after costs:

- a Sharpe ratio of +0.6 or more from 2018.
- a t-statistic of 2 or more over all years.
- a ratio above 0 from 2023.
- a mean trade, before costs, of more than twice that of the same trade 60 sessions later.

The two dates are also reported alone, but neither can pass alone.

## Limits known before the test

- **The dates are the normal ones.** Some holders promise longer terms, and some shares list under other rules.
- **Foreign investors can't buy every share.** Hong Kong's link lists the shares that they can buy, and a past list isn't here yet. A pass needs that check.
- **The hedge isn't ready to trade.** A foreign investor would need another fund or a future for it.
- **The price source leaves some share splits out.** A fall in one day of more than the daily limit is a split or a bonus issue. A trade with such a day is left out, and counted.

## The result: CN1 fails

The rule ran once, on 2,192 trades in 1,464 shares.

| Measure | Result | Bar |
| --- | --- | --- |
| Sharpe ratio from 2018 | -0.20 | +0.6 |
| t-statistic, all years | -0.8 | 2 |
| Sharpe ratio from 2023 | +0.18 | above 0 |
| Mean trade before costs | +0.57% (standard error 0.27%) | more than +1.36% |
| The same trade 60 sessions later | +0.68% (standard error 0.29%) | |

- **The end of the lock-up isn't the cause.** The same trade 60 sessions later earns as much.
- **Costs take the rest.** Without costs, the ratio from 2018 is +0.43. With costs, it is -0.20.
- **The two dates alone:** -0.32 from 2018 after 12 months, and +0.11 after 36 months.
- **The middle trade loses 1.05%.** A few large winners make the mean.

**A change from the rule:** the prices of the fund `510500` start in February 2017 in our source, not in 2013. So the test starts there. The fund also shows a false fall of 12.7% on 29 August 2022, which the test sets to zero.

**Trades left out:** 289 for low traded value and 51 at the daily limit. Another 59 have a split that the source misses, and 17 have no price on the day.
