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

## Result: fails

726 funds were pulled, and six have no prices. 636 trade too little at the entry, and 5 closed too soon. 76 have a trade, or about eight at a time.

| Yearly fee to borrow | From 2018 | t | From 2023 | 2010 to 2017 |
| --- | --- | --- | --- | --- |
| **4%** | **+0.46** | **+1.4** | **-0.38** | **+0.20** |
| 2% | +0.57 | +1.7 | -0.26 | +0.37 |
| 8% | +0.23 | +0.7 | -0.63 | -0.15 |
| Before all costs | +0.68 | +2.0 | -0.13 | +0.55 |

- **Two years give the gain.** The rule made 19.8% in 2021 and 21.9% in 2022, when theme shares crashed. It lost 10.0% in 2023 and 7.7% in 2025.
- **The paper's effect is there,** at +17.5% a trade before costs from 2018. But about eight funds at a time move together, so the result is one bet and not many.
- **It has no link to the portfolio** (monthly correlation -0.03), but a ratio of 0.46 with a loss from 2023 isn't a source to add.
