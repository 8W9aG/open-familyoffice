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
