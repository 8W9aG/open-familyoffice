# Shapes of price around VWAP, inside the day (2026-12-29)

The maintainer asked for shape analysis over VWAP. The earlier shape tests read daily bars, which have no true VWAP. This page fixes the test before any return is computed.

- **Data:** Alpha Vantage's hourly bars of 11 funds. Shares: SPY IWM EEM EFA VNQ SMH. Others: GLD SLV TLT HYG USO. The first day is when the fund has 60 earlier sessions of bars.
- **VWAP:** the running sum of price times volume over the running sum of volume, from the open. The price of a bar is the mean of its high, low and close.
- **The path:** the gap of the close from VWAP at the end of each of the first five bars (10:30 to 14:30), over the volatility of the past 20 daily returns. So the size of the gap counts.
- **The shapes:** 10 k-means clusters of the paths of each group, learned on the days up to 2012 with no view of what follows.
- **What follows:** A, the return from 14:30 to the close. B, the return from the close to the next close.
- **Three spans.** Search, up to 2012: keep a t over 2 in size. Confirm, 2013 to 2017: the same sign, and a t over 1.3. Proof, 2018 to 2026: the same sign, and a one-sided t over the Bonferroni bar for those that are left. The t is over days, on the mean of the funds that show the shape.
- **There are 40 tests:** 10 shapes, 2 groups and 2 outcomes. The same steps run on 50 shuffles of the days, to show what luck gives.

Two plain rules on VWAP run beside the shapes:

- **V1:** each hour, long above VWAP and short under it, from the end of the first bar. Flat at the close.
- **V2:** at 14:30, long above VWAP and short under it, until the close.

Both hold each fund at an equal share, sized to 10% a year by the past 20 days. A trade costs 1 basis point one way for SPY, IWM, EFA, EEM, GLD, TLT and HYG, and 2 for the others. That is optimistic, because no commission or impact is added.

**A pass:** for a shape, all three spans, and a mean above the cost of two trades. For V1 and V2, a t over 2.2 and a monthly Sharpe ratio of 0.5 since 2018 after costs.

**Expected:** no shape passes. V2 is above 0 before costs, because the last hour is known to follow the day's move.

## Result: no shape is proved, and the plain rule V1 is large before costs

Run once. Of 40 tests, 7 passed the search, 4 the confirmation and **0 the proof**. Shuffled days gave 3.1 and 0.5. The four are all of shares, and all have the right sign from 2018, with a mean of 0.5 to 1.8 basis points.

| Rule, 11 funds | Before costs | t | Before costs since 2018 | After costs | After costs since 2018 |
| --- | --- | --- | --- | --- | --- |
| V1, each hour | **+1.63** | **8.4** | +1.27 | -0.91 | -1.69 |
| V2, from 14:30 | +1.31 | 6.8 | +0.55 | -0.58 | -1.70 |

Both fail after the costs of funds. A second look, after this result, split V1 by fund. SPY has +1.0 to +1.8 before costs in each of four spans. It pays for a trade of 0.9 to 1.9 basis points one way. The edge is in share funds, and it is weak in gold, silver, oil and Treasury bonds.

# V1 with futures' costs, on indexes that weren't looked at (2026-12-29)

A trade in an index future costs much less than one in a fund. SPY was chosen after its result was seen, so it can't prove the rule. This test is fixed before its prices are pulled.

- **New markets:** QQQ and DIA, for the futures on the Nasdaq-100 and the Dow. SPY, for the S&P 500, is reported beside them as seen.
- **Data:** Alpha Vantage's 5-minute bars, from January 2006. The fund's move inside a day stands for the future's. An earlier paper found a correlation of 0.997 between them.
- **The rule:** VWAP from the 5-minute bars since 9:30. At 10:30, 11:30, 12:30, 13:30, 14:30 and 15:30, long above VWAP, short under it. **The fill is five minutes later,** at the close of the next bar. Flat at the close.
- **Size:** 10% a year over the volatility of the past 20 days, at most 3, and an equal share for each market.
- **Costs, one way:** one whole tick of the future (0.25, 0.25 and 1 index points), which is the spread and as much again for slippage. Then USD 0.62 for each micro contract. The levels are the fund's times 10, 41 and 100.
- **A pass:** on QQQ and DIA together, a t over 2 on monthly returns since 2006, and a Sharpe ratio of 0.5 or more since 2018, both after costs.
- **Also reported:** a fill with no delay and one of 15 minutes, half and double the costs, and the ratio of all three with the pool of fourteen sources.
- **Expected:** about +0.6 after costs since 2018.

## Result: it fails after costs

Run once, on 5,279 days from January 2006 to December 2026. Sharpe ratios are of monthly returns.

