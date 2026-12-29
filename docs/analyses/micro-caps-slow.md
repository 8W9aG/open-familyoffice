# Slow rules on micro-caps (2026-12-29)

The maintainer asked whether the smallest stocks give more than the most traded ones. Their spreads are wide, so only a rule that trades seldom can pay for them. This page fixes the test before any return is computed.

- **Stocks:** the prices of `shapes-that-predict.md`, about 9,200 US stocks, with those that have left the market. On the last session of each month, a stock counts when its mean dollar volume of the past 60 days is from USD 100,000 to USD 2 million a day, its price as it traded is at least USD 1, and it has 252 days of prices.
- **A stock whose prices end** is sold at its last price. When it ends under USD 2 or after a fall of 30% in 60 days, it also loses 30% more.
- **Each rule holds the 50 best stocks,** equally, for the next month. The trade is at the close of the next session. A stock that stays in the best 100 is kept, so that fewer trades are made. Nothing is sold short but the hedge.

| Name | The best stocks have |
| --- | --- |
| M1 | the highest return from 12 months ago to 1 month ago |
| M2 | the lowest return of the past month |
| M3 | the lowest volatility of the past 60 days |
| M4 | the lowest highest daily return of the past month, which is the opposite of a lottery ticket |
| M5 | the price nearest to its high of 252 days |
| M6 | the highest ratio of the 50-day mean to the 200-day mean |
| M0 | all of the stocks, for comparison. It isn't a test |

- **The hedge:** a short of IWM, at the beta of the book's past 252 days, from 0 to 1.5, set each month.
- **Costs, one way:** half the spread of each stock, plus 10 basis points for its impact. The spread is the estimate of Abdi and Ranaldo (2017) from the daily high, low and close of the past 60 days, and at least 20 basis points.
- **A pass:** a t over 2.64 on monthly returns since 2011, the bar for six tests at 5%, and a Sharpe ratio of 0.5 or more since 2018, both after costs. A rule must also beat M0.
- **Expected:** M3 and M4 at about +0.5, because investors overpay for risky small stocks and few can short them. M1 at about +0.3. M2 negative after costs.
