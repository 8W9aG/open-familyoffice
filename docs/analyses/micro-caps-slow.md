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

## Result: no rule passes after costs

Run once, with a middle count of 1,110 stocks a month. Sharpe ratios are of monthly returns since 2011.

| Rule | Before costs | t | After costs | t | After costs since 2018 | Mean cost of a trade |
| --- | --- | --- | --- | --- | --- | --- |
| M0, all | -0.01 | -0.0 | -0.41 | -1.6 | -0.64 | 0.84% |
| M1, momentum | +0.44 | 1.8 | +0.07 | 0.3 | -0.04 | 0.83% |
| M2, last month's losers | -0.38 | -1.5 | -1.17 | -4.7 | -1.25 | 1.03% |
| M3, low volatility | +0.44 | 1.8 | +0.24 | 1.0 | -0.20 | 0.33% |
| M4, no lottery tickets | +0.51 | 2.1 | -0.03 | -0.1 | -0.24 | 0.38% |
| M5, near the high | +0.23 | 0.9 | -0.80 | -3.2 | -1.23 | 0.51% |
| M6, 50 over 200 days | **+0.60** | 2.4 | +0.20 | 0.8 | +0.28 | 0.87% |

- **There is some return before costs,** and none of it is proved at the bar of 2.64. The costs take most of it.
- **The spread is an estimate** from daily prices, and a later check found it too high. In 2013, stocks that trade USD 300,000 to 1,000,000 a day had an estimate of 86 basis points, and trades paid 45. But no rule passes even with no costs, because the bar is a t of 2.64. Limit orders could pay less. Daily bars can't show which of them would fill.
- **The group has some funds in it,** because the price files don't tell a fund from a company. M3 and M4 can hold them, and their low costs suggest it.

# VWAP over many days (2026-12-29)

The maintainer asked whether VWAP must be inside a day. Over many days, it estimates the mean price that the holders paid. Grinblatt and Han (2005) find that stocks whose holders have a gain go on to do better. This test is fixed before it is run, and before the results of M1 to M6 were read.

- **W1:** the 50 stocks with the highest ratio of the close to the VWAP of the past 252 days.
- **W2:** the same over 60 days.
- The VWAP is the sum of each day's adjusted close times its volume, over the sum of the volume. The volume is on the same share basis as the close: the day's dollar volume over the adjusted close.
- **Two groups of stocks:** the micro-caps above, and the 1,000 with the highest dollar volume at USD 5 or more.
- **All else is as above:** the monthly trade, the band of 100, the hedge and the costs. The large stocks have the same formula, with a least spread of 2 basis points and an impact of 2.
- **A pass:** a t over 2.5, the bar for four tests, and a Sharpe ratio of 0.5 since 2018, after costs.
- **Is it only momentum?** M1 runs on both groups beside them. W must have a t over 2 on its months after a regression on M1's.

## Result: VWAP over many days fails, and is mostly momentum

Run once, since 2011. The large group is the 1,000 most-traded stocks a month.

| Rule | Group | Before costs | After costs | t | Since 2018 | Extra return over M1 a year | t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | Micro | +0.30 | -0.12 | -0.5 | -0.23 | -2.7% | -0.8 |
| W2 | Micro | -0.10 | -0.90 | -3.6 | -1.10 | -15.6% | -4.4 |
| W1 | Large | +0.49 | +0.40 | 1.6 | **+0.57** | +4.5% | 1.3 |
| W2 | Large | +0.11 | -0.10 | -0.4 | +0.04 | -4.5% | -1.1 |
| M1, momentum | Large | +0.33 | +0.24 | 1.0 | +0.37 | | |

- **W1 on large stocks passes one part of three.** It has more than 0.5 since 2018. But its t of 1.6 is under the bar of 2.5, and its extra return over momentum isn't proved.
- **W1 moves with momentum:** their correlation is 0.77 on large stocks and 0.61 on micro-caps.
