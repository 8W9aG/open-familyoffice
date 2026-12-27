# Can Kalshi's daily temperature markets add an unrelated source? (2026-12-27)

The best portfolio whose members can all trade is P8, at a monthly Sharpe ratio of +1.87 out of sample. An unrelated source at about +0.7 would bring it to 2.0. Kalshi lists a market each day on the highest temperature in a city, with about six ranges. Its result has no link to stocks, bonds or football. This page was committed before any price was compared with any result.

## The data

- **Markets:** the daily highs of New York, Chicago, Miami, Austin, Denver, Philadelphia and Los Angeles. They are 49,722 contracts on 8,813 days and cities, from August 2021. Other cities are left out, because their history is short.
- **Quotes:** Kalshi's hourly bid and ask. A decision reads the last hour that ended by 18:00 New York time on the day before. A contract with no two-sided quote is left out.
- **Forecast:** the National Blend of Models, from the archive of Iowa State University. It is the run of 19:00 UTC on the day before, which is public before the decision. It gives the maximum temperature and its standard deviation for each station: KNYC, KMDW, KMIA, KAUS, KDEN, KPHL and KLAX.
- **Result:** Kalshi's own settlement.

## The rules, fixed before the test

| Trial | Rule |
| --- | --- |
| T1, long shots | Sell each contract whose bid is from 2 to 10 cents |
| T2, forecast value | Buy each side whose fair probability is above its price plus the fee by 5 points or more |

- **T1's reason:** Bürgi, Deng and Whelan (2025) find that buyers of Kalshi's cheap contracts lose most of their money.
- **T2's fair probability:** a normal distribution with the forecast's mean and standard deviation, over whole degrees. For each city, the mean is corrected by the average error of the past 365 days, and the deviation by the root mean square of the past standardised errors. Both need 90 past days, and read no day whose result came after the decision.
- **T2's limits:** a price from 3 to 97 cents, and a spread of 10 cents or less.
- **Trades:** a buy pays the ask, and a sale pays 1 less the bid for the other side. Each contract is held to settlement. The fee is Kalshi's 7% of price times 1 less price.
- **Stake:** 1% of the bankroll a contract, by cost. A day's stakes are at most 100%, and are scaled down above it.
- **Runs:** one each. No threshold, hour or city is changed after the result. Double fees with 1 cent worse prices are the stress.
- **Out of sample:** T1 counts from 2026, the year after its source. T2 has no source and no parameter from these markets, so every year is new to it.

**P11** is P8 with T1 and T2 as members, each only if it passes, sized and charged as the others.

**One change, made before any result existed:** the weather service moved the 19:00 UTC run to 18:00 during 2026. From then on, the rule reads the 18:00 run of the same day. It was found when the forecast files were counted, and no price had been compared with a result.

## What would refute it

A trial fails when its monthly Sharpe ratio is not above 0 by two standard errors on all its days. The goal fails when P11 is under 2.0 on monthly returns from 2018.
