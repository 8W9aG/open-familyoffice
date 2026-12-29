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
