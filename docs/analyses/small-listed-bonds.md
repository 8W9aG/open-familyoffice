# Small company bonds on the stock exchange, near their end

**Status:** the rule was written on 2026-12-30, before any price of these bonds was read for this test.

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
