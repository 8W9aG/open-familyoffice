# New coins sold short after their listing

**Status:** the rule was written on 2026-12-30, before any price of these coins was read for this test.

## Idea

A new coin starts to trade with a small part of its supply in public hands. In the months after, the team and the first investors receive theirs, and many sell. Three industry studies say that prices fall around such unlocks (Streamflow's review, September 2026). `new-listings-short-drift` earns from the same habit in shares.

**The dates of the unlocks aren't used.** DefiLlama sells them for USD 300 a month. Its terms forbid automated access outside its public API. This rule needs only the day of the listing.

## Rule NC1

- **Data:** daily bars and funding payments of each perpetual future against `USDT` in Binance's public archive (data.binance.vision). The archive keeps contracts that have ended.
- **New coin:** the future's first month is 2020 or later. The coin has no spot market on Binance that is older than the month before it. Futures on indices, shares, metals and stable coins are left out by name.
- **Entry:** sell short at the close of day 30. Buy back at the close of day 180, or at the last price.
- **Limit at the entry:** a median of USD 5 million a day over the 10 days before.
- **Size:** 2% of the capital each, or equal shares of 100% when more than 50 are open. The size is set back each day.
- **Hedge:** buy the futures on bitcoin and ether. The sizes come from a regression over the last 60 days, or all there are, set again every 21 days. Each is from 0 to 2.
- **Costs:** the funding that was really paid or received on each side. 10 basis points for each trade of the coin, daily resizing included, and 5 for the hedge.
- **Pass, all needed:** from the first month with five open, a monthly Sharpe ratio of +0.76 or more and a t-statistic of 2 or more. A ratio above 0 before 2023, and above 0 from 2023. One run.
- **Limits known now:** an Australian private person may not trade Binance's futures, so a pass needs a second look at a venue that is allowed. A coin can double in a day, and the daily bars hide a forced close.
