# Small company bonds on the stock exchange, near their end

**Status:** the rule was written on 2026-12-30, before any price of these bonds was read for this test. It ran on 2026-12-31. The first figures passed, but on faulty data. With the faults repaired, it fails.

## Idea

Some companies, mostly lenders, sell bonds in units of USD 25 that trade like shares. Private savers hold them, and each issue is too small for large funds. A bond within three years of its end has little interest-rate risk. It pays more than bills, and its price must end at USD 25 unless the company fails. The buyer earns the spread for a market that few others work in. The members `catastrophe-bond-funds` and `convertible-arbitrage-funds` earn from the same sort of reward.

## Rule BB1

- **Bonds:** each note or debenture with a coupon, an end date and a symbol on the cover page of a US annual report (10-K). The SEC has asked for symbols on that page since 2019. A bond counts from the day of the first report that names it. So bonds that ended or failed later are included.
- **Terms:** the coupon and the end date are read from the title on the cover page. Titles without a single coupon and year are left out. The end is taken as 30 June of that year when no day is given.
- **Buy:** at the last close of a month, when the end is 3 to 36 months away. The price is USD 22 to USD 25.25, and the median trade of the last 20 sessions is USD 20,000 a day or more.
- **Hold:** until the bond's last price, whatever happens to it.
- **Size:** equal shares of 100% of the capital, with at most 5% for each bond. Set back once a month. The rest earns bills.
- **Payments:** Alpha Vantage's record of them. If a bond's record differs from its coupon by more than 15%, the coupon is added day by day in its place.
- **Costs:** 30 basis points for each trade. The last payment costs nothing.
- **Return:** over three-month bills.
- **Pass, all needed:** from January 2020, a monthly Sharpe ratio of +0.76 or more, and a t-statistic of 2 or more. The month of March 2020 is in the test. A ratio above 0 from 2023. One run.
- **Known now:** there is no test before 2020, because the cover pages start in 2019. Funds that file no 10-K, such as Oxford Lane's, are left out. The spread of 30 basis points is a guess.

## Result: fails, after two faults in the data were repaired

90 bonds have prices, and 68 were bought, from 32 companies. Companies tagged their cover pages late, so the rule holds fewer than two bonds on average until 2023. The test is in fact four years long.

| Version | From 2020 | t | From 2023 | Worst month |
| --- | --- | --- | --- | --- |
| First run | +0.76 | +2.0 | +1.00 | -4.1% |
| One bond for each symbol | +0.81 | +2.1 | +1.07 | -2.7% |
| **The failed bond put back** | **+0.37** | **+1.0** | **+0.47** | **-5.9%** |
| The same, without B. Riley's bonds | +0.24 | +0.6 | +0.29 | -6.7% |

- **Fault 1, bonds counted twice.** B. Riley's cover pages swap the symbols of its bonds between years. So one price record stood for several bonds. The coupon that fits the payments now decides.
- **Fault 2, a bankrupt bond was missing.** Alpha Vantage has no daily record of `CSSEN`, the 9.50% bond of Chicken Soup for the Soul Entertainment. The rule buys it at USD 24.90 in July 2022, and it ends at USD 0.85 in July 2024. Its hourly record exists, so the daily prices were rebuilt from it. It costs 9.5% of the capital, because the rule buys more of it each month as it falls.
- **Checked:** Greenidge's bond also fell far, and a filter on its price had left it out. The rule would never have bought it. Tellurian's bond has no prices either. The company's listings ended in October 2024, before the bond came within three years of its end.

**What it shows.** These bonds pay about 4% a year over bills while nothing fails, and one failure takes two years of that. Thirty companies are too few to spread the risk. Four good years with one bankruptcy can't tell a fair reward from a free one.

A rule for lenders with a legal limit on debt, or one that never buys more of a falling bond, might do better. Those ideas come from this result, and no unused data is left to test them.
