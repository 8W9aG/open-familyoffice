# Classic indicator rules on 41 funds: crossovers, channels and RSI (2026-12-29)

The maintainer asked for moving-average crossovers, Donchian channels and rules on the RSI alone. This page fixes the test before any return is computed.

## What was tested before

- **Crossovers:** three rules on five or six futures. Their Sharpe ratios are +0.12, +0.24 and +0.74. The best one was chosen after the first had failed.
- **Channels:** three rules on bitcoin and ether, which score about the same as holding the coins, and a weekly breakout in futures at -0.20.
- **RSI:** no rule. Its patterns didn't predict stocks (`indicator-patterns-between-stocks.md`).

## The rules

The numbers are the ones that the books use, and none is fitted here.

| Name | Rule |
| --- | --- |
| S1 | Long while the 50-day mean is above the 200-day mean, else short |
| S2 | Long while the 20-day mean is above the 100-day mean, else short |
| D1 | Turtle system 1: enter on a close beyond the past 20 days' closes, and leave on a close beyond the past 10 days' on the other side. Long and short |
| D2 | Turtle system 2: the same with 55 and 20 days |
| T | **The primary trend test:** the mean of the positions of S1, S2, D1 and D2 |
| R1 | Long when RSI(2) is under 10 and the price is above its 200-day mean. Leave when the close is above its 5-day mean |
| R2 | Long when RSI(14) is under 30. Leave when it is above 50 |

## The markets, the size and the costs

- **Markets:** 41 liquid US funds. Shares: SPY QQQ IWM EFA EEM EWJ EWG EWU EWZ FXI VNQ and nine sectors. Bonds: TLT IEF SHY LQD HYG TIP EMB MUB. Commodities: GLD SLV DBC USO UNG DBA DBB. Currencies: UUP FXE FXY FXB FXA FXC. All still trade, and the list was made today, so it leaves out closed funds.
- **Prices:** adjusted for splits and distributions. The signals read the same prices.
- **Time:** a signal reads the close of day t. The trade is at the close of day t+1.
- **Size:** 10% a year over the market's volatility of the past 60 days, at most 2, divided by the number of markets with 252 days of prices. A position trades when its side changes, or when the target is more than 20% away.
- **Costs of a trade, one way:** 1 basis point for the largest funds, 3 for the others, and 5 for the currency funds, DBA, DBB, UNG and the country funds. Then 1 more for the commission and the impact.
- **Shorts** pay 0.5% a year to borrow, and 3% for UNG, USO and SLV. Each position's return is over the bills.
- **Period:** from January 2007. The result is judged on monthly returns.

## What counts as a pass

- **Proof:** the t-statistic of the monthly returns since 2007 is above 2.7. That is the bar for seven tests at 5%. The rule also beats 95% of 200 runs in which the positions are moved in time by a random number of days.
- **Use:** the monthly Sharpe ratio since 2018 is 0.5 or more after costs, and adding the rule at the pool's risk raises the pool's own ratio since 2018.
- A rule that passes the first and not the second is real, but doesn't help this goal.
- Only T, R1 and R2 can go to the harness. S1 to D2 are its parts, shown to explain it.

**Expected:** T at about +0.3, because published trend returns have been low since 2009. R1 at about +0.3, because it is widely known and is long shares.

## Result: no rule passes

Run once. Sharpe ratios are of monthly returns over the bills, after costs.

| Rule | Since 2007 | t | Before costs | 2007 to 2017 | Since 2018 | Beats this share of the moved runs |
| --- | --- | --- | --- | --- | --- | --- |
| S1, 50/200 | +0.32 | 1.4 | +0.38 | +0.64 | -0.01 | |
| S2, 20/100 | +0.19 | 0.9 | +0.29 | +0.52 | -0.16 | |
| D1, 20/10 | -0.34 | -1.5 | -0.08 | -0.34 | -0.34 | |
| D2, 55/20 | -0.03 | -0.1 | +0.10 | +0.06 | -0.13 | |
| **T, all four** | +0.10 | 0.5 | +0.25 | +0.35 | -0.16 | 23% |
| **R1, RSI(2)** | +0.29 | 1.3 | +0.61 | +0.43 | +0.09 | 86% |
| **R2, RSI(14)** | +0.21 | 0.9 | +0.28 | +0.09 | +0.32 | 62% |

