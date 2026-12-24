# High-yield bonds above their 20-day average

## In brief

- **Claim:** High-yield bonds trend over days and weeks because their prices follow news slowly, so HYG held only in its uptrends should beat HYG held always.
- **Rule:** Hold HYG, with dividends reinvested, on each day that its total-return level is above its 20-day average, and bills otherwise.
- **Result:** Sharpe +0.08 against HYG's +0.25 from 2007 to 2026, with a drawdown of 18% against 35%; rejected.

## Thesis

**The claim.** High-yield corporate bonds trend over days and weeks. HYG (the iShares iBoxx $ High Yield Corporate Bond ETF), held only while its total-return level is above its own 20-day average and swapped for three-month Treasury bills otherwise, earns a higher Sharpe ratio than HYG bought and held, with a smaller drawdown.

**The mechanism.** Most high-yield bonds trade less than once a day, so the prices that dealers and pricing services mark them at follow news slowly. Choi, Kronlund and Oh (2022) find that the net asset values of bond mutual funds are "extremely stale", and that "fund returns are predictable over several days and weeks, particularly during market crises". HYG trades on an exchange all day, but its creations and redemptions are priced against the same marks, and its own holders react to the same slow news. So a fall that starts in HYG should go on for days. The rule leaves after the first part of a fall and comes back after the first part of a recovery. Who loses: holders who sell late in a crisis, and funds' buy-and-hold holders, whose stale NAV lets faster holders leave at too high a price.

**The sources.**

- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317. Published in 2022. No page that could be read states its sample end, so the spec gives only the year it was published. Its subject is mutual funds' NAVs, not an ETF's price, so HYG is a proxy for the mechanism, not the paper's own test.

**The exact rule.** Each trading day, at the start of the day's bar, read HYG's closes with dividends reinvested. Hold HYG, long, at the whole book, when the last close's total-return level is above the mean of its last 20 closes' levels. Otherwise hold bills. The order fills at the close of the day's bar. The parameter is `window: 20`, chosen before the test as about one month of trading days, the "several days and weeks" of the source. No other value is tried.

**The result expected.** A Sharpe ratio above HYG's own, and a maximum drawdown well below HYG's 2008 and 2020 falls, with a mean excess return above HYG's after costs.

**What refutes it.** A Sharpe ratio at or below HYG's bought and held, or an edge that only the 2008 crisis gives and that is gone after 2022. A daily switch on HYG pays its spread each time, so whipsaw in calm years can eat the edge.

## Result

**The test.** `scripts/backtest.py hyg-total-return-trend` ran the spec on HYG's daily bars from Yahoo Finance, from 2007-05-10 to 2026-12-02 (4,923 days), net of spread and fees, before UK tax, with idle cash at the three-month bill rate (DTB3). It is one trial.

**The result: rejected.** Net of costs it earned 1.9% a year with a Sharpe ratio of +0.08, against HYG bought and held at 3.7% a year and +0.25. Its maximum drawdown was 17.7% against HYG's 35.2%. It held HYG on 64% of days. The deflated Sharpe ratio is 0.64 against the level 0.95, StepM does not reject a zero alpha, and its mean excess over HYG is below zero. Costs take 62% of its Sharpe ratio before costs, over Carver's limit of a third.

**Did the thesis hold?** No. The rule halved the drawdown, so it did step out of the 2008 and 2020 falls. But it gave back the carry of the days it sat in bills, and the daily switches around the average cost more than the falls it missed. The expected result, a Sharpe ratio above HYG's, did not come.

**After the source.** Split at the publication of Choi, Kronlund and Oh (2022), taken as 2022-12-31: in the 983 days after it, the rule's Sharpe ratio was +0.67 against HYG's +1.09, with a mean excess of -0.014% a day. Before it, +0.28 against +0.32. The edge was absent on both sides of the date.

**What it had to do without.**

- The source studies mutual funds' NAVs. HYG is an ETF that trades all day, so it may carry less of the staleness than the funds that the paper tests. HYG is a proxy for the mechanism, not the paper's test.
- HYG's quoted spread is known only from 2024-01-01 (1 bp). Before then the harness estimates it from daily ranges, which are widest in the crises around which this rule trades most, so the cost may be overstated there.
- No page that could be read states the source's sample end, so the backtest is split at its publication year.

**Datasets that would help.** HYG's quoted spreads before 2024, under `wanted` in the YAML.

**Literature issues opened.** #1623 (Choi, Kronlund and Oh 2022).

**Note, 2026-12-08.** `vwehx-200-day-trend` is a second trial in this family, so this unit was run again, to 2026-12-07. Its deflated Sharpe ratio is now 0.30 over 2 trials, not 0.64 over 1. Its Sharpe ratio is still +0.08, and the verdict is still rejected.

**Note, 2026-12-23.** `hyg-20-day-trend-high-vix` uses this unit's 20-day average only while the VIX is above 20. It is the sixth trial of the family, and it is rejected too, with a Sharpe ratio of +0.02 against HYG's +0.25. This unit's deflated Sharpe ratio is now 0.17 over 6 trials, and its verdict is still rejected.