| Markets | Before costs | Before costs since 2018 | After costs | After costs since 2018 | Since July 2021 | Since 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| **QQQ and DIA, the test** | +0.63 | +0.85 | **-1.30** (t -6.0) | **+0.10** | +0.22 | -0.22 |
| QQQ | +0.71 | +1.15 | -0.82 | +0.70 | +0.89 | +0.39 |
| DIA | +0.40 | +0.40 | -1.50 | -0.45 | -0.43 | -0.73 |
| SPY, seen before | +0.87 | +0.65 | -1.69 | -0.45 | -0.00 | -0.26 |

| The test with | After costs | Since 2018 |
| --- | --- | --- |
| No delay | -1.10 | +0.43 |
| A delay of 15 minutes | -1.37 | +0.02 |
| Half the costs | -0.42 | +0.47 |
| Double the costs | -2.50 | -0.61 |

- **The signal is real before costs,** also on two indexes that weren't looked at: +0.63 has a t of 2.9. But the rule trades 4.3 times a day, counting each side.
- **A tick was a large cost when the indexes were low.** One side cost 3 to 4 basis points in 2008, and 0.2 to 0.5 in 2026.
- **QQQ alone has +0.70 since 2018.** It is the best of three, chosen after the result, so it isn't a pass. Its ratio since 2023 is +0.39.
- **So the rule doesn't join the pool.** Its ratio with the pool isn't reported, because the rule failed first.

# VWAP and shapes on single stocks (2026-12-30)

The maintainer asked for the same on single stocks. This test is fixed before its prices are pulled.

- **Stocks:** at each year's start from 2018, the 50 with the highest mean dollar volume over the past 60 days, at USD 5 or more. Stocks that later left the market are in it.
- **Data:** Alpha Vantage's 5-minute bars in market hours, not adjusted. Every trade opens and closes on the same day, so splits and dividends change nothing.
- **Costs, one way:** 2 basis points for the spread and the slippage, and USD 0.005 a share. The fill is five minutes after the signal.
- **The book:** the sum of the positions is at most the capital on each side. The hedge is the other side of the book, or SPY for a rule with one side.

| Rule | Signal | Position |
| --- | --- | --- |
| **S1** | At 10:30, the gap of the price from VWAP over the past 20 days' volatility | Long the 10 highest, short the 10 lowest, until the close |
| **S2** | The same at 14:30 | The same |
| **S3** | At 10:00, the volume since the open over its mean on the past 20 days | The 10 highest, each in the direction of its move since the open, hedged with SPY, until the close |

- **The shapes:** the path of the gap at 10:30, 11:30, 12:30, 13:30 and 14:30, less the mean path of the 50 stocks. K-means makes 10 clusters on 2018 to 2020. The return that follows is from 14:35 to the close, less the mean of the 50.
- **Three spans for a shape:** 2018 to 2020 with a t over 2, 2021 to 2022 with the same sign and a t over 1.3, and 2023 to 2026 over the Bonferroni bar. The t is over days.
- **A pass for a rule:** after costs, a t over 2.4 on monthly returns, a Sharpe ratio of 0.5 or more, and a return above 0 from 2023. The bar is for three tests. A rule that passes must also pass with double costs before it goes to the harness.
- **Reported, not tested:** the opposite sign of each rule, before costs.
- **Expected:** no rule passes. S1 and S2 pay about 20% a year in costs, and the funds showed no edge after costs.

## Result: nothing on single stocks (2026-12-30)

Run once, on 113,000 stock-days over 2,259 days, from January 2018 to December 2026. Five stocks have no 5-minute bars in the years that they were chosen: AABA, AGN, CELG, TWTR and TWX. The same code on returns shuffled between the stocks of each day also found nothing.

| Rule | Before costs | t | After costs | From 2023, after costs | The opposite, after costs | Costs a year |
| --- | --- | --- | --- | --- | --- | --- |
| S1, gap from VWAP at 10:30 | +0.04 | 0.1 | -1.51 | -1.73 | -1.60 | 26% |
| S2, gap from VWAP at 14:30 | **-1.07** | -3.2 | -4.63 | -4.74 | -2.57 | 26% |
| S3, high volume at the open | +0.23 | 0.7 | -0.98 | -0.82 | -1.44 | 15% |

- **No rule passes, and no shape passes the search.** The largest t of the ten shapes in 2018 to 2020 is 1.3, and the search needs 2.
- **One effect is real but too small.** Stocks far from VWAP at 14:30 move back towards it by the close, at 7.6% a year for the whole book. The trades to earn it cost 26% a year.
- **So VWAP and its shapes add nothing here:** not on funds, not on index futures, and not on large stocks. Smaller stocks cost more to trade, so a rule that trades each day has a harder test there.
