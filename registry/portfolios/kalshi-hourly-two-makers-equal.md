# Kalshi's two hourly maker rules, with equal weights

Draw `draw-1208212942`: a revise draw for `kalshi-hourly-three-rules-hrp`, an hourly portfolio in prediction markets. This thesis was written before any test of the portfolio.

## What failed in the revised unit

`kalshi-hourly-three-rules-hrp` held `kalshi-hourly-dip-buy`, `kalshi-quiet-dip-buy` and `kalshi-hourly-jump-fade` under hierarchical risk parity (HRP) over 250 days. It was rejected, with a Sharpe ratio over cash of +0.28. Its write-up found three faults:

1. **Too little money at work.** The mean gross exposure was 0.62%, under the harness's least of 1%. Each member is a taker whose order lives for one hour, and most orders found no fill.
2. **Weights that act as a clock.** HRP gave an idle sleeve most of the bankroll, because a sleeve that seldom bets has a small variance. The jump fade had about 94% of the bankroll on 7 May 2022, when it earned 2.4% over bills. At fixed equal weights, the same three members had a Sharpe ratio over cash of −0.31. No fill was checked at the size that those weights ask for.
3. **Two sleeves that are one bet.** The two dip-buy sleeves' excess returns had a correlation of 0.91.

This revision changes the members and the weighting:

- It holds one rule from each of the two families, so no idea is held twice.
- It takes the newest revision in each family. Both are makers that stake 5% and rest a bid for up to 24 hours, where the old members were takers that staked 2% for one hour.
- It gives each sleeve a fixed half of the bankroll, so no weight depends on when a sleeve last bet.

**The members are not chosen by their results.** The rule is "the newest revision in each family". By results, the jump fade's first trial (Sharpe ratio +0.02) would be the choice over its maker revision (−0.39). Dropping the weaker trial would be a choice that the trial count doesn't see.

## The claim

Equal shares of Kalshi's two hourly maker rules give a Sharpe ratio over cash above that of the better member alone, with a mean gross exposure above 1%.

## The mechanism

Both members bid for a side that other traders just sold, in Kalshi's Fed, CPI and payrolls markets:

- `kalshi-quiet-dip-maker` bids for a favourite (50c to 85c) at its five-day low, from 30 to 7 days before its market closes.
- `kalshi-jump-fade-maker` bids for a side (15c to 85c) that fell 10c or more in one hour, in a market's last 30 days.

A maker is paid to take the other side of an impatient seller, and it pays a quarter of the taker's fee. Bürgi, Deng and Whelan (2025) find that Kalshi's makers lose less than its takers. Who loses, if there is an edge: the sellers who push a thin market too far. The risk is adverse selection: a bid fills when the seller is right.

The portfolio adds no edge. It can only gain from diversification. The two rules differ in signal, in price range and, for part of the time, in distance to the close. So their bets may be on different markets and may pay at different times. With two sleeves of unequal volatility and a correlation near 0, equal weights lower the risk by more than they lower the mean, if both means are above 0.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N reads no estimate, so it can't make a clock. It was published long before the Kalshi data starts in July 2021.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, on makers and takers at Kalshi.
- The members' sources, as their write-ups give them: Dujava (2026) for the dip and Sung et al. (2019) for the jump.
- The members' own recorded runs, both rejected, from July 2021 to December 2026, against bills' +3.7% a year:
  - `kalshi-quiet-dip-maker`: Sharpe ratio +0.18, +4.8% a year, mean gross exposure 2.35%.
  - `kalshi-jump-fade-maker`: Sharpe ratio −0.39, −0.1% a year, mean gross exposure 0.96%.

A portfolio spec has no `source` field, so there is no check after a source's date.

## The exact rule

- Strategies: `kalshi-quiet-dip-maker` and `kalshi-jump-fade-maker`, each run alone with its own parameters through the contract replay, into its bankroll's daily returns.
- Weighting: `equal`, half of the bankroll each, with no window.
- Rebalance: at the first date of each period of the finest member horizon, hourly. The contract sleeves' returns are daily, so this is each date. Money moved between contract sleeves is cash, so it costs nothing.
- Costs: each member pays Kalshi's maker fee on its own fills. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: cash, as for every contract portfolio.

## The result expected, and what refutes it

Expected: rejected. The members' excess returns over bills are about +1.1% and −3.8% a year, so half of each gives about −1.3% a year over bills. The Sharpe ratio over cash should be between the members', near −0.2. The mean gross exposure should be about 1.7%, the mean of the members', so the position check should pass. If so, the two faults that the revision can repair, the exposure and the clock, are repaired, and what is left is that the members have no edge.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below that of its better member on the same dates, or if its mean gross exposure is under 1%. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
