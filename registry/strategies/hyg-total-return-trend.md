# High-yield bonds above their 20-day average

## Thesis

**The claim.** High-yield corporate bonds trend over days and weeks. HYG (the iShares iBoxx $ High Yield Corporate Bond ETF), held only while its total-return level is above its own 20-day average and swapped for three-month Treasury bills otherwise, earns a higher Sharpe ratio than HYG bought and held, with a smaller drawdown.

**The mechanism.** Most high-yield bonds trade less than once a day, so the prices that dealers and pricing services mark them at follow news slowly. Choi, Kronlund and Oh (2022) find that the net asset values of bond mutual funds are "extremely stale", and that "fund returns are predictable over several days and weeks, particularly during market crises". HYG trades on an exchange all day, but its creations and redemptions are priced against the same marks, and its own holders react to the same slow news. So a fall that starts in HYG should go on for days. The rule leaves after the first part of a fall and comes back after the first part of a recovery. Who loses: holders who sell late in a crisis, and funds' buy-and-hold holders, whose stale NAV lets faster holders leave at too high a price.

**The sources.**

- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317. Published in 2022. No page that could be read states its sample end, so the spec gives only the year it was published. Its subject is mutual funds' NAVs, not an ETF's price, so HYG is a proxy for the mechanism, not the paper's own test.

**The exact rule.** Each trading day, at the start of the day's bar, read HYG's closes with dividends reinvested. Hold HYG, long, at the whole book, when the last close's total-return level is above the mean of its last 20 closes' levels. Otherwise hold bills. The order fills at the close of the day's bar. The parameter is `window: 20`, chosen before the test as about one month of trading days, the "several days and weeks" of the source. No other value is tried.

**The result expected.** A Sharpe ratio above HYG's own, and a maximum drawdown well below HYG's 2008 and 2020 falls, with a mean excess return above HYG's after costs.

**What refutes it.** A Sharpe ratio at or below HYG's bought and held, or an edge that only the 2008 crisis gives and that is gone after 2022. A daily switch on HYG pays its spread each time, so whipsaw in calm years can eat the edge.
