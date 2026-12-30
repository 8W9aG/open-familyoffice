# New theme and sector funds sold short

**Status:** the rule was written on 2026-12-30, before any price of these funds was pulled for this test.

## Idea

Fund companies launch a fund on a theme when the theme is popular and its shares are already dear. Ben-David, Franzoni, Kim and Moussawi ("Competition for Attention in the ETF Space", 2023) find that such funds then trail by about 6% a year. The buyers of the fund pay. `new-listings-short-drift` earns from the same habit in single companies.

## Rule TE1

- **Funds:** each fund in Alpha Vantage's lists, live or closed, whose first price is in 2010 or later. Its name has a word for a theme or a sector, such as "robot", "cannabis" or "biotech". A name that points to leverage, bonds, options, income, currencies or futures is left out. The words were fixed before any price was read. No fund is taken out by hand.
- **Entry:** sell short at the close of its 60th session. Hold to the close of its 504th session, or to the last price.
- **Limits at the entry:** a price of USD 5 and a median of USD 1 million a day over the 20 sessions before.
- **Size:** equal shares of 100% of the capital, with at most 5% for each fund.
- **Hedge:** buy `SPY`, `QQQ` and `IWM`. The sizes come from a regression of the fund's returns on the three, over its last 120 sessions or all it has, set again every 21 sessions. Each is from 0 to 1.5.
- **Costs:** 10 basis points for each fund trade, also when the sizes change, 1 for each hedge trade, and 4% a year to borrow the fund. 2% and 8% are reported.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.6 or more and a t-statistic of 2 or more. A ratio above 0 from 2023, and above 0 before 2018. One run.
- **Limits known now:** the paper's data ends before 2020, and the crash of theme shares in 2021 and 2022 is well known, so the idea carries hindsight.