- **Trend:** the crossovers earned before 2018 and lost after it. The channels never earned after costs.
- **RSI(2):** it has the best return before costs, and trades take half of it. Even before costs, it isn't proved.
- None goes to the harness.

# The same rules on single stocks (2026-12-29)

The maintainer asked for single stocks as well. This part is fixed before it is run. The fund test above had been seen.

- **Stocks:** the prices of `shapes-that-predict.md`, about 9,200 US stocks since 2010, with those that have left the market. Each day has the 1,000 with the highest mean dollar volume of the past 60 days, at USD 5 or more and with 252 days of prices.
- **The hedge:** each book is long and short the same amount, 50% of the capital a side. So the market's rise doesn't count.
- **TS, trend:** the mean position of S1, S2, D1 and D2 for each stock, less the mean of all the stocks. It is sized on the last session of each week.
- **RS, RSI(2):** long the stocks with RSI(2) under 10 and a price above the 200-day mean, until the close is above the 5-day mean. Short those with RSI(2) over 90 and a price under the 200-day mean, until the close is below the 5-day mean. Equal weights on each side. A stock is at most 2% of the capital.
- **RL, RSI(2) long only:** the long side of RS, with a short of the same size in all 1,000 stocks.
- **Time and costs:** a signal at the close of day t trades at the close of day t+1. A trade costs 5 basis points one way. Shorts pay 0.5% a year.
- **A pass:** a t above 2.4 on monthly returns since 2011, the bar for three tests at 5%, and a monthly Sharpe ratio of 0.5 or more since 2018.
- **Expected:** TS near 0. RS above 0 before costs, because short-term reversal is known, and near 0 after them.

## Result for single stocks: RSI(2) is real before costs, and loses after them

Run once. Sharpe ratios are of monthly returns since 2011.

| Rule | Before costs | t | After costs | t | After costs since 2018 | Turnover a year |
| --- | --- | --- | --- | --- | --- | --- |
| TS, trend | -0.11 | -0.4 | -0.34 | -1.4 | -0.31 | 22 times |
| RS, RSI(2) both sides | **+0.67** | **2.7** | -0.29 | -1.2 | -0.26 | 156 times |
| RL, RSI(2) long only | +0.26 | 1.0 | -0.79 | -3.1 | -0.64 | 91 times |

- **RS** earns 5.6% a year before the costs of its trades and its borrowing. It pays for itself only when a trade costs under about 3.6 basis points. The test assumes 5.
- **No rule passes.** None goes to the harness, and the same rules aren't run on futures or crypto. Three crossover rules on futures have records already, and a trade in a coin costs 90 basis points here.
- **A small fault:** a filter to save memory left out the stocks that never traded USD 20 million a day. The 1,000th stock traded USD 15 million a day in 2010. So a few small stocks are missing in the first years.

# ATR bands on the 41 funds (2026-12-29)

The maintainer asked about the average true range (ATR). It has no direction, so it can only size a trade or place a band. The sizes here already use volatility. This test places the bands, and is fixed before it is run. The fund results above had been seen.

- **K1, SuperTrend (10, 3):** the bands are the middle of the day's range, plus and minus 3 ATR of 10 days. A lower band only rises while the close stays above it, and an upper band only falls. Long after a close above the upper band, short after a close below the lower one.
- **K2, Keltner channel (20, 2):** the 20-day exponential mean of the close, plus and minus 2 ATR of 10 days. Enter on a close outside, long or short. Leave when the close crosses the mean.
- The ATR is Wilder's mean of the true range. The high and low are scaled by the day's adjustment for distributions.
- The markets, the sizes, the delay and the costs are those of the first fund test.
- **A pass:** a t over 2.24, the bar for two tests, and a Sharpe ratio of 0.5 since 2018, after costs.
- **Expected:** near 0 since 2018, because the plain trend rules lost.

## Result: both fail

Run once. Sharpe ratios are of monthly returns, since 2007.

| Rule | Before costs | After costs | t | Since 2018 | Since July 2021 | Beats this share of shifted copies |
| --- | --- | --- | --- | --- | --- | --- |
| K1, SuperTrend | +0.04 | -0.19 | -0.8 | -0.31 | -0.61 | 17% |
| K2, Keltner | -0.10 | -0.33 | -1.5 | -0.47 | -1.05 | 4% |

The bands earn about nothing before costs. So ATR joins the other trend rules on these funds: the failure is in the signal, and not only in the cost.
